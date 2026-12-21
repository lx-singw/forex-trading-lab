"""S15. Two causal detectors and three independent synthetic execution policies."""

from dataclasses import dataclass, field, replace

from .bars import Bar, Publication
from .chart import Chart
from .checkpoint import _verify_transition
from .cutoffs import bar_deadline, due
from .events import Event, InputError, Quote
from .evidence import digest
from .fingerprints import _snapshot as snapshot_event
from .funding import _snapshot
from .intents import Result, Signal
from .jea_a import Panel
from .journal import RecoveryError
from .mayne_map import Map
from .mayne_shift import Shift, advance, contact
from .ote import Decision, Mornings, POLICIES
from .silver import Study
from .simulation import Simulator


@dataclass(slots=True)
class _Mayne:
    parents: Map
    bars: list[Bar] = field(default_factory=list)
    quotes: list[Quote] = field(default_factory=list)
    children: dict[int, Shift] = field(default_factory=dict)

    def _record(self, item, events):
        events.append(item)
        key = item.origin.number
        if item.reason or item.gap:
            self.children.pop(key, None)
        else:
            self.children[key] = item

    def observe(self, pub: Publication):
        events = []
        event = pub.step.event
        q = event if type(event) is Quote and event.tradeable else None
        if q:
            self.quotes.append(q)
        for item in tuple(self.children.values()):
            origin = item.origin
            reason = ""
            if pub.closures:
                reason = "closure"
            elif due(event, self.parents.last_entry_ms):
                reason = "entry-cutoff"
            elif q and (q.bid - origin.far) * origin.sign < 0:
                reason = "lost-block"
            elif q and (q.bid - origin.target) * origin.sign >= 0:
                reason = "target-spent"
            if reason:
                self._record(replace(item, reason=reason), events)

        for origin in self.parents.observe(pub):
            events.append(origin)
            if origin.stage == "visit":
                self._record(contact(origin, tuple(self.bars), tuple(self.quotes)), events)
        for b in pub.bars:
            if b.frame == "M5":
                self.bars.append(b)
                for item in tuple(self.children.values()):
                    new = advance(item, tuple(self.bars))
                    if new is not item:
                        self._record(new, events)
        return tuple(events)


def _signals(events, policy):
    for item in events:
        if isinstance(item, Decision):
            signal = item.proposal(policy)
            if signal:
                yield signal
        elif isinstance(item, Shift) and item.gap and not item.reason:
            o = item.origin
            yield Signal(o.number, o.side, item.y, o.target, bar_deadline(policy, item.n),
                         limit=item.limit, parent_ms=o.published_ms, center_ms=o.j.start_ms,
                         watch_ms=item.n.end_ms, frame="M5")


@dataclass(frozen=True, slots=True)
class Receipt:
    funded: bool
    events: tuple
    execution: Result

    @property
    def update(self):
        return self.execution.update


class Candidate:
    """One raw delivery at a time. Funding never feeds back into either chart."""

    def __init__(self, panel: Panel | Study, policy: str, profile: str):
        if type(policy) is not str or not (
                type(panel) is Panel and policy == "TM-D"
                or type(panel) is Study and policy in POLICIES):
            raise InputError("invalid-five-plan")
        self._panel = panel = _snapshot(panel)
        self._policy, self._profile = policy, profile
        params = dict(sessions=panel.sessions, known_ms=panel.known_ms,
                      max_gap_ms=panel.max_gap_ms)
        if policy == "TM-D":
            params.update(frames=("H4", "M15", "M5"))
            self._detector = _Mayne(Map(panel.funded_ms, panel.partition.last_entry_ms))
        else:
            params.update(frames=("D1", "M5"), holidays=panel.holidays)
            self._detector = Mornings(panel)
        self._chart = Chart(**params)
        self._sim = Simulator(policy, profile, partition=panel.partition, **params)
        self._halted = self._finished = False

    @property
    def state(self):
        return self._sim.state

    @property
    def active(self):
        return self._sim.active

    @property
    def halted(self):
        return self._halted or self._sim.halted

    def fingerprint(self):
        return digest(vars(self))

    def push(self, event: Event) -> Receipt | None:
        if self.halted or self._finished:
            raise InputError("inactive-five")
        try:
            return _snapshot(self._deliver(snapshot_event(event)))
        except (InputError, RecoveryError):
            self._halted = True
            raise

    def _deliver(self, event):
        before, prior = self.state, self.active
        if before.held and due(event, prior.end_ms):
            result = self._sim.push(event)
            _verify_transition(self._sim, result, before, prior, self._profile)
            return Receipt(True, (), result)
        pub = self._chart.push(event)
        if pub is None:
            return None
        events = self._detector.observe(pub)
        result = self._sim.push(event, signals=tuple(_signals(events, self._policy)))
        if result.publication != pub:
            raise InputError("divergent-publication")
        _verify_transition(self._sim, result, before, prior, self._profile)
        return Receipt(due(pub.step.event, self._panel.funded_ms), events, result)

    def finish(self):
        if self.halted or self._finished:
            raise InputError("inactive-five")
        try:
            self._chart.require_complete()
            self._sim.require_complete()
            if self._policy == "TM-D":
                if self._detector.children:
                    raise InputError("incomplete-mayne")
            elif self._detector.pending or self.state.carry:
                raise InputError("incomplete-ict-day")
            self._finished = True
            return self.state
        except InputError:
            self._halted = True
            raise
