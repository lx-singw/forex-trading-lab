"""S22. Two real origins with the first B50 commitment held through the second."""

from dataclasses import replace
from fractions import Fraction as F
import unittest

from forex_demo_lab.program23.breaker_review import compare, match
from forex_demo_lab.program23.events import InputError

from .breaker_tapes import BASE, M15
from .depth_tapes import FIRST, SECOND, fixture


ALL = ("TM-B", "TM-B50", "TM-D")


class CapacityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = compare(*fixture(), "base")

    def test_v05_missing_broad_signal_is_an_error_even_when_the_slot_is_busy(self):
        _, common = self.base.matches
        self.assertEqual(common.raw, ALL)
        self.assertEqual(common.b.signal, common.b50.signal)
        with self.assertRaisesRegex(InputError, "missing-b50-signal"):
            match(common.b, replace(common.b50, signal=None), common.d)
        changed = replace(common.b50.signal, limit=common.b50.signal.limit + 1)
        with self.assertRaisesRegex(InputError, "different-breaker-signal"):
            match(common.b, replace(common.b50, signal=changed), common.d)

    def test_v05_later_b_purchase_survives_occupied_b50_and_d_accounts(self):
        first, second = self.base.matches
        self.assertIs(self.base.first_exclusion, first)
        self.assertNotEqual(first.origin.key, second.origin.key)
        self.assertEqual(first.depth, F(787, 1000))
        self.assertEqual(first.excluded_ms, FIRST - M15 + 100)
        self.assertEqual((first.raw, first.funded), (ALL[1:], ALL[1:]))
        self.assertEqual((first.b.reason, first.b.net), ("depth", 0))
        self.assertEqual((first.b50.signal.limit, first.b50.room), (BASE + 1460, 540))
        self.assertEqual(first.b50.terms.plan.stop, BASE + 1212)
        self.assertEqual(first.b50.entry.receipt_ms, FIRST + 62000)
        self.assertEqual((first.b50.size.steps, first.b50.carry, first.b50.net),
                         (9, F("1.08"), F("46.89")))
        self.assertEqual((first.d.size.steps, first.d.net), (11, F("61.71")))
        self.assertEqual((second.depth, second.excluded_ms), (F(55, 71), None))
        self.assertEqual((second.raw, second.funded), (ALL, ("TM-B",)))
        self.assertFalse(second.b.before.occupied)
        self.assertEqual((second.b50.before.held, second.b50.before.stop), (9, BASE + 1212))
        self.assertEqual(second.b50.before.commitment.plan.origin, first.origin.number)
        self.assertEqual((second.b50.reason, second.d.reason), ("occupied", "occupied"))
        self.assertEqual((second.b50.net, second.d.net), (0, 0))
        self.assertEqual((second.b.signal.limit, second.b.room), (BASE + 1580, 380))
        self.assertEqual(second.b.entry.receipt_ms, SECOND + 62000)
        self.assertEqual(second.b.exit.receipt_ms, SECOND + 180000)
        self.assertEqual(first.b50.exit.receipt_ms, SECOND + 181000)
        self.assertEqual((second.b.size.steps, second.b.net), (13, F("48.49")))
        self.assertEqual(self.base.b_minus_b50, (0, F("-21.69"), F("-6.39"), F("29.68")))
        self.assertEqual(sum(self.base.b_minus_b50), F("1.60"))
        self.assertEqual(sum(self.base.b_minus_d), F("-13.22"))

    def test_independent_rollover_and_daily_totals_under_adverse_costs(self):
        other = compare(*fixture(), "adverse", reverse=True)
        first, second = other.matches
        self.assertEqual([m.origin for m in other.matches], [m.origin for m in self.base.matches])
        self.assertEqual(first.b50.carry, F("2.16"))
        self.assertEqual((first.b50.net, first.d.net), (F("45.54"), F("60.06")))
        self.assertEqual((second.b.net, second.b50.reason), (F("48.10"), "occupied"))
        self.assertEqual(other.b_minus_b50, (0, F("-21.15"), F("-5.58"), F("29.29")))
        self.assertEqual(sum(other.b_minus_b50), F("2.56"))
        self.assertEqual(sum(other.b_minus_d), F("-11.96"))
        for cell in (other.b, other.b50, other.d):
            self.assertEqual(sum(day.change for day in cell.days),
                             sum(o.net for o in cell.outcomes))
            self.assertFalse(cell.state.occupied)
