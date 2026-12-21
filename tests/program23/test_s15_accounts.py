"""Independently costed limit books. Reconcile price, risk, net and abstention."""

from fractions import Fraction
import unittest

from forex_demo_lab.program23.five_review import compare, run
from forex_demo_lab.program23.mayne_shift import Shift

from . import mayne_tapes
from .ote_tapes import BASE, END, at, fixture, midnight


class FundingTests(unittest.TestCase):
    def test_both_prices_both_sides_and_costs(self):
        for short, profile, expected in (
            (False, "base", ((25, 18150), (20, 13960))),
            (False, "adverse", ((24, 17352), (19, 13205))),
            (True, "base", ((23, 16468), (18, 12384))),
            (True, "adverse", ((22, 15686), (17, 11645))),
        ):
            with self.subTest(short=short, profile=profile):
                pair = compare(*fixture(short=short), profile, reverse=short)
                m, = pair.matches
                self.assertEqual(m.category, "both")
                self.assertEqual(m.depth, Fraction(153 if short else 143, 230))
                self.assertEqual(pair.deep.source_digest, pair.midpoint.source_digest)
                self.assertEqual(pair.daily_difference,
                                 (0, 0, Fraction(expected[0][1] - expected[1][1], 100)))
                for i, (trade, (steps, cents)) in enumerate(zip((m.deep, m.midpoint), expected)):
                    price = (1733, 1705)[i] if short else (1267, 1295)[i]
                    stop, target = (1831, 1010) if short else (1179, 2000)
                    self.assertEqual(trade.terms.plan.stop, BASE + stop)
                    self.assertEqual(trade.terms.target, BASE + target)
                    self.assertEqual(trade.activation.source_ms, midnight() + END + 4000)
                    self.assertEqual(trade.entry.source_ms,
                                     midnight() + (at(8, 54) if i else at(8, 55)))
                    self.assertEqual([(f.kind, f.price - BASE, f.steps) for f in trade.fills],
                                     [("entry", price, steps), ("target", target, steps)])
                    extra = 9 if profile == "base" else 15
                    risk = Fraction((abs(price - stop) + extra) * steps, 100)
                    self.assertEqual((trade.size.risk, trade.net), (risk, Fraction(cents, 100)))

    def test_own_room_and_capacity(self):
        pair = compare(*fixture(target=1500), "base")
        m, = pair.matches
        self.assertEqual((m.category, m.deep.reason, m.midpoint.reason),
                         ("deep-only", "target", "room"))
        self.assertEqual((m.deep.net, m.midpoint.net), (Fraction("56.50"), 0))
        self.assertIsNone(m.midpoint.size)
        self.assertEqual(m.midpoint.signal.limit, BASE + 1295)

    def test_neither_including_bid_only_buy_and_ask_only_sale(self):
        for short, bid in ((False, 1290), (True, 1296)):
            pair = compare(*fixture(short=short, reach="neither",
                                    overrides=((at(8, 54), bid, 10),)), "adverse")
            m, = pair.matches
            self.assertEqual((m.category, m.deep.reason, m.midpoint.reason),
                             ("neither", "deadline", "deadline"))
            self.assertEqual(pair.daily_difference, (0, 0, 0))
            self.assertEqual((m.extreme.bid, m.extreme.ask),
                             (BASE + (3000 - bid if short else bid),
                              BASE + (3000 - bid if short else bid) + 10))

    def test_reversal_and_gapped_stop_on_first_fill(self):
        pair = compare(*fixture(overrides=((at(8, 54), 1100, 10),)), "adverse")
        m, = pair.matches
        for trade in (m.deep, m.midpoint):
            self.assertEqual(trade.entry, trade.exit)
            self.assertEqual([f.kind for f in trade.fills], ["entry", "stop"])
            self.assertEqual(trade.fills[-1].price, BASE + 1095)
            self.assertLess(trade.net, -trade.size.risk)
        self.assertEqual((m.deep.net, m.midpoint.net), (Fraction("-43.68"), Fraction("-39.90")))

    def test_target_spent_and_clock_settlement(self):
        early = run(*fixture(overrides=((END, 2000, 10),)), "ICT-B", "base")
        item, = early.outcomes
        self.assertEqual((item.reason, item.entry, item.signal), ("target-spent", None, None))
        pair = compare(*fixture(outcome="clock"), "base")
        m, = pair.matches
        for trade in (m.deep, m.midpoint):
            self.assertEqual((trade.reason, trade.exit.source_ms, trade.fills[-1].price),
                             ("clock", midnight() + at(16), BASE + 1508))
        self.assertEqual(pair.daily_difference, (0, 0, Fraction("17.30")))

    def test_mayne_origins_reconcile_including_expiry(self):
        cell = run(*mayne_tapes.fixture(outcome="miss"), "TM-D", "base")
        order, = (o for o in cell.outcomes if o.signal)
        self.assertIsInstance(order.chart, Shift)
        self.assertEqual(order.chart.origin.number, order.signal.origin)
        self.assertEqual((order.reason, order.entry, order.net), ("deadline", None, 0))
        self.assertEqual(tuple(d.change for d in cell.days), (0, 0, 0))
