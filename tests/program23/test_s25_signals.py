"""S25. Exact H1 feature bounds, inherited raw signals and vote arbitration."""

from dataclasses import replace
from fractions import Fraction as F
from itertools import product
import unittest

from forex_demo_lab.program23.bars import Bar
from forex_demo_lab.program23.challengers import MEMBERS, POLICIES, VOTES, arbitrate, read
from forex_demo_lab.program23.events import InputError
from forex_demo_lab.program23.hourly import HOUR, cross


MID = 111000


def bars(closes, side=1, width=0):
    """Mirror signed offsets as bid bars. A zero-width hour can gap from its predecessor."""
    history = []
    for i, value in enumerate(closes):
        price = MID + side * value
        end = (i + 1) * HOUR
        history.append(Bar(symbol="EURUSD", frame="H1", slot=i, order=i + 1,
                           start_ms=end - HOUR, end_ms=end, published_ms=end,
                           open=price, high=price + width, low=price - width, close=price))
    return tuple(history)


# Prior population has three lows and seventeen highs. The next has four
# lows and sixteen highs. Signs reverse with reflection about MID.
REENTRY = (1, 0, 1, 0, *([1] * 15), 0, 0)
TREND = (0, 0, -13, *([0] * 18), 14)


class SignalTests(unittest.TestCase):
    def test_pure_history_minima_and_hourly_account_warmup_are_distinct(self):
        self.assertEqual(POLICIES, tuple(f"C0{i}" for i in range(1, 9)) + ("UNANIMOUS", "AGREE2"))
        self.assertEqual(MEMBERS, ("C00", "C05", "C06"))
        history = bars([0] * 200 + [10])
        for policy in ("C00", *POLICIES):
            minimum = {"C00": 51, "C02": 22, "C03": 21, "C04": 22}.get(policy, 201)
            early = read(history[1 - minimum:], policy)
            self.assertEqual((early.side, early.reason, early.distance), (0, "warmup", 0))
            ready = read(history[-minimum:], policy)
            self.assertEqual((ready.count, ready.end_ms, ready.origin), (minimum, 201 * HOUR, 201))
            self.assertNotEqual(ready.reason, "warmup")
        self.assertEqual(read(history[-22:], "C02").side, 1)
        self.assertEqual(read(history[-22:], "C05").reason, "warmup")

    def test_c01_prior_equality_allows_both_crosses_and_current_equality_abstains(self):
        for side in (1, -1):
            entry = read(bars([0] * 200 + [1], side), "C01")
            self.assertEqual((entry.previous, entry.current), (0, F(3 * side, 200)))
            self.assertEqual((entry.side, entry.reason), (side, "sma_cross"))
            tie = read(bars([1] + [0] * 200, side, 1), "C01")
            self.assertEqual((tie.previous, tie.current), (F(-side, 200), 0))
            self.assertEqual((tie.side, tie.reason, tie.distance), (0, "no_cross", 4))
            self.assertEqual(dict(tie.features), {"fast": 50, "slow": 200})

    def test_c02_uses_the_old_and_new_windows_and_excludes_each_signal(self):
        for side in (1, -1):
            for old, new, expected in ((10, 11, side), (10, 10, 0), (11, 12, 0), (9, 10, side)):
                history = bars([10] + [0] * 19 + [old, new], side)
                last = replace(history[-1], high=MID + 80, low=MID - 80)
                trace = read((*history[:-1], last), "C02")
                edge = "channel_high" if side > 0 else "channel_low"
                self.assertEqual(dict(trace.features)["previous_" + edge], MID + 10 * side)
                self.assertEqual(dict(trace.features)[edge], MID + old * side)
                self.assertEqual(trace.side, expected)

    def test_c03_population_reentry_exact_threshold_and_preceding_equality(self):
        for side in (1, -1):
            exact = read(bars(REENTRY, side), "C03")
            self.assertEqual((exact.side, exact.reason), (side, "range_reentry"))
            self.assertEqual(dict(exact.features),
                             {"previous_z_signed_square": F(-17 * side, 3),
                              "current_z_signed_square": -4 * side})
            outside = read(bars((*REENTRY[:-1], -1), side), "C03")
            self.assertLess(dict(outside.features)["current_z_signed_square"] * side, -4)
            self.assertEqual(outside.side, 0)
            prior_tie = read(bars((*REENTRY[1:], 1), side), "C03")
            self.assertEqual(dict(prior_tie.features)["previous_z_signed_square"], -4 * side)
            self.assertEqual(prior_tie.reason, "no_reentry")

    def test_flat_price_path_zero_deviation_and_zero_atr_have_distinct_reasons(self):
        for closes in ([1] + [0] * 20, [0] * 20 + [1]):
            one_flat = read(bars(closes, width=1), "C03")
            self.assertEqual((one_flat.reason, one_flat.side), ("zero_price_deviation", 0))
        self.assertEqual(read(bars([0] * 22, width=1), "C04").reason, "zero_price_path")
        for policy, reason in (("C02", "zero_or_invalid_atr"), ("C03", "zero_or_invalid_atr"),
                               ("C04", "zero_or_invalid_atr"), ("C05", "trend_only_abstain:zero_or_invalid_atr"),
                               ("C06", "no_breakout")):
            zero = read(bars([0] * 201), policy)
            self.assertEqual((zero.reason, zero.side, zero.distance), (reason, 0, 0))

    def test_sma_cross_from_dropped_price_with_zero_atr_cannot_supply_a_vote(self):
        for side in (1, -1):
            for policy, slow in (("C00", 50), ("C01", 200)):
                history = bars([0] * (200 - slow) + [1, -1] + [0] * (slow - 1), side)
                trace = read(history, policy)
                self.assertEqual((trace.side, trace.distance), (side, 0))
                if policy == "C00":
                    for rule in VOTES:
                        with self.assertRaises(InputError):
                            read(history, rule)

    def test_c04_inclusive_efficiency_boundaries_and_neutral_interval(self):
        for side in (1, -1):
            for values, ratio, mode, outcome in (
                    (TREND, F(7, 20), "trend", side),
                    ((*TREND[:-1], 13), F(1, 3), "neutral", 0),
                    ((0, *REENTRY), F(1, 5), "range", side),
                    ((0, 2, *REENTRY[1:]), F(1, 3), "neutral", 0)):
                trace = read(bars(values, side), "C04")
                self.assertEqual(trace.side, outcome)
                self.assertEqual(dict(trace.features)["efficiency_ratio"], ratio)
                self.assertEqual(dict(trace.features)["selected_mode"], mode)
                if mode == "neutral":
                    self.assertEqual(trace.reason, "selector_neutral")

    def test_c05_trend_only_retains_the_c04_evidence_on_abstention(self):
        for side in (1, -1):
            for sample, active in ((TREND, True), (REENTRY, False)):
                history = bars([0] * (201 - len(sample)) + list(sample), side)
                selector, filtered = (read(history, p) for p in ("C04", "C05"))
                self.assertEqual(selector.side, side)
                self.assertEqual(filtered.features, selector.features)
                self.assertEqual(filtered.distance, selector.distance)
                self.assertEqual(filtered.side, side if active else 0)
                prefix = "trend_only:" if active else "trend_only_abstain:"
                self.assertEqual(filtered.reason, prefix + selector.reason)

    def test_c06_direction_includes_signal_bar_and_tie_vetoes(self):
        for side in (1, -1):
            for last in (49, 50, 51):
                history = bars([0] + [1] * 150 + [0] * 49 + [last], side)
                trace = read(history, "C06")
                evidence = dict(trace.features)
                self.assertEqual(read(history, "C02").side, side)
                self.assertEqual(evidence["sma50"], MID + F(side * last, 50))
                self.assertEqual(evidence["sma200"], MID + F(side * (150 + last), 200))
                self.assertEqual(evidence["slow_direction"], side * (last - 50))
                self.assertEqual(trace.side, side if last > 50 else 0)
                self.assertEqual(trace.reason, "confirmed_breakout" if last > 50
                                 else "slow_direction_disagreement")

    def test_c07_c08_preserve_every_parent_reading_and_abstention(self):
        for side in (1, -1):
            history = bars([0] * 200 + [2, 5, 0, -9, 3] + list(REENTRY) + list(TREND), side)
            for end in range(200, len(history) + 1):
                prefix = history[:end]
                for parent, child in (("C05", "C07"), ("C06", "C08")):
                    self.assertEqual(read(prefix, child), replace(read(prefix, parent), policy=child))

    def test_all_twenty_seven_vote_combinations_choose_widest_support_once(self):
        members = read(bars([0] * 200 + [1]), "AGREE2").members
        for rule, required in (("UNANIMOUS", 3), ("AGREE2", 2)):
            for sides in product((-1, 0, 1), repeat=3):
                votes = tuple(replace(m, side=side, ranges=(n,) * 14)
                              for n, (m, side) in enumerate(zip(members, sides), 1))
                result = arbitrate(rule, votes)
                conflict = -1 in sides and 1 in sides
                accepted = abs(sum(sides)) >= required and not conflict
                expected = tuple(m.policy for m in votes if accepted and m.side)
                self.assertEqual(result.supporters, expected)
                self.assertEqual(result.side, (1 if sum(sides) > 0 else -1) if accepted else 0)
                widest = max((m.distance for m in votes if m.policy in expected), default=0)
                self.assertEqual(result.distance, widest)
                if not accepted:
                    self.assertEqual(result.reason, "conflicting_votes" if conflict else "insufficient_agreement")

    def test_both_votes_on_identical_bid_history_including_real_opposition(self):
        for side in (1, -1):
            for sample, baseline in (([0] * 200 + [2], side),
                                     ([0] * 180 + [2] * 20 + [3], 0),
                                     ([0] * 151 + [103] * 28 + [116] + [100] * 20 + [101], -side)):
                history = bars(sample, side)
                for rule in VOTES:
                    trace = read(history, rule)
                    self.assertEqual(tuple(m.side for m in trace.members), (baseline, side, side))
                    self.assertEqual(trace.members, tuple(read(history, name) for name in MEMBERS))
                    c00 = trace.members[0]
                    baseline_reading = cross(history)
                    self.assertEqual((c00.previous, c00.current),
                                     (baseline_reading.previous, baseline_reading.current))
                    self.assertEqual(trace.side, side if baseline == side or not baseline and rule == "AGREE2"
                                     else 0)

    def test_gap_true_ranges_are_summed_before_rounding(self):
        history = bars([0] * 186 + [26] + [0] * 13 + [1], width=25)
        reading = read(history, "C01")
        self.assertEqual(reading.ranges, (51,) + (50,) * 13)
        self.assertEqual((reading.distance, reading.grid), (F(701, 7), 101))
        self.assertEqual(read(bars([0] * 201, width=25), "C01").grid, 100)

    def test_invalid_votes_and_history_are_rejected(self):
        history = bars([0] * 200 + [5])
        a, b, c = read(history, "AGREE2").members
        for votes in ((a, c), (a, a, c), (a, b, replace(c, end_ms=c.end_ms - 1)),
                      (a, b, replace(c, ranges=(0,) * 14)), (replace(a, side=True), b, c),
                      (a, replace(b, reason=None), c), (a, b, replace(c, features=(("key", 1.0),)))):
            with self.assertRaises(InputError):
                arbitrate("AGREE2", votes)
        for malformed in (history[::-1], list(history), (*history, history[-1]),
                          (*history[:-1], replace(history[-1], frame="M15"))):
            with self.assertRaises(InputError):
                read(malformed, "C03")
        with self.assertRaises(InputError):
            read(history, "AGREE")
