"""TM/D01–D08 and TM/G12. The first break and its one admissible gap."""

from dataclasses import replace
from fractions import Fraction
import unittest

from forex_demo_lab.program23 import InputError, Quote
from forex_demo_lab.program23.chart import Chart
from forex_demo_lab.program23.mayne_map import Map
from forex_demo_lab.program23.mayne_shift import Gap, Strength, advance, contact, strength

from .mayne_tapes import BASE, END, M, M5, M15, N, V, fixture


def read(short=False):
    panel, tape = fixture(short=short, proof=1000)
    chart = Chart(panel.sessions, ("H4", "M15", "M5"), known_ms=panel.known_ms)
    book = Map(panel.funded_ms, panel.partition.last_entry_ms)
    bars, quarters, quotes, visits = [], [], [], []
    for event in tape:
        publication = chart.push(event)
        if isinstance(event, Quote):
            quotes.append(event)
        for item in book.observe(publication):
            if item.stage == "visit":
                visits.append((item, tuple(bars), tuple(quotes)))
        for bar in publication.bars:
            if bar.frame == "M5":
                bars.append(bar)
            if bar.frame == "M15" and V - 2 * M15 <= bar.start_ms < END:
                quarters.append(bar)
    chart.require_complete()
    visit, = visits
    return visit, tuple(b for b in bars if V <= b.start_ms < END + 2 * M5), tuple(quarters)


def path(visit, children):
    origin, history, quotes = visit
    item = contact(origin, history, quotes)
    for child in children:
        history += (child,)
        item = advance(item, history)
    return item


def prices(b, o, h, l, c):
    return replace(b, open=BASE + o, high=BASE + h, low=BASE + l, close=BASE + c)


class ShiftTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.visit, cls.children, cls.quarters = read()
        cls.sale, cls.mirror, _ = read(short=True)

    def test_d01_same_raw_triples_as_m15(self):
        five = self.visit[1][-6:] + self.children[:6]
        expected = ((1450, 1455, 1420, 1435), (1435, 1442, 1415, 1425),
                    (1425, 1430, 1290, 1320), (1320, 1540, 1310, 1510))
        self.assertEqual(len(self.quarters), 4)
        for i, bar in enumerate(self.quarters):
            start = V + (i - 2) * M15
            a, b, c = five[3 * i:3 * i + 3]
            self.assertEqual((a.start_ms, b.start_ms, c.start_ms, c.end_ms),
                             (start, start + M5, start + 2 * M5, start + M15))
            self.assertEqual((bar.start_ms, bar.end_ms), (start, start + M15))
            self.assertEqual((bar.first_key, bar.last_key, bar.proof_key),
                             (a.first_key, c.last_key, c.proof_key))
            self.assertEqual((bar.open, bar.high, bar.low, bar.close),
                             (a.open, max(a.high, b.high, c.high), min(a.low, b.low, c.low), c.close))
            self.assertEqual(tuple(x - BASE for x in (bar.open, bar.high, bar.low, bar.close)),
                             expected[i])

    def test_d02_visit_break_consumes(self):
        v = prices(self.children[0], 1425, 1480, 1370, 1470)
        failed = path(self.visit, (v,) + self.children[1:])
        self.assertEqual((failed.reason, failed.last, failed.m, failed.limit),
                         ("visit-break", v, None, None))
        self.assertEqual(failed.k, BASE + 1460)

    def test_d03_weak_first_consumes(self):
        weak = prices(self.children[3], 1460, 1462, 1320, 1461)
        result = path(self.visit, self.children[:3] + (weak,) + self.children[4:])
        self.assertEqual((result.reason, result.m, result.power.body, result.limit),
                         ("weak-body", weak, 1, None))
        opened = prices(weak, 1461, 1530, 1461, 1520)
        self.assertEqual(path(self.visit, self.children[:3] + (opened,)).reason, "break-open")

    def test_d04_body_and_close(self):
        for visit, children, k, y, high, close in (
                (self.visit, self.children, 1460, 1290, 1530, 1500),
                (self.sale, self.mirror, 1540, 1710, 1680, 1500)):
            item = path(visit, children[:5])
            self.assertEqual((item.k, item.y), (BASE + k, BASE + y))
            self.assertEqual((item.m.start_ms, item.m.high, item.m.close),
                             (M, BASE + high, BASE + close))
            self.assertEqual(item.power, Strength(Fraction(10), 170, 210))
            self.assertFalse(item.reason)
            self.assertIsNone(item.limit)

    def test_d05_zero_median_or_range(self):
        history = self.visit[1] + self.children[:4]
        m = self.children[4]
        flat = tuple(replace(b, close=b.open) for b in history[-10:])
        self.assertEqual(strength(flat + (m,), "buy").reason, "zero-median")
        zero = prices(m, 1500, 1500, 1500, 1500)
        self.assertEqual(strength(history + (zero,), "buy").reason, "zero-range")

    def test_d06_gap_finality(self):
        through_m = self.children[:5]
        n = self.children[5]
        self.assertIsNone(path(self.visit, through_m).gap)
        ready = path(self.visit, through_m + (n,))
        self.assertEqual((ready.n.start_ms, ready.n.published_ms), (N, END + 1000))
        self.assertEqual(ready.gap, Gap(BASE + 1360, BASE + 1480, BASE + 1420))
        tie = replace(n, low=BASE + 1360)
        failed = path(self.visit, through_m + (tie,) + self.children[6:])
        self.assertEqual((failed.reason, failed.n, failed.gap), ("no-gap", tie, None))

    def test_d07_odd_gap_both_sides(self):
        buy = self.children[:5] + (replace(self.children[5], low=BASE + 1481),)
        sell = self.mirror[:5] + (replace(self.mirror[5], high=BASE + 1519),)
        self.assertEqual(path(self.visit, buy).gap, Gap(BASE + 1360, BASE + 1481, BASE + 1420))
        self.assertEqual(path(self.sale, sell).gap, Gap(BASE + 1519, BASE + 1640, BASE + 1580))

    def test_d08_extreme_frozen_before_m(self):
        for i, low, reason in ((4, 1290, "m-lost-y"), (5, 1289, "n-lost-y")):
            bars = list(self.children)
            bars[i] = replace(bars[i], low=BASE + low)
            bars[6] = prices(bars[6], 1600, 1700, 1580, 1650)
            failed = path(self.visit, tuple(bars))
            self.assertEqual((failed.reason, failed.y, failed.last, failed.limit),
                             (reason, BASE + 1290, bars[i], None))

    def test_g12_close_only_fixed_ten(self):
        history = self.visit[1] + self.children[:4]
        p, m = history[-1], self.children[4]
        self.assertEqual(p.published_ms, m.start_ms + 1000)
        self.assertIsNone(path(self.visit, self.children[:4]).power)
        self.assertEqual(path(self.visit, self.children[:5]).power.median, 10)
        # Make P critical to the median. An older body cannot replace it.
        window = tuple(prices(b, 1000, 1020, 1000, 1000 + x)
                       for b, x in zip(history[-11:], (0, 1, 2, 3, 4, 10, 12, 13, 14, 15, 11)))
        self.assertEqual(strength(window + (m,), "buy").median, Fraction(21, 2))
        self.assertEqual(strength(window[:-1] + (m,), "buy").reason, "strength-history")
        delayed = replace(p, published_ms=m.published_ms + 1, order=m.order + 1)
        with self.assertRaisesRegex(InputError, "unordered-mayne-history"):
            strength(history[:-1] + (delayed, m), "buy")

    def test_strength_closed_boundaries(self):
        history = self.visit[1] + self.children[:4]
        m = self.children[4]
        for body, high, low, reason in ((15, 20, -5, ""), (18, 24, 0, ""),
                                       (14, 18, -4, "weak-body"),
                                       (15, 20, -6, "body-share"), (15, 22, -3, "close-location")):
            b = prices(m, 1460, 1460 + high, 1460 + low, 1460 + body)
            self.assertEqual(strength(history + (b,), "buy").reason, reason)

    def test_wicks_and_equal_close_leave_sixth_bar_available(self):
        children = self.children
        wait = tuple(prices(b, 1320, 1470, 1310, 1460) for b in children[4:])
        last = prices(children[6], 1330, 1530, 1320, 1500)
        prefix = children[:4] + wait[:2]
        self.assertEqual(path(self.visit, prefix + (last,)).m, last)
        late = prices(children[7], 1330, 1530, 1320, 1500)
        failed = path(self.visit, prefix + (wait[2], late))
        self.assertEqual((failed.reason, failed.m), ("break-expired", None))

    def test_contact_requires_an_intact_frozen_reference(self):
        origin, history, quotes = self.visit
        frozen = contact(*self.visit)
        self.assertEqual(frozen.pivot.center.start_ms, V - 7 * M5)
        # A newer high has a right neighbor ending at V. Even a proof
        # before the actual contact quote cannot promote it to K.
        newer = replace(history[-2], high=BASE + 1456)
        cutoff = history[:-2] + (newer, history[-1])
        self.assertEqual(contact(origin, cutoff, quotes).pivot, frozen.pivot)
        skipped = replace(origin, contact=replace(origin.contact, bid=origin.far - 1))
        self.assertEqual(contact(skipped, history, quotes).reason, "skipped-block")
        touched = replace(quotes[-2], bid=frozen.k, ask=frozen.k + 10)
        self.assertEqual(touched.source_ms, V)
        lost = contact(origin, history, quotes[:-2] + (touched, quotes[-1]))
        self.assertEqual((lost.k, lost.reason), (frozen.k, "k-spent"))
        self.assertEqual(contact(origin, history[-2:], quotes).reason, "no-k")
        delayed = replace(origin.t.window[-1], published_ms=V + 1, published_from_ms=V + 1)
        late = replace(origin, t=replace(origin.t, window=origin.t.window[:-1] + (delayed,)))
        self.assertEqual(contact(late, history, quotes).reason, "late-target")
