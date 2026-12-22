"""S26. Compatibility counterexamples across the incumbent and wider definitions."""

from collections import Counter
from copy import deepcopy
from dataclasses import replace
from datetime import date
from fractions import Fraction as F
from types import SimpleNamespace as NS
import unittest

from forex_demo_lab.program23.chart import Chart
from forex_demo_lab.program23.civil import Session, sessions
from forex_demo_lab.program23.events import InputError, Quote, Watermark
from forex_demo_lab.program23.grids import build_grids
from forex_demo_lab.program23.hourly import HOUR
from forex_demo_lab.program23.prices import policy_spec
from forex_demo_lab.program23.runs import RunMode, manifest, replay
from forex_demo_lab.program23.sequence import MAX_EVENTS
from forex_demo_lab.program23.sizing import costs, size

from .conditional_reference import config, definitions, source

DAILY = ("T12_D", "MR20_D", "MIX50_D")
WAVES = ("EWPB_D124", "EW_FULL_V1")
LINES = ("TRL_BRK3_E1", "TRL_FXR_M", "TRL_BRK2_E1", "TRL_BNC_E1", "TRL_BRK3_E1_D1")
ALL = DAILY + WAVES + LINES


class BoundaryTests(unittest.TestCase):
    def test_prior_declarations_overlap_without_new_allocations(self):
        original = config("research-candidates-117")["trial_budget"]
        self.assertEqual((tuple(original["candidate_ids"]), original["planned_cells"],
                          original["executed_cells"]), ((*DAILY, "CASH"), 16, 0))
        daily = definitions("daily_features_118", ("CANDIDATES",))
        prior = definitions("elliott_waves_124", ("CANDIDATE",))
        controls = definitions("elliott_comparison_126", ("MODELS",),
                               daily=NS(CANDIDATES=daily["CANDIDATES"]),
                               waves=NS(CANDIDATE=prior["CANDIDATE"]))["MODELS"]
        self.assertEqual(controls, (WAVES[0], *DAILY, "CASH"))
        self.assertEqual(config("elliott-waves-124")["additional_standalone_market_cells_planned"], 4)
        policy = definitions("elliott_study_145", ("MIN_SESSIONS", "MIN_MONTHS", "CANDIDATES",
                                                   "policy", "TRACKS"))
        full = definitions("elliott_session_comparison_149", ("CANDIDATES",))["CANDIDATES"]
        self.assertEqual(full, policy["CANDIDATES"])
        self.assertEqual(full, (WAVES[1], WAVES[0], "T12_D", "CASH"))
        self.assertEqual(full[1:], definitions("elliott_full/controls", ("CANDIDATES",))["CANDIDATES"])
        self.assertEqual(policy["policy"]()["cells_per_track"], len(full) * 4)
        self.assertFalse(policy["policy"]()["market_runner_available"])
        line = definitions("trendline/data", ("CANDIDATES",))["CANDIDATES"]
        plan = definitions("trendline/study", ("policy",), legacy=NS(policy=policy["policy"]),
                           data=NS(CANDIDATES=line), deepcopy=deepcopy)["policy"]()
        self.assertEqual(line, (*LINES, "T12_D", "CASH"))
        self.assertEqual(plan["cells_per_track"], len(line) * 4)
        self.assertEqual(plan["minimum_complete_prior_bars"], {"D1": 253, "H4": 390, "H1": 253})
        self.assertTrue(plan["geometry_only_cannot_admit_execution"])
        self.assertEqual(plan["paired_exit_analysis_budget"], 1)
        self.assertEqual(set(controls + full + line), {"CASH", *ALL})

    def test_session_shift_and_partial_h4_are_not_utc_days(self):
        for monday, hour in ((date(2001, 1, 8), 22), (date(2001, 7, 9), 21)):
            week = sessions(monday)
            self.assertEqual(week[0].start_ms % (24 * HOUR), hour * HOUR)
            grid, _ = build_grids(week, ("D1", "H4", "H1"), week[0].start_ms - 1, ())
            self.assertEqual(Counter(b.frame for b in grid if not b.exclusion),
                             {"D1": 5, "H4": 29, "H1": 120})
            self.assertEqual([(b.frame, b.exclusion) for b in grid if b.exclusion],
                             [("H4", "partial")] * 2)
            # A venue anchored every four hours from the open instead has 30.
            self.assertEqual(sum((s.end_ms - s.start_ms) // (4 * HOUR) for s in week), 30)
            self.assertTrue(all(b.end_ms % (24 * HOUR) for b in grid if b.frame == "D1"))

    def test_lookback_and_fixture_capacity_are_separate_limits(self):
        first = date(2000, 1, 3)
        regular = sessions(first, 120)
        closed = sessions(first, 120, holidays=(first,))
        self.assertEqual((len(regular), len(closed)), (600, 599))
        self.assertGreater(len(closed), 253)
        self.assertLess(len(closed), 600)  # would lose an active 600-session dependency
        # A single uninterrupted H1 stream needs a price in each open hour.
        self.assertEqual(253 * 24, 6072)
        self.assertLess(MAX_EVENTS, 6072)
        with self.assertRaisesRegex(InputError, "grid-limit"):
            build_grids(regular, ("H1",), regular[0].start_ms - 1, ())
        with self.assertRaisesRegex(InputError, "invalid-calendar"):
            extended = sessions(first, 120 + 3 * 52)
            build_grids(extended, ("D1",), extended[0].start_ms - 1, ())
        daily = definitions("daily_features_118", ("DAY", "MAX_SESSIONS", "MIN_TIME"))
        self.assertEqual(daily["MAX_SESSIONS"], 800)
        self.assertLess(daily["MAX_TIME"] - daily["MIN_TIME"], 5 * 365 * daily["DAY"])
        self.assertEqual(definitions("daily_risk_119", ("MAX_EVENTS",))["MAX_EVENTS"], 256)
        self.assertEqual(definitions("daily_bars_121", ("MAX_MESSAGES",))["MAX_MESSAGES"], 5000)

    def test_bid_and_midpoint_can_reverse_direction_with_identical_bids(self):
        # Three bid snapshots, all executable. Changing the spread alone
        # moves the midpoint high to another time and reverses its trend.
        interval = Session(date(2001, 1, 8), 0, HOUR)
        highs = []
        for widths in ((11, 11, 11), (15, 3, 1)):
            chart = Chart((interval,), ("H1",), known_ms=-1)
            midpoints = []
            for i, (bid, spread) in enumerate(zip((110000, 110003, 110001), widths, strict=True), 1):
                q = Quote(seq=i, order=i, source_ms=i, receipt_ms=i, bid=bid, ask=bid + spread)
                self.assertFalse(chart.push(q).bars)
                midpoints.append(F(q.bid + q.ask, 2))
            bar, = chart.push(Watermark(seq=4, order=4, receipt_ms=HOUR, until_ms=HOUR)).bars
            self.assertEqual((bar.open, bar.high, bar.close), (110000, 110003, 110001))
            highs.append((midpoints.index(max(midpoints)), midpoints[-1] - midpoints[0]))
        self.assertEqual(highs, [(1, 1), (0, -6)])

    def test_deposit_and_adverse_floor_cannot_be_inherited_silently(self):
        profiles = config("research-candidates-117")["cost_profiles"]
        terms = definitions("trendline/risk", ("_terms",), _costs=lambda: profiles,
                            Fraction=F, fills=NS(PIP=F(1, 10000)))["_terms"]
        for profile in ("base", "adverse"):
            native, common = terms(profile), costs(profile)
            self.assertEqual(native["leverage"], 30)
            self.assertEqual(native["commission"], common.commission)
            self.assertEqual(native["slippage"] * 100000, common.slip)
            # Hold the slipped price, distance and spread fixed to isolate
            # the deposit. This arithmetic is deliberately separate from fills.
            price = 150000
            common_size = size(10000, 10000, price, price - 20, profile, spread=12)
            self.assertEqual((common_size.steps, common_size.margin), (66, 9900))
            risk_steps = 2500 // (20 + common.slip + common.commission)
            self.assertEqual(risk_steps, 86 if profile == "base" else 71)
            native_deposit = F(price, native["leverage"]) + native["commission"] / 2
            self.assertLess(native_deposit * risk_steps / 100, 10000)
        self.assertEqual(profiles["adverse"]["spread_floor_pips"], 1.2)
        self.assertEqual((profiles["adverse"]["swap_long_usd_per_lot"],
                          profiles["adverse"]["swap_short_usd_per_lot"]), (-4.5, -2.25))
        self.assertEqual((costs("adverse").long, costs("adverse").short), (6, 3))

    def test_no_wider_execution_or_legacy_input_path(self):
        for name in (*ALL, "TRL_BRK3_DLY", "FXR_M"):
            with self.assertRaisesRegex(InputError, "invalid-execution-policy"):
                policy_spec(name)
        for mode in RunMode:
            if mode is not RunMode.INVENTED:
                with self.assertRaisesRegex(InputError, "disabled-mode"):
                    replay(replace(manifest(), mode=mode))
        for path in ("unregistered", "../unregistered", "docs/trendline/RESULTS-247.md"):
            with self.assertRaisesRegex(ValueError, "unbound-definition"):
                source(path)
