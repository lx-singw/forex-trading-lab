"""S27 cross-card experiments 1, 3 and 4. Prerequisite chart bias is supplied."""

from dataclasses import replace
from datetime import time
from fractions import Fraction as F
import unittest

from forex_demo_lab.program23 import Clock, Quote, Watermark
from forex_demo_lab.program23.bars import Bar
from forex_demo_lab.program23.chart import Chart
from forex_demo_lab.program23.civil import NY, UTC, Session, civil_ms, local_at
from forex_demo_lab.program23.cutoffs import bar_deadline
from forex_demo_lab.program23.ict_morning import retracement, strength as ict_strength
from forex_demo_lab.program23.ict_plan import gap as ict_gap
from forex_demo_lab.program23.jea_zones import zone
from forex_demo_lab.program23.mayne_breaker import advance, contact, depth
from forex_demo_lab.program23.mayne_shift import gap as tm_gap, strength as tm_strength
from forex_demo_lab.program23.simulation import Partition, Signal, Simulator

from .g3_ledger import audit
from .test_s14_leg import _turn
from .test_s15_map import BARS, W, bid, history, publish
from .test_s15_timing import BASE, BREAK, DAY, M5, candle


PROFILES = ("base", "adverse")
M15 = 3 * M5


def execute(policy, profile, signal, prices, *, stamp=BREAK, spread=8, prefix=()):
    """Keep the relative execution tape identical across separately eligible clocks."""
    tape = list(prefix) or [Clock(seq=1, order=1, receipt_ms=stamp + 1000)]
    first = tape[0].receipt_ms
    end = stamp + M5
    frame = signal.frame if signal and signal.frame else "M5"
    session = Session(local_at(stamp, UTC).date(), first, end)
    sim = Simulator(policy, profile, sessions=(session,), frames=(frame,),
                    known_ms=first - 1, partition=Partition(end - 2, end - 1, end))
    rows = [sim.push(e) for e in tape[:-1]]
    rows.append(sim.push(tape[-1], signals=(signal,) if signal else ()))
    seq = len(prefix)
    for delta, price in zip((3000, 3001, 60000, 120000), prices, strict=True):
        seq += 1
        t = stamp + delta
        q = Quote(seq=seq, order=len(tape) + 1, receipt_ms=t, source_ms=t,
                  bid=BASE + price, ask=BASE + price + spread)
        rows.append(sim.push(q))
        tape.append(q)
    tape.append(Watermark(seq=seq + 1, order=len(tape) + 1, receipt_ms=end, until_ms=end))
    rows.append(sim.push(tape[-1]))
    sim.require_complete()
    audit(policy, profile, rows, events=tape, funded_ms=first)
    return rows[-6:]


def publications(stamp, width, candles):
    start = stamp - len(candles) * width
    tape = []
    for i, values in enumerate(candles):
        for j, price in enumerate(values):
            t = start + i * width + j
            n = len(tape) + 1
            tape.append(Quote(seq=n, order=n, receipt_ms=t, source_ms=t,
                              bid=BASE + price, ask=BASE + price + 10))
    n = len(tape) + 1
    tape.append(Watermark(seq=n, order=n, receipt_ms=stamp + 1000, until_ms=stamp))
    return tape


def formation(policy):
    """Use the same closing drawings as a four-bar base or the last three gap bars."""
    h4 = policy == "JEA-A"
    stamp = civil_ms(DAY, time(8) if h4 else time(10, 15), NY)
    frame, width = ("H4", W) if h4 else ("M5", M5)
    candles = ((1060, 1080, 990, 1010), (1010, 1060, 980, 1030),
               (1030, 1280, 1010, 1240), (1240, 1340, 1130, 1280))
    tape = publications(stamp, width, candles if h4 else candles[1:])
    start = tape[0].source_ms
    chart = Chart((Session(DAY, start, stamp + M5),), (frame,), known_ms=start - 1)
    bars = tuple(b for e in tape for b in chart.push(e).bars)
    area = zone(bars) if h4 else ict_gap(bars)
    signal = Signal(1, area.side, area.far if h4 else area.anchor, BASE + 1600,
                    bar_deadline(policy, bars[-1]), limit=area.near, frame=frame, watch_ms=stamp)
    return signal, stamp, tape


def breaker(k):
    """Scale S15's H4 map to R=100, T=200 and confirm a separate M15 K."""
    bars = tuple(replace(b, open=BASE + b.open // 10, close=BASE + b.close // 10,
                         high=BASE + b.high // 10, low=BASE + b.low // 10) for b in BARS)
    book, _ = history(bars)
    start = 46 * 3600000
    q = bid(start + 1000, BASE + 130)
    visit, = publish(book, q)
    prices = ((147, 149, 143, 144), (144, 145, 140, 143), (143, k, 141, 145),
              (145, 145, 142, 143), (143, 144, 141, 142),
              (142, 144, 130, 132), (132, 158, 131, 151))
    children = []
    for i, (op, high, low, close) in enumerate(prices):
        t = start + (i - 5) * M15
        children.append(Bar(symbol="EURUSD", frame="M15", start_ms=t, end_ms=t + M15,
                            published_ms=t + M15 + 1000, order=115 + i + (i >= 5), slot=i,
                            open=BASE + op, high=BASE + high, low=BASE + low, close=BASE + close))
    frozen = contact(visit, children[:5], [q])
    swept = advance(frozen, children[:6])
    return frozen, swept, advance(swept, children)


class CardTests(unittest.TestCase):
    def test_base_top_and_gap_edge(self):
        for policy, limit, quantities, cents in (
            ("JEA-A", 1080, (22, 21), (11286, 10710)),
            ("ICT-C", 1130, (15, 15), (6945, 6900)),
        ):
            signal, stamp, tape = formation(policy)
            self.assertEqual((signal.limit, signal.anchor), (BASE + limit, BASE + 980))
            for i, profile in enumerate(PROFILES):
                for ask in (1130, 1080):
                    claim, wait, arm, touch, exit_row, final = execute(
                        policy, profile, signal, (1280, 1280, ask - 10, 1600),
                        stamp=stamp, spread=10, prefix=tape)
                    self.assertEqual(claim.active.ready_ms, stamp + 3000)
                    self.assertEqual((wait.actions, arm.actions), (("wait",), ("reserve",)))
                    self.assertEqual(arm.update.state.reserved, quantities[i])
                    filled = ask <= limit
                    self.assertEqual(touch.update.entered, quantities[i] if filled else 0)
                    if filled:
                        self.assertEqual(touch.fills[0].price, BASE + limit)
                        self.assertEqual(exit_row.fills[0].kind, "target")
                    else:
                        self.assertEqual((touch.actions, exit_row.vetoes),
                                         (("wait",), ("target-spent",)))
                    self.assertEqual((final.update.state.cash - 10000) * 100,
                                     cents[i] if filled else 0)

    def test_strength_reverses_the_funded_account(self):
        prior = tuple(candle(i, 1100, 1110, 1050 if i == 0 else 1100, 1110) for i in range(10))
        for body, span, rise, reasons in (
            (16, 20, 16, ("", "weak-body")),
            (20, 40, 32, ("body-share", "")),
            (15, 25, 20, ("", "weak-body")),
            (14, 20, 16, ("weak-body", "weak-body")),
            (20, 32, 24, ("", "")),
            (20, 32, 23, ("close-location", "weak-close")),
        ):
            close = 1120 + rise
            group = prior + (candle(10, close - body, 1120 + span, 1120, close),)
            complete = group + (candle(11, close, 1170, 1118, 1150),)
            stamp = complete[-1].end_ms
            prefix = publications(stamp, M5, ((close, 1170, 1118, 1150),))
            for j, (policy, predicate, limit, cents) in enumerate((
                ("TM-D", tm_strength, tm_gap(complete, "buy").limit, (5907, 5456)),
                ("ICT-A", ict_strength, ict_gap(complete).near, (5600, 4988)),
            )):
                proof = predicate(group, "buy")
                self.assertEqual((proof.body, proof.median, proof.reason), (body, 10, reasons[j]))
                flat = tuple(replace(b, close=b.open) for b in prior)
                self.assertEqual(predicate(flat + group[-1:], "buy").reason, "zero-median")
                signal = None if proof.reason else Signal(
                    1, "buy", BASE + 1050, BASE + 1300, bar_deadline(policy, complete[-1]),
                    limit=BASE + limit, frame="M5", watch_ms=stamp)
                for i, profile in enumerate(PROFILES):
                    rows = execute(policy, profile, signal, (1150, 1150, 1104, 1300),
                                   stamp=stamp, prefix=prefix)
                    self.assertEqual(bool(rows[3].update.entered), not proof.reason)
                    self.assertEqual((rows[-1].update.state.cash - 10000) * 100,
                                     0 if proof.reason else cents[i])

    def test_retracement_is_distinct_from_sweep_and_breaker(self):
        cl = _turn((120, 100, 200, 180))
        ict = retracement(100, 200, "buy")
        self.assertEqual((cl.branch, cl.raw, cl.limit, ict.raw, ict.limit),
                         ("CL-B", F("129.8"), 129, 138, 138))
        self.assertEqual(depth(100, 200, 130), F("0.7"))
        absent, _, _ = breaker(145)  # tied high
        self.assertEqual(absent.reason, "no-k")
        self.assertIsNone(absent.proposal("TM-B"))
        frozen, swept, turn = breaker(146)
        self.assertEqual(frozen.k, BASE + 146)
        self.assertEqual((swept.depth, swept.narrow, swept.y), (F("0.7"), True, BASE + 130))
        self.assertIsNone(swept.proposal("TM-B"))
        order = turn.proposal("TM-B")
        self.assertEqual((order.limit, order.anchor, order.target),
                         (BASE + 146, BASE + 130, BASE + 200))
        for i, profile in enumerate(PROFILES):
            for policy, level, executable, cents in (
                ("CL-B", cl.limit, 137, (0, 0)), ("ICT-B", ict.limit, 138, (8060, 6992)),
            ):
                signal = Signal(1, "buy", BASE + 100, BASE + 300, BREAK + 4 * M5,
                                limit=BASE + level)
                rows = execute(policy, profile, signal, (180, 180, 130, 300))
                self.assertEqual(rows[2].active.terms.plan.entry, BASE + executable)
                self.assertEqual(bool(rows[3].update.entered), policy == "ICT-B")
                self.assertEqual((rows[-1].update.state.cash - 10000) * 100, cents[i])
            # Only a later return to K can fill the breaker after the M15 close.
            prefix = publications(turn.m.end_ms, M15, ((132, 158, 131, 151),))
            rows = execute("TM-B", profile, order, (151, 151, 138, 200),
                           stamp=turn.m.end_ms, prefix=prefix)
            self.assertEqual(rows[3].fills[0].price, order.limit)
            self.assertEqual((rows[-1].update.state.cash - 10000) * 100, (4230, 3432)[i])
