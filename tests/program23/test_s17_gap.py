"""S17 H1 geometry, ordered freshness and fixed priority on S06 New York tape."""

from dataclasses import replace
from functools import lru_cache
import unittest

from forex_demo_lab.program23 import InputError, Quote
from forex_demo_lab.program23.chart import Chart
from forex_demo_lab.program23.ict_morning import freeze
from forex_demo_lab.program23.ict_plan import daily, gap
from forex_demo_lab.program23.turtle_gap import _nearest, select

from .turtle_tapes import BASE, DAY, M5, OPEN, RAID, at, fixture, midnight


@lru_cache(maxsize=12)
def snapshot(short=False, changes=()):
    study, tape = fixture(short=short, overrides=tuple((t, price, 10) for t, price in changes))
    chart = Chart(study.sessions, ("H1", "M5"), known_ms=study.known_ms)
    hours, candles, bids = [], [], []
    for event in tape:
        if event.receipt_ms > midnight() + RAID + 3 * M5 + 1000:
            break
        if type(event) is Quote and event.tradeable:
            bids.append(event)
        for bar in chart.push(event).bars:
            (hours if bar.frame == "H1" else candles).append(bar)
    plan = daily(DAY, study.sessions, (), tuple(candles))
    morning = freeze(plan, tuple(candles), tuple(bids))
    return morning, tuple(hours), tuple(bids), tuple(candles)


def triple(start, rows):
    return tuple((at(start + i, 15 * j), bid)
                 for i, candle in enumerate(rows) for j, bid in enumerate(candle))


EARLY = triple(-3, ((970, 990, 920, 940), (940, 1100, 930, 1080), (1080, 1090, 1040, 1080)))
TIE = triple(3, ((1130, 1199, 1110, 1190),)) + ((at(5), 1200), (at(5, 5), 1280))


class GapTests(unittest.TestCase):
    @classmethod
    def tearDownClass(cls):
        snapshot.cache_clear()

    def test_g01_first_post_formation_touch_spends_despite_new_m5_gap(self):
        for short in (False, True):
            for bid in (1200, 1199, 1120):
                m, h, q, bars = snapshot(short, ((at(5), bid), (at(5, 5), 1280)))
                result = select(m, h, q)
                self.assertFalse(m.reason)
                self.assertEqual((result.reason, result.gap), ("no-fresh-gap", None))
                spent, = (c for c in result.candidates if c.reason == "spent")
                self.assertEqual(spent.touch.source_ms, spent.gap.end_ms)
                self.assertLess(spent.touch.order, spent.gap.bars[-1].order)
                self.assertEqual(gap(bars).side, m.plan.side)
                # New M5 evidence cannot change the old hourly map.
                pre_open = tuple(t for t in q if t.source_ms < midnight() + OPEN)
                self.assertEqual(result, select(m, h, pre_open))
            m, h, q, bars = snapshot(short, ((at(3, 45), 1130), (at(4, 45), 1250)))
            self.assertEqual(gap(bars).side, m.plan.side)
            only_new = select(m, h, q)
            self.assertEqual((only_new.gap, only_new.candidates), (None, ()))

    def test_g02_nearest_latest_tie_and_no_substitution(self):
        for short in (False, True):
            m, h, q, _ = snapshot(short, EARLY + ((OPEN, 1030),))
            result = select(m, h, q)
            choices = tuple(c for c in result.candidates if not c.reason)
            far, middle, nearest = choices
            self.assertEqual(far.gap.end_ms, midnight())
            self.assertEqual(result.gap, nearest.gap)
            self.assertEqual(abs(m.j - nearest.gap.near), 20)
            self.assertEqual(_nearest(m.j, reversed(choices)), nearest)
            contact = next(x for x in q if x.source_ms == midnight() + OPEN)
            # This post-cutoff jump skips the selected gap and lands inside
            # the more distant one. Neither the area nor its stop can move.
            sign = -1 if short else 1
            self.assertLess(sign * (contact.bid - nearest.gap.far), 0)
            self.assertLess(sign * (contact.bid - middle.gap.far), 0)
            self.assertLess(sign * (contact.bid - far.gap.near), 0)
            self.assertGreater(sign * (contact.bid - far.gap.far), 0)
            self.assertEqual(select(m, h, tuple(x for x in q if x.order < contact.order)), result)

            # On a coherent tape, a later equal near edge inherently touches
            # the older one. Isolate the ordering rule as well as that veto.
            tied = select(*snapshot(short, TIE)[:3])
            older, newer = tied.candidates
            self.assertEqual((older.reason, newer.reason), ("spent", ""))
            self.assertEqual(older.gap.near, newer.gap.near)
            self.assertEqual(older.touch.bid, newer.gap.near)
            self.assertEqual(tied.gap, newer.gap)
            self.assertEqual(tied.gap.end_ms, midnight() + at(6))
            possible = replace(older, reason="", touch=None)
            self.assertEqual(_nearest(m.j, (possible, newer)), newer)
            self.assertEqual(_nearest(m.j, (newer, possible)), newer)

    def test_same_bid_definition_and_far_edge_protection(self):
        for short in (False, True):
            m, h, q, _ = snapshot(short)
            result = select(m, h, q)
            chosen = result.gap
            near, far = (1800, 1850) if short else (1200, 1150)
            self.assertEqual((chosen.side, chosen.near, chosen.far, chosen.anchor),
                             (m.plan.side, BASE + near, BASE + far, BASE + far))
            self.assertEqual(chosen.bars[-1].published_ms, midnight() + at(5) + 1000)
            self.assertEqual(chosen.end_ms, midnight() + at(5))
            self.assertTrue(any(x.bid == chosen.near and chosen.bars[-1].start_ms <= x.source_ms
                                < chosen.end_ms for x in q))
            self.assertEqual(result.candidates[-1].reason, "not-beyond-j")
            hours = tuple(b for b in h if b.end_ms <= midnight() + at(6))
            self.assertEqual(result, select(m, hours, q))
            tied = select(*snapshot(short, ((at(4, 30), 1220),))[:3])
            self.assertEqual((tied.gap, tied.candidates[0].reason), (None, "not-beyond-j"))

    def test_old_gap_cannot_be_refreshed_by_later_preopen_rebound(self):
        change = ((at(5, 50), 1200), (at(5, 55), 1280))
        m, h, q, _ = snapshot(False, change)
        result = select(m, h, q)
        self.assertEqual(result.reason, "no-fresh-gap")
        self.assertEqual(result.candidates[0].touch.source_ms, midnight() + at(5, 50))
        self.assertEqual(result.candidates[0].touch.bid, BASE + 1200)

    def test_strict_half_closed_outer_edge_and_one_point_area(self):
        m, h, q, _ = snapshot()
        for low, expected in ((400, "outside-half"), (401, ""), (1150, ""), (1151, "outside-half")):
            # Change only the prior interval for this geometry witness.
            low_bar = replace(m.plan.low_bar, low=BASE + low, open=BASE + low,
                              close=BASE + low, high=BASE + low)
            plan = replace(m.plan, low_bar=low_bar)
            result = select(replace(m, plan=plan), h, q)
            self.assertEqual(result.candidates[0].reason, expected)
            self.assertEqual(result.gap is None, bool(expected))
        tied = select(*snapshot(False, TIE)[:3])
        self.assertEqual(tied.gap.near - tied.gap.far, 1)

    def test_directional_middle_and_strict_wicks(self):
        m, h, q, _ = snapshot()
        for hour, updates in ((3, {"close": BASE + 1130}), (3, {"close": BASE + 1129}),
                              (2, {"high": BASE + 1200})):
            test = tuple(replace(b, **updates) if b.start_ms == midnight() + at(hour) else b
                         for b in h)
            self.assertIsNone(select(m, test, q).gap)

    def test_publication_cutoff_and_unsupported_proof_order(self):
        # Triple ends at 23:00 and 07:00 are outside. The latter would
        # otherwise offer a nearer eligible edge at 1210.
        early = tuple((t - at(1), price) for t, price in EARLY)
        late = triple(4, ((1150, 1199, 1120, 1150), (1150, 1220, 1150, 1210),
                          (1210, 1250, 1210, 1240)))
        inside = select(*snapshot(False, early + late)[:3])
        self.assertEqual([c.gap.end_ms - midnight() for c in inside.candidates], [at(4)])
        self.assertEqual(inside.gap.near, BASE + 1110)
        m, h, q, _ = snapshot(False, TIE)
        opening = midnight() + OPEN
        first = midnight() + at(-3)
        group = tuple(b for b in h if first <= b.start_ms < midnight() + at(6))
        end = group[-1]
        for delay, ok in ((-1, True), (0, False), (1, False)):
            last = replace(end, published_from_ms=None, published_ms=opening + delay)
            found = select(m, group[:-1] + (last,), q)
            self.assertEqual(bool(found.gap), ok)
        uncertain = replace(end, published_from_ms=opening - 1, published_ms=opening)
        with self.assertRaisesRegex(InputError, "ambiguous-publication-cutoff"):
            select(m, group[:-1] + (uncertain,), q)
        for damaged in (group[1:], group[:-1], group[:4] + group[5:],
                        group[:-1] + (replace(end, slot=end.slot + 1),),
                        group[:-1] + (replace(end, definition_digest="wrong"),)):
            with self.assertRaisesRegex(InputError, "incomplete-turtle-hours"):
                select(m, damaged, q)
        with self.assertRaisesRegex(InputError, "inconsistent-turtle-proof"):
            select(m, group[:-1] + (replace(end, order=group[-2].order),), q)
        with self.assertRaisesRegex(InputError, "unordered-turtle-hours"):
            select(m, group[:-1] + (replace(end, order=1),), q)

    def test_unresolved_preopen_and_late_veto_preserve_original_choice(self):
        m, h, q, _ = snapshot(False, EARLY)
        opening = midnight() + OPEN
        prior = tuple(x for x in q if x.source_ms < opening)
        old = select(m, h, prior)
        n = prior[-1].order + 1
        # Isolate freshness against an already frozen morning. The late
        # disqualifier cannot promote a farther gap. J is checked separately.
        touch = Quote(seq=n, order=n, source_ms=opening - 1, receipt_ms=opening,
                      bid=BASE + 1200, ask=BASE + 1210)
        result = select(m, h, prior + (touch,))
        self.assertEqual((result.gap, result.reason), (old.gap, "late-touch"))
        with self.assertRaisesRegex(InputError, "ambiguous-ict-boundary"):
            select(m, h, prior + (replace(touch, source_error_ms=1),))
        with self.assertRaisesRegex(InputError, "ambiguous-turtle-touch"):
            select(m, h, prior + (replace(touch, receipt_error_ms=1),))
        with self.assertRaisesRegex(InputError, "missing-turtle-bids"):
            select(m, h, ())
        self.assertEqual(select(replace(m, reason="broken-j"), (), ()).reason, "broken-j")
