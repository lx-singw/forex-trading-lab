"""S24. One TM-C slot across two real H4 breaks, simultaneous or staggered."""

from fractions import Fraction as Money
import unittest

from forex_demo_lab.program23.failure_review import run
from forex_demo_lab.program23.prices import prices

from .rival_tapes import ACTIVATE, BASE, END, EXIT, F, FILL, FIRST, H4, M5, SECOND, TIED_FIRST, fixture


class RivalTests(unittest.TestCase):
    def simultaneous(self, reason="target", *, tied=False, **options):
        book = run(*fixture(tied=tied, **options), "base")
        older, newer = (o for o in book.outcomes if o.signal)
        first, second = older.chart.origin, newer.chart.origin
        self.assertNotEqual(first.key, second.key)
        self.assertEqual((first.j.start_ms, second.j.start_ms), (TIED_FIRST if tied else FIRST, SECOND))
        self.assertEqual((second.contact.source_ms, first.contact.source_ms), (F + M5, F + 2 * M5))
        self.assertEqual(older.chart.f, newer.chart.f)
        self.assertEqual(older.chart.t2, newer.chart.t2)
        self.assertEqual(older.chart.target, first.r.level)
        # Both the visit order and the local IDs as strings favor the newer map.
        self.assertLess(str(second.number), str(first.number))
        proof, = (r for r in book.rows if r.execution.signals)
        self.assertEqual(proof.update.step.event.receipt_ms, END + 100)
        self.assertEqual(proof.execution.signals, (newer.signal, older.signal))
        self.assertEqual(proof.execution.selected, first.number)
        self.assertEqual(proof.execution.blocked, (second.number,))
        for o in (older, newer):
            self.assertEqual(o.signal.parent_ms, o.chart.origin.published_ms)
            self.assertEqual(o.signal.center_ms, o.chart.origin.j.start_ms)
            self.assertEqual(o.signal.sign, -o.chart.origin.sign)
        self.assertEqual((older.reason, newer.reason), (reason, "priority"))
        self.assertFalse(newer.ready_ms or newer.decision or newer.activation or newer.fills or newer.net)
        self.assertEqual(older.decision.receipt_ms, ACTIVATE)
        self.assertEqual(book.state.cash, 10000 + older.net)
        self.assertFalse(book.state.occupied)
        if reason != "target":
            self.assertFalse(older.activation or older.fills or older.net)
            self.assertFalse(any(r.update.state.reserved or r.update.state.held for r in book.rows))
        return older, newer

    def test_earlier_published_map_wins_despite_later_first_contact(self):
        older, newer = self.simultaneous()
        self.assertEqual(newer.signal.parent_ms - older.signal.parent_ms, 8 * H4)
        self.assertEqual((older.signal.limit - BASE, newer.signal.limit - BASE), (1150, 1550))
        self.assertEqual((older.entry.source_ms, older.exit.source_ms), (FILL, EXIT))
        self.assertEqual((older.size.steps, older.geometry.stop, older.net),
                         (10, BASE + 1391, Money("63.30")))

    def test_same_t_publication_uses_earliest_j_center(self):
        older, newer = self.simultaneous(tied=True)
        self.assertEqual(older.chart.origin.t, newer.chart.origin.t)
        self.assertEqual(older.chart.origin.target, BASE + 3500)
        self.assertEqual(older.signal.parent_ms, newer.signal.parent_ms)
        self.assertEqual(newer.signal.center_ms - older.signal.center_ms, 3 * H4)
        self.assertEqual((older.entry.bid, older.net), (BASE + 1150, Money("63.30")))

    def test_reflected_purchase_reserves_only_the_older_map(self):
        older, newer = self.simultaneous(buy=True)
        self.assertEqual((older.signal.side, newer.signal.side), ("buy", "buy"))
        self.assertEqual((older.signal.limit - BASE, newer.signal.limit - BASE), (1850, 1450))
        self.assertEqual((older.entry.ask, older.exit.bid), (BASE + 1850, BASE + 2500))
        self.assertEqual((older.size.steps, older.geometry.stop, older.net),
                         (10, BASE + 1619, Money("64.30")))

    def test_no_promotion_even_if_only_the_runner_up_has_room(self):
        older, newer = self.simultaneous("room", narrow=True)
        self.assertEqual((older.geometry.reward, older.geometry.distance), (140, 241))
        s = newer.signal
        terms, reason = prices("TM-C", "base", older.decision, origin=s.origin, side=s.side,
                               anchor=s.anchor, target=s.target, limit=s.limit)
        self.assertEqual(reason, "")
        self.assertEqual((terms.plan.entry - terms.target, terms.plan.stop - terms.plan.entry),
                         (540, 211))
        self.assertIsNone(newer.terms)

    def test_spread_rejection_consumes_the_claim_without_retry(self):
        older, _ = self.simultaneous("spread", overrides=((ACTIVATE, 980, 16),))
        self.assertEqual(older.decision.ask - older.decision.bid, 16)

    def test_earlier_origin_cannot_displace_a_position_across_rollover(self):
        book = run(*fixture(staggered=True), "base")
        older, newer = (o for o in book.outcomes if o.signal)
        self.assertLess(older.signal.parent_ms, newer.signal.parent_ms)
        self.assertEqual((newer.chart.start_ms, older.chart.start_ms), (F, END))
        self.assertEqual((newer.reason, older.reason), ("target", "occupied"))
        self.assertEqual((newer.entry.source_ms, newer.exit.source_ms), (FILL, EXIT + H4))
        self.assertLess(newer.entry.source_ms, older.chart.origin.contact.source_ms)
        self.assertEqual(older.before.commitment.plan.origin, newer.signal.origin)
        self.assertEqual((older.before.held, older.before.stop), (11, BASE + 1761))
        self.assertFalse(older.activation or older.fills or older.net)
        debit, = (r for r in book.rows if r.update.carry)
        self.assertEqual((debit.update.step.event.receipt_ms, debit.update.carry),
                         (END + H4, Money("0.165")))
        self.assertEqual((newer.fees, newer.carry, newer.net),
                         (Money("0.77"), Money("0.165"), Money("113.465")))
        self.assertEqual(tuple(d.change for d in book.days), (0, 0, Money("60.61"), Money("52.855")))
        self.assertEqual(book.state.cash, 10000 + newer.net)
