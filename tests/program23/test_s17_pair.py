"""S17. Compare common opportunities and independently executable outcomes."""

from dataclasses import replace
from fractions import Fraction as F
import unittest

from forex_demo_lab.program23.events import InputError
from forex_demo_lab.program23.turtle_review import compare, pair

from .turtle_tapes import BASE, CONTACT, RAID, RETURN, at, fixture, midnight


class PairTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.worked = compare(*fixture(), "base")

    def test_aligned_accounts_and_costs(self):
        self.assertEqual(self.worked, compare(*fixture(), "base", reverse=True))
        for result, delta, edge, reward, risk, later in (
                (self.worked, "136.16", 40, 798, 53, 93),
                (compare(*fixture(short=True), "adverse"), "110.85", 40, 795, 56, 96)):
            match, = result.matches
            a, b = match.immediate, match.recovery
            self.assertEqual((match.raw, match.funded), ("both", "both"))
            self.assertEqual(a.path.key, b.path.key)
            self.assertEqual((match.delay_ms, match.improvement), (60000, edge))
            self.assertEqual((a.remaining_ms, b.remaining_ms), (287000, 227000))
            self.assertEqual((a.room, b.room), (F(reward, risk), F(reward - edge, later)))
            self.assertEqual(match.contribution, F(delta))
            self.assertEqual(result.daily_difference, (0, 0, F(delta)))
            self.assertEqual((a.reason, b.reason), ("target", "target"))
            self.assertEqual(len(result.recovery.outcomes), 2)

    def test_g06_near_escape_misses_immediate_but_permits_return(self):
        for short in (False, True):
            changes = ((CONTACT, 1200, 10), (CONTACT + 1000, 1201, 10))
            result = compare(*fixture(short=short, overrides=changes), "base")
            m, = result.matches
            self.assertEqual((m.raw, m.funded), ("both", "return-only"))
            self.assertEqual(m.immediate.reason, "escaped-gap")
            self.assertEqual(m.immediate.decision.source_ms, midnight() + CONTACT + 1000)
            self.assertIsNone(m.immediate.entry)
            self.assertIsNone(m.improvement)
            self.assertEqual(m.recovery.trigger.source_ms, midnight() + RETURN)
            self.assertEqual(m.recovery.entry.source_ms, midnight() + RETURN + 3000)
            self.assertEqual(result.daily_difference, (0, 0, -F("180.24")))

    def test_g07_unfinished_low_cannot_rewrite_entry_or_protection(self):
        reference = self.worked.immediate
        end = self.worked.matches[0].immediate.entry.order
        for low in (1151, 1100):
            changed = fixture(overrides=((RAID + 30000, low, 10),))
            result = compare(*changed, "base")
            self.assertNotEqual(result.immediate.source_digest, reference.source_digest)
            self.assertEqual(reference.rows[:end], result.immediate.rows[:end])
            m, = result.matches
            self.assertEqual(m.immediate.terms.plan.stop, BASE + 1149)
            if low == 1151:
                self.assertEqual(m.immediate, self.worked.matches[0].immediate)
                self.assertEqual(m.funded, "both")
            else:
                self.assertEqual((m.raw, m.funded), ("breach-only", "breach-only"))
                self.assertEqual((m.immediate.reason, m.recovery.reason), ("stop", "far-edge"))
                self.assertEqual(m.immediate.stop_gap, 49)
                self.assertEqual(m.contribution, -F("44.40"))

    def test_gap_after_both_decisions_and_mismatched_evidence(self):
        result = compare(*fixture(outcome="gap"), "base")
        m, = result.matches
        self.assertEqual((m.immediate.stop_gap, m.recovery.stop_gap), (49, 49))
        self.assertEqual(result.daily_difference, (0, 0, -F("8.16")))
        g, other = self.worked.immediate, self.worked.recovery
        for wrong in (g, replace(other, profile="adverse"), result.recovery,
                      replace(result.recovery, source_digest=g.source_digest)):
            with self.assertRaisesRegex(InputError, "incompatible-turtle-books"):
                pair(g, wrong)
        altered = g.outcomes[:-1] + (replace(g.outcomes[-1], entry=None),)
        for wrong in (replace(g, outcomes=altered), replace(g, days=other.days)):
            with self.assertRaisesRegex(InputError, "altered-turtle-summary"):
                pair(wrong, other)

    def test_recovery_does_not_inherit_a_failed_spread_decision(self):
        changes = ((CONTACT + 3000, 1190, 16), (CONTACT + 3001, 1190, 10))
        result = compare(*fixture(overrides=changes), "base")
        m, = result.matches
        self.assertEqual((m.raw, m.funded), ("both", "return-only"))
        self.assertEqual(m.immediate.reason, "spread")
        self.assertEqual(m.immediate.decision.source_ms, midnight() + CONTACT + 3000)
        self.assertFalse(m.immediate.fills)
        self.assertEqual(m.recovery.net, F("180.24"))

    def test_reprice_the_return_at_exactly_two_r_and_one_point_less(self):
        # 1242 - 1149 = 93. The later decision needs 186 points to T.
        for target in (1428, 1427):
            result = compare(*fixture(reference=(target, 1000, 1400)), "base")
            m, = result.matches
            self.assertEqual(m.raw, "both")
            self.assertEqual(m.immediate.room, F(target - 1202, 53))
            self.assertEqual(m.recovery.decision.source_ms, midnight() + RETURN + 3000)
            if target == 1428:
                self.assertEqual((m.funded, m.recovery.room), ("both", 2))
            else:
                self.assertEqual((m.funded, m.recovery.reason), ("breach-only", "room"))
                self.assertFalse(m.recovery.fills)

    def test_spent_morning_stays_in_the_pair_with_zero_change(self):
        changes = ((at(5), 1200, 10), (at(5, 5), 1280, 10))
        result = compare(*fixture(overrides=changes), "adverse")
        m, = result.matches
        self.assertEqual((m.raw, m.funded), ("neither", "neither"))
        self.assertEqual(m.immediate.reason, "no-fresh-gap")
        self.assertEqual(m.recovery.reason, "no-fresh-gap")
        self.assertEqual(result.daily_difference, (0, 0, 0))
