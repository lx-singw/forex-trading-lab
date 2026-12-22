"""S22. Fund one M15 continuation account separately from the raw H4 map."""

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
from .mayne_breaker import Breaker, POLICIES, Register
from .mayne_map import Origin
from .simulation import Simulator


@dataclass(frozen=True, slots=True)
class Receipt:
    funded: bool
    events: tuple[Origin | Breaker, ...]
    execution: Result

    @property
    def update(self):
        return self.execution.update


class Candidate:
    """One raw delivery at a time. Funding never feeds back into either chart."""

    def __init__(self, panel: Panel, policy: str, profile: str):
        if type(panel) is not Panel or type(policy) is not str or policy not in POLICIES:
            raise InputError("invalid-breaker-plan")
        self._panel = panel = _snapshot(panel)
        self._policy, self._profile = policy, profile
        params = dict(sessions=panel.sessions, known_ms=panel.known_ms,
                      max_gap_ms=panel.max_gap_ms, frames=("H4", "M15", "M5"))
        self._detector = Register(panel)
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
            raise InputError("inactive-breaker")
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
        signals = tuple(signal for e in events if isinstance(e, Breaker)
                        and (signal := e.proposal(self._policy)))
        result = self._sim.push(event, signals=signals)
        if result.publication != pub:
            raise InputError("divergent-publication")
        _verify_transition(self._sim, result, before, prior, self._profile)
        return Receipt(due(pub.step.event, self._panel.funded_ms), events, result)

    def finish(self):
        if self.halted or self._finished:
            raise InputError("inactive-breaker")
        try:
            self._chart.require_complete()
            self._sim.require_complete()
            self._detector.require_complete()
            self._finished = True
            return self.state
        except InputError:
            self._halted = True
            raise
