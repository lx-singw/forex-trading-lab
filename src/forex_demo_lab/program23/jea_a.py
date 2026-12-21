"""P23-S11. Direct first returns on the declared, invented D1/H4 panel."""

from dataclasses import dataclass

from .bars import Bar, Publication
from .chart import Chart
from .checkpoint import _verify_transition
from .civil import Session
from .controls import ControlPlan
from .cutoffs import Partition, bar_deadline, due
from .events import Event, InputError, Quote
from .evidence import digest
from .fingerprints import _snapshot as snapshot_event
from .funding import _snapshot
from .intents import Result, Signal
from .jea_zones import Parent, Zone, destination, first_touch, intact, parent, zone
from .journal import RecoveryError
from .simulation import Simulator


@dataclass(frozen=True, slots=True)
class Panel:
    """Identical venue, funding and coverage limits for all six invented cells."""

    sessions: tuple[Session, ...]
    known_ms: int
    funded_ms: int
    partition: Partition
    max_gap_ms: int | None = None

    def __post_init__(self):
        self.control("C00", "base")  # S10 validates the shared clock contract.

    def control(self, policy: str, profile: str) -> ControlPlan:
        return ControlPlan(policy=policy, profile=profile, sessions=self.sessions,
                           known_ms=self.known_ms, funded_ms=self.funded_ms,
                           partition=self.partition, max_gap_ms=self.max_gap_ms)


@dataclass(frozen=True, slots=True)
class Origin:
    number: int
    parent: Parent
    target: Zone | None
    mark: Quote
    deadline_ms: int
    vetoes: tuple[str, ...]

    def proposal(self) -> Signal:
        z = self.parent.zone
        return Signal(self.number, z.side, z.far, self.target.near, self.deadline_ms,
                      limit=z.near, parent_ms=z.bars[-1].published_ms,
                      watch_ms=z.end_ms, frame="H4")


@dataclass(frozen=True, slots=True)
class Contact:
    number: int
    quote: Quote
    through: bool


@dataclass(frozen=True, slots=True)
class Receipt:
    funded: bool
    daily: tuple[Zone, ...]
    origins: tuple[Origin, ...]
    visits: tuple[Contact, ...]
    execution: Result

    @property
    def update(self):
        return self.execution.update


class Direct:
    """No external levels or signals. Descriptive contacts outlive the order."""

    def __init__(self, panel: Panel, profile: str):
        if type(panel) is not Panel:
            raise InputError("invalid-panel")
        self._panel = panel = _snapshot(panel)
        self._profile = profile
        params = dict(known_ms=panel.known_ms, max_gap_ms=panel.max_gap_ms,
                      frames=("D1", "H4"), sessions=panel.sessions)
        self._chart = Chart(**params)
        self._sim = Simulator("JEA-A", profile, partition=panel.partition, **params)
        self._breaks = tuple(a.end_ms for a, b in zip(panel.sessions, panel.sessions[1:])
                             if a.end_ms < b.start_ms)
        self._quotes: list[Quote] = []
        self._days: list[Bar] = []
        self._catalog: list[Zone] = []
        self._hours: list[Bar] = []
        self._origins: dict[int, Origin] = {}
        self._watch: set[int] = set()
        self._finished = self._halted = False

    @property
    def state(self):
        return self._sim.state

    @property
    def active(self):
        return self._sim.active

    @property
    def halted(self):
        return self._halted or self._sim.halted

    @property
    def warmup(self):
        return tuple(sum(b.end_ms <= self._panel.funded_ms for b in series)
                     for series in (self._days, self._hours))

    def fingerprint(self) -> str:
        return digest(vars(self))

    def _deadline(self, e):
        return min(bar_deadline("JEA-A", e),
                   next((t for t in self._breaks if t >= e.end_ms),
                        self._panel.partition.end_ms))

    def _discover(self, publication: Publication, unfilled):
        event = publication.step.event
        new = []
        candidates = []
        invalidated = False
        for bar in publication.bars:
            if bar.frame == "D1":
                self._days.append(bar)
                found = zone(tuple(self._days[-4:]))
                if found:
                    self._catalog.append(found)
                    new.append(found)
                continue
            self._hours.append(bar)
            # A lost trend cannot recover inside one delayed watermark.
            if unfilled and not invalidated:
                current = self._origins[unfilled.signal.origin]
                invalidated = not intact(current.parent, tuple(self._hours))
            if len(self._hours) >= 4 and self._hours[-4].start_ms >= self._panel.funded_ms:
                found = parent(tuple(self._hours))
                if found:
                    candidates.append((found, len(self._hours)))

        if not candidates:
            return tuple(new), (), invalidated
        floor = self._days[-120:][0].slot if self._days else 0
        catalog = tuple(z for z in self._catalog if z.bars[0].slot >= floor)
        mark = self._quotes[-1]
        origins = []
        # Fixed-width, increasing local IDs give S08 the same lexical order
        # as the full keys of parents published together. Keep both identities.
        for context, count in sorted(candidates, key=lambda item: item[0].zone.key):
            z = context.zone
            deadline = self._deadline(z.bars[-1])
            target = destination(context, mark.bid, catalog, self._quotes)
            checks = (
                ("deadline", due(event, deadline)),
                ("outside-window", count - 4 < len(self._hours) - 120),
                ("spent", first_touch(z, self._quotes) is not None),
                ("lost-direction", any(not intact(context, tuple(self._hours[:i]))
                                       for i in range(count, len(self._hours) + 1))),
                ("no-target", target is None),
            )
            number = 10000 + len(self._origins)
            origin = Origin(number, context, target, mark, deadline,
                            tuple(reason for reason, veto in checks if veto))
            self._origins[number] = origin
            self._watch.add(number)
            origins.append(origin)
        return tuple(new), tuple(origins), invalidated

    def _contacts(self, event):
        for number in sorted(self._watch):
            origin = self._origins[number]
            z = origin.parent.zone
            q = first_touch(z, self._quotes)
            if q is not None and not due(q, origin.deadline_ms):
                through = q.bid < z.far if z.side == "buy" else q.bid > z.far
                yield Contact(number, q, through)
                self._watch.remove(number)
            elif due(event, origin.deadline_ms):
                self._watch.remove(number)

    def push(self, event: Event) -> Receipt | None:
        if self.halted or self._finished:
            raise InputError("inactive-direct")
        try:
            return _snapshot(self._deliver(snapshot_event(event)))
        except (InputError, RecoveryError):
            self._halted = True
            raise

    def _deliver(self, event):
        prior, before = self.active, self.state
        if before.held and due(event, self._panel.partition.end_ms):
            # S08 replaces this delivery with a deadline clock and retains liability.
            result = self._sim.push(event)
            _verify_transition(self._sim, result, before, prior, self._profile)
            return Receipt(True, (), (), (), result)
        publication = self._chart.push(event)
        if publication is None:
            return None
        event = publication.step.event
        funded = due(event, self._panel.funded_ms)
        q = event if type(event) is Quote and event.tradeable else None
        if q:
            self._quotes.append(q)
        daily, origins, invalid = self._discover(publication, prior if not before.held else None)
        if funded and (self.warmup[0] < 4 or self.warmup[1] < 120):
            raise InputError("insufficient-direct-history")
        visits = tuple(self._contacts(event))
        signals = tuple(o.proposal() for o in origins if not o.vetoes)
        # A buy can jump through the entire bid interval without an ask
        # crossing. An executable gap instead belongs to S08 protection.
        escaped = bool(before.reserved and q and prior.signal.side == "buy"
                       and q.bid < prior.signal.anchor and q.ask > prior.signal.limit)
        result = self._sim.push(event, signals=signals, price_veto=escaped, invalidated=invalid)
        if result.publication != publication:
            raise InputError("divergent-publication")
        _verify_transition(self._sim, result, before, prior, self._profile)
        return Receipt(funded, daily, origins, visits, result)

    def finish(self):
        if self.halted or self._finished:
            raise InputError("inactive-direct")
        try:
            self._chart.require_complete()
            self._sim.require_complete()
            self._finished = True
            return self.state
        except InputError:
            self._halted = True
            raise
