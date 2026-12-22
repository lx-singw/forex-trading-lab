"""S26. Conditional daily compatibility on invented sessions and quotes only."""

from copy import deepcopy
from dataclasses import asdict, dataclass, replace
from datetime import datetime, timezone
from decimal import Decimal, ROUND_FLOOR, localcontext
from fractions import Fraction
import hashlib
from itertools import product
import json
import math
import re
from statistics import fmean, pstdev
from types import SimpleNamespace
import unittest
from zoneinfo import ZoneInfo

from forex_demo_lab.program23.sizing import size

from .conditional_reference import config, definitions, source


def project(module, names, **env):
    selected = definitions(module, tuple(names.split()), **env)
    return SimpleNamespace(**{k: v for k, v in selected.items() if not k.startswith("__")})


daily = project("daily_features_118", """
    DAY MIN_TIME MAX_SESSIONS VERSION CANDIDATES DECLARATION_SHA256 FIXTURE_FIELDS
    CALENDAR_FIELDS SESSION_FIELDS BAR_FIELDS _canonical _digest _fields _integer _number
    _name rule_definitions bar_lineage Session DailyBar Snapshot DailyDecision snapshot
    reentry_side mix_sides decisions""", dataclass=dataclass, asdict=asdict, re=re, math=math,
    hashlib=hashlib, json=json, fmean=fmean, pstdev=pstdev)
model = project("model", "Config", dataclass=dataclass, asdict=asdict, math=math, ZoneInfo=ZoneInfo)
risk = project("daily_risk_119", """
    VERSION MAX_EVENTS EVENT_FIELDS profiles rules _money _margin _request _event _latest""",
    daily=daily, Config=model.Config, asdict=asdict, replace=replace)
fills = project("daily_fills_120", """
    VERSION EVENT_FIELDS D S rules _event validate_fixture _quote _size Replay._record
    Replay._financing Replay._exit Replay._mark Replay._step Replay.step""",
    daily=daily, risk=risk, Decimal=Decimal, ROUND_FLOOR=ROUND_FLOOR, localcontext=localcontext,
    asdict=asdict, deepcopy=deepcopy, datetime=datetime, timezone=timezone)
bars = project("daily_bars_121", """
    VERSION MAX_MESSAGES rules _calendar _message _coverage Replay._finalize Replay._step Replay.step""",
    daily=daily, fills=fills, deepcopy=deepcopy, hashlib=hashlib, Decimal=Decimal, localcontext=localcontext)
runs = project("daily_runs_122", "VERSION NAMES rules _partitions Coordinator._endpoint", daily=daily)

TREND, REENTRY, MIX = "T12_D", "MR20_D", "MIX50_D"
MID = 1.125
UNIT = 1 / 4096  # Exact binary offsets for analytic z-score and true-range examples.


def features(trend=1, reentry=0, *, count=253, suffix=(), window=None, width=1):
    """One closure among the first 253 calendar days. All prices are midpoints."""
    closes = [-trend, -trend] + [0] * (count - 2)
    closes[-2] = -reentry
    if window:
        closes[-len(window):] = window
    closes.extend(suffix)
    calendar = dict(kind="invented_calendar", calendar_id="s26", available_msc=daily.MIN_TIME,
                    sessions=[])
    rows = []
    for i in range(len(closes) + 2):
        start = daily.MIN_TIME + i * daily.DAY
        end = start + daily.DAY
        session = dict(session_id=i, start_msc=start, end_msc=end,
                       status="closure" if i == 20 else "trading")
        calendar["sessions"].append(session)
        if i == 20 or len(rows) == len(closes):
            continue
        p = MID + UNIT * closes[len(rows)]
        row = dict(session_id=i, start_msc=start, end_msc=end, observation_msc=end - 1,
                   available_msc=end + 2000, open=p, high=p + UNIT * width, low=p - UNIT * width,
                   close=p)
        row["lineage_sha256"] = daily.bar_lineage("probe", "s26", session, row)
        rows.append(row)
    return dict(format=daily.VERSION, kind="invented_daily_fixture", case="probe", symbol="EURUSD",
                clock="invented_utc_milliseconds", calendar=calendar, bars=rows,
                target_session_id=count, decision_msc=rows[count-1]["available_msc"])


def methods(obj, *names):
    """Bind only the chosen in-memory transitions, without legacy file APIs."""
    return type("Probe", (), {name: getattr(obj, name) for name in names})()


class DailyTests(unittest.TestCase):
    def test_declared_rules_and_native_costs_are_bound(self):
        declaration = config("research-candidates-117")
        raw = source("config/research-candidates-117.json").encode()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), daily.DECLARATION_SHA256)
        self.assertEqual(declaration["bar_kind"], "completed_qualified_venue_daily_session_midpoint")
        self.assertEqual(declaration["common_warmup_completed_sessions"], 253)
        self.assertEqual(daily.CANDIDATES, (TREND, REENTRY, MIX, "CASH"))
        self.assertEqual(tuple(c["id"] for c in declaration["candidates"]), daily.CANDIDATES)
        self.assertEqual(declaration["candidates"][2]["weights"], [0.5, 0.5])
        self.assertEqual(declaration["entry_and_risk"]["max_entry_opportunities_per_completed_session"], 1)
        for profile, terms in risk.profiles().items():
            c = terms["config"]
            base = declaration["cost_profiles"]
            self.assertEqual(c["leverage"], base["common"]["hypothetical_leverage"])
            self.assertEqual((c["leverage"], c["reward_risk"], c["risk_fraction"]), (30, 2, .0025))
            self.assertEqual(base[profile], dict(commission_usd_per_lot_round_turn=c["commission_per_lot_round_turn"],
                slippage_pips_per_fill=c["slippage_pips"], swap_long_usd_per_lot=c["swap_long_per_lot"],
                swap_short_usd_per_lot=c["swap_short_per_lot"], spread_floor_pips=terms["spread_floor_pips"]))
        self.assertEqual((daily.MAX_SESSIONS, bars.MAX_MESSAGES, risk.MAX_EVENTS), (800, 5000, 256))
        self.assertEqual(runs.rules()["market_assessment"], "unavailable_invented_unqualified")
        self.assertEqual(runs.rules()["active_closed_trades_minimum"], 50)
        self.assertEqual(runs.rules()["monthly_marks_minimum"], 24)
        self.assertFalse(bars.rules()["coverage_certifies_market_feed"])

    def test_first_253_trading_sessions_and_suffix_isolation(self):
        early = daily.decisions(features(1, 1, count=252))
        for name in (TREND, REENTRY, MIX):
            self.assertEqual((early[name].reason, early[name].side), ("warmup", 0))
        result = daily.decisions(features(1, 1))
        self.assertEqual(result, daily.decisions(features(1, 1, suffix=(-60, 31))))
        self.assertEqual(len(result[MIX].used_bar_hashes), 253)
        self.assertEqual(result[MIX].target_session_id, 253)
        self.assertEqual(result[MIX].side, 1)

    def test_unavailable_session_lineage_and_unsupported_calendar(self):
        good = features()
        with self.assertRaisesRegex(ValueError, "session_unavailable"):
            daily.decisions(dict(good, decision_msc=good["decision_msc"] - 1))
        with self.assertRaisesRegex(ValueError, "missing_required_session"):
            daily.decisions(dict(good, bars=good["bars"][1:]))
        with self.assertRaisesRegex(ValueError, "target_is_closure"):
            daily.decisions(dict(good, target_session_id=20))
        with self.assertRaisesRegex(ValueError, "bar_lineage_mismatch"):
            daily.decisions(dict(good, bars=[*good["bars"][:-1], dict(good["bars"][-1], close=MID + UNIT)]))
        for shift, shorten in ((3600000, 0), (0, 3600000)):
            first, second = good["calendar"]["sessions"][:2]
            altered = dict(second, start_msc=second["start_msc"] + shift,
                           end_msc=second["end_msc"] + shift - shorten)
            with self.assertRaisesRegex(ValueError, "invented_day_boundary"):
                bars._calendar(dict(good["calendar"], sessions=[first, altered]))

    def test_twelve_month_direction_reentry_and_all_nine_mixture_states(self):
        for trend, reentry in product((-1, 0, 1), repeat=2):
            result = daily.decisions(features(trend, reentry))
            a, b, c = result[TREND], result[REENTRY], result[MIX]
            self.assertEqual((a.side, b.side), (trend, reentry))
            self.assertAlmostEqual(a.trend_return, trend * UNIT / (MID - trend * UNIT))
            if reentry:
                self.assertAlmostEqual(b.previous_z, -reentry * math.sqrt(19))
                self.assertAlmostEqual(b.current_z, reentry / math.sqrt(19))
            else:
                self.assertEqual(b.reason, "zero_price_deviation")
            score = Fraction(trend + reentry, 2)
            self.assertEqual((c.score, c.risk_multiplier), (score, abs(score)))
            self.assertEqual(c.side, (score > 0) - (score < 0))
            self.assertEqual(c.reason == "opposing_components", bool(trend and trend == -reentry))
            self.assertEqual(c.stop_distance, 4 * UNIT)

    def test_reentry_inside_boundary_and_prior_tie_with_gap_in_true_range(self):
        for side in (-1, 1):
            low = -5 * side
            window = [0, low, 0, low] + [0] * 15 + [low, low]
            b = daily.decisions(features(window=window))[REENTRY]
            self.assertAlmostEqual(b.previous_z, -side * math.sqrt(17 / 3))
            self.assertEqual((b.current_z, b.side), (-2 * side, side))
            # Thirteen two-unit ranges plus one six-unit prior-close gap.
            self.assertAlmostEqual(b.stop_distance, 2 * (13 * 2 + 6) * UNIT / 14)
            shifted = daily.decisions(features(window=window[1:] + [0]))[REENTRY]
            self.assertEqual((shifted.previous_z, shifted.side), (-2 * side, 0))
        zero = daily.decisions(features(width=0))
        for name in (TREND, REENTRY, MIX):
            self.assertEqual((zero[name].reason, zero[name].risk_multiplier), ("zero_true_range", 0))

    def test_qualified_looking_midpoints_still_need_finalization_and_coverage(self):
        example = features()
        start = daily.MIN_TIME
        end = start + daily.DAY
        for edge in (60000, 60001):
            run = methods(bars, "step", "_step", "_finalize")
            quotes = []
            for i, at in enumerate((start + edge, start + daily.DAY // 3, end - daily.DAY // 3, end - 1)):
                quotes.append(dict(sequence=i, kind="quote", source_msc=at, receipt_msc=at,
                                   bid=1.125, ask=1.12501))
            quotes.extend(dict(sequence=i, kind="advance", receipt_msc=end + lag)
                          for i, lag in ((4, 1999), (5, 2100)))
            run._fixture = dict(case="probe", calendar=example["calendar"], messages=quotes)
            run._state = dict(cursor=0, next_session=0, pending={}, last_quote=None, last_event=None,
                              bars=[], publications=[], outcomes=[], prefix_sha256="0" * 64)
            for q in quotes[:-1]:
                run.step(q)
            self.assertFalse(run._state["publications"])
            run.step(quotes[-1])
            published, = run._state["publications"]
            self.assertEqual(published["published_msc"], end + 2100)
            if edge == 60000:
                bar, = run._state["bars"]
                self.assertEqual((bar["close"], bar["available_msc"]), (1.125005, end + 2100))
            else:
                self.assertEqual((published["status"], run._state["bars"]), ("incomplete", []))

    def test_native_mixture_scaling_and_margin_are_distinct_from_common(self):
        for profile, full, half in (("base", "0.23", "0.11"), ("adverse", "0.22", "0.11")):
            for same, lots in ((1, full), (0, half)):
                decision = daily.decisions(features(1, same))[MIX]
                event = dict(sequence=0, source_msc=decision.available_msc + 1, bid=1.125, ask=1.1251)
                terms = risk.profiles()[profile]
                with localcontext() as context:
                    context.prec = 50
                    actual, reason = fills._size(decision, event, terms, Decimal(10000), Decimal(10000),
                                                 Decimal(9900), "probe", MIX)
                self.assertEqual(reason, "entry_filled")
                self.assertEqual(actual["risk_budget_usd"], "25" if same else "12.5")
                self.assertEqual(actual["lots"], lots)
                price = Decimal(actual["entry"])
                self.assertEqual(price, Decimal("1.12512" if profile == "base" else "1.12517"))
                self.assertEqual(price - Decimal(actual["stop"]), Decimal("0.0009765625"))
                self.assertEqual(Decimal(actual["target"]) - price, Decimal("0.001953125"))
                margin = price * 100000 * Decimal(lots) / 30
                self.assertAlmostEqual(Decimal(actual["margin_usd"]), margin, places=20)
                # Isolated S07 probe on a hypothetical grid. S02 grants no daily translation.
                entry = 112512 if profile == "base" else 112515
                probe = size(10000, 10000, entry, entry - 98, profile, spread=10,
                             weight=Fraction(decision.risk_multiplier))
                self.assertEqual(probe.margin, Fraction(entry * probe.steps, 1000))
                self.assertGreater(probe.margin, 2 * Fraction(margin))

    def test_first_eligible_quote_and_held_on_arrival_consumes_new_session(self):
        data = features(suffix=(0,))
        t = data["decision_msc"]
        events = []
        for offset, bid, ask in ((0, 1.12495, 1.12505), (1, 1.12490, 1.12510),
                                 (2, 1.12495, 1.12505), (3, 1.12495, 1.12505),
                                 (daily.DAY + 1, 1.13, 1.1301), (daily.DAY + 2, 1.13, 1.1301)):
            i = offset // daily.DAY
            events.append(dict(sequence=len(events), source_msc=t + offset, receipt_msc=t + offset,
                               feature_decision_msc=t + i * daily.DAY,
                               target_session_id=253 + i, bid=bid, ask=ask))
        run = methods(fills, "step", "_step", "_mark", "_exit", "_record", "_financing")
        run.profile, run.candidate = "base", TREND
        account = dict(kind="invented_flat_cash", trade_mode=0, currency="USD",
                       available_msc=t, balance_usd=10000)
        run._fixture = fills.validate_fixture(dict(features=data, events=events, initial_account=account,
            format=fills.VERSION, kind="invented_daily_fills_fixture", clock=data["clock"],
            symbol="EURUSD", case="probe"))
        run._state = dict(cursor=0, last_event=None, day=None, day_start_equity="10000",
                          previous_equity="10000", balance_usd="10000", peak_equity_usd="10000",
                          max_drawdown="0", paused=False, held=None, reservation=None, finished=False,
                          session_bindings={}, consumed_sessions=[], ledger=[], outcomes=[])
        for q in events:
            self.assertTrue(run.step(q))
            self.assertFalse(run.step(q))
        state = run._state
        self.assertEqual([r["reason"] for r in state["outcomes"]],
                         ["before_feature", "wide_quote", "entry_filled", "session_consumed",
                          "held_position", "session_consumed"])
        self.assertEqual(state["consumed_sessions"], ["253", "254"])
        self.assertTrue(state["outcomes"][4]["held_at_arrival"])
        self.assertEqual(state["outcomes"][4]["feature_side"], 1)
        self.assertIsNone(state["held"])
        self.assertEqual([r["kind"] for r in state["ledger"]],
                         ["reserve", "entry_fill", "financing", "exit_fill", "release"])
        self.assertEqual(state["ledger"][-2]["price"], state["outcomes"][2]["proposal"]["target"])

    def test_invented_partition_and_endpoint_contract(self):
        stream = features()
        a = stream["decision_msc"]
        b = a + 10000
        parts = [dict(name=name, start_msc=t, end_msc=t + 10000, endpoint_source_msc=t + 5000)
                 for name, t in zip(runs.NAMES, (a, b), strict=True)]
        runs._partitions(parts, stream)
        with self.assertRaisesRegex(ValueError, "partition_overlap"):
            runs._partitions([parts[0], dict(parts[1], start_msc=b-1)], stream)
        last = dict(kind="quote", source_msc=a + 5000, receipt_msc=a + 7000, bid=1.125, ask=1.1251)
        runs._endpoint(dict(stream, messages=[last]), parts[0])
        for quotes in ([last, last], [dict(last, receipt_msc=a + 7001)]):
            with self.assertRaisesRegex(ValueError, "invalid_endpoint_quote"):
                runs._endpoint(dict(stream, messages=quotes), parts[0])
        with self.assertRaisesRegex(ValueError, "missing_declared_endpoint"):
            runs._endpoint(dict(stream, messages=[last]), dict(parts[0], endpoint_source_msc=a + 4999))
        self.assertEqual(runs.rules()["cutoff"], "receipt_strictly_before_end")
        self.assertFalse(runs.rules()["capital_positions_and_pause_carried"])
