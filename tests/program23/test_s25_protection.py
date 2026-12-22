"""030 one-time amendments on surviving positions. All prices are invented."""

from dataclasses import replace
from fractions import Fraction as F
from itertools import product
import unittest

from forex_demo_lab.program23.challenger import Challenger
from forex_demo_lab.program23.challenger_review import _pair, compare
from forex_demo_lab.program23.events import InputError

from .challenger_tapes import HOUR, OPEN, amendment, capacity
from .test_s25_native import check_frozen


class ProtectionTests(unittest.TestCase):
    def test_exact_half_initial_risk_only_after_fills_and_once(self):
        for policy, profile, side in product(("C07", "C08"), ("base", "adverse"), (1, -1)):
            with self.subTest(policy=policy, profile=profile, side=side):
                r = compare(*amendment(policy, profile, side=side))
                pair, = r.pairs
                move = pair.common_move
                self.assertEqual(move, pair.native_move)
                leg = pair.common
                n, offset = (22, 9) if profile == "base" else (21, 15)
                self.assertEqual((move.risk, move.net, move.carry), (n, F(n, 2), 0))
                self.assertEqual((move.old_stop, move.new_stop, move.target),
                                 (leg.entry - side * 100, leg.entry + side * offset,
                                  leg.entry + side * 200))
                short, trigger, exit_row = r.rows[move.quote.order-2:move.quote.order+1]
                self.assertEqual(short.update.state.equity - 10000, move.net - F(n, 100))
                self.assertIsNone(short.common_move)
                self.assertEqual(short.update.state.stop, move.old_stop)
                self.assertEqual(trigger.execution.actions, ("amend",))
                self.assertEqual(trigger.execution.fills, ())
                self.assertEqual(trigger.execution.prior.terms.plan.stop, move.old_stop)
                self.assertEqual(trigger.update.state.stop, move.new_stop)
                self.assertEqual(trigger.update.state.commitment.size, short.update.state.commitment.size)
                self.assertEqual(trigger.update.state.held, n)
                self.assertEqual(exit_row.execution.actions, ("stop",))
                self.assertEqual(sum(bool(row.common_move) for row in r.rows), 1)
                self.assertEqual((leg.exit_kind, leg.net, pair.native.net), ("stop", 0, 0))

    def test_target_first_or_after_amendment_and_gap_through_level(self):
        for policy, side in (("C07", 1), ("C08", -1)):
            paths = [compare(*amendment(policy, side=side, outcome=outcome))
                     for outcome in ("direct", "target", "gap")]
            direct, target, gap = (r.pairs[0] for r in paths)
            self.assertIsNone(direct.native_move)
            self.assertIsNone(direct.common_move)
            self.assertEqual(direct.common.exit_quote.receipt_ms, OPEN + 4000)
            self.assertEqual(target.common_move, gap.common_move)
            self.assertEqual((target.common.exit_kind, target.common.exit_price),
                             ("target", direct.common.target))
            self.assertEqual(gap.common.exit_price, gap.common_move.new_stop - side * 122)
            self.assertEqual((gap.common.net, gap.native.net), (F("-26.40"), F("-26.40")))
            self.assertLess(gap.common.net, -gap.common_move.risk)
            # Changed future suffixes cannot alter any earlier row in either book.
            stop = gap.common_move.quote.order
            self.assertEqual(paths[1].rows[:stop], paths[2].rows[:stop])
            self.assertEqual(paths[0].rows[:stop-1], paths[1].rows[:stop-1])

    def test_first_debit_rounds_toward_profit_and_next_debit_cannot_rearm(self):
        r = compare(*amendment("C08", side=-1, outcome="rollover"))
        check_frozen(r)
        pair = r.pairs[0]
        a, b = pair.native_move, pair.common_move
        self.assertEqual((a.new_stop, b.new_stop), (F("111055.5"), 111055))
        self.assertEqual((a.carry, b.carry, b.net), (F(".33"), F(".33"), F("11.11")))
        self.assertEqual(b.quote.receipt_ms, r.plan.funded_ms + HOUR)
        self.assertEqual(pair.common.carry, F(".66"))
        self.assertEqual(sum(bool(row.common_move) for row in r.rows), 1)
        self.assertEqual(sum(bool(row.native_move) for row in r.rows), 1)
        self.assertEqual(pair.native.exit_quote.order, pair.common.exit_quote.order + 1)
        self.assertEqual((pair.native.net, pair.common.net), (F("-.44"), F("-.22")))

    def test_same_raw_stream_different_capacity_after_exit(self):
        for parent, child in (("C05", "C07"), ("C06", "C08")):
            a, b = (compare(*capacity(p)) for p in (parent, child))
            check_frozen(a)
            check_frozen(b)
            self.assertEqual(a.source_digest, b.source_digest)
            for x, y in zip(a.pairs, b.pairs, strict=True):
                self.assertEqual(x.decision.reading, replace(y.decision.reading, policy=parent))
            self.assertEqual((a.pairs[2].native.reason, a.pairs[2].common.reason),
                             ("busy", "busy-opening"))
            self.assertEqual((b.pairs[2].native.steps, b.pairs[2].common.steps), (19, 19))
            self.assertEqual([x.common.net for x in b.pairs], [0, 0, F("44.27")])
            self.assertEqual(a.state.cash, F("10042.46"))
            for lane in ("native", "common"):
                self.assertEqual((a.counts(lane).raw, a.counts(lane).fills), (2, 1))
                self.assertEqual((b.counts(lane).raw, b.counts(lane).fills), (2, 2))

    def test_new_stop_cannot_trade_a_quote_predating_its_activation(self):
        plan, tape = amendment()
        for delta in (-1, 0):
            run = Challenger(plan)
            for q in tape:
                if q.receipt_ms == OPEN + 4000:
                    q = replace(q, receipt_ms=OPEN + 4500)
                    row = run.push(q)
                    self.assertEqual(row.execution.active.effective_ms, OPEN + 4500)
                elif q.receipt_ms == OPEN + 5000:
                    q = replace(q, source_ms=OPEN + 4500 + delta)
                    if delta:
                        with self.assertRaisesRegex(InputError, "unproven-execution-order"):
                            run.push(q)
                        self.assertTrue(run.halted)
                        self.assertEqual(run.state.held, 22)
                    else:
                        self.assertEqual(run.push(q).execution.actions, ("stop",))
                    break
                else:
                    run.push(q)

    def test_independent_audit_blocks_missing_or_repriced_amendment(self):
        r = compare(*amendment())
        i = r.pairs[0].common_move.quote.order - 1
        move = r.rows[i].common_move
        for changes in (dict(common_move=None), dict(native_move=None),
                        dict(common_move=replace(move, net=move.net + 1)),
                        dict(native_move=replace(move, new_stop=move.new_stop + 1))):
            rows = list(r.rows)
            rows[i] = replace(rows[i], **changes)
            with self.assertRaisesRegex(InputError, "control-reconciliation"):
                _pair(r.plan, rows, r.final)
