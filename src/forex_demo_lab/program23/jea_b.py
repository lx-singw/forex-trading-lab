"""P23-S13. JEA-B on the same invented H4 origins as the direct policy."""

from dataclasses import dataclass, replace

from .bars import Bar
from .chart import Chart
from .checkpoint import _verify_transition
from .cutoffs import bar_deadline, due
from .events import InputError, Quote
from .grids import WIDTHS
from .intents import Signal
from .jea_a import Contact, Direct, Origin, Panel, Receipt as ParentReceipt
from .jea_turn import broken, freeze
from .jea_zones import Zone, intact, zone
from .pivots import PivotCheck
from .simulation import Simulator


_M15 = WIDTHS["M15"]


@dataclass(frozen=True, slots=True)
class Child:
    number: int
    stage: str
    contact: Contact | None = None
    pivots: tuple[PivotCheck, ...] = ()
    breakout: Bar | None = None
    zone: Zone | None = None
    reason: str = ""

    @property
    def k(self) -> PivotCheck | None:
        return self.pivots[-1] if self.pivots else None

    @property
    def start_ms(self) -> int:
        return self.contact.quote.source_ms // _M15 * _M15

    def retire(self, reason: str):
        return replace(self, stage="retire", reason=reason)


@dataclass(frozen=True, slots=True)
class Receipt(ParentReceipt):
    events: tuple[Child, ...] = ()


def _contact(origin: Origin, visit: Contact, bars: tuple[Bar, ...]) -> Child:
    child = Child(origin.number, "contact", visit)
    area = origin.parent.zone
    if visit.through:
        return child.retire("jump-through")
    if not area.bars[-1].known_before(child.start_ms):
        return child.retire("before-parent")
    pair = freeze(bars, child.start_ms, area.side)
    if not pair:
        return child.retire("no-pair")
    return replace(child, pivots=pair)


def _adverse(area: Zone, bar: Bar) -> bool:
    return bar.close < area.far if area.side == "buy" else bar.close > area.far


def _advance(origin: Origin, child: Child, bars: tuple[Bar, ...]) -> Child:
    """Take one publication, retaining the first crossing even if its base fails."""
    bar = bars[-1]
    area = origin.parent.zone
    sign = 1 if area.side == "buy" else -1
    elapsed = (bar.start_ms - child.start_ms) // _M15
    if elapsed < 0:  # A pending close before t is checked on publication of t.
        return child
    if not elapsed and broken(bars[:-1], child.k, area.side):
        return child.retire("broken-k")
    if _adverse(area, bar):
        return child.retire("parent-close")
    if child.breakout is None:
        if (bar.close - child.k.level) * sign <= 0 or elapsed > 8:
            return child.retire("late-break") if elapsed >= 8 else child
        child = replace(child, stage="break", breakout=bar)
        if not elapsed:
            return child.retire("contact-break")
        return child.retire("early-break") if elapsed == 1 else child

    found = zone(bars[-4:])
    if not found or found.side != area.side or found.bars[-2] != child.breakout:
        return child.retire("formation")
    child = replace(child, zone=found)
    if (child.k.level - found.near) * sign <= 0:
        return child.retire("base-at-k")
    # Signed coordinates put both far edges below their near edges.
    low = max(area.far * sign, found.far * sign)
    high = min(area.near * sign, found.near * sign)
    if high <= low:
        return child.retire("no-overlap")
    return replace(child, stage="separation")


def _proposal(origin: Origin, child: Child) -> Signal:
    parent = origin.parent.zone
    z = child.zone
    end = bar_deadline("JEA-B", z.bars[-1], parent_end_ms=parent.end_ms)
    return Signal(origin.number, z.side, z.far, origin.target.near,
                  min(end, origin.deadline_ms), limit=z.near, watch_ms=z.end_ms,
                  parent_ms=parent.bars[-1].published_ms, frame="M15")


class Confirmed(Direct):
    """Reuse S11 chart observations only. All risk belongs to a separate B book."""

    def __init__(self, panel: Panel, profile: str):
        super().__init__(panel, profile)
        # Keep D1/H4 definition and evidence keys byte-identical to S11.
        panel = self._panel
        params = dict(known_ms=panel.known_ms, max_gap_ms=panel.max_gap_ms,
                      frames=("M15",), sessions=panel.sessions)
        self._child_chart = Chart(**params)
        self._sim = Simulator("JEA-B", profile, partition=panel.partition, **params)
        self._quarters: list[Bar] = []
        self._monitoring: dict[int, Child] = {}
        self._visited: int | None = None

    def _record(self, child, events):
        if child.stage in ("retire", "separation"):
            self._monitoring.pop(child.number, None)
        else:
            self._monitoring[child.number] = child
        events.append(child)

    def _parents(self, event, origins, visits, previous, events):
        """Retire only uncommitted monitoring. Preserve all S11 contact watches."""
        fresh = tuple(o for o in origins if not o.vetoes)
        q = event if type(event) is Quote and event.tradeable else None
        last = self._panel.partition.last_entry_ms
        for number, child in tuple(self._monitoring.items()):
            origin = self._origins[number]
            sign = 1 if origin.parent.zone.side == "buy" else -1
            if due(event, min(origin.deadline_ms, last)):
                self._record(child.retire("deadline"), events)
            elif q and (q.bid - origin.target.near) * sign >= 0:
                self._record(child.retire("target-spent"), events)
            elif any(not intact(origin.parent, tuple(self._hours[:i]))
                     for i in range(previous + 1, len(self._hours) + 1)):
                self._record(child.retire("lost-direction"), events)
            elif fresh:
                self._record(child.retire("superseded"), events)

        # Same-proof contenders stay tied. S08 orders simultaneous proposals
        # by original parent proof, then by the stable S11 key order.
        for origin in fresh:
            child = Child(origin.number, "monitor")
            self._record(child.retire("deadline") if due(event, last) else child, events)
        for visit in visits:
            if visit.number in self._monitoring:
                origin = self._origins[visit.number]
                self._record(_contact(origin, visit, tuple(self._quarters)), events)

    def _children(self, publication, unfilled, events):
        signals = []
        invalid = False
        for bar in publication.bars:
            self._quarters.append(bar)
            if unfilled:
                area = self._origins[unfilled.signal.origin].parent.zone
                invalid |= _adverse(area, bar)
            for number, child in tuple(self._monitoring.items()):
                if child.contact is None:
                    continue
                origin = self._origins[number]
                new = _advance(origin, child, tuple(self._quarters))
                if new is not child:
                    self._record(new, events)
                    if new.stage == "separation":
                        signals.append(_proposal(origin, new))
        return tuple(signals), invalid

    def _bounce(self, q, signal, events):
        # A sell crosses on the bid. Only a buy can be visited without a fill.
        if signal.side != "buy" or q.ask <= signal.limit:
            return False
        if q.bid <= signal.limit:
            if q.bid < signal.anchor:
                events.append(Child(signal.origin, "retire", reason="jump-through-child"))
                return True
            if self._visited is None:
                self._visited = signal.origin
                events.append(Child(signal.origin, "visit"))
        elif self._visited == signal.origin:
            events.append(Child(signal.origin, "retire", reason="visit-ended"))
            return True
        return False

    def _deliver(self, event):
        prior, before = self.active, self.state
        if before.held and due(event, self._panel.partition.end_ms):
            result = self._sim.push(event)
            _verify_transition(self._sim, result, before, prior, self._profile)
            return Receipt(True, (), (), (), result)
        publication = self._chart.push(event)
        if publication is None:
            return None
        event = publication.step.event
        child_proof = self._child_chart.push(event)
        funded = due(event, self._panel.funded_ms)
        q = event if type(event) is Quote and event.tradeable else None
        if q:
            self._quotes.append(q)
        previous = len(self._hours)
        unfilled = None if before.held else prior
        daily, origins, invalid = self._discover(publication, unfilled)
        visits = tuple(self._contacts(event))
        events = []
        self._parents(event, origins, visits, previous, events)
        signals, adverse = self._children(child_proof, unfilled, events)
        if funded and (self.warmup[0] < 4 or self.warmup[1] < 120
                       or len(self._quarters) < 120
                       or self._quarters[119].end_ms > self._panel.funded_ms):
            raise InputError("insufficient-confirmation-history")
        veto = False
        if before.reserved and q and not due(q, min(prior.signal.expires_ms,
                                                   self._panel.partition.last_entry_ms)):
            veto = self._bounce(q, prior.signal, events)
        result = self._sim.push(event, signals=signals, price_veto=veto,
                                invalidated=invalid or adverse)
        if result.publication != child_proof:
            raise InputError("divergent-publication")
        _verify_transition(self._sim, result, before, prior, self._profile)
        if not result.update.state.reserved:
            self._visited = None
        return Receipt(funded, daily, origins, visits, result, tuple(events))
