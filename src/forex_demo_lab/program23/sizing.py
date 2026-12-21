"""P23-G0.1 funding limits for invented, flat EURUSD accounts in USD.

Prices are absolute integer points (1.11095 = 111095). Quantities are whole
0.01-lot steps. An ordinary stop estimate cannot bound a gap or financing.
"""

from dataclasses import dataclass
from fractions import Fraction

from .events import InputError, integer


@dataclass(frozen=True, slots=True)
class Costs:
    """Slip in points, round-trip commission and positive overnight debits per lot."""

    slip: int
    commission: Fraction
    long: Fraction
    short: Fraction


def costs(profile: str) -> Costs:
    """Fixed 003 simulation assumptions. No runtime configuration or source access."""
    if type(profile) is str:
        if profile == "base":
            return Costs(2, Fraction(7), Fraction(3), Fraction(3, 2))
        if profile == "adverse":
            return Costs(5, Fraction(10), Fraction(6), Fraction(3))
    raise InputError("invalid-cost-profile")


def _exact(value: int | Fraction) -> Fraction:
    if type(value) not in (int, Fraction):
        raise InputError("inexact-amount")
    return Fraction(value)


def budget(equity: int | Fraction, reference: int | Fraction, *, paused: bool = False,
           weight: int | Fraction = 1) -> Fraction:
    """Remaining planned USD risk. A smaller weight can only reduce this ceiling."""
    equity, reference, weight = _exact(equity), _exact(reference), _exact(weight)
    if reference <= 0 or not 0 <= weight <= 1 or type(paused) is not bool:
        raise InputError("invalid-budget")
    if paused:
        return Fraction(0)
    room = equity - reference * Fraction(99, 100)
    return max(Fraction(0), min(equity / 400, room)) * weight


@dataclass(frozen=True, slots=True)
class Size:
    """Flat-account decision. Risk, margin and opening fee are separate totals."""

    steps: int
    risk: Fraction
    margin: Fraction
    entry_fee: Fraction
    budget: Fraction
    reason: str


def size(equity: int | Fraction, reference: int | Fraction, entry: int, stop: int,
         profile: str, *, split: bool = False, free: int | Fraction | None = None,
         paused: bool = False, weight: int | Fraction = 1, spread: int = 0,
         cap_steps: int = 100) -> Size:
    """Size once at activation. The caller supplies translated entry and stop.

    The spread veto concerns new decisions only. Never resize a committed
    fill or use this check to veto an existing protective exit.
    """
    integer(entry, minimum=1)
    integer(stop, minimum=1)
    integer(spread, minimum=0)
    integer(cap_steps, minimum=0)
    if type(split) is not bool or cap_steps > 100:
        raise InputError("invalid-quantity-constraint")
    terms = costs(profile)
    allowance = budget(equity, reference, paused=paused, weight=weight)
    available = _exact(equity)
    if free is not None:
        available = min(available, _exact(free))

    def decline(reason: str) -> Size:
        return Size(0, Fraction(0), Fraction(0), Fraction(0), allowance, reason)

    if paused:
        return decline("paused")
    if spread > 15:
        return decline("spread")
    if entry == stop:
        return decline("zero-distance")
    if not allowance:
        return decline("no-budget")

    # One EURUSD point per lot is USD 1. Entry slippage is already in entry.
    loss = abs(entry - stop) + terms.slip + terms.commission
    margin = Fraction(entry, 10)  # contract 100000 × entry / 100000 ÷ leverage 10
    fee = terms.commission / 2
    risk_steps = allowance * 100 // loss
    margin_steps = available * 100 // (margin + fee)
    minimum = 2 if split else 1
    if cap_steps < minimum or risk_steps < minimum:
        return decline("below-minimum")
    if margin_steps < minimum:
        return decline("insufficient-margin")
    steps = min(risk_steps, margin_steps, cap_steps)
    steps -= steps % minimum
    lots = Fraction(steps, 100)
    return Size(steps, loss * lots, margin * lots, fee * lots, allowance, "ok")
