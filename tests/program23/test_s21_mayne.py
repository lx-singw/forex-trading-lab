"""S21. Independent H4 and daily contexts, identical 08:45 onward quote path."""

from dataclasses import replace
import unittest

from forex_demo_lab.program23.chart import Chart
from forex_demo_lab.program23.events import Quote, Watermark
from forex_demo_lab.program23.five_minute import _Mayne, _signals
from forex_demo_lab.program23.mayne_map import Map
from forex_demo_lab.program23.mayne_shift import Shift
from forex_demo_lab.program23.raid_shift import Register

from . import mayne_tapes
from .turn_tapes import BASE, BREAK, M5, RETURN, fixture


def mayne_context(shared):
    """Keep the S15 H4 setup armed until Friday. Move its M5 approach to 07:20 NY."""
    panel, tape = mayne_tapes.fixture(proof=1000)
    start = mayne_tapes.J + 3 * mayne_tapes.H4
    approach = BREAK - 20 * M5
    join = BREAK - 3 * M5
    events = [e for e in tape if e.receipt_ms < start]
    for t in range(start, approach, M5):
        events.append(Quote(seq=1, order=1, source_ms=t, receipt_ms=t,
                            bid=BASE + 1500, ask=BASE + 1510))
    for i, candle in enumerate(mayne_tapes._SMALL[:17]):
        t = approach + i * M5
        for j, price in enumerate((candle[0], candle[2], candle[1], candle[3])):
            # Keep K one point below the common 1460 closing break.
            bid = BASE + min(price, 1459) if i == 8 else BASE + price
            stamp = t + j * 10000
            events.append(Quote(seq=1, order=1, source_ms=stamp, receipt_ms=stamp,
                                bid=bid, ask=bid + 10))
    for t in range(start, join, M5):
        events.append(Watermark(seq=1, order=1, receipt_ms=t + 1000, until_ms=t))
    events.extend(e for e in shared if e.receipt_ms >= join)
    ordered = sorted(events, key=lambda e: e.receipt_ms)
    return panel, tuple(replace(e, seq=i, order=i) for i, e in enumerate(ordered, 1))


class MayneIntegrationTests(unittest.TestCase):
    def test_break_at_nine_waits_for_same_gap_but_limits_differ(self):
        _, study, tape = fixture(early=False)
        panel, mayne = mayne_context(tape)
        tm = _Mayne(Map(panel.funded_ms, panel.partition.last_entry_ms))
        ict = Register(study)
        results = []
        for context, source, detector, frames in (
            (panel, mayne, tm, ("H4", "M15", "M5")),
            (study, tape, ict, ("D1", "M5")),
        ):
            chart = Chart(context.sessions, frames, known_ms=context.known_ms)
            signals, returns, breaks = [], [], []
            for event in source:
                paths = detector.observe(chart.push(event))
                if detector is tm:
                    paths = tuple(p for p in paths if isinstance(p, Shift))
                    offers = tuple(_signals(paths, "TM-D"))
                else:
                    offers = tuple(s for p in paths if (s := p.proposal("ICT-A")))
                breaks.extend(p.m.end_ms for p in paths if p.m and not p.n and not p.reason)
                if event.receipt_ms == RETURN:
                    returns.append(event.bid)
                    self.assertEqual(breaks, [BREAK])
                    self.assertFalse(signals or offers)
                signals.extend((event.receipt_ms, s) for s in offers)
            chart.require_complete()
            self.assertEqual(returns, [BASE + 1340])
            (published, signal), = signals
            self.assertEqual((signal.watch_ms, published), (BREAK + M5, BREAK + M5 + 1000))
            bars = tuple((b.start_ms, b.open, b.high, b.low, b.close) for b in detector.bars
                         if BREAK - 2 * M5 <= b.start_ms <= BREAK)
            results.append((bars, signal.limit))
        ict.require_complete()
        (tm_bars, mid), (ict_bars, near) = results
        self.assertEqual(tm_bars, ict_bars)
        self.assertEqual((tm_bars[0][2], tm_bars[2][3]), (BASE + 1310, BASE + 1340))
        self.assertEqual((mid, near), (BASE + 1325, BASE + 1340))
