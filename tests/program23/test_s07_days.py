"""Proven UTC transitions around equal-time, delayed and missing observations."""

from copy import deepcopy
from dataclasses import replace
from fractions import Fraction as F
import unittest

from forex_demo_lab.program23 import Clock, InputError, Quote
from forex_demo_lab.program23.balances import DAY_MS, advance, mark
from forex_demo_lab.program23.funding import Book, Exit, Plan
from forex_demo_lab.program23.sizing import costs


MON, WED, FRI = (n * DAY_MS for n in (4, 6, 8))
LONG = Plan(1, "buy", 111000, 110891, cap_steps=20)
SHORT = Plan(1, "sell", 111000, 111150, cap_steps=10)


def price(seq, when, bid, *, order=None):
    return Quote(seq=seq, order=seq if order is None else order, source_ms=when, receipt_ms=when,
                 bid=bid, ask=bid + 10)


def midnight(seq, order, when):
    return Clock(seq=seq, order=order, receipt_ms=when)


class DayTests(unittest.TestCase):
    def test_seven_elapsed_weekdays_both_profiles_and_directions(self):
        # One continuous synthetic position, no weekend prices. Compare the
        # exact debits with a hand schedule per 0.10 lot, including zero days.
        for profile, side, bid, base_debit in (
            ("base", "buy", 110988, "0.30"), ("adverse", "buy", 110985, "0.60"),
            ("base", "sell", 111002, "0.15"), ("adverse", "sell", 111005, "0.30"),
        ):
            book = Book(profile, funded_ms=MON)
            plan = replace(LONG, cap_steps=10) if side == "buy" else SHORT
            initial = book.post(price(1, MON, bid), plan=plan, enter=True).state
            week = book.post(midnight(1, 2, MON + 7 * DAY_MS))
            debits = [F(base_debit) * k for k in (1, 1, 3, 1, 1, 0, 0)]
            self.assertEqual([r.carry for r in week.boundaries], debits)
            self.assertEqual([r.reference for r in week.boundaries],
                             [initial.equity - sum(debits[:i]) for i in range(7)])
            self.assertEqual((week.state.cash, week.state.equity),
                             (initial.cash - sum(debits), initial.equity - sum(debits)))
            self.assertEqual(week.state.stop, plan.stop)

    def test_threshold_loss_exactly_latches_on_gap(self):
        # IE/X12. Ordinary cost 109 + 2 + 7. Impose a 20-step deposit ceiling.
        for bid, expected, latch in ((110510, "9900.20", False), (110509, "9900", True),
                                     (110508, "9899.80", True)):
            book = Book("base", funded_ms=MON)
            book.post(price(1, MON, 110988), plan=LONG, enter=True)
            stop = price(2, MON + 1, bid)
            exits = (Exit("stop", bid - 2),)
            row = book.post(stop, exits=exits)
            self.assertEqual((row.state.cash, row.state.paused), (F(expected), latch))
            self.assertEqual(row.state.pauses, int(latch))
            self.assertIsNone(book.post(stop, exits=exits))
            self.assertEqual(book.state, row.state)
            if latch:
                refused = book.post(price(3, MON + 2, 110988), plan=replace(LONG, origin=2),
                                    enter=True)
                self.assertEqual((refused.rejection, refused.entered), ("paused", 0))

    def test_floating_pause_survives_recovery_and_restart(self):
        # Prior day has a large unrealized gain. The retracement to the new
        # pause threshold is still well above the protective stop.
        book = Book("base", funded_ms=MON)
        book.post(price(1, MON, 110988), plan=LONG, enter=True)
        end = MON + DAY_MS
        peak = book.post(price(2, end - 1, 116009)).state
        self.assertEqual((peak.equity, peak.peak), (11000, 11000))
        boundary = midnight(1, 3, end)
        rolled = book.post(boundary)
        self.assertEqual((rolled.carry, rolled.state.reference), (F("0.6"), 11000))
        lost = book.post(price(3, end + 1, 115462, order=4))
        self.assertEqual((lost.state.equity, lost.state.max_drawdown), (10890, F(1, 100)))
        self.assertEqual((lost.state.held, lost.state.stop, lost.state.paused), (20, LONG.stop, True))
        restored = deepcopy(book)
        self.assertIsNone(restored.post(boundary))
        self.assertEqual(restored.state, lost.state)
        back = restored.post(price(4, end + 2, 116012, order=5))
        self.assertEqual((back.state.equity, back.state.drawdown, back.state.paused), (11000, 0, True))
        self.assertEqual(back.state.last_recovery_ms, end + 2)
        closed = restored.post(price(5, end + 3, 116012, order=6), exits=(Exit("clock", 116010),))
        self.assertEqual((closed.state.held, closed.state.cash, closed.state.paused), (0, 11000, True))
        self.assertEqual(restored.post(price(6, end + 4, 111020, order=7), claim=2).rejection,
                         "paused")
        fresh = restored.post(midnight(2, 8, end + DAY_MS), claim=3).state
        self.assertEqual((fresh.reference, fresh.paused, fresh.waiting, fresh.pauses),
                         (11000, False, 3, 1))

    def test_weekend_reopening_gap_after_missed_daily_observations(self):
        # JEA/X13. Arrival of one later quote must process each closure boundary first.
        result = []
        for explicit in (False, True):
            book = Book("base", funded_ms=FRI)
            book.post(price(1, FRI, 111002), plan=SHORT, enter=True)
            self.assertEqual(book.post(price(2, FRI + 1, 110981)).state.equity, 10000)
            rows = []
            if explicit:
                for i in range(1, 4):
                    event = midnight(i, i + 2, FRI + i * DAY_MS)
                    rows.extend(book.post(event).boundaries)
                    book = deepcopy(book)
                    self.assertIsNone(book.post(event))
            gap = price(3, FRI + 3 * DAY_MS, 111991, order=6 if explicit else 3)
            change = book.post(gap, exits=(Exit("stop", 112003),))
            rows.extend(change.boundaries)
            self.assertEqual([r.day for r in rows], [9, 10, 11])
            self.assertEqual([r.carry for r in rows], [F("0.15"), 0, 0])
            self.assertEqual([r.reference for r in rows], [10000, F("9999.85"), F("9999.85")])
            self.assertEqual((change.state.cash, change.state.reference, change.state.paused),
                             (F("9898.85"), F("9999.85"), True))
            result.append((rows, change.state))
        self.assertEqual(*result)

    def test_pending_at_midnight_owes_nothing_then_exit_pays_carry(self):
        end = WED + DAY_MS
        book = Book("base", funded_ms=end - 2)
        book.post(price(1, end - 2, 111020), plan=LONG)
        row = book.post(price(2, end, 110990), enter=True)
        self.assertEqual((row.carry, row.boundaries[0].held, row.entered), (0, 0, 20))
        self.assertEqual(row.state.reference, 10000)
        closed = book.post(price(3, end + DAY_MS, 110990), exits=(Exit("clock", 110988),))
        self.assertEqual((closed.carry, closed.state.held), (F("0.6"), 0))
        self.assertEqual(closed.state.reference, row.state.equity)
        self.assertEqual(closed.state.cash, row.state.equity - F("0.6"))

    def test_partial_exit_tied_with_midnight_pays_on_pre_exit_quantity(self):
        end = WED + DAY_MS
        book = Book("base", funded_ms=end - 1)
        book.post(price(1, end - 1, 110988), plan=replace(LONG, split=True), enter=True)
        row = book.post(price(2, end, 111218), exits=(Exit("first", 111218),))
        self.assertEqual((row.carry, row.exited, row.state.held), (F("1.80"), (10,), 10))
        self.assertEqual(row.boundaries[0].held, 20)

    def test_terminal_unknown_retains_liability_and_rejects_next_day(self):
        book = Book("base", funded_ms=MON)
        book.post(price(1, MON, 110988), plan=LONG, enter=True)
        marker = midnight(1, 2, MON + 15)
        end = book.post(marker, unresolved=True)
        self.assertEqual((end.state.held, end.state.stop, end.state.equity, end.state.free),
                         (20, LONG.stop, None, None))
        self.assertIsNone(book.post(marker, unresolved=True))
        with self.assertRaisesRegex(InputError, "unresolved-settlement"):
            book.post(price(2, MON + DAY_MS, 111500, order=3))
        self.assertEqual(book.state, end.state)
        self.assertEqual(book.state.carry, 0)
        book = Book("base", funded_ms=MON)
        book.post(price(1, MON, 110988), plan=LONG, enter=True)
        with self.assertRaisesRegex(InputError, "invalid-terminal-marker"):
            book.post(price(2, MON + 1, 110000), unresolved=True)

    def test_incomplete_coverage_and_ambiguous_midnight_do_not_reset(self):
        end = WED + DAY_MS
        for unknown in (True, False):
            book = Book("adverse", funded_ms=end - 100)
            old = book.post(price(1, end - 100, 110985), plan=LONG, enter=True).state
            next_price = price(2, end, 111010)
            if unknown:
                next_price = replace(next_price, source_ms=end - 5, receipt_error_ms=2)
            with self.assertRaises(InputError):
                book.post(next_price, covered=unknown)
            self.assertTrue(book.halted)
            self.assertEqual(book.state, old)
            with self.assertRaisesRegex(InputError, "halted"):
                book.post(price(2, end + 1, 111040))
        with self.assertRaises(InputError):
            advance(old, True, costs("base"))
        with self.assertRaises(InputError):
            mark(old, end - 101, F(9900))
