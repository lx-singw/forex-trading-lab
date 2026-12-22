"""S18. Count all four funded outcomes on the same London date."""

from dataclasses import replace
from fractions import Fraction as F
import unittest

from forex_demo_lab.program23.events import InputError
from forex_demo_lab.program23.fingerprints import input_digest
from forex_demo_lab.program23.fourth import LONDON
from forex_demo_lab.program23.fourth_review import Book, _outcomes, compare, pair
from forex_demo_lab.program23.pilot import _days

from .london_tapes import BASE, CONFIRM, M15, OPEN, RECLAIM, at, fixture, midnight
from .test_s18_exit import play, prefix


def scenario(**options):
    """Replay both accounts on suffixes with an exactly matching pre-open history."""
    study, tape = fixture(history=20, **options)
    books = []
    for policy in LONDON:
        engine, rows = play(policy, **options)
        state = engine.state
        books.append(Book(study, policy, "base", input_digest(tape), rows, state,
                          _days(study, "base", rows, state), _outcomes(policy, rows, state)))
    return pair(*books)


class PairTests(unittest.TestCase):
    @classmethod
    def tearDownClass(cls):
        prefix.cache_clear()

    def test_shared_origin_two_costs_and_reversed_order(self):
        for profile, delta in (("base", "-42.10"), ("adverse", "-33.80")):
            report = compare(*fixture(), profile, reverse=profile == "adverse")
            m, = report.matches
            self.assertEqual((m.raw, m.funded, m.delay_ms), ("both", "both", M15))
            self.assertEqual(m.turn.path.key, m.reclaim.path.key)
            self.assertEqual(m.turn.offered.reclaim, m.reclaim.offered.reclaim)
            self.assertIsNone(m.reclaim.offered.turn)
            self.assertIsNotNone(m.turn.offered.turn)
            self.assertEqual(m.turn.signal.anchor, BASE + 1180)
            self.assertEqual(m.turn.signal.target, BASE + 1600)
            self.assertEqual(m.reclaim.signal.target, m.turn.signal.target)
            self.assertEqual(m.turn.entry.source_ms, midnight() + CONFIRM + 4000)
            self.assertEqual(m.reclaim.entry.source_ms, midnight() + RECLAIM + 4000)
            self.assertEqual(m.turn.terms.plan.entry - m.reclaim.terms.plan.entry, 20)
            self.assertEqual(report.daily_difference, (0, F(delta)))
            self.assertEqual(m.contribution, F(delta))
            if profile == "base":
                self.assertEqual(report, compare(*fixture(), profile, reverse=True))

    def test_reclaim_rejection_cannot_disqualify_the_later_turn(self):
        for short in (False, True):
            changes = ((RECLAIM + 4000, 1220, 16), (RECLAIM + 4001, 1220, 10))
            report = scenario(short=short, overrides=changes)
            m, = report.matches
            self.assertEqual((m.raw, m.funded), ("both", "turn-only"))
            self.assertIsNone(m.delay_ms)
            self.assertEqual((m.reclaim.reason, m.reclaim.fills), ("spread", ()))
            self.assertEqual((m.turn.reason, m.contribution), ("target", F("102.30")))

    def test_spent_during_turn_processing_is_a_real_control_exit(self):
        for offset in (CONFIRM, CONFIRM + 2000, CONFIRM + 4000):
            report = scenario(overrides=((offset, 1600, 10),))
            m, = report.matches
            self.assertEqual(m.funded, "reclaim-only")
            self.assertEqual(m.raw, "reclaim-only" if offset == CONFIRM else "both")
            self.assertEqual((m.turn.reason, m.reclaim.reason), ("target-spent", "target"))
            self.assertEqual(m.reclaim.exit.source_ms, midnight() + offset)
            self.assertEqual(m.contribution, -F("144.40"))
            self.assertFalse(m.turn.fills)

    def test_same_extremes_opposite_order_changes_only_the_existing_trade(self):
        offers = []
        for first, second, reason, delta in ((1600, 1170, "target", "-144.40"),
                                             (1170, 1600, "stop", "28.40")):
            changes = ((RECLAIM + 6000, first, 10), (RECLAIM + 7000, second, 10))
            report = scenario(overrides=changes)
            m, = report.matches
            offers.append(m.reclaim.offered)
            self.assertEqual((m.raw, m.funded), ("reclaim-only", "reclaim-only"))
            self.assertIsNone(m.turn.entry)
            self.assertEqual((m.reclaim.reason, m.contribution), (reason, F(delta)))
            self.assertEqual(m.reclaim.exit.source_ms, midnight() + RECLAIM + 6000)
        self.assertEqual(offers[0], offers[1])

    def test_neither_keeps_the_common_date_and_each_rejection(self):
        for changes, raw, why in (
                (((OPEN, 1600, 10),), "neither", "target-spent"),
                (((RECLAIM + 2000, 1200, 10),), "reclaim-only", "retested-near"),
                (((RECLAIM + 4000, 1220, 16), (CONFIRM + 4000, 1240, 16)), "both", "spread")):
            report = scenario(overrides=changes)
            m, = report.matches
            self.assertEqual((m.raw, m.funded), (raw, "neither"))
            self.assertEqual((m.reclaim.reason, m.turn.reason), (why, why))
            self.assertEqual(report.daily_difference, (0, 0))

    def test_turn_must_still_have_two_r_of_room_after_slippage(self):
        # Entry 1319 gives room of 281 for distance 140. One point more fails.
        for bid, funded in ((1307, "both"), (1308, "reclaim-only")):
            changes = ((CONFIRM + 4000, bid, 10), (CONFIRM + 4001, 1240, 10))
            m, = scenario(overrides=changes).matches
            self.assertEqual(m.funded, funded)
            self.assertEqual(m.turn.decision.source_ms, midnight() + CONFIRM + 4000)
            if bid == 1307:
                self.assertEqual(m.turn.room, F(281, 140))
            else:
                self.assertEqual(m.turn.reason, "room")

    def test_e05_last_decision_before_ten_needs_both_clocks_clear(self):
        cutoff = at(10)
        for early in (True, False):
            # E0's reclaim or E's turn ends at 09:45. The publication lag
            # varies by one millisecond while the last bid stays fixed.
            start = at(9, 30) if early else at(9, 15)
            for lead in (2001, 2002):
                report = scenario(through=start, proofs=((at(9, 45), M15 - lead),),
                                  overrides=((cutoff - 1, 1240, 10),))
                m, = report.matches
                item = m.reclaim if early else m.turn
                self.assertEqual(item.signal.expires_ms, midnight() + cutoff)
                self.assertEqual(item.ready_ms, midnight() + cutoff - lead + 2000)
                if lead == 2001:
                    self.assertEqual((item.reason, item.entry), ("deadline", None))
                    self.assertEqual(item.decision.receipt_ms, midnight() + cutoff)
                else:
                    self.assertEqual(item.entry.source_ms, midnight() + cutoff - 1)
                    self.assertEqual(item.reason, "target")

    def test_late_reclaim_expires_early_account_only(self):
        # S is proved one millisecond before E0 expires. The following turn
        # still publishes one second after the boundary, within its own deadline.
        m, = scenario(proofs=((RECLAIM, M15 - 1),)).matches
        self.assertEqual((m.raw, m.funded), ("both", "turn-only"))
        self.assertEqual(m.reclaim.reason, "deadline")
        self.assertEqual(m.reclaim.decision.source_ms, midnight() + CONFIRM)
        self.assertEqual(m.turn.reason, "target")

    def test_calendar_equity_and_trade_summary_are_bound_to_receipts(self):
        report = scenario()
        changed = scenario(outcome="gap")
        a, b = report.turn, report.reclaim
        for wrong in (a, replace(b, profile="adverse"), changed.reclaim,
                      replace(changed.reclaim, source_digest=a.source_digest)):
            with self.assertRaisesRegex(InputError, "incompatible-london-books"):
                pair(a, wrong)
        altered = b.outcomes[:-1] + (replace(b.outcomes[-1], entry=None),)
        for wrong in (replace(b, outcomes=altered), replace(b, days=a.days)):
            with self.assertRaisesRegex(InputError, "altered-london-summary"):
                pair(a, wrong)
