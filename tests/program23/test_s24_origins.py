"""S24. Reconcile B, C and D on original H4 keys, including skipped origins."""

from dataclasses import replace
from fractions import Fraction as F
import unittest

from forex_demo_lab.program23.events import InputError
from forex_demo_lab.program23.failure_review import compare, match, reconcile, run

from . import failure_tapes as ft, rival_tapes as rt


ALL = ("TM-B", "TM-C", "TM-D")


class OriginTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.shared = compare(*ft.fixture(children=True), "base")

    def test_continuations_already_stopped_when_the_sale_becomes_eligible(self):
        report = self.shared
        m, = report.matches
        self.assertEqual((m.raw, m.activated, m.funded), (ALL,) * 3)
        self.assertEqual(m.directions, ("buy", "sell", "buy"))
        self.assertEqual(m.origin.number, 99)
        self.assertEqual(m.key, "80c95d1bf2a1b0327d3e7233ae74197326ba7ae3902bc23073bed9e321249b8b")
        for o, side, frame, entry, steps, time, net in (
                (m.b, "buy", "M15", 1460, 11, ft.F + 6362000, "-24.20"),
                (m.c, "sell", "H4", 1150, 10, ft.TOUCH, "63.30"),
                (m.d, "buy", "M5", 1420, 13, ft.F + 6424000, "-23.40")):
            self.assertEqual(o.chart.origin, m.origin)
            self.assertEqual((o.signal.side, o.signal.origin, o.signal.frame), (side, 99, frame))
            self.assertEqual((o.entry.source_ms, o.terms.plan.entry), (time, ft.BASE + entry))
            self.assertEqual((o.size.steps, o.net), (steps, F(net)))
        for child in (m.b, m.d):
            self.assertEqual(child.reason, "stop")
            self.assertEqual(child.exit.source_ms, ft.F + 6480000)
            self.assertEqual(child.fills[-1].price, ft.BASE + 1247)
            self.assertLess(child.exit.source_ms, m.c.chart.f.end_ms)
        self.assertEqual(m.c.chart.f.published_ms, ft.END + 100)
        self.assertEqual((m.c.before.cash, m.c.before.occupied), (10000, False))
        self.assertEqual(m.c.activation.source_ms, ft.ACTIVATE)
        self.assertEqual(m.c.reason, "target")
        self.assertEqual(report.b_minus_c, (0, F("-87.50"), 0))
        self.assertEqual(report.c_minus_d, (0, F("86.70"), 0))
        self.assertEqual(report.b_minus_d, (0, F("-.80"), 0))

    def test_change_only_the_later_retest_and_preserve_the_entire_earlier_path(self):
        missed = compare(*ft.fixture(children=True, outcome="miss"), "base", reverse=True)
        earlier, = self.shared.matches
        later, = missed.matches
        self.assertEqual((earlier.key, earlier.origin), (later.key, later.origin))
        self.assertEqual((earlier.b, earlier.d), (later.b, later.d))
        self.assertEqual((later.raw, later.activated, later.funded), (ALL, ALL, ("TM-B", "TM-D")))
        self.assertEqual((later.c.reason, later.c.net), ("deadline", 0))
        self.assertEqual(missed.c.state.cash, 10000)
        for name in ("b", "c", "d"):
            left, right = getattr(self.shared, name), getattr(missed, name)
            self.assertNotEqual(left.source_digest, right.source_digest)
            i = earlier.c.activation.order
            self.assertTrue(left.rows[:i] == right.rows[:i])

    def test_mirrored_origin_preserves_two_sales_and_a_later_purchase(self):
        report = compare(*ft.fixture(short=False, children=True), "adverse", reverse=True)
        m, = report.matches
        self.assertEqual(m.key, "efd90328177f1ce0bc45e98f7a85b2d297778d3baafab6a3905a29998281d513")
        self.assertEqual(m.directions, ("sell", "buy", "sell"))
        self.assertEqual(m.funded, ALL)
        for o, side, entry, exit_price, net in (
                (m.b, "sell", 1540, 1766, "-23.60"), (m.c, "buy", 1850, 2500, "64"),
                (m.d, "sell", 1580, 1766, "-23.52")):
            self.assertEqual((o.signal.origin, o.terms.plan.side), (100, side))
            self.assertEqual([f.price - ft.BASE for f in o.fills], [entry, exit_price])
            self.assertEqual(o.net, F(net))
        self.assertEqual(m.b.exit, m.d.exit)
        self.assertLess(m.d.exit.order, m.c.chart.f.order)
        self.assertEqual(report.c_minus_d, (0, F("87.52"), 0))

    def test_skip_through_the_whole_area_can_qualify_c_alone(self):
        report = compare(*ft.fixture(), "base")
        m, = report.matches
        self.assertEqual(m.raw, ("TM-C",))
        self.assertEqual(m.funded, m.raw)
        self.assertEqual((m.b.reason, m.d.reason), ("skipped-block", "skipped-block"))
        self.assertEqual(m.origin.contact.bid - ft.BASE, 930)
        self.assertEqual(m.c.net, F("63.30"))
        self.assertTrue(m.b.net == m.d.net == 0)

    def test_match_by_key_includes_unrelated_rejections_and_both_competitors(self):
        report = compare(*rt.fixture(), "base")
        b, c, d = report.b, report.c, report.d
        self.assertEqual(len(report.matches), 3)
        reordered = reconcile(b, replace(c, outcomes=c.outcomes[::-1]), d)
        self.assertEqual(report.matches, reordered.matches)
        by_id = {m.origin.number: m for m in report.matches}
        self.assertEqual(by_id[87].c.reason, "target")
        self.assertEqual(by_id[103].c.reason, "priority")
        self.assertEqual(by_id[110].origin.reason, "no-falling-base")
        self.assertFalse(by_id[110].raw or by_id[110].funded)
        with self.assertRaisesRegex(InputError, "different-mayne-keys"):
            reconcile(b, replace(c, outcomes=c.outcomes[:-1]), d)
        with self.assertRaisesRegex(InputError, "duplicate-mayne-key"):
            reconcile(b, replace(c, outcomes=c.outcomes + c.outcomes[:1]), d)

    def test_equal_structural_id_cannot_merge_different_source_histories(self):
        narrow = run(*ft.fixture(wide=False), "base")
        m, = self.shared.matches
        other, = narrow.outcomes
        self.assertEqual(m.key, other.chart.key)
        self.assertNotEqual(self.shared.c.source_digest, narrow.source_digest)
        self.assertNotEqual(m.origin.r.level, other.chart.origin.r.level)
        with self.assertRaisesRegex(InputError, "different-mayne-origin"):
            match(m.b, other, m.d)
        with self.assertRaisesRegex(InputError, "unreconciled-pilot"):
            reconcile(self.shared.b, narrow, self.shared.d)

    def test_mislabelled_orders_policy_or_side_cannot_enter_the_comparison(self):
        m, = self.shared.matches
        for i, o in enumerate((m.b, m.c, m.d)):
            for field in (dict(origin=o.signal.origin + 1),
                          dict(side="sell" if o.signal.side == "buy" else "buy")):
                group = [m.b, m.c, m.d]
                group[i] = replace(o, signal=replace(o.signal, **field))
                with self.assertRaisesRegex(InputError, "different-mayne-signal"):
                    match(*group)
        with self.assertRaisesRegex(InputError, "wrong-mayne-accounts"):
            reconcile(self.shared.c, self.shared.b, self.shared.d)
