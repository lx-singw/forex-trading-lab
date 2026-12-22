"""S26 conditional TRL compatibility. Isolated predicates on invented observations only."""

from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from fractions import Fraction as F
import hashlib
import json
import re
from statistics import median
from types import SimpleNamespace as NS
import unittest

from .conditional_reference import config, definitions


BRK3, FXR, BRK2, BNC, DAILY = (
    "TRL_BRK3_E1", "TRL_FXR_M", "TRL_BRK2_E1", "TRL_BNC_E1", "TRL_BRK3_E1_D1")
TICK = F(1, 100000)


def project(module, requested, **env):
    """Only the named functions, methods and constants. No renderer, runner or store."""
    names = requested.split()
    scope = definitions("trendline/" + module, tuple(names), **env)
    return NS(**{name.split(".")[-1]: scope[name] for name in names})


def ratio(value):
    return F(value["numerator"], value["denominator"])


def pricing(data):
    # Retain frozen position validation. The archived record reader has a
    # local import, so project just its constructor and decode in the test.
    env = dict(F=F, re=re, dataclass=dataclass, data=data)
    f = project("fills", "PIP VERSION decimal _entry_atr text rounded Event Position.from_record", **env)

    class Position(str):
        from_record = f.from_record

        def record(self):
            return json.loads(self)

    f.Position = Position
    f.price = project("fills", "PriceModel._entry_at", **env, **vars(f))._entry_at
    return f


def quote(source, receipt, sequence=1, width=10):
    return NS(source=source, time=receipt, sequence=sequence, bid=F("1.10000"),
              ask=F("1.10000") + width * TICK, record=lambda: {"sequence": sequence})


class LineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = data = project("data", "integer fields canonical digest sha CANDIDATES",
                                  re=re, json=json, hashlib=hashlib)
        cls.g = g = project("geometry", "ANGLE_WINDOW CHART_ASPECT MAX_ATR_SLOPE TOUCH_TOLERANCE "
                            "exact rational_record Ray slope_tests", F=F, re=re, Decimal=Decimal,
                            data=data, dataclass=dataclass)
        # The fixtures start with explicit candidate geometry, pivot metadata
        # and line IDs. They do not certify discovery or lifecycle replay.
        engine = NS(instance_id=lambda line: line.id)
        selection = NS(fraction=ratio, ValidatedLine=NS(from_record=lambda item: item))
        cls.lines = project("lines", "STRATEGIES SAFETY_PROFILE DLY_PROFILE PROFILES LOOKBACK_BARS "
                            "PIVOT_CAP validate_profile touch_count_valid minimum_age profile_tests",
                            g=g, data=data, pivots=NS(Pivot=NS))
        cls.breaks = project("breaks", "FXR_PROFILE BNC_PROFILE BOUNCE_SPACING FXR_STOP_PROJECTION "
                             "trade_direction _triggered _stop _safety_choice _eligible_safety "
                             "BreakReplay._bounce_contacts BreakReplay._protection",
                             engine=engine, geometry=g, selection=selection, json=json)
        cls.fills = f = pricing(data)
        entries = project("entries", "H4_DECISION_ORDINAL")
        cls.protection = project("exits", "Protection", breaks=cls.breaks, fills=f,
                                 engine=engine, selection=selection, entries=entries, Fraction=F)
        cls.daily = project("context", "OUTCOMES outcome _nearest MAX_DISTANCE_ATR DailyContext",
                            geometry=g, selection=selection, engine=engine, data=data,
                            Decimal=Decimal, bisect_right=bisect_right)
        cls.quotes = project("quotes", "MAX_AGE MAX_ENTRY_SPREAD", Fraction=F)
        cls.replay = project("quote_replay", "_prices _quality _decisions _Execution.on_quote",
                             Fraction=F, quotes=cls.quotes, bisect_right=bisect_right,
                             entries=NS(_requests=lambda report, *args: report))
        cls.count = project("signal_count", "ENTRY_FILTERS ENTRY_REJECTIONS EPOCH COUNTS "
                            "MINIMUM_OPPORTUNITIES _unavailable _month _tally _quote_candidates "
                            "_setup_months _record_attempts _distribution _summary",
                            Fraction=F, datetime=datetime, timezone=timezone, timedelta=timedelta,
                            Counter=Counter, defaultdict=defaultdict, geometry=g, fills=f,
                            selection=selection, quotes=cls.quotes, quote_replay=cls.replay,
                            breaks=cls.breaks)
        cls.levels = project("levels", "LOOKBACK_H4 _member cluster LevelFinder",
                             geometry=g, defaultdict=defaultdict, median=median)
        cls.costs = config("research-candidates-117")["cost_profiles"]

    def test_unassigned_bar_metadata_cannot_prove_quote_eligibility(self):
        cfg = config("trendline-study-v1")
        self.assertEqual((cfg["data_level"], cfg["geometry_basis"], cfg["source"]["alias"]),
                         ("B", None, None))
        self.assertTrue(all(part["interval"] == {"start": None, "end": None}
                            for part in cfg["partitions"].values()))
        self.assertEqual((cfg["history"]["complete"], cfg["costs"]["status"]), (False, "unknown"))
        self.assertEqual(self.lines.STRATEGIES, (BRK3, FXR, BRK2, BNC, DAILY))
        self.assertEqual(self.data.CANDIDATES, (*self.lines.STRATEGIES, "T12_D", "CASH"))
        self.assertNotIn(self.lines.DLY_PROFILE, self.lines.STRATEGIES)
        self.assertEqual((self.lines.LOOKBACK_BARS, self.lines.PIVOT_CAP), (600, 256))
        self.assertEqual(self.count._unavailable()["dly_status"], "DISABLED_PENDING_DEVELOPMENT_EVIDENCE")

    def issues(self, profile, indices, *, now=400, span=195):
        touches = [NS(id=i, bar_index=i, confirmation_index=i+3, timeframe="H4",
                      kind="low", segment=1) for i in indices]
        return self.lines.profile_tests(touches, now, "H4", profile, F(10), span, slope=1)["reasons"]

    def test_disjoint_touch_counts_and_strict_one_tick_break(self):
        for profile in (BRK3, BRK2, DAILY):
            self.assertEqual(not self.issues(profile, (0, 6)), profile == BRK2)
            self.assertEqual(not self.issues(profile, (0, 6, 12)), profile != BRK2)
            self.assertEqual(self.issues(profile, (0, 6) if profile == BRK2 else (0, 6, 12),
                                         now=29), ["LINE_TOO_YOUNG"])
        for kind, side in (("support", 1), ("resistance", -1)):
            ray = self.g.Ray(kind, 0, 100, 6, 100 + side * 6)
            line = NS(profile=BRK3, ray=ray)
            self.assertEqual(self.breaks.trade_direction(line), "SHORT" if side == 1 else "LONG")
            state = NS(line_id="A", line=line)
            for previous, margin, trigger in ((0, 0, False), (0, F(1, 2), False),
                                              (-1, 1, False), (0, 1, True)):
                result = self.breaks._triggered([state], ["A"], NS(close=ray.value(29) + side*previous),
                                                NS(close=ray.value(30) - side*margin), 30, 1)
                self.assertEqual(bool(result), trigger)

    def test_bounce_is_contact_on_preexisting_line_not_future_pivot(self):
        self.assertEqual(self.issues(BNC, (0, 24), now=30), [])
        with self.assertRaises(ValueError):
            self.issues(BNC, (0, 24, 30), now=30)
        ray = self.g.Ray("support", 0, 100, 6, 106)
        line = NS(id="L", geometry_id="G", profile=BNC, ray=ray, touch_indices=(0, 24))
        state = NS(line_id="L", group_id=1)
        ctx = NS(_decisions=[], _h4=NS(_journal=NS(group_state=lambda group: (group, False))))

        def contact(low=131, close=132, prior=(state,)):
            return self.breaks._bounce_contacts(ctx, [line], prior, ["L"], NS(low=low, close=close), 30, F(4))

        self.assertEqual(self.breaks.trade_direction(line), "LONG")
        self.assertEqual(contact(prior=())[0]["reason"], "FORMATION_BAR_CONTACT")
        self.assertEqual(contact()[0]["reason"], "CONTACT")
        self.assertEqual(contact(low=130)[0]["reason"], "CONTACT")
        for low, close in ((129, 132), (132, 133), (130, 130)):
            self.assertEqual(contact(low, close), [])
        line.touch_indices = (0, 25)
        self.assertEqual(contact()[0]["reason"], "TOUCH_TOO_CLOSE")

    def test_fxr_formation_angle_and_four_index_projection(self):
        self.assertEqual(self.g.ANGLE_WINDOW, 390)
        self.assertEqual(self.issues(FXR, (0, 6, 89)), ["FORMATION_TOO_SHORT"])
        self.assertEqual(self.issues(FXR, (0, 6, 90), span=None), ["ANGLE_HISTORY_UNAVAILABLE"])
        self.assertEqual(self.issues(FXR, (0, 6, 90), span=194), ["ANGLE_TOO_STEEP"])
        self.assertEqual(self.issues(FXR, (0, 6, 90)), [])
        for kind, direction, side in (("support", "LONG", 1), ("resistance", "SHORT", -1)):
            safety = NS(id="L", ray=self.g.Ray(kind, 0, 100, 6, 100 + 6*side))
            for profile in self.lines.STRATEGIES:
                ctx = NS(_h4=NS(profile=profile), _tick=F(1))
                result = self.breaks._protection(ctx, safety, 30, F(11), direction)
                # Buffer 1.1 rounds outward to two points.
                self.assertEqual(ratio(result["stop"]), 100 + side * (32 if profile == FXR else 28))

    def price(self, targets=None):
        model = NS(costs={"name": "base", "slippage_pips": "0.2"}, geometry_identity="a"*64,
                   _result=lambda status, reason, **fields: dict(status=status, reason=reason, **fields))
        request = dict(direction="LONG", atr="0.001", stop="1.09912", tick="0.00001",
                       target=None, exit_model="E1" if targets is None else "E2")
        return self.fills.price(model, request, self.replay._prices(quote(1, 1), 0),
                                self.fills.Event(1, 1), targets)

    def test_fxr_daily_extremes_must_resolve_and_target_must_reach_two_r(self):
        finder = object.__new__(self.levels.LevelFinder)
        finder._children = {1: [0, 1]}
        pivot = NS(id="day", kind="high", timeframe="D1", confirmed_at=1, price=120)
        day = NS(session=1)
        self.assertEqual(self.levels.LOOKBACK_H4, 500)
        for highs, reason in (((120,), "D1_H4_COVERAGE_INCOMPLETE"), ((120, 120), "D1_H4_OCCURRENCE_AMBIGUOUS"),
                              ((121, 120), "D1_H4_PRICE_MISMATCH"), ((119, 120), None)):
            observed = {i: NS(high=p) for i, p in enumerate(highs)}
            self.assertEqual(finder._daily_occurrence(pivot, observed, day), (None if reason else 1, reason))
        h4 = NS(id="h4", kind="high", timeframe="H4", confirmed_at=1, price=120)
        self.assertFalse(self.levels.cluster([(pivot, 1), (h4, 1)], 0)[0]["eligible"])
        self.assertTrue(self.levels.cluster([(pivot, 1), (h4, 2)], 0)[0]["eligible"])
        # Entry 1.10012, stop 1.09912. First level rounds to one point short.
        short = F("1.102119")
        self.assertEqual(self.price([short])["reason"], "NO_VALID_TARGET")
        position = self.price([short, F("1.10212"), F("1.103")])["position"]
        self.assertEqual((position["target"], position["stop"]), ("1.10212", "1.09912"))

    def test_daily_context_requires_latest_completed_publication_and_agreement(self):
        view = object.__new__(self.daily.DailyContext)
        view._engine = NS(clock=0, metrics=NS(atr_sma14=F(10)))
        view._due, view._end, view._delay, view._frame = (120, 220), 240, 20, None
        self.assertEqual(view.snapshot(119)["reason"], "NO_COMPLETED_D1_DUE")
        self.assertEqual(view.snapshot(120)["reason"], "MISSING_COMPLETED_D1")
        view._engine.clock = 120
        support = NS(id="S", ray=self.g.Ray("support", 0, 100, 6, 106, "D1"))
        view._frame = {"id": "d", "bar": {"end": 100, "close": "160"}, "search_incomplete": False,
                       "eligible_line_ids": ["S"], "bar_index": 30, "selection": {"ranked": [support]}}
        self.assertEqual(view.snapshot(120)["bias"], "BULLISH")
        self.assertEqual(view.snapshot(220)["bias"], "UNAVAILABLE")
        with self.assertRaises(ValueError):
            view.snapshot(119)
        for side, permit in (("LONG", "BULLISH"), ("SHORT", "BEARISH")):
            for bias in ("BULLISH", "BEARISH", "NEUTRAL", "UNAVAILABLE"):
                self.assertEqual(self.daily.outcome(side, bias) == "ALLOW", bias == permit)

    def test_e1_tightens_only_and_close_beyond_latches(self):
        line = NS(id="L", ray=self.g.Ray("support", 0, F("1.099"), 6, F("1.09906")))
        position = self.fills.Position.from_record(self.price()["position"])
        held = self.protection.Protection("L", {"L": {"line": line}}, position)

        def update(index, atr, close="1.1"):
            frame = {"as_of": index+1, "bar_index": index, "eligible_line_ids": [],
                     "bar": {"end": index, "low": close, "close": close}, "selection": {"ranked": []}}
            held.update(frame, F(atr))

        update(30, "0.001")
        self.assertEqual(held.position.record()["stop"], "1.0992")
        update(31, "0.002")
        self.assertEqual(held.position.record()["stop"], "1.0992")
        update(32, "0.002", "1.09932")
        self.assertIsNone(held.market_exit)
        update(33, "0.002", "1.09932")
        update(34, "0.001")
        self.assertEqual(held.market_exit["reason"], "SAFETY_CLOSE_BEYOND")
        self.assertEqual(held.market_exit["decision_at"]["time"], 34)
        self.assertEqual(held.position.record()["stop"], "1.0992")

    def test_midpoints_keep_half_points_and_wait_for_final_publication(self):
        # Capture H1 input to the higher-frame builder. Even adjacent H1
        # slots must not inherit quotations if their own evidence is absent.
        def sink(calendar):
            rows = []
            return NS(observe=rows.append, advance=lambda _: None, bars=lambda: tuple(rows))

        q = project("quotes", "Tape.publications", Observations=sink, data=self.data, fills=self.fills,
                    Fraction=F, Bar=lambda *fields: fields)
        hour = 3600000
        windows = [NS(start=0, end=hour), NS(start=hour, end=hour*2)]
        tape = NS(windows=windows, calendar=NS(delay=2000), slot=lambda t: windows[t // hour])
        prefix = [quote(1, 1, width=11), quote(hour-2, hour+100, 2, 13)]
        self.assertEqual(q.publications(tape, prefix, hour+1999), ())
        bar, = q.publications(tape, prefix, hour+2000)
        self.assertEqual(bar[4:8], ("1.100055", "1.100065", "1.100055", "1.100065"))
        late = quote(hour-1, hour+2001, 3, 15)
        self.assertEqual(q.publications(tape, [*prefix, late], 2*hour+2000), (bar,))

    def test_quote_session_freshness_floor_expiry_and_occupied_opening(self):
        slot = NS(session=0)
        tape = NS(calendar=NS(end=10000), liquidation=9000,
                  slot=lambda t: slot if t < 5000 else NS(session=1))
        rows = [quote(1, 2001), quote(1, 2001, 2), quote(2, 2003, 3), quote(3000, 3000, 4, 16),
                quote(4000, 4000, 5, 15), quote(4999, 5000, 6)]
        for profile, expected in (("base", 0), ("adverse", 12)):
            model = NS(costs={"spread_floor_pips": str(self.costs[profile]["spread_floor_pips"])})
            floor, eligible, counts = self.count._quote_candidates(tape, rows, model)
            self.assertEqual(floor, expected * TICK)
            self.assertEqual([q.sequence for q in eligible], [1, 5])
            self.assertEqual(counts["reasons"], {"EXECUTABLE": 3, "REPEATED_QUOTE": 1,
                                                 "STALE_QUOTE": 1, "ENTRY_SPREAD_EXCEEDED": 1,
                                                 "OUTSIDE_SESSION": 1})
            for expiry in (4000, 4001):
                report = [({"request": {"decision_at": {"time": 1}}, "expires_at": expiry}, ())]
                events, selected = self.replay._decisions(tape, report, eligible, 5000, profile)
                self.assertEqual(list(selected), [5] if expiry > 4000 else [])
                if not selected:
                    self.assertEqual(events[0]["reason"], "NO_ELIGIBLE_QUOTE")
            account = NS(position=object(), floor=floor)
            account._manage = lambda q, prices: setattr(account, "position", None)
            event = {}
            self.replay.on_quote(account, rows[4], (event, ()))
            self.assertIsNone(account.position)
            self.assertEqual(event["reason"], "POSITION_LIMIT")

    def setup_rows(self, n):
        # n eligible plus two price rejections, one pending and two
        # missing-safety abstentions. Give every trigger its own group.
        width = 14400000
        frames, decisions, windows = [], [], []
        for i in range(n+6):
            start, end = i*width, (i+1)*width
            windows.append(NS(start=start, end=end))
            view = dict(geometry_id=i, resolved_group=i, touch_indices=(i, i+45, i+90))
            frames.append(dict(id=i, bar_index=i+390, as_of=end, bar=dict(start=start),
                               lifecycle_event_ids=[], action_line_ids=[i-1] if i else [], candidates=[],
                               revisions=[dict(line_id=i, view=view)]))
            decisions.append(dict(h4_frame_id=i, available_at=end, bar_index=i+390,
                                  triggered=[dict(line_id=i-1)] if i else [],
                                  state="FORMING" if not i else "ABSTAINED" if i <= 2 else "READY",
                                  reason="NO_SAFETY_LINE" if 1 <= i <= 2 else None))
        calendar = NS(frame=lambda _: windows, delay=0)
        report = dict(action_replay=dict(frames=frames, journal=dict(events=[])), decisions=decisions)
        return self.count._setup_months(report, calendar, windows[-1].end, FXR, width)

    def test_gate_before_account_filters_and_missing_safety_denominator(self):
        # Feed explicit ready, vetoed and pending evidence to the frozen
        # reducer. No invented tallies may change actual count availability.
        c = self.count
        self.assertEqual(c.MINIMUM_OPPORTUNITIES, 60)
        self.assertIsNone(c._unavailable()["actual_counts"])
        for n in (59, 60):
            monthly = self.setup_rows(n)
            month = monthly["1970-01"]
            counts = month["counts"]
            self.assertEqual((counts["groups_consumed"], counts["abstentions"]), (n+5, 2))
            self.assertEqual((counts["break_setups"], counts["ready_setups"]), (n+5, n+3))
            valid = self.price([F("1.10212")])
            attempts = [(valid["status"], valid["reason"], valid)] * n + [
                ("SKIPPED", "STOP_ALREADY_CROSSED", None),
                ("SKIPPED", "NO_VALID_TARGET", None),
                ("PENDING", "AWAITING_ELIGIBLE_QUOTE", None)]
            c._record_attempts(monthly, (
                (dict(decision_at={"time": i * 14400000}, exit_model="E2",
                      atr=self.g.rational_record(F(".001"))), *attempt)
                for i, attempt in enumerate(attempts, 4)))
            result = c._summary(month)
            self.assertEqual(counts["entry_eligible_opportunities"], n)
            self.assertEqual(counts["entry_skips"], 2)
            self.assertEqual(counts["entry_pending"], 1)
            self.assertEqual(n >= c.MINIMUM_OPPORTUNITIES, n == 60)
            self.assertEqual([tuple(d.values()) for d in result["entry_price_filters"].values()],
                             [(n+2, n+2), (n+2, n+1), (n+1, n+1), (n+1, n+1), (n+1, n+1), (n+1, n)])
            share = result["diagnostics"]["no_safety_line_break_share"]
            self.assertEqual(ratio(share["ratio"]), F(2, n+5))
            counts["ready_setups"] -= 1
            with self.assertRaisesRegex(ValueError, "counts do not reconcile"):
                c._summary(month)
