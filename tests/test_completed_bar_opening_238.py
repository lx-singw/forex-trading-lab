import unittest

from forex_demo_lab.elliott_sessions_146 import HOUR
from forex_demo_lab.trendline import quotes
from test_trendline_data_163 import calendar, descriptor
from test_trendline_quotes_185 import document, row
from tools.completed_bar_opening_238 import audit


class CompletedBarOpeningTests(unittest.TestCase):
    def setUp(self):
        self.source = descriptor(calendar((12,), partial=True))
        self.start = self.source["calendar"]["scope"]["start"]
        self.close = self.start + 4 * HOUR
        self.decision = self.close + 2000
        self.opening = self.close + HOUR
        self.seal = self.opening + HOUR + 2000
        self.history = [row(self.start + offset * HOUR, "1.1", "1.1001") for offset in range(4)]

    def tape(self, rows, *, liquidation=None):
        if liquidation is None:
            liquidation = self.start + 11 * HOUR
        return quotes.Tape(document(self.source, rows, liquidation=liquidation))

    def run_audit(self, tape, cutoff, decision=None):
        return audit(tape, trigger_end=self.close, decision_at=self.decision if decision is None else decision,
                     as_of=cutoff)

    def test_reports_paired_opening_only_at_completed_bar_seal(self):
        opened = row(self.opening + 50, "1.1004", "1.10065", self.opening + 110)
        same_time = row(self.opening + 50, "1.1006", "1.10065", self.opening + 110)
        last = row(self.opening + HOUR - 1, "1.1001", "1.1002", self.seal)
        tape = self.tape([*self.history, opened, same_time, last])
        pending = self.run_audit(tape, self.seal - 1)
        self.assertEqual("PENDING_COMPLETED_BAR", pending["status"])
        self.assertNotIn("first_quote", pending["opening"])
        report = self.run_audit(tape, self.seal)
        self.assertEqual("COMPLETED_BAR_AVAILABLE", report["status"])
        self.assertEqual(self.decision, report["h4_available_at"])
        opening = report["opening"]
        self.assertEqual(5, opening["first_quote"]["sequence"])
        self.assertEqual("2.5", opening["first_quote"]["spread_pips"])
        self.assertEqual("0.5", opening["minimum_sealed_spread_pips"])
        self.assertEqual((50, 110), (opening["source_lag_ms"], opening["receipt_lag_ms"]))
        self.assertFalse(opening["boundary_pair_observed"])
        self.assertEqual({"open": "1.1004", "high": "1.1006", "low": "1.1001", "close": "1.1001"},
                         opening["bid_ohlc"])
        self.assertIsNone(report["actual_counts"])

    def test_post_seal_and_next_window_quotes_cannot_replace_opening(self):
        too_late = row(self.opening + HOUR - 1, "1.2", "1.2001", self.seal + 1)
        next_window = row(self.opening + HOUR, "1.3", "1.3001", self.seal + 1)
        tape = self.tape([*self.history, too_late, next_window])
        report = self.run_audit(tape, self.seal + 1)
        self.assertEqual("MISSING_QUOTE_BY_SEAL", report["status"])
        self.assertEqual(1, report["opening"]["observed_after_seal"])
        self.assertNotIn("first_quote", report["opening"])

    def test_missing_h4_child_blocks_decision_even_with_opening_data(self):
        opening = row(self.opening, "1.2", "1.2001")
        tape = self.tape([*self.history[:-1], opening])
        report = self.run_audit(tape, self.seal)
        self.assertEqual("H4_UNAVAILABLE_AT_DECISION", report["status"])
        self.assertIsNone(report["opening"])

    def test_expiry_uses_seal_and_liquidation_uses_scheduled_start(self):
        entry = self.close + 3 * HOUR
        tape = self.tape([*self.history, row(entry, "1.2", "1.2001")])
        report = self.run_audit(tape, entry + HOUR + 2000, decision=entry - 1)
        self.assertEqual("COMPLETED_BAR_AFTER_EXPIRY", report["status"])
        self.assertTrue(report["opening"]["boundary_pair_observed"])
        self.assertFalse(report["opening"]["seal_by_expiry"])
        stopped = self.tape(self.history, liquidation=entry)
        self.assertEqual("NO_SCHEDULED_ENTRY", self.run_audit(stopped, entry, decision=entry - 1)["status"])
