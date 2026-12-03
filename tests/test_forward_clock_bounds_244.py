import unittest

from tools.forward_clock_bounds_244 import UtcBounds, compare_opening, report


class ForwardClockBoundsTests(unittest.TestCase):
    def test_uncertainty_and_missing_evidence(self):
        cases = report()["cases"]
        for name in ("uncertain_with_known_local_order", "unknown_source_clock"):
            with self.subTest(case=name):
                self.assertEqual("UNRESOLVED", cases[name]["paired_quote_boundary"])
                self.assertTrue(cases[name]["local_decision_before_quote"])
        self.assertEqual("OUTSIDE_BOUNDARY", cases["receipt_definitely_late"]["paired_quote_boundary"])
        self.assertEqual("AT_BOUNDARY", cases["exact"]["paired_quote_boundary"])

    def test_strict_decision_cutoff_with_inclusive_bounds(self):
        opening = 100
        bounds = UtcBounds(opening, opening)
        for decision, expected in (
            (UtcBounds(92, 99), "BEFORE_OPENING"),
            (UtcBounds(92, 100), "UNRESOLVED"),
            (bounds, "AT_OR_AFTER_OPENING"),
            (None, "UNRESOLVED"),
        ):
            with self.subTest(decision=decision):
                row = compare_opening(opening, source=bounds, receipt=bounds, decision=decision,
                                      local_decision_ordinal=1, local_quote_ordinal=2)
                self.assertEqual(expected, row["decision_vs_opening"])

    def test_inconsistent_clocks_and_ordinals(self):
        cases = report()["cases"]
        for name in ("source_cannot_precede_receipt", "local_order_conflicts_with_utc_bounds"):
            with self.subTest(case=name):
                self.assertEqual("CLOCK_CONTRADICTION", cases[name]["paired_quote_boundary"])
                self.assertEqual("CLOCK_CONTRADICTION", cases[name]["decision_vs_opening"])
        impossible_chain = compare_opening(
            100, source=UtcBounds(120, 140), receipt=UtcBounds(80, 140), decision=UtcBounds(90, 110),
            local_decision_ordinal=2, local_quote_ordinal=1,
        )
        self.assertEqual("CLOCK_CONTRADICTION", impossible_chain["decision_vs_opening"])
        with self.assertRaisesRegex(ValueError, "distinct ordinals"):
            compare_opening(100, source=None, receipt=None, decision=None,
                            local_decision_ordinal=1, local_quote_ordinal=1)
        with self.assertRaisesRegex(ValueError, "clock bounds are reversed"):
            UtcBounds(101, 100)
