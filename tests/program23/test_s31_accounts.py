"""GD coverage against frozen protocol metadata. All edits are in-memory negatives."""

from collections import Counter
import csv
import io
from pathlib import Path
import runpy
from unittest import TestCase
from unittest.mock import patch

from forex_demo_lab.program23.history import minima
from forex_demo_lab.program23.panel import CANDIDATES, MATCHES, PROFILES, REFERENCES


FOLDER = Path(__file__).resolve().parents[2] / "docs/strategy-program/s31"
REVIEW = runpy.run_path(str(FOLDER / "accounts.py"))


class AccountReviewTests(TestCase):
    def setUp(self):
        raw = REVIEW["_read"](FOLDER / "cells.csv")
        self.rows = list(csv.DictReader(io.StringIO(raw), strict=True))

    def reject(self, reason):
        buffer = io.StringIO(newline="")
        writer = csv.DictWriter(buffer, fieldnames=REVIEW["FIELDS"], lineterminator="\n")
        writer.writeheader()
        writer.writerows(self.rows)
        with self.assertRaisesRegex(ValueError, reason + "$"):
            REVIEW["_reconcile"](buffer.getvalue())

    def mutate(self, policy, key, new, partition="development", profile="base"):
        row, = (r for r in self.rows if (r["id"], r["partition"], r["profile"]) ==
                (policy, partition, profile))
        old, row[key] = row[key], new
        self.reject("-" + key)
        row[key] = old

    def test_exact_four_panels(self):
        summary = REVIEW["check"]()
        self.assertEqual(summary["cells"], 208)
        self.assertEqual((summary["admitted"], summary["reduced_approvals"]), (0, 0))
        for part in ("development", "validation"):
            self.assertEqual(summary["partitions"][part], {"BLOCKED": 84, "WITHHELD": 20})
            for cost in PROFILES:
                cells = [r for r in self.rows if r["partition"] == part and r["profile"] == cost]
                self.assertEqual(Counter(r["status"] for r in cells),
                                 {"BLOCKED": 42, "WITHHELD": 10})
                for role, ids in (("candidate", CANDIDATES), ("matched", MATCHES),
                                  ("incumbent", REFERENCES)):
                    self.assertCountEqual([r["id"] for r in cells if r["role"] == role], ids)

    def test_history_keys_match_s27_floors(self):
        floors = {
            "CASH": {}, "HOURLY": {"H1": 201},
            "CL": dict(H4=120, H1=201, M15=120, M5=120),
            "JEA": dict(W1=120, D1=120, H4=120, H1=201, M15=120, M10=120),
            "IE": dict(H4=120, H1=201, complete_sixteens=120),
            "TM": dict(full_W1=120, H4=120, H1=201, M15=240, M5=240),
            "ICT": dict(prior_regular_NY_day=1, evening=1),
        }
        floors["TM_LONDON"] = dict(floors["TM"], regular_London_days=20, overnight_quarters=28)
        for row in self.rows:
            if row["role"] != "conditional":
                self.assertEqual(floors[row["history"]], minima(row["id"]))
        self.mutate("TM-E0", "history", "TM")
        self.mutate("IE-S", "history", "HOURLY")

    def test_missing_extra_and_duplicate_slots(self):
        last = self.rows.pop()
        self.reject("account-cell-count")
        self.rows += [last, last]
        self.reject("account-cell-count")
        self.rows.pop()
        self.rows[-1] = self.rows[-2]
        self.reject("-profile")

    def test_altered_header_and_extra_field(self):
        raw = REVIEW["_read"](FOLDER / "cells.csv")
        with self.assertRaisesRegex(ValueError, "account-schema"):
            REVIEW["_reconcile"](raw.replace("partition", "profile", 1))
        with self.assertRaisesRegex(ValueError, "account-cell-width"):
            REVIEW["_reconcile"](raw.replace(",NO\n", ",NO,\n", 1))

    def test_revision_required_before_reconciliation(self):
        for key in REVIEW["SOURCES"]:
            with self.subTest(key=key), patch.dict(REVIEW["SOURCES"], {key: "0" * 64}):
                with self.assertRaisesRegex(ValueError, "account-source-revision"):
                    REVIEW["check"]()

    def test_no_partial_approval_or_hiding_ict_h(self):
        self.mutate("C00", "reduced", "YES")
        self.mutate("ICT-A", "status", "ADMITTED", profile="adverse")
        self.rows = [r for r in self.rows if r["id"] != "ICT-H"]
        self.reject("account-cell-count")

    def test_peer_is_direct_only_for_h(self):
        self.assertEqual(Counter(r["id"] for r in self.rows if r["peer"] != "none"), {"ICT-H": 4})
        self.mutate("ICT-H", "peer", "none")
        self.mutate("ICT-H", "clock", "NY")
        self.mutate("ICT-A0", "peer", "GBPUSD_M5")

    def test_cash_needs_same_dated_panel(self):
        self.mutate("CASH", "status", "ADMITTED")
        self.mutate("CASH", "marks", "none")
        self.mutate("CASH", "risk", "UTC")
        self.mutate("CASH", "grids", "none")

    def test_preserve_clocks_risk_and_terminal_obligations(self):
        self.mutate("CL-C", "exit", "full + terminal")
        self.mutate("ICT-C+1h", "exit", "16:00-16:15 London")
        self.mutate("TM-E", "exit", "16:00-16:15 NY")
        self.mutate("JEA-C", "grids", "H4 H1 M15")
        self.mutate("C07", "risk", "flat")
        self.mutate("AGREE2", "marks", "venue")

    def test_no_validation_access_or_quality_inference(self):
        self.mutate("JEA-D", "status", "ELIGIBLE", "validation")
        self.mutate("ICT-H", "blocker", "FAILED_QUOTES", "validation", "adverse")
        self.mutate("CASH", "reduced", "YES", "validation")
        self.mutate("TM-B50", "blocker", "NO_SCOPE", "validation")

    def test_s26_requirements_supersede_setup_grids(self):
        lines = [r for r in self.rows if r["id"].startswith("TRL_")]
        self.assertEqual(len(lines), 20)
        for r in lines:
            expected = "D1 H4 H1" if r["id"] in ("TRL_FXR_M", "TRL_BRK3_E1_D1") else "H4 H1"
            self.assertEqual((r["basis"], r["grids"]), ("midpoint", expected))
        self.mutate("TRL_FXR_M", "grids", "H4 H1")
        self.mutate("TRL_BRK3_E1_D1", "grids", "H4 D1")
        self.mutate("TRL_BNC_E1", "basis", "bid")
        self.mutate("TRL_BRK2_E1", "history", "253 per frame")

    def test_conditional_exclusions_survive_both_profiles(self):
        for profile in PROFILES:
            self.mutate("MIX50_D", "status", "BLOCKED", profile=profile)
            self.mutate("EWPB_D124", "blocker", "NO_SEAL", "validation", profile)
            self.mutate("EW_FULL_V1", "exit", "native + terminal", profile=profile)
