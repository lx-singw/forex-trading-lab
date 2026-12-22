"""S19. Execute one delayed ICT-D decision after the second breach closes."""

from dataclasses import dataclass

from .chart import Chart
from .checkpoint import _verify_transition
from .cutoffs import due
from .events import Event, InputError, Quote
from .evidence import digest
from .fingerprints import _snapshot as snapshot_event
from .funding import _snapshot
from .intents import Result
from .journal import RecoveryError
from .silver import Study
from .simulation import Simulator
from .judas_path import Path, Register


@dataclass(frozen=True, slots=True)
class Receipt:
    funded: bool
    events: tuple[Path, ...]
    execution: Result
    veto: str = ""

    @property
    def update(self):
        return self.execution.update


class Candidate:
    """One independent policy and cost profile. The common path never reads cash."""

    def __init__(self, study: Study, profile: str, *, opening_lag_ms: int | None = 0):
        if type(study) is not Study:
            raise InputError("invalid-judas-plan")
        self._study = study = _snapshot(study)
        self._profile = profile
        params = dict(sessions=study.sessions, frames=("D1", "M15", "M5"),
                      known_ms=study.known_ms, holidays=study.holidays,
                      max_gap_ms=study.max_gap_ms)
        self._chart = Chart(**params)
        self._sim = Simulator("ICT-D", profile, partition=study.partition, **params)
        self._register = Register(study, opening_lag_ms)
        self._attempt: Path | None = None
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
            raise InputError("inactive-judas")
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
        veto = ""
        if (self._attempt and type(event) is Quote and event.tradeable
                and not due(event, prior.signal.expires_ms)):
            veto = self._attempt.veto(event)
        events = self._register.observe(pub)
        signals = tuple(s for item in events if (s := item.proposal()))
        funded = due(event, self._study.funded_ms)
        if signals and not funded:
            raise InputError("unfunded-judas-offer")
        result = self._sim.push(event, signals=signals, price_veto=bool(veto))
        if result.publication != pub:
            raise InputError("divergent-publication")
        _verify_transition(self._sim, result, before, prior, self._profile)
        if result.update.state.waiting is None:
            self._attempt = None
        elif result.selected is not None:
            self._attempt = next(p for p in events if p.number == result.selected
                                 and p.proposal())
        return Receipt(funded, events, result, veto)

    def finish(self):
        if self.halted or self._finished:
            raise InputError("inactive-judas")
        try:
            self._chart.require_complete()
            self._register.require_complete()
            self._sim.require_complete()
            if self._attempt or self.state.carry:
                raise InputError("incomplete-judas")
            self._finished = True
            return self.state
        except InputError:
            self._halted = True
            raise
