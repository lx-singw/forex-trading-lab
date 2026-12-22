"""S24. One TM-C account for independent failures of the shared H4 origins."""

from dataclasses import dataclass

from .chart import Chart
from .checkpoint import _verify_transition
from .cutoffs import due
from .events import Event, InputError
from .evidence import digest
from .fingerprints import _snapshot as snapshot_event
from .funding import _snapshot
from .intents import Result
from .jea_a import Panel
from .journal import RecoveryError
from .mayne_failure import Failure, Register
from .mayne_map import Origin
from .simulation import Simulator


@dataclass(frozen=True, slots=True)
class Receipt:
    funded: bool
    events: tuple[Origin | Failure, ...]
    execution: Result

    @property
    def update(self):
        return self.execution.update


class Candidate:
    """Keep raw failures visible even while a different origin owns the slot."""

    def __init__(self, panel: Panel, profile: str):
        if type(panel) is not Panel:
            raise InputError("invalid-failure-plan")
        self._panel = panel = _snapshot(panel)
        self._profile = profile
        params = dict(sessions=panel.sessions, known_ms=panel.known_ms,
                      max_gap_ms=panel.max_gap_ms, frames=("H4", "M15", "M5"))
        self._detector = Register(panel)
        self._chart = Chart(**params)
        self._sim = Simulator("TM-C", profile, partition=panel.partition, **params)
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
            raise InputError("inactive-failure")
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
        funded = due(pub.step.event, self._panel.funded_ms)
        offers = [(item.origin, signal) for item in events if isinstance(item, Failure)
                  and (signal := item.proposal())]
        if offers and not funded:
            raise InputError("unfunded-failure")
        # Map emits at most one J per direction and a single F cannot
        # close both up and down. Independently check the full key against
        # the S08 selection. A rejected winner still consumes the event.
        winner = None
        if offers and not before.occupied:
            winner = min((o for o, _ in offers),
                         key=lambda o: (o.published_ms, o.j.start_ms, o.key)).number
        result = self._sim.push(event, signals=tuple(s for _, s in offers))
        if result.selected != winner:
            raise InputError("wrong-failure-priority")
        if result.publication != pub:
            raise InputError("divergent-publication")
        _verify_transition(self._sim, result, before, prior, self._profile)
        return Receipt(funded, events, result)

    def finish(self):
        if self.halted or self._finished:
            raise InputError("inactive-failure")
        try:
            self._chart.require_complete()
            self._sim.require_complete()
            self._detector.require_complete()
            self._finished = True
            return self.state
        except InputError:
            self._halted = True
            raise
