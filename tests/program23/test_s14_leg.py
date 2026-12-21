"""ComLucro A and B chart classification on ordered invented M15 bids."""

from dataclasses import replace
from fractions import Fraction as F
import unittest

from forex_demo_lab.program23.bars import Bar
from forex_demo_lab.program23.cl_leg import classify, gaps, spent
from forex_demo_lab.program23.events import InputError, Quote


M15 = 900_000
T = (1080, 1000, 1085, 1065)
PUSH = (1065, 1005, 1105, 1100)
A = (1100, 1095, 1160, 1140)
B = (1100, 1070, 1200, 1140)


def _path(*candles, short=False):
    """Tie stamps within each bar. Sequence and delivery numbers prove the order."""
    tape, bars = [], []
    for slot, values in enumerate(candles):
        start = slot * M15
        quotes = []
        for price in values:
            n = len(tape) + 1
            bid = 2400 - price if short else price
            q = Quote(source_ms=start, receipt_ms=start, order=n, seq=n, bid=bid, ask=bid + 10)
            quotes.append(q)
            tape.append(q)
        low, high = min(q.bid for q in quotes), max(q.bid for q in quotes)
        bars.append(Bar(symbol="EURUSD", frame="M15", slot=slot, start_ms=start, end_ms=start + M15,
                        open=quotes[0].bid, close=quotes[-1].bid, high=high, low=low,
                        order=len(tape) + 1, published_ms=start + M15, count=len(quotes),
                        first_key=quotes[0].key, last_key=quotes[-1].key))
    return tuple(bars), tuple(tape)


def _turn(*candles, short=False):
    return classify(*_path(*candles, short=short), "sell" if short else "buy")


class LegTests(unittest.TestCase):
    def test_a02_gap_rejection_reasons(self):
        doji = (1065, 1040, 1085, 1065)
        overlap = (1080, 1000, 1090, 1065)
        third = (1100, 1095, 1110, 1105)
        scenarios = (
            ("no-block", ((1065, 1000, 1085, 1065), PUSH, A)),
            ("block-overlap", (overlap, doji, PUSH, A)),
            ("no-departure", (T, (1065, 1005, 1105, 1085), A)),
            ("spent-gap", (T, PUSH, third, (1105, 1095, 1160, 1140))),
            # Jump to the far side of the entire block, above U but below
            # its low. The gap itself has no later overlapping candle.
            ("spent-block", (T, (1075, 1040, 1085, 1060), PUSH, third,
                             (1025, 1015, 1030, 1020), (1105, 1100, 1160, 1140))),
        )
        for short in (False, True):
            for reason, bars in scenarios:
                with self.subTest(short=short, reason=reason):
                    leg = _turn(*bars, short=short)
                    self.assertEqual((leg.branch, leg.failures), ("CL-A", (reason,)))
                    self.assertIsNone(leg.limit)
                    self.assertIsNone(leg.band)

    def test_a02_newest_spent_gap_never_falls_back(self):
        leg = _turn(T, PUSH, (1100, 1095, 1120, 1110), (1115, 1115, 1122, 1120),
                    (1120, 1115, 1160, 1140))
        old, new = leg.gaps
        self.assertFalse(spent(old, leg.bars))
        self.assertTrue(spent(new, leg.bars))
        self.assertEqual((leg.branch, leg.reason, leg.limit), ("CL-A", "spent-gap", None))

    def test_a03_latest_opposite_and_third_candle_touch(self):
        doji = (1060, 1050, 1085, 1060)
        for short, edge in ((False, 1079), (True, 1321)):
            valid = _turn(T, (1075, 1050, 1079, 1060), doji, PUSH, A, short=short)
            self.assertEqual((valid.block.slot, valid.limit), (1, edge))
            self.assertEqual(valid.gaps[0].bars[0], valid.bars[2])
            # The valid middle bar can revisit the block. On a strict gap,
            # third-bar contact implies the older block also overlaps the gap.
            touch = _turn(T, (1075, 1050, 1095, 1060), doji, PUSH, A, short=short)
            self.assertEqual(touch.block.slot, 1)
            self.assertEqual(touch.failures, ("block-overlap", "spent-block"))
            self.assertIsNone(touch.limit)
            self.assertEqual(touch.branch, "CL-A")

    def test_b02_single_tick_branch_boundary(self):
        for short, edge in ((False, 1085), (True, 1315)):
            equal = _turn(T, PUSH, (1100, 1085, 1200, 1140), short=short)
            self.assertEqual((equal.branch, equal.gaps, equal.reason), ("CL-B", (), ""))
            one = _turn(T, PUSH, (1100, 1086, 1200, 1140), short=short)
            gap, = one.gaps
            self.assertEqual((gap.high - gap.low, one.branch, one.limit), (1, "CL-A", edge))
            failed = _turn((1080, 1000, 1085, 1080), PUSH, (1100, 1086, 1200, 1140),
                           short=short)
            self.assertEqual((failed.branch, failed.reason), ("CL-A", "no-block"))

    def test_b02_only_directional_gaps_on_final_move(self):
        opposite = _turn(T, (1185, 1170, 1195, 1180), (1180, 1100, 1200, 1120),
                         (1120, 1080, 1150, 1100), (1100, 1090, 1220, 1210))
        self.assertEqual(len(gaps(opposite.bars, "sell")), 1)
        self.assertEqual((opposite.branch, opposite.reason), ("CL-B", ""))
        # The latest equal U occurs after an entire earlier gap.
        bars, tape = _path(T, PUSH, A, (1140, 1000, 1200, 1180))
        self.assertEqual(len(gaps(bars, "buy")), 1)
        leg = classify(bars, tape, "buy")
        self.assertEqual((leg.branch, leg.u_key, leg.length), ("CL-B", tape[-3].key, 1))

    def test_b03_freeze_v_and_gap_at_c(self):
        for short, side, raw, bid, lower, upper in (
                (False, "buy", "1059.6", 1059, "1042.8", "1076.4"),
                (True, "sell", "1340.4", 1341, "1323.6", "1357.2")):
            bars, tape = _path(T, PUSH, B, (1240, 1220, 1260, 1250), short=short)
            self.assertEqual(len(gaps(bars, side)), 1)
            leg = classify(bars[:3], tape, side)
            self.assertEqual(leg, classify(bars[:3], tape[:-4], side))
            self.assertEqual((leg.branch, leg.v, leg.raw, leg.limit), ("CL-B", 1200, F(raw), bid))
            self.assertEqual(leg.band, (F(lower), F(upper)))
            self.assertEqual(leg.watch_ms, bars[2].end_ms)

    def test_b03_v_after_last_u_and_first_rounded_touch(self):
        for short in (False, True):
            earlier = _turn(T, PUSH, (1100, 1200, 1000, 1140), short=short)
            self.assertEqual((earlier.branch, earlier.reason, earlier.v_key),
                             ("CL-B", "v-before-u", None))
            bars, tape = _path(T, PUSH, (1100, 1200, 1000, 1200, 1140), short=short)
            valid = classify(bars, tape, "sell" if short else "buy")
            self.assertEqual((valid.u_key, valid.v_key, valid.reason), (tape[-3].key, tape[-2].key, ""))
            early = _turn(T, PUSH, (1100, 1059, 1200, 1140), short=short)
            self.assertEqual(early.reason, "")
            for touched in (1059, 1058):
                missed = _turn(T, PUSH, (1100, 1200, touched, 1200, 1140), short=short)
                self.assertEqual((missed.reason, missed.limit), ("spent-entry", None))
                self.assertEqual(missed.rounded, early.limit)

    def test_b03_unproven_extreme_order_withheld(self):
        bars, tape = _path(T, PUSH, B)
        with self.assertRaisesRegex(InputError, "incomplete-leg"):
            classify(bars, tape[:-2] + tape[-1:], "buy")
        with self.assertRaisesRegex(InputError, "unordered-leg"):
            classify(bars, tape[:-3] + (tape[-2], tape[-3], tape[-1]), "buy")
        changed = replace(tape[-2], bid=1199)
        with self.assertRaisesRegex(InputError, "unreconciled-leg"):
            classify(bars, tape[:-2] + (changed, tape[-1]), "buy")

    def test_b04_short_legs_zero_and_band(self):
        for short in (False, True):
            for n, bars in ((1, (T, (1100, 1000, 1200, 1140))), (2, (T, B))):
                leg = _turn(*bars, short=short)
                self.assertEqual((leg.length, leg.short_leg, leg.branch, leg.reason),
                                 (n, True, "CL-B", ""))
            self.assertFalse(_turn(T, PUSH, B, short=short).short_leg)
            zero = _turn((1000,), short=short)
            self.assertEqual(zero.reason, "zero-distance")
            outside = _turn((1000, 1006, 1005), short=short)
            self.assertEqual(outside.failures, ("outside-band",))
            self.assertEqual(outside.rounded, 1399 if short else 1001)
            self.assertIsNone(outside.limit)
            at = _turn((1000, 1001), short=short)
            self.assertIn("at-origin", at.failures)
            self.assertIsNone(at.limit)
