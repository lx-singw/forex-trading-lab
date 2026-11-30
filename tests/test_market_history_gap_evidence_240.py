import unittest

from tools.market_history_gap_evidence_240 import HOUR, compare, utc_minute


class MarketHistoryGapEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.start = utc_minute("2020-12-25T08:00:00Z")
        self.end = utc_minute("2020-12-25T22:00:00Z")
        self.response = {
            "dataset": "fx/global", "feed": "swfx", "ticker": "EURUSD", "timeframe": "1m",
            "references": 8, "reliable": True,
            "start": "2020-12-25T07:00:00Z", "end": "2020-12-25T22:59:00Z",
            "bars": 960, "present": 60,
            "breaks": [{"start": "2020-12-25T08:00:00Z", "end": "2020-12-25T21:59:00Z"}],
            "ranges": [
                {"start": "2020-12-25T08:00:00Z", "end": "2020-12-25T22:00:00Z",
                 "kind": "venue_break", "bars": 840},
                {"start": "2020-12-25T22:00:00Z", "end": "2020-12-25T23:00:00Z",
                 "kind": "market_wide", "bars": 60},
            ],
            "missing": {"venue_break": 840, "market_wide": 60, "this_ticker": 0, "reasons": {}},
        }

    def test_inclusive_notice_excludes_following_weekend_hour(self):
        row = compare(self.response, self.start, self.end, HOUR)
        self.assertEqual(14, row["ev_hours_corroborated"])
        self.assertEqual({"market_wide": 60}, row["following_hour"])
        self.assertEqual("2020-12-25T22:00:00+00:00", row["break_end_exclusive_utc"])

        self.response["breaks"][0]["end"] = "2020-12-25T22:00:00Z"
        with self.assertRaisesRegex(ValueError, "in-query venue gaps differ"):
            compare(self.response, self.start, self.end, HOUR)

    def test_half_open_ranges_reject_double_counting_boundary(self):
        self.response["ranges"][0].update(end="2020-12-25T22:01:00Z", bars=841)
        with self.assertRaisesRegex(ValueError, "overlapping gap range"):
            compare(self.response, self.start, self.end, HOUR)
