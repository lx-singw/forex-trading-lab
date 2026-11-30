import unittest

from forex_demo_lab.trendline import study
from tools.trendline_chronology_242 import assess_proposal, report


class TrendlineChronologyTests(unittest.TestCase):
    def test_incidental_prices_block_validation_and_preserve_development_scope(self):
        plan = study.draft()
        development = ("2015-01-01", "2016-01-01", "2018-01-01")
        validation = ("2017-01-01", "2018-01-01", "2020-01-01")
        proposal = assess_proposal(plan, development, validation)
        self.assertIn({"code": "validation_previously_exposed", "scope": "validation", "state": "BLOCKED"},
                      proposal["study_blockers"])
        self.assertNotIn("validation_previously_exposed", {r["code"] for r in proposal["phase_10_blockers"]})
        self.assertIsNone(proposal["phase_10_feasibility"]["actual_counts"])
        self.assertFalse(plan["history"]["exposures"])

    def test_forward_proposals_distinguish_protected_warmup_from_clean_dates(self):
        diagnostic = report()
        proposals = diagnostic["proposals"]
        immediate = proposals["immediate_forward_validation"]
        self.assertEqual({"date_quarantined", "date_reserved_untouched"},
                         {row["code"] for row in immediate["study_blockers"] if row["scope"] == "validation"})
        for name in ("historical_development_forward_validation", "forward_only"):
            with self.subTest(name=name):
                self.assertFalse(proposals[name]["study_blockers"])
                self.assertEqual("UNAVAILABLE", proposals[name]["study_status"])
        self.assertFalse(diagnostic["capture_authorized"])
        self.assertFalse(diagnostic["study_dates_assigned"])
