"""S20. One EURUSD limit account, with a common chart and optional peer filter."""

from dataclasses import dataclass

from .chart import Chart
from .checkpoint import _verify_transition
from .cutoffs import due
from .events import Event, InputError
from .evidence import digest
from .fingerprints import _snapshot as snapshot_event
from .funding import _snapshot
from .intents import Result
from .journal import RecoveryError
from .raid_peer import Observer, Peer, Verdict
from .raid_shift import POLICIES, Path, Register
from .silver import Study
from .simulation import Simulator


@dataclass(frozen=True, slots=True)
class Receipt:
    funded: bool
    events: tuple[Path, ...]
    execution: Result
    peer: Verdict | None = None

    @property
    def update(self):
        return self.execution.update


class Candidate:
    """A0 relaxes strength only. H can only remove an existing A offer."""

    def __init__(self, study: Study, policy: str, profile: str, *, peer: Peer = Peer()):
        if (type(study) is not Study or type(policy) is not str or policy not in POLICIES
                or type(peer) is not Peer):
            raise InputError("invalid-raid-plan")
        self._study = study = _snapshot(study)
        self._policy, self._profile = policy, profile
        params = dict(sessions=study.sessions, frames=("D1", "M5"), known_ms=study.known_ms,
                      holidays=study.holidays, max_gap_ms=study.max_gap_ms)
        self._chart = Chart(**params)
        self._sim = Simulator(policy, profile, partition=study.partition, **params)
        self._register = Register(study)
        self._peer = None
        if policy == "ICT-H":
            self._peer = Observer(_snapshot(peer), Chart(**params, symbols=("GBPUSD",)),
                                  self._chart.definition_digest)
        self._pending: list[Path] = []
        self._audit: dict[int, Verdict] = {}
        self._coverage_issue = ""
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
            raise InputError("inactive-raid")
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
        events = self._register.observe(pub)
        funded = due(event, self._study.funded_ms)
        signals, verdict = [], None
        for path in events:
            signal = path.proposal("ICT-A" if self._peer else self._policy)
            if not signal:
                continue
            if not funded or path.n.order != event.order:
                raise InputError("mistimed-raid")
            if self._peer:
                if verdict:
                    raise InputError("multiple-raid-decisions")
                verdict = self._peer.decide(path)
                if verdict.status == "unknown":
                    self._pending.append(path)
                if not verdict.admitted:
                    continue
            signals.append(signal)
        result = self._sim.push(event, signals=tuple(signals))
        if result.publication != pub:
            raise InputError("divergent-publication")
        _verify_transition(self._sim, result, before, prior, self._profile)
        return Receipt(funded, events, result, verdict)

    def finish(self):
        if self.halted or self._finished:
            raise InputError("inactive-raid")
        try:
            self._chart.require_complete()
            self._register.require_complete()
            self._sim.require_complete()
            if self.state.carry:
                raise InputError("unexpected-raid-carry")
            # An unconfirmed claim is never reopened. Diagnose the missing
            # proof only after the primary account is closed and reconciled.
            for path in self._pending:
                status = self._peer.decide(path, audit=True)
                if status.status not in ("unknown", "late"):
                    raise InputError("retroactive-peer-proof")
                self._audit[path.number] = status
            if self._peer:
                self._coverage_issue = self._peer.coverage()
            self._finished = True
            return self.state
        except InputError:
            self._halted = True
            raise

    def audit(self, number):
        if not self._finished:
            raise InputError("unfinished-raid")
        return _snapshot(self._audit.get(number))

    @property
    def coverage_issue(self):
        if not self._finished:
            raise InputError("unfinished-raid")
        return self._coverage_issue
