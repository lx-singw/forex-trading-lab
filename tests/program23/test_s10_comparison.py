"""Whole-account witnesses. Neither engine receives a sign, quantity or fill."""

from dataclasses import replace
from fractions import Fraction as F
import unittest
from unittest.mock import patch

from forex_demo_lab.program23 import InputError
from forex_demo_lab.program23.controls import Controls
from forex_demo_lab.program23.hourly import HOUR
from forex_demo_lab.program23.reconciliation import Counts, compare

from . import native_reference as frozen
from .control_tapes import OPEN, Quote, fixture, two_crosses


def projection(number, expected):
    """For frozen floating-point projection only. Canonical comparisons are exact."""
    if abs(F(number) - expected) > F(1, 10**9):
        raise AssertionError("unexpected frozen numeric residual")


def check_frozen(report):
    """Run the hash-verified original on the very same invented source ticks."""
    ref = frozen.engine(report.plan.profile, report.plan.funded_ms)
    for row in report.rows:
        if row is None:
            continue
        event = row.publication.step.event
        if isinstance(event, Quote) and event.tradeable:
            decisions = len(ref.decision_log)
            frozen.step(ref, event)
        if row.native is None:
            continue
        if row.native.opening:
            offered = row.native.reason not in {"warmup", "busy", "gap"}
            if len(ref.decision_log) - decisions != int(offered):
                raise AssertionError("unexpected frozen decision count")
            if offered:
                old = ref.decision_log[-1]
                reading = row.opening
                if (old["side"], old["reason"], old["hour_start_ms"]) != (
                        reading.side, reading.reason, reading.end_ms):
                    raise AssertionError("unexpected frozen decision")
                projection(old["stop_distance"] * 100000, reading.distance)
        actual = row.native.state
        projection(ref.balance, actual.cash)
        projection(ref.last_equity, actual.equity)
        projection(ref.day_start_equity, actual.reference)
        projection(ref.peak_tick_equity, actual.peak)
        projection(ref.max_tick_drawdown, actual.max_drawdown)
        held = F(str(ref.position.lots)) * 100 if ref.position else 0
        if (held, ref.paused) != (actual.held, actual.paused):
            raise AssertionError("unexpected frozen account divergence")
        if held:
            if ref.position.side != actual.position.side:
                raise AssertionError("frozen side")
            projection(ref.position.entry * 100000, actual.position.entry)
            projection(ref.position.stop * 100000, actual.position.stop)
            projection(ref.position.target * 100000, actual.position.target)
    ref.finish()
    projection(ref.balance, report.final.state.cash)
    return ref


def grid_jump(profile):
    slip = 2 if profile == "base" else 5
    # +149 points crosses 1038/7 but not 150. A subsequent gap stops the
    # common trade. Both engines see exactly the same entry price.
    return fixture(profile=profile, total=519, duration=1, tail=(
        (2101, 111068, 10), (2200, 111078 + slip + 149, 10), (3000, 110900, 10)))


class ComparisonTests(unittest.TestCase):
    def test_flat_cash_in_both_cost_cells(self):
        for profile in ("base", "adverse"):
            report = compare(*fixture(policy="CASH", profile=profile))
            self.assertEqual(report.daily_equity, ((13, 10000), (14, 10000)))
            self.assertEqual((report.observed, report.scheduled, report.pairs), (2, 2, ()))
            self.assertEqual(report.counts("common"), Counts(0, 0, 0, 0, 0, 0, 0))
            for row in report.rows:
                self.assertIsNone(row.execution)
                self.assertFalse(row.decisions)
                s = row.update.state
                self.assertFalse(s.occupied or s.paused or s.incidents)
                self.assertEqual((s.equity, s.cash, s.reference, s.peak), (10000,) * 4)
                self.assertEqual((s.fees, s.carry, s.gross, s.margin, s.max_drawdown), (0,) * 5)
                if row.native:
                    self.assertFalse(row.native.attempt)
                    self.assertEqual(row.native.state.equity, 10000)
            self.assertEqual(report.final.state.cash, 10000)

    def test_identical_open_prices_different_marks_and_precharge_references(self):
        for profile, steps, entry, mark, liquidation, debit, final in (
            ("base", 22, 111080, "9996.59", "9995.38", "1.98", "10040.48"),
            ("adverse", 21, 111083, "9995.80", "9993.70", "3.78", "10036.12"),
        ):
            report = compare(*fixture(profile=profile))
            old = check_frozen(report)
            self.assertEqual(len(old.trades), 1)
            p = report.pairs[0]
            self.assertEqual((p.opening.source_ms, p.decision.bar.published_ms,
                              p.common.attempt.source_ms), (OPEN, OPEN + 100, OPEN + 2101))
            self.assertEqual(p.differences, ("timing", "mark"))
            self.assertEqual((p.native.mark, p.common.mark), (F(mark), F(liquidation)))
            for leg in (p.native, p.common):
                self.assertEqual((leg.steps, leg.entry, leg.stop, leg.target),
                                 (steps, entry, entry - 100, entry + 200))
                self.assertEqual((leg.exit_price, leg.exit_kind, leg.carry),
                                 (entry + 200, "target", F(debit)))
                self.assertEqual(10000 + leg.net, F(final))
            self.assertEqual(report.daily_equity, ((13, F(liquidation)), (14, F(final))))
            self.assertEqual((report.final.state.reference, report.state.reference),
                             (F(mark), F(liquidation)))
            self.assertEqual(report.final.state.cash, report.state.cash)
            self.assertEqual(report.counts("common", 1), Counts(1, 1, 0, 1, 0, 1, 1))

    def test_fractional_distance_changes_size_target_and_result(self):
        for profile, left, right, slip, fee in (("base", 30, 29, 2, 7), ("adverse", 28, 27, 5, 10)):
            report = compare(*grid_jump(profile))
            check_frozen(report)
            p, = report.pairs
            self.assertEqual((p.decision.reading.distance, p.decision.reading.grid), (F(519, 7), 75))
            self.assertEqual((p.native.steps, p.common.steps), (left, right))
            self.assertEqual((p.native.exit_kind, p.common.exit_kind), ("target", "stop"))
            entry = 111078 + slip
            self.assertEqual(p.native.net, (F(1038, 7) - fee) * left / 100)
            self.assertEqual(p.common.net, F((110900 - slip - entry - fee) * right, 100))
            self.assertIn("grid", p.differences)
            self.assertIn("exit_quote", p.differences)
            self.assertEqual((p.native.margin, p.common.margin),
                             (F(entry * left, 1000), F(entry * right, 1000)))

    def test_late_spread_can_lose_or_gain_a_trade(self):
        for open_width, late_width, left, right in ((10, 16, 22, 0), (16, 10, 0, 22)):
            report = compare(*fixture(spread=open_width, tail=(
                (2101, 111068, late_width), (2102, 111068, 10), (HOUR, 111900, 10))))
            check_frozen(report)
            p = report.pairs[0]
            self.assertEqual((p.native.steps, p.common.steps), (left, right))
            self.assertEqual(p.common.attempt.receipt_ms, OPEN + 2101)
            self.assertEqual((p.common if left else p.native).reason, "spread")
            self.assertEqual(report.counts("common").attempts, 1)
            self.assertEqual(report.counts("common").fills, int(bool(right)))

    def test_displaced_quote_and_predeclared_close(self):
        report = compare(*fixture(duration=1, liquidate=4000, tail=(
            (2101, 111078, 10), (4000, 111100, 10), (HOUR - 1, 111120, 10))))
        check_frozen(report)
        p, = report.pairs
        self.assertEqual((p.native.entry, p.common.entry), (111080, 111090))
        self.assertEqual((p.native.exit_kind, p.common.exit_kind), ("end_of_sample", "clock"))
        self.assertEqual((p.native.exit_price, p.common.exit_price), (111118, 111098))
        self.assertEqual((p.native.net, p.common.net), (F("6.82"), F("0.22")))
        self.assertLess(p.common.exit_quote.order, p.native.exit_quote.order)

    def test_short_gap_exits_on_ask_with_no_entry_spread_veto(self):
        report = compare(*fixture(side=-1, duration=1, tail=(
            (2101, 111068, 10), (3500, 111068, 600))))
        check_frozen(report)
        p, = report.pairs
        for leg in (p.native, p.common):
            self.assertEqual((leg.entry, leg.stop, leg.exit_price), (111066, 111166, 111670))
            self.assertEqual(leg.net, -F(611 * 22, 100))
        self.assertTrue(report.rows[-2].update.state.paused and report.final.state.paused)
        # The terminal watermark is at midnight. The common clock resets,
        # whereas native time stops at the final observed quote.
        self.assertFalse(report.state.paused)
        self.assertEqual(report.state.pauses, 1)

    def test_remaining_daily_room_after_a_real_loss(self):
        report = compare(*two_crosses())
        check_frozen(report)
        loss, reversal = report.pairs
        self.assertEqual((loss.native.net, loss.common.net), (-F("89.98"),) * 2)
        self.assertEqual((reversal.decision.reading.side, reversal.decision.reading.grid), (-1, 148))
        self.assertEqual((reversal.native.budget, reversal.common.budget),
                         (F("9910.02") / 400, F("10.02")))
        self.assertEqual((reversal.native.steps, reversal.common.steps), (15, 6))
        self.assertEqual(report.counts("common", -1), Counts(1, 1, 0, 1, 0, 1, 1))
        self.assertEqual(report.state.cash, F("9908.76"))
        self.assertEqual(report.final.state.cash, F("9906.87"))

        latched = compare(*two_crosses(gap=110600))
        check_frozen(latched)
        self.assertTrue(latched.state.paused)
        self.assertEqual(latched.pairs[1].common.reason, "paused")
        self.assertEqual(latched.counts("common", -1).account_vetoes, 1)
        self.assertEqual(latched.counts("common", -1).attempts, 0)

    def test_ten_to_one_margin_and_both_commissions(self):
        report = compare(*fixture(first=150000, total=140, duration=1,
                                  tail=((2101, 150000, 10), (3000, 150500, 10))))
        check_frozen(report)
        p, = report.pairs
        for leg in (p.native, p.common):
            self.assertEqual((leg.steps, leg.margin, leg.fees), (66, F("9900.792"), F("4.62")))
            self.assertGreater((leg.margin + leg.fees / 2) * 67 / 66, 10000)

    def test_valid_abstention_is_distinct_from_incomplete_evidence(self):
        quiet = compare(*fixture(side=0, duration=1, tail=((2101, 111068, 10),)))
        self.assertEqual(quiet.pairs[0].common.reason, "no-cross")
        self.assertEqual(quiet.state.cash, 10000)
        with self.assertRaisesRegex(InputError, "insufficient-hourly-history"):
            compare(*fixture(count=200))
        for policy in ("CASH", "C00"):
            plan, tape = fixture(policy=policy)
            with self.assertRaisesRegex(InputError, "incomplete-chart"):
                compare(plan, tape[:-1])
            with self.assertRaises(InputError):
                compare(plan, tape[:1] + tape[2:])

    def test_mutated_report_fields_cannot_reconcile(self):
        from forex_demo_lab.program23 import reconciliation
        original = reconciliation._common

        def incorrect(rows):
            result = original(rows)
            result[201] = replace(result[201], fees=F("1.53"))
            return result

        with patch.object(reconciliation, "_common", incorrect):
            with self.assertRaisesRegex(InputError, "control-reconciliation"):
                compare(*fixture())

    def test_observation_is_not_an_alias_of_signal_history(self):
        plan, tape = fixture()
        run = Controls(plan)
        for q in tape[:-3]:
            last = run.push(q)
        old = run.fingerprint()
        object.__setattr__(last.decisions[-1].bar, "close", 1)
        object.__setattr__(last.publication.bars[-1], "high", 111999)
        self.assertEqual(run.fingerprint(), old)
        for q in tape[-3:]:
            run.push(q)
        self.assertEqual(run.finish().state.cash, F("10040.48"))

    def test_native_geometry_applies_to_the_grid_before_sizing(self):
        for first, reason in ((187, "invalid-distance"), (188, "invalid-distance"), (189, "entry")):
            # 100-point stop. The archived symmetric guard needs entry > 2d.
            report = compare(*fixture(first=first, level=150, duration=1,
                                      tail=((2101, first, 10), (6000, 500, 10))))
            pair, = report.pairs
            self.assertEqual((pair.native.reason, pair.common.reason), (reason, reason))

    def test_unexplained_underallocation_blocks_comparison(self):
        from forex_demo_lab.program23 import postings
        original = postings.size

        def clip(*args, **kwargs):
            kwargs["cap_steps"] = 1
            return original(*args, **kwargs)

        with patch.object(postings, "size", clip):
            with self.assertRaisesRegex(InputError, "control-reconciliation"):
                compare(*fixture())

    def test_common_grid_rounds_once_before_computing_target(self):
        for side in (-1, 1):
            report = compare(*fixture(side=side, total=701))
            check_frozen(report)
            pair = report.pairs[0]
            self.assertEqual(pair.decision.reading.distance, F(701, 7))
            self.assertEqual(pair.decision.reading.grid, 101)
            self.assertEqual(pair.native.target, pair.native.entry + side * F(1402, 7))
            self.assertEqual(pair.common.target, pair.common.entry + side * 202)
            self.assertEqual(pair.common.stop, pair.common.entry - side * 101)
            self.assertEqual((pair.native.steps, pair.common.steps), (22, 22))

    def test_bad_policy_or_injected_order_cannot_reach_control(self):
        plan, tape = fixture()
        for policy in ("C01", "JEA-A", "cash", "", None):
            with self.assertRaises(InputError):
                replace(plan, policy=policy)
        with self.assertRaises(TypeError):
            Controls(plan).push(tape[0], signals=())
        with self.assertRaises(TypeError):
            replace(plan, order_hook=object())
        with (patch("socket.socket", side_effect=AssertionError),
              patch("subprocess.Popen", side_effect=AssertionError),
              patch("os.system", side_effect=AssertionError)):
            self.assertEqual(compare(plan, tape).state.cash, F("10040.48"))
