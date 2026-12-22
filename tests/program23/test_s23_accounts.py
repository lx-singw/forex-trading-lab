"""S23. Market prices, first-quote refusals and independent funds."""

from fractions import Fraction as F
import unittest

from forex_demo_lab.program23.expansion_review import Geometry, run

from . import box_tapes as box, slow_tapes as slow


BASE = slow.BASE


def evaluate(source, profile="base", **options):
    policy = "JEA-C" if source is slow else "ICT-E"
    return run(*source.fixture(**options), policy, profile)


class AccountTests(unittest.TestCase):
    def position(self, book, entry, stop, target, steps, risk, fees, net):
        o = book.outcomes[-1]
        self.assertEqual(o.geometry, Geometry(BASE + entry, BASE + stop, BASE + target))
        self.assertEqual(o.reason, "target")
        self.assertEqual([(f.kind, f.price - BASE, f.steps) for f in o.fills],
                         [("entry", entry, steps), ("target", target, steps)])
        self.assertEqual((o.size.steps, o.size.risk, o.size.budget), (steps, F(risk), 25))
        self.assertEqual((o.fees, o.carry, o.net), (F(fees), 0, F(net)))
        row, = (r for r in book.rows if r.update.entered)
        self.assertEqual(row.execution.actions, ("entry", "protect"))
        self.assertEqual((row.update.protected, row.update.fees), (BASE + stop, F(fees) / 2))
        self.assertEqual(row.update.state.margin, o.size.margin)
        self.assertFalse(book.state.occupied or any(r.update.state.reserved for r in book.rows))
        self.assertEqual(book.state.cash, 10000 + F(net))
        self.assertEqual(sum(d.change for d in book.days), F(net))
        return o

    def test_c01_slow_sale_translates_both_exit_prices_once(self):
        o = self.position(evaluate(slow), 1228, 1371, 810, 16, "24.32", "1.12", "65.76")
        self.assertEqual((o.signal.anchor - BASE, o.signal.target - BASE), (1360, 800))
        self.assertEqual((o.geometry.distance, o.geometry.reward), (143, 418))
        self.assertEqual((o.entry.source_ms, o.exit.source_ms), (slow.ENTRY, slow.EXIT))

    def test_c02_slow_purchase_uses_ask_and_bid_protection(self):
        o = self.position(evaluate(slow, short=False), 1182, 1039, 1600, 16,
                          "24.32", "1.12", "65.76")
        self.assertEqual((o.entry.bid - BASE, o.entry.ask - BASE), (1170, 1180))
        self.assertEqual((o.geometry.distance, o.geometry.reward), (143, 418))

    def test_expansion_and_reflection_charge_opposite_sides(self):
        for short, entry, stop, target in ((False, 1412, 1149, 2000), (True, 1598, 1861, 1010)):
            o = self.position(evaluate(box, short=short), entry, stop, target, 9,
                              "24.48", ".63", "52.29")
            self.assertEqual((o.geometry.distance, o.geometry.reward), (263, 588))
            self.assertEqual(o.entry.source_ms, box.midnight() + box.ATTEMPT)

    def test_adverse_charges_resize_each_strategy_before_exposure(self):
        for short in (True, False):
            prices = (1225, 1371, 810) if short else (1185, 1039, 1600)
            self.position(evaluate(slow, "adverse", short=short), *prices, 15,
                          "24.15", "1.50", "60.75")
            prices = (1595, 1861, 1010) if short else (1415, 1149, 2000)
            self.position(evaluate(box, "adverse", short=short), *prices, 8,
                          "22.48", ".80", "46")

    def test_e08_insufficient_room_after_expansion_despite_later_target(self):
        book = evaluate(box, outcome="room")
        o = book.outcomes[-1]
        self.assertEqual(o.reason, "room")
        self.assertEqual(o.geometry, Geometry(BASE + 1440, BASE + 1149, BASE + 2000))
        self.assertEqual((o.geometry.reward, 2 * o.geometry.distance), (560, 582))
        self.assertEqual(o.decision.source_ms, box.midnight() + box.ATTEMPT)
        self.assertFalse(o.entry or o.fills or o.fees or book.state.occupied)
        self.assertEqual(book.state.cash, 10000)

    def test_two_r_includes_equality_and_refuses_one_worse_point(self):
        for bid, profile, surplus in ((1186, "base", 0), (1185, "base", -3),
                                      (1186, "adverse", -9)):
            book = evaluate(slow, profile, overrides=((slow.ENTRY, bid, 10),))
            o, = book.outcomes
            self.assertEqual(o.geometry.surplus, surplus)
            self.assertEqual(o.reason, "room" if surplus else "target")
            self.assertEqual(bool(o.entry), not surplus)

    def test_stop_estimates_match_ordinary_exits_and_gaps_exceed_them(self):
        for source, ordinary, gap, loss in ((slow, 1373, 1562, "54.56"), (box, 1147, 998, "37.89")):
            for kind, price in (("stop", ordinary), ("gap", gap)):
                o = evaluate(source, outcome=kind).outcomes[-1]
                self.assertEqual((o.reason, o.fills[-1].price - BASE), ("stop", price))
                self.assertEqual(-o.net, o.size.risk if kind == "stop" else F(loss))
                if kind == "gap":
                    self.assertGreater(-o.net, o.size.risk)

    def test_survivors_flatten_at_their_individual_cutoffs(self):
        for source, price, net in ((slow, 1242, "-3.36"), (box, 1498, "7.11")):
            book = evaluate(source, outcome="clock")
            o = book.outcomes[-1]
            self.assertEqual((o.reason, o.fills[-1].price - BASE, o.net), ("clock", price, F(net)))
            end = (book.panel.partition.liquidate_ms if source is slow
                   else box.midnight() + box.CLOSE)
            self.assertEqual(o.exit.source_ms, end)
            self.assertFalse(book.state.occupied)
