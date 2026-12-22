"""Boundary arithmetic on completed invented histories, separate from bounded charts."""

from dataclasses import replace
from datetime import date
import unittest

from forex_demo_lab.program23 import InputError
from forex_demo_lab.program23.civil import sessions
from forex_demo_lab.program23.grids import build_grids
from forex_demo_lab.program23.history import History, shortfalls
from forex_demo_lab.program23.panel import CORE, REFERENCES, reference
from forex_demo_lab.program23.jea_a import Panel

from .challenger_tapes import fixture


class HistoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        days = sessions(date(2000, 1, 3), weeks=121)
        cls.start = days[-5].start_ms
        grid, _ = build_grids(days[:-5], ("W1", "TM_W1", "D1"), days[0].start_ms - 1, ())
        cls.weeks = tuple(b for b in grid if b.frame == "TM_W1" and not b.exclusion)
        assert all(w.end_ms < cls.start for w in cls.weeks)
        cls.ready = tuple(History(p, cls.start, days[-6].end_ms, len(cls.weeks),
                                  tuple(cls.expected(p).items())) for p in CORE)

    @staticmethod
    def expected(p):
        if p.startswith("TM-"):
            d = dict(full_W1=120, H4=120, H1=201, M15=240, M5=240)
            if p in ("TM-E", "TM-E0"):
                d.update(regular_London_days=20, overnight_quarters=28)
            return d
        if p.startswith("IE-"):
            return dict(H1=201, H4=120, complete_sixteens=120)
        if p.startswith("JEA-"):
            return dict(H1=201, W1=120, D1=120, H4=120, M15=120, M10=120)
        if p.startswith("CL-"):
            return dict(H1=201, H4=120, M15=120, M5=120)
        if p.startswith("ICT-"):
            return dict(prior_regular_NY_day=1, evening=1)
        return {} if p == "CASH" else {"H1": 201}

    def modified(self, row, **kwargs):
        return tuple(r if r != row else replace(r, **kwargs) for r in self.ready)

    def test_grid_and_common_start(self):
        self.assertEqual(shortfalls(self.start, self.ready[::-1]), ())
        for row in self.ready:
            for name, count in row.observed:
                with self.subTest(policy=row.policy, grid=name):
                    counts = dict(row.observed)
                    counts[name] = count - 1
                    altered = self.modified(row, observed=tuple(counts.items()))
                    self.assertEqual(shortfalls(self.start, altered), ((row.policy, name),))
        for change in (dict(start_ms=self.start + 1), dict(as_of_ms=self.start + 1),
                       dict(flat=False), dict(continuous=False), dict(eligible_weeks=True),
                       dict(observed=(("M5", 120),) * 2)):
            with self.assertRaises(InputError):
                shortfalls(self.start, self.modified(self.ready[0], **change))
        for group in (self.ready[:-1], self.ready[1:] + self.ready[1:2]):
            with self.assertRaises(InputError):
                shortfalls(self.start, group)

    def test_week_short(self):
        self.assertEqual(len(self.weeks), 120)
        for p in ("JEA-A", "JEA-B", "JEA-C", "JEA-D", "TM-A", "CASH"):
            row = self.ready[CORE.index(p)]
            altered = self.modified(row, eligible_weeks=len(self.weeks[1:]))
            self.assertEqual(shortfalls(self.start, altered), ((p, "eligible_weeks"),))
        days = sessions(date(2000, 1, 3), weeks=120, holidays=(date(2000, 1, 4),))
        grid, _ = build_grids(days, ("W1", "TM_W1"), days[0].start_ms - 1,
                              (date(2000, 1, 4),))
        self.assertEqual(sum(b.frame == "W1" for b in grid), 120)
        self.assertEqual(sum(b.frame == "TM_W1" and not b.exclusion for b in grid), 119)

    def test_short_comparator_and_unfunded_prefix(self):
        for p in REFERENCES[1:]:
            with self.subTest(policy=p):
                plan, tape = fixture(count=200)
                clock = Panel(plan.sessions, plan.known_ms, plan.funded_ms, plan.partition)
                with self.assertRaisesRegex(InputError, "insufficient-hourly-history"):
                    reference(p, "base", clock, tape)
        plan, tape = fixture()
        # Move funding past a valid crossover. It can never earn money in warmup.
        clock = Panel(plan.sessions, plan.known_ms, plan.funded_ms + 3600000, plan.partition)
        r = reference("C00", "base", clock, tape)
        self.assertTrue(any(d.reading.side == 1 and d.reason == "context"
                            for row in r.rows for d in row.decisions))
        self.assertTrue(all(not row.update.state.occupied for row in r.rows))
        self.assertEqual((r.state.cash, r.state.fees), (10000, 0))
