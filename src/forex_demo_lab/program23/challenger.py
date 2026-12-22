"""S25 paired hourly challengers. Synthetic quotes only, with no external execution."""

from dataclasses import dataclass, replace

from .balances import Plan as Initial, ZERO
from .bars import Bar
from .challenger_native import Amendment, PROTECTED, Reference, protect
from .challengers import POLICIES, VOTES, read
from .chart import Chart
from .checkpoint import _verify_transition
from .controls import ControlPlan, Controls, Decision, Observation
from .cutoffs import due
from .events import InputError, Quote, integer
from .evidence import digest
from .funding import _snapshot
from .grids import build_grids
from .hourly import HISTORY, HOUR
from .simulation import Simulator
from .sizing import costs


@dataclass(frozen=True, slots=True, kw_only=True)
class Plan(ControlPlan):
    def __post_init__(self):
        if type(self.policy) is not str or self.policy not in POLICIES:
            raise InputError("invalid-challenger-policy")
        ControlPlan(policy="C00", profile=self.profile, sessions=self.sessions,
                    known_ms=self.known_ms, funded_ms=self.funded_ms,
                    partition=self.partition, max_gap_ms=self.max_gap_ms)


@dataclass(frozen=True, slots=True)
class Receipt(Observation):
    native_move: Amendment | None
    common_move: Amendment | None


@dataclass(frozen=True, slots=True, kw_only=True)
class _Tightened(Initial):
    """Residual protection only. S07 rejects this type for a new commitment."""

    original: int

    def __post_init__(self):
        Initial(self.origin, self.side, self.entry, self.original)
        integer(self.stop, minimum=1)
        if (self.split or self.weight != 1 or self.cap_steps != 100
                or not 0 < self.sign * (self.stop - self.entry) < 2 * abs(self.entry - self.original)):
            raise InputError("invalid-residual-plan")


def _append(history, q, slot):
    start = slot.start_ms
    bar = history.get(start)
    if not bar:
        history[start] = Bar(symbol="EURUSD", frame="H1", start_ms=start, end_ms=start + HOUR,
                             slot=slot.slot, open=q.bid, high=q.bid, low=q.bid, close=q.bid,
                             published_ms=start + HOUR, order=q.order, count=1)
    else:
        history[start] = replace(bar, high=max(q.bid, bar.high), low=min(q.bid, bar.low),
                                 close=q.bid, count=bar.count + 1)


class Challenger(Controls):
    """Reuse S10 admission, chart proof, price veto, redelivery and finality."""

    def __init__(self, plan: Plan):
        if type(plan) is not Plan:
            raise InputError("invalid-challenger-plan")
        self._plan = plan = _snapshot(plan)
        self._chart = Chart(plan.sessions, ("H1",), known_ms=plan.known_ms,
                            max_gap_ms=plan.max_gap_ms)
        grid, _ = build_grids(plan.sessions, ("H1",), plan.known_ms, ())
        self._slots = {b.start_ms: b for b in grid}
        self._native = Reference(plan)
        self._cash = None
        self._sim = Simulator(plan.policy, plan.profile, sessions=plan.sessions, frames=("H1",),
                              known_ms=plan.known_ms, partition=plan.partition,
                              max_gap_ms=plan.max_gap_ms)
        self._history, self._source, self._received = [], {}, {}
        self._busy = set()
        self._warm = self._count = 0
        self._halted = self._finished = False
        self._previous = None
        self._basis = ZERO

    def fingerprint(self):
        return digest((super().fingerprint(), self._received, self._count, self._previous,
                       self._basis, self._native.basis, self._native.moved))

    def _vote_tick(self, q):
        # 113 validates the unmodified source and then prices on receipt.
        previous = self._previous
        if (q.receipt_error_ms or q.receipt_ms - q.source_ms > 2000
                or not 946684800000 <= q.source_ms <= q.receipt_ms <= 4102444800000
                or self._count >= 20000 or previous and q.source_ms == previous.source_ms
                and (q.bid, q.ask) != (previous.bid, previous.ask)):
            raise InputError("invalid-vote-observation")
        self._previous = q
        self._count += 1
        floor = 12 if self._plan.profile == "adverse" else 0
        return replace(q, source_ms=q.receipt_ms, ask=max(q.ask, q.bid + floor))

    def _tick(self, q, before):
        if q.source_error_ms:
            raise InputError("unsupported-native-clock")
        start = q.source_ms // HOUR * HOUR
        slot = self._slots[start]
        if start not in self._source and start >= self._plan.funded_ms:
            if before.held or before.reserved or (
                    before.waiting is not None and before.waiting != slot.slot):
                self._busy.add(start)
        history = self._source
        if self._plan.policy in VOTES:
            _append(self._source, q, slot)
            q = self._vote_tick(q)
            start = q.source_ms // HOUR * HOUR
            slot = self._slots.get(start)
            if not slot or slot.exclusion:
                raise InputError("unsupported-receipt-hour")
            history = self._received
        reading = None
        if start >= self._plan.funded_ms and start not in history and history:
            reading = read(tuple(history.values())[-HISTORY:], self._plan.policy)
        _append(history, q, slot)
        if start < self._plan.funded_ms:
            return None, None
        return self._native.push(q, reading), reading

    def _decision(self, bar, event, before):
        self._history.append(bar)
        reading = read(tuple(self._history[-HISTORY:]), self._plan.policy)
        following = self._slots.get(bar.end_ms)
        deadline = min(bar.end_ms + HOUR, self._plan.partition.last_entry_ms)
        if bar.end_ms <= self._plan.funded_ms:
            self._warm += 1
        if bar.end_ms < self._plan.funded_ms:
            reason = "context"
        elif reading.count < HISTORY:
            reason = "warmup"
        elif not reading.side:
            reason = reading.reason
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

    def _amend(self, result):
        update = result.update
        state, q = update.state, update.step.event
        if update.entered:
            self._basis = state.carry
        if (not state.held or type(q) is not Quote or not q.tradeable
                or isinstance(state.commitment.plan, _Tightened)):
            return result, None
        p = state.commitment.plan
        terms = result.active.terms
        move = protect(q, costs(self._plan.profile), p.origin, p.sign, p.entry, p.stop,
                       terms.target, state.held, state.carry - self._basis, grid=True)
        if not move:
            return result, None
        # Atomic post-fill change to both S07 and S08 views. Keep the original
        # frozen size, opening risk, target, clocks and all cash flows intact.
        amended = _Tightened(p.origin, p.side, p.entry, move.new_stop, original=p.stop)
        after = replace(state, commitment=replace(state.commitment, plan=amended))
        active = replace(result.active, terms=replace(terms, plan=amended),
                         effective_ms=q.receipt_bounds[1])
        result = replace(result, active=active, update=replace(update, state=after),
                         actions=result.actions + ("amend",))
        self._sim._book._state, self._sim._ticket = _snapshot((after, active))
        _verify_transition(self._sim, result, result.before, result.prior, self._plan.profile)
        return result, move

    def _deliver(self, event):
        row = super()._deliver(event)
        if row is None:
            return None
        result, move = row.execution, None
        if self._plan.policy in PROTECTED and not self.halted:
            result, move = self._amend(result)
        return Receipt(row.publication, row.funded, row.native, row.opening, row.decisions,
                       result.update, result, self._native.last_move if row.native else None, move)
