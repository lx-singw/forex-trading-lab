"""Reconcile complete invented cells by originating H1, including missed attempts."""

from dataclasses import dataclass, replace
from fractions import Fraction

from .balances import Account, CAPITAL, DAY_MS, ZERO
from .controls import ControlPlan, Controls, Decision, Observation
from .cutoffs import eligible_close
from .events import Event, InputError, Quote
from .fingerprints import input_digest
from .grids import build_grids
from .hourly import HOUR
from .native_hour import NativeStep
from .sequence import MAX_EVENTS
from .sizing import costs


@dataclass(frozen=True, slots=True)
class Leg:
    reason: str
    attempt: Quote | None = None
    budget: Fraction = ZERO
    steps: int = 0
    entry: int | None = None
    stop: Fraction | None = None
    target: Fraction | None = None
    margin: Fraction = ZERO
    mark: Fraction | None = None
    exit_quote: Quote | None = None
    exit_kind: str = ""
    exit_price: Fraction | None = None
    fees: Fraction = ZERO
    carry: Fraction = ZERO
    gross: Fraction = ZERO
    entry_cash: Fraction = ZERO
    reference: Fraction = ZERO

    @property
    def net(self):
        return self.gross - self.fees - self.carry


@dataclass(frozen=True, slots=True)
class Pair:
    decision: Decision
    opening: Quote | None
    native: Leg
    common: Leg
    differences: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Counts:
    raw: int
    eligible: int
    account_vetoes: int
    attempts: int
    expired: int
    fills: int
    exits: int


@dataclass(frozen=True, slots=True)
class Comparison:
    plan: ControlPlan
    source_digest: str
    rows: tuple[Observation | None, ...]
    final: NativeStep
    state: Account
    scheduled: int
    observed: int
    pairs: tuple[Pair, ...]
    daily_equity: tuple[tuple[int, Fraction], ...]

    def counts(self, lane: str, side: int = 0) -> Counts:
        """Use zero for both directions. Only fully reconciled paths have counts."""
        if lane not in ("native", "common") or type(side) is not int or side not in (-1, 0, 1):
            raise InputError("invalid-count-slice")
        legs = [getattr(p, lane) for p in self.pairs if p.decision.reading.side
                and (not side or side == p.decision.reading.side)]
        vetoes = {"busy", "busy-opening", "paused", "size", "insufficient-margin",
                  "no-budget", "below-minimum", "incident"}
        return Counts(len(legs), sum(l.reason not in {"gap", "no-next-hour", "warmup", "deadline"}
                                     for l in legs),
                      sum(l.reason in vetoes for l in legs),
                      sum(l.attempt is not None for l in legs),
                      sum(l.reason in ("deadline", "expire") for l in legs),
                      sum(bool(l.steps) for l in legs), sum(bool(l.exit_kind) for l in legs))


def _check(ok):
    if not ok:
        raise InputError("control-reconciliation")


def _native(steps):
    opened = {}
    trades = {}
    held = None
    for step in steps:
        if step.opening:
            opened[step.quote.source_ms // HOUR * HOUR] = step
        if step.entered:
            pos = step.state.position
            _check(held is None and pos and step.attempt and pos.origin not in trades)
            held = pos.origin
            trades[held] = Leg("entry", step.quote, step.budget, step.entered, pos.entry,
                               pos.stop, pos.target, pos.margin, step.state.equity, fees=step.fees,
                               entry_cash=step.state.cash + step.fees, reference=step.state.reference)
        if held is not None:
            leg = trades[held]
            leg = replace(leg, carry=leg.carry + step.carry)
            if step.exited:
                _check(step.exited == leg.steps)
                leg = replace(leg, exit_kind=step.exit_kind, exit_quote=step.quote,
                              exit_price=step.exit_price, gross=step.gross, fees=leg.fees + step.fees)
            trades[held] = leg
            if step.exited:
                held = None
    _check(held is None)
    return opened, trades


def _common(rows):
    trades = {}
    for row in rows:
        r = row.execution
        if not r or not r.prior:
            continue
        key = r.prior.signal.origin
        event = r.publication.step.event
        update = r.update
        if update.entered:
            pos = update.state.commitment
            _check(key not in trades and pos and pos.plan.origin == key)
            trades[key] = Leg("entry", event, pos.size.budget, update.entered, pos.plan.entry,
                              pos.plan.stop, r.active.terms.target, pos.margin, update.state.equity,
                              fees=update.fees, entry_cash=r.before.cash,
                              reference=update.state.reference)
        elif r.before.held:
            _check(key in trades)
            leg = trades[key]
            leg = replace(leg, carry=leg.carry + update.carry)
            if update.exited:
                _check(update.exited == (leg.steps,))
                fill, = r.fills
                leg = replace(leg, exit_kind=fill.kind, exit_quote=event, exit_price=fill.price,
                              gross=update.gross, fees=leg.fees + update.fees)
            trades[key] = leg
        elif r.active is None:
            _check(key not in trades)
            if "expire" in r.actions:
                trades[key] = Leg("expire")
            else:
                _check(isinstance(event, Quote) and r.vetoes)
                trades[key] = Leg("invalid-distance" if r.price_veto else r.vetoes[0], event)
    return trades


def _audit_leg(leg, reading, plan, quotes, common):
    if not leg.steps:
        _check(not leg.exit_kind and not leg.net)
        return
    side = reading.side
    distance = reading.grid if common else reading.distance
    rates = costs(plan.profile)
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
    deposit = Fraction(entry, 10) + rates.commission / 2
    legal = [n for n in range(1, 101) if loss * n <= allowance * 100
             and deposit * n <= leg.entry_cash * 100]
    _check(leg.budget == allowance and legal and leg.steps == legal[-1])
    lots = Fraction(leg.steps, 100)
    cost = q.ask - q.bid + rates.slip + rates.commission / 2
    if common:
        cost += rates.slip + rates.commission / 2
    _check(leg.fees == rates.commission * lots and leg.margin == lots * entry / 10
           and leg.mark == leg.entry_cash - lots * cost)
    # A known stop or target must win over a later close, including a more
    # favorable close. Native alone can finish on its original entry tick.
    part = plan.partition
    first_exit = None
    for tick in quotes:
        if tick.order <= q.order:
            continue
        side_price = tick.bid if side == 1 else tick.ask
        if (side_price - leg.stop) * side <= 0:
            first_exit = ("stop", tick)
        elif (side_price - leg.target) * side >= 0:
            first_exit = ("target", tick)
        elif common and eligible_close(tick, part.liquidate_ms, part.end_ms):
            first_exit = ("clock", tick)
        if first_exit:
            break
    if not first_exit and not common:
        first_exit = ("end_of_sample", quotes[-1])
    _check(first_exit == (leg.exit_kind, leg.exit_quote))
    start = q.receipt_ms if common else q.source_ms
    end = leg.exit_quote.receipt_ms if common else leg.exit_quote.source_ms
    units = sum((1, 1, 3, 1, 1, 0, 0)[(day + 3) % 7]
                for day in range(start // DAY_MS, end // DAY_MS))
    _check(leg.carry == units * lots * (rates.long if side == 1 else rates.short))
    price = leg.exit_quote.bid if side == 1 else leg.exit_quote.ask
    if leg.exit_kind == "target":
        _check((price - leg.target) * side >= 0 and leg.exit_price == leg.target)
    else:
        _check(leg.exit_kind in ("stop", "clock" if common else "end_of_sample")
               and leg.exit_price == price - side * rates.slip)
        if leg.exit_kind == "stop":
            _check((price - leg.stop) * side <= 0)
    _check(leg.gross == (leg.exit_price - entry) * side * lots)


def _differences(reading, left, right):
    if not reading.side:
        return ()
    changes = []
    if left.attempt != right.attempt:
        changes.append("timing")
    if reading.distance != reading.grid:
        changes.append("grid")
    for name in ("reason", "entry", "budget", "steps", "margin", "mark", "exit_kind",
                 "exit_quote", "exit_price", "gross", "fees", "carry", "net"):
        if getattr(left, name) != getattr(right, name):
            changes.append(name)
    return tuple(changes)


def _pair(plan, rows, final):
    steps = [row.native for row in rows if row.native]
    quotes = [step.quote for step in steps]
    opened, original = _native([*steps, final])
    adapted = _common(rows)
    signals = {r.opening.end_ms: r.opening for r in rows if r.opening}
    paired = []
    for row in rows:
        for d in row.decisions:
            signal = d.reading
            stamp = signal.end_ms
            if not plan.funded_ms <= stamp < plan.partition.end_ms:
                continue
            first = opened.get(stamp)
            if first:
                _check(signals.get(stamp) == signal)
            left = original.pop(signal.origin, None)
            if left is None:
                left = Leg(first.reason, first.quote if first.attempt else None,
                           first.budget) if first else Leg("gap")
            right = adapted.pop(signal.origin, Leg(d.reason))
            _check(right.reason != "claim")
            if d.reason == "claim":
                first_eligible = next((q for q in quotes if q.order > d.bar.order
                                       and q.receipt_bounds[1] < d.expires_ms
                                       and q.ready_after(d.bar.published_ms + 2000)), None)
                _check(right.attempt == first_eligible)
            else:
                _check(right.attempt is None)
            _audit_leg(left, signal, plan, quotes, False)
            _audit_leg(right, signal, plan, quotes, True)
            paired.append(Pair(d, first.quote if first else None, left, right,
                               _differences(signal, left, right)))
    _check(not original and not adapted)
    return tuple(paired)


def _totals(legs, state):
    _check(not state.held and sum(l.gross for l in legs) == state.gross
           and sum(l.carry for l in legs) == state.carry
           and sum(l.fees for l in legs) == state.fees
           and CAPITAL + sum(l.net for l in legs) == state.cash == state.equity)


def compare(plan: ControlPlan, tape: tuple[Event, ...]) -> Comparison:
    """Only completed, supported and financially reconciled cells reach this report."""
    if type(tape) is not tuple or not 1 <= len(tape) <= MAX_EVENTS:
        raise InputError("invalid-control-tape")
    source = input_digest(tape)
    cell = Controls(plan)
    receipts = tuple(cell.push(event) for event in tape)
    final = cell.finish()
    rows = tuple(r for r in receipts if r)
    pairs = _pair(plan, rows, final)
    _totals([p.native for p in pairs], final.state)
    _totals([p.common for p in pairs], cell.state)
    grid, _ = build_grids(plan.sessions, ("H1",), plan.known_ms, ())
    scheduled = {b.start_ms for b in grid if not b.exclusion and b.start_ms >= plan.funded_ms}
    observed = {r.native.quote.source_ms // HOUR * HOUR for r in rows if r.native and r.native.opening}
    _check(scheduled <= observed)
    # The first mark before the new day's debit closes the preceding UTC day.
    day = plan.funded_ms // DAY_MS
    daily = [(b.day - 1, b.reference) for r in rows for b in r.update.boundaries if b.day > day]
    last = (plan.partition.end_ms - 1) // DAY_MS
    if not daily or daily[-1][0] < last:
        daily.append((last, cell.state.equity))
    _check([d for d, _ in daily] == list(range(day, last + 1)))
    return Comparison(plan, source, receipts, final, cell.state, len(scheduled),
                      len(scheduled & observed), pairs, tuple(daily))
