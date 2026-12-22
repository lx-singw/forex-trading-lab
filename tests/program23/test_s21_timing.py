"""S21. A return before the next candle closes and a later eligible gap."""

from fractions import Fraction as F
import unittest

from forex_demo_lab.program23.turn_review import compare, run

from . import cameron_tapes
from .turn_tapes import BASE, BREAK, M5, RETURN, fixture


def books(early):
    panel, study, tape = fixture(early=early)
    c = run(panel, tape, "CL-C", "base")
    pair = compare(study, tape, "base")
    if not c.source_digest == pair.f.source_digest == pair.a.source_digest:
        raise AssertionError("mismatched quotes")
    return c, pair


class TimingTests(unittest.TestCase):
    def test_both_limits_can_fill_while_a_still_needs_a_gap(self):
        book, pair = books(True)
        c, = book.outcomes
        f, a = pair.matches[-1].f, pair.matches[-1].a
        self.assertEqual(pair.matches[-1].funded, "f-only")
        self.assertEqual((c.path.j, c.path.k, c.path.u),
                         (f.path.morning.j, f.path.morning.k, f.path.y))
        self.assertEqual((c.path.s.start_ms, c.path.c.end_ms), (f.path.s.start_ms, BREAK))
        self.assertEqual((c.path.c.order, f.path.m.order, a.path.m.order), (3189,) * 3)
        self.assertEqual(f.path.m, a.path.m)
        area, = c.path.gaps
        self.assertEqual((area.low, area.high, area.end_ms), (BASE + 1300, BASE + 1310, BREAK))
        self.assertEqual((c.path.raw, c.terms.plan.entry, f.terms.plan.entry),
                         (BASE + 1305, BASE + 1315, BASE + 1320))
        self.assertEqual(c.activation, f.activation)
        self.assertEqual(c.activation.receipt_ms, BREAK + 4000)
        self.assertEqual(c.entry, f.entry)
        self.assertEqual((c.entry.receipt_ms, c.entry.ask), (RETURN, BASE + 1315))
        self.assertEqual((c.terms.plan.stop, f.terms.plan.stop), (BASE + 1179,) * 2)
        self.assertEqual((c.first, c.exit), (f.exit, f.exit))
        self.assertEqual([v.steps for v in c.fills], [16, 8, 8])
        self.assertEqual([v.steps for v in f.fills], [16, 16])
        self.assertIsNone(pair.a.rows[c.entry.order - 1].execution.active)
        self.assertEqual((a.path.n.end_ms, a.path.n.low), (BREAK + M5, BASE + 1305))
        self.assertEqual(a.reason, "missing-gap")
        self.assertFalse(a.signal or a.entry)
        self.assertEqual((c.net, f.net, a.net), (F("67.44"), F("107.68"), 0))

    def test_one_shallower_return_preserves_a_and_misses_both_earlier_limits(self):
        first, second = (fixture(early=x)[2] for x in (True, False))
        diff, = [(x, y) for x, y in zip(first, second, strict=True) if x != y]
        self.assertEqual([(e.receipt_ms, e.bid - BASE) for e in diff],
                         [(RETURN, 1305), (RETURN, 1340)])
        book, pair = books(False)
        c, = book.outcomes
        f, a = pair.matches[-1].f, pair.matches[-1].a
        self.assertEqual(pair.matches[-1].funded, "a-only")
        self.assertEqual((c.activation.order, f.activation.order), (3191, 3191))
        self.assertEqual((c.reason, f.reason), ("target-spent",) * 2)
        self.assertEqual((a.path.area.far, a.path.area.near), (BASE + 1310, BASE + 1340))
        self.assertEqual(a.signal.watch_ms, BREAK + M5)
        self.assertEqual(a.path.n.published_ms, BREAK + M5 + 1000)
        self.assertEqual(a.activation.receipt_ms, BREAK + M5 + 4000)
        self.assertEqual(a.entry.receipt_ms, RETURN + M5)
        self.assertEqual(a.entry.ask, BASE + 1340)
        self.assertEqual((c.net, f.net, a.net), (0, 0, F("91.42")))
        self.assertEqual(sum(pair.f_minus_a), -a.net)

    def test_later_gap_cannot_repair_equality_at_c(self):
        panel, _, tape = fixture(early=False, completed=False)
        book = run(panel, tape, "CL-C", "base")
        c, = book.outcomes
        self.assertEqual((c.path.c.end_ms, c.path.c.low), (BREAK, BASE + 1300))
        self.assertEqual((c.path.s.high, c.reason), (c.path.c.low, "missing-gap"))
        self.assertFalse(c.signal or c.fills)
        self.assertEqual(book.state.cash, 10000)
        self.assertFalse(any(r.execution.signals for r in book.rows))

    def test_concurrent_hourly_invalidation_precedes_confirmation(self):
        panel, _, tape = fixture(lose_context=True)
        book = run(panel, tape, "CL-C", "base")
        c, = book.outcomes
        self.assertEqual(c.reason, "lost-context")
        self.assertTrue(c.path.s and not c.path.c)
        row, = (r for r in book.rows if c.path in r.events)
        self.assertEqual(row.update.step.event.receipt_ms, BREAK + 1000)
        self.assertEqual(row.execution.actions, ("publish-H1", "publish-M5"))
        self.assertFalse(c.signal or c.fills)

    def test_hourly_loss_cancels_only_the_still_unfilled_reservation(self):
        # A 300-point spread keeps ask above the buy limit even though the
        # closing bid breaches P. Compare an already filled purchase.
        end = cameron_tapes.T + 9 * M5
        for prior_fill in (False, True):
            edits = ((end + 2101, 1140, 10), (end + 3000, 1080 if prior_fill else 1140, 10),
                     (end + 60000, 849, 300), (end + M5 + 1000, 1080, 10),
                     (end + M5 + 2000, 1450, 10))
            source = cameron_tapes.fixture(candles=cameron_tapes.EIGHTH, outcome="quiet", overrides=edits)
            book = run(*source, "CL-C", "base")
            c, = book.outcomes
            self.assertEqual(c.size.steps, 18)
            hour, = (r for r in book.rows if r.update.step.event.receipt_ms == end + M5 + 100)
            self.assertFalse(hour.update.state.occupied)
            if prior_fill:
                self.assertEqual(c.reason, "stop")
                self.assertEqual((c.exit.receipt_ms, c.fills[-1].price), (end + 60000, BASE + 847))
                self.assertEqual(c.net, F("-51.48"))
                self.assertFalse(hour.execution.vetoes)
            else:
                self.assertEqual(hour.execution.before.reserved, 18)
                self.assertEqual(hour.execution.vetoes, ("invalidated",))
                self.assertEqual((c.reason, c.fills, c.net), ("invalidated", (), 0))
