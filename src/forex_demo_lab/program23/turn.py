"""S21. Execute ICT-F at M or CL-C at c on a single synthetic EURUSD account."""

from dataclasses import dataclass

from . import cameron, ict_breaker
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
from .silver import Study
from .simulation import Simulator


@dataclass(frozen=True, slots=True)
class Receipt:
    funded: bool
    events: tuple[cameron.Path | ict_breaker.Path, ...]
    execution: Result

    @property
    def update(self):
        return self.execution.update


class Candidate:
    """Only the CL-C reservation can lose an hourly context after confirmation."""

    def __init__(self, panel: Panel | Study, policy: str, profile: str):
        if type(policy) is not str or not (
                policy == "CL-C" and type(panel) is Panel
                or policy == "ICT-F" and type(panel) is Study):
            raise InputError("invalid-turn-plan")
        self._panel = panel = _snapshot(panel)
        self._policy, self._profile = policy, profile
        params = dict(sessions=panel.sessions, known_ms=panel.known_ms,
                      max_gap_ms=panel.max_gap_ms)
        if policy == "CL-C":
            params.update(frames=("H1", "M5"))
            self._register = cameron.Register(panel)
        else:
            params.update(frames=("D1", "M5"), holidays=panel.holidays)
            self._register = ict_breaker.Register(panel)
        self._chart = Chart(**params)
        self._sim = Simulator(policy, profile, partition=panel.partition, **params)
        self._pending: cameron.Path | None = None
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
            raise InputError("inactive-turn")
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
        previous = len(self._register.hours) if self._pending else None
        events = self._register.observe(pub)
        funded = due(event, self._panel.funded_ms)
        offers = tuple(s for p in events if (s := p.proposal()))
        if offers and not funded:
            raise InputError("unfunded-turn-offer")
        invalid = bool(self._pending and self._register.invalidates(self._pending, previous))
        result = self._sim.push(event, signals=offers, invalidated=invalid)
        if result.publication != pub:
            raise InputError("divergent-publication")
        _verify_transition(self._sim, result, before, prior, self._profile)
        if self._policy == "CL-C":
            if not self.state.occupied or self.state.held:
                self._pending = None
            elif result.selected is not None:
                self._pending = next(p for p in events if p.number == result.selected
                                     and p.proposal())
        return Receipt(funded, events, result)

    def finish(self):
        if self.halted or self._finished:
            raise InputError("inactive-turn")
        try:
            self._chart.require_complete()
            self._register.require_complete()
            self._sim.require_complete()
            if self._pending or self._policy == "ICT-F" and self.state.carry:
                raise InputError("incomplete-turn")
            self._finished = True
            return self.state
        except InputError:
            self._halted = True
            raise
