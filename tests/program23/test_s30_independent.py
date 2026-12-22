"""Direct tests of the S30 independent calculations, with no generated inputs."""

import runpy
import unittest
from copy import deepcopy
from fractions import Fraction
from pathlib import Path


Q = runpy.run_path(str(Path(__file__).resolve().parents[2]
                       / "docs/strategy-program/s30/independent.py"))


class IndependentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        core, pairs = Q["_design"]()
        account = Q["_Account"]
        # Deliberately different base and adverse examples. CL-A minus C00 is
        # constant +2. Each idle candidate minus C00 is the published (0,1).
        cls.accounts = {(cost, p): account([0, 0], [], [])
                        for p in core for cost in ("base", "adverse")}
        cls.accounts["adverse", "CL-A"] = account([2, 1], [11025, 11026], [dict(net="3", fill=True)])
        cls.accounts["adverse", "C00"] = account([0, -1], [11026], [dict(net="-1", fill=True)])
        cls.expected = Q["_study"]("validation", pairs, cls.accounts)

    def test_word_order_and_four_date_reference(self):
        sample = Q["_uniform_stream"]()
        self.assertEqual([sample(2**64) for _ in range(3)],
                         [15490591621757619443, 3106278899235618634, 14280691882723296224])
        counts, digest = Q["_draws"](4, 20)
        self.assertEqual(sum(counts.values()), 50_000)
        self.assertEqual(digest, "c7fd3d6e87fec083e8ca01a5428ef52923459db42f2cacf7a24ae1ba3d45a165")
        effect = Q["_effect"]([0, 0, 0, 4], counts)
        self.assertEqual((effect["exceedances"], effect["low"], effect["high"]), (1514, "0", "2"))
        self.assertEqual(Q["_effect"]([4, 0, 0, 0], counts)["exceedances"], 1520)
        self.assertEqual(Q["_effect"]([0, 0, 4, 0], counts)["exceedances"], 1500)

    def test_three_receipts_exact_tails_and_percentiles(self):
        cases = [
            (20, 678, "1/2", "1/2", "745d3d47aea2ca56f8949156d33d9ee6d1335ab815628583e687c55b968fbabe"),
            (5, 2608, "0", "1", "3f0aa3f46ed3ae39b878d5366079eb62386ab59f9a795d41be42851b2afd1711"),
            (60, 250, "1/2", "1/2", "216fd7cb40b99c9c71bd87facb848423838a91c5cd7659119d62a7f81e58dddd"),
        ]
        for run, (block, hits, lo, hi, receipt) in zip(self.expected["runs"], cases, strict=True):
            self.assertEqual((run["block"], run["index_digest"]), (block, receipt))
            rows = {r["id"]: r for r in run["results"]}
            self.assertEqual(len(rows), 57)
            self.assertEqual(list(rows), sorted(rows))
            idle = rows["ICT-H>C00"]
            self.assertEqual((idle["mean"], idle["exceedances"], idle["p"], idle["low"], idle["high"]),
                             ("1/2", hits, str(Fraction(hits + 1, 50001)), lo, hi))
            constant = rows["CL-A>C00"]
            self.assertEqual((constant["mean"], constant["status"], constant["p"], constant["exceedances"]),
                             ("2", "zero-variance", "1", None))
            positive = rows["CL-A>CASH"]
            self.assertEqual((positive["rank"], positive["p"], positive["adjusted"], positive["reject"]),
                             (1, "1/50001", "19/16667", True))

    def test_holm_ties_exact_threshold_and_first_failure(self):
        p = {f"other{i}": Fraction(1) for i in range(53)}
        p["B"] = p["A"] = Fraction(1, 1140)
        p["D"] = p["C"] = (Fraction(1, 1100) + Fraction(1, 1080)) / 2
        results = Q["_holm"](p)
        self.assertEqual([results[k]["rank"] for k in "ABCD"], [1, 2, 3, 4])
        self.assertEqual([results[k]["reject"] for k in "ABCD"], [True, True, False, False])
        self.assertEqual(results["B"]["adjusted"], "1/20")
        self.assertLess(p["D"], Fraction(results["D"]["threshold"]))
        del p["other0"]
        with self.assertRaisesRegex(ValueError, "Holm"):
            Q["_holm"](p)

    def test_statuses_and_mechanical_screens(self):
        questions = self.expected["questions"]
        self.assertEqual([q["id"] for q in questions], list(Q["_design"]()[1]))
        self.assertEqual(questions[0]["by_quarter"], [["2000-Q1", "3"]])
        self.assertEqual(questions[1]["reason"], "zero-variance")
        self.assertIsNone(questions[1]["decisions_agree"])
        self.assertEqual(questions[3]["active_days"], 1)
        self.assertEqual(questions[3]["nonzero_days"], 1)
        screens = self.expected["screens"]
        self.assertEqual((len(screens), sum(s["additional"] is not None for s in screens)), (23, 11))
        self.assertEqual(screens[0]["failures"],
                         ["short-horizon", "short-calendar", "base-trade-count", "base-nonpositive",
                          "adverse-trade-count", "winner-concentration", "unconfirmed-C00"])
        dev = Q["_study"]("development", Q["_design"]()[1], self.accounts)
        self.assertEqual(dev["runs"], [])
        self.assertEqual([q["reason"] for q in dev["questions"]], 57 * ["descriptive-only"])

    def test_dropped_slot_altered_receipt_tail_screen_and_decision_rejected(self):
        Q["_compare"](deepcopy(self.expected), self.expected)
        changes = [
            (("questions", 56, "id"), "ICT-A>ICT-H"),
            (("screens", 22, "additional_failures"), []),
            (("screens", 0, "disposition"), "requires-independent-review"),
            (("runs", 0, "results"), self.expected["runs"][0]["results"][:-1]),
            (("runs", 1, "index_digest"), "0" * 64),
            (("runs", 0, "results", 0, "exceedances"), 0),
            (("runs", 1, "results", 1, "rank"), True),
            (("runs", 2, "results", 1, "reject"), False),
            (("runs", 2, "results", 1, "mean"), "15000000000001/10000000000000"),
        ]
        for path, value in changes:
            with self.subTest(path=path), self.assertRaises(ValueError):
                report = deepcopy(self.expected)
                obj = report
                for key in path[:-1]:
                    obj = obj[key]
                obj[path[-1]] = value
                Q["_compare"](report, self.expected)

    def test_swapped_missing_and_substituted_daily_marks(self):
        identity = ["validation", "adverse", "CASH"]
        status = "complete-without-trades"
        outcome = dict(partition=identity[0], profile=identity[1], policy=identity[2],
                       status=status, days=[11025, 11026], daily=["0", "0"], liabilities=0,
                       opportunities=[], trades=0, year_counts=[[2000, 0]], active_days=[],
                       net="0", without_best_trade="0", max_drawdown="0")
        cell = dict(ledger_digest="example", status=status, outcome=outcome)
        a, b = [identity + [day, "10000", "0", "10000", "example"]
                for day in ("2000-03-09", "2000-03-10")]
        self.assertEqual(Q["_account"](cell, iter([a, b]), *identity).net, 0)
        for rows in ([b, a], [a], [a, a], [a, b[:-1] + ["other"]], [a, b[:4] + ["9999"] + b[5:]]):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                Q["_account"](cell, iter(rows), *identity)


if __name__ == "__main__":
    unittest.main()
