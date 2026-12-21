"""P23-S10 native hourly tick comparison, exact points and USD.

The S05 caller supplies each admitted tradeable quote once. The native clock
uses its source timestamp and the previous completed hour at the opening.
No publication delay, rounding of stop distances or remaining-room cap.
"""

from dataclasses import dataclass, replace
from fractions import Fraction

from .balances import CAPITAL, DAY_MS, ZERO
from .events import InputError, Quote, integer
from .funding import _snapshot
from .hourly import HISTORY, HOUR, Reading
from .sizing import Costs, costs


@dataclass(frozen=True, slots=True)
class NativePosition:
    origin: int
    side: int
    steps: int
    entry: int
    stop: Fraction
    target: Fraction
    margin: Fraction
    opened_ms: int


@dataclass(frozen=True, slots=True)
class NativeState:
    day: int
    last: Quote | None = None
    position: NativePosition | None = None
    gross: Fraction = ZERO
    fees: Fraction = ZERO
    carry: Fraction = ZERO
    equity: Fraction = CAPITAL
    peak: Fraction = CAPITAL
    max_drawdown: Fraction = ZERO
    reference: Fraction = CAPITAL
    paused: bool = False
    finished: bool = False

    @property
    def cash(self) -> Fraction:
        return CAPITAL + self.gross - self.fees - self.carry

    @property
    def held(self) -> int:
        return self.position.steps if self.position else 0


@dataclass(frozen=True, slots=True)
class NativeStep:
    quote: Quote
    state: NativeState
    opening: bool
    reason: str
    attempt: bool
    entered: int
    exited: int
    exit_kind: str
    exit_price: Fraction | None
    budget: Fraction
    gross: Fraction
    fees: Fraction
    carry: Fraction


def _roll(state: NativeState, day: int, rates: Costs) -> NativeState:
    """One reference reset per observed date, with every elapsed debit."""
    if day == state.day:
        return state
    debit = ZERO
    if state.position:
        rate = rates.long if state.position.side == 1 else rates.short
        weeks, days = divmod(day - state.day, 7)
        # UTC day zero was Thursday. A whole week always costs seven units.
        units = 7 * weeks + sum((1, 1, 3, 1, 1, 0, 0)[(state.day + 3 + i) % 7]
                                for i in range(days))
        debit = units * rate * state.held / 100
    return replace(state, day=day, reference=state.equity, carry=state.carry + debit,
                   paused=False)


def _mark(state: NativeState, equity: Fraction) -> NativeState:
    peak = max(state.peak, equity)
    loss = 1 - equity / peak
    # Retain the native simulator's explicit USD comparison epsilon.
    hit = equity <= state.reference * 99 / 100 + Fraction(1, 10**9)
    return replace(state, equity=equity, peak=peak, paused=state.paused or hit,
                   max_drawdown=max(state.max_drawdown, loss))


def _open(state: NativeState, q: Quote, reading: Reading, rates: Costs,
          budget: Fraction) -> tuple[NativeState, str]:
    if state.paused or state.cash <= 0:
        return state, "paused"
    spread = q.ask - q.bid
    if spread > 15:
        return state, "spread"
    side, distance = reading.side, reading.distance
    entry = (q.ask if side == 1 else q.bid) + side * rates.slip
    if distance <= spread + rates.slip or entry <= 2 * distance:
        return state, "invalid-distance"
    # One point costs USD 1 per lot. Entry already contains its own slip.
    loss = distance + rates.slip + rates.commission
    margin = Fraction(entry, 10)
    steps = min(100, budget * 100 // loss, state.cash * 100 // (margin + rates.commission / 2))
    if steps < 1:
        return state, "size"
    pos = NativePosition(reading.origin, side, steps, entry, entry - side * distance,
                         entry + 2 * side * distance, margin * steps / 100, q.source_ms)
    return replace(state, position=pos, fees=state.fees + rates.commission * steps / 200), "entry"


def _settle(state: NativeState, q: Quote, rates: Costs, finish: bool):
    pos = state.position
    if pos is None:
        return _mark(state, state.cash), "", None
    side = q.bid if pos.side == 1 else q.ask
    lots = Fraction(pos.steps, 100)
    if finish:
        kind = "end_of_sample"
    elif (side - pos.stop) * pos.side <= 0:
        kind = "stop"
    elif (side - pos.target) * pos.side >= 0:
        kind = "target"
    else:
        # The native open mark omits prospective closing fees and slip.
        equity = state.cash + lots * pos.side * (side - pos.entry)
        return _mark(state, equity), "", None
    price = pos.target if kind == "target" else Fraction(side - pos.side * rates.slip)
    gross = lots * pos.side * (price - pos.entry)
    closed = replace(state, position=None, gross=state.gross + gross,
                     fees=state.fees + rates.commission * lots / 2)
    # 019B previews the exact fill on trigger quotes. Marking the settled
    # balance once gives the same peak, drawdown and latch as that preview.
    return _mark(closed, closed.cash), kind, price


class Native:
    """Synthetic CASH or C00 reference. All price and size decisions are native."""

    def __init__(self, policy: str, profile: str, *, funded_ms: int):
        integer(funded_ms, minimum=0)
        if funded_ms % HOUR or type(policy) is not str or policy not in ("CASH", "C00"):
            raise InputError("invalid-native-plan")
        self._policy = policy
        self._rates = costs(profile)
        self._funded = funded_ms
        self._state = NativeState(funded_ms // DAY_MS)

    @property
    def state(self) -> NativeState:
        return _snapshot(self._state)

    def push(self, q: Quote, reading: Reading | None = None) -> NativeStep:
        last = self._state.last
        if self._state.finished or type(q) is not Quote:
            raise InputError("invalid-native-delivery")
        q = replace(q)
        if (not q.tradeable or q.symbol != "EURUSD" or q.source_error_ms
                or q.source_ms < self._funded
                or last and (q.source_ms < last.source_ms or q.order <= last.order
                             or q.seq <= last.seq)):
            raise InputError("invalid-native-quote")
        if reading is not None:
            if (type(reading) is not Reading or type(reading.side) is not int
                    or reading.side not in (-1, 0, 1) or type(reading.ranges) is not tuple
                    or reading.side and len(reading.ranges) != 14):
                raise InputError("invalid-native-reading")
            integer(reading.count, minimum=0)
            integer(reading.origin, minimum=0)
            integer(reading.end_ms)
            for points in reading.ranges:
                integer(points, minimum=0)
        return self._apply(q, reading, finish=False)

    def finish(self) -> NativeStep:
        """Force a single terminal exit on the final native tick."""
        if self._state.last is None or self._state.finished:
            raise InputError("invalid-native-finish")
        return self._apply(self._state.last, None, finish=True)

    def _apply(self, q: Quote, reading: Reading | None, *, finish: bool) -> NativeStep:
        before = self._state
        state = _roll(before, q.source_ms // DAY_MS, self._rates)
        hour = q.source_ms // HOUR
        opening = before.last is None or before.last.source_ms // HOUR != hour
        attempt = False
        budget = ZERO
        if finish:
            reason = "finish"
        elif self._policy == "CASH":
            reason = "cash"
        elif not opening:
            reason = "hold"
        elif before.position:
            reason = "busy"
        elif reading is None:
            reason = "warmup" if before.last is None else "gap"
        elif (reading.end_ms != hour * HOUR
              or before.last and before.last.source_ms // HOUR != hour - 1):
            reason = "gap"
        elif reading.count < HISTORY:
            reason = "warmup"
        elif not reading.side:
            reason = "no-cross"
        else:
            state = _mark(state, state.cash)
            attempt = True
            budget = max(ZERO, state.cash / 400)
            state, reason = _open(state, q, reading, self._rates, budget)

        entered = state.held - before.held
        settled, kind, price = _settle(state, q, self._rates, finish)
        self._state = replace(settled, last=q, finished=finish)
        return _snapshot(NativeStep(
            q, self._state, opening, reason, attempt, entered, state.held - settled.held,
            kind, price, budget, settled.gross - before.gross, settled.fees - before.fees,
            settled.carry - before.carry,
        ))
