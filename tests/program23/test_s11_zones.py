"""Independent bid-bar witnesses for JEA/G03 through JEA/G08."""

from dataclasses import replace
import unittest

from forex_demo_lab.program23.bars import Bar
from forex_demo_lab.program23.events import InputError, Quote
from forex_demo_lab.program23.jea_zones import destination, first_touch, intact, parent, zone
from forex_demo_lab.program23.prices import prices


H4 = 4 * 3_600_000
DAY = H4 * 6


def candle(i, values, duration=H4):
    opening, high, low, close = values
    return Bar(symbol="EURUSD", frame="H4" if duration == H4 else "D1",
               slot=i, start_ms=i * duration, end_ms=(i + 1) * duration,
               open=opening, high=high, low=low, close=close,
               published_ms=(i + 1) * duration, order=i + 1)


def example():
    context = tuple(candle(i, (1000, {2: 1150, 8: 1200}.get(i, 1090),
                                 {5: 850, 11: 930, 13: 970}.get(i, 960), 1000))
                    for i in range(14))
    return context + (
        candle(14, (1060, 1080, 990, 1010)), candle(15, (1010, 1060, 980, 1030)),
        candle(16, (1030, 1280, 1010, 1240)), candle(17, (1240, 1340, 1130, 1280)))


def adjust(bars, i, **changes):
    return bars[:i] + (replace(bars[i], **changes),) + bars[i + 1:]


def reflect(bars):
    return tuple(replace(b, open=2400-b.open, high=2400-b.low,
                         low=2400-b.high, close=2400-b.close) for b in bars)


def bid(order, when, value):
    return Quote(seq=order, order=order, source_ms=when, receipt_ms=when,
                 bid=value, ask=value + 10)


def daily(edge, start=0):
    bars = tuple(candle(i, tuple(edge + x for x in ohlc), DAY)
                 for i, ohlc in enumerate(((15, 30, 0, 10), (10, 40, 5, 20),
                                           (20, 35, -75, -60), (-60, -10, -95, -80)), start))
    return tuple(replace(b, start_ms=b.start_ms - 6 * DAY, end_ms=b.end_ms - 6 * DAY,
                         published_ms=b.published_ms - 6 * DAY) for b in bars)


class ZoneTests(unittest.TestCase):
    def test_g03_strict_snapshot(self):
        bars = example()
        start = bars[16].start_ms
        for direction in (example(), reflect(example())):
            # Release K and P together, or withhold only P.
            for first in (10, 13):
                for delta in (-1, 0, 1):
                    batch = tuple(replace(b, published_ms=start + delta, order=15)
                                  if first <= b.slot <= 14 else b for b in direction)
                    if delta > 0:
                        batch = adjust(batch, 15, published_ms=start + delta)
                    current = parent(batch)
                    if delta < 0:
                        self.assertEqual([p.center.slot for p in current.points], [2, 5, 8, 11])
                        self.assertEqual(current.p.published_ms, start - 1)
                        self.assertEqual(current.k.center.slot, 8)
                    else:
                        self.assertIsNone(current)
                ambiguous = adjust(batch, first, published_from_ms=start - 1)
                with self.assertRaisesRegex(InputError, "ambiguous-publication-cutoff"):
                    parent(ambiguous)

        # A new low centered at 13 confirms at the exact start of departure.
        # Freeze the known P, then retire the parent on its now mixed context.
        newest = adjust(adjust(adjust(bars, 10, low=930), 11, low=960), 13, low=910)
        for group in (newest, reflect(newest)):
            signal = parent(group)
            self.assertEqual(signal.p.center.slot, 10)
            self.assertFalse(intact(signal, group))
        # A later continuation pivot confirmed before departure puts K last.
        wrong = adjust(bars, 12, high=1210)
        for group in (wrong, reflect(wrong)):
            self.assertIsNone(parent(group))

        # Exactly 120 usable bars at departure preserve the first pivot.
        # Its left neighbor has then rolled out at separation.
        for first_base in (119, 120):
            fill = tuple(candle(i, (1000, 1090, 970, 1000)) for i in range(14, first_base))
            base = tuple(candle(i, (b.open, b.high, b.low, b.close))
                         for i, b in enumerate(bars[-4:], first_base))
            for transform in (tuple, reflect):
                group = transform(bars[:14] + fill + base)
                setup = parent(group)
                self.assertEqual(setup is None, first_base == 120)
                if setup:
                    self.assertFalse(intact(setup, group))

    def test_g04_first_close(self):
        for close in (1199, 1200, 1201):
            bars = adjust(example(), 16, close=close)
            for group in (bars, reflect(bars)):
                self.assertIsNotNone(zone(group))
                self.assertEqual(parent(group) is not None, close > 1200)
            # Late proof of an intervening wick, tie or earlier break.
            early_p = adjust(adjust(example(), 10, low=930), 11, low=960)
            previous = adjust(early_p, 13, high=1210, close=close)
            delayed = tuple(replace(b, order=17, published_ms=previous[16].end_ms)
                            if 13 <= b.slot <= 15 else b for b in previous)
            for group in (delayed, reflect(delayed)):
                self.assertEqual(parent(group) is None, close > 1200)
        for edge in (1200, 1201):
            at_k = adjust(adjust(example(), 14, high=edge), 16, high=1340, close=1320)
            at_k = adjust(at_k, 17, low=1220)
            for group in (at_k, reflect(at_k)):
                self.assertIsNotNone(zone(group))
                self.assertIsNone(parent(group))

    def test_g05_shared_width_and_launch(self):
        bars = example()
        for overlap in (0, 1):
            doji = adjust(bars, 14, open=1060, close=1060, low=1060-overlap)
            for group in (doji, reflect(doji)):
                self.assertEqual(zone(group) is not None, overlap == 1)
        flat = adjust(bars, 14, high=1010, low=1010, open=1010)
        for group in (flat, reflect(flat)):
            self.assertIsNone(zone(group))
        for opening in (979, 980, 1080, 1081):
            trial = adjust(bars, 16, open=opening, low=979)
            for group in (trial, reflect(trial)):
                self.assertEqual(zone(group) is not None, opening in (980, 1080))

    def test_g06_departure_and_separation(self):
        for body in (99, 100):
            for gap in (-1, 0, 1):
                bars = adjust(adjust(example(), 16, close=1030 + body), 17, low=1080 + gap)
                for group in (bars, reflect(bars)):
                    self.assertEqual(zone(group) is not None, body == 100 and gap == 1)
        at_edge = adjust(example(), 16, open=980, low=980, close=1080)
        for group in (at_edge, reflect(at_edge)):
            self.assertIsNone(zone(group))

    def test_g07_touch_before_publication(self):
        bars = adjust(example(), 17, published_ms=18 * H4 + 400)
        for group, sign in ((bars, 1), (reflect(bars), -1)):
            area = zone(group)
            end = area.end_ms
            start = (bid(1, end - 1, area.near), bid(2, end, area.near + 25 * sign),
                     replace(bid(3, end + 1, area.near), tradeable=False))
            self.assertIsNone(first_touch(area, start))
            contact = bid(4, end + 2, area.near)
            jump = bid(5, end + 2, area.far - sign)
            self.assertEqual(first_touch(area, start + (contact, jump)), contact)
            self.assertEqual(first_touch(area, start + (jump,)), jump)
            self.assertEqual(first_touch(area, (bid(1, end, area.near),)).source_ms, end)
            crossing = replace(contact, source_error_ms=3, receipt_ms=end + 5)
            with self.assertRaisesRegex(InputError, "ambiguous-zone-touch"):
                first_touch(area, (crossing,))

    def test_g08_opposite_target_before_room(self):
        for transform, mark in ((tuple, 1280), (reflect, 1120)):
            setup = parent(transform(example()))
            near = zone(transform(daily(1281)))
            far = zone(transform(daily(1600)))
            same = zone(transform(reflect(daily(1281))))
            equal = zone(transform(daily(1280)))
            now = setup.zone.end_ms + 3000
            q = bid(2, now, mark)
            choices = (same, far, equal, near)
            self.assertEqual(destination(setup, mark, choices, (q,)), near)
            for goal, expected in ((near, "room"), (far, "")):
                _, reason = prices("JEA-A", "base", q, origin=1, side=setup.zone.side,
                                   anchor=setup.zone.far, limit=setup.zone.near, target=goal.near)
                self.assertEqual(reason, expected)
            touched = (bid(1, now - 1, near.near), q)
            self.assertEqual(destination(setup, mark, choices, touched), far)
            self.assertIsNone(destination(setup, mark, (near,), touched))
            # Independently inject tied eligible catalog entries to inspect
            # the tie-break in isolation from their earlier visit history.
            later = zone(transform(daily(1281, 1)))
            other = zone(transform(adjust(daily(1281, 1), 3, close=1202)))
            self.assertEqual(destination(setup, mark, (near, later), (q,)), later)
            for pair in ((later, other), (other, later)):
                chosen = destination(setup, mark, pair, (q,))
                self.assertEqual(chosen.key, min(later.key, other.key))

    def test_parent_maintenance_and_protected_close(self):
        for transform in (tuple, reflect):
            setup = parent(transform(example()))
            self.assertTrue(intact(setup, transform(example())))
            for close in (929, 930):
                bars = example() + (candle(18, (1100, 1120, 920, close)),)
                self.assertEqual(intact(setup, transform(bars)), close == 930)
            # A new high can come last. A later, lower pivot low loses trend
            # even though every close respected the original protected level.
            bars = example() + tuple(candle(i, (1100, 1120, 920 if i == 20 else 970, 1000))
                                     for i in range(18, 23))
            self.assertTrue(intact(setup, transform(bars[:-1])))
            self.assertFalse(intact(setup, transform(bars)))

    def test_consecutive_formation_and_provenance(self):
        bars = example()
        self.assertIsNone(zone(bars[-3:]))
        self.assertIsNone(zone(adjust(bars, 17, slot=19)))
        self.assertIsNone(zone(adjust(bars, 17, start_ms=bars[-1].start_ms + 1)))
        self.assertNotEqual(zone(bars).key, zone(adjust(bars, 17, prefix_digest="changed")).key)
        with self.assertRaisesRegex(InputError, "mixed-zone-history"):
            zone(adjust(bars, 17, symbol="GBPUSD"))
        gap = adjust(daily(1600), 3, start_ms=-DAY, end_ms=0, published_ms=0)
        self.assertEqual(zone(gap).near, 1600)
        self.assertIsNone(zone(adjust(gap, 3, slot=5)))
