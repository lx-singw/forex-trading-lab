"""S23. New York E on original bid/ask events, scheduled M15 bars and proofs."""

from dataclasses import replace
from datetime import date
import unittest

from forex_demo_lab.program23.chart import Chart
from forex_demo_lab.program23.events import InputError, Quote, Watermark
from forex_demo_lab.program23.ict_box import Register

from .box_tapes import BASE, BOX, DAY, END, M, M15, OPEN, PREFIX, S, at, fixture, midnight


def observe(*, day=DAY, lag=0, edit=None, **options):
    """Finish all source deliveries even if the opening or first breach failed."""
    study, tape = fixture(day=day, **options)
    chart = Chart(study.sessions, ("D1", "M15", "M5"), known_ms=study.known_ms,
                  holidays=study.holidays)
    reg = Register(study, opening_lag_ms=lag)
    events, bars = [], {}
    for e in tape:
        pub = chart.push(edit(e) if edit else e)
        events.extend(p for p in reg.observe(pub) if p.plan.day == day)
        bars.update((b.start_ms - midnight(day), b) for b in pub.bars if b.frame == "M15")
    chart.require_complete()
    reg.require_complete()
    final, = (p for p in events if p.terminal)
    if final != events[-1]:
        raise AssertionError("ICT-E restarted a retired date")
    return tuple(events), bars


def decision(**options):
    return observe(**options)[0][-1]


class BoxTests(unittest.TestCase):
    def rejected(self, path, reason):
        self.assertEqual(path.reason, reason)
        self.assertIsNone(path.proposal())

    def test_e01_four_complete_quarters_exclude_the_first_opening_quote(self):
        for short in (False, True):
            paths, bars = observe(short=short)
            self.assertEqual([p.stage for p in paths],
                             ["plan", "opening", "box", "breach", "recovery", "signal"])
            path = paths[-1]
            self.assertEqual(path.box, tuple(bars[t] for t in range(BOX, OPEN, M15)))
            self.assertEqual(path.box[-1].end_ms, midnight() + OPEN)
            self.assertLess(path.opening.order, path.box[-1].order)
            self.assertEqual(path.opening.key, bars[OPEN].first_key)
            self.assertEqual((path.low - BASE, path.opening.bid - BASE, path.high - BASE),
                             (1650, 1720, 1800) if short else (1200, 1280, 1350))
            self.assertEqual((path.s, path.m), (bars[S], bars[M]))
            self.assertEqual(path.y, BASE + (1850 if short else 1150))
            self.assertEqual(path.proposal().anchor, path.y)
            self.assertEqual((path.proposal().watch_ms, path.proposal().expires_ms),
                             (midnight() + END, midnight() + END + M15))
            self.assertTrue(all(p.proposal() is None for p in paths[:-1]))
            self.assertEqual(len({p.key for p in paths if p.box}), 1)

            wrong, shifted = observe(short=short, opening=1400, overrides=((OPEN + 1, 1280, 10),))
            self.rejected(wrong[-1], "outside-open")
            # Inserting a second quote after O moves the proof delivery.
            # The four prior bars must retain their own constituent quotes.
            for x, y in zip(wrong[-1].box, path.box, strict=True):
                self.assertEqual((x.first_key, x.last_key, x.open, x.high, x.low, x.close),
                                 (y.first_key, y.last_key, y.open, y.high, y.low, y.close))
            self.assertEqual(shifted[OPEN].open, BASE + (1600 if short else 1400))

    def test_e02_excursion_must_follow_box_and_opening_availability(self):
        for delay in (59999, 60000, 60001):
            path = decision(proofs=((OPEN, delay),))
            self.assertEqual(path.breach.source_ms, midnight() + S + 60000)
            if delay < 60000:
                self.assertIsNotNone(path.proposal())
            else:
                self.rejected(path, "breach-before-proof")
                self.assertEqual(path.witness, path.breach)

        # The actual breach is received a minute in. Its source clock must
        # also be after both publications, including a late opening bid.
        for opening, bound in ((0, 1000), (2000, 2000)):
            for source in (bound, bound + 1):
                def change(e):
                    if type(e) is Quote and e.source_ms == midnight() + S + 60000:
                        return replace(e, source_ms=midnight() + S + source)
                    return e

                path = decision(lag=opening, opening_lag=opening, edit=change)
                if source == bound:
                    self.rejected(path, "breach-before-proof")
                else:
                    self.assertIsNotNone(path.proposal())

    def test_e03_touching_far_edge_before_or_during_the_raid_ends_the_date(self):
        for short in (False, True):
            for t in (S + 59000, S + 61000):
                path = decision(short=short, overrides=((t, 1350, 10),))
                self.rejected(path, "far-edge")
                self.assertEqual(path.witness.bid, path.far)
                self.assertEqual(bool(path.breach), t > S + 60000)
            prior = decision(short=short, raid=M, overrides=((S + 30000, 1350, 10),))
            self.rejected(prior, "far-edge")
            self.assertIsNone(prior.breach)
            tied = decision(short=short, overrides=((S + 30000, 1200, 10),))
            self.assertEqual(tied.breach.source_ms, midnight() + S + 60000)
            self.assertIsNotNone(tied.proposal())

    def test_e04_recovery_ending_at_ten_is_in_time_but_the_next_bar_is_late(self):
        yes = decision(raid=at(9, 45))
        self.assertEqual(yes.s.end_ms, midnight() + at(10))
        self.assertEqual(yes.s.published_ms, midnight() + at(10) + 1000)
        self.assertIsNotNone(yes.proposal())
        no, bars = observe(raid=at(10))
        self.assertEqual(bars[at(10)].end_ms, midnight() + at(10, 15))
        self.rejected(no[-1], "no-excursion")
        self.assertIsNone(no[-1].breach)

    def test_e05_even_a_strong_close_beyond_the_far_edge_on_s_cannot_expand(self):
        for short in (False, True):
            paths, bars = observe(short=short, overrides=((S + 840000, 1420, 10),))
            final = paths[-1]
            self.assertEqual(abs(bars[S].close - bars[S].open), 140)
            self.assertEqual(final.witness.bid, bars[S].close)
            self.assertIsNone(final.m)
            self.rejected(final, "far-edge")
            for bid in (1280, 1279):
                self.rejected(decision(short=short, overrides=((S + 840000, bid, 10),)),
                              "failed-recovery")

    def test_e06_a_wick_can_precede_m_but_a_weak_crossing_cannot_be_replaced(self):
        for short in (False, True):
            wick = ((M + 120000, 1400, 10), (M + 840000, 1350, 10))
            paths, bars = observe(short=short, expansion=M + M15, overrides=wick)
            final = paths[-1]
            self.assertEqual(bars[M].close, final.far)
            self.assertEqual(bars[M].low if short else bars[M].high,
                             BASE + (1600 if short else 1400))
            self.assertEqual(final.m, bars[M + M15])
            self.assertIsNotNone(final.proposal())
            weak = ((M, 1300, 10), (M + 120000, 1380, 10), (M + 840000, 1379, 10))
            paths, bars = observe(short=short, expansion=M + M15, overrides=weak)
            final = paths[-1]
            self.rejected(final, "weak-body")
            self.assertEqual((final.strength.body, final.strength.median), (79, 40))
            self.assertEqual(final.m, bars[M])
            self.assertEqual(abs(bars[M + M15].close - bars[M + M15].open), 100)

    def test_e07_adverse_retest_or_loss_of_the_expansion_before_entry(self):
        for short in (False, True):
            for t in (M, M + 1, M + 10000):
                failed = decision(short=short, overrides=((t, 1200, 10),))
                self.rejected(failed, "adverse-retest")
                self.assertEqual(failed.witness.bid, failed.adverse)
            # The later return to 1400 cannot erase equality with the edge
            # between M's scheduled end and its delayed publication.
            lost = decision(short=short, overrides=((END + 1, 1350, 10),))
            self.rejected(lost, "lost-expansion")
            self.assertEqual(lost.witness.bid, lost.far)
            self.assertLess(lost.witness.order, lost.m.order)
            valid = decision(short=short, overrides=((END + 1, 1351, 10),))
            self.assertIsNotNone(valid.proposal())

    def test_e08_crossing_ending_at_eleven_leaves_no_market_bucket(self):
        paths, bars = observe(raid=at(9, 45), expansion=at(10, 45))
        self.assertEqual(bars[at(10, 45)].end_ms, midnight() + at(11))
        self.assertGreater(bars[at(10, 45)].close, paths[-1].far)
        self.assertEqual(paths[-1].s.end_ms, midnight() + at(10))
        self.rejected(paths[-1], "late-publication")
        earlier = decision(raid=at(9, 45), expansion=at(10, 30))
        self.assertEqual(earlier.proposal().expires_ms, midnight() + at(11))

    def test_four_expansion_buckets_and_exclusive_late_proof_cutoff(self):
        fourth = decision(expansion=S + 4 * M15)
        self.assertEqual(fourth.m.slot - fourth.s.slot, 4)
        self.assertIsNotNone(fourth.proposal())
        self.rejected(decision(expansion=S + 5 * M15), "no-expansion")
        self.rejected(decision(proofs=((END, M15),)), "late-publication")
        self.rejected(decision(overrides=((M, 1351, 10),)), "opened-through")

    def test_ten_fixed_predecessors_and_inclusive_strength_boundaries(self):
        exact = decision(overrides=((M + 840000, 1380, 10),))
        self.assertEqual((exact.strength.median, exact.strength.body), (40, 80))
        self.assertEqual(4 * (exact.m.high - exact.m.close), exact.m.high - exact.m.low)
        self.assertEqual(tuple(b.start_ms - midnight() for b in exact.strength.history),
                         tuple(range(M - 10 * M15, M, M15)))
        self.assertIsNotNone(exact.proposal())
        self.rejected(decision(overrides=((M + 120000, 1411, 10), (M + 840000, 1380, 10))),
                      "weak-close")
        flat = tuple((OPEN + i * M15 + 840000, candle[0], 10)
                     for i, candle in enumerate(PREFIX, -len(PREFIX)))
        self.rejected(decision(overrides=flat), "zero-median")

    def test_box_width_relative_to_prior_session_and_earlier_target_veto(self):
        exact = decision(reference=(2000, 1400, 1900))
        self.assertEqual(4 * (exact.high - exact.low), exact.plan.high - exact.plan.low)
        self.assertIsNotNone(exact.proposal())
        self.rejected(decision(reference=(1999, 1400, 1900)), "wide-box")
        flat = tuple((t + offset, 1270, 10) for t in range(BOX, OPEN, M15)
                     for offset in (0, 60000, 120000, 840000))
        self.rejected(decision(overrides=flat), "flat-box")
        for t in (at(-8) + 1, at(7, 30), M + 60000, END + 1):
            early = decision(overrides=((t, 2000, 10),))
            self.rejected(early, "target-spent")
            self.assertEqual(early.witness.bid, early.plan.target)

    def test_unsupported_open_and_uncertain_breach_clock_fail_closed(self):
        for bound, delay in ((None, 0), (0, 1), (1000, 1001)):
            with self.assertRaisesRegex(InputError, "unsupported-box-open"):
                decision(lag=bound, opening_lag=delay)

        def overlap(e):
            if type(e) is Watermark and e.until_ms == midnight() + OPEN:
                return replace(e, receipt_error_ms=1)
            if type(e) is Quote and e.source_ms == midnight() + S + 60000:
                return replace(e, source_ms=midnight() + OPEN + 1000)
            return e

        with self.assertRaisesRegex(InputError, "ambiguous-box-availability"):
            decision(edit=overlap)

    def test_same_proof_can_release_both_steps_without_moving_the_signal_clock(self):
        def delay(e):
            if type(e) is Watermark and e.until_ms == midnight() + M:
                return replace(e, until_ms=midnight() + S)
            return e

        paths, _ = observe(edit=delay)
        final = paths[-1]
        self.assertEqual(final.s.order, final.m.order)
        self.assertEqual(final.strength.history[-1], final.s)
        self.assertEqual([p.stage for p in paths[-2:]], ["recovery", "signal"])
        self.assertEqual(final.proposal().watch_ms, midnight() + END)

    def test_new_york_window_shifts_with_the_venue_calendar(self):
        winter, summer = date(2000, 1, 11), DAY
        for day, hour in ((winter, 13), (summer, 12)):
            path = decision(day=day)
            self.assertEqual(path.open_ms % at(24), at(hour, 30))
            self.assertEqual(path.opening.source_ms, path.open_ms)
            self.assertIsNotNone(path.proposal())
