"""S24. The first H4 return fixes the failure bar and the earlier opposite pivot."""

from copy import deepcopy
from dataclasses import replace
from functools import lru_cache
import unittest

from forex_demo_lab.program23.chart import Chart
from forex_demo_lab.program23.events import Watermark
from forex_demo_lab.program23.mayne_failure import Failure, Register
from forex_demo_lab.program23.mayne_shift import strength
from forex_demo_lab.program23.pivots import first_visit

from .failure_tapes import BASE, END, F, H4, HOUR, J, M5, WIDE, fixture


def new(panel):
    return (Chart(panel.sessions, ("H4", "M15", "M5"), known_ms=panel.known_ms),
            Register(panel))


@lru_cache(maxsize=2)
def prefix(short):
    panel, tape = fixture(short=short)
    early = tuple(e for e in tape if e.receipt_ms < F - H4)
    chart, register = new(panel)
    for e in early:
        if any(isinstance(p, Failure) for p in register.observe(chart.push(e))):
            raise AssertionError("unexpected prior return")
    return panel, early, chart, register


def observe(*, short=True, publication=None, batch=False, **options):
    panel, tape = fixture(short=short, outcome="miss", **options)
    if publication is not None or batch:
        events = []
        for e in tape:
            if type(e) is Watermark:
                if publication is not None and e.until_ms == F - H4:
                    e = replace(e, receipt_ms=publication)
                if batch and F <= e.until_ms < END:
                    continue
            events.append(e)
        events.sort(key=lambda e: (e.receipt_ms, e.order))
        tape = tuple(replace(e, order=i, seq=i) for i, e in enumerate(events, 1))
    before, early, chart, register = prefix(short)
    if before == panel and early == tape[:len(early)]:
        chart, register = deepcopy((chart, register))
        tape = tape[len(early):]
    else:
        chart, register = new(panel)
    paths = []
    for e in tape:
        for item in register.observe(chart.push(e)):
            if isinstance(item, Failure) and item.origin.j.start_ms == J:
                paths.append(item)
    chart.require_complete()
    register.require_complete()
    final, = (p for p in paths if p.terminal)
    if final is not paths[-1] or any(p.proposal() for p in paths[:-1]):
        raise AssertionError("repeated or premature failure")
    return paths, register


def decision(**options):
    return observe(**options)[0][-1]


class FailureTests(unittest.TestCase):
    @classmethod
    def tearDownClass(cls):
        prefix.cache_clear()

    def rejected(self, item, reason):
        self.assertEqual(item.reason, reason)
        self.assertIsNone(item.proposal())

    def test_c01_close_on_far_edge_fails_even_with_strong_displacement(self):
        for short in (True, False):
            tie = decision(short=short, failure=(1520, 1540, 1120, 1150))
            self.assertEqual(tie.f.close, tie.limit)
            self.assertFalse(tie.strength.reason)
            self.rejected(tie, "no-failure")
            through = decision(short=short, failure=(1520, 1540, 1120, 1149))
            self.assertEqual(through.origin, tie.origin)
            self.assertEqual((through.f.close - through.limit) * through.sign, 1)
            self.assertEqual(through.proposal().limit, tie.limit)

    def test_c02_first_close_inside_consumes_even_with_a_later_full_break(self):
        later = tuple((END + i * HOUR, p, 10) for i, p in enumerate(WIDE))
        later += ((END + H4 - M5, WIDE[-1], 10),)
        for short in (True, False):
            paths, reg = observe(short=short, failure=(1520, 1540, 1180, 1200), overrides=later)
            item = paths[-1]
            self.rejected(item, "no-failure")
            self.assertEqual(item.f.start_ms, F)
            self.assertTrue((item.f.close - item.limit) * item.sign < 0)
            through = tuple(b for b in reg.bars if b.start_ms <= END)
            second = through[-1]
            self.assertEqual(second.start_ms, END)
            self.assertLess((second.open - item.anchor) * item.sign, 0)
            self.assertGreater((second.close - item.limit) * item.sign, 0)
            self.assertFalse(strength(through, item.side).reason)
            self.assertEqual(len(paths), 2)

    def test_c03_jump_from_the_original_side_requires_a_later_full_proof(self):
        for short in (True, False):
            for opening in (1100, 1380):
                bad = decision(short=short, failure=(opening, 1540, 930, 980))
                self.assertEqual(bad.origin.contact.source_ms, F)
                self.rejected(bad, "failure-open")
            paths, _ = observe(short=short, failure=WIDE, proof=1000)
            watch, final = paths
            self.assertIsNone(watch.f)
            q = watch.origin.contact
            self.assertEqual(q.source_ms, F + 2 * HOUR)
            self.assertGreater((q.bid - watch.limit) * watch.sign, 0)
            self.assertEqual((watch.t2, watch.origin), (final.t2, final.origin))
            self.assertEqual((final.f.start_ms, final.f.published_ms), (F, END + 1000))
            self.assertGreater(final.f.order, q.order)
            signal = final.proposal()
            self.assertEqual((signal.frame, signal.watch_ms, signal.expires_ms),
                             ("H4", END, END + 6 * H4))
            self.assertEqual((signal.side, signal.limit - BASE, signal.anchor - BASE),
                             ("sell", 1150, 1380) if short else ("buy", 1850, 1620))

    def test_c04_isolate_body_median_range_share_and_close_location(self):
        for short in (True, False):
            for boundary, weaker, reason in (
                    ((1381, 1382, 1120, 1126), (1381, 1382, 1120, 1127), "weak-body"),
                    ((1520, 1880, 980, 980), (1520, 1881, 980, 980), "body-share"),
                    ((1520, 1540, 820, 1000), (1520, 1540, 819, 1000), "close-location")):
                with self.subTest(short=short, threshold=reason):
                    yes = decision(short=short, failure=boundary)
                    no = decision(short=short, failure=weaker)
                    self.assertEqual((yes.strength.median, no.strength.median), (170, 170))
                    self.assertIsNotNone(yes.proposal())
                    self.rejected(no, reason)
            wick = decision(short=short, failure=(1560, 1560, 1120, 1200))
            extreme = wick.f.low if short else wick.f.high
            self.assertGreater((extreme - wick.limit) * wick.sign, 0)
            self.assertFalse(wick.strength.reason)
            self.rejected(wick, "no-failure")

    def test_c05_target_touch_in_f_cannot_promote_the_farther_surviving_pivot(self):
        for short in (True, False):
            paths, reg = observe(short=short, failure=(1520, 1540, 500, 560))
            watch, failed = paths
            self.assertEqual(watch.t2, watch.origin.r)
            self.assertEqual(failed.t2, watch.t2)
            self.assertFalse(failed.strength.reason)
            self.rejected(failed, "t2-spent")
            other = watch.origin.previous
            self.assertEqual((watch.target - BASE, other.level - BASE),
                             (500, 350) if short else (2500, 2650))
            self.assertIsNone(first_visit(other, reg.quotes, before_ms=END))
            touched = first_visit(watch.t2, reg.quotes, before_ms=END)
            self.assertEqual((touched.bid, touched.source_ms), (watch.target, F + 2 * HOUR))
            saved = decision(short=short, failure=(1520, 1540, 501, 560))
            self.assertEqual(saved.proposal().target, watch.target)

    def test_original_target_must_also_survive_after_contact(self):
        for short in (True, False):
            item = decision(short=short, failure=(2100, 2200, 930, 980),
                            overrides=((F + 2 * HOUR + 20000, 2500, 10),))
            self.assertEqual(item.origin.contact.source_ms, F + 2 * HOUR)
            self.assertFalse(item.strength.reason)
            self.assertEqual(item.origin.target, item.f.high if short else item.f.low)
            self.rejected(item, "target-spent")

    def test_map_must_be_known_before_f_opens_even_when_contact_is_hours_later(self):
        for delta in (-1, 0, 1):
            item = decision(publication=F + delta)
            self.assertEqual(item.origin.published_ms, F + delta)
            self.assertEqual(item.origin.contact.source_ms, F + 2 * HOUR)
            if delta < 0:
                self.assertIsNotNone(item.proposal())
            else:
                self.rejected(item, "late-target")

    def test_ten_predecessors_stay_fixed_even_when_the_last_publishes_with_f(self):
        ordinary = decision()
        paths, reg = observe(batch=True)
        watch, released = paths
        self.assertEqual((watch.t2, released.strength), (ordinary.t2, ordinary.strength))
        previous, = (b for b in reg.bars if b.end_ms == F)
        self.assertEqual(previous.order, released.f.order)
        self.assertEqual((released.strength.median, released.strength.body), (170, 540))
        self.assertEqual(released.proposal().watch_ms, END)

    def test_nearest_opposite_swing_known_only_after_j_can_be_the_new_target(self):
        # Move R one bar earlier. The later pivot at 1100 is confirmed after
        # J starts, in time for F. It cannot replace R in the original map.
        edits = tuple((J + i * H4 + 2 * HOUR + k * M5, bid, 10)
                      for i, bid in ((-4, 500), (-3, 1200)) for k in range(12))
        for short in (True, False):
            item = decision(short=short, overrides=edits, failure=(1520, 1540, 1110, 1120))
            self.assertEqual((item.origin.r.level - BASE, item.target - BASE),
                             (500, 1100) if short else (2500, 1900))
            self.assertEqual(item.t2.center.start_ms, J - 2 * H4)
            self.assertTrue(J < item.t2.published_ms < F)
            self.assertEqual(item.proposal().target, item.target)

    def test_fortieth_center_is_eligible_but_the_prior_one_has_aged_out(self):
        # R itself forms the block, so its price equals the proposed entry.
        # Only the earlier low can be T2. Keep it visible for choosing H/R
        # in both versions, then age it by one eligible bar at the F cutoff.
        bars = {-9: (1200,) * 4, -8: (1200,) * 4, -7: (1200,) * 4,
                -3: (1360, 1380, 1150, 1200), -2: (1220, 1380, 1160, 1350),
                -1: (1290, 1380, 1165, 1350)}
        edits = tuple((J + i * H4 + j * M5, candle[j // 12], 10)
                      for i, candle in bars.items() for j in range(48))
        for offset, count in ((51, 40), (52, 41)):
            paths, reg = observe(overrides=edits + ((J - offset * H4 + HOUR, 350, 10),))
            item = paths[-1]
            pivot = item.origin.previous
            self.assertEqual(sum(b.slot >= pivot.center.slot and b.known_before(F)
                                 for b in reg.bars), count)
            self.assertEqual(item.limit, item.origin.r.level)
            if count == 40:
                self.assertEqual(item.t2, pivot)
                self.assertEqual(item.proposal().target, BASE + 350)
            else:
                self.assertIsNone(item.t2)
                self.rejected(item, "no-t2")
