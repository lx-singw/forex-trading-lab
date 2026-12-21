"""ICT/C07. Reuse the daily direction only while the objective and slot survive."""

from copy import deepcopy
from datetime import time
from fractions import Fraction as F
import unittest

from forex_demo_lab.program23.civil import NY, civil_ms
from forex_demo_lab.program23.silver import Silver

from .ict_tapes import BASE, DAY, at, bars, fixture


FIRST, NEXT = at(10, 15), at(14, 15)
BUY = ((FIRST + 2101, 1490, 10), (FIRST + 3000, 1440, 10))
RETURN = ((NEXT + 2101, 1490, 10), (NEXT + 3000, 1440, 10))


class TargetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.prefixes = {}
        cls.addClassCleanup(cls.prefixes.clear)

    def path(self, morning, later=RETURN, *, short=False, profile="base", policy="ICT-C",
             more_proofs=()):
        quotes = bars(at(10)) + morning + bars(at(14)) + later
        proofs = tuple((t, 100) for t in sorted((FIRST, NEXT, *more_proofs)))
        study, tape = fixture(quotes=quotes, proofs=proofs, short=short)
        start = civil_ms(DAY, time(), NY)
        key = short, profile, policy
        if key not in self.prefixes:
            cell = Silver(study, policy=policy, profile=profile)
            prefix = tuple(e for e in tape if e.receipt_ms < start + at(10))
            for e in prefix:
                cell.push(e)
            self.prefixes[key] = study, prefix, cell
        previous, prefix, seed = self.prefixes[key]
        self.assertTrue(previous == study and prefix == tape[:len(prefix)])
        cell = deepcopy(seed)
        rows = {e.receipt_ms - start: cell.push(e) for e in tape[len(prefix):]}
        return rows, cell.finish()

    def test_c07_stop_allows_new_window_but_target_spends_day(self):
        for profile, after_stop, two_trades, one_trade in (
                ("base", "9976.20", "10068.51", "10092.31"),
                ("adverse", "9975.18", "10066.98", "10091.80")):
            with self.subTest(profile=profile):
                later = RETURN + ((NEXT + 4000, 2000, 10),)
                rows, final = self.path(BUY + ((FIRST + 4000, 1319, 10),), later, profile=profile)
                stop = rows[FIRST + 4000].execution
                self.assertEqual(stop.fills[0].kind, "stop")
                self.assertEqual(stop.update.state.cash, F(after_stop))
                self.assertFalse(stop.update.state.occupied or stop.update.state.paused)
                a, = rows[FIRST + 100].attempts
                b, = rows[NEXT + 100].attempts
                self.assertEqual(a.plan, b.plan)
                self.assertNotEqual(a.key, b.key)
                self.assertFalse(b.vetoes)
                self.assertEqual(rows[NEXT + 100].update.state.waiting, b.number)
                self.assertEqual([rows[t + 3000].update.entered for t in (FIRST, NEXT)], [17, 17])
                self.assertEqual(rows[NEXT + 4000].execution.fills[0].kind, "target")
                self.assertEqual(final.cash, F(two_trades))

                won, final = self.path(BUY + ((FIRST + 4000, 2000, 10),), later, profile=profile)
                self.assertTrue(all(won[t] == rows[t] for t in rows if t < FIRST + 4000))
                self.assertEqual(won[FIRST + 4000].execution.fills[0].kind, "target")
                self.assertEqual(won[NEXT + 100].attempts[0].vetoes, ("target-spent",))
                self.assertFalse(won[NEXT + 100].execution.signals)
                self.assertEqual(sum(r.update.entered for r in won.values()), 17)
                self.assertEqual(final.cash, F(one_trade))

    def test_narrow_short_exit_consumes_only_its_account(self):
        # The translated ask target is 1010. A 1005/1010 tick never touches T on bid.
        morning = BUY + ((FIRST + 4000, 1995, 5),)
        end = at(15, 15)
        later = RETURN + bars(at(15)) + ((end + 2101, 1490, 10), (end + 3000, 1440, 10))
        rows, final = self.path(morning, later, short=True, more_proofs=(end,))
        exit_row = rows[FIRST + 4000]
        q = exit_row.update.step.event
        self.assertEqual((q.bid - BASE, q.ask - BASE), (1005, 1010))
        self.assertFalse(any(r.touches for r in rows.values()))
        self.assertEqual(exit_row.execution.fills[0].kind, "target")
        self.assertEqual(final.cash, F("10085.28"))
        self.assertEqual(rows[NEXT + 100].attempts[0].vetoes, ("target-spent",))
        shifted, _ = self.path(morning, later, short=True, policy="ICT-C+1h", more_proofs=(end,))
        self.assertFalse(shifted[end + 100].attempts[0].vetoes)
        self.assertEqual(shifted[end + 3000].update.entered, 16)

    def test_wide_short_bid_touch_spends_target_without_assuming_exit(self):
        for bid, reasons in ((1480, ("target-spent", "busy")), (1319, ("target-spent",))):
            with self.subTest(bid=bid):
                rows, _ = self.path(BUY + ((FIRST + 4000, 2000, 20),
                                           (FIRST + 5000, bid, 10)), short=True)
                contact = rows[FIRST + 4000]
                (day, q), = contact.touches
                self.assertEqual((day, q.bid - BASE, q.ask - BASE), (DAY, 1000, 1020))
                self.assertEqual(contact.update.state.held, 16)
                self.assertFalse(contact.execution.fills)
                if bid == 1319:
                    self.assertEqual(rows[FIRST + 5000].execution.fills[0].kind, "stop")
                self.assertEqual(rows[NEXT + 100].attempts[0].vetoes, reasons)
                self.assertEqual(sum(r.update.entered for r in rows.values()), 16)

    def test_busy_at_first_gap_cannot_rearm_after_release(self):
        second = at(14, 35)
        later = ((NEXT + 2000, 1319, 10),) + bars(at(14, 20)) + (
            (second + 2101, 1490, 10), (second + 3000, 1440, 10))
        rows, final = self.path(BUY, later, more_proofs=(second,))
        first = rows[NEXT + 100]
        self.assertEqual(first.attempts[0].vetoes, ("busy",))
        self.assertEqual(first.update.state.held, 17)
        self.assertEqual(rows[NEXT + 2000].execution.fills[0].kind, "stop")
        self.assertFalse(rows[second + 100].attempts)
        self.assertIn("already-selected", [reason for _, reason in rows[second + 100].ignored])
        self.assertFalse(rows[second + 3000].update.state.occupied)
        self.assertEqual(final.cash, F("9976.20"))

    def test_spread_rejection_consumes_only_that_window(self):
        second = at(10, 35)
        morning = ((FIRST + 2101, 1490, 16), (FIRST + 2102, 1490, 10)) + bars(at(10, 20)) + (
            (second + 2101, 1490, 10), (second + 3000, 1440, 10))
        rows, _ = self.path(morning, more_proofs=(second,))
        self.assertEqual(rows[FIRST + 2101].execution.vetoes, ("spread",))
        self.assertFalse(rows[FIRST + 2102].update.state.occupied)
        self.assertIn("already-selected", [reason for _, reason in rows[second + 100].ignored])
        self.assertFalse(any(r.update.entered for t, r in rows.items() if t < NEXT))
        self.assertEqual(rows[NEXT + 3000].update.entered, 17)

    def test_gap_beyond_daily_room_latches_even_after_flat(self):
        for profile, stop, cash in (("base", 798, "9887.97"), ("adverse", 795, "9886.95")):
            with self.subTest(profile=profile):
                rows, final = self.path((BUY[0], (FIRST + 3000, 800, 10)), profile=profile)
                gap = rows[FIRST + 3000].execution
                self.assertEqual(gap.actions, ("entry", "protect", "stop", "pause"))
                self.assertEqual([f.price - BASE for f in gap.fills], [1450, stop])
                self.assertEqual(gap.update.state.cash, F(cash))
                self.assertTrue(gap.update.state.paused)
                self.assertFalse(gap.update.state.occupied)
                candidate = rows[NEXT + 100]
                self.assertFalse(candidate.attempts[0].vetoes)
                self.assertEqual(candidate.execution.blocked, (candidate.attempts[0].number,))
                self.assertEqual(candidate.update.rejection, "paused")
                self.assertEqual((final.cash, final.pauses), (F(cash), 1))
                self.assertFalse(rows[NEXT + 3000].update.entered)
