"""GD decision and custody regressions. No external input or protected observations."""

from dataclasses import replace
from pathlib import Path
import runpy
from unittest import TestCase
from unittest.mock import patch

from forex_demo_lab.program23.eligibility import FIRST, Restriction, Trial, fixture
from forex_demo_lab.program23.events import InputError


S31 = Path(__file__).resolve().parents[2] / "docs/strategy-program/s31"
D = runpy.run_path(str(S31 / "admission.py"))


class DecisionTests(TestCase):
    def setUp(self):
        self.sources = D["rows"]("sources")
        self.routes = D["rows"]("routes")

    def test_all_source_rows(self):
        result = D["sources"](self.sources, self.routes)
        self.assertEqual(result["by_symbol"]["EURUSD"],
                         dict(PARKED=8, BLOCKED=21, INSUFFICIENT=13))
        self.assertEqual(result["by_symbol"]["GBPUSD"], dict(PARKED=8, BLOCKED=34))
        self.assertEqual((result["named_revisions"], result["admitted"]), (1, 0))

    def test_missing_or_duplicated_source(self):
        for rows in (self.sources[1:], [self.sources[1], *self.sources[1:]]):
            with self.assertRaises(ValueError):
                D["sources"](rows, self.routes)
        self.routes[-1] = self.routes[0]
        with self.assertRaisesRegex(ValueError, "route-schema"):
            D["sources"](self.sources, self.routes)

    def test_invented_grant_or_revision(self):
        for column, value in (("use", "development"), ("interval", "assigned"),
                              ("reviewer", "D"), ("revision", "1.0.1")):
            with self.subTest(column=column), self.assertRaisesRegex(ValueError, "source-scope"):
                D["sources"]([dict(self.sources[0], **{column: value}), *self.sources[1:]],
                             self.routes)

    def test_no_transfer_or_parking_override(self):
        for index, symbol in ((1, "eurusd"), (41, "gbpusd")):
            original = [dict(r) for r in self.sources]
            revised = [dict(r) for r in self.routes]
            original[2*index - (2 if symbol == "eurusd" else 1)]["disposition"] = "ADMITTED"
            revised[index-1][symbol] = "ADMITTED"
            with self.assertRaisesRegex(ValueError, "source-decision"):
                D["sources"](original, revised)

    def test_fixed_registers_only(self):
        with patch.object(Path, "read_bytes", side_effect=AssertionError):
            for key in ("validation", "../other", "input", "sources.csv"):
                with self.assertRaises(KeyError):
                    D["rows"](key)
        with patch.object(Path, "read_bytes", return_value=b"unreviewed revision"):
            with self.assertRaisesRegex(ValueError, "register-revision"):
                D["rows"]("sources")

    def test_no_dropped_or_upgraded_proof(self):
        proofs = D["rows"]("proofs")
        with self.assertRaisesRegex(ValueError, "proof-count"):
            D["evidence"](proofs[:-1])
        for n in range(len(proofs)):
            for partition in ("development", "validation"):
                revised = [dict(row) for row in proofs]
                revised[n][partition] = "PASS"
                with self.assertRaisesRegex(ValueError, "proof-scope"):
                    D["evidence"](revised)

    def test_holdout_columns_rejected(self):
        for field in ("file", "quote_count", "preview", "summary", "content_digest"):
            proofs = D["rows"]("proofs")
            proofs[-1][field] = "invented"
            with self.assertRaisesRegex(ValueError, "proof-schema"):
                D["evidence"](proofs)

    def test_decision_cannot_release_counts_or_subset(self):
        windows = runpy.run_path(str(S31 / "exposure.py"))["check"]()
        accounts = runpy.run_path(str(S31 / "accounts.py"))["check"]()
        decision = D["decision"](windows, accounts)
        self.assertEqual((decision["gate"], decision["validation"], decision["market_quality"]),
                         ("BLOCKED", "METADATA_ONLY_BLOCKED", "UNTESTED"))
        self.assertIsNone(decision["first_missing_market_instant"])
        self.assertFalse(decision["counts_authorized"])
        self.assertEqual(decision["retained_questions"], 57)
        for changed in (dict(accounts, reduced_approvals=1), dict(accounts, admitted=1),
                        dict(accounts, direct_peer_cells=0), dict(accounts, withheld=0)):
            with self.assertRaisesRegex(ValueError, "new-review-required"):
                D["decision"](windows, changed)
        with self.assertRaisesRegex(ValueError, "new-review-required"):
            D["decision"](dict(windows, assigned=1), accounts)


class CustodyTests(TestCase):
    def test_no_holdout_mode_or_retry(self):
        trial = Trial()
        request = fixture()
        with self.assertRaisesRegex(InputError, "invalid-proposal"):
            trial.attempt(replace(request, mode="validation"))
        with self.assertRaisesRegex(InputError, "quarantined"):
            trial.attempt(request)
        self.assertFalse(any(row.consumed for row in trial.records))

    def test_alternate_archive_peer_preload(self):
        scope = Restriction("GBPUSD", "alternative", "exposed", FIRST, FIRST+1)
        trial = Trial((scope,))
        with self.assertRaisesRegex(InputError, "exposed"):
            trial.attempt(fixture())
        self.assertFalse(trial.records[0].consumed)

    def test_in_memory_spend_is_local_to_one_instance(self):
        # Counterexample to assuming that S30 provides durable one-use custody.
        request = fixture()
        trial = Trial()
        accepted = trial.attempt(request)
        with self.assertRaisesRegex(InputError, "already-consumed"):
            trial.attempt(request)
        self.assertTrue(trial.records[-1].consumed)
        self.assertEqual(Trial().attempt(request), accepted)
        self.assertEqual(accepted.reason, "invented-only")
