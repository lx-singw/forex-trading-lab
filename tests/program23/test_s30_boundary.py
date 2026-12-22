"""S30. Known-bad preflights, retained trials and an invented numerical pass."""

from dataclasses import replace
from datetime import date
from fractions import Fraction as F
from unittest import TestCase

from forex_demo_lab.program23 import eligibility as e, outcomes, runs, study
from forex_demo_lab.program23.balances import Plan
from forex_demo_lab.program23.events import InputError, Quote
from forex_demo_lab.program23.evidence import digest
from forex_demo_lab.program23.funding import Book
from forex_demo_lab.program23.inference import DRAWS, holm


def change(rows, index, item):
    return rows[:index] + (item,) + rows[index + 1:]


class BoundaryTests(TestCase):
    def setUp(self):
        self.plan = e.fixture()

    def deny(self, plan, reason, trial=None):
        trial = trial or e.Trial()
        previous, tip = trial.records, trial.tip
        with self.assertRaisesRegex(InputError, "^" + reason + "$"):
            trial.attempt(plan)
        self.assertEqual(trial.records[:-1], previous)
        event = trial.records[-1]
        self.assertEqual((event.number, event.prior, event.reason),
                         (len(previous) + 1, tip, reason))
        self.assertEqual(event.request_digest, digest(plan) if type(plan) is e.Proposal else None)
        self.assertEqual(trial.tip, digest(event))
        return trial

    def test_invented_only(self):
        self.assertEqual(digest(self.plan), e.SEAL)
        for mode in ("validation", "sealed-validation", "development-performance",
                     "synthetic-secret"):
            trial = self.deny(replace(self.plan, mode=mode), "invalid-proposal")
            self.assertNotIn(mode, repr(trial.records))
        for bad in (None, (), [], object()):
            self.deny(bad, "invalid-proposal")
        self.deny(replace(self.plan, h_sign=True), "changed-seal")
        self.deny(replace(self.plan, opening=self.plan.opening[1:]), "changed-seal")
        self.deny(replace(self.plan, chunks=self.plan.chunks[:1]), "source-pair")
        self.deny(replace(self.plan, features=()), "changed-seal")
        for symbol, archive, start, end in (("EURUSD", "primary", 1, 1),
                                            ("GBPUSD", "foreign", 0, 3),
                                            ("unknown", "primary", 1, 2)):
            with self.assertRaisesRegex(InputError, "invalid-restriction"):
                e.Trial((e.Restriction(symbol, archive, "protected", start, end),))

    def test_protected_preload(self):
        for i, part in enumerate(self.plan.chunks):
            # The reviewed preload starts exactly at the end of a protected interval.
            chunks = change(self.plan.chunks, i, replace(part, first_ms=e.FIRST - 1))
            self.deny(replace(self.plan, chunks=chunks, holdout=digest(chunks)), "protected")
            chunks = change(self.plan.chunks, i, replace(part, first_ms=e.FIRST + 1))
            self.deny(replace(self.plan, chunks=chunks, holdout=digest(chunks)), "short-warmup")
        self.assertTrue(e.Trial().attempt(self.plan).consumed)

    def test_excluded_period(self):
        for symbol in e.SYMBOLS:
            for t in (e.FIRST, e.START - 1, e.START, e.END - 1):
                known = e.Restriction(symbol, "primary", "excluded", t, t + 1)
                trial = self.deny(self.plan, "excluded", e.Trial((known,)))
                self.assertFalse(trial.records[0].consumed)
            at_end = e.Restriction(symbol, "primary", "excluded", e.END, e.END + 1)
            self.assertTrue(e.Trial((at_end,)).attempt(self.plan).consumed)

    def test_prior_exposure(self):
        # Same interval, either archive. The peer alone also disqualifies the joint study.
        for symbol in e.SYMBOLS:
            for archive in ("primary", "alternative"):
                for first in (e.START - 1, e.START):
                    seen = e.Restriction(symbol, archive, "exposed", first, first + 1)
                    trial = self.deny(self.plan, "exposed", e.Trial((seen,)))
                    self.deny(self.plan, "quarantined", trial)

    def test_future_feature(self):
        for i, edge in enumerate(self.plan.features):
            for field in ("observed_ms", "confirmed_ms", "received_ms"):
                future = replace(edge, **{field: edge.decision_ms + 1})
                plan = replace(self.plan, features=change(self.plan.features, i, future))
                self.deny(plan, "noncausal-feature")
        # Even an otherwise plausible history count cannot come from after funding.
        row = replace(self.plan.histories[0], as_of_ms=e.START + 1)
        self.deny(replace(self.plan, histories=change(self.plan.histories, 0, row)),
                  "incompatible-history")

    def test_changed_holdout(self):
        self.deny(replace(self.plan, holdout="0" * 64), "changed-commitment")
        for i, part in enumerate(self.plan.chunks):
            chunks = change(self.plan.chunks, i, replace(part, revision=part.revision + 1))
            revised = replace(self.plan, chunks=chunks)
            self.deny(revised, "changed-commitment")
            self.deny(replace(revised, holdout=digest(chunks)), "changed-source")

    def test_late_parameter_and_log(self):
        trial = self.deny(replace(self.plan, spread_limit=16), "changed-seal")
        self.deny(self.plan, "quarantined", trial)
        self.assertEqual([r.reason for r in trial.records], ["changed-seal", "quarantined"])
        self.assertFalse(any(r.consumed for r in trial.records))
        self.assertNotEqual(trial.records[0].request_digest, e.SEAL)
        self.assertEqual(trial.records[1].request_digest, e.SEAL)
        other = self.deny(replace(self.plan, spread_limit=14), "changed-seal")
        self.assertNotEqual(other.tip, digest(trial.records[0]))

    def test_jea_coverage(self):
        for policy in ("JEA-A", "JEA-B", "JEA-C", "JEA-D"):
            i = e.CORE.index(policy)
            row = self.plan.histories[i]
            self.assertEqual(row.policy, policy)
            rest = tuple(pair for pair in row.observed if pair[0] != "M10")
            self.assertIn(("M10", 120), row.observed)
            for counts in (rest, rest + (("M10", 119),)):
                changed = replace(row, observed=counts)
                self.deny(replace(self.plan, histories=change(self.plan.histories, i, changed)),
                          "incomplete-grid")

    def test_common_start(self):
        i = e.CORE.index("JEA-C")
        changed = replace(self.plan.histories[i], start_ms=e.START + 1)
        self.deny(replace(self.plan, histories=change(self.plan.histories, i, changed)),
                  "incompatible-history")
        key = ("JEA-C", "adverse")
        j = next(j for j, cell in enumerate(self.plan.opening) if cell[:2] == key)
        state = Book("adverse", funded_ms=e.START - 1).state
        opened = change(self.plan.opening, j, (*key, state))
        self.deny(replace(self.plan, opening=opened), "funding-not-reset")

    def test_no_carry(self):
        t = e.START - 1
        quote = Quote(seq=1, order=1, receipt_ms=t, source_ms=t, bid=110000, ask=110010)
        held = Book("adverse", funded_ms=t).post(
            quote, plan=Plan(1, "buy", 110015, 109915), enter=True).state
        pending = Book("adverse", funded_ms=t).post(
            quote, plan=Plan(2, "buy", 109995, 109895)).state
        self.assertGreater(held.held, 0)
        self.assertGreater(pending.reserved, 0)
        for policy in ("IE-A", "TM-A"):
            i = next(i for i, pair in enumerate(self.plan.opening)
                     if pair[:2] == (policy, "adverse"))
            fresh = Book("adverse", funded_ms=e.START).state
            for bad in (held, pending, replace(fresh, equity=F(10001)), replace(fresh, waiting=3)):
                opened = change(self.plan.opening, i, (policy, "adverse", bad))
                self.deny(replace(self.plan, opening=opened), "funding-not-reset")
            self.assertEqual(self.plan.opening[i][2], fresh)
            j = e.CORE.index(policy)
            history = self.plan.histories[j]
            self.assertEqual(history.policy, policy)
            for bad in (replace(history, continuous=False), replace(history, eligible_weeks=119)):
                rows = change(self.plan.histories, j, bad)
                self.deny(replace(self.plan, histories=rows),
                          "incomplete-grid" if bad.continuous else "incompatible-history")
            self.assertTrue(e.Trial().attempt(self.plan).consumed)

    def test_post_validation_search(self):
        trial = e.Trial()
        first = trial.attempt(self.plan)
        self.assertEqual((first.reason, first.consumed), ("invented-only", True))
        for hours in ((3,), (10,), (14,), (4, 11, 15), tuple(range(24))):
            self.deny(replace(self.plan, c_hours=hours), "post-validation-window-search", trial)
        self.deny(replace(self.plan, h_sign=-1), "post-validation-peer-search", trial)
        self.deny(self.plan, "already-consumed", trial)
        self.assertTrue(all(r.consumed for r in trial.records))
        self.assertEqual([r for r in trial.records if r.reason == "invented-only"], [first])
        self.assertEqual(digest(self.plan), e.SEAL)


class ReleaseTests(TestCase):
    @classmethod
    def setUpClass(cls):
        start, end = ((date(y, 1, 1) - study.EPOCH).days for y in (2001, 2003))
        days = tuple(d for d in range(start, end) if (d + 3) % 7 < 5)
        cls.calendar = study.Calendar("validation", days)
        cls.cells = {}
        for policy in e.CORE:
            for cost in e.PROFILES:
                moves = (tuple(1 + i % 2 for i in range(len(days)))
                         if policy == "ICT-E" else (0,) * len(days))
                ledger = outcomes.example(policy, "validation", cost, days, moves)
                o = outcomes.summarize(ledger, days)
                if not o.valid:
                    raise AssertionError(o.reason)
                cls.cells[policy, cost] = study.Cell(policy, o.status, o.reason, digest(ledger), o)

        # Every sample mean of {1,2} is below twice the observed 1.5, for any block
        # and any resampled indices. Exact zero exceedances without sampling noise.
        probabilities = {}
        for left, right in study.QUESTIONS:
            a, b = (cls.cells[p, "adverse"].outcome.daily for p in (left, right))
            values = tuple(x - y for x, y in zip(a, b, strict=True))
            if set(values) == {0}:
                p = None
            elif set(values) == {1, 2} and max(values) * len(values) < 2 * sum(values):
                p = F(1, DRAWS + 1)
            else:
                raise AssertionError("unproven-tail")
            probabilities[left + ">" + right] = p
        cls.decisions = holm(probabilities)
        cls.questions = tuple(
            study.Question(r.id, "tested", len(days), len(days), True, r.reject)
            if probabilities[r.id] is not None else
            study.Question(r.id, "zero-variance", 0, 0, None, None)
            for r in cls.decisions
        )

    def test_numerical_pass(self):
        self.assertEqual((self.calendar.full_years, len(self.calendar.days)), ((2001, 2002), 522))
        self.assertEqual(len(self.decisions), 57)
        self.assertEqual({r.id for r in self.decisions if r.reject}, {"ICT-E>CASH", "ICT-E>C00"})
        self.assertEqual({r.adjusted for r in self.decisions if r.reject}, {F(57, 50001)})
        for c in e.PROFILES:
            o = self.cells["ICT-E", c].outcome
            self.assertEqual((o.trades, o.net, o.without_best_trade), (522, 783, 781))
        screens = list(study._screens(self.calendar, self.cells, self.questions))
        self.assertEqual([s.policy for s in screens if not s.failures], ["ICT-E"])
        self.assertEqual({s.policy: s.disposition for s in screens},
                         {p: "requires-independent-review" if p == "ICT-E" else "inconclusive"
                          for p in study.CANDIDATES})
        # A numerical result cannot open a new run mode in S05.
        for mode in (runs.RunMode.DEVELOPMENT_PERFORMANCE, runs.RunMode.SEALED_VALIDATION,
                     "demo", "live"):
            with self.assertRaisesRegex(InputError, "disabled-mode"):
                runs.replay(replace(runs.manifest(), mode=mode))

    def test_separate_reviews(self):
        # Perturb one gate at a time. All other inputs are intentionally frozen.
        def check(cells, questions, reason):
            screen = next(s for s in study._screens(self.calendar, cells, questions)
                          if s.policy == "ICT-E")
            self.assertEqual((screen.disposition, screen.failures), ("inconclusive", (reason,)))

        cells = self.cells.copy()
        cells["C03", "base"] = study.Cell("C03", "unavailable", "missing-adapter", None, None)
        check(cells, self.questions, "incomplete-core")

        cells = self.cells.copy()
        days = self.calendar.days
        changes = (-1,) * (len(days) - 1) + (len(days),)
        ledger = outcomes.example("ICT-E", "validation", "adverse", days, changes)
        o = outcomes.summarize(ledger, days)
        self.assertEqual((o.net, o.without_best_trade), (1, -521))
        cells["ICT-E", "adverse"] = study.Cell("ICT-E", o.status, o.reason, digest(ledger), o)
        check(cells, self.questions, "winner-concentration")

        fragile = tuple(replace(q, decisions_agree=False, all_blocks_positive=False)
                        if q.id == "ICT-E>C00" else q for q in self.questions)
        check(self.cells, fragile, "unconfirmed-C00")
