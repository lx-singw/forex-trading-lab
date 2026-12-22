"""S22. The two timeframes can share an H4 origin without sharing the trade."""

from dataclasses import replace
from fractions import Fraction as F
import unittest

from forex_demo_lab.program23.breaker import Candidate
from forex_demo_lab.program23.breaker_review import compare, match, run
from forex_demo_lab.program23.events import InputError

from .breaker_tapes import BASE, END, FILL, M5, M15, V, fixture


class ComparisonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.purchase = compare(*fixture(proof=1000), "base")

    def test_walkthrough_shares_h4_origin_and_return_but_uses_distinct_child_clocks(self):
        report = self.purchase
        self.assertIsNone(report.first_exclusion)
        m, = report.matches
        self.assertEqual(m.raw, ("TM-B", "TM-B50", "TM-D"))
        self.assertEqual(m.funded, m.raw)
        self.assertEqual(m.b, m.b50)
        self.assertEqual(m.b.chart.origin, m.d.chart.origin)
        self.assertEqual(m.origin.contact.source_ms, V + 10000)
        self.assertEqual(m.depth, F(71, 100))
        self.assertEqual((m.b.chart.pivot.center.start_ms, m.d.chart.pivot.center.start_ms),
                         (V - 3 * M15, V - 3 * M15 + 2 * M5))
        self.assertEqual((m.b.chart.k, m.d.chart.k), (BASE + 1460,) * 2)
        self.assertEqual((m.b.chart.y, m.d.chart.y), (BASE + 1290,) * 2)
        self.assertEqual(m.b.chart.m.published_ms, END + 1000)
        self.assertEqual(m.d.chart.m.published_ms, END - M5 + 1000)
        self.assertEqual(m.d.chart.n.order, m.b.chart.m.order)
        self.assertEqual((m.b.signal.expires_ms, m.d.signal.expires_ms),
                         (END + 4 * M15, END + 6 * M5))
        self.assertEqual(m.b.activation, m.d.activation)
        self.assertEqual(m.b.activation.receipt_ms, END + 4000)
        self.assertEqual((m.b.entry.receipt_ms, m.d.entry.receipt_ms), (FILL, END + 124000))
        self.assertEqual((m.b.signal.limit, m.d.signal.limit), (BASE + 1460, BASE + 1420))
        self.assertEqual((m.b.size.steps, m.d.size.steps), (13, 17))
        self.assertEqual((m.b.net, m.d.net), (F("69.29"), F("97.41")))
        self.assertEqual(report.b_minus_b50, (0, 0, 0))
        self.assertEqual(report.b_minus_d, (0, F("-28.12"), 0))

    def test_equal_accounts_cannot_charge_a_different_price_or_size(self):
        m, = self.purchase.matches
        for other in (replace(m.b50, fees=0), replace(m.b50, size=m.d.size),
                      replace(m.b50, terms=m.d.terms)):
            with self.assertRaisesRegex(InputError, "different-shared-order"):
                match(m.b, other, m.d)
        other = replace(m.d.chart, origin=replace(m.origin, contact=m.b.entry))
        with self.assertRaisesRegex(InputError, "different-mayne-origin"):
            match(m.b, m.b50, replace(m.d, chart=other))

    def test_reflected_sale_with_adverse_costs(self):
        report = compare(*fixture(short=True), "adverse", reverse=True)
        m, = report.matches
        self.assertEqual(m.b, m.b50)
        self.assertEqual((m.b.entry.receipt_ms, m.d.entry.receipt_ms),
                         (END + 60000, END + 120000))
        self.assertEqual((m.b.signal.limit, m.d.signal.limit), (BASE + 1540, BASE + 1580))
        self.assertEqual((m.b.size.steps, m.d.size.steps), (12, 16))
        self.assertEqual((m.b.net, m.d.net), (F("62.40"), F("89.60")))
        self.assertEqual(report.b_minus_b50, (0, 0, 0))
        self.assertEqual(report.b_minus_d, (0, F("-27.20"), 0))

    def test_only_the_breaker_fills_at_the_shallower_return(self):
        edits = ((END + 120000, 1450, 10), (END + 124000, 1450, 10))
        report = compare(*fixture(proof=1000, overrides=edits), "base")
        m, = report.matches
        self.assertEqual(m.raw, self.purchase.matches[0].raw)
        self.assertEqual(m.funded, ("TM-B", "TM-B50"))
        self.assertEqual((m.d.reason, m.d.net), ("target-spent", 0))
        self.assertEqual(m.b, self.purchase.matches[0].b)
        for a, b in zip((report.b, report.b50, report.d),
                        (self.purchase.b, self.purchase.b50, self.purchase.d), strict=True):
            self.assertTrue(a.rows[:m.b.entry.order] == b.rows[:m.b.entry.order])
        self.assertEqual(sum(report.b_minus_d), F("69.29"))

    def test_disallow_ict_or_gap_accounts_and_non_immutable_tapes(self):
        panel, tape = fixture()
        for policy in ("ICT-B50-ICT", "TM-D", "B50", "TM-C"):
            with self.assertRaisesRegex(InputError, "invalid-breaker-plan"):
                Candidate(panel, policy, "base")
        for bad in ((), list(tape)):
            with self.assertRaisesRegex(InputError, "invalid-breaker-tape"):
                run(panel, bad, "TM-B", "base")
        cell = Candidate(panel, "TM-B", "base")
        cell.push(tape[0])
        with self.assertRaises(InputError):
            cell.finish()
        self.assertTrue(cell.halted)
        with self.assertRaisesRegex(InputError, "inactive-breaker"):
            cell.push(tape[1])
