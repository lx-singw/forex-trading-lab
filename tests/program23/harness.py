"""Strict differential checks for S04. Accept in-memory traces only."""

from decimal import Decimal as D
from itertools import zip_longest

from .ledgers import Fill, Posting

# Independent parameters, in points and USD per lot, from P23-G0.1.
# Both schedules debit financing at midnight for the elapsed day.
COSTS = {
    "base": (2, D(7), D(3), D("1.5")),
    "adverse": (5, D(10), D(6), D(3)),
}


class Divergence(AssertionError):
    """The first broken witness or comparison field."""


def require(ok, message):
    if not ok:
        raise Divergence(message)


def compare(name, expected, actual):
    """Reject missing/extra events, type substitutions and changed fields in order."""
    missing = object()
    require(expected, f"{name}: empty expectation")
    for i, (want, got) in enumerate(zip_longest(expected, actual, fillvalue=missing), 1):
        key = f"{name} step {i}"
        require(got is not missing, f"{key}: missing event")
        require(want is not missing, f"{key}: extra event")
        if isinstance(want, Posting):
            _posting(key, want, got)
        else:
            _actions(key, want, got)


def _posting(key, want, got):
    require(type(got) is Posting, f"{key}: wrong row type")
    for field, a, b in zip(Posting._fields, want, got, strict=True):
        if field == "actions":
            _actions(key, a, b)
        elif type(a) is not type(b) or a != b:
            raise Divergence(f"{key} {field}: expected {a}, got {b}")


def _actions(key, want, got):
    require(type(got) is tuple, f"{key}: malformed actions")
    for j, (a, b) in enumerate(zip_longest(want, got), 1):
        if type(a) is not type(b) or a != b or a is None:
            raise Divergence(f"{key} action {j}: expected {a}, got {b}")
        if type(a) is Fill:
            require(type(b.price) is int and type(b.steps) is int, f"{key}: non-integer fill")


def legal_steps(equity, reference, entry, stop, profile, split=False, *, free=None, paused=False):
    """Cross-check the risk ceiling by testing legal sizes, independent of floor division."""
    slip, commission, _, _ = COSTS[profile]
    if paused or stop == entry:
        return 0
    budget = min(equity / D(400), equity - D("0.99") * reference)
    available = equity if free is None else free
    per_lot = abs(entry - stop) + slip + commission
    deposit = D(110000 + entry) / 10 + commission / 2
    for steps in range(100, 0, -2 if split else -1):
        if per_lot * steps <= 100 * budget and deposit * steps <= 100 * available:
            return steps
    return 0


def audit(name, path):
    """Reconcile given fills, never manufacture expected events from a strategy.

    This checks arithmetic and the obligations of these small witnesses only.
    A delivery is an atomic account observation, possibly with several fills.
    """
    slip, rate, long_day, short_day = COSTS[path.cost]
    order = path.order
    side = {"buy": 1, "sell": -1}[order.side]
    split = order.first is not None
    cash = reference = equity = D(10000)
    held = reserved = 0
    paused = False
    mark = entry = None
    require(len(path.tape) == len(path.expected) > 0, f"{name}: length")
    previous_ms = -1
    for i, (event, post) in enumerate(zip(path.tape, path.expected, strict=True), 1):
        key = f"{name} step {i}"
        gross = fees = carry = D(0)
        require(event.ms > previous_ms, f"{key}: time order")
        previous_ms = event.ms
        actions = post.actions
        require(actions, f"{key}: no disposition")
        if event.rival:
            require(actions[-1] == "block:" + event.rival and (held or reserved or paused),
                    f"{key}: competing origin")
        if event.kind == "roll":
            require(actions == ("roll",) and event.ms == 10000, f"{key}: Wednesday cutoff")
            reference, paused = equity, False
            carry = (long_day if side == 1 else short_day) * 3 * held / 100
        elif event.kind == "restart":
            require(actions == ("restore",), f"{key}: restart")
        elif event.kind == "end":
            require(held and actions == ("unresolved",), f"{key}: missing settlement")
        else:
            require(event.kind in ("quote", "close") and 0 < event.bid <= event.ask,
                    f"{key}: quote")
            mark = event.bid if side == 1 else event.ask
            pay = event.ask if side == 1 else event.bid
            if i == 1:
                entry = order.limit if order.limit is not None else pay + side * slip
                distance = (entry - order.stop) * side
                room = (order.target - entry) * side
                require(distance > 0 and room >= distance * (3 if order.policy == "IE-A" else 2)
                        and event.ask - event.bid <= 15, f"{key}: room or spread")
                if split:
                    require(room > 2 * distance and (order.first - entry) * side == 2 * distance,
                            f"{key}: split target")
                size = legal_steps(cash, reference, entry, order.stop, path.cost, split)
                require(size > 0, f"{key}: underfunded")
                if order.limit is not None:
                    require(actions == ("reserve",) and (pay - entry) * side > 0,
                            f"{key}: passive activation")
                    reserved = size
                else:
                    require(actions[0] == Fill("entry", entry, size), f"{key}: market entry")
            elif reserved and (pay - entry) * side <= 0:
                require(actions[0] == Fill("entry", entry, reserved), f"{key}: crossed limit")
            elif "retire" in actions:
                require(reserved and not held, f"{key}: cancellation")
                reserved = 0

            for j, fill in enumerate(actions):
                if not isinstance(fill, Fill):
                    continue
                qty = fill.steps
                require(type(qty) is int and qty > 0, f"{key}: units")
                fees += rate * qty / 200
                if fill.kind == "entry":
                    require(not held and not paused and fill.price == entry and qty == size
                            and (order.limit is None or (reserved and (pay - entry) * side <= 0))
                            and actions[j + 1:j + 2] == ("protect",), f"{key}: unprotected entry")
                    held, reserved = qty, 0
                    continue
                stopped = (mark - order.stop) * side <= 0
                if stopped:
                    reason, price = "stop", mark - side * slip
                elif split and held == size and (mark - order.first) * side >= 0:
                    reason, price = "first", order.first
                elif (mark - order.target) * side >= 0:
                    reason, price = "target", order.target
                else:
                    require(event.kind == "close", f"{key}: no exit due")
                    reason, price = "clock", mark - side * slip
                due = size // 2 if reason == "first" else held
                require(fill == Fill(reason, price, due) and held >= qty, f"{key}: wrong exit")
                gross += D((price - entry) * qty * side) / 100
                held -= qty
            if held:
                require((mark - order.stop) * side > 0 and (order.target - mark) * side > 0
                        and event.kind != "close", f"{key}: missed exit")
                if split and held == size:
                    require((order.first - mark) * side > 0, f"{key}: missed partial")

        cash += gross - fees - carry
        equity = cash
        if held:
            equity += ((mark - entry) * side - slip - rate / 2) * held / 100
        if event.kind == "end":
            equity = None
        elif equity <= reference * D("0.99"):
            paused = True
        reconstructed = Posting(actions, reserved, held, gross, fees, carry,
                                cash, equity, reference, paused)
        _posting(key, reconstructed, post)
    require(not reserved and (not held or equity is None), f"{name}: incomplete ending")
