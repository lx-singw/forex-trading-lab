"""S25 reconciliation by scheduled H1 origin. Prices and money stay exact."""

from dataclasses import dataclass, replace
from fractions import Fraction
from math import ceil

from .balances import DAY_MS
from .bars import Bar
from .challenger import Challenger, Plan
from .challenger_native import Amendment, PROTECTED, native_costs
from .challengers import Trace, VOTES, read
from .cutoffs import eligible_close
from .events import Event, InputError, Quote
from .fingerprints import input_digest
from .grids import build_grids
from .hourly import HISTORY, HOUR
from .reconciliation import (
    Comparison, Counts, Leg, Pair, _check, _common, _differences, _native, _totals,
)
from .sequence import MAX_EVENTS
from .sizing import costs


@dataclass(frozen=True, slots=True)
class Matched(Pair):
    native_reading: Trace
    native_move: Amendment | None
    common_move: Amendment | None


@dataclass(frozen=True, slots=True)
class Review(Comparison):
    pairs: tuple[Matched, ...]

    def counts(self, lane: str, side: int = 0) -> Counts:
        """Use zero for both directions. Only fully reconciled paths have counts."""
        if lane not in ("native", "common") or type(side) is not int or side not in (-1, 0, 1):
            raise InputError("invalid-count-slice")
        legs = []
        for p in self.pairs:
            signal = p.native_reading if lane == "native" else p.decision.reading
            if signal.side and (not side or side == signal.side):
                legs.append(getattr(p, lane))
        vetoes = {"busy", "busy-opening", "paused", "size", "insufficient-margin",
                  "no-budget", "below-minimum", "incident"}
        return Counts(len(legs), sum(l.reason not in {"gap", "no-next-hour", "warmup", "deadline"}
                                     for l in legs),
                      sum(l.reason in vetoes for l in legs),
                      sum(l.attempt is not None for l in legs),
                      sum(l.reason in ("deadline", "expire") for l in legs),
                      sum(bool(l.steps) for l in legs), sum(bool(l.exit_kind) for l in legs))


def _audit_leg(leg, reading, plan, quotes, common, reported):
    if not leg.steps:
        _check(not leg.exit_kind and not leg.net and not reported)
        return
    side = reading.side
    distance = reading.grid if common else reading.distance
    rates = costs(plan.profile) if common else native_costs(plan.policy, plan.profile)
    leverage = 30 if not common and plan.policy in VOTES else 10
    q = leg.attempt
    _check(q and leg.exit_quote and side and q.ask - q.bid <= 15)
    entry = (q.ask if side == 1 else q.bid) + side * rates.slip
    _check(leg.entry == entry and leg.stop == entry - side * distance
           and leg.target == entry + 2 * side * distance and entry > 2 * distance
           and distance > q.ask - q.bid + rates.slip)
    allowance = leg.entry_cash / 400
    if common:
        allowance = min(allowance, leg.entry_cash - leg.reference * 99 / 100)
    # Independently enumerate legal lot steps. An unexplained smaller position
    # also fails the comparison even if it stays below the risk ceiling.
    loss = distance + rates.slip + rates.commission
    deposit = Fraction(entry, leverage) + rates.commission / 2
    legal = [n for n in range(1, 101) if loss * n <= allowance * 100
             and deposit * n <= leg.entry_cash * 100]
    _check(leg.budget == allowance and legal and leg.steps == legal[-1])
    lots = Fraction(leg.steps, 100)
    cost = q.ask - q.bid + rates.slip + rates.commission / 2
    if common:
        cost += rates.slip + rates.commission / 2
    _check(leg.fees == rates.commission * lots and leg.margin == lots * entry / leverage
           and leg.mark == leg.entry_cash - lots * cost)
    # A known stop or target must win over a later close, including a more
    # favorable close. Native alone can finish on its original entry tick.
    part = plan.partition
    start = q.receipt_ms if common else q.source_ms
    rate = rates.long if side == 1 else rates.short

    def accrued(tick):
        end = tick.receipt_ms if common else tick.source_ms
        units = sum((1, 1, 3, 1, 1, 0, 0)[(day + 3) % 7]
                    for day in range(start // DAY_MS, end // DAY_MS))
        return units * lots * rate

    first_exit = move = None
    stop = leg.stop
    for tick in quotes:
        if tick.order <= q.order:
            continue
        side_price = tick.bid if side == 1 else tick.ask
        if (side_price - stop) * side <= 0:
            first_exit = ("stop", tick)
        elif (side_price - leg.target) * side >= 0:
            first_exit = ("target", tick)
        elif common and eligible_close(tick, part.liquidate_ms, part.end_ms):
            first_exit = ("clock", tick)
        if first_exit:
            break
        if not move and plan.policy in PROTECTED:
            # Rebuild from cash flows and elapsed UTC dates, independent of
            # the two simulated books and the live amendment calculation.
            carry = accrued(tick)
            net = (side_price - entry) * side * lots - (rates.slip * lots + leg.fees + carry)
            risk = distance * lots
            if 2 * net >= risk:
                offset = (leg.fees + carry) / lots + rates.slip
                stop = entry + side * (ceil(offset) if common else offset)
                _check(stop > 0 and (side_price - stop) * side > 0
                       and (leg.target - stop) * side > 0)
                move = Amendment(reading.origin, tick, leg.stop, stop, risk, net, carry, leg.target)
    _check(reported == move)
    if not first_exit and not common:
        first_exit = ("end_of_sample", quotes[-1])
    _check(first_exit == (leg.exit_kind, leg.exit_quote))
    _check(leg.carry == accrued(leg.exit_quote))
    price = leg.exit_quote.bid if side == 1 else leg.exit_quote.ask
    if leg.exit_kind == "target":
        _check((price - leg.target) * side >= 0 and leg.exit_price == leg.target)
    else:
        _check(leg.exit_kind in ("stop", "clock" if common else "end_of_sample")
               and leg.exit_price == price - side * rates.slip)
        if leg.exit_kind == "stop":
            _check((price - stop) * side <= 0)
    _check(leg.gross == (leg.exit_price - entry) * side * lots)


def _moves(rows, lane):
    moves = {}
    for r in rows:
        move = getattr(r, lane + "_move")
        if move:
            _check(move.origin not in moves and move.quote == r.publication.step.event)
            moves[move.origin] = move
    return moves


def _native_signals(plan, rows):
    """Rebuild receipt buckets from original quotes, including across closures.

    A prior clock shift does not excuse an unrelated discrepancy. Even if no
    contiguous opening follows a bar, retain that lane's own raw decision.
    """
    voting = plan.policy in VOTES
    floor = 12 if voting and plan.profile == "adverse" else 0
    grid, _ = build_grids(plan.sessions, ("H1",), plan.known_ms, ())
    slots = {s.start_ms: s.slot for s in grid}
    buckets = {}
    for row in rows:
        q = row.publication.step.event
        if not isinstance(q, Quote) or not q.tradeable:
            _check(row.native is None)
            continue
        stamp = q.receipt_ms if voting else q.source_ms
        start = stamp // HOUR * HOUR
        if start >= plan.funded_ms:
            expected = replace(q, source_ms=stamp, ask=max(q.ask, q.bid + floor))
            _check(row.native and row.native.quote == expected
                   and row.native.opening == (start not in buckets))
        else:
            _check(row.native is None)
        buckets.setdefault(start, []).append(q)

    history, signals = [], {}
    for start, quotes in buckets.items():
        prices = [q.bid for q in quotes]
        end = start + HOUR
        history.append(Bar(symbol="EURUSD", frame="H1", slot=slots[start],
                           start_ms=start, end_ms=end, published_ms=end, order=quotes[-1].order,
                           open=prices[0], high=max(prices), low=min(prices), close=prices[-1]))
        if plan.funded_ms <= end < plan.partition.end_ms:
            _check(len(history) >= HISTORY)
            signals[end] = read(tuple(history[-HISTORY:]), plan.policy)
    for row in rows:
        if row.opening and row.opening.end_ms >= plan.funded_ms:
            _check(signals.get(row.opening.end_ms) == row.opening)
    return signals


def _pair(plan, rows, final):
    steps = [r.native for r in rows if r.native]
    ticks = [s.quote for s in steps]
    quotes = [r.publication.step.event for r in rows
              if isinstance(r.publication.step.event, Quote) and r.publication.step.event.tradeable]
    opened, original = _native([*steps, final])
    adapted = _common(rows)
    native_moves, common_moves = _moves(rows, "native"), _moves(rows, "common")
    signals = _native_signals(plan, rows)
    paired = []
    for row in rows:
        for d in row.decisions:
            signal = d.reading
            stamp = signal.end_ms
            if not plan.funded_ms <= stamp < plan.partition.end_ms:
                continue
            first = opened.get(stamp)
            native = signals.get(stamp)
            _check(native and native.origin == signal.origin)
            changes = []
            if native != signal:
                _check(plan.policy in VOTES)
                changes.append("receipt-hour")
            if first:
                source = next(q for q in quotes if q.order == first.quote.order)
                if source.source_ms != first.quote.source_ms:
                    changes.append("receipt-time")
                if source.ask != first.quote.ask:
                    changes.append("spread-floor")
            left = original.pop(signal.origin, None)
            if left is None:
                left = Leg(first.reason, first.quote if first.attempt else None,
                           first.budget) if first else Leg("gap")
            right = adapted.pop(signal.origin, Leg(d.reason))
            _check(right.reason != "claim")
            if d.reason == "claim":
                eligible = next((q for q in quotes if q.order > d.bar.order
                                 and q.receipt_bounds[1] < d.expires_ms
                                 and q.ready_after(d.bar.published_ms + 2000)), None)
                _check(right.attempt == eligible)
            else:
                _check(right.attempt is None)
            a, b = native_moves.pop(signal.origin, None), common_moves.pop(signal.origin, None)
            _audit_leg(left, native, plan, ticks, False, a)
            _audit_leg(right, signal, plan, quotes, True, b)
            changes.extend(_differences(signal if signal.side else native, left, right))
            if a != b:
                changes.append("amendment")
            paired.append(Matched(d, first.quote if first else None, left, right,
                                  tuple(changes), native, a, b))
    _check(not original and not adapted and not native_moves and not common_moves)
    return tuple(paired)


def compare(plan: Plan, tape: tuple[Event, ...]) -> Review:
    """Only completed, supported and financially reconciled cells reach this report."""
    if type(tape) is not tuple or not 1 <= len(tape) <= MAX_EVENTS:
        raise InputError("invalid-control-tape")
    source = input_digest(tape)
    cell = Challenger(plan)
    receipts = tuple(cell.push(event) for event in tape)
    final = cell.finish()
    rows = tuple(r for r in receipts if r)
    pairs = _pair(plan, rows, final)
    _totals([p.native for p in pairs], final.state)
    _totals([p.common for p in pairs], cell.state)
    grid, _ = build_grids(plan.sessions, ("H1",), plan.known_ms, ())
    scheduled = {b.start_ms for b in grid if not b.exclusion and b.start_ms >= plan.funded_ms}
    observed = {r.native.quote.source_ms // HOUR * HOUR for r in rows if r.native and r.native.opening}
    source_hours = {e.source_ms // HOUR * HOUR for r in rows
                    if isinstance(e := r.publication.step.event, Quote) and e.tradeable}
    _check(scheduled <= observed and scheduled <= source_hours)
    # The first mark before the new day's debit closes the preceding UTC day.
    day = plan.funded_ms // DAY_MS
    daily = [(b.day - 1, b.reference) for r in rows for b in r.update.boundaries if b.day > day]
    last = (plan.partition.end_ms - 1) // DAY_MS
    if not daily or daily[-1][0] < last:
        daily.append((last, cell.state.equity))
    _check([d for d, _ in daily] == list(range(day, last + 1)))
    return Review(plan, source, receipts, final, cell.state, len(scheduled),
                  len(scheduled & observed), pairs, tuple(daily))
