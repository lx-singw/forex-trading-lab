"""S25 native timing, funding and post-fill protection on invented points only."""

from dataclasses import dataclass, fields, replace
from fractions import Fraction
from math import ceil

from .balances import DAY_MS, ZERO
from .challengers import VOTES
from .events import InputError, Quote
from .funding import _snapshot
from .hourly import HISTORY, HOUR, Reading
from .native_hour import Native, NativePosition, NativeStep, _mark, _open, _roll, _settle
from .sizing import costs

PROTECTED = ("C07", "C08")


def native_costs(policy, profile):
    rates = costs(profile)
    if policy in VOTES and profile == "adverse":
        return replace(rates, long=Fraction(9, 2), short=Fraction(9, 4))
    return rates


@dataclass(frozen=True, slots=True)
class Amendment:
    origin: int
    quote: Quote
    old_stop: Fraction | int
    new_stop: Fraction | int
    risk: Fraction
    net: Fraction
    carry: Fraction
    target: Fraction | int


def protect(q, rates, origin, side, entry, stop, target, steps, carry, *, grid):
    """030 evaluates a surviving position once per executable observation."""
    lots = Fraction(steps, 100)
    price = q.bid if side == 1 else q.ask
    risk = (entry - stop) * side * lots
    friction = rates.slip + rates.commission + carry / lots
    net = ((price - entry) * side - friction) * lots
    if net < risk / 2:
        return None
    offset = ceil(friction) if grid else friction
    level = side * max(side * stop, side * entry + offset)
    if level <= 0 or side * (price - level) <= 0 or side * (target - level) <= 0:
        raise InputError("invalid-protective-stop")
    return Amendment(origin, q, stop, level, risk, net, carry, target)


def _open_vote(state, q, reading, rates, budget):
    """113–115 keep the baseline 30:1 margin, one account for the entire vote."""
    if state.paused or state.cash <= 0:
        return state, "paused"
    spread = q.ask - q.bid
    if spread > 15:
        return state, "spread"
    side, distance = reading.side, reading.distance
    entry = (q.ask if side == 1 else q.bid) + side * rates.slip
    if distance <= spread + rates.slip or entry <= 2 * distance:
        return state, "invalid-distance"
    margin = Fraction(entry, 30)
    steps = min(100, budget * 100 // (distance + rates.slip + rates.commission),
                state.cash * 100 // (margin + rates.commission / 2))
    if not steps:
        return state, "size"
    position = NativePosition(reading.origin, side, steps, entry, entry - side * distance,
                              entry + 2 * side * distance, margin * steps / 100, q.source_ms)
    return replace(state, position=position,
                   fees=state.fees + rates.commission * steps / 200), "entry"


class Reference(Native):
    """019B semantics with 028/030 decisions or a single 115 combination."""

    def __init__(self, plan):
        super().__init__("C00", plan.profile, funded_ms=plan.funded_ms)
        self._policy = plan.policy
        self._rates = native_costs(plan.policy, plan.profile)
        self.basis = ZERO
        self.moved = False
        self.last_move = None

    def push(self, q, reading=None):
        # Project onto the verified S10 receipt schema after saving full
        # feature and voter evidence in the paired observation.
        base = Reading(*(getattr(reading, f.name) for f in fields(Reading))) if reading else None
        return super().push(q, base)

    def _apply(self, q, reading, *, finish):
        before = self._state
        state = _roll(before, q.source_ms // DAY_MS, self._rates)
        hour = q.source_ms // HOUR
        opening = not before.last or before.last.source_ms // HOUR != hour
        attempt, budget = False, ZERO
        if finish:
            reason = "finish"
        elif not opening:
            reason = "hold"
        elif before.position:
            reason = "busy"
        elif not reading:
            reason = "warmup" if before.last is None else "gap"
        elif (reading.end_ms != hour * HOUR
              or before.last and before.last.source_ms // HOUR != hour - 1):
            reason = "gap"
        elif reading.count < HISTORY:
            reason = "warmup"
        elif not reading.side:
            reason = reading.reason
        else:
            state = _mark(state, state.cash)
            attempt, budget = True, max(ZERO, state.cash / 400)
            enter = _open_vote if self._policy in VOTES else _open
            state, reason = enter(state, q, reading, self._rates, budget)

        entered = state.held - before.held
        settled, kind, price = _settle(state, q, self._rates, finish)
        self.last_move = None
        if entered:
            self.basis, self.moved = state.carry, False
        pos = settled.position
        if pos and self._policy in PROTECTED and not self.moved:
            move = protect(q, self._rates, pos.origin, pos.side, pos.entry, pos.stop, pos.target,
                           pos.steps, settled.carry - self.basis, grid=False)
            if move:
                settled = replace(settled, position=replace(pos, stop=move.new_stop))
                self.last_move, self.moved = move, True
        self._state = replace(settled, last=q, finished=finish)
        return _snapshot(NativeStep(
            q, self._state, opening, reason, attempt, entered, state.held - settled.held,
            kind, price, budget, settled.gross - before.gross, settled.fees - before.fees,
            settled.carry - before.carry,
        ))
