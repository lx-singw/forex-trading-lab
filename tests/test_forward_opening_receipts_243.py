import unittest

from tools.forward_opening_receipts_243 import opening_timing, report, utc_nanoseconds


class ForwardOpeningReceiptTests(unittest.TestCase):
    def test_nanoseconds_survive_epoch_conversion(self):
        boundary = utc_nanoseconds("2027-01-06T14:00:00Z")
        self.assertEqual(1, utc_nanoseconds("2027-01-06T14:00:00.000000001Z") - boundary)
        self.assertEqual(1, boundary - utc_nanoseconds("2027-01-06T13:59:59.999999999Z"))
        for invalid in ("2027-01-06T14:00:00", "2027-01-06T14:00:00.0000000001Z"):
            with self.subTest(label=invalid), self.assertRaises(ValueError):
                utc_nanoseconds(invalid)

    def test_boundary_pair_and_delayed_slot_have_independent_requirements(self):
        cases = report()["cases"]
        self.assertTrue(cases["exact_open"]["exact_boundary_pair"])
        for name in ("late_source_and_receipt", "on_time_source_late_receipt"):
            with self.subTest(case=name):
                self.assertTrue(cases[name]["false_boundary_if_floored_to_ms"])
                self.assertFalse(cases[name]["exact_boundary_pair"])
        tied = cases["decision_then_quote_at_boundary"]
        self.assertTrue(tied["decision_precedes_receipt"])
        self.assertFalse(tied["opening_is_strictly_after_decision"])
        reopen = cases["reopen_quote_before_decision"]
        self.assertFalse(reopen["decision_precedes_receipt"])
        self.assertFalse(reopen["opening_is_strictly_after_decision"])

    def test_inconsistent_clock_and_unresolved_order_fail(self):
        start = "2027-01-06T14:00:00Z"
        with self.assertRaisesRegex(ValueError, "source leads"):
            opening_timing(start, "2027-01-06T14:00:00.000000001Z", start, start,
                           quote_ordinal=2, decision_ordinal=1)
        with self.assertRaisesRegex(ValueError, "distinct receipt ordinals"):
            opening_timing(start, start, start, start, quote_ordinal=1, decision_ordinal=1)
