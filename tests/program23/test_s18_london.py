"""S18. London direction, range, first failed move and the two publication clocks."""

from dataclasses import replace
from datetime import time, timedelta
from fractions import Fraction
import unittest

from forex_demo_lab.program23.chart import Chart
from forex_demo_lab.program23.events import InputError, Quote, Watermark
from forex_demo_lab.program23.mayne_london import POLICIES, Register

from .london_tapes import BASE, CONFIRM, DAY, M15, OPEN, RAID, RECLAIM, at, fixture, midnight


def play(*, edit=None, day=DAY, **kw):
    study, tape = fixture(day=day, **kw)
    chart = Chart(study.sessions, ("D1", "M15"), known_ms=study.known_ms, holidays=study.holidays)
    register = Register(study)
    paths = []
    for event in tape:
        pub = chart.push(edit(event) if edit else event)
        paths.extend(p for p in register.observe(pub) if p.day == day)
    chart.require_complete()
    register.require_complete()
    return tuple(paths)


def proposals(paths):
    return {policy: s for p in paths for policy in POLICIES if (s := p.proposal(policy))}


class LondonTests(unittest.TestCase):
    def test_e01_weekdays_short_windows_and_unexplained_missing_bucket(self):
        # Both regular days must be present. A close at 00:30 NY cuts
        # through the London overnight range. A later short day also fails.
        prior = DAY - timedelta(days=1)
        cases = ((dict(day=prior), "monday"), (dict(holidays=(prior,)), "exceptional-calendar"),
                 (dict(early_closes=((prior, time(16)),)), "exceptional-calendar"),
                 (dict(early_closes=((DAY, time(12)),)), "exceptional-calendar"),
                 (dict(early_closes=((DAY, time(0, 30)),)), "exceptional-calendar"))
        for changes, reason in cases:
            only, = play(**changes)
            self.assertEqual(only.reason, reason)
            self.assertTrue(only.terminal)
            self.assertIsNone(only.box)

        def empty(q):
            if type(q) is Quote and q.source_ms == midnight() + at(4):
                return replace(q, tradeable=False)
            return q

        with self.assertRaisesRegex(InputError, "empty-open-bucket"):
            play(edit=empty)

    def test_e02_civil_close_and_strict_outer_thirds(self):
        for close, direction in ((1300, None), (1700, None), (1800, "buy"), (1299, "sell")):
            paths = play(reference=(2100, 900, close))
            mapped = paths[1]
            prior = mapped.history[-1]
            self.assertEqual((prior.low, prior.high, prior.last.close),
                             (BASE + 900, BASE + 2100, BASE + close))
            self.assertEqual(prior.last.end_ms, midnight())
            self.assertEqual(mapped.side, direction)
            self.assertEqual(mapped.reason, "" if direction else "neutral")
            if not direction:
                self.assertFalse(proposals(paths))
            elif direction == "buy":
                self.assertEqual({s.side for s in proposals(paths).values()}, {"buy"})

    def test_e03_exact_median_and_quiet_range(self):
        for width, reason in ((450, ""), (451, "wide-range"), (0, "flat-range")):
            paths = play(width=width)
            mapped = paths[1]
            self.assertEqual((mapped.median, mapped.box.width), (900, width))
            self.assertEqual(mapped.box.last.end_ms - mapped.opening.start_ms, 28 * M15)
            self.assertEqual(mapped.reason, reason)
            self.assertEqual(bool(proposals(paths)), not reason)
        # Ten ranges of 899, nine of 900, one of 1200. Do not round 899.5.
        earlier = tuple((midnight(x.span.day) - midnight() + M15, 1899, 10)
                        for x in mapped.history[:10])
        half = play(width=450, overrides=earlier)[1]
        self.assertEqual((half.median, half.reason), (Fraction(1799, 2), "wide-range"))

    def test_twenty_regular_dates_include_friday_to_close_and_skip_exceptions(self):
        missing = DAY - timedelta(days=7)
        paths = play(early_closes=((missing, time(13)),), history=21)
        history = paths[1].history
        self.assertEqual(len(history), 20)
        self.assertNotIn(missing, [r.span.day for r in history])
        self.assertEqual(history[-1].span.day, DAY - timedelta(days=1))
        friday = history[-2].span
        self.assertEqual(friday.day.weekday(), 4)
        self.assertEqual(friday.end_ms - friday.start_ms, at(22))
        self.assertEqual(play(history=19)[0].reason, "insufficient-history")
        self.assertEqual(len(play(history=20)[1].history), 20)

    def test_e04_unpublished_range_loses_first_breach_even_on_delivery_tie(self):
        for lag in (0, 1000):
            lost = play(overrides=((OPEN, 1199, 10),), proofs=((OPEN, lag),))
            path = lost[-1]
            self.assertEqual(path.reason, "breach-before-proof")
            self.assertLess(path.breach.order, path.box.last.order)
            self.assertEqual(path.breach.source_ms, midnight() + OPEN)
            self.assertFalse(proposals(lost))
        # Vary only the timing of proof of the 28th bar. The original
        # adverse tick cannot become a fresh breach when the proof arrives.
        delayed = play(proofs=((OPEN, RAID - OPEN + 121000),))
        self.assertEqual(delayed[-1].reason, "breach-before-proof")
        self.assertEqual(delayed[-1].breach.bid, BASE + 1180)
        self.assertFalse(proposals(delayed))

    def test_late_delivery_cannot_rehabilitate_a_prepublication_breach(self):
        # Proof at 07:00:01. Deliver a strict breach after it, varying only
        # the source clock. The normal later sweep cannot repair an early one.
        start = midnight() + OPEN
        for source in (0, 1000, 1001):
            def lag(q):
                if type(q) is Quote and q.source_ms == start + 1002:
                    return replace(q, source_ms=start + source)
                return q

            paths = play(overrides=((OPEN + 1002, 1199, 10), (OPEN + 1003, 1210, 10)), edit=lag)
            self.assertGreater(paths[-1].breach.order, paths[-1].box.last.order)
            if source <= 1000:
                self.assertEqual(paths[-1].reason, "breach-before-proof")
                self.assertFalse(proposals(paths))
            else:
                self.assertEqual(paths[2].stage, "breach")
                self.assertIn("TM-E0", proposals(paths))

        def uncertain(q):
            if type(q) is Quote and q.source_ms == start + 1002:
                return replace(q, source_ms=start + 1001, source_error_ms=1)
            return q

        with self.assertRaisesRegex(InputError, "ambiguous-readiness"):
            play(overrides=((OPEN + 1002, 1199, 10),), edit=uncertain)

        def uncertain_proof(event):
            if type(event) is Watermark and event.until_ms == start:
                return replace(event, receipt_error_ms=1)
            if type(event) is Quote and event.source_ms == start + 1002:
                return replace(event, source_ms=start + 1000)
            return event

        with self.assertRaisesRegex(InputError, "ambiguous-publication-cutoff"):
            play(overrides=((OPEN + 1002, 1199, 10),), edit=uncertain_proof)

    def test_e05_near_equality_then_reclaim_keeps_target_available_for_decision(self):
        for short in (False, True):
            paths = play(short=short)
            self.assertEqual([p.stage for p in paths], ["plan", "map", "breach", "reclaim", "turn"])
            self.assertEqual(len({p.key for p in paths}), 1)
            p = paths[-1]
            self.assertEqual(p.breach.source_ms, midnight() + RAID + 120000)
            signals = proposals(paths)
            early, later = signals["TM-E0"], signals["TM-E"]
            self.assertEqual(early.expires_ms, midnight() + CONFIRM)
            self.assertEqual(later.expires_ms, midnight() + CONFIRM + M15)
            self.assertEqual(p.turn.start_ms, p.reclaim.end_ms)
            self.assertEqual([x.watch_ms for x in (early, later)], [midnight() + RECLAIM] * 2)
            self.assertEqual((early.anchor, early.target), (later.anchor, later.target))
            self.assertEqual((early.anchor, early.target),
                             (BASE + 1820, BASE + 1400) if short else (BASE + 1180, BASE + 1600))
            # Replay the exact first near touch at 07:00, now at the
            # opposing edge. Its consumption survives a later reclaim.
            spent = play(short=short, overrides=((OPEN, 1600, 10),))
            self.assertEqual(spent[-1].reason, "target-spent")
            self.assertEqual(spent[-1].witness.bid, p.target)
            self.assertFalse(proposals(spent))
            # A new near equality after S is a veto, even before E0 decides.
            retest = play(short=short, overrides=((RECLAIM + 2000, 1200, 10),))
            self.assertEqual(retest[-1].reason, "retested-near")
            self.assertEqual(retest[-1].witness.bid, p.near)
            self.assertEqual(paths[3].veto("TM-E0", retest[-1].witness), "retested-near")
            self.assertEqual(set(proposals(retest)), {"TM-E0"})

    def test_e06_failed_first_bar_exhausts_the_attempt(self):
        for price, why in ((1199, "outside-close"), (1200, "outside-close"), (1600, "both-edges")):
            # A second well-formed false break would be tempting if the
            # first were discarded. It cannot replace the original S.
            changes = ((RAID + 180000, price, 10), (RECLAIM + 60000, 1180, 10),
                       (RECLAIM + 120000, 1210, 10))
            paths = play(overrides=changes)
            self.assertEqual(paths[-1].reason, why)
            self.assertEqual(paths[-1].breach_start_ms, midnight() + RAID)
            self.assertFalse(proposals(paths))
            self.assertEqual(sum(p.stage == "breach" for p in paths), 1)

    def test_e07_strict_close_only_within_two_later_candles(self):
        for short in (False, True):
            tied = ((RECLAIM + 180000, 1230, 10),)
            second = play(short=short, overrides=tied)
            self.assertEqual(second[-1].turn.slot - second[-1].reclaim.slot, 2)
            self.assertEqual(proposals(second)["TM-E"].expires_ms, midnight() + CONFIRM + 2 * M15)
            third = play(short=short, overrides=tied + ((CONFIRM + 60000, 1230, 10),
                                                        (CONFIRM + M15, 1240, 10)))
            self.assertEqual(why := third[-1].reason, "no-turn")
            self.assertEqual((third[-1].skip("TM-E"), third[-1].skip("TM-E0")), (why, ""))
            self.assertEqual(set(proposals(third)), {"TM-E0"})

    def test_retest_and_target_in_publication_lag_precede_new_intents(self):
        for offset in (RECLAIM, CONFIRM):
            for value, reason in ((1200, "retested-near"), (1600, "target-spent")):
                paths = play(overrides=((offset, value, 10),))
                self.assertEqual(paths[-1].reason, reason)
                self.assertEqual(paths[-1].witness.source_ms, midnight() + offset)
                self.assertEqual(set(proposals(paths)), {"TM-E0"} if offset == CONFIRM else set())

    def test_late_control_publication_can_still_supply_a_timely_turn(self):
        def merged(event):
            if type(event) is Watermark and event.until_ms == midnight() + RECLAIM:
                return replace(event, until_ms=midnight() + CONFIRM)
            return event

        paths = play(proofs=((RECLAIM, M15 + 1000),), edit=merged)
        end = paths[-1]
        self.assertEqual(end.reclaim.order, end.turn.order)
        self.assertEqual((end.skip("TM-E0"), end.skip("TM-E")), ("late-reclaim", ""))
        self.assertEqual(set(proposals(paths)), {"TM-E"})
        self.assertEqual(proposals(paths)["TM-E"].expires_ms, midnight() + CONFIRM + M15)

    def test_scheduled_close_or_publication_at_ten_is_too_late(self):
        for changes in (dict(through=at(9, 30)), dict(proofs=((CONFIRM, at(10) - CONFIRM),))):
            paths = play(**changes)
            self.assertEqual(paths[-1].reason, "late-turn")
            self.assertEqual(set(proposals(paths)), {"TM-E0"})
        earlier = play(through=at(9, 15))
        self.assertEqual(proposals(earlier)["TM-E"].expires_ms, midnight() + at(10))
