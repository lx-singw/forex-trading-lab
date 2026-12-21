"""Translate an invented decision once and select its executable exit postings."""

from dataclasses import dataclass
from types import MappingProxyType

from .balances import Plan
from .events import InputError, Quote, integer
from .postings import Exit
from .sizing import costs


@dataclass(frozen=True, slots=True)
class Spec:
    entry: str
    room: str
    exit: str
    priority: str


# P23-G0.1 economics only. CASH has no orders. The deferred accounts have
# no common execution contract. Tests check all bindings against the inventory.
_POLICIES = MappingProxyType({
    policy: fields
    for names, fields in (
        ("CL-A CL-B CL-C", ("limit", "gt2", "split", "publish-first")),
        ("JEA-A JEA-B", ("limit", "ge2", "full", "publish-first")),
        ("JEA-C", ("market", "ge2", "full", "publish-first")),
        ("JEA-D", ("market", "ge3", "full", "publish-first")),
        ("IE-A IE-B IE-C IE-S", ("market", "ge3", "full", "attempt-first")),
        ("TM-A", ("market", "ge2", "full", "attempt-first")),
        ("TM-B TM-B50 TM-C TM-D", ("limit", "ge2", "full", "attempt-first")),
        ("TM-E TM-E0", ("market", "ge2", "London16", "attempt-first")),
        ("ICT-A ICT-A0 ICT-B ICT-B50-ICT ICT-C ICT-C+1h ICT-F ICT-H",
         ("limit", "ge2", "NY16", "attempt-first")),
        ("ICT-D ICT-E ICT-G ICT-G-return", ("market", "ge2", "NY16", "attempt-first")),
        ("C00 C01 C02 C03 C04 C05 C06 C07 C08 UNANIMOUS AGREE2",
         ("market", "fixed2", "full", "attempt-first")),
    )
    for policy in names.split()
})


def policy_spec(policy: str) -> Spec:
    if type(policy) is not str or policy not in _POLICIES:
        raise InputError("invalid-execution-policy")
    return Spec(*_POLICIES[policy])


@dataclass(frozen=True, slots=True)
class Terms:
    """Fixed executable levels. Keep the original spread even after a shock."""

    plan: Plan
    target: int
    first: int | None
    spread: int
    profile: str


def _check_quote(quote: Quote) -> None:
    if type(quote) is not Quote or quote.symbol != "EURUSD" or not quote.tradeable:
        raise InputError("missing-executable-quote")


def prices(policy: str, profile: str, quote: Quote, *, origin: int, side: str,
           anchor: int, target: int, limit: int | None) -> tuple[Terms | None, str]:
    """Translate bid anchors at the decision. All prices are integer EURUSD points.

    For hourly controls anchor is the rounded stop distance. The caller checks
    chart visits, availability, expiry and any policy-specific price vetoes.
    """
    spec = policy_spec(policy)
    slip = costs(profile).slip
    _check_quote(quote)
    integer(origin, minimum=1)
    integer(anchor, minimum=1)
    integer(target, minimum=0 if spec.room == "fixed2" else 1)
    if type(side) is not str or side not in ("buy", "sell"):
        raise InputError("invalid-side")
    if (limit is None) != (spec.entry == "market"):
        raise InputError("invalid-order-type")
    if limit is not None:
        integer(limit, minimum=1)

    spread = quote.ask - quote.bid
    if spread > 15:
        return None, "spread"
    sign = 1 if side == "buy" else -1
    pay = quote.ask if sign == 1 else quote.bid
    split = spec.exit == "split"
    if limit is None:
        entry = pay + sign * slip
    else:
        entry = limit + (spread if split and sign == 1 else 0)
        if (pay - entry) * sign <= 0:
            return None, "marketable"
        if split and (limit - anchor) * sign <= 0:
            return None, "invalid-distance"
        if policy in ("ICT-C", "ICT-C+1h") and (target - limit) * sign < 150:
            return None, "chart-room"

    if spec.room == "fixed2":
        stop = entry - sign * anchor
        objective = entry + sign * 2 * anchor
    else:
        offset = spread if sign == -1 else 0
        stop = anchor - sign + offset
        objective = target + offset
    distance = (entry - stop) * sign
    reward = (objective - entry) * sign
    if min(entry, stop, objective, distance) <= 0:
        return None, "invalid-distance"
    integer(objective, minimum=1)
    minimum = 3 if spec.room == "ge3" else 2
    if reward < minimum * distance or (spec.room == "gt2" and reward == 2 * distance):
        return None, "room"
    plan = Plan(origin, side, entry, stop, split=split)
    first = entry + sign * 2 * distance if split else None
    return Terms(plan, objective, first, spread, profile), ""


def select_exits(terms: Terms, profile: str, quote: Quote, *, partial: bool,
                 forced: bool) -> tuple[Exit, ...]:
    """Settle protection and capped objectives before any forced liquidation.

    partial means the first half already exited on an earlier observation.
    The S07 book supplies and validates quantities, including two exit legs
    for one quote. The spread cap no longer applies to these obligations.
    """
    _check_quote(quote)
    slip = costs(profile).slip
    if (type(terms) is not Terms or terms.profile != profile or type(partial) is not bool
            or type(forced) is not bool or partial and terms.first is None):
        raise InputError("invalid-exit-state")
    sign = terms.plan.sign
    observed = quote.bid if sign == 1 else quote.ask
    slipped = observed - sign * slip
    if (observed - terms.plan.stop) * sign <= 0:
        return (Exit("stop", slipped),)
    legs = []
    if not partial and terms.first is not None and (observed - terms.first) * sign >= 0:
        legs.append(Exit("first", terms.first))
    if (observed - terms.target) * sign >= 0:
        legs.append(Exit("target", terms.target))
    elif forced:
        legs.append(Exit("clock", slipped))
    return tuple(legs)
