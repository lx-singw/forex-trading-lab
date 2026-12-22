"""S21. CL-C decisions on sealed M5 evidence from one independent H1 impulse."""

from dataclasses import replace
from fractions import Fraction
import unittest

from forex_demo_lab.program23.cameron import Register
from forex_demo_lab.program23.chart import Chart
from forex_demo_lab.program23.cl_leg import gaps, spent
from forex_demo_lab.program23.events import InputError
from forex_demo_lab.program23.pivots import pivot_checks

from .cameron_tapes import BASE, C, E, EIGHTH, HIGH, HOUR, J, K, M5, START, SWEEP, T, fixture


def observe(*, funded=START, cutoff=None, **options):
    """Use raw quotes and actual watermark receipts. Keep the key confirmed at E."""
    panel, tape = fixture(outcome="quiet", **options)
    if cutoff is not None:
        panel = replace(panel, partition=replace(panel.partition, last_entry_ms=cutoff))
    panel = replace(panel, funded_ms=funded)
    chart = Chart(panel.sessions, ("H1", "M5"), known_ms=panel.known_ms)
    register = Register(panel)
    events = []
    for event in tape:
        pub = chart.push(event)
        events.extend(r for r in register.observe(pub) if r.parent.bar.end_ms == E)
    chart.require_complete()
    register.require_complete()
    return tuple(events), register


def decision(**options):
    events, _ = observe(**options)
    result, = (r for r in events if r.terminal)
    return result


class CameronTests(unittest.TestCase):
    def rejected(self, result, reason):
        self.assertTrue(result.terminal)
        self.assertEqual(result.reason, reason)
        self.assertIsNone(result.proposal())

    def test_c02_touch_does_not_spend_j_but_failed_reclaim_does_and_double_sweep_retires(self):
        for short in (False, True):
            # The last pre-t bar trades at J. Only the next bar sweeps it.
            events, _ = observe(short=short, overrides=((T - M5, 1008, 10),))
            arm, sweep, result = events
            self.assertEqual([r.stage for r in events], ["arm", "sweep", "decision"])
            self.assertEqual((sweep.j, sweep.k), (BASE + 1392, BASE + 1290) if short
                             else (BASE + 1008, BASE + 1110))
            self.assertEqual((sweep.reference.center.start_ms, sweep.s.start_ms), (J, T))
            self.assertEqual([p.center.start_ms for p in sweep.pullback], [HIGH, K])
            self.assertEqual(arm.key, result.key)
            self.assertIsNotNone(result.proposal())
            # Close exactly on J. The next M5 also trades through J and
            # reclaims it. That second attempt cannot revive the level.
            events, _ = observe(short=short, overrides=((T + 30000, 1008, 10),))
            failed, = (r for r in events if r.stage == "spent")
            self.assertEqual((failed.reason, failed.j, failed.s.close),
                             ("spent-j", sweep.j, sweep.j))
            self.assertFalse(failed.terminal)
            self.assertFalse(any(r.stage == "sweep" or r.proposal() for r in events))
            both = decision(short=short, overrides=((T + 20000, 1111, 10),))
            self.assertEqual(both.s.start_ms, T)
            self.rejected(both, "double-sweep")

    def test_c03_published_j_before_t_and_no_prior_or_simultaneous_closing_break(self):
        # Lower the older pivot so t can only sweep the newer one. Move
        # the second right neighbor's publication across the start of t.
        edit = ((J, 990, 10), (T - 4 * M5, 1008, 10))
        for offset in (-1, 0, 1):
            events, reg = observe(overrides=edit, proofs=((T - M5, M5 + offset),))
            lows = [p for p in pivot_checks(reg.five, "CL", before_ms=T + M5)
                    if p.kind == "low"]
            self.assertEqual(lows[-1].published_ms, T + offset)
            self.assertEqual(lows[-1].level, BASE + 1008)
            if offset < 0:
                self.assertEqual(events[-1].reference, lows[-1])
                self.assertIsNotNone(events[-1].proposal())
            else:
                self.assertFalse(any(r.s or r.proposal() for r in events))

        # Even the still-unpublished pre-t close can spend the frozen K.
        for stamp, reason in ((T - 1, "broken-k"), (T + 30000, "sweep-break")):
            result = decision(overrides=((stamp, 1111, 10),))
            self.assertEqual(result.k, BASE + 1110)
            self.rejected(result, reason)
        self.assertIsNotNone(decision(overrides=((T - 1, 1110, 10),)).proposal())

    def test_c04_lost_j_extended_wick_and_no_fallback_for_an_absent_or_late_gap(self):
        for close in (1008, 1007):
            self.rejected(decision(overrides=((T + M5 + 30000, close, 10),)), "lost-j")
        # A wick can move U forward. Only the triple from the new origin
        # onwards supplies a fresh gap, with no opposite block requirement.
        extended = (SWEEP[0], (1010, 1020, 999, 1010), *SWEEP[1:])
        valid = decision(candles=extended)
        self.assertEqual(valid.gaps[-1].bars[0].start_ms, T + M5)
        self.assertEqual((valid.u, valid.proposal().anchor), (BASE + 999, BASE + 999))
        self.assertEqual(valid.limit, BASE + 1057)

        # Equality with t's high makes the first gap disappear. Immediately
        # after c a real gap appears, with c as its directional middle bar.
        edits = ((C - M5 + 10000, 1085, 10),)
        for after, later_gap in ((1105, False), (1110, True)):
            events, reg = observe(overrides=edits + ((C, after, 10),))
            item = events[-1]
            self.assertEqual(item.c.end_ms, C)
            self.assertEqual(item.gaps, ())
            self.rejected(item, "missing-gap")
            proof = tuple(b for b in reg.five if T + M5 <= b.start_ms <= C)
            self.assertEqual(bool(gaps(proof, "buy")), later_gap)
            self.assertFalse(any(r.proposal() for r in events))

    def test_only_a_newly_confirmed_j_can_replace_a_spent_level(self):
        turns = ((1080, 1085, 1000, 1007), (1010, 1085, 1005, 1020),
                 (1020, 1085, 1020, 1040), (1040, 1085, 1030, 1080),
                 (1080, 1085, 999, 1010), *SWEEP[1:])
        (arm, failed, sweep, result), _ = observe(candles=turns)
        self.assertEqual((failed.j, failed.reason), (BASE + 1008, "spent-j"))
        self.assertEqual(sweep.reference.center, failed.s)
        self.assertLess(sweep.reference.published_ms, sweep.s.start_ms)
        self.assertEqual((sweep.j, sweep.s.start_ms), (BASE + 1000, T + 4 * M5))
        self.assertEqual(result.proposal().origin, arm.number)
        self.assertEqual(result.proposal().anchor, BASE + 999)

    def test_last_occurrence_of_u_decides_which_triples_are_eligible(self):
        # S06 retains the first low key. CL deliberately selects the last
        # tied observation and excludes any earlier bar from its gap window.
        for extra, expected in ((T + 10001, True), (T + M5 + 10001, False)):
            item = decision(overrides=((extra, 1000, 10),))
            self.assertEqual(item.u_quote.source_ms, extra)
            self.assertNotEqual(item.s.low_key, item.u_quote.key)
            self.assertEqual(bool(item.proposal()), expected)
            if not expected:
                self.assertFalse(item.gaps)
                self.rejected(item, "missing-gap")

    def test_newest_gap_spent_by_one_touch_cannot_fall_back_to_older_fresh_gap(self):
        candles = (SWEEP[0], (1010, 1098, 1005, 1095), (1095, 1105, 1092, 1100),
                   (1100, 1109, 1099, 1108), (1108, 1160, 1099, 1140))
        events, reg = observe(candles=candles)
        result = events[-1]
        old, latest = result.gaps
        self.assertEqual((old.low, old.high), (BASE + 1085, BASE + 1092))
        self.assertEqual((latest.low, latest.high), (BASE + 1098, BASE + 1099))
        leg = tuple(b for b in reg.five if T <= b.start_ms <= result.c.start_ms)
        self.assertFalse(spent(old, leg))
        self.assertTrue(spent(latest, leg))
        self.rejected(result, "spent-gap")
        intact = decision(candles=candles, overrides=((T + 4 * M5 + 10000, 1100, 10),))
        self.assertEqual(intact.gaps, result.gaps)
        self.assertEqual(intact.limit, BASE + 1098)

    def test_one_tick_gap_rounds_to_deeper_edge_on_each_side(self):
        for short in (False, True):
            item = decision(short=short, overrides=((C - M5 + 10000, 1086, 10),))
            gap, = item.gaps
            self.assertEqual(gap.high - gap.low, 1)
            self.assertEqual(item.raw, Fraction(gap.low + gap.high, 2))
            self.assertEqual(item.limit, gap.high if short else gap.low)
            self.assertEqual(item.proposal().limit, BASE + (1315 if short else 1085))

    def test_eighth_close_uses_frozen_k_despite_newer_high_then_wick_and_equality(self):
        events, reg = observe(candles=EIGHTH)
        result = events[-1]
        high = [p for p in pivot_checks(reg.five, "CL", before_ms=T + 6 * M5)
                if p.kind == "high"][-1]
        self.assertEqual(high.level, BASE + 1098)
        self.assertEqual((result.k, result.c.start_ms), (BASE + 1110, T + 8 * M5))
        self.assertEqual(result.proposal().watch_ms, result.c.end_ms)
        self.assertEqual(result.deadline_ms, result.c.end_ms + 4 * M5)
        late = decision(candles=(*EIGHTH[:-1], *EIGHTH[-2:]))
        self.rejected(late, "turn-expired")
        # A first closing break in bar one consumes the turn even though
        # two bars alone cannot form a gap.
        early = decision(overrides=((T + M5 + 30000, 1111, 10),))
        self.assertEqual(early.c.start_ms, T + M5)
        self.rejected(early, "missing-gap")

    def test_late_confirmation_cannot_replace_older_k_or_fix_a_bad_pullback(self):
        events, reg = observe(overrides=((T - 3 * M5, 1097, 10),))
        result = events[-1]
        latest = [p for p in pivot_checks(reg.five, "CL", before_ms=T + M5)
                  if p.kind == "high"][-1]
        self.assertGreater(latest.published_ms, T)
        self.assertEqual(latest.level, BASE + 1097)
        self.assertEqual(result.k, BASE + 1110)
        self.assertEqual(result.c.end_ms, C)
        self.assertIsNotNone(result.proposal())
        self.rejected(decision(overrides=((K, 1190, 10),)), "no-pullback")

    def test_no_h1_gap_required_and_a_touch_in_the_proof_delay_spends_t(self):
        events, reg = observe(overrides=((E + 1, 1449, 10),))
        parent = events[0].parent
        p, t = parent.context.points[-2:]
        leg = tuple(b for b in reg.hours if p.center.slot <= b.slot <= t.center.slot)
        self.assertEqual((parent.p, parent.target), (BASE + 850, BASE + 1450))
        self.assertEqual(gaps(leg, "buy"), ())
        self.assertEqual(parent.bar.published_ms, E + 100)
        self.assertIsNotNone(events[-1].proposal())
        self.rejected(decision(overrides=((E + 1, 1450, 10),)), "target-spent")
        idle = decision(candles=(), overrides=((J, 1080, 10), (K, 1080, 10)))
        self.assertEqual(idle.deadline_ms, E + 8 * HOUR)
        self.rejected(idle, "deadline")

    def test_h1_veto_first_on_joint_publication_and_no_clock_extension(self):
        # Defer the proof of c (09:55) to the 10:00 watermark. A closing
        # break of P in that last M5 cancels the parent before processing c.
        candles = (*EIGHTH, (1140, 1150, 849, 849))
        immediate = decision(candles=candles)
        self.assertIsNotNone(immediate.proposal())
        delayed = decision(candles=candles, proofs=((T + 8 * M5, 2 * M5 - 1),))
        self.assertEqual(immediate.key, delayed.key)
        self.rejected(delayed, "lost-context")
        self.rejected(decision(delay=4 * M5), "late-publication")
        self.rejected(decision(cutoff=C + 100), "deadline")
        self.assertEqual(decision(cutoff=C + 101).proposal().expires_ms, C + 101)

    def test_201_completed_hours_and_child_history_must_precede_funding(self):
        # The quote at funding precedes the current hour's delayed proof.
        marks = ((START - 12 * HOUR, 100), (START - 11 * HOUR, 100))
        with self.assertRaisesRegex(InputError, "insufficient-cl-history"):
            observe(funded=START - 11 * HOUR, proofs=marks)
        events, reg = observe(funded=START - 10 * HOUR, proofs=marks)
        self.assertEqual(sum(b.published_ms < START - 10 * HOUR for b in reg.hours), 201)
        self.assertIsNotNone(events[-1].proposal())
