"""S24. Test a reversal of the original Mayne block on its first H4 return."""

from dataclasses import dataclass, field, replace

from .bars import Bar, Publication
from .cutoffs import bar_deadline, due
from .events import InputError, Quote
from .grids import WIDTHS
from .intents import Signal
from .jea_a import Panel
from .mayne_map import Map, Origin
from .mayne_shift import Strength, strength
from .pivots import PivotCheck, first_visit, pivot_checks


@dataclass(frozen=True, slots=True)
class Failure:
    """Keep the original opportunity identity even when C takes the other side."""

    origin: Origin
    start_ms: int
    t2: PivotCheck | None = None
    f: Bar | None = None
    strength: Strength | None = None
    reason: str = ""

    @property
    def key(self):
        return self.origin.key

    @property
    def number(self):
        return self.origin.number

    @property
    def sign(self):
        return -self.origin.sign

    @property
    def side(self):
        return "buy" if self.sign == 1 else "sell"

    @property
    def limit(self):
        return self.origin.far

    @property
    def anchor(self):
        return self.origin.near

    @property
    def target(self):
        return self.t2.level if self.t2 else None

    @property
    def terminal(self):
        return bool(self.reason or self.f)

    def proposal(self) -> Signal | None:
        if self.reason or not self.f:
            return None
        return Signal(self.number, self.side, self.anchor, self.target,
                      bar_deadline("TM-C", self.f), limit=self.limit,
                      parent_ms=self.origin.published_ms, center_ms=self.origin.j.start_ms,
                      watch_ms=self.f.end_ms, frame="H4")


def contact(origin: Origin, bars: list[Bar], quotes: list[Quote]) -> Failure:
    """Reconstruct T2 strictly before the start of the first return bar.

    A jump from the original side may have crossed the entire block. Include
    the opening bid and that jump only in the later test of F, never in the
    search for a surviving target.
    """
    q = origin.contact
    if origin.stage != "visit" or not q or not origin.t or not origin.block:
        raise InputError("missing-mayne-visit")
    width = WIDTHS["H4"]
    start = q.source_ms // width * width
    if q.source_bounds[0] < start or q.source_bounds[1] >= start + width:
        raise InputError("ambiguous-mayne-visit")
    item = Failure(origin, start)
    if not origin.t.window[-1].known_before(start):
        return replace(item, reason="late-target")
    if bars and (bars[-1].symbol != q.symbol or bars[-1].frame != "H4"):
        raise InputError("invalid-mayne-child")
    kind = "high" if item.sign == 1 else "low"
    points = pivot_checks(bars, "TM", before_ms=start)
    candidates = (p for p in points if p.kind == kind
                  and (p.level - item.limit) * item.sign > 0
                  and first_visit(p, quotes, before_ms=start) is None)
    target = min(candidates, key=lambda p: (p.level * item.sign, -p.center.start_ms),
                 default=None)
    if not target:
        return replace(item, reason="no-t2")
    return replace(item, t2=target)


def advance(item: Failure, bars: list[Bar]) -> Failure:
    """Score only F. Its ten fixed predecessors may be released in the same batch."""
    if item.terminal:
        return item
    f = bars[-1]
    if f.frame != "H4" or f.symbol != item.origin.j.symbol:
        raise InputError("invalid-mayne-child")
    if f.start_ms < item.start_ms:
        return item
    if f.start_ms != item.start_ms or f.end_ms != item.start_ms + WIDTHS["H4"]:
        return replace(item, reason="incomplete-failure")
    item = replace(item, f=f, strength=strength(tuple(bars[-11:]), item.side))
    sign = item.sign
    if (f.open - item.anchor) * sign >= 0:
        return replace(item, reason="failure-open")
    # Both objectives must survive every bid in F. Later quotes in the
    # publication delay belong to the independent S08 limit watch.
    if ((f.high if sign == 1 else f.low) - item.target) * sign >= 0:
        return replace(item, reason="t2-spent")
    if ((f.low if sign == 1 else f.high) - item.origin.target) * sign <= 0:
        return replace(item, reason="target-spent")
    if (f.close - item.limit) * sign <= 0:
        return replace(item, reason="no-failure")
    return replace(item, reason=item.strength.reason)


@dataclass(slots=True)
class Register:
    """Observe every H4 origin independently of B, D and the account slot."""

    panel: Panel
    parents: Map = field(init=False)
    bars: list[Bar] = field(default_factory=list)
    quotes: list[Quote] = field(default_factory=list)
    children: dict[int, Failure] = field(default_factory=dict)

    def __post_init__(self):
        self.parents = Map(self.panel.funded_ms, self.panel.partition.last_entry_ms)

    def _record(self, item, events):
        events.append(item)
        if item.terminal:
            self.children.pop(item.number, None)
        else:
            self.children[item.number] = item

    def observe(self, pub: Publication) -> tuple[Origin | Failure, ...]:
        events = []
        event = pub.step.event
        if type(event) is Quote and event.tradeable:
            self.quotes.append(event)
        for item in tuple(self.children.values()):
            if pub.closures:
                self._record(replace(item, reason="closure"), events)
            elif due(event, self.panel.partition.last_entry_ms):
                self._record(replace(item, reason="entry-cutoff"), events)
            elif any(b.frame == "H4" and b.start_ms == item.start_ms for b in pub.excluded):
                self._record(replace(item, reason="incomplete-failure"), events)
        for origin in self.parents.observe(pub):
            events.append(origin)
            if origin.stage == "visit":
                self._record(contact(origin, self.bars, self.quotes), events)
        for b in pub.bars:
            if b.frame == "H4":
                self.bars.append(b)
                for item in tuple(self.children.values()):
                    new = advance(item, self.bars)
                    if new is not item:
                        self._record(new, events)
        return tuple(events)

    def require_complete(self):
        if self.children or self.parents._pending:
            raise InputError("incomplete-mayne-failure")
