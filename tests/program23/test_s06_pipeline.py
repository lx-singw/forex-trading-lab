"""S05 input through S06 calendar, publications, cutoff and frozen evidence."""

from datetime import date
import unittest

from forex_demo_lab.program23 import Clock, InputError, Quote, Watermark
from forex_demo_lab.program23.chart import Chart
from forex_demo_lab.program23.civil import Session, ict_windows
from forex_demo_lab.program23.peer import diagnose_peer, peer_at
from forex_demo_lab.program23.pivots import pivot_checks


DAY = date(2026, 3, 12)
M5 = 300000
M15 = 3 * M5
EUR, GBP = "EURUSD", "GBPUSD"


def tape(final_high):
    # S04 five-candle M15 example, now built from individual bid updates.
    events = []
    for i, high in enumerate((1010, 1020, 1030, 1025, final_high)):
        low = 900 + 10 * i
        end = (i + 1) * M15
        for t, bid in ((end - M15 + 100, low), (end - 1, high)):
            n = len(events) + 1
            events.append(Quote(seq=n, order=n, receipt_ms=t, source_ms=t, bid=bid, ask=bid + 4))
        if i == 4:
            events.append(Clock(seq=1, order=15, receipt_ms=end))
        events.append(Watermark(seq=3 * (i + 1), order=len(events) + 1, until_ms=end,
                                receipt_ms=end + (5 if i == 4 else 10)))
    return tuple(events)


def replay(events):
    chart = Chart((Session(DAY, 0, 5 * M15),), ("M15",), known_ms=-1)
    return tuple(chart.push(event) for event in events)


class PipelineTests(unittest.TestCase):
    def test_each_prefix_and_last_neighbor_change(self):
        previous = None
        for high, kind in ((1029, "high"), (1030, None), (1200, None)):
            events = tape(high)
            all_steps = replay(events)
            for n in range(len(events) + 1):
                self.assertEqual(replay(events[:n]), all_steps[:n])
            if previous:
                self.assertEqual(previous[:-3], all_steps[:-3])
            previous = all_steps
            self.assertFalse(all_steps[-2].bars)
            bars = tuple(b for step in all_steps for b in step.bars)
            self.assertEqual([b.high for b in bars], [1010, 1020, 1030, 1025, high])
            self.assertEqual([b.low for b in bars], [900, 910, 920, 930, 940])
            for group in ("CL", "JEA"):
                for cutoff in (3 * M15 + 11, 4 * M15 + 11, 5 * M15, 5 * M15 + 5):
                    self.assertEqual(pivot_checks(bars, group, before_ms=cutoff), ())
                p, = pivot_checks(bars, group, before_ms=5 * M15 + 6)
                self.assertEqual((p.kind, p.center.slot, p.order), (kind, 2, 16))
                self.assertEqual(p.published_ms, 5 * M15 + 5)

    def test_delayed_h4_publication_cannot_rewrite_origin_or_quarter(self):
        end = 80 * M15
        chart = Chart((Session(DAY, 0, end + M15),), ("H4", "M15"), known_ms=-1)
        for i in range(81):
            value = (1010, 1020, 1030, 1025, 1029, 1500)[i // 16]
            chart.push(Quote(order=i + 1, seq=i + 1, source_ms=i * M15, receipt_ms=i * M15,
                             bid=value, ask=value + 3))
        step = chart.push(Watermark(seq=82, order=82, until_ms=end, receipt_ms=end + 5))
        h4, quarters = step.bars[:5], step.bars[5:]
        self.assertEqual([b.quarter_count for b in h4], [16] * 5)
        self.assertEqual([b.count for b in quarters], [1] * 80)
        self.assertEqual((h4[-1].high, quarters[-1].high), (1029, 1029))
        for cutoff in (end, end + 1, end + 5):
            self.assertEqual(pivot_checks(h4, "IE", before_ms=cutoff), ())
        p, = pivot_checks(h4, "IE", before_ms=end + 6)
        self.assertEqual((p.kind, p.level), ("high", 1030))
        tail = chart.push(Watermark(seq=83, order=83, until_ms=end + M15, receipt_ms=end + M15))
        self.assertEqual([(b.frame, b.high, b.count) for b in tail.bars], [("M15", 1500, 1)])
        chart.require_complete()

    def test_ict_prior_pivots_freeze_at_the_civil_cutoff(self):
        window = ict_windows(DAY)["pivots"]
        start, end = window.start_ms, window.end_ms
        chart = Chart((Session(DAY, start, end),), ("M5",), known_ms=start - 1)
        bars = []
        for i in range(30):
            t = start + i * M5
            bid = 500 if i in (1, 28) else 400
            chart.push(Quote(seq=2 * i + 1, order=2 * i + 1, source_ms=t, receipt_ms=t,
                             bid=bid, ask=bid + 10))
            bars.extend(chart.push(Watermark(seq=2 * i + 2, order=2 * i + 2,
                                             until_ms=t + M5, receipt_ms=t + M5)).bars)
        known = pivot_checks(bars, "ICT", start_ms=start, before_ms=end)
        self.assertEqual([p.center.slot for p in known if p.kind == "high"], [1])
        later = pivot_checks(bars, "ICT", start_ms=start, before_ms=end + 1)
        self.assertEqual([p.center.slot for p in later if p.kind == "high"], [1, 28])
        chart.require_complete()

    def test_peer_proofs_on_one_clock_at_and_after_n(self):
        end = 3 * M5
        for first, delay in ((GBP, 0), (EUR, 0), (EUR, 100)):
            chart = Chart((Session(DAY, 0, end),), ("M5",), known_ms=-1, symbols=(EUR, GBP))
            for i in range(3):
                for j, symbol in enumerate((EUR, GBP)):
                    low = ((1180, 1210, 1340), (5300, 5305, 5290))[j][i]
                    chart.push(Quote(seq=i + 1, order=2 * i + j + 1, symbol=symbol, source_ms=i * M5,
                                     receipt_ms=i * M5, bid=low, ask=low + 10))
            available = {}
            for order, symbol in enumerate((first, GBP if first == EUR else EUR), 7):
                proof = Watermark(seq=4, order=order, symbol=symbol, until_ms=end,
                                  receipt_ms=end + 1000 + (delay if order == 8 else 0))
                available[symbol] = chart.push(proof).bars
                self.assertEqual(chart.complete, order == 8)
                if symbol == EUR:
                    frozen = peer_at(available[EUR], available.get(GBP, ()), ordered=True)
            self.assertEqual(frozen.status, "timely" if first == GBP else "unknown")
            self.assertEqual(frozen.aligned, available[GBP] if first == GBP else ())
            self.assertEqual(frozen, peer_at(available[EUR], available[GBP], ordered=True))
            self.assertEqual(diagnose_peer(frozen, available[GBP]), "timely" if first == GBP else "late")
            chart.require_complete()

    def test_missing_peer_proof_never_seals_a_pair(self):
        chart = Chart((Session(DAY, 0, M5),), ("M5",), known_ms=-1, symbols=(EUR, GBP))
        chart.push(Quote(seq=1, order=1, source_ms=0, receipt_ms=0, bid=100, ask=102))
        self.assertEqual(len(chart.push(Watermark(seq=2, order=2, until_ms=M5, receipt_ms=M5)).bars), 1)
        with self.assertRaisesRegex(InputError, "incomplete-chart"):
            chart.require_complete()
