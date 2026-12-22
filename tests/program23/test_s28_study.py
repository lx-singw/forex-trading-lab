"""Synthetic end-to-end inference. Never promote the arithmetic examples."""

from collections import Counter
from dataclasses import replace
from datetime import date
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations
from unittest import TestCase

from forex_demo_lab.program23.events import InputError
from forex_demo_lab.program23.illustration import DAYS, demonstration, witnesses
from forex_demo_lab.program23.outcomes import example
from forex_demo_lab.program23.panel import CANDIDATES, CORE, PROFILES
from forex_demo_lab.program23.study import (
    ALL, EPOCH, QUESTIONS, WITHHELD, Calendar, _screens, build, family_id,
)


preview = lru_cache(maxsize=1)(demonstration)


def favorable():
    days = DAYS[:2]
    ledgers = []
    for p in CORE:
        factor = CANDIDATES.index(p) + 2 if p in CANDIDATES else int(p != "CASH")
        for profile in PROFILES:
            if (p, profile) != ("ICT-C+1h", "adverse"):
                ledgers.append(example(p, "validation", profile, days, (2 * factor, 3 * factor)))
    return build(Calendar("validation", days), tuple(ledgers))


class StudyTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = preview()
        cls.ordered = favorable()
        cls.primary = {r.id: r for r in cls.report.runs[0].results}

    def test_enumeration(self):
        self.assertEqual(len(QUESTIONS), 57)
        self.assertEqual(Counter(p.split("-")[0] for p, _ in QUESTIONS),
                         dict(CL=6, JEA=9, IE=9, TM=12, ICT=21))
        for panel, valid in zip(self.report.panels, (861, 741), strict=True):
            self.assertEqual(tuple(c.policy for c in panel.cells), ALL)
            self.assertEqual([(p.left, p.right) for p in panel.pairs], list(combinations(ALL, 2)))
            counts = Counter(p.group for p in panel.pairs)
            self.assertEqual(counts, dict(candidate=253, incumbent=276, conditional=230,
                                          matched=161, other=406))
            self.assertEqual(sum(p.status == "complete" for p in panel.pairs), valid)
            self.assertEqual(sum(p.status == "withheld" for p in panel.pairs), 465)
            self.assertTrue(all((p.contrast is not None) == (p.status == "complete")
                                for p in panel.pairs))
            self.assertEqual(len(panel.groups), 13)
            for groups, same, other in [(panel.groups[:8], 34, 219), (panel.groups[8:], 50, 203)]:
                self.assertCountEqual([m for g in groups for m in g.members], CANDIDATES)
                self.assertEqual(sum(g.within.available for g in groups), same)
                self.assertEqual(sum(g.across.available for g in groups), other * 2)
            self.assertIsNone(panel.groups[4].within.median_exposure)
            self.assertEqual(family_id("TM-C"), "F8")
            self.assertEqual(panel.groups[0].within.planned, 1)
        self.assertEqual(len(self.report.sensitivity), 42)
        self.assertIsNone(next(d for d in self.report.sensitivity
                               if d.policy == "TM-B50").adverse_minus_base)
        self.assertTrue(all(s.disposition == "inconclusive" and "incomplete-core" in s.failures
                            for s in self.report.screens))

    def test_known_means_and_stability(self):
        for key, mean in (("CL-A>CASH", 1), ("TM-A>CASH", 0), ("JEA-B>JEA-A", 0)):
            r = self.primary[key]
            self.assertEqual((r.status, r.mean, r.p, r.reject, r.low, r.high),
                             ("zero-variance", mean, 1, False, None, None))
        r = self.primary["CL-C>CASH"]
        self.assertEqual((r.mean, r.p), (F(2, 5), F(3497, 50001)))
        self.assertEqual(sum(q.decisions_agree is False for q in self.report.questions), 10)
        self.assertIn("winner-concentration", self.report.screens[2].failures)
        # Descriptive registry order is A minus B. Directed inference uses B minus A.
        ab = next(p.contrast for p in self.ordered.panels[1].pairs
                  if (p.left, p.right) == ("JEA-A", "JEA-B"))
        ba = next(r for r in self.ordered.runs[0].results if r.id == "JEA-B>JEA-A")
        self.assertEqual((ab.mean, ba.mean), (F(-5, 2), F(5, 2)))

    def test_ict_v09(self):
        panel = self.report.panels[1]
        diff = next(p.contrast for p in panel.pairs if (p.left, p.right) == ("ICT-A", "ICT-H"))
        self.assertEqual((diff.days, diff.net, len(diff.opportunities.campaigns)), (DAYS, -3, 7))
        self.assertEqual([o.right_reason for o in diff.opportunities.origins if o.left_net < 0],
                         ["peer-negative"] * 2)
        q = next(q for q in self.report.questions if q.id == "ICT-H>ICT-A")
        self.assertEqual((q.nonzero_days, q.active_days), (2, 7))
        for run, hits in zip(self.report.runs, (157, 1330, 27), strict=True):
            result = next(r for r in run.results if r.id == q.id)
            self.assertEqual((run.length, result.mean, result.exceedances), (10, F(3, 10), hits))
            same = [r for r in run.results if r.id in ("JEA-A>CASH", "ICT-A>CASH")]
            self.assertEqual(len(same), 2)
            self.assertEqual((same[0].p, same[0].low, same[0].high),
                             (same[1].p, same[1].low, same[1].high))

    def _missing(self, key, size, kind):
        p, opponent = key.split(">")
        group = p.split("-")[0] + "-"
        q = next(q for q in self.report.questions if q.id == key)
        self.assertTrue(q.reason.startswith(opponent + "/" + kind + "/"))
        self.assertEqual((q.active_days, q.nonzero_days, q.decisions_agree), (None, None, None))
        for run in self.report.runs:
            self.assertEqual(sum(r.id.startswith(group) for r in run.results), size)
            r = next(r for r in run.results if r.id == key)
            self.assertEqual((r.status, r.mean, r.exceedances, r.p, r.adjusted, r.reject),
                             ("missing", None, None, 1, 1, False))
        # The base opponent exists. A favorable earlier development pair is also available.
        self.assertTrue(next(c for c in self.report.panels[0].cells if c.policy == opponent).valid)
        days = (10952, 10953)
        ledgers = tuple(example(policy, "development", "adverse", days, changes)
                        for policy, changes in ((p, (100, 200)), (opponent, (-1, -2))))
        dev = build(Calendar("development", days), ledgers)
        self.assertEqual(dev.runs, ())
        self.assertTrue(all(q.reason == "descriptive-only" for q in dev.questions))
        self.assertEqual(next(pair.contrast.mean for pair in dev.panels[1].pairs
                              if (pair.left, pair.right) == (p, opponent)), F(303, 2))
        with self.assertRaisesRegex(InputError, "foreign-cell"):
            build(self.report.calendar, witnesses()[1] + ledgers)

    def test_ie_v08(self):
        self._missing("IE-A>IE-S", 9, "invalid")

    def test_tm_v09(self):
        self._missing("TM-B>TM-B50", 12, "unavailable")

    def test_ict_v10(self):
        self._missing("ICT-C>ICT-C+1h", 21, "unavailable")
        for run in self.ordered.runs:
            failed = [r for r in run.results if not r.reject]
            self.assertEqual([(r.id, r.status, r.rank, r.p) for r in failed],
                             [("ICT-C>ICT-C+1h", "missing", 57, 1)])
            self.assertEqual({r.adjusted for r in run.results if r.reject}, {F(57, 50001)})
        self.assertTrue(all(s.disposition == "inconclusive" for s in self.ordered.screens))

    def test_corrupted_common_reference(self):
        # Removing evidence from C00 blocks exactly its 23 columns. The shared
        # date draws and raw tails of unrelated comparisons must not move.
        days = DAYS[:3]
        paths = {"JEA-A": (1, 0, -1), "JEA-B": (3, 2, 1), "C00": (2, 1, 0)}
        rows = tuple(example(p, "validation", cost, days, paths.get(p, (0, 0, 0)))
                     for p in CORE for cost in PROFILES)
        clock = Calendar("validation", days)
        full = build(clock, rows)
        for marks in (lambda m: m[::-1], lambda m: m[:1] + m[2:]):
            corrupt = tuple(replace(row, marks=marks(row.marks))
                            if (row.policy, row.profile) == ("C00", "adverse") else row
                            for row in rows)
            blocked = build(clock, corrupt)
            self.assertEqual(sum(p.status == "invalid" for p in blocked.panels[1].pairs), 41)
            self.assertEqual(sum(q.reason == "C00/invalid/different-calendar"
                                 for q in blocked.questions), 23)
            self.assertEqual(full.panels[0], blocked.panels[0])
            for a, b in zip(full.runs, blocked.runs, strict=True):
                self.assertEqual((b.index_digest, b.length), (a.index_digest, 3))
                self.assertEqual(len(b.results), 57)
                for x, y in zip(a.results, b.results, strict=True):
                    self.assertEqual(x.id, y.id)
                    if x.id.endswith(">C00"):
                        self.assertEqual((y.status, y.mean, y.p, y.adjusted, y.reject),
                                         ("missing", None, 1, 1, False))
                    else:
                        self.assertEqual((x.mean, x.p, x.low, x.high, x.exceedances),
                                         (y.mean, y.p, y.low, y.high, y.exceedances))
                gap = next(r for r in b.results if r.id == "JEA-B>JEA-A")
                self.assertEqual((gap.status, gap.mean, gap.p), ("zero-variance", 2, 1))

    def test_calendar_and_keys(self):
        for days in ((True,), (), (-1,), (1, 1), (2, 1), (10959, 10961)):
            with self.assertRaises(InputError):
                Calendar("validation", days)
        self.assertEqual(Calendar("development", (10959, 10961), (10960,)).full_years, ())
        with self.assertRaises(InputError):
            Calendar("validation", DAYS, (DAYS[0],))
        clock, rows = witnesses()
        for bad in ((rows[0],) * 2, (replace(rows[0], policy=WITHHELD[0]),), list(rows),
                    (replace(rows[0], profile="stress"),), (object(),)):
            with self.assertRaises(InputError):
                build(clock, bad)
        # A missing mark contaminates this cell, not the exogenous date list.
        row = replace(rows[0], partition="development", marks=rows[0].marks[1:])
        dev = build(replace(clock, partition="development"), (row,))
        self.assertEqual(dev.panels[0].cells[0].status, "invalid")
        self.assertEqual(dev.calendar.days, DAYS)

    def test_screen_boundaries(self):
        # Isolate arithmetic predicates with stub metrics. No inferred history.
        start, end = ((date(y, 1, 1) - EPOCH).days for y in (2000, 2002))
        clock = Calendar("validation", tuple(range(start, end)))
        self.assertEqual(clock.full_years, (2000, 2001))
        cells = {(c.policy, panel.profile): c for panel in self.ordered.panels for c in panel.cells}
        cells["ICT-C+1h", "adverse"] = cells["ICT-C+1h", "base"]
        for profile in PROFILES:
            c = cells["CL-A", profile]
            cells["CL-A", profile] = replace(c, outcome=replace(
                c.outcome, trades=100, year_counts=((2000, 80), (2001, 20)), max_drawdown=F(1, 10)))
        def screen():
            return next(_screens(clock, cells, self.ordered.questions))
        self.assertEqual(screen().disposition, "requires-independent-review")
        c = cells["CL-A", "base"]
        for field, value, reason in (("trades", 99, "trade-count"),
                                     ("year_counts", ((2000, 81), (2001, 19)), "trade-count"),
                                     ("max_drawdown", F(1001, 10000), "drawdown"),
                                     ("net", F(0), "nonpositive")):
            cells["CL-A", "base"] = replace(c, outcome=replace(c.outcome, **{field: value}))
            self.assertEqual(screen().failures, ("base-" + reason,))
