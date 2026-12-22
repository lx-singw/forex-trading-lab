"""S18. Weekly or London recovery and a single market decision in F4."""

from dataclasses import dataclass

from . import mayne_london, mayne_week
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


LONDON = mayne_london.POLICIES
POLICIES = ("TM-A", *LONDON)
Path = mayne_week.Path | mayne_london.Path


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
    """One independent study cell. Warmup publishes evidence without orders."""

    def __init__(self, study: Study, policy: str, profile: str):
        if type(study) is not Study or type(policy) is not str or policy not in POLICIES:
            raise InputError("invalid-f4-plan")
        self._study = study = _snapshot(study)
        self._policy, self._profile = policy, profile
        weekly = policy == "TM-A"
        params = dict(sessions=study.sessions, known_ms=study.known_ms,
                      frames=("D1", "TM_W1" if weekly else "M15"),
                      holidays=study.holidays, max_gap_ms=study.max_gap_ms)
        self._chart = Chart(**params)
        self._sim = Simulator(policy, profile, partition=study.partition, **params)
        self._register = (mayne_week if weekly else mayne_london).Register(study)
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
            raise InputError("inactive-f4")
        try:
            return _snapshot(self._deliver(snapshot_event(event)))
        except (InputError, RecoveryError):
            self._halted = True
            raise

    def _deliver(self, event):
        before, prior = self.state, self.active
        if before.held and due(event, prior.end_ms):
            # S08 records an unresolved close without using a later quote.
            result = self._sim.push(event)
            _verify_transition(self._sim, result, before, prior, self._profile)
            return Receipt(True, (), result)
        pub = self._chart.push(event)
        if pub is None:
            return None
        event = pub.step.event
        funded = due(event, self._study.funded_ms)
        veto = ""
        if (self._attempt and type(event) is Quote and event.tradeable
                and not due(event, prior.signal.expires_ms)):
            veto = self._attempt.veto(self._policy, event)
        events = self._register.observe(pub)
        offers = [(p, s) for p in events if (s := p.proposal(self._policy))]
        if offers and not funded:
            raise InputError("unfunded-f4-offer")
        result = self._sim.push(event, signals=tuple(s for _, s in offers), price_veto=bool(veto))
        if result.publication != pub:
            raise InputError("divergent-publication")
        _verify_transition(self._sim, result, before, prior, self._profile)
        if result.update.state.waiting is None:
            self._attempt = None
        elif result.selected is not None:
            self._attempt = next(p for p, s in offers if s.origin == result.selected)
        return Receipt(funded, events, result, veto)

    def finish(self):
        if self.halted or self._finished:
            raise InputError("inactive-f4")
        try:
            self._chart.require_complete()
            self._register.require_complete()
            self._sim.require_complete()
            if self._attempt or (self._policy in LONDON and self.state.carry):
                raise InputError("incomplete-f4")
            self._finished = True
            return self.state
        except InputError:
            self._halted = True
            raise
