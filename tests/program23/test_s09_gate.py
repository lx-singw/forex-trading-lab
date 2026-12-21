"""G1 known-bad checks. All mutations are test-local and restore the reviewed code."""

from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from forex_demo_lab.program23 import InputError, Quote, dispatch, funding, postings
from forex_demo_lab.program23.bars import Bar
from forex_demo_lab.program23.checkpoint import Checkpoint, Delivery, RecoveryError
from forex_demo_lab.program23.peer import peer_at
from forex_demo_lab.program23.simulation import Simulator

from . import test_s06_pivots as pivots, test_s07_days as days
from . import test_s08_execution as execution, test_s08_priority as priority
from . import test_s09_equivalence as replay
from .catalogue import inventory
from .harness import Divergence, compare
from .test_s06_peer import EUR, GBP, candle
from .timing import SCENARIOS


class GateTests(unittest.TestCase):
    def test_future_pivot_detected(self):
        with patch.object(Bar, "known_before", lambda bar, cutoff_ms: True):
            with self.assertRaises(AssertionError):
                pivots.PivotTests().test_s04_late_finality_and_changed_suffix()

    def test_inclusive_readiness_detected(self):
        def inclusive(q, cutoff):
            return q.source_ms >= cutoff and q.receipt_ms >= cutoff

        with patch.object(Quote, "ready_after", inclusive):
            with self.assertRaises(AssertionError):
                execution.ExecutionTests().test_both_clocks_must_be_strictly_later()

    def test_reversed_side_detected(self):
        original = dispatch._working

        def wrong_side(policy, profile, ticket, quote, vetoes):
            q = replace(quote, ask=quote.bid) if ticket.terms.plan.sign == 1 else replace(
                quote, bid=quote.ask)
            return original(policy, profile, ticket, q, vetoes)

        with patch.object(dispatch, "_working", wrong_side):
            with self.assertRaisesRegex(InputError, "uncrossed-limit"):
                execution.ExecutionTests().test_bid_or_ask_only_then_exact_or_cross()

    def test_omitted_financing_detected(self):
        original = funding.advance

        def skipped(*args):
            state, rows = original(*args)
            return state, rows[:2] + rows[3:]

        with patch.object(funding, "advance", skipped):
            with self.assertRaises(AssertionError):
                days.DayTests().test_seven_elapsed_weekdays_both_profiles_and_directions()

    def test_capacity_bypass_detected(self):
        original = postings.size

        def bypass(*args, **kwargs):
            kwargs["free"] = None
            return original(*args, **kwargs)

        with patch.object(postings, "size", bypass):
            with self.assertRaises(AssertionError):
                replay.EquivalenceTests().test_split_capacity_recovery()

    def test_rearmed_signal_detected(self):
        original = Simulator._deliver

        def forget(sim, *args):
            sim._consumed.clear()
            return original(sim, *args)

        with patch.object(Simulator, "_deliver", forget):
            with self.assertRaises(AssertionError):
                priority.PriorityTests().test_release_and_rejection_keep_losers_spent()

    def test_cleared_pause_on_restore_detected(self):
        plan, tape = replay.ledger("gap-pause")
        original = Simulator.push

        def forget(sim, *args, **kwargs):
            row = original(sim, *args, **kwargs)
            if sim.state.paused:
                sim._book._state = replace(sim.state, paused=False)
            return row

        with TemporaryDirectory(dir="/tmp") as tmp:
            args = (Path(tmp), plan, tape)
            with Checkpoint.create(*args) as cp:
                cp.advance(3)
                self.assertTrue(cp.state.paused)
            with patch.object(Simulator, "push", forget):
                with self.assertRaisesRegex(RecoveryError, "replay-mismatch"):
                    with Checkpoint.resume(*args):
                        self.fail("lost latch admitted")

    def test_missing_failed_slot_detected(self):
        # Retain the whole declared inventory even when a slot has no value.
        ids = tuple(item["id"] for item in inventory("questions"))
        self.assertEqual(len(set(ids)), 57)
        expected = tuple((item, "failed" if i == 28 else "observed") for i, item in enumerate(ids))
        compare("slots", expected, expected)
        with self.assertRaisesRegex(Divergence, "slots step 29"):
            compare("slots", expected, tuple(item for item in expected if item[1] != "failed"))

    def test_peer_does_not_rewrite_primary(self):
        # A is a supplied primary signal. Evaluate only the evidence available to H.
        plan, tape = replay.ledger("clock-exit")
        primary = replay.recovered(plan, tape)
        for name in ("peer-tie-then-extend", "peer-tie-then-hold"):
            trace = SCENARIOS[name]
            peer = (*GBP[:2], replace(GBP[2], low=5300))
            suffix = candle("GBPUSD", 3, 7, trace.tape[-1].bid)
            for bars in (peer, peer + (suffix,)):
                known = peer_at(EUR, bars, ordered=True)
                self.assertEqual(known.status, "timely")
                self.assertEqual(known.aligned[-1].low, min(b.low for b in known.aligned[:-1]))
                self.assertEqual(replay.recovered(plan, tape), primary)
        sell = SCENARIOS["peer-sale"]
        high = int(sell.tape[0].facts[-1].split("=")[1])
        sale = tuple(candle("GBPUSD", i, bar.order, h - 30)
                     for i, (bar, h) in enumerate(zip(GBP, (5700, 5695, high), strict=True)))
        primary_sale = tuple(candle("EURUSD", i, bar.order, h - 30)
                             for i, (bar, h) in enumerate(zip(EUR, (1820, 1790, 1660), strict=True)))
        aligned = peer_at(primary_sale, sale, ordered=True).aligned
        self.assertGreater(aligned[-1].high, max(b.high for b in aligned[:-1]))
        early = replace(GBP[-1], start_ms=GBP[-1].start_ms - 1000,
                        end_ms=GBP[-1].end_ms - 1000)
        for bad in (GBP[:-1], (GBP[0], GBP[2]), (*GBP[:2], early)):
            decision = peer_at(EUR, bad, ordered=True)
            self.assertEqual((decision.status, decision.aligned), ("unknown", ()))
            self.assertEqual(replay.recovered(plan, tape), primary)

    def test_s04_spread_and_delay_rejection_slices(self):
        for name, reason in (("spread-at-cap", ""), ("spread-over-cap", "spread"),
                             ("price-veto-in-delay", "target-spent")):
            trace = SCENARIOS[name]
            sim = execution.trigger()
            for i, tick in enumerate(trace.tape[1:], 1):
                event = execution.q(i, tick.receipt_ms, tick.bid, tick.ask - tick.bid,
                                    source=tick.source_ms)
                row = Delivery(event).apply(sim)
                if i == 1:
                    self.assertEqual(row.vetoes, (reason,) if reason else ())
                else:
                    self.assertEqual(row.actions, ())
            self.assertEqual(sim.state.reserved, 0 if reason else 14)
