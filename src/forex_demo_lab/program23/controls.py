"""P23-S10 paired synthetic CASH and C00, from ordered observations only."""

from dataclasses import dataclass, replace

from .balances import Account
from .bars import Bar, Publication
from .chart import Chart
from .checkpoint import _verify_transition
from .civil import Session
from .cutoffs import Partition, due
from .events import Event, InputError, Quote, integer
from .evidence import digest
from .fingerprints import _snapshot as snapshot_event
from .funding import Book, Update, _snapshot
from .grids import build_grids
from .hourly import HISTORY, HOUR, Reading, cross
from .intents import Result, Signal
from .journal import RecoveryError
from .native_hour import Native, NativeStep
from .simulation import Simulator
from .sizing import costs


@dataclass(frozen=True, slots=True, kw_only=True)
class ControlPlan:
    policy: str
    profile: str
    sessions: tuple[Session, ...]
    known_ms: int
    funded_ms: int
    partition: Partition
    max_gap_ms: int | None = None

    def __post_init__(self):
        integer(self.funded_ms, minimum=0)
        costs(self.profile)
        if (type(self.policy) is not str or self.policy not in ("CASH", "C00")
                or type(self.partition) is not Partition or self.funded_ms % HOUR
                or type(self.sessions) is not tuple or not self.sessions
                or any(type(s) is not Session for s in self.sessions)
                or not self.sessions[0].start_ms <= self.funded_ms < self.partition.last_entry_ms
                or self.partition.end_ms != self.sessions[-1].end_ms):
            raise InputError("invalid-control-plan")


@dataclass(frozen=True, slots=True)
class Decision:
    reading: Reading
    bar: Bar
    expires_ms: int
    reason: str


@dataclass(frozen=True, slots=True)
class Observation:
    publication: Publication
    funded: bool
    native: NativeStep | None
    opening: Reading | None
    decisions: tuple[Decision, ...]
    update: Update
    execution: Result | None


class Controls:
    """One paired cell. Native openings never supply common account signals."""

    def __init__(self, plan: ControlPlan):
        if type(plan) is not ControlPlan:
            raise InputError("invalid-control-plan")
        self._plan = plan = _snapshot(plan)
        self._chart = Chart(plan.sessions, ("H1",), known_ms=plan.known_ms,
                            max_gap_ms=plan.max_gap_ms)
        grid, _ = build_grids(plan.sessions, ("H1",), plan.known_ms, ())
        self._slots = {b.start_ms: b for b in grid}
        self._native = Native(plan.policy, plan.profile, funded_ms=plan.funded_ms)
        self._cash = self._sim = None
        if plan.policy == "CASH":
            self._cash = Book(plan.profile, funded_ms=plan.sessions[0].start_ms)
        else:
            self._sim = Simulator("C00", plan.profile, sessions=plan.sessions, frames=("H1",),
                                  known_ms=plan.known_ms, partition=plan.partition,
                                  max_gap_ms=plan.max_gap_ms)
        self._history = []
        self._source = {}
        self._busy = set()
        self._warm = 0
        self._halted = False
        self._finished = False

    @property
    def state(self) -> Account:
        return (self._sim or self._cash).state

    @property
    def halted(self):
        return self._halted

    @property
    def active(self):
        return self._sim.active if self._sim else None

    def fingerprint(self) -> str:
        """Bind both price histories and opening occupancy as well as the books."""
        return digest((self._plan, self._chart, self._sim, self._cash, self._native.state,
                       self._history, self._source, self._busy, self._warm,
                       self._halted, self._finished))

    def _tick(self, q, before):
        """Independent native bid aggregation, using only the source clock."""
        if q.source_error_ms:
            raise InputError("unsupported-native-clock")
        start = q.source_ms // HOUR * HOUR
        slot = self._slots[start]
        reading = None
        bar = self._source.get(start)
        if bar is None:
            if self._sim and start >= self._plan.funded_ms:
                # This quote can close the prior trade before a delayed proof.
                # A pending claim for THIS opening is not prior occupancy.
                if before.held or before.reserved or (
                        before.waiting is not None and before.waiting != slot.slot):
                    self._busy.add(start)
                if self._source:
                    reading = cross(tuple(self._source.values())[-HISTORY:])
            self._source[start] = Bar(
                symbol="EURUSD", frame="H1", start_ms=start, end_ms=start + HOUR,
                slot=slot.slot, open=q.bid, high=q.bid, low=q.bid, close=q.bid,
                published_ms=start + HOUR, order=q.order, count=1)
        else:
            self._source[start] = replace(bar, high=max(q.bid, bar.high), low=min(q.bid, bar.low),
                                          close=q.bid, count=bar.count + 1)
        if start < self._plan.funded_ms:
            return None, None
        return self._native.push(q, reading), reading

    def _decision(self, bar, event, before):
        self._history.append(bar)
        reading = cross(tuple(self._history[-HISTORY:]))
        following = self._slots.get(bar.end_ms)
        deadline = min(bar.end_ms + HOUR, self._plan.partition.last_entry_ms)
        if bar.end_ms <= self._plan.funded_ms:
            self._warm += 1
        if bar.end_ms < self._plan.funded_ms:
            reason = "context"
        elif reading.count < HISTORY:
            reason = "warmup"
        elif not reading.side:
            reason = "no-cross"
        elif not following or following.exclusion:
            reason = "no-next-hour"
        elif due(event, deadline):
            reason = "deadline"
        elif not reading.grid:
            reason = "invalid-distance"
        elif bar.end_ms in self._busy:
            reason = "busy-opening"
        elif before.occupied:
            reason = "busy"
        else:
            reason = "candidate"
        return Decision(reading, bar, deadline, reason)

    def _geometry_veto(self, event, prior):
        """Preserve the reference's symmetric price floor on the common grid."""
        if (prior is None or prior.terms or type(event) is not Quote or not event.tradeable
                or due(event, prior.signal.expires_ms)
                or not event.ready_after(prior.ready_ms) or event.ask - event.bid > 15):
            return False
        slip = costs(self._plan.profile).slip
        distance = prior.signal.anchor
        entry = event.ask + slip if prior.signal.side == "buy" else event.bid - slip
        return distance <= event.ask - event.bid + slip or entry <= 2 * distance

    def push(self, event: Event) -> Observation | None:
        if self._finished or self.halted:
            raise InputError("inactive-control")
        try:
            # Published bars and scheduled closure records also live inside
            # the rolling histories. Never share them with a receipt consumer.
            return _snapshot(self._deliver(event))
        except (InputError, RecoveryError):
            self._halted = True
            raise

    def _deliver(self, event):
        plan = self._plan
        event = snapshot_event(event)
        before = self.state
        prior = self.active
        if before.held and due(event, plan.partition.end_ms):
            # The missed obligation precedes this delivery. S08 substitutes a
            # deadline clock. Neither account may use a later price or proof.
            result = self._sim.push(event)
            self._halted = True
            _verify_transition(self._sim, result, before, prior, plan.profile)
            return Observation(result.publication, True, None, None, (), result.update, result)
        publication = self._chart.push(event)
        if publication is None:
            return None
        event = publication.step.event
        if (event.receipt_bounds[1] > plan.partition.end_ms
                or isinstance(event, Quote) and due(event, plan.partition.end_ms)):
            raise InputError("outside-partition")
        funded = due(event, plan.funded_ms)
        native = opening = None
        if isinstance(event, Quote) and event.tradeable:
            native, opening = self._tick(event, before)
        if self._cash:
            update = self._cash.post(event)
            if update.state.occupied or update.state.equity != 10000 or update.state.cash != 10000:
                raise InputError("cash-drift")
            return Observation(publication, funded, native, None, (), update, None)

        # Native observed partial hours cannot be silently substituted for
        # completed common bars. A final partial can only settle existing risk.
        if any(x.end_ms < plan.partition.end_ms for x in publication.excluded):
            raise InputError("partial-hour-context")
        decisions = []
        signals = ()
        for bar in publication.bars:
            raw = self._source[bar.start_ms]
            if (raw.open, raw.high, raw.low, raw.close, raw.count) != (
                    bar.open, bar.high, bar.low, bar.close, bar.count):
                raise InputError("divergent-hour")
            decision = self._decision(bar, event, before)
            decisions.append(decision)
            if decision.reason == "candidate":
                if signals:
                    raise InputError("overlapping-hours")
                reading = decision.reading
                signals = (Signal(reading.origin, "buy" if reading.side == 1 else "sell",
                                  reading.grid, 0, decision.expires_ms,
                                  parent_ms=bar.end_ms, frame="H1"),)

        result = self._sim.push(event, signals=signals,
                                price_veto=self._geometry_veto(event, prior))
        if result.publication != publication:
            raise InputError("divergent-publication")
        _verify_transition(self._sim, result, before, prior, plan.profile)
        if signals:
            reason = result.update.rejection or ("claim" if result.active else "veto")
            decisions[-1] = replace(decisions[-1], reason=reason)
        self._halted = self._sim.halted
        return Observation(publication, funded, native, opening, tuple(decisions),
                           result.update, result)

    def finish(self) -> NativeStep:
        if self._finished or self.halted:
            raise InputError("inactive-control")
        try:
            self._chart.require_complete()
            if self._sim:
                self._sim.require_complete()
                if self._warm < HISTORY:
                    raise InputError("insufficient-hourly-history")
            final = self._native.finish()
            self._finished = True
            return final
        except InputError:
            self._halted = True
            raise
