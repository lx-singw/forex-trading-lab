"""P23-S14. One H4 opportunity stream, two separately funded M15 policies."""

from dataclasses import dataclass, field, replace

from .bars import Bar, Publication
from .chart import Chart
from .checkpoint import _verify_transition
from .cl_context import Parent, Turn, advance, adverse, contact, intact, parent
from .cl_leg import Leg, classify
from .cutoffs import bar_deadline, due
from .events import Event, InputError, Quote
from .evidence import digest
from .fingerprints import _snapshot as snapshot_event
from .funding import _snapshot
from .grids import WIDTHS
from .intents import Result, Signal
from .jea_a import Panel
from .journal import RecoveryError
from .simulation import Simulator


POLICIES = ("CL-A", "CL-B")


@dataclass(frozen=True, slots=True)
class Opportunity:
    """One immutable step. A failed A test keeps its gap evidence in leg."""

    parent: Parent
    deadline_ms: int
    stage: str
    turn: Turn | None = None
    leg: Leg | None = None
    reason: str = ""

    @property
    def number(self):
        # One new impulse per H4 confirmation slot, independent of admission.
        return self.parent.bar.slot + 1

    @property
    def choice(self) -> str | None:
        if self.stage != "decision":
            return None
        return "neither" if self.reason else self.leg.branch

    def signal(self) -> Signal:
        if self.choice not in POLICIES:
            raise InputError("unavailable-cl-signal")
        end = bar_deadline(self.choice, self.turn.confirmation, parent_end_ms=self.parent.bar.end_ms)
        return Signal(self.number, self.parent.side, self.leg.u, self.parent.target,
                      min(end, self.deadline_ms), limit=self.leg.limit, watch_ms=self.leg.watch_ms,
                      parent_ms=self.parent.bar.published_ms, frame="M15")


@dataclass(slots=True)
class _Detector:
    """Only publications and the schedule enter this state machine."""

    panel: Panel
    breaks: tuple[int, ...]
    hours: list[Bar] = field(default_factory=list)
    quarters: list[Bar] = field(default_factory=list)
    quotes: list[Quote] = field(default_factory=list)
    keys: set[str] = field(default_factory=set)
    watch: Opportunity | None = None

    def _record(self, events, stage, **changes):
        item = replace(self.watch, stage=stage, **changes)
        self.watch = None if stage == "decision" else item
        events.append(item)

    def _quote(self, q, events):
        self.quotes.append(q)
        w = self.watch
        if not w:
            return
        p = w.parent
        if (q.bid - p.target) * p.sign >= 0:
            self._record(events, "decision", reason="target-spent")
        elif not w.turn and (q.bid - p.near) * p.sign <= 0:
            t = contact(p, q, tuple(self.quarters), tuple(self.quotes))
            if t.reason:
                self._record(events, "decision", turn=t, reason=t.reason)
            elif t.start_ms + WIDTHS["M15"] > w.deadline_ms:
                self._record(events, "decision", turn=t, reason="incomplete-contact")
            else:
                self._record(events, "contact", turn=t)

    def _parent(self, bar, event, events):
        self.hours.append(bar)
        if bar.end_ms <= self.panel.funded_ms:
            return
        history = tuple(self.hours)
        p = parent(history, tuple(self.quotes))
        if self.watch and (p or not intact(self.watch.parent, history)):
            self._record(events, "decision", reason="replacement" if p else "lost-context")
        if p is None:
            return
        if p.key in self.keys:
            raise InputError("repeated-cl-impulse")
        self.keys.add(p.key)
        end = min(p.deadline_ms, self.panel.partition.last_entry_ms,
                  next((t for t in self.breaks if t >= bar.end_ms), self.panel.partition.end_ms))
        self.watch = Opportunity(p, end, "arm")
        reason = p.reason or ("deadline" if due(event, end) else "")
        if reason:
            self._record(events, "decision", reason=reason)
        else:
            events.append(self.watch)

    def _child(self, bar, events):
        self.quarters.append(bar)
        w = self.watch
        if not w or not w.turn or bar.start_ms < w.turn.start_ms:
            return
        t = advance(w.parent, w.turn, tuple(self.quarters))
        if t.reason:
            self._record(events, "decision", turn=t, reason=t.reason)
        elif t.confirmation:
            bars = tuple(b for b in self.quarters if b.start_ms >= t.start_ms)
            leg = classify(bars, tuple(self.quotes), w.parent.side)
            self._record(events, "decision", turn=t, leg=leg, reason=leg.reason)
        elif t != w.turn:
            self._record(events, "sweep", turn=t)

    def observe(self, publication: Publication) -> tuple[Opportunity, ...]:
        event = publication.step.event
        events = []
        if self.watch and due(event, self.watch.deadline_ms):
            self._record(events, "decision", reason="deadline")
        if type(event) is Quote and event.tradeable:
            self._quote(event, events)
        # S06 orders all H4 proofs before M15 on a common watermark.
        for bar in publication.bars:
            if bar.frame == "H4":
                self._parent(bar, event, events)
            else:
                self._child(bar, events)
        # A late proof can publish c and a later close through the H4
        # edge together. Preserve the route at c, then cancel before claim.
        for item in tuple(events):
            if item.choice in POLICIES and _lost_edge(item, publication.bars):
                events.append(replace(item, stage="cancel", reason="parent-edge"))
        if due(event, self.panel.funded_ms):
            for history in (self.hours, self.quarters):
                if len(history) < 120 or history[119].end_ms > self.panel.funded_ms:
                    raise InputError("insufficient-cl-history")
        return tuple(events)

    def invalidates(self, pending, previous, bars, waiting):
        # A single delayed proof can release multiple closes. A temporary
        # loss of context cannot be repaired by the last close in that batch.
        if any(not intact(pending.parent, tuple(self.hours[:n]))
               for n in range(previous + 1, len(self.hours) + 1)):
            return True
        return waiting and _lost_edge(pending, bars)


def _lost_edge(item, bars):
    return any(b.frame == "M15" and b.start_ms >= item.leg.watch_ms
               and adverse(item.parent, b) for b in bars)


@dataclass(frozen=True, slots=True)
class Receipt:
    funded: bool
    events: tuple[Opportunity, ...]
    execution: Result

    @property
    def update(self):
        return self.execution.update


class Candidate:
    """Run one policy and cost cell. Every receipt also exposes the common chart."""

    def __init__(self, panel: Panel, policy: str, profile: str):
        if type(panel) is not Panel or type(policy) is not str or policy not in POLICIES:
            raise InputError("invalid-cl-plan")
        self._panel = panel = _snapshot(panel)
        self._policy, self._profile = policy, profile
        params = dict(sessions=panel.sessions, frames=("H4", "M15"), known_ms=panel.known_ms,
                      max_gap_ms=panel.max_gap_ms)
        self._chart = Chart(**params)
        self._sim = Simulator(policy, profile, partition=panel.partition, **params)
        breaks = tuple(a.end_ms for a, b in zip(panel.sessions, panel.sessions[1:])
                       if a.end_ms < b.start_ms)
        self._detector = _Detector(panel, breaks)
        self._pending: Opportunity | None = None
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
            raise InputError("inactive-cl")
        try:
            return _snapshot(self._deliver(snapshot_event(event)))
        except (InputError, RecoveryError):
            self._halted = True
            raise

    def _deliver(self, event):
        before, prior = self.state, self.active
        if before.held and due(event, self._panel.partition.end_ms):
            result = self._sim.push(event)
            _verify_transition(self._sim, result, before, prior, self._profile)
            return Receipt(True, (), result)
        publication = self._chart.push(event)
        if publication is None:
            return None
        event = publication.step.event
        previous = len(self._detector.hours)
        events = self._detector.observe(publication)
        # Branch selection is final before consulting the book. Retain the
        # choice even if S08 blocks it or the first activation quote fails.
        cancelled = {o.number for o in events if o.stage == "cancel"}
        selected = tuple(o for o in events if o.choice == self._policy and o.number not in cancelled)
        invalid = bool(self._pending and self._detector.invalidates(
            self._pending, previous, publication.bars, before.waiting is not None))
        signals = tuple(o.signal() for o in selected)
        result = self._sim.push(event, signals=signals, invalidated=invalid)
        if result.publication != publication:
            raise InputError("divergent-cl-publication")
        _verify_transition(self._sim, result, before, prior, self._profile)
        if not self.state.occupied or self.state.held:
            self._pending = None
        elif result.selected is not None:
            self._pending = next(o for o in selected if o.number == result.selected)
        return Receipt(due(event, self._panel.funded_ms), events, result)

    def finish(self):
        if self.halted or self._finished:
            raise InputError("inactive-cl")
        try:
            self._chart.require_complete()
            self._sim.require_complete()
            if self._detector.watch:
                raise InputError("unclassified-cl-impulse")
            self._finished = True
            return self.state
        except InputError:
            self._halted = True
            raise
