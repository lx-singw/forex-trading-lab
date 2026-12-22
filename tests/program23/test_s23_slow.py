"""S23. Freeze the preceding seven M10 candles before examining the first visit."""

from copy import deepcopy
from dataclasses import replace
from functools import lru_cache
import unittest

from forex_demo_lab.program23.chart import Chart
from forex_demo_lab.program23.expansion import Candidate
from forex_demo_lab.program23.jea_slow import Register, nested_reason

from .slow_tapes import (APPROACH, BASE, BASES, D, E, END, ENTRY, HOUR, M10, START,
                         T, TURN, fixture)


def new(panel):
    return Chart(panel.sessions, ("H4", "H1", "M10"), known_ms=panel.known_ms), Register(panel)


@lru_cache(maxsize=2)
def prefix(short):
    panel, tape = fixture(short=short)
    chart, register = new(panel)
    history = tuple(e for e in tape if e.receipt_ms < START)
    for e in history:
        if register.observe(chart.push(e)):
            raise AssertionError("warm-up opportunity")
    return panel, history, chart, register


def observe(*, short=True, **options):
    panel, tape = fixture(short=short, **options)
    before, history, chart, register = prefix(short)
    if panel == before and history == tape[:len(history)]:
        chart, register = deepcopy((chart, register))
        tape = tape[len(history):]
    else:
        chart, register = new(panel)
    events = []
    for e in tape:
        events.extend(register.observe(chart.push(e)))
    chart.require_complete()
    register.require_complete()
    return tuple(p for p in events if p.parent.zone.end_ms == E)


def decision(**options):
    terminal, = (p for p in observe(**options) if p.terminal)
    return terminal


class SlowTests(unittest.TestCase):
    @classmethod
    def tearDownClass(cls):
        prefix.cache_clear()

    def rejected(self, reason, **kwargs):
        item = decision(**kwargs)
        self.assertEqual(item.reason, reason)
        self.assertIsNone(item.proposal())
        return item

    def test_c01_seven_close_short_shelf_and_single_first_contact(self):
        arm, touch, swept, turn = observe()
        self.assertEqual(len({p.key for p in (arm, touch, swept, turn)}), 1)
        self.assertEqual((arm.parent.k.level, arm.parent.p.level), (BASE + 1170, BASE + 1500))
        self.assertEqual((arm.parent.zone.near, arm.parent.zone.far), (BASE + 1300, BASE + 1430))
        self.assertEqual((arm.nested.near, arm.nested.far), (BASE + 1320, BASE + 1360))
        self.assertEqual((arm.nested.bars[0].start_ms, arm.nested.end_ms), (D - 2 * M10, D + 2 * M10))
        self.assertEqual(arm.target.near, BASE + 800)
        self.assertIsNone(arm.contact)
        self.assertEqual(touch.contact.source_ms, T + 10000)
        self.assertIsNone(touch.shelf)
        shelf = swept.shelf
        self.assertEqual([b.close - BASE for b in shelf.bars],
                         [1120, 1170, 1220, 1260, 1270, 1275, 1280])
        self.assertEqual((shelf.e, shelf.f, shelf.w), (140, 20, 42))
        self.assertEqual((shelf.j, shelf.k, shelf.touches), (BASE + 1292, BASE + 1250, 3))
        self.assertEqual((shelf.movement, shelf.duration_ms), (160, 7 * M10))
        self.assertEqual(shelf.total_range, sum(b[1] - b[2] for b in APPROACH))
        self.assertEqual(shelf.spreads, (10,) * 28)
        self.assertEqual((turn.shelf, turn.t), (swept.shelf, swept.t))
        self.assertIsNone(swept.proposal())
        self.assertEqual(turn.c.end_ms, END)
        signal = turn.proposal()
        self.assertEqual((signal.anchor, signal.target, signal.side),
                         (BASE + 1360, BASE + 800, "sell"))
        self.assertEqual((signal.watch_ms, signal.expires_ms), (END, END + M10))

    def test_c02_recompute_all_magnitudes_on_reflected_bids(self):
        buy = decision(short=False)
        self.assertEqual([b.close - BASE for b in buy.shelf.bars],
                         [1280, 1230, 1180, 1140, 1130, 1125, 1120])
        self.assertEqual((buy.shelf.e, buy.shelf.f, buy.shelf.w), (140, 20, 42))
        self.assertEqual((buy.shelf.j, buy.shelf.k, buy.extreme),
                         (BASE + 1108, BASE + 1150, BASE + 1052))
        self.assertEqual((buy.nested.far, buy.nested.near), (BASE + 1040, BASE + 1080))
        signal = buy.proposal()
        self.assertEqual((signal.anchor, signal.target, signal.side),
                         (BASE + 1040, BASE + 1600, "buy"))

    def test_c03_unique_refinement_and_no_repair_after_parent_only_contact(self):
        # Correctly aggregated M10 base wicks always lie inside the H1 base.
        # Exercise an inconsistent rectangle and wrong hour at the validator.
        arm = observe()[0]
        area, child = arm.parent.zone, arm.nested
        self.assertEqual(nested_reason(area, replace(child, far=area.far + 1)), "outside-parent")
        self.assertEqual(nested_reason(area, replace(child, near=area.near - 1)), "outside-parent")
        b = child.bars[-1]
        late = replace(b, start_ms=b.start_ms + HOUR, end_ms=b.end_ms + HOUR,
                       published_ms=b.published_ms + HOUR, published_from_ms=b.earliest_ms + HOUR)
        moved = (*child.bars[:-1], late)
        self.assertEqual(nested_reason(area, replace(child, bars=moved)), "wrong-nesting-hour")
        self.rejected("no-nested-zone", nested=(*BASES[:3], (1250, 1320, 1210, 1240)))
        failed = self.rejected("parent-only", sweep=(1280, 1319, 1270, 1284),
                               turns=((1284, 1348, 1270, 1284), TURN))
        self.assertEqual(failed.t.start_ms, T)
        self.assertEqual(failed.contact.bid, BASE + 1319)

    def test_c04_slowing_and_width_bounds_independently(self):
        for first, middle, last, reason in (
                (1260, 1260, 1280, "no-progress"),
                (1120, 1260, 1259, "no-slowdown"),
                (1120, 1260, 1260, ""),
                (1154, 1238, 1280, ""),
                (1154, 1238, 1281, "no-slowdown"),
                (1176, 1260, 1280, ""),
                (1177, 1260, 1280, "shelf-width")):
            with self.subTest(first=first, middle=middle, last=last):
                early = (first, first + 1, first - 1, first)
                changes = (early, *APPROACH[1:3], (1220, 1265, 1215, middle),
                           *APPROACH[4:6], (1275, 1291, 1250, last))
                path = decision(approach=changes)
                self.assertEqual((path.shelf.e, path.shelf.f, path.shelf.w),
                                 (middle - first, last - middle, 42))
                self.assertEqual(path.reason, reason)
                self.assertEqual(bool(path.proposal()), not reason)

    def test_c05_first_excursion_shelf_and_both_edges(self):
        isolated = ((T - 3 * M10 + 10000, 1289, 10), (T - M10 + 10000, 1289, 10))
        self.rejected("isolated-extreme", overrides=isolated)
        # An equal high does not even enter the H1 interval.
        no_visit = decision(sweep=(1280, 1292, 1270, 1284))
        self.assertFalse(no_visit.contact or no_visit.proposal())
        for close in (1292, 1250):
            self.rejected("no-reclaim", sweep=(1280, 1348, 1250, close))
        self.rejected("both-edges", sweep=(1280, 1348, 1249, 1284))
        early = self.rejected("extended-sweep", turns=((1284, 1349, 1260, 1280), TURN))
        failed = self.rejected("extended-sweep", turns=((1284, 1349, 1220, 1232),))
        good = decision(turns=((1284, 1348, 1220, 1232),))
        self.assertTrue(good.proposal())
        self.assertEqual((early.shelf, failed.shelf), (good.shelf, good.shelf))
        self.rejected("lost-shelf", turns=((1284, 1320, 1260, 1292), TURN))

    def test_c06_first_break_body_and_deadline_and_stale_return(self):
        weak = (1284, 1290, 1220, 1248)
        wait = (1284, 1290, 1250, 1250)
        self.rejected("weak-reversal", turns=(weak, TURN))
        third = decision(turns=(wait, wait, TURN))
        self.assertEqual(third.c.start_ms, T + 3 * M10)
        self.assertIsNotNone(third.proposal())
        self.rejected("turn-expired", turns=(wait, wait, wait, TURN))
        exact = decision(turns=((1284, 1290, 1220, 1242),))
        self.assertEqual(exact.c.open - exact.c.close, exact.shelf.w)
        self.assertIsNotNone(exact.proposal())
        panel, tape = fixture(overrides=((ENTRY, 1251, 10), (ENTRY + 1, 1230, 10)))
        cell = Candidate(panel, "JEA-C", "base")
        rows = [cell.push(q) for q in tape]
        self.assertEqual([r.veto for r in rows if r.veto], ["stale-shelf"])
        self.assertEqual(sum(len(r.execution.signals) for r in rows), 1)
        self.assertFalse(any(r.execution.fills for r in rows))
        self.assertEqual(cell.finish().cash, 10000)

    def test_delayed_last_predecessor_keeps_all_seven_original_slots(self):
        # Tied publications run H1 first. A newly released refinement would
        # arrive too late. A close through P vetoes the concurrent M10 turn.
        late = self.rejected("no-nested-zone", suppress=tuple(range(D + 2 * M10, E, M10)))
        self.assertIsNone(late.nested)
        lost = self.rejected("lost-direction", turns=((1284, 1501, 1220, 1501),))
        self.assertIsNone(lost.c)
        # The last predecessor may explicitly share the proof of t.
        delayed = decision(suppress=(T,))
        self.assertEqual(delayed.shelf.bars[-1].end_ms, T)
        self.assertEqual(delayed.shelf.bars[-1].order, delayed.t.order)
        self.assertEqual(delayed.shelf.e, 140)
        self.assertEqual(delayed.shelf.f, 20)
        self.assertIsNotNone(delayed.proposal())

    def test_earliest_parent_contact_and_prior_spending(self):
        self.rejected("spent-parent", overrides=((E + 1, 1300, 10),))
        self.rejected("contact-before-monitoring", overrides=((E + 101, 1300, 10),))
        self.rejected("spent-nested", overrides=((D + 3 * M10, 1320, 10),))
        self.rejected("target-spent", overrides=((E + 200, 800, 10),))

    def test_jump_and_larger_protective_extreme(self):
        self.rejected("jump-through-parent", sweep=(1280, 1431, 1270, 1284))
        self.rejected("jump-through-nested", sweep=(1280, 1361, 1270, 1284))
        for short, anchor in ((True, 1375), (False, 1025)):
            path = decision(short=short, overrides=((T + 11000, 1375, 10),))
            self.assertEqual(path.proposal().anchor, BASE + anchor)
            self.assertEqual(path.extreme, path.anchor)
