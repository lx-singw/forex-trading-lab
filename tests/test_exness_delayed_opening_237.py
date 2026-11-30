from types import SimpleNamespace
import unittest

from tools.exness_delayed_opening_237 import selection


class ExnessDelayedOpeningTests(unittest.TestCase):
    def test_decision_at_boundary_selects_following_hour(self):
        hours = tuple(SimpleNamespace(start=start, end=start + 10) for start in (20, 30, 40))
        chosen = selection(hours, (20, 30, 40), close=10, expiry=40, decision=20,
                           liquidation=40, month_end=45)
        self.assertIs(chosen, hours[1])

    def test_expiry_liquidation_and_month_end_enforced(self):
        hours = tuple(SimpleNamespace(start=start, end=start + 10) for start in (20, 30, 40))
        for expiry, liquidation, month_end in ((30, 40, 45), (40, 30, 45), (40, 40, 39)):
            with self.subTest(expiry=expiry, liquidation=liquidation, month_end=month_end):
                self.assertIsNone(selection(hours, (20, 30, 40), close=10, expiry=expiry, decision=20,
                                            liquidation=liquidation, month_end=month_end))
