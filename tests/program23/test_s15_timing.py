"""Three isolated cross-card comparisons from STRATEGIES.md.

Only gap, strength and price facts are under test. Inject prerequisite context
at the S08 boundary without selecting a CL-C, ICT-A or TM-B setup.
"""

from datetime import time
from fractions import Fraction
import unittest

from forex_demo_lab.program23 import Quote, Watermark
from forex_demo_lab.program23.bars import Bar
from forex_demo_lab.program23.chart import Chart
from forex_demo_lab.program23.civil import NY, Session, civil_ms
from forex_demo_lab.program23.cl_leg import gaps, spent
from forex_demo_lab.program23.cutoffs import Partition, bar_deadline
from forex_demo_lab.program23.ict_morning import retracement, strength as ict_strength
from forex_demo_lab.program23.ict_plan import gap as ict_gap
from forex_demo_lab.program23.intents import Signal
from forex_demo_lab.program23.mayne_shift import gap as tm_gap, strength as tm_strength
from forex_demo_lab.program23.simulation import Simulator

from .test_s08_execution import DAY, q, trigger
from .test_s12_plan import M5, mirror
from .test_s14_leg import _turn


BASE = 110000
BREAK = civil_ms(DAY, time(9), NY)
MINUTE = 60000


def aligned(early):
    """Independent CL-C example and a shared TM-D/ICT-A gap. M ends at 09:00 NY."""
    if early:
        paths = ((1080, 1085, 1000, 1010), (1010, 1005, 1105, 1100),
                 (1100, 1095, 1106, 1102), (1102, 1097, 1160, 1140))
    else:
        paths = ((1320, 1310, 1360, 1330), (1330, 1320, 1530, 1500))
    start = BREAK - len(paths) * M5
    bids = {start + i * M5 + j * 10000: px
            for i, path in enumerate(paths) for j, px in enumerate(path)}
    if not early:
        bids.update({BREAK: 1500, BREAK + 2 * MINUTE: 1480,
                     BREAK + 3 * MINUTE: 1540, BREAK + 4 * MINUTE: 1510})
    signal = BREAK if early else BREAK + M5
    end = signal + M5
    for dt, px in zip((3000, 3001, 2 * MINUTE, 3 * MINUTE, 4 * MINUTE),
                      (1140, 1140, 1090, 1302, 1450) if early else (1510, 1510, 1470, 1410, 2000)):
        bids[signal + dt] = px
    marks = {BREAK + 1000: BREAK, signal + 1000: signal, end: end}
    if early:
        marks[BREAK - M5 + 1000] = BREAK - M5
    for n, t in enumerate(sorted(bids.keys() | marks.keys()), 1):
        if t in marks:
            yield Watermark(seq=n, order=n, receipt_ms=t, until_ms=marks[t])
        else:
            bid = BASE + bids[t]
            yield Quote(seq=n, order=n, source_ms=t, receipt_ms=t, bid=bid, ask=bid + 10)


def gap_book(policy, profile):
    early = policy == "CL-C"
    tape = tuple(aligned(early))
    start, end = tape[0].source_ms, tape[-1].until_ms
    venue = (Session(DAY, start, end),)
    chart = Chart(venue, ("M5",), known_ms=start - 1)
    sim = Simulator(policy, profile, sessions=venue, frames=("M5",), known_ms=start - 1,
                    partition=Partition(end - 2, end - 1, end))
    history, rows = (), {}
    for event in tape:
        pub = chart.push(event)
        history += pub.bars
        signals = ()
        if pub.bars and len(history) == (4 if early else 3):
            last = history[-1]
            if early:
                area, = gaps(history, "buy")
                if spent(area, history) or area.end_ms != BREAK - M5:
                    raise AssertionError("expected the unspent 08:55 gap")
                level = (area.low + area.high) // 2
                expiry = bar_deadline(policy, last, parent_end_ms=BREAK - 60 * MINUTE)
                anchor, objective = 1000, 1450
            else:
                level = tm_gap(history, "buy").limit if policy == "TM-D" else ict_gap(history).near
                expiry = bar_deadline(policy, last)
                anchor, objective = 1290, 2000
            signals = (Signal(1, "buy", BASE + anchor, BASE + objective, expiry, limit=level,
                              watch_ms=last.end_ms, frame="M5"),)
        rows[event.receipt_ms - BREAK] = sim.push(event, signals=signals)
    chart.require_complete()
    sim.require_complete()
    return rows


def candle(i, op, hi, lo, close):
    end = BREAK + (i - 10) * M5
    return Bar(symbol="EURUSD", frame="M5", slot=i, start_ms=end - M5, end_ms=end,
               open=op, high=hi, low=lo, close=close, order=i + 1, published_ms=end + 1000)


class TimingTests(unittest.TestCase):
    def test_confirmation_and_return(self):
        for profile, gains in (("base", (5918, 9741, 6156)), ("adverse", (5320, 9690, 6120))):
            for policy, cents, entry, fill in zip(("CL-C", "TM-D", "ICT-A"), gains,
                                                  (1100, 1420, 1480), (2, 8, 7)):
                rows = gap_book(policy, profile)
                early = policy == "CL-C"
                start = 0 if early else M5
                self.assertEqual(rows[1000].selected, 1 if early else None)
                self.assertEqual(rows[2 * MINUTE].actions, ("entry", "protect") if early else ())
                self.assertEqual(rows[start + 1000].active.ready_ms, BREAK + start + 3000)
                self.assertEqual(rows[start + 3000].actions, ("wait",))
                self.assertEqual(rows[start + 3001].actions, ("reserve",))
                if not early:
                    self.assertEqual(rows[M5 + 1000].selected, 1)
                    self.assertEqual(rows[7 * MINUTE].actions,
                                     ("wait",) if policy == "TM-D" else ("entry", "protect"))
                self.assertEqual(rows[fill * MINUTE].fills[0].price, BASE + entry)
                final = rows[start + M5].update.state
                self.assertFalse(final.occupied)
                self.assertEqual((final.cash - 10000) * 100, cents)

    def test_distinct_strength_thresholds(self):
        prior = tuple(candle(i, 100, 110, 100, 110) for i in range(10))
        for body, width, mayne, ict in ((16, 20, "", "weak-body"),
                                         (20, 40, "body-share", ""),
                                         (15, 25, "", "weak-body"),
                                         (14, 20, "weak-body", "weak-body")):
            # A close at 80% of the range in each example.
            close = 100 + 4 * width // 5
            bars = prior + (candle(10, close - body, 100 + width, 100, close),)
            for side, group in (("buy", bars), ("sell", mirror(bars))):
                a, b = tm_strength(group, side), ict_strength(group, side)
                self.assertEqual((a.median, b.median), (10, 10))
                self.assertEqual((a.reason, b.reason), (mayne, ict))

    def test_retracement_and_location_are_different(self):
        cl = _turn((120, 100, 200, 180))
        ict = retracement(100, 200, "buy")
        self.assertEqual((cl.branch, cl.raw, cl.limit), ("CL-B", Fraction(1298, 10), 129))
        self.assertEqual((ict.raw, ict.limit), (138, 138))
        # TM-B's Y is a depth filter only. No K has been supplied for an entry.
        depth = Fraction(200 - 130, 200 - 100)
        self.assertEqual(depth, Fraction(7, 10))
        self.assertTrue(618 <= 1000 * depth <= 786)
        for profile, cents in (("base", 8060), ("adverse", 6992)):
            for policy, level in (("CL-B", cl.limit), ("ICT-B", ict.limit)):
                signal = Signal(1, "buy", BASE + 100, BASE + 300, BREAK + 4 * M5, limit=BASE + level)
                sim = trigger(policy, now=BREAK, signal=signal, profile=profile)
                active = sim.push(q(1, 2001, 180, 8, base=BREAK))
                price = active.active.terms.plan.entry
                self.assertEqual(price, BASE + (137 if policy == "CL-B" else 138))
                low = sim.push(q(2, 2 * MINUTE, 130, 8, base=BREAK))
                self.assertEqual(low.actions, ("wait",) if policy == "CL-B" else ("entry", "protect"))
                sim.push(q(3, 3 * MINUTE, 300, 8, base=BREAK))
                self.assertFalse(sim.state.occupied)
                self.assertEqual((sim.state.cash - 10000) * 100, 0 if policy == "CL-B" else cents)
