"""S23. Independent delayed market decisions after an M10 turn or M15 expansion."""

from dataclasses import dataclass

from . import ict_box, jea_slow
from .chart import Chart
from .checkpoint import _verify_transition
from .cutoffs import due
from .events import Event, InputError, Quote
from .evidence import digest
from .fingerprints import _snapshot as snapshot_event
from .funding import _snapshot
from .intents import Result
from .jea_a import Panel
from .jea_d import _MarketSimulator
from .journal import RecoveryError
from .silver import Study
from .simulation import Simulator


Path = jea_slow.Path | ict_box.Path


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
    """One policy, cost profile and immutable synthetic input plan."""

    def __init__(self, panel: Panel | Study, policy: str, profile: str, *,
                 opening_lag_ms: int | None = 0):
        if type(policy) is not str or not (
                policy == "JEA-C" and type(panel) is Panel
                and type(opening_lag_ms) is int and opening_lag_ms == 0
                or policy == "ICT-E" and type(panel) is Study):
            raise InputError("invalid-expansion-plan")
        self._panel = panel = _snapshot(panel)
        self._policy, self._profile = policy, profile
        params = dict(sessions=panel.sessions, known_ms=panel.known_ms,
                      max_gap_ms=panel.max_gap_ms)
        if policy == "JEA-C":
            params.update(frames=("H4", "H1", "M10"))
            self._register = jea_slow.Register(panel)
            # C and D both watch the buffered chart stop in the proof delay.
            # Keep the raw anchor for S08's single spread translation.
            engine = _MarketSimulator
        else:
            params.update(frames=("D1", "M15", "M5"), holidays=panel.holidays)
            self._register = ict_box.Register(panel, opening_lag_ms)
            engine = Simulator
        self._chart = Chart(**params)
        self._sim = engine(policy, profile, partition=panel.partition, **params)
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
        return digest({**vars(self), "_sim": vars(self._sim)})

    def push(self, event: Event) -> Receipt | None:
        if self.halted or self._finished:
            raise InputError("inactive-expansion")
        try:
            return _snapshot(self._deliver(snapshot_event(event)))
        except (InputError, RecoveryError):
            self._halted = True
            raise

    def _veto(self, pub, ticket):
        event = pub.step.event
        end = min(ticket.signal.expires_ms, ticket.liquidate_ms,
                  self._panel.partition.last_entry_ms)
        if due(event, end) or pub.closures:
            return "", False
        if self._policy == "ICT-E":
            if type(event) is Quote and event.tradeable:
                return self._attempt.veto(event), False
            return "", False
        stale, invalid = self._register.veto(self._attempt, pub, ticket.ready_ms)
        if (type(event) is Quote and event.tradeable
                and ticket.signal.veto(self._policy, event, resting=False)):
            return "", invalid
        return "stale-shelf" if stale else "", invalid

    def _deliver(self, event):
        before, prior = self.state, self.active
        if before.held and due(event, prior.end_ms):
            result = self._sim.push(event)
            _verify_transition(self._sim, result, before, prior, self._profile)
            return Receipt(True, (), result)
        pub = self._chart.push(event)
        if pub is None:
            return None
        events = self._register.observe(pub)
        veto, invalid = self._veto(pub, prior) if self._attempt else ("", False)
        signals = tuple(s for p in events if (s := p.proposal()))
        funded = due(pub.step.event, self._panel.funded_ms)
        if signals and not funded:
            raise InputError("unfunded-expansion-offer")
        result = self._sim.push(event, signals=signals, price_veto=bool(veto), invalidated=invalid)
        if result.publication != pub:
            raise InputError("divergent-publication")
        _verify_transition(self._sim, result, before, prior, self._profile)
        if self.state.waiting is None:
            self._attempt = None
        elif result.selected is not None:
            self._attempt = next(p for p in events if p.number == result.selected
                                 and p.proposal())
        return Receipt(funded, events, result, veto)

    def finish(self):
        if self.halted or self._finished:
            raise InputError("inactive-expansion")
        try:
            self._chart.require_complete()
            self._register.require_complete()
            self._sim.require_complete()
            if self._attempt or self._policy == "ICT-E" and self.state.carry:
                raise InputError("incomplete-expansion")
            self._finished = True
            return self.state
        except InputError:
            self._halted = True
            raise
