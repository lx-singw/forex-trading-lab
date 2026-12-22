"""Whole-account adaptations. No fill, stop, vote or signal is injected."""

from dataclasses import replace
from datetime import timedelta
from fractions import Fraction as F
import unittest

from forex_demo_lab.program23.challenger import Challenger, Plan
from forex_demo_lab.program23.challenger_review import _pair, compare
from forex_demo_lab.program23.challengers import VOTES
from forex_demo_lab.program23.events import InputError
from forex_demo_lab.program23.reconciliation import Counts

from .challenger_tapes import FIRST, HOUR, OPEN, fixture
from .control_tapes import two_crosses
from .test_s25_native import check_frozen


def migrate(plan, policy):
    return Plan(policy=policy, profile=plan.profile, sessions=plan.sessions, known_ms=plan.known_ms,
                funded_ms=plan.funded_ms, partition=plan.partition, max_gap_ms=plan.max_gap_ms)


class AccountTests(unittest.TestCase):
    def test_selector_preserves_reversion_and_trend_filter_abstains(self):
        reports = [compare(*fixture(rule, pattern="reversion", duration=1))
                   for rule in ("C03", "C04", "C05")]
        self.assertEqual(len({r.source_digest for r in reports}), 1)
        for r in reports:
            check_frozen(r)
        direct, selector, filtered = (r.pairs[0] for r in reports)
        self.assertEqual(direct.common, selector.common)
        self.assertEqual(selector.common.steps, 22)
        self.assertEqual(selector.native_reading.reason, "selector_range:range_reentry")
        self.assertEqual(filtered.common.reason, "trend_only_abstain:selector_range:range_reentry")
        self.assertFalse(filtered.common.attempt or filtered.native.attempt)

    def test_opening_exit_keeps_opposite_signal_blocked_even_after_late_proof(self):
        plan, tape = two_crosses()
        tape = tuple(replace(q, bid=110998, ask=111008)
                     if q.receipt_ms == plan.funded_ms + 3000 else q for q in tape)
        r = compare(migrate(plan, "C01"), tape)
        check_frozen(r)
        first, second = r.pairs
        self.assertEqual(first.common.exit_quote, second.opening)
        self.assertLess(second.opening.receipt_ms, second.decision.bar.published_ms)
        self.assertEqual(second.decision.reading.side, -1)
        self.assertEqual((second.native.reason, second.common.reason), ("busy", "busy-opening"))
        self.assertEqual(r.counts("common"), Counts(2, 2, 1, 1, 0, 1, 1))

    def test_single_vote_budget_and_opposition(self):
        for rule in VOTES:
            for pattern in ("two", "opposed"):
                r = compare(*fixture(rule, pattern=pattern, duration=1))
                check_frozen(r)
                pair, = r.pairs
                trace = pair.decision.reading
                self.assertEqual(tuple(m.side for m in trace.members),
                                 (0 if pattern == "two" else -1, 1, 1))
                if rule == "AGREE2" and pattern == "two":
                    self.assertEqual(trace.supporters, ("C05", "C06"))
                    self.assertEqual((pair.common.budget, pair.common.steps), (25, 22))
                    self.assertEqual(r.counts("common", 1), Counts(1, 1, 0, 1, 0, 1, 1))
                else:
                    self.assertEqual(trace.reason, "conflicting_votes" if pattern == "opposed"
                                     else "insufficient_agreement")
                    self.assertEqual(r.counts("native"), Counts(0, 0, 0, 0, 0, 0, 0))
                    self.assertFalse(pair.common.attempt)
                    self.assertEqual(r.state.cash, 10000)

    def test_adverse_vote_leverage_spread_and_wednesday_carry(self):
        price = 500000  # High invented quote makes the common deposit bind.
        for rule, side in zip(VOTES, (1, -1), strict=True):
            r = compare(*fixture(rule, "adverse", side=side, first=price,
                                 tail=((2101, price, 10), (HOUR, price + side * 400, 10))))
            check_frozen(r)
            pair = r.pairs[0]
            a, b = pair.native, pair.common
            self.assertEqual(pair.differences[0], "spread-floor")
            self.assertEqual((a.attempt.ask, b.attempt.ask), (price + 12, price + 10))
            self.assertEqual((a.entry, b.entry), (price + 17, price + 15) if side == 1
                             else (price - 5, price - 5))
            self.assertEqual((a.steps, b.steps), (21, 19))
            self.assertEqual((a.margin, b.margin), (F(a.entry * 21, 3000), F(b.entry * 19, 1000)))
            self.assertEqual(a.carry, F(21, 100) * 3 * (F(9, 2) if side == 1 else F(9, 4)))
            self.assertEqual(b.carry, F(19, 100) * 3 * (6 if side == 1 else 3))
            self.assertEqual((a.mark, b.mark), (10000 - F(21 * 22, 100), 10000 - F(19 * 30, 100)))
            self.assertEqual(r.daily_equity, ((OPEN // (24 * HOUR), b.mark),
                                              (OPEN // (24 * HOUR) + 1, 10000 + b.net)))

    def test_rounding_changes_quantity_and_turns_target_into_gap_stop(self):
        r = compare(*fixture("C02", total=694, duration=1,
                             tail=((2101, FIRST, 10), (3000, 111279, 10), (4000, 110900, 10))))
        check_frozen(r)
        pair, = r.pairs
        self.assertEqual((pair.decision.reading.distance, pair.decision.reading.grid), (F(694, 7), 100))
        self.assertEqual(pair.differences[:2], ("timing", "grid"))
        self.assertEqual((pair.native.steps, pair.common.steps), (23, 22))
        self.assertEqual((pair.native.exit_kind, pair.native.exit_price), ("target", 111080 + F(1388, 7)))
        self.assertEqual((pair.common.exit_kind, pair.common.exit_price), ("stop", 110898))
        self.assertGreater(pair.native.net, 0)
        self.assertEqual(pair.common.net, F("-41.58"))

    def test_c01_remaining_room_and_gap_pause(self):
        for gap in (110680, 110580):
            plan, tape = two_crosses(gap=gap)
            r = compare(migrate(plan, "C01"), tape)
            check_frozen(r)
            a, b = r.pairs
            self.assertEqual((a.decision.reading.side, b.decision.reading.side), (1, -1))
            self.assertEqual(a.common.exit_price, gap - 2)
            if gap == 110680:
                self.assertEqual((b.native.steps, b.common.steps), (15, 6))
                self.assertEqual((b.native.budget, b.common.budget), (F("24.77505"), F("10.02")))
                self.assertEqual(b.common.exit_kind, "clock")
            else:
                self.assertEqual((b.native.reason, b.common.reason), ("paused", "paused"))
                self.assertEqual(r.counts("common", -1).account_vetoes, 1)
                self.assertTrue(r.state.paused)

    def test_source_close_received_in_next_hour_changes_vote(self):
        plan, tape = fixture("AGREE2", duration=1)
        k = next(i for i, q in enumerate(tape) if q.receipt_ms == OPEN)
        high = replace(tape[k-2], source_ms=OPEN - 2, receipt_ms=OPEN)
        close = replace(tape[k-1], source_ms=OPEN - 1, receipt_ms=OPEN)
        r = compare(plan, (*tape[:k-2], high, close, *tape[k:]))
        check_frozen(r)
        pair = r.pairs[0]
        self.assertEqual(pair.differences[:2], ("receipt-hour", "receipt-time"))
        self.assertEqual((pair.native_reading.side, pair.decision.reading.side), (0, 1))
        self.assertEqual((r.counts("native").fills, r.counts("common").fills), (0, 1))
        rows = list(r.rows)
        rows[k-2] = replace(rows[k-2], opening=pair.decision.reading)
        with self.assertRaisesRegex(InputError, "control-reconciliation"):
            _pair(plan, rows, r.final)

    def test_strict_processing_delay_and_one_spread_attempt(self):
        plan, tape = fixture("C04", duration=1, proof=500, tail=(
            (2500, FIRST, 10), (2502, FIRST, 16), (2503, FIRST, 10), (2600, FIRST + 400, 10)))
        tape = tuple(replace(q, receipt_ms=OPEN + 2501) if q.receipt_ms == OPEN + 2500 else q
                     for q in tape)
        r = compare(plan, tape)
        check_frozen(r)
        pair, = r.pairs
        self.assertEqual(pair.decision.bar.published_ms, OPEN + 500)
        self.assertEqual(pair.common.attempt.source_ms, OPEN + 2502)
        self.assertEqual(pair.common.reason, "spread")
        self.assertEqual((pair.common.net, pair.native.net), (0, F("42.46")))
        self.assertEqual(r.counts("common"), Counts(1, 1, 0, 1, 0, 0, 0))

    def test_expiry_and_no_weekend_catch_up(self):
        r = compare(*fixture("C06", tail=((2100, FIRST, 10), (HOUR, FIRST + 400, 10))))
        self.assertEqual(r.pairs[0].common.reason, "expire")
        self.assertEqual(r.counts("common").expired, 1)
        plan, tape = fixture("AGREE2", tail=((HOUR, FIRST, 10), (HOUR + 2101, FIRST, 10)))
        session, = plan.sessions
        plan = replace(plan, sessions=(replace(session, end_ms=OPEN),
                                       replace(session, start_ms=OPEN + HOUR,
                                               day=session.day + timedelta(days=1))))
        tape = tuple(replace(q, seq=i, order=i) for i, q in
                     enumerate((q for q in tape if q.receipt_ms != OPEN), 1))
        r = compare(plan, tape)
        check_frozen(r)
        self.assertEqual(r.pairs[0].decision.reason, "no-next-hour")
        self.assertEqual(r.pairs[0].native.reason, "gap")
        self.assertEqual(r.counts("common").attempts, 0)
        self.assertFalse(any(row.native and row.native.attempt for row in r.rows))

    def test_short_pure_history_is_not_authority_to_fund(self):
        plan, tape = fixture("C02", count=200, duration=1)
        run = Challenger(plan)
        rows = [run.push(event) for event in tape]
        opening = next(r for r in rows if r.opening)
        self.assertEqual((opening.opening.side, opening.native.reason), (1, "warmup"))
        self.assertFalse(any(r.update.entered or r.native and r.native.attempt for r in rows))
        with self.assertRaisesRegex(InputError, "insufficient-hourly-history"):
            run.finish()

    def test_vote_clock_rejects_stale_or_changed_snapshot(self):
        plan, tape = fixture("UNANIMOUS")
        q = tape[0]
        for event in (replace(q, receipt_ms=q.receipt_ms + 2001),
                      replace(q, seq=2, order=2, bid=q.bid - 1)):
            run = Challenger(plan)
            if event.order == 2:
                run.push(q)
            with self.assertRaisesRegex(InputError, "invalid-vote-observation"):
                run.push(event)
            self.assertTrue(run.halted)
