"""P23-S16. Independent simulated execution of one Inter Equity policy."""

from dataclasses import dataclass

from .chart import Chart
from .checkpoint import _verify_transition
from .cutoffs import due
from .events import Event, InputError
from .evidence import digest
from .fingerprints import _snapshot as snapshot_event
from .funding import _snapshot
from .ie_path import POLICIES, Path, Register, _expired
from .intents import Result
from .jea_a import Panel
from .journal import RecoveryError
from .simulation import Simulator


@dataclass(frozen=True, slots=True)
class Receipt:
    funded: bool
    events: tuple[Path, ...]
    execution: Result

    @property
    def update(self):
        return self.execution.update


class Candidate:
    """Consume one opportunity per origin even if the only slot is occupied."""

    def __init__(self, panel: Panel, policy: str, profile: str):
        if type(panel) is not Panel or type(policy) is not str or policy not in POLICIES:
            raise InputError("invalid-ie-plan")
        self._panel = panel = _snapshot(panel)
        self._policy, self._profile = policy, profile
        params = dict(sessions=panel.sessions, frames=("H4", "H1", "M15"),
                      known_ms=panel.known_ms, max_gap_ms=panel.max_gap_ms)
        self._chart = Chart(**params)
        self._sim = Simulator(policy, profile, partition=panel.partition, **params)
        self._register = Register(panel)
        self._decision_window = None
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
            raise InputError("inactive-ie")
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
        event = pub.step.event
        if self._decision_window:
            _expired(event, *self._decision_window)
        events = self._register.observe(pub)
        candidates = {p.number: p for p in events if self._policy in p.triggers}
        signals = tuple(p.proposal(self._policy) for p in candidates.values())
        result = self._sim.push(event, signals=signals)
        if result.publication != pub:
            raise InputError("divergent-publication")
        if result.selected is not None:
            limits = candidates[result.selected].deadlines(self._policy)
            _expired(event, *limits)
            self._decision_window = limits
        if self.state.waiting is None:
            self._decision_window = None
        _verify_transition(self._sim, result, before, prior, self._profile)
        return Receipt(due(event, self._panel.funded_ms), events, result)

    def finish(self):
        if self.halted or self._finished:
            raise InputError("inactive-ie")
        try:
            self._chart.require_complete()
            self._sim.require_complete()
            if self._register.pending or self._decision_window:
                raise InputError("incomplete-ie")
            self._finished = True
            return self.state
        except InputError:
            self._halted = True
            raise
