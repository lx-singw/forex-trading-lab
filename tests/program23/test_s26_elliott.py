"""S26. Isolated Elliott compatibility probes on invented prefixes only.

EW124 receives artificial daily midpoint observations. EW_FULL_V1 receives
invented count summaries at its policy boundary, not a reconstructed parser.
No legacy fixture runner, raw archive, mutable checkout or broker is used.
"""

from bisect import bisect_right
from copy import copy, deepcopy
from dataclasses import asdict, dataclass, replace
from datetime import datetime, timezone
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR, localcontext
from functools import wraps
import hashlib
import json
import re
from types import MappingProxyType, SimpleNamespace as NS
import unittest

from .conditional_reference import config, definitions


def project(module, *names, **env):
    raw = definitions(module, names, **env)
    return NS(**{k.split(".")[-1]: raw[k] for k in names})


daily = project("daily_features_118", "DAY", "MIN_TIME", "MAX_TIME", "MAX_SESSIONS", "CALENDAR_FIELDS",
                "SESSION_FIELDS", "_canonical", "_digest", "_fields", "_integer", "_name",
                "Session", dataclass=dataclass, json=json, hashlib=hashlib, re=re)
fills = project("daily_fills_120", "D", "S", "_quote", Decimal=Decimal)
wave = project("elliott_waves_124", "CANDIDATE", "D", "Replay._context", "Replay._pivot",
               "Replay._form", "Replay._apply", daily=daily, Decimal=Decimal, deepcopy=deepcopy)
sizing = project("elliott_execution_125", "_structural_size", "structural_size",
                 D=fills.D, S=fills.S, daily=daily, fills=fills, waves=wave,
                 ROUND_FLOOR=ROUND_FLOOR, localcontext=localcontext)
contract = project("elliott_full/contracts", "precise", "D", "digest", "integer", "Bar", "Quote",
                   wraps=wraps, dataclass=dataclass, asdict=asdict, hashlib=hashlib, json=json,
                   Decimal=Decimal, localcontext=localcontext)
sessions = project("elliott_sessions_146", "HOUR", "START", "END", "FRAMES", "fields", "edges",
                   "Window", "Calendar", dataclass=dataclass, datetime=datetime, timezone=timezone,
                   integer=contract.integer, digest=contract.digest, json=json, re=re)
coverage = project("elliott_session_strategy_147", "Coverage", Calendar=sessions.Calendar,
                   FRAMES=sessions.FRAMES, MappingProxyType=MappingProxyType,
                   integer=contract.integer, bisect_right=bisect_right, Bar=contract.Bar, re=re)
bridge = project("elliott_session_comparison_149", "DAY", "legacy_calendar", observations=sessions,
                 legacy=NS(c=NS(bars=project("daily_bars_121", "_calendar", daily=daily))))
legacy_float = project("elliott_full/shared", "_float", D=contract.D)._float
patterns = project("elliott_full/patterns", "Pivot", "confirmed", dataclass=dataclass,
                   Decimal=Decimal, digest=contract.digest)
book = project("elliott_full/execution", "TICK", "PIP", "Setup", "Ledger", dataclass=dataclass,
               asdict=asdict, copy=copy, deepcopy=deepcopy, datetime=datetime, timezone=timezone,
               ROUND_FLOOR=ROUND_FLOOR, ROUND_CEILING=ROUND_CEILING, **vars(contract))
counts = project("elliott_full/interpretations", "competitive_counts")
policy = project("elliott_full/setups", "Policy", competitive_counts=counts.competitive_counts,
                 Setup=book.Setup, deepcopy=deepcopy, **vars(contract))
paper = project("elliott_session_paper_148", "PaperReplay._cancel", "PaperReplay._recheck")

DAY, HOUR = daily.DAY, sessions.HOUR
START = daily.MIN_TIME
D = Decimal


class Detector:
    """Use only 124's prefix transition and its three computational dependencies."""
    _context, _pivot, _form, _apply = wave._context, wave._pivot, wave._form, wave._apply


def path(side=1, *, age=1, impulse=1000, correction=500, invalid=False, prior=248,
         trend=True, breakout=1100, tail=None):
    origin = 100000
    offsets = [600] * prior + [0, impulse, impulse - correction]
    offsets += [750] * age + [breakout] if tail is None else tail
    if not trend:
        offsets[-253] = breakout
    detector = Detector()
    detector._rules = config("elliott-waves-124")
    detector._bars = []
    calendar = []
    for i, delta in enumerate(offsets):
        end = START + (i + 1) * DAY
        price = origin + side * delta
        low, high = price - 10, price + 10
        if invalid and i == len(offsets) - 1:
            if side == 1:
                low = origin + impulse - correction - 10
            else:
                high = origin - impulse + correction + 10
        calendar.append(dict(session_id=i, start_msc=end-DAY, end_msc=end, status="trading"))
        row = dict(session_id=i, observation_msc=end-1, available_msc=end+2000,
                   low=low/100000, high=high/100000, close=price/100000)
        detector._bars.append(dict(row, lineage_sha256=daily._digest(row)))
    detector._fixture = {"daily": {"calendar": {"sessions": calendar}}}
    state = dict(cursor=0, confirmed_pivots=[], swing_chain=[], active_setup=None,
                 considered_patterns=[], signals=[], outcomes=[], observed_bar_hashes=[])
    with localcontext() as ctx:
        ctx.prec = detector._rules["decimal_precision"]
        for i in range(len(offsets)):
            detector._apply(i, state)
    return state


class PullbackTests(unittest.TestCase):
    def test_124_right_hand_confirmation_and_exact_breakout(self):
        for side in (1, -1):
            result = path(side)
            signal, = result["signals"]
            self.assertEqual((signal["candidate"], signal["trend_side"]), ("EWPB_D124", side))
            self.assertEqual([p["bar_index"] for p in signal["pivots"]], [248, 249, 250])
            self.assertEqual([p["confirmation_bar_index"] for p in signal["pivots"]], [249, 250, 251])
            self.assertEqual(signal["setup_confirmed_available_msc"], START + 252 * DAY + 2000)
            self.assertEqual(signal["decision_msc"], START + 253 * DAY + 2000)
            self.assertEqual(D(signal["breakout_level"]), 1 + side * D(".0101"))
            self.assertEqual(D(signal["prospective_invalidation"]), 1 + side * D(".0049"))
            tie = path(side, breakout=1010)
            self.assertFalse(tie["signals"])
            self.assertEqual(result["outcomes"][:-1], tie["outcomes"][:-1])

    def test_124_impulse_and_retracement_boundaries(self):
        for correction, ok in ((381, False), (382, True), (618, True), (619, False)):
            self.assertEqual(bool(path(correction=correction)["signals"]), ok)
        reason = path(impulse=999)["outcomes"][251]["setup_actions"][0]["reason"]
        self.assertEqual(reason, "insufficient_impulse")

    def test_124_expiry_invalidation_and_warmup_precedence(self):
        for kwargs, expected in ((dict(age=10), "breakout_observed"), (dict(age=11), "setup_expired"),
                                 (dict(age=11, invalid=True), "setup_invalidated"),
                                 (dict(invalid=True), "setup_invalidated"),
                                 (dict(prior=247), "breakout_suppressed_warmup"),
                                 (dict(trend=False), "breakout_suppressed_trend")):
            result = path(**kwargs)
            action = result["outcomes"][-1]["setup_actions"][0]
            self.assertEqual(action["reason"], expected)
            self.assertEqual(bool(result["signals"]), expected == "breakout_observed")

    def test_124_active_setup_survives_competing_nested_pullback(self):
        state = path(impulse=4000, correction=2000, tail=[3000, 3600, 2800, 3200])
        first = state["outcomes"][251]["setup_actions"][0]
        last = state["outcomes"][-1]["setup_actions"][0]
        self.assertEqual((first["reason"], last["reason"]), ("setup_armed", "setup_slot_busy"))
        self.assertEqual(first["pattern_id"], state["active_setup"]["pattern_id"])
        self.assertNotEqual(first["pattern_id"], last["pattern_id"])

    def test_125_actual_slipped_entry_sets_structural_target_and_cost_ceiling(self):
        for side in (1, -1):
            signal, = path(side)["signals"]
            bid = 1 + side * D(".011")
            event = dict(sequence=1, source_msc=signal["decision_msc"] + 1,
                         feature=dict(session_id=252), bid=bid, ask=bid + D(".00010"))
            for adverse in (False, True):
                costs = config("baseline")
                if adverse:
                    costs.update(slippage_pips=.5, commission_per_lot_round_turn=10)
                profile = dict(config=costs, spread_floor_pips=1.2 if adverse else 0)
                proposal, reason = sizing.structural_size(signal, event, profile, 10000, 10000, 9900, "case")
                self.assertEqual(reason, "entry_filled")
                slip, spread = (5, 12) if adverse else (2, 10)
                entry = 100000 + 1100 * side + side * slip + (spread if side == 1 else 0)
                stop = 100000 + side * 490
                self.assertEqual([D(proposal[k]) * 100000 for k in ("entry", "stop", "target")],
                                 [entry, stop, entry + 2 * (entry - stop)])
                self.assertEqual(D(proposal["lots"]), D(".04") if side < 0 and not adverse else D(".03"))
                self.assertLessEqual(D(proposal["estimated_stop_risk_usd"]), 25)
                self.assertEqual(sizing.structural_size(signal, event, profile, 10000, 0, 9900, "case"),
                                 (None, "minimum_lot_margin"))


def calendar(days=1, *, offset=0, partial=False, delay=2000):
    start = START + offset
    segments = []
    for i in range(days):
        a, b = start + i*DAY, start + (i+1)*DAY
        segments.append(dict(kind="session", label=f"session_{i}", start=a, end=b, partial=partial,
                             h1=[*range(a, b, HOUR), b], h4=[*range(a, b, 4*HOUR), b]))
    return sessions.Calendar.from_record(dict(kind="invented_session_calendar_146", segments=segments,
                                              scope=dict(start=start, end=start + days*DAY),
                                              finalization_delay_ms=delay))


def bar(i, close=0, low=-10, high=10):
    end = START + (i+1)*HOUR
    price = 1 + D(close)/100000
    return contract.Bar("H1", end-HOUR, end, end+2000, price, 1 + D(high)/100000,
                        1 + D(low)/100000, price, contract.digest([i, low, high, close]))


def wave_count(side, kind, bars):
    """Synthetic competitive summary. No claim to qualifying subdivisions."""
    return NS(id="count", side=side, kind=kind, terminal=NS(index=12),
              available=bars[14].available, rare=False, resolved=True, ceiling=None,
              trigger=1 + side*D(".0001"), legs=[NS(anchors=[NS(index=10)])],
              economic_rank=lambda parents: 1, rank=lambda parents: 1)


def formation(side=1, kind="EW3"):
    bars = [bar(i) for i in range(15)]
    bars[12] = bar(12, low=-50, high=50)
    count = wave_count(side, kind, bars)
    detector = policy.Policy()
    detector.update([count], bars, (side, side))
    return detector, count, bars


def trigger(side=1, kind="EW3", age=1):
    detector, count, bars = formation(side, kind)
    for i in range(15, 14 + age):
        bars.append(bar(i))
        detector.update([count], bars, (side, side))
    bars.append(bar(14 + age, 11*side, -20, 20))
    signals = detector.update([count], bars, (side, side))
    return detector, signals


class FullWaveTests(unittest.TestCase):
    def test_149_bridge_rejects_shift_partial_delay_and_lossy_conversion(self):
        translated = bridge.legacy_calendar(calendar())
        self.assertEqual(translated["sessions"], [dict(session_id=0, start_msc=START,
                                                       end_msc=START+DAY, status="trading")])
        for case, reason in ((calendar(offset=HOUR), "UTC_midnight"),
                             (calendar(partial=True), "full_24h"), (calendar(delay=2001), "2000ms")):
            with self.assertRaisesRegex(ValueError, reason):
                bridge.legacy_calendar(case)
        self.assertEqual(legacy_float("1.000005"), 1.000005)
        with self.assertRaisesRegex(ValueError, "legacy_float_roundtrip"):
            legacy_float("1.00000500000000001")

    def test_147_scheduled_coverage_and_148_recheck_during_pending_minute(self):
        scheme = calendar(days=254)
        now = START + 253*DAY + 2000
        clock = coverage.Coverage(scheme)
        histories = {
            f: [contract.Bar(f, w.start, w.end, w.end+2000, 1, 1, 1, 1, contract.digest(w.start))
                for w in scheme.frame(f) if w.end+2000 <= now] for f in sessions.FRAMES
        }
        self.assertEqual(tuple(map(len, histories.values())), (253, 1518, 6072))
        self.assertTrue(clock.ready(histories, now))
        self.assertEqual(config("elliott-full-v1")["warmup_bars_per_frame"], 253)
        strategy = NS(bars=histories, contexts={"D1": 1, "H4": 1})
        pending = NS(side=1, key="setup", formed=now, expires=now+60000)

        def attempt(at):
            state = NS(time=at, pending=pending, decisions=NS(strategy=strategy, coverage=clock),
                       cancellations=[])
            state._cancel = lambda reason: paper._cancel(state, reason)
            paper._recheck(state)
            return state.cancellations[0]["reason"] if not state.pending else "retained"

        self.assertEqual(attempt(now + 60000), "retained")
        self.assertEqual(attempt(now + 60001), "expired")
        for frame in ("D1", "H4"):
            strategy.contexts[frame] = -1
            self.assertEqual(attempt(now), "parent_context_lost")
            strategy.contexts[frame] = 1
            latest = histories[frame].pop()
            self.assertEqual(attempt(now), "scheduled_coverage_missing")
            histories[frame].append(replace(latest, available=now + 1))
            self.assertEqual(attempt(now), "scheduled_coverage_missing")
            self.assertEqual(attempt(now + 1), "retained")
            histories[frame][-1] = latest

    def test_full_pivots_require_all_right_bars_without_ties(self):
        self.assertEqual(config("elliott-full-v1")["pivot_radii"], [2, 4, 8])
        for radius in (2, 4, 8):
            bars = [bar(i, high=30 if i == radius else 10) for i in range(2*radius + 1)]
            self.assertEqual(patterns.confirmed(bars[:-1], radius), ([], []))
            journal, chain = patterns.confirmed(bars, radius)
            self.assertEqual(journal, chain)
            pivot, = journal
            self.assertEqual((pivot.index, pivot.available), (radius, bars[-1].available))
            bars[-1] = bar(2*radius, high=30)
            self.assertEqual(patterns.confirmed(bars, radius), ([], []))

    def test_full_consensus_suppression_structural_stop_and_expiry(self):
        self.assertEqual(config("elliott-full-v1")["setups"], ["EW3", "EW5"])
        for side, kind in ((1, "EW3"), (-1, "EW5")):
            detector, signals = trigger(side, kind, age=10)
            signal, = signals
            self.assertEqual((signal.kind, signal.side, detector.reason), (kind, side, "signal"))
            self.assertEqual(signal.expires - signal.formed, 60000)
            self.assertEqual(signal.invalidation, 1 - side*D(".0005"))
            # Thirteen 20-point bars plus one 100-point bar, buffered by 10% of ATR14.
            with localcontext() as ctx:
                ctx.prec = 50
                self.assertEqual(signal.stop, signal.invalidation - side*D(".0036")/14/10)
            late, signals = trigger(side, kind, age=11)
            self.assertEqual((late.reason, signals), ("consumed_or_expired", []))
            for cause in ("warmup_or_context", "search_incomplete", "context_disagreement"):
                trial, count, bars = formation(side, kind)
                parents = (side, 0 if cause == "context_disagreement" else side)
                self.assertFalse(trial.update([count], bars + [bar(15)], parents,
                                              cause != "warmup_or_context", cause == "search_incomplete"))
                self.assertEqual(trial.reason, cause)

    def test_full_latency_capacity_and_elapsed_exit_on_first_executable(self):
        for profile, latency in (("base", 250), ("adverse", 1000)):
            signal, = trigger()[1]
            ledger = book.Ledger(profile)

            def quote(seq, delay, opened=True):
                now = signal.formed + delay
                return contract.Quote(now, now, seq, "1.00010", "1.00020", opened)

            self.assertEqual(ledger.on_quote(quote(0, latency), signal), "signal_timing")
            entry = quote(1, latency+1)
            self.assertEqual(ledger.on_quote(entry, signal), "entered")
            self.assertEqual(ledger.on_quote(entry, signal), "duplicate")
            held = ledger.position
            self.assertEqual(held["stop"], D(".99947"))
            self.assertEqual(held["target"], 3*held["entry"] - 2*held["stop"])
            start = latency + 1
            due = start + 72*HOUR
            self.assertEqual(ledger.on_quote(quote(2, due-1)), "held")
            self.assertEqual(ledger.on_quote(quote(3, due, False)), "unavailable_quote")
            self.assertTrue(ledger.position)
            second = replace(signal, key="second", formed=signal.formed + due - 2000,
                             expires=signal.formed + due + 58000)
            self.assertEqual(ledger.on_quote(quote(4, due+1), second), "position_limit")
            self.assertIsNone(ledger.position)
            self.assertEqual(ledger.trades[0]["reason"], "time")
            self.assertEqual(ledger.on_quote(quote(5, due+2), second), "consumed")
