"""Book supplied synthetic fills in one observation. No signal or order selection."""

from dataclasses import dataclass, replace
from fractions import Fraction

from .balances import Account, Commitment, Plan, incident, mark
from .events import InputError, Quote, integer
from .sizing import Costs, budget, size


@dataclass(frozen=True, slots=True)
class Exit:
    kind: str
    price: int

    def __post_init__(self):
        if type(self.kind) is not str or self.kind not in ("first", "target", "stop", "clock"):
            raise InputError("invalid-exit")
        integer(self.price, minimum=1)


def reserve(state: Account, profile: str, quote: Quote, plan: Plan, immediate: bool,
            free: Fraction | None) -> tuple[Account, str]:
    """Turn a free or previously claimed slot into a single fixed allocation."""
    pay = quote.ask if plan.sign == 1 else quote.bid
    if not immediate and (pay - plan.entry) * plan.sign <= 0:
        return state, "marketable"
    allocation = size(state.equity, state.reference, plan.entry, plan.stop, profile,
                      split=plan.split, spread=quote.ask - quote.bid, free=free,
                      weight=plan.weight, cap_steps=plan.cap_steps, paused=state.paused)
    if not allocation.steps:
        return state, allocation.reason
    return replace(state, commitment=Commitment(plan, allocation)), ""


def fill(state: Account, rates: Costs, quote: Quote, immediate: bool,
         free: Fraction | None) -> Account:
    """A crossed commitment keeps all its units, even on a funding incident."""
    if not state.reserved:
        raise InputError("missing-reservation")
    record = state.commitment
    plan, allocation = record.plan, record.size
    pay = quote.ask if plan.sign == 1 else quote.bid
    if immediate:
        if plan.entry != pay + plan.sign * rates.slip:
            raise InputError("invalid-market-price")
    elif (pay - plan.entry) * plan.sign > 0:
        raise InputError("uncrossed-limit")
    available = state.equity if free is None else min(free, state.equity)
    if available < allocation.margin + allocation.entry_fee:
        state = incident(state, "committed-margin")
    if allocation.risk > budget(state.equity, state.reference, paused=state.paused,
                                weight=plan.weight):
        state = incident(state, "committed-risk")
    return replace(state, fees=state.fees + allocation.entry_fee,
                   commitment=replace(record, held=allocation.steps))


def _exit_quantity(record: Commitment, fill: Exit, side_price: int, liquidation: int) -> int:
    plan = record.plan
    stopped = (side_price - plan.stop) * plan.sign <= 0
    if stopped != (fill.kind == "stop"):
        raise InputError("stop-priority")
    first_due = plan.split and record.held == record.size.steps
    first = plan.entry + 2 * (plan.entry - plan.stop)
    if first_due and (side_price - first) * plan.sign >= 0 and fill.kind != "first":
        raise InputError("missing-first-target")
    if fill.kind in ("stop", "clock"):
        if fill.price != liquidation:
            raise InputError("invalid-liquidation")
        return record.held
    if (side_price - fill.price) * plan.sign < 0 or (fill.price - plan.entry) * plan.sign <= 0:
        raise InputError("unsupported-objective")
    if first_due != (fill.kind == "first"):
        raise InputError("invalid-split")
    if first_due:
        if fill.price != first:
            raise InputError("invalid-first-target")
        return record.held // 2
    if plan.split and (fill.price - first) * plan.sign <= 0:
        raise InputError("invalid-second-target")
    return record.held


def settle(state: Account, rates: Costs, quote: Quote,
           exits: tuple[Exit, ...]) -> tuple[Account, tuple[int, ...]]:
    """Settle in supplied order, then mark only the residual on its executable side."""
    if not state.held:
        if exits:
            raise InputError("exit-without-position")
        return state, ()
    plan = state.commitment.plan
    side_price = quote.bid if plan.sign == 1 else quote.ask
    liquidation = side_price - plan.sign * rates.slip
    integer(liquidation, minimum=1)
    quantities = []
    for item in exits:
        if not state.held:
            raise InputError("extra-exit")
        qty = _exit_quantity(state.commitment, item, side_price, liquidation)
        gross = Fraction(plan.sign * (item.price - plan.entry) * qty, 100)
        fees = rates.commission * qty / 200
        left = state.held - qty
        state = replace(state, gross=state.gross + gross, fees=state.fees + fees,
                        commitment=replace(state.commitment, held=left) if left else None)
        quantities.append(qty)
    if state.held and (side_price - plan.stop) * plan.sign <= 0:
        raise InputError("missing-protective-fill")
    if (state.held and plan.split and state.held == state.commitment.size.steps
            and (side_price - plan.entry) * plan.sign >= 2 * abs(plan.entry - plan.stop)):
        raise InputError("missing-first-target")
    value = Fraction(plan.sign * (liquidation - plan.entry) * state.held, 100)
    equity = state.cash + value - state.unpaid_exit_fee
    return mark(state, quote.receipt_bounds[1], equity), tuple(quantities)
