"""Independent finite histories for chart checks in the S04 shared index."""

from dataclasses import replace
from datetime import date
import unittest

from forex_demo_lab.program23 import InputError, Quote
from forex_demo_lab.program23.bars import Bar
from forex_demo_lab.program23.civil import ict_windows
from forex_demo_lab.program23.pivots import first_visit, pivot_checks, trend

from .harness import compare
from .timing import SCENARIOS


def candle(i, *, frame="H4", high=150, low=100, close=125, offset=0, delay=0):
    duration = {"H4": 240, "M15": 15, "M5": 5, "D1": 1440}[frame] * 60_000
    start = offset + i * duration
    return Bar(symbol="EURUSD", frame=frame, slot=i, start_ms=start, end_ms=start + duration,
               open=close, high=high, low=low, close=close, published_ms=start + duration + delay,
               order=i + 1, quarter_count=16 if frame == "H4" else 0)


def all_checks(bars, collection, **options):
    return pivot_checks(bars, collection, before_ms=bars[-1].published_ms + 1, **options)


def mirror(bar):
    return replace(bar, high=2400 - bar.low, low=2400 - bar.high,
                   open=2400 - bar.open, close=2400 - bar.close)


class PivotTests(unittest.TestCase):
    def test_s04_late_finality_and_changed_suffix(self):
        # CL/S01-02 and JEA/G01-02. Feed only the published highs and lows.
        for name in ("pivot-confirm", "pivot-tie"):
            trace = SCENARIOS[name]
            bars = []
            for event in trace.tape:
                if event.kind == "bar":
                    levels = dict(f.split("=") for f in event.facts)
                    bars.append(Bar(symbol="EURUSD", frame="M15", slot=len(bars),
                                    start_ms=event.source_ms - 900_000, end_ms=event.source_ms,
                                    open=960, high=int(levels["high"]), low=int(levels["low"]),
                                    close=960, published_ms=event.receipt_ms, order=event.seq))
            for group in ("CL", "JEA"):
                with self.subTest(name=name, group=group):
                    for prefix in range(5):
                        self.assertEqual(pivot_checks(bars[:prefix], group, before_ms=6), ())
                    # The right neighbor has ended but is still not known at t=0.
                    for cutoff in (0, 1, 5):
                        self.assertEqual(pivot_checks(bars, group, before_ms=cutoff), ())
                    p, = pivot_checks(bars, group, before_ms=6)
                    self.assertEqual((p.center.slot, p.published_ms, p.order), (2, 5, 6))
                    self.assertEqual(p.window, tuple(bars))
                    if p.kind == "high":
                        self.assertEqual(p.level, 1030)
                        action = f"confirm-{p.center.slot + 1}-at-{p.published_ms}ms"
                    else:
                        self.assertEqual((p.kind, p.level, p.reason), (None, None, "equal-high"))
                        action = f"reject-{p.center.slot + 1}-tie"
                    compare(name, trace.expected[-1:], ((action,),))

    def test_neighbor_ties_and_outside_candles(self):
        # CL/S02, JEA/G02, IE/G02, TM/G01-G02 and ICT/Q06.
        for group, frame, radius in (("CL", "H4", 2), ("JEA", "H4", 2), ("IE", "H4", 2),
                                     ("IE", "M15", 1), ("TM", "M15", 1), ("ICT", "M5", 1)):
            bars = [candle(i, frame=frame) for i in range(2 * radius + 1)]
            for high, low, label, why in (
                    (160, 110, "high", "confirmed"), (140, 90, "low", "confirmed"),
                    (160, 90, None, "dual-extreme"), (150, 110, None, "equal-high"),
                    (140, 100, None, "equal-low")):
                with self.subTest(group=group, frame=frame, why=why):
                    candidate = bars.copy()
                    candidate[radius] = candle(radius, frame=frame, high=high, low=low)
                    # A strict win on every comparison except one tie still fails.
                    if why == "equal-high":
                        candidate[0] = candle(0, frame=frame, high=140)
                    if why == "equal-low":
                        candidate[0] = candle(0, frame=frame, low=110)
                    p, = all_checks(candidate, group)
                    self.assertEqual((p.kind, p.reason), (label, why))

    def test_eligible_center_lookback(self):
        # TM/G03, IE/G03. Count centers, not the start of the confirming window.
        for group, center in (("TM", 1), ("IE", 2)):
            bars = [candle(i, high=170 if i == center else 150) for i in range(center + 41)]
            at40 = all_checks(bars[:-1], group)
            self.assertEqual([p.center.slot for p in at40 if p.kind], [center])
            self.assertFalse(any(p.kind for p in all_checks(bars, group)))
        bars = [candle(i, high=170 if i == 2 else 150) for i in range(121)]
        for group in ("CL", "JEA"):
            self.assertTrue(all_checks(bars[:-1], group)[0].kind)
            self.assertFalse(any(p.kind for p in all_checks(bars, group)))

    def test_slot_and_closure_boundaries(self):
        pause = 2 * 86_400_000
        bars = [candle(i, high=160 if i == 2 else 150, offset=pause if i > 2 else 0)
                for i in range(5)]
        gap = ((bars[2].end_ms, bars[3].start_ms),)
        for group in ("CL", "JEA", "IE", "TM"):
            self.assertFalse(any(p.kind for p in all_checks(bars, group)))
        self.assertEqual(all_checks(bars, "IE", scheduled_breaks=gap)[0].kind, "high")
        self.assertFalse(any(p.kind for p in all_checks(bars, "TM", scheduled_breaks=gap)))
        days = [candle(i, frame="D1", high=160 if i == 2 else 150,
                       offset=pause if i > 2 else 0) for i in range(5)]
        self.assertEqual(all_checks(days, "JEA")[0].kind, "high")
        days[-1] = replace(days[-1], slot=5)
        self.assertEqual(all_checks(days, "JEA")[0].reason, "discontinuous")

    def test_ie_origin_and_visits(self):
        # IE/G01-02. Later publication cannot upgrade the reference frozen at O.
        bars = [candle(i, high=170 if i == 2 else 150) for i in range(5)]
        bars[-1] = replace(bars[-1], published_ms=bars[-1].end_ms + 5)
        for delay in (0, 2, 5):
            self.assertEqual(pivot_checks(bars, "IE", before_ms=bars[-1].end_ms + delay), ())
        point, = all_checks(bars, "IE")
        when = bars[-1].published_ms + 1
        earlier = Quote(seq=1, order=1, source_ms=point.center.end_ms - 1,
                        receipt_ms=point.center.end_ms, bid=170, ask=175)
        # This quote belongs to a later partial session. It cannot form a
        # pivot neighbor but it can still spend the original level.
        touch = Quote(seq=2, order=6, source_ms=when, receipt_ms=when + 1, bid=170, ask=175)
        self.assertIsNone(first_visit(point, (earlier, touch), before_ms=when + 1))
        self.assertEqual(first_visit(point, (earlier, touch), before_ms=when + 2), touch)
        ambiguous = [*bars[:-1], replace(bars[-1], published_from_ms=when - 3)]
        with self.assertRaisesRegex(InputError, "ambiguous-publication-cutoff"):
            pivot_checks(ambiguous, "IE", before_ms=when - 2)
        with self.assertRaisesRegex(InputError, "unavailable-pivot"):
            first_visit(point, (), before_ms=point.published_ms)
        for bid in (170, 169):
            uncertain = replace(touch, bid=bid, receipt_error_ms=1)
            with self.subTest(bid=bid), self.assertRaisesRegex(InputError, "ambiguous-visit"):
                first_visit(point, (uncertain,), before_ms=when + 1)
        with self.assertRaisesRegex(InputError, "incomplete-ie-parent"):
            all_checks([*bars[:-1], replace(bars[-1], quarter_count=15)], "IE")

    def test_rejected_later_center_cannot_erase_an_earlier_visit(self):
        bars = [candle(i, high={2: 170, 6: 180}.get(i, 150), low=80 if i == 6 else 100)
                for i in range(9)]
        checks = all_checks(bars, "IE")
        first, last = checks[0], checks[-1]
        self.assertEqual((first.kind, last.kind, last.reason), ("high", None, "dual-extreme"))
        when = bars[6].start_ms + 1
        hit = Quote(seq=1, order=7, source_ms=when, receipt_ms=when, bid=180, ask=190)
        self.assertEqual(first_visit(first, (hit,), before_ms=bars[-1].published_ms + 1), hit)

    def test_ict_morning_snapshot(self):
        # Three bars inside the map. The center at 08:20 needs the 08:25
        # neighbor ending at 08:30, which cannot confirm it in the frozen map.
        span = ict_windows(date(2026, 3, 12))["pivots"]
        for center, expected in ((0, []), (1, [1]), (27, [27]), (28, [])):
            bars = [candle(i, frame="M5", high=160 if i == center else 150,
                           offset=span.start_ms) for i in range(30)]
            checked = pivot_checks(bars, "ICT", start_ms=span.start_ms, before_ms=span.end_ms)
            self.assertEqual([p.center.slot for p in checked if p.kind], expected)

    def test_touch_in_partial_session_before_confirmation(self):
        # IE/H4 has two eligible neighbors across a declared interruption.
        # An omitted partial hour still consumes the future high or low.
        bars = [candle(i, high=170 if i == 2 else 150, offset=86_400_000 if i > 2 else 0)
                for i in range(5)]
        bars[3:] = [replace(b, order=b.order + 1, slot=b.slot + 1) for b in bars[3:]]
        gap = ((bars[2].end_ms, bars[3].start_ms),)
        at = bars[2].end_ms + 60_000
        for group in (bars, [mirror(b) for b in bars]):
            point, = all_checks(group, "IE", scheduled_breaks=gap)
            update = Quote(seq=1, order=4, source_ms=at, receipt_ms=at,
                           bid=point.level, ask=point.level + 10)
            cutoff = point.published_ms + 1
            self.assertLess(update.receipt_ms, point.published_ms)
            self.assertEqual(first_visit(point, [update], before_ms=cutoff), update)
            inactive = replace(update, tradeable=False)
            self.assertIsNone(first_visit(point, [inactive], before_ms=cutoff))

    def test_nonchronological_and_mixed_history(self):
        first = candle(0)
        for invalid in (candle(0), replace(candle(1), symbol="GBPUSD"), candle(1, frame="M15"),
                        replace(candle(1), order=1)):
            with self.assertRaises(InputError):
                pivot_checks([first, invalid], "CL", before_ms=3 * first.end_ms)


class StructureTests(unittest.TestCase):
    # High, low, close copied from the invented CL verification example.
    EXAMPLE = (
        (990, 890, 920), (965, 820, 845), (905, 790, 870), (1030, 840, 990),
        (1130, 945, 1090), (1190, 1020, 1140), (1160, 1010, 1040), (1080, 910, 950),
        (1010, 850, 905), (970, 890, 960), (1270, 950, 1240), (1330, 1050, 1300),
        (1450, 1240, 1380), (1410, 1160, 1175), (1200, 1060, 1080),
    )

    def test_cl_close_only_mirrored(self):
        # CL/S03. Keep the wicks while varying closing passage through high 1.
        bars = [candle(i, high=h, low=l, close=c) for i, (h, l, c) in enumerate(self.EXAMPLE)]
        cutoff = bars[-1].published_ms + 1
        for flip, direction in ((False, "up"), (True, "down")):
            original = [mirror(b) for b in bars] if flip else bars
            result = trend(original, "CL", before_ms=cutoff)
            self.assertEqual(result.direction, direction)
            self.assertEqual([p.center.slot for p in result.points], [2, 5, 8, 12])
            self.assertEqual(result.break_bar.slot, 10)
            self.assertIsNone(trend(original, "CL", before_ms=cutoff - 1).direction)
            for new_close in (1189, 1190):
                changed = [replace(b, low=1100 if b.slot == 12 else b.low, close=new_close)
                           if 10 <= b.slot <= 12 else b for b in bars]
                if flip:
                    changed = [mirror(b) for b in changed]
                blocked = trend(changed, "CL", before_ms=cutoff)
                self.assertEqual((blocked.direction, blocked.reason), (None, "no-closing-break"))
                self.assertEqual(trend(changed, "JEA", before_ms=cutoff).direction, direction)

    def test_no_break_reconstructed_by_delayed_old_pivot(self):
        bars = [candle(i, high=h, low=l, close=c) for i, (h, l, c) in enumerate(self.EXAMPLE)]
        for i in range(7, 13):
            bars[i] = replace(bars[i], published_ms=bars[12].end_ms, order=13)
        result = trend(bars, "CL", before_ms=bars[-1].published_ms + 1)
        self.assertEqual(result.reason, "no-closing-break")

    def test_last_four_keep_center_order(self):
        # CL/S02 and JEA/G02. Two rising lows followed by two rising highs.
        bars = [candle(i, high={8: 180, 11: 190}.get(i, 150),
                       low={2: 60, 5: 80}.get(i, 100)) for i in range(14)]
        for group in ("CL", "JEA"):
            result = trend(bars, group, before_ms=bars[-1].published_ms + 1)
            self.assertEqual(result.reason, "unordered-pivots")
            self.assertEqual([p.kind for p in result.points], ["low", "low", "high", "high"])
