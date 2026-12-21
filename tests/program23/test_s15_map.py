"""TM/G04–G11. Unit witnesses for the shared Mayne H4 map."""

from dataclasses import replace
import unittest

from forex_demo_lab.program23.bars import Bar, Closure, Publication
from forex_demo_lab.program23.events import InputError, Quote, Watermark
from forex_demo_lab.program23.grids import WIDTHS
from forex_demo_lab.program23.mayne_map import Map
from forex_demo_lab.program23.sequence import Step


W = WIDTHS["H4"]


def candle(slot, op, high, low, close):
    return Bar(symbol="EURUSD", frame="H4", slot=slot, order=10 * (slot + 1),
               start_ms=slot * W, end_ms=(slot + 1) * W, published_ms=(slot + 1) * W + 100,
               open=op, high=high, low=low, close=close)


BARS = (
    candle(0, 1000, 1200, 900, 1000),
    candle(1, 1000, 1170, 850, 1100),     # prior low
    candle(2, 1100, 1430, 970, 1320),
    candle(3, 1320, 1650, 1220, 1540),    # H
    candle(4, 1540, 1600, 1200, 1450),
    candle(5, 1450, 1520, 1130, 1350),
    candle(6, 1350, 1410, 1000, 1190),    # R, also a potential block
    candle(7, 1190, 1370, 1100, 1350),
    candle(8, 1350, 1380, 1150, 1200),    # last opposing candle
    candle(9, 1200, 2000, 1180, 1750),    # J and T
    candle(10, 1750, 1800, 1510, 1690),   # proof of T
)
J = BARS[9]
PROOF = BARS[-1].published_ms


def publish(book, event, bars=(), closures=()):
    return book.observe(Publication(Step(event.order, event, (), (), None, ""),
                                    closures, bars, ()))


def deliver(book, bar):
    proof = Watermark(seq=bar.order, order=bar.order, receipt_ms=bar.published_ms,
                      until_ms=bar.end_ms)
    return publish(book, proof, (bar,))


def history(bars=BARS, cutoff=40 * W):
    book = Map(J.start_ms, cutoff)
    return book, tuple(x for bar in bars for x in deliver(book, bar))


def bid(t, value, order=120):
    return Quote(order=order, seq=order, source_ms=t, receipt_ms=t, bid=value, ask=value + 10)


class MapTests(unittest.TestCase):
    def test_g04_freeze_before_j(self):
        # Move R one slot later. Its right neighbor ends at J's opening.
        bars = list(BARS)
        bars[6] = replace(bars[6], low=1130)
        bars[7] = replace(bars[7], low=1000)
        for delay in (0, 100):
            bars[8] = replace(bars[8], published_ms=J.start_ms + delay)
            _, (result,) = history(bars)
            self.assertEqual((result.stage, result.reason, result.r),
                             ("retire", "no-rising-base", None))
        # A proof straddling the freeze cannot be rounded backwards.
        bars[7] = replace(bars[7], published_from_ms=J.start_ms - 1, published_ms=J.start_ms)
        with self.assertRaisesRegex(InputError, "ambiguous-publication-cutoff"):
            history(bars)

    def test_g05_wick_spends_freshness_only(self):
        bars = list(BARS)
        bars[7] = replace(bars[7], high=1700)
        bars[8] = replace(bars[8], high=1710)
        bars[9] = replace(J, high=2500)
        bars[10] = replace(bars[10], low=1720, close=1740)
        book, (broken, armed) = history(bars)
        self.assertEqual(broken.h.level, 1650)
        self.assertEqual(armed.stage, "arm")
        (result,) = publish(book, bid(PROOF + 1, 2501))
        self.assertEqual(result.reason, "target-spent")
        self.assertFalse(publish(book, bid(PROOF + 2, 1710, 121)))

    def test_g06_first_strict_crossing_spends_h(self):
        for bar, reason in ((replace(J, open=1651), "open-beyond-h"),
                            (replace(J, low=1000), "spent-r"),
                            (replace(BARS[8], high=1750), "block-not-cleared")):
            with self.subTest(reason=reason):
                bars = list(BARS)
                bars[bar.slot] = bar
                _, (result,) = history(bars)
                self.assertEqual((result.stage, result.reason), ("retire", reason))
        _, results = history(BARS[:9] + (replace(J, close=1650),))
        self.assertFalse(results)
        _, (broken,) = history(BARS[:9] + (replace(J, open=1650),))
        self.assertEqual(broken.stage, "break")

    def test_g07_last_opposing_candle_no_fallback(self):
        bars = list(BARS)
        bars[8] = replace(bars[8], high=1501)
        _, (broken, result) = history(bars)
        self.assertEqual(broken.block, bars[8])
        self.assertEqual((result.reason, result.block), ("block-location", bars[8]))
        bars[8] = replace(bars[8], close=1350)  # doji
        _, (_, armed) = history(bars)
        self.assertEqual((armed.stage, armed.block), ("arm", bars[6]))
        bars[6] = replace(bars[6], open=1190)
        _, (result,) = history(bars)
        self.assertEqual(result.reason, "no-block")

    def test_g08_last_allowed_target_center(self):
        for offset in (5, 6):
            bars = list(BARS[:10])
            for i in range(1, offset + 1):
                bars.append(candle(9 + i, 1750, 2000 + 20 * i, 1510, 1750))
            bars.append(candle(10 + offset, 1750, 1800, 1510, 1690))
            _, (_, result) = history(bars)
            if offset == 5:
                self.assertEqual((result.stage, result.t.center.slot, result.published_ms),
                                 ("arm", J.slot + 5, bars[-1].published_ms))
            else:
                self.assertEqual(result.reason, "target-expired")

    def test_g09_return_through_target_proof(self):
        for when in (J.published_ms + 1, BARS[-1].end_ms, PROOF):
            book, _ = history(BARS[:-1])
            (result,) = publish(book, bid(when, 1380, 101))
            self.assertEqual(result.reason, "early-return")
            self.assertFalse(deliver(book, BARS[-1]))
        _, (_, result) = history(BARS[:-1] + (replace(BARS[-1], low=1380),))
        self.assertEqual(result.reason, "early-return")
        # A return can even arrive after J ends but before its proof.
        book, _ = history(BARS[:9])
        self.assertFalse(publish(book, bid(J.end_ms, 1380, 91)))
        (result,) = deliver(book, J)
        self.assertEqual(result.reason, "early-return")

    def test_g10_midpoint_and_objective_contact(self):
        bars = list(BARS)
        bars[8] = replace(bars[8], high=1500)
        _, (_, result) = history(bars)
        self.assertEqual(result.reason, "block-location")
        book, _ = history()
        (result,) = publish(book, bid(PROOF + 1, 2000))
        self.assertEqual(result.reason, "target-spent")
        self.assertFalse(publish(book, bid(PROOF + 2, 1380, 121)))
        book, _ = history(BARS[:-1])
        self.assertFalse(publish(book, bid(PROOF - 1, 2000, 101)))
        (result,) = deliver(book, BARS[-1])
        self.assertEqual(result.reason, "target-spent")

    def test_g11_deadlines_precede_prices(self):
        end = PROOF + 48 * WIDTHS["H1"]
        for cutoff, closures, when, reason in (
                (40 * W, (), end, "visit-expired"),
                (40 * W, (Closure(PROOF + 1, PROOF + W),), PROOF + W, "closure"),
                (PROOF + 2, (), PROOF + 2, "entry-cutoff")):
            book, (_, armed) = history(cutoff=cutoff)
            self.assertEqual(armed.deadline_ms, end)
            (result,) = publish(book, bid(when, 1380), closures=closures)
            self.assertEqual((result.stage, result.reason), ("retire", reason))
            self.assertFalse(publish(book, bid(when + 1, 1380, 121)))
        for value in (1380, 1149):
            book, (broken, armed) = history()
            q = bid(end - 1, value)
            (visit,) = publish(book, q)
            self.assertEqual((visit.stage, visit.contact), ("visit", q))
            self.assertEqual(broken.key, armed.key)
            self.assertEqual(visit.key, armed.key)
            self.assertFalse(publish(book, bid(end, 1380, 121)))

        # A second, smaller rally below the first T leaves both clocks live.
        more = (candle(11, 1690, 1850, 1650, 1820), candle(12, 1820, 1830, 1610, 1700),
                candle(13, 1700, 1710, 1550, 1620), candle(14, 1620, 1690, 1580, 1670),
                candle(15, 1670, 1700, 1590, 1610), candle(16, 1610, 1970, 1600, 1900),
                candle(17, 1900, 1930, 1720, 1800))
        book, (_, first, _, second) = history(BARS + more)
        self.assertNotEqual(first.key, second.key)
        self.assertNotEqual(first.number, second.number)
        q = bid(more[-1].published_ms + 1, 1370, 181)
        visits = publish(book, q)
        self.assertEqual([(v.key, v.stage) for v in visits],
                         [(first.key, "visit"), (second.key, "visit")])
