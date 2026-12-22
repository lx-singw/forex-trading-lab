"""S27 independent exact replay of funded S08 receipts, in thousandths of a USD.

Inputs are chart admission/cancellation, frozen deadlines and the observed quotes.
Do not use engine prices, sizing, fills, marks, carry or summaries as an oracle.
"""

from dataclasses import dataclass
from datetime import date, timedelta
from fractions import Fraction as F
from math import ceil

from forex_demo_lab.program23 import Quote


DAY = 86_400_000
INITIAL = 10_000_000
# Slip in points, one-way fee and daily long/short carry in mills per 0.01 lot.
RATES = {"base": (2, 35, 30, 15), "adverse": (5, 50, 60, 30)}


def check(label, actual, expected):
    if actual != expected:
        raise AssertionError(f"{label} expected {expected}, observed {actual}")


@dataclass
class Order:
    side: int
    origin: int
    entry: int
    stop: int
    target: int
    first: int | None
    units: int
    budget: F
    risk: int
    basis: int
    spread: int
    moved: bool = False


class Ledger:
    def __init__(self, policy, profile, start):
        self.policy, self.profile = policy, profile
        self.slip, self.fee, self.long, self.short = RATES[profile]
        self.day, self.peak_ms = start // DAY, start
        self.equity = self.peak = self.reference = INITIAL
        self.gross = self.fees = self.carry = self.qty = self.pauses = 0
        self.paused = False
        self.depth = F(0)
        self.duration = 0
        self.mark_ms = self.trough_ms = self.recovery_ms = None
        self.order = None

    @property
    def cash(self):
        return INITIAL + self.gross - self.fees - self.carry

    def mark(self, now, value):
        if value >= self.peak:
            if self.equity < self.peak:
                self.recovery_ms = now
                self.duration = max(self.duration, now - self.peak_ms)
            self.peak, self.peak_ms = value, now
        else:
            self.duration = max(self.duration, now - self.peak_ms)
            draw = F(self.peak - value, self.peak)
            if draw > self.depth:
                self.depth, self.trough_ms = draw, now
        self.mark_ms, self.equity = now, value
        if not self.paused and value * 100 <= 99 * self.reference:
            self.paused = True
            self.pauses += 1

    def rollover(self, day, boundaries):
        check("midnights", len(boundaries), day - self.day)
        for b in boundaries:
            elapsed = date(1970, 1, 1) + timedelta(days=self.day)
            daily = self.long if self.qty and self.order.side == 1 else self.short
            debit = daily * self.qty * (1, 1, 3, 1, 1, 0, 0)[elapsed.weekday()]
            self.day += 1
            self.reference = self.equity
            self.carry += debit
            self.paused = False
            self.mark(self.day * DAY, self.reference - debit)
            check("boundary", (b.day, b.origin, b.held, b.reference, b.carry, b.equity, b.paused),
                  (self.day, self.order.origin if self.qty else None, self.qty,
                   F(self.reference, 1000), F(debit, 1000), F(self.equity, 1000), self.paused))

    def activate(self, signal, q):
        side = 1 if signal.side == "buy" else -1
        spread = q.ask - q.bid
        split = self.policy.startswith("CL-")
        if not q.tradeable or self.paused or spread > 15 or self.equity != self.cash:
            raise AssertionError("ineligible activation")
        pay = q.ask if side == 1 else q.bid
        if signal.limit is None:
            entry = pay + side * self.slip
        else:
            entry = signal.limit + (spread if split and side == 1 else 0)
            if side * (pay - entry) <= 0:
                raise AssertionError("limit already crossed")
        if self.policy.startswith("C0") or self.policy in ("UNANIMOUS", "AGREE2"):
            stop = entry - side * signal.anchor
            target = entry + 2 * side * signal.anchor
        else:
            offset = spread if side == -1 else 0
            stop = signal.anchor + offset - side
            target = signal.target + offset
        distance = (entry - stop) * side
        required = 3 if self.policy.startswith("IE-") or self.policy == "JEA-D" else 2
        if distance <= 0 or (target - entry) * side < required * distance + int(split):
            raise AssertionError("invalid risk or reward")
        loss = 10 * (distance + self.slip) + 2 * self.fee
        room = self.equity - F(self.reference * 99, 100)
        budget = min(F(self.equity, 400), room)
        # Search the legal grid directly, independently of the engine's floors.
        for units in range(100, 0, -2 if split else -1):
            if units * loss <= budget and units * (entry + self.fee) <= self.equity:
                first = entry + 2 * side * distance if split else None
                self.order = Order(side, signal.origin, entry, stop, target, first, units,
                                   budget, units * loss, self.carry, spread)
                return
        raise AssertionError("unfunded activation")

    def settle(self, q, ticket, fills):
        o = self.order
        side = o.side
        market = q.bid if side == 1 else q.ask
        liquidation = market - side * self.slip

        def close(kind, price, n):
            fills.append((kind, price, n))
            self.qty -= n
            self.gross += 10 * side * (price - o.entry) * n
            self.fees += n * self.fee

        if (market - o.stop) * side <= 0:
            close("stop", liquidation, self.qty)
        else:
            if o.first and self.qty == o.units and (market - o.first) * side >= 0:
                close("first", o.first, self.qty // 2)
            if (market - o.target) * side >= 0:
                close("target", o.target, self.qty)
            elif q.source_bounds[0] >= ticket.liquidate_ms and q.receipt_bounds[1] < ticket.end_ms:
                close("clock", liquidation, self.qty)
        if not self.qty:
            self.order = None
            return 0
        floating = self.qty * (10 * (liquidation - o.entry) * side - self.fee)
        if self.policy in ("C07", "C08") and not o.moved:
            charges = self.carry - o.basis + self.qty * (2 * self.fee + 10 * self.slip)
            net = (market - o.entry) * side * 10 * self.qty - charges
            if net >= 5 * self.qty * abs(o.entry - o.stop):
                o.stop = o.entry + side * ceil(F(charges, 10 * self.qty))
                o.moved = True
        return floating

    def transact(self, event, result, update):
        q = event if isinstance(event, Quote) and event.tradeable else None
        fills = []
        entered, protected, floating = 0, None, 0
        # S08 determines which chart intents were admitted or withdrawn.
        prior = result.prior if result else None
        if self.order and not self.qty and "expire" in result.actions:
            self.order = None
        if q and not self.order and prior and prior.terms is None and (
                result.active and result.active.terms):
            self.activate(prior.signal, q)
            if q.source_bounds[0] <= prior.ready_ms:
                raise AssertionError("early activation")
        if self.order and not self.qty:
            o = self.order
            crossed = q and (q.ask <= o.entry if o.side == 1 else q.bid >= o.entry)
            if crossed:
                self.qty = entered = o.units
                protected = o.stop
                self.fees += self.qty * self.fee
                fills.append(("entry", o.entry, self.qty))
            elif "retire" in result.actions:
                self.order = None
        if q:
            if self.qty:
                floating = self.settle(q, prior, fills)
            self.mark(q.receipt_bounds[1], self.cash + floating)
        if result:
            check("fills", [(f.kind, f.price, f.steps) for f in result.fills], fills)
        check("protection", (update.entered, update.protected), (entered, protected))
        check("exit quantities", update.exited, tuple(n for k, _, n in fills if k != "entry"))

    def verify(self, state):
        o = self.order
        n = o.units if o else 0
        reserved = n if not self.qty else 0
        margin = (self.qty or n) * o.entry if o else 0
        check("inventory", (state.held, state.reserved, state.stop),
              (self.qty, reserved, o.stop if self.qty else None))
        if o:
            plan, size = state.commitment.plan, state.commitment.size
            check("terms", (plan.origin, plan.side, plan.entry, plan.stop, plan.split),
                  (o.origin, "buy" if o.side == 1 else "sell", o.entry, o.stop, bool(o.first)))
            check("allocation", (size.steps, size.risk, size.margin, size.entry_fee, size.budget),
                  (n, F(o.risk, 1000), F(o.entry * n, 1000),
                   F(self.fee * n, 1000), o.budget / 1000))
        check("equity", (state.equity, state.last_mark_ms), (F(self.equity, 1000), self.mark_ms))
        check("funds", (state.margin, state.reserved_risk, state.reserved_fee,
                        state.unpaid_exit_fee, state.free),
              (F(margin, 1000), F(o.risk if reserved else 0, 1000),
               F(reserved * self.fee, 1000), F(self.qty * self.fee, 1000),
               F(self.equity - margin - reserved * self.fee, 1000)))
        check("cash", (state.gross, state.fees, state.carry, state.cash),
              tuple(F(v, 1000) for v in (self.gross, self.fees, self.carry, self.cash)))
        check("day", (state.day, state.reference, state.paused, state.pauses),
              (self.day, F(self.reference, 1000), self.paused, self.pauses))
        check("drawdown", (state.peak, state.peak_ms, state.drawdown, state.max_drawdown,
                           state.max_drawdown_ms, state.longest_drawdown_ms,
                           state.last_recovery_ms),
              (F(self.peak, 1000), self.peak_ms, F(self.peak - self.equity, self.peak),
               self.depth, self.trough_ms, self.duration, self.recovery_ms))
        check("incidents", state.incidents, ())

    def advance(self, row, update, result):
        event = update.step.event
        if result:
            check("book quote", result.publication.step.event, event)
            check("book update", result.update, update)
        if hasattr(row, "publication"):
            check("publication", row.publication.step.event, event)
        before = self.cash, self.gross, self.fees, self.carry
        self.rollover(event.receipt_bounds[0] // DAY, update.boundaries)
        self.transact(event, result, update)
        check("postings", (update.state.cash - F(before[0], 1000),
                           update.gross, update.fees, update.carry),
              tuple(F(a - b, 1000) for a, b in
                    zip((self.cash, self.gross, self.fees, self.carry), before, strict=True)))
        if result:
            check("open order", bool(result.active and result.active.terms), bool(self.order))
        if self.order:
            t = result.active.terms
            check("objectives", (t.target, t.first, t.spread, t.profile),
                  (self.order.target, self.order.first, self.order.spread, self.profile))
        self.verify(update.state)


def audit(policy, profile, rows, *, funded_ms=None, events=None):
    """Check all common observations from session start through flat settlement."""
    ledger = previous = active = None
    count = 0
    expected = iter(events) if events is not None else None
    seen = {}
    for row in rows:
        raw = next(expected, None) if expected is not None else None
        if row is None:
            if expected is not None and (raw is None or seen.get(raw.key) != raw):
                raise AssertionError("missing receipt")
            continue  # duplicate delivery, no financial event
        update = getattr(row, "update", row)
        result = getattr(row, "execution", row if hasattr(row, "fills") else None)
        event = update.step.event
        count += 1
        try:
            check("ordinal", event.order, count)
            if expected is not None:
                check("source", event, raw)
                check("duplicate posting", event.key in seen, False)
                seen[event.key] = event
            if ledger is None:
                start = funded_ms if funded_ms is not None else (
                    result.before.peak_ms if result else event.receipt_bounds[0])
                ledger = Ledger(policy, profile, start)
            check("cash-only", result is None, policy == "CASH")
            if result:
                check("prior ticket", result.prior, active)
                if previous:
                    check("prior balance", result.before, previous)
                else:
                    ledger.verify(result.before)
                active = result.active
            ledger.advance(row, update, result)
            previous = update.state
        except AssertionError as exc:
            raise AssertionError(f"{policy}/{profile} event {count} {exc}") from exc
    if not count or active or previous.occupied or ledger.equity != ledger.cash:
        raise AssertionError("empty or unsettled account")
    if expected is not None:
        check("unprocessed input", next(expected, None), None)
    return count
