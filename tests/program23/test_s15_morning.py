"""ICT morning map, M proof and bid path witnesses from the worked example."""

from dataclasses import replace
from fractions import Fraction
import unittest

from forex_demo_lab.program23 import InputError, Quote
from forex_demo_lab.program23.bars import Bar
from forex_demo_lab.program23.civil import ict_windows
from forex_demo_lab.program23.ict_morning import evaluate, freeze, retracement, strength
from forex_demo_lab.program23.ict_plan import daily, gap

from .test_s12_plan import M5, TUE, VENUE, mirror, reference


WINDOW = ict_windows(TUE)["pivots"]
# Ordered bids, low before high in M. First 21 buckets are flat.
PATHS = ((1400,),) * 21 + (
    (1400, 1340, 1420, 1360), (1360, 1310, 1370, 1320),
    (1320, 1270, 1330, 1280), (1280, 1230, 1300, 1240),
    (1240, 1220, 1290, 1280), (1280, 1235, 1300, 1240),
    (1260, 1250, 1320, 1300), (1300, 1255, 1310, 1260),
    (1260, 1250, 1310, 1300), (1300, 1248, 1305, 1260),
    (1260, 1180, 1300, 1240), (1240, 1210, 1410, 1390),
)


def example(changes=None, *, sell=False, suffix=()):
    ref = reference()
    plan = daily(TUE, VENUE, (), mirror(ref) if sell else ref)
    bars, quotes = [], []
    for i, path in enumerate(PATHS + suffix):
        at = WINDOW.start_ms + i * M5
        group = []
        for price in (changes or {}).get(i, path):
            # Same source time, with distinct admitted exchange sequence numbers.
            n = len(quotes) + i + 1
            bid = 3000 - price if sell else price
            q = Quote(seq=n, order=n, source_ms=at + 2000, receipt_ms=at + 2000,
                      bid=bid, ask=bid + 10)
            group.append(q)
            quotes.append(q)
        lo = min(group, key=lambda q: q.bid)
        hi = max(group, key=lambda q: q.bid)
        bars.append(Bar(symbol="EURUSD", frame="M5", slot=i, start_ms=at, end_ms=at + M5,
                        order=group[-1].order + 1, published_ms=at + M5 + 1000,
                        open=group[0].bid, low=lo.bid, high=hi.bid, close=group[-1].bid,
                        count=len(group), first_key=group[0].key, low_key=lo.key,
                        high_key=hi.key, last_key=group[-1].key))
    return freeze(plan, tuple(bars[:29]), tuple(quotes)), tuple(bars), tuple(quotes)


class MorningTests(unittest.TestCase):
    def test_q05_cutoff_is_strict_for_the_whole_window(self):
        morning, bars, quotes = example({28: (1300, 1230, 1310, 1260)})
        self.assertEqual((morning.j, morning.k, morning.reason), (1220, 1320, ""))
        self.assertEqual(morning.origin.window, bars[24:27])
        self.assertEqual(morning.cross.window, bars[26:29])
        # Even an immediate proof for the apparent new low's right neighbor is late.
        tied = bars[:29] + (replace(bars[29], published_ms=WINDOW.end_ms),)
        self.assertEqual(freeze(morning.plan, tied, quotes), morning)
        self.assertEqual(freeze(morning.plan, bars, quotes), morning)
        for delay, expected in ((-1, ""), (0, "missing-k"), (1, "missing-k")):
            proof = replace(bars[28], published_ms=WINDOW.end_ms + delay)
            self.assertEqual(freeze(morning.plan, bars[:28] + (proof,), quotes).reason, expected)

    def test_q07_unmatched_latest_j_cannot_resurrect_an_older_pair(self):
        morning, bars, quotes = example({26: (1280, 1235, 1320, 1240),
                                        27: (1260, 1230, 1290, 1270)},
                                       suffix=((1390, 1340, 1420, 1400),))
        prior = freeze(morning.plan, bars[:28], quotes)
        self.assertEqual((prior.j, prior.k, prior.reason), (1220, 1320, ""))
        self.assertEqual((morning.j, morning.k, morning.reason), (1230, None, "missing-k"))
        self.assertIsNone(evaluate(morning, bars, quotes))
        # D/E/C retain a daily plan independent of morning eligibility.
        self.assertEqual(morning.plan, daily(TUE, VENUE, (), reference()))
        self.assertEqual(gap(bars).side, morning.plan.side)

    def test_q08_integrity_uses_unpublished_pre_open_quotes(self):
        for path, reason in (((1260, 1219, 1300), "broken-j"),
                             ((1260, 1321, 1300), "broken-k"),
                             ((1260, 1220, 1320, 1300), ""),
                             ((1260, 1220), "outside-map"),
                             ((1260, 1320), "outside-map")):
            for sell in (False, True):
                morning, bars, quotes = example({29: path}, sell=sell)
                self.assertEqual(morning.reason, reason)
                self.assertLess(morning.last.source_ms, WINDOW.end_ms)
                self.assertEqual(freeze(morning.plan, bars, quotes), morning)
        morning, bars, quotes = example({30: (1219, 1321, 1260)})
        self.assertEqual(morning.reason, "")
        # The last two pre-open bids are delivered late. Never promote a pivot.
        _, bars, quotes = example({29: (1260, 1219, 1300)})
        snapshot = freeze(morning.plan, bars[:29], quotes[:-14])
        self.assertEqual(snapshot.reason, "")
        self.assertEqual(evaluate(snapshot, bars, quotes).reason, "broken-j")

    def test_q09_fixed_ten_include_late_predecessor(self):
        morning, bars, quotes = example()
        leg = evaluate(morning, bars, quotes)
        self.assertGreater(bars[-2].published_ms, leg.m.start_ms)
        self.assertEqual(leg.strength.history, bars[22:32])
        self.assertEqual((leg.strength.median, leg.strength.body), (40, 150))
        with self.assertRaisesRegex(InputError, "incomplete-ict-strength"):
            strength(bars[:23] + bars[24:], "buy")

    def test_q10_body_and_close_boundaries(self):
        for sell in (False, True):
            for opening, close, reason in ((1300, 1380, ""), (1301, 1380, "weak-body"),
                                           (1299, 1379, "weak-close")):
                morning, bars, quotes = example({32: (opening, 1290, 1410, close)}, sell=sell)
                leg = evaluate(morning, bars, quotes)
                self.assertEqual((leg.strength.median, leg.reason), (40, reason))
            flat = {i: (PATHS[i][0],) for i in range(22, 28)}
            _, bars, _ = example(flat, sell=sell)
            proof = strength(bars, "sell" if sell else "buy")
            self.assertEqual((proof.median, proof.reason), (0, "zero-median"))

    def test_b02_wick_does_not_consume_but_first_crossing_does(self):
        morning, bars, quotes = example({31: (1260, 1180, 1330, 1320)})
        self.assertIsNone(evaluate(morning, bars[:-1], quotes))
        self.assertEqual(evaluate(morning, bars, quotes).reason, "")
        morning, bars, quotes = example({31: (1321, 1250, 1450, 1440)})
        failed = evaluate(morning, bars[:-1], quotes)
        self.assertEqual(failed.reason, "opened-through")
        self.assertIsNone(failed.midpoint.limit)
        self.assertIsNone(evaluate(morning, bars, quotes))

    def test_b03_retouch_u_inside_m(self):
        for sell in (False, True):
            morning, bars, quotes = example({32: (1240, 1180, 1410, 1390)}, sell=sell)
            leg = evaluate(morning, bars, quotes)
            self.assertEqual((leg.u_bar, leg.reason), (bars[31], "lost-u"))
            self.assertIsNone(leg.ote.limit)
            self.assertIsNone(leg.midpoint.limit)

    def test_b04_directional_rounding_from_fixed_wicks(self):
        for sell, u, v, raw, price in ((False, 1180, 1410, 12674, 1267),
                                        (True, 1820, 1590, 17326, 1733)):
            morning, bars, quotes = example(sell=sell)
            leg = evaluate(morning, bars, quotes)
            self.assertEqual((leg.reason, leg.u, leg.v), ("", u, v))
            self.assertEqual((leg.ote.raw, leg.ote.limit), (Fraction(raw, 10), price))
            self.assertEqual(Fraction(abs(v - price), abs(v - u)), Fraction(143, 230))

    def test_b05_no_clamp_after_rounding(self):
        for side, sign in (("buy", 1), ("sell", -1)):
            for length, reason in ((2, "at-anchor"), (5, "outside-band")):
                price = retracement(100, 100 + sign * length, side)
                self.assertEqual((price.reason, price.limit), (reason, None))
            self.assertEqual(retracement(100, 100 + sign, side, midpoint=True).reason, "at-anchor")
            for length in range(1, 301):
                u, v = 1000, 1000 + sign * length
                price = retracement(u, v, side)
                depth = (62 * length + 99) // 100
                expected = v - sign * depth if 100 * depth <= 79 * length else None
                self.assertEqual(price.limit, expected)
                half = retracement(u, v, side, midpoint=True)
                self.assertEqual(half.limit, None if length == 1 else u + sign * (length // 2))

    def test_b06_first_v_return_spends_without_reset(self):
        for sell in (False, True):
            morning, bars, quotes = example({32: (1240, 1210, 1410, 1267, 1410, 1390)}, sell=sell)
            leg = evaluate(morning, bars, quotes)
            self.assertEqual((leg.v_quote, leg.ote.spent), (quotes[-4], quotes[-3]))
            self.assertEqual((leg.reason, leg.ote.reason, leg.ote.limit), ("", "spent-entry", None))
            self.assertEqual(leg.midpoint.spent, leg.ote.spent)
            with self.assertRaisesRegex(InputError, "incomplete-ict-break"):
                evaluate(morning, bars, quotes[:-3] + quotes[-2:])
            with self.assertRaisesRegex(InputError, "unordered-ict-path"):
                evaluate(morning, bars, quotes[:-4] + (quotes[-3], quotes[-4]) + quotes[-2:])
            with self.assertRaisesRegex(InputError, "unreconciled-ict-break"):
                evaluate(morning, bars, quotes[:-1] + (replace(quotes[-1], bid=quotes[-1].bid - 1),))

    def test_b08_half_same_move_independent_depth_and_spend(self):
        for sell, expected in ((False, 1295), (True, 1705)):
            morning, bars, quotes = example(sell=sell)
            leg = evaluate(morning, bars, quotes)
            self.assertIsNone(leg.midpoint.band)
            self.assertEqual(leg.midpoint.limit, expected)
            morning, bars, quotes = example({32: (1240, 1210, 1411, 1280, 1390)}, sell=sell)
            leg = evaluate(morning, bars, quotes)
            self.assertEqual(leg.midpoint.raw, Fraction(leg.u + leg.v, 2))
            self.assertEqual((leg.midpoint.rounded, leg.midpoint.reason), (expected, "spent-entry"))
            self.assertIsNone(leg.midpoint.limit)
            self.assertIsNotNone(leg.ote.limit)
