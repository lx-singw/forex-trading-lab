"""Reconcile shared raw keys, paired economics and capacity after abstention."""

from dataclasses import replace
from fractions import Fraction as F
import unittest

from forex_demo_lab.program23.events import InputError
from forex_demo_lab.program23.ie_review import check_origin, compare
from forex_demo_lab.program23.ie_path import POLICIES

from .ie_tapes import BASE, O, SHIFT, U, W, at, fixture


def origin(book, start=O):
    item, = (x for x in book.outcomes if x.path.parent.o.start_ms == start)
    return item


class ComparisonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.buy = compare(*fixture(), "base")
        cls.sale = compare(*fixture(short=True, compact=True), "adverse", reverse=True)

    def test_a01_walkthrough_shared_key(self):
        s, a, b, c = map(origin, self.buy.books)
        self.assertEqual(len({item.path.key for item in (s, a, b, c)}), 1)
        path = a.path
        p, t = path.parent, path.turn
        self.assertEqual((p.e, p.y, p.t, p.block.z), tuple(BASE+x for x in (1060, 1000, 1600, 1040)))
        self.assertEqual((t.k, t.l, t.i.close, path.u.bid), tuple(BASE+x for x in (1180, 1100, 1186, 1099)))
        self.assertEqual((path.u.source_ms, path.w.source_ms), (U, W))
        self.assertEqual(s, a)
        self.assertEqual(a.entry.source_ms, U + 3000)
        self.assertEqual(c.entry.source_ms, W + 3000)
        self.assertTrue(c.block_at_i)
        self.assertEqual([r.execution.actions for r in self.buy.cell("IE-A").rows[2250:2253]],
                         [("claim",), ("wait",), ("entry", "protect")])
        self.assertEqual(len(self.buy.cell("IE-A").days), 3)

    def test_b01_one_defense_same_terms_risk_and_cash(self):
        for group, low, close, entry, size, cents in (
                (self.buy, 1112, 1184, 1108, 21, 10185),
                (self.sale, 1488, 1416, 1499, 19, 9101)):
            s, a, b, c = map(origin, group.books)
            t = b.path.turn
            adverse = t.f.low if t.parent.side == "buy" else t.f.high
            self.assertEqual((t.width, adverse - BASE, t.f.close - BASE), (20, low, close))
            self.assertLess(t.f.order, b.trigger.order)
            self.assertEqual((s, a), (b, b))
            self.assertEqual((b.terms.plan.entry - BASE, b.size.steps, b.net), (entry, size, F(cents, 100)))
            self.assertEqual(group.pair("IE-A", "IE-B").daily, (0, 0, 0))
            self.assertGreater(c.size.steps, b.size.steps)

    def test_deeper_account_keeps_y_and_uses_its_own_prices(self):
        for group, side, value in ((self.buy, "buy", "234.35"), (self.sale, "sell", "199.43")):
            pair = group.pair("IE-A", "IE-C")
            match, = pair.matches
            self.assertEqual((match.raw, match.funded, match.delay_ms, match.improvement),
                             ("both", "both", 239000, 60))
            self.assertEqual(match.left.terms.plan.stop, match.right.terms.plan.stop)
            self.assertEqual(match.right.net, F(value))
            self.assertEqual(match.contribution, sum(pair.daily))
            self.assertEqual(pair.counts(side)["both"], 1)
            self.assertEqual(pair.counts(side, funded=True)["both"], 1)
        a, c = origin(self.buy.cell("IE-A")), origin(self.buy.cell("IE-C"))
        self.assertEqual((a.adverse_points, a.favorable_points), (72, 492))
        self.assertEqual((c.adverse_points, c.favorable_points), (12, 552))
        self.assertEqual((c.spread_fraction, c.slip_fraction), (F(10, 49), F(2, 49)))
        self.assertEqual((c.gross_r_multiple, c.risk_multiple), (F(545, 49), F(545, 58)))

    def test_v03_bad_subsets_rejected_and_skip_releases_later_capacity(self):
        s, a, b, c = map(origin, self.buy.books)
        for invalid in ((s, replace(a, trigger=None), b, c), (replace(s, trigger=None), a, b, c)):
            with self.assertRaisesRegex(InputError, "invalid-ie-subset"):
                check_origin(*invalid)
        with self.assertRaisesRegex(InputError, "different-ie-execution"):
            check_origin(s, a, replace(b, fees=0), c)

        for profile, skip, held, funded, charge, changes in (
                ("base", 21, "99.96", "101.85", "1.89", ("-4.83", "6.72", "0")),
                ("adverse", 19, "87.59", "91.01", "3.42", ("-2.66", "6.08", "0"))):
            group = compare(*fixture(capacity=True), profile, reverse=profile == "adverse")
            pair = group.pair("IE-A", "IE-B")
            first, second = pair.matches
            self.assertEqual((first.raw, first.funded, first.right.reason),
                             ("left-only", "left-only", "no-defense"))
            self.assertEqual((first.left.net, first.left.carry, first.right.net),
                             (F(held), F(charge), 0))
            self.assertEqual((second.raw, second.funded, second.left.reason),
                             ("both", "right-only", "occupied"))
            self.assertEqual(second.left.blocked_by, first.left.path.number)
            self.assertEqual(second.left.before.held, skip)
            self.assertFalse(second.right.before.occupied)
            self.assertEqual(second.left.trigger, second.right.trigger)
            self.assertEqual(second.right.entry.source_ms, U + SHIFT + 3000)
            self.assertEqual((second.left.net, second.right.net), (0, F(funded)))
            self.assertEqual(pair.daily, tuple(map(F, changes)))
            self.assertEqual(sum(pair.daily), F(charge))
            self.assertEqual(pair.counts("buy", funded=True),
                             {"both": 0, "left-only": 1, "right-only": 1, "neither": 0})

    def test_order_independent_and_late_defense_cannot_rewrite_u(self):
        tape = fixture(compact=True, proofs=((at(10, 15), U - at(10, 15)),))
        first = compare(*tape, "base")
        second = compare(*tape, "base", reverse=True)
        self.assertTrue(first == second)
        s, a, b, c = map(origin, first.books)
        self.assertEqual(s, a)
        self.assertEqual((a.reason, b.reason, b.trigger, c.reason), ("target", "no-defense", None, "target"))
        self.assertEqual(sum(first.pair("IE-A", "IE-B").daily), -F("101.85"))
        self.assertEqual(tuple(cell.policy for cell in first.books), POLICIES)
