"""S13. Price and cash witnesses on first returns and their common denominators."""

from copy import deepcopy
from dataclasses import replace
from fractions import Fraction as F
import unittest

from forex_demo_lab.program23.events import InputError, Quote, Watermark
from forex_demo_lab.program23.fingerprints import input_digest
from forex_demo_lab.program23.jea_a import Direct
from forex_demo_lab.program23.jea_b import Confirmed
from forex_demo_lab.program23.jea_pair import Group, _combine, compare
from forex_demo_lab.program23.pilot import Cell, _days

from .confirm_tapes import BASE, E, HOUR, M15, T, fixture


def second_parent():
    """A new H4 demand [1150, 1210] before the return to [980, 1080]."""
    panel, common = fixture()
    tape = [e for e in common if e.receipt_ms < E + 4 * HOUR]
    # Each row holds sixteen quarter-hour bids, four repeats per price.
    prices = (
        (1250, 1270, 1100, 1230), (1230, 1240, 1170, 1190),
        (1190, 1200, 1150, 1180), (1180, 1210, 1160, 1180),
        (1180, 1450, 1170, 1400), (1400, 1470, 1300, 1400),
        (1400, 1210, 1080, 1070),
    )
    for at in range(E + 4 * HOUR, panel.partition.end_ms, M15):
        i, j = divmod((at - E) // HOUR, 4)
        price = BASE + (prices[i - 1][j] if i <= len(prices) else 1600)
        n = len(tape) + 1
        tape.append(Quote(seq=n, order=n, source_ms=at, receipt_ms=at, bid=price, ask=price + 10))
        if at % (4 * HOUR) == 0:
            tape.append(Watermark(seq=n + 1, order=n + 1, until_ms=at, receipt_ms=at + 100))
    n = len(tape) + 1
    end = panel.partition.end_ms
    tape.append(Watermark(seq=n, order=n, until_ms=end, receipt_ms=end))
    return panel, tuple(tape)


class PairTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Only tests share an identical immutable input prefix. Each variant
        # advances its own copy of both engines from before A's activation.
        cls.panel, tape = fixture()
        cls.prefix = tuple(e for e in tape if e.receipt_ms < E + 2101)
        cls.books = []
        for policy, engine in (("JEA-A", Direct), ("JEA-B", Confirmed)):
            run = engine(cls.panel, "base")
            rows = tuple(run.push(e) for e in cls.prefix)
            cls.books.append((policy, run, rows))

    def path(self, panel, tape):
        k = len(self.prefix)
        self.assertEqual((panel, tape[:k]), (self.panel, self.prefix))
        source = input_digest(tape)
        cells = []
        for policy, initial, before in self.books:
            run = deepcopy(initial)
            rows = before + tuple(run.push(e) for e in tape[k:])
            state = run.finish()
            days = _days(panel, "base", rows, state)
            cells.append(Cell(policy, "base", panel, source, rows, state, days, None))
        return _combine(*cells)

    def test_b01_common_origin_and_costs(self):
        panel, tape = fixture()
        for profile, steps, risk, a, b, delta in (
            ("base", 31, "24.80", "112.86", "152.83", "39.97"),
            ("adverse", 29, "24.94", "107.10", "142.10", "35.00"),
        ):
            report = compare(panel, tape, profile)
            if profile == "base":
                self.assertTrue(report == self.path(panel, tape))
                self.assertTrue(report == compare(panel, tape, profile, reverse=True))
            p, = report.pairs
            self.assertEqual(report.pairs, report.visited)
            self.assertEqual((p.origin.parent.zone.near, p.origin.target.near),
                             (BASE + 1080, BASE + 1600))
            self.assertEqual((p.visit.quote.source_ms, p.a.entry.source_ms), (T + 11000, T + 13000))
            child, = [x for row in report.b.rows for x in row.events if x.stage == "separation"]
            self.assertEqual(child.contact, p.visit)
            self.assertEqual((child.k.level, child.breakout.start_ms), (BASE + 1140, T + 2 * M15))
            end = T + 4 * M15
            self.assertEqual((child.zone.end_ms, p.b.signal_ms, p.b.ready_ms),
                             (end, end + 100, end + 2100))
            self.assertEqual((p.b.activation.source_ms, p.b.entry.source_ms), (end + 2101, end + 60000))
            terms = p.b.terms
            self.assertEqual((terms.plan.entry, terms.plan.stop, terms.target),
                             (BASE + 1100, BASE + 1029, BASE + 1600))
            self.assertEqual((p.b.steps, p.b.risk), (steps, F(risk)))
            self.assertEqual((p.improvement, p.delay_ms), (-20, 3647000))
            self.assertEqual((p.a.spread_fraction, p.b.spread_fraction), (F(10, 101), F(10, 71)))
            self.assertEqual((p.a.net, p.b.net, p.difference), (F(a), F(b), F(delta)))
            self.assertEqual(report.daily, (0, F(delta), 0))
            self.assertEqual(report.groups[0], Group("both", 1, F(delta)))
            self.assertEqual(sum(g.count for g in report.groups), 1)
            self.assertFalse(report.misses)

    def test_b02_reflected_ask_translations(self):
        for profile, steps, risk, a, b in (
            ("base", 27, "24.30", "100.60", "130.41"),
            ("adverse", 26, "24.96", "95.00", "124.80"),
        ):
            report = compare(*fixture(short=True), profile)
            p, = report.pairs
            child, = [x for row in report.b.rows for x in row.events if x.stage == "separation"]
            self.assertEqual((child.k.level, child.zone.near, child.zone.far),
                             (BASE + 1260, BASE + 1300, BASE + 1370))
            terms = p.b.terms
            self.assertEqual((terms.plan.entry, terms.plan.stop, terms.target),
                             (BASE + 1300, BASE + 1381, BASE + 810))
            self.assertEqual((p.a.entry, p.b.entry.bid), (p.visit.quote, BASE + 1300))
            self.assertEqual((p.b.steps, p.b.risk, p.b.close_price), (steps, F(risk), BASE + 810))
            self.assertEqual((p.a.net, p.b.net, p.improvement), (F(a), F(b), -20))
            self.assertEqual((p.a.distance, p.b.distance, p.delay_ms), (111, 81, 3649000))
            self.assertEqual(report.daily, (0, F(b) - F(a), 0))

    def test_b06_a_loss_before_b_ready(self):
        for profile, stop, loss, gain in (
            ("base", 968, "-26.18", "152.83"),
            ("adverse", 965, "-26.25", "142.10"),
        ):
            panel, tape = fixture(variant="loss")
            report = self.path(panel, tape) if profile == "base" else compare(panel, tape, profile)
            p, = report.pairs
            self.assertEqual((p.a.reason, p.a.close_price, p.a.net), ("stop", BASE + stop, F(loss)))
            self.assertEqual((p.b.reason, p.b.net), ("target", F(gain)))
            self.assertLess(p.a.exit.receipt_ms, p.b.signal_ms)
            self.assertEqual(p.b.signal_ms, T + 5 * M15 + 100)
            at_entry = p.a.entry.order - 1
            self.assertGreater(report.a.rows[at_entry].update.state.held, 0)
            self.assertFalse(report.b.rows[at_entry].update.state.occupied)
            waiting, = [r for r in report.b.rows if r.update.step.event.receipt_ms == p.b.signal_ms]
            self.assertEqual(waiting.update.state.waiting, p.origin.number)
            self.assertEqual(report.daily, (0, F(gain) - F(loss), 0))

    def test_b06_missed_move_and_bid_bounce(self):
        for variant, why in (("runaway", "target-spent"), ("bounce", "visit-ended")):
            report = self.path(*fixture(variant=variant))
            p, = report.visited
            self.assertEqual((p.a.net, p.b.net, p.b.reason), (F("112.86"), 0, why))
            self.assertEqual(bool(p.b.activation), variant == "bounce")
            self.assertIsNone(p.improvement)
            self.assertIsNone(p.delay_ms)
            self.assertEqual(report.misses, (Group("a-only", 1, F("-112.86"), "win", why),))
        skipped = self.path(*fixture(variant="loss", overrides=((T + M15, 1600, 10),)))
        self.assertEqual(skipped.misses, (Group("a-only", 1, F("26.18"), "loss", "target-spent"),))

    def test_b06_independent_admission_and_denominators(self):
        report = self.path(*fixture(overrides=((E + 2101, 1280, 16),)))
        p, = report.visited
        self.assertEqual((p.a.reason, p.a.net, p.b.net), ("spread", 0, F("152.83")))
        self.assertEqual(report.misses, (Group("b-only", 1, F("152.83"), "win", "spread"),))
        panel, tape = fixture()
        unseen = tuple(replace(e, bid=BASE + 1120, ask=BASE + 1130)
                       if isinstance(e, Quote) and e.source_ms >= T
                       and not 1080 < e.bid - BASE < 1600
                       else e for e in tape)
        none = self.path(panel, unseen)
        self.assertEqual(none.groups[-1], Group("neither", 1, 0))
        p, = none.pairs
        self.assertIsNone(p.visit)
        self.assertEqual((p.a.reason, p.b.reason), ("deadline", "deadline"))
        self.assertFalse(none.visited)
        gap = self.path(*fixture(overrides=((T + 11000, 900, 15),)))
        self.assertFalse(gap.visited)
        self.assertTrue(gap.pairs[0].visit.through)
        self.assertEqual(gap.misses, (Group("a-only", 1, F("41.58"), "loss", "jump-through"),))

    def test_b06_superseded_monitor_still_records_return(self):
        report = self.path(*second_parent())
        first, second = report.pairs
        self.assertEqual(first.b.reason, "superseded")
        self.assertEqual((second.a.reason, second.b.reason), ("occupied", "no-pair"))
        self.assertEqual((first.a.carry, first.a.net), (F("0.66"), F("112.20")))
        self.assertEqual(len(report.visited), 2)
        self.assertGreater(first.visit.quote.order, second.visit.quote.order)
        self.assertEqual([p.visit.quote.bid - BASE for p in report.pairs], [1080, 1210])
        # Thursday books an executable mark before the overnight debit.
        self.assertEqual(report.daily, (0, F("4.18"), F("-116.38")))

    def test_b06_missing_evidence_withheld(self):
        report = self.path(*fixture())
        a, b = report.a, report.b
        rows = tuple(replace(row, visits=()) if row.visits else row for row in b.rows)
        with self.assertRaisesRegex(InputError, "unpaired-origins"):
            _combine(a, replace(b, rows=rows))
        with self.assertRaisesRegex(InputError, "unreconciled-pair"):
            _combine(a, replace(b, state=replace(b.state, carry=F("0.01"))))
        panel, tape = fixture()
        with self.assertRaisesRegex(InputError, "incomplete-chart"):
            self.path(panel, tape[:-1])
