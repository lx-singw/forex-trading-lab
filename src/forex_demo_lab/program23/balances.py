"""Exact account snapshots and UTC risk days for P23 invented funding tests."""

from dataclasses import dataclass, replace
from fractions import Fraction

from .events import InputError, integer
from .sizing import Costs, Size

DAY_MS = 86_400_000
CAPITAL = Fraction(10_000)
ZERO = Fraction(0)


@dataclass(frozen=True, slots=True)
class Plan:
    """Already translated executable EURUSD prices, in absolute integer points."""

    origin: int
    side: str
    entry: int
    stop: int
    split: bool = False
    weight: Fraction | int = 1
    cap_steps: int = 100

    def __post_init__(self):
        for value in (self.origin, self.entry, self.stop, self.cap_steps):
            integer(value, minimum=1)
        if type(self.side) is not str or self.side not in ("buy", "sell"):
            raise InputError("invalid-side")
        if self.sign * (self.entry - self.stop) <= 0:
            raise InputError("invalid-stop")
        if (type(self.split) is not bool or self.cap_steps > 100
                or type(self.weight) not in (int, Fraction) or not 0 < self.weight <= 1):
            raise InputError("invalid-constraints")

    @property
    def sign(self) -> int:
        return 1 if self.side == "buy" else -1


@dataclass(frozen=True, slots=True)
class Commitment:
    """One frozen size. Zero held denotes an unfilled reservation."""

    plan: Plan
    size: Size
    held: int = 0

    @property
    def margin(self) -> Fraction:
        return self.size.margin * (self.held or self.size.steps) / self.size.steps


@dataclass(frozen=True, slots=True)
class Account:
    """Funding plus cumulative flows. All money is USD, all volumes count 0.01 lots."""

    day: int
    peak_ms: int
    last_mark_ms: int | None = None
    waiting: int | None = None
    commitment: Commitment | None = None
    gross: Fraction = ZERO
    fees: Fraction = ZERO
    carry: Fraction = ZERO
    equity: Fraction | None = CAPITAL
    reference: Fraction = CAPITAL
    paused: bool = False
    pauses: int = 0
    incidents: tuple[str, ...] = ()
    peak: Fraction = CAPITAL
    max_drawdown: Fraction = ZERO
    max_drawdown_ms: int | None = None
    longest_drawdown_ms: int = 0
    last_recovery_ms: int | None = None

    @property
    def cash(self) -> Fraction:
        return CAPITAL + self.gross - self.fees - self.carry

    @property
    def drawdown(self) -> Fraction | None:
        return None if self.equity is None else 1 - self.equity / self.peak

    @property
    def held(self) -> int:
        return self.commitment.held if self.commitment else 0

    @property
    def reserved(self) -> int:
        return self.commitment.size.steps if self.commitment and not self.held else 0

    @property
    def stop(self) -> int | None:
        return self.commitment.plan.stop if self.held else None

    @property
    def margin(self) -> Fraction:
        return self.commitment.margin if self.commitment else ZERO

    @property
    def reserved_fee(self) -> Fraction:
        return self.commitment.size.entry_fee if self.reserved else ZERO

    @property
    def reserved_risk(self) -> Fraction:
        return self.commitment.size.risk if self.reserved else ZERO

    @property
    def unpaid_exit_fee(self) -> Fraction:
        if not self.held:
            return ZERO
        allocation = self.commitment.size
        return allocation.entry_fee * self.held / allocation.steps

    @property
    def free(self) -> Fraction | None:
        return None if self.equity is None else self.equity - self.margin - self.reserved_fee

    @property
    def occupied(self) -> bool:
        return self.waiting is not None or self.commitment is not None


def incident(state: Account, reason: str) -> Account:
    if reason in state.incidents:
        return state
    return replace(state, incidents=state.incidents + (reason,))


def mark(state: Account, at_ms: int, equity: Fraction) -> Account:
    """One supported liquidation value after all capped fills on this observation."""
    integer(at_ms)
    if (type(equity) is not Fraction or state.equity is None
            or at_ms // DAY_MS != state.day or at_ms < state.peak_ms
            or state.last_mark_ms is not None and at_ms < state.last_mark_ms):
        raise InputError("invalid-mark")
    hit = equity * 100 <= state.reference * 99
    paused = state.paused or hit
    recovered = equity >= state.peak and state.equity < state.peak
    duration = at_ms - state.peak_ms if equity < state.peak or recovered else 0
    peak = max(state.peak, equity)
    loss = 1 - equity / peak
    state = replace(
        state, equity=equity, last_mark_ms=at_ms,
        paused=paused, pauses=state.pauses + int(hit and not state.paused),
        peak=peak, peak_ms=at_ms if equity == peak else state.peak_ms,
        max_drawdown=max(loss, state.max_drawdown),
        max_drawdown_ms=at_ms if loss > state.max_drawdown else state.max_drawdown_ms,
        longest_drawdown_ms=max(state.longest_drawdown_ms, duration),
        last_recovery_ms=at_ms if recovered else state.last_recovery_ms,
    )
    if paused and not state.held:
        state = replace(state, waiting=None, commitment=None)
    if equity <= 0:
        state = incident(state, "nonpositive-equity")
    if state.held and equity < state.margin:
        state = incident(state, "margin-deficit")
    return state


@dataclass(frozen=True, slots=True)
class Boundary:
    """Day is the newly opened UTC day. Charge belongs to the elapsed weekday."""

    day: int
    origin: int | None
    held: int
    reference: Fraction
    carry: Fraction
    equity: Fraction
    paused: bool


def advance(state: Account, day: int, rates: Costs) -> tuple[Account, tuple[Boundary, ...]]:
    """Apply each due midnight once using the last supported pre-gap, pre-debit mark."""
    integer(day)
    if state.equity is None or not 0 <= day - state.day <= 4096:
        raise InputError("unsupported-day-transition")
    records = []
    for current in range(state.day + 1, day + 1):
        weekday = (current - 1 + 3) % 7  # UTC day zero was Thursday.
        multiplier = (1, 1, 3, 1, 1, 0, 0)[weekday]
        debit = ZERO
        origin = None
        if state.held:
            plan = state.commitment.plan
            origin = plan.origin
            rate = rates.long if plan.side == "buy" else rates.short
            debit = rate * multiplier * state.held / 100
        reference = state.equity
        state = replace(state, day=current, reference=reference, paused=False,
                        carry=state.carry + debit)
        state = mark(state, current * DAY_MS, reference - debit)
        records.append(Boundary(current, origin, state.held, reference, debit,
                                state.equity, state.paused))
    return state, tuple(records)
