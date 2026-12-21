"""Compare exact S10 references to the untouched 008/019B and 115 rules."""

from dataclasses import replace
from fractions import Fraction as F
from itertools import product
import unittest

from forex_demo_lab.program23.bars import Bar
from forex_demo_lab.program23.events import Quote
from forex_demo_lab.program23.hourly import HOUR, cross
from forex_demo_lab.program23.native_hour import Native

from . import native_reference as frozen


OPEN = 335 * HOUR  # Wednesday 23:00 UTC on the invented clock
MID = 111000


def history(side, *, count=201, low=MID - 25, high=MID + 25, extra=0):
    """Constant bid closes until the final one-point move. TR sum is controllable."""
    bars = []
    level = (low + high) // 2
    for i in range(count):
        start = OPEN + (i - count) * HOUR
        final = i == count - 1
        bars.append(Bar(symbol="EURUSD", frame="H1", slot=i, order=i + 1,
                        start_ms=start, end_ms=start + HOUR, published_ms=start + HOUR,
                        open=level, low=low, high=high + (extra if final else 0),
                        close=level + (side if final else 0)))
    return tuple(bars)


def tick(seq=1001, at=OPEN, bid=MID, spread=10):
    return Quote(seq=seq, order=seq, source_ms=at, receipt_ms=at, bid=bid, ask=bid + spread)


def pair(bars, profile, first):
    # Rebuild exactly the same bid bars by feeding four ticks per native hour.
    # The historical engine gets no signals or forced levels from S10.
    original = frozen.engine(profile, OPEN)
    for i, b in enumerate(bars):
        for j, price in enumerate((b.open, b.high, b.low, b.close)):
            frozen.step(original, tick(4 * i + j + 1, b.start_ms + j, price))
    frozen.step(original, first)
    cell = Native("C00", profile, funded_ms=OPEN)
    row = cell.push(first, cross(bars))
    return original, cell, row


class NativeTests(unittest.TestCase):
    def projection(self, observed, expected):
        # Only the independent archived output is binary floating point.
        # Bound its conversion residue in the quoted unit (point, USD or ratio).
        # Canonical amounts, steps and decisions below use exact assertions.
        self.assertLessEqual(abs(F(observed) - expected), F(1, 10**9))

    def reconciled(self, original, state):
        self.assertEqual(original.paused, state.paused)
        self.assertEqual(original.position is None, state.position is None)
        self.projection(original.balance, state.cash)
        self.projection(original.last_equity, state.equity)
        self.projection(original.day_start_equity, state.reference)
        self.projection(original.peak_tick_equity, state.peak)
        self.projection(original.max_tick_drawdown, state.max_drawdown)
        if original.position:
            p, q = original.position, state.position
            self.assertEqual((p.side, F(str(p.lots)) * 100), (q.side, q.steps))
            self.projection(p.entry * 100000, q.entry)
            self.projection(p.stop * 100000, q.stop)
            self.projection(p.target * 100000, q.target)

    def test_115_cash_abstains_even_on_full_agreement(self):
        for sides in product((-1, 0, 1), repeat=3):
            vote = frozen.cash(sides)
            self.assertEqual((vote.side, vote.stop_distance, vote.reason, vote.features["supporters"]),
                             (0, 0, "cash_reference", []))
        for profile in ("base", "adverse"):
            cell = Native("CASH", profile, funded_ms=OPEN)
            cell.push(tick(), cross(history(1)))
            cell.push(tick(1002, OPEN + 96 * HOUR, 100000))
            result = cell.finish().state
            self.assertEqual((result.cash, result.equity, result.peak), (10000,) * 3)
            self.assertEqual((result.held, result.fees, result.carry, result.max_drawdown),
                             (0, 0, 0, 0))

    def test_uncensored_signal_prefixes_and_exact_ties(self):
        for side in (-1, 0, 1):
            bars = history(side)
            for n in (0, 1, 49, 50, 51, 200, 201):
                signal = cross(bars[:n])
                old = frozen.decide(bars[:n])
                self.assertEqual((signal.side, signal.reason), (old.side, old.reason))
                self.assertEqual(signal.side, side if n == 201 else 0)
                self.assertEqual(signal.previous, None if n < 51 else 0)
                self.assertEqual(signal.current, None if n < 51 else F(signal.side * 3, 100))
                self.assertEqual(signal.distance, 0 if n < 51 else 100)
                self.projection(old.stop_distance * 100000, signal.distance)
                self.assertEqual(old.features, {} if n < 51 else {"fast": 20, "slow": 50})
            # A strict previous difference moves to equality. No new trade.
            tied = list(history(0, count=51))
            tied[0] = replace(tied[0], close=MID + side)
            reading = cross(tuple(tied))
            self.assertEqual((reading.previous, reading.current, reading.side),
                             (F(-side, 50), 0, 0))
            self.assertEqual(frozen.decide(tied).side, 0)

    def test_gap_true_range_and_uncensored_51_bar_cross(self):
        for side in (-1, 1):
            bars = history(side, count=51)
            gap = replace(bars[-1], open=MID + 60 * side, close=MID + 65 * side,
                          high=MID + (70 if side == 1 else -60),
                          low=MID + (60 if side == 1 else -70))
            bars = (*bars[:-1], gap)
            reading, rule = cross(bars), frozen.decide(bars)
            self.assertEqual((rule.side, reading.side, reading.ranges[-1]), (side, side, 70))
            self.assertEqual(reading.distance, F(720, 7))
            self.projection(rule.stop_distance * 100000, reading.distance)
            original, _, row = pair(bars, "base", tick())
            self.assertEqual((row.reason, row.attempt, original.decision_log), ("warmup", False, []))

    def test_opening_is_one_contiguous_opportunity(self):
        for bars, first, reason in (
            (history(1, count=200), tick(), "warmup"),
            (history(0), tick(), "no-cross"),
            (history(1), tick(at=OPEN + HOUR), "gap"),
            (history(1), tick(spread=16), "spread"),
            (history(1, low=MID - 2, high=MID + 2), tick(), "invalid-distance"),
            (history(1, low=MID - 1000, high=MID + 1000), tick(), "size"),
        ):
            with self.subTest(reason=reason):
                old, cell, row = pair(bars, "base", first)
                self.assertEqual((row.reason, row.entered), (reason, 0))
                self.assertEqual(old.spread_rejections, int(reason == "spread"))
                self.assertEqual(old.signals_observed, int(row.attempt))
                nxt = tick(1002, first.source_ms + 1, spread=1)
                frozen.step(old, nxt)
                self.assertEqual(cell.push(nxt).reason, "hold")
                self.assertEqual(cell.state.cash, 10000)
                self.reconciled(old, cell.state)

    def test_019b_fractional_stop_and_capped_target(self):
        for profile, steps, slip, fee in (("base", 22, 2, 7), ("adverse", 21, 5, 10)):
            for side, extra in product((-1, 1), (0, 1)):
                with self.subTest(profile=profile, side=side, extra=extra):
                    bars = history(side, extra=extra)
                    old, cell, opened = pair(bars, profile, tick(at=OPEN + 5000))
                    distance = F(700 + extra, 7)
                    price = MID + (10 if side == 1 else 0) + side * slip
                    lots = F(steps, 100)
                    pos = opened.state.position
                    self.assertEqual((opened.entered, pos.entry, pos.opened_ms, pos.margin),
                                     (steps, price, OPEN + 5000, lots * price / 10))
                    self.assertEqual((pos.stop, pos.target),
                                     (price - side * distance, price + 2 * side * distance))
                    self.assertEqual((opened.budget, opened.fees), (25, lots * fee / 2))
                    # Open 019B marks omit prospective closing fee and slip.
                    equity = 10000 - lots * (10 + slip) - lots * fee / 2
                    self.assertEqual(opened.state.equity, equity)
                    drawdown = (10000 - equity) / 10000
                    self.assertEqual(opened.state.max_drawdown, drawdown)
                    decision, = old.decision_log
                    self.assertEqual((decision["hour_start_ms"], decision["side"]), (OPEN, side))
                    self.projection(decision["stop_distance"] * 100000, distance)
                    self.reconciled(old, cell.state)

                    resumed = frozen.restore(old)
                    overshoot = tick(1002, OPEN + 5001, MID + side * 800)
                    for engine in (old, resumed):
                        frozen.step(engine, overshoot)
                    self.assertEqual(resumed.checkpoint(), old.checkpoint())
                    closed = cell.push(overshoot)
                    self.assertEqual((closed.exit_kind, closed.exited, closed.exit_price),
                                     ("target", steps, pos.target))
                    gross = lots * 2 * distance
                    end = 10000 + gross - lots * fee
                    self.assertEqual((closed.gross, closed.state.fees, closed.state.cash),
                                     (gross, lots * fee, end))
                    self.assertEqual((closed.state.peak, closed.state.max_drawdown), (end, drawdown))
                    trade, = old.trades
                    self.assertEqual(trade["reason"], "target_tick")
                    self.projection(trade["exit"] * 100000, pos.target)
                    self.projection(trade["commission"], lots * fee)
                    self.projection(trade["gross_pnl"], gross)
                    self.reconciled(old, closed.state)

    def test_019b_wednesday_stop_gap_and_loss_pause(self):
        for profile, steps, fee, slip, buy, sell in (
            ("base", 22, 7, 2, F(3), F("1.5")), ("adverse", 21, 10, 5, F(6), F(3)),
        ):
            for side in (-1, 1):
                old, cell, opened = pair(history(side), profile, tick())
                gap = tick(1002, OPEN + HOUR, MID - side * 500)
                frozen.step(old, gap)
                closed = cell.push(gap)
                self.assertEqual((closed.reason, closed.exit_kind, closed.exited),
                                 ("busy", "stop", steps))
                self.assertEqual(closed.exit_price, (gap.bid if side == 1 else gap.ask) - side * slip)
                lots = F(steps, 100)
                debit = 3 * (buy if side == 1 else sell) * lots
                loss = (510 + 2 * slip) * lots
                self.assertEqual((closed.carry, closed.gross, closed.state.fees),
                                 (debit, -loss, fee * lots))
                self.assertEqual(closed.state.cash, 10000 - debit - loss - fee * lots)
                self.assertEqual((closed.state.reference, closed.state.paused),
                                 (opened.state.equity, True))
                trade, = old.trades
                self.assertEqual(trade["reason"], "stop_tick")
                self.projection(trade["swap"], -debit)
                self.projection(trade["exit"] * 100000, closed.exit_price)
                self.reconciled(old, closed.state)

    def test_019b_finish_uses_last_observed_price(self):
        for side in (-1, 1):
            old, cell, opened = pair(history(side), "base", tick())
            old.finish()
            row = cell.finish()
            self.assertEqual((row.exit_kind, row.exited), ("end_of_sample", 22))
            self.assertEqual(row.exit_price, opened.state.position.entry - side * 14)
            self.assertEqual(row.state.cash, F("9995.38"))
            self.reconciled(old, row.state)

    def test_binary_equality_artifacts_are_classified(self):
        # Archived CPython 3.12 computes a residual of ±2^-52 instead of zero.
        # Expose the original decision. The exact rule abstains at the tie.
        base = history(0, count=51, low=109975, high=110025)
        for side in (-1, 1):
            prices = [side, 3 * side] + [0] * 29 + [2 * side] + [0] * 19
            bars = tuple(replace(b, close=b.open + delta)
                         for b, delta in zip(base, prices, strict=True))
            exact = cross(bars)
            self.assertEqual((exact.previous, exact.current, exact.side), (F(-side, 50), 0, 0))
            self.assertEqual(frozen.decide(bars).side, side)

    def test_binary_spread_and_lot_boundaries_are_classified(self):
        old, _, opened = pair(history(1), "base", tick(bid=110001, spread=15))
        self.assertGreater(old.current["spread_pips"], 1.5)
        self.assertEqual((old.spread_rejections, opened.entered), (1, 22))
        for profile, high, distance in (("base", 110059, 116), ("adverse", 110056, 110)):
            bars = history(1, low=110001, high=high)
            old, _, opened = pair(bars, profile, tick())
            self.assertGreater(old.decision_log[0]["stop_distance"] * 100000, distance)
            self.assertEqual((cross(bars).distance, old.position.lots, opened.entered),
                             (distance, 0.19, 20))
