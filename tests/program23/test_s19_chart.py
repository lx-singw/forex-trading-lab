"""S19. New York midnight, ordered breaches and the first recovery close."""

from dataclasses import replace
import unittest

from forex_demo_lab.program23.chart import Chart
from forex_demo_lab.program23.events import InputError, Quote, Watermark
from forex_demo_lab.program23.judas_path import Register

from .judas_tapes import ASIA, BASE, DAY, END, FIRST, M5, M15, SECOND, at, fixture, midnight


def observe(*, edit=None, opening_lag_ms=0, **changes):
    """Replay to finality even when the chart already rejected this date."""
    study, tape = fixture(**changes)
    chart = Chart(study.sessions, ("D1", "M15", "M5"), known_ms=study.known_ms,
                  holidays=study.holidays)
    register = Register(study, opening_lag_ms=opening_lag_ms)
    records, bars = [], {}
    for event in tape:
        pub = chart.push(edit(event) if edit else event)
        records.extend(p for p in register.observe(pub) if p.plan.day == DAY)
        bars.update((b.start_ms - midnight(), b) for b in pub.bars if b.frame == "M15")
    chart.require_complete()
    register.require_complete()
    return tuple(records), bars


def paths(**changes):
    return observe(**changes)[0]


def prices(bar):
    return bar.open, bar.high, bar.low, bar.close


def excursion(first, second, close=1390):
    """Fix the surrounding bids. Swapping two prints preserves S's OHLC."""
    return ((SECOND + 30000, first, 10), (SECOND + 60000, second, 10),
            (SECOND + 60001, 1380, 10), (END - 60000, close, 10))


class JudasChartTests(unittest.TestCase):
    def rejected(self, events, reason):
        self.assertTrue(events[-1].terminal)
        self.assertEqual(events[-1].reason, reason)
        self.assertFalse(any(p.proposal() for p in events))

    def test_d01_twenty_scheduled_quarters_and_supported_opening(self):
        for short in (False, True):
            events, bars = observe(short=short)
            final = events[-1]
            self.assertEqual(len(final.box), 20)
            self.assertEqual(final.box, tuple(bars[t] for t in range(ASIA, 0, M15)))
            self.assertEqual(final.box[0].start_ms, midnight() - at(5))
            self.assertEqual(final.box[-1].end_ms, midnight())
            self.assertEqual(final.opening.source_ms, midnight())
            self.assertLess(final.opening.order, final.box[-1].order)
            self.assertEqual(final.plan.side, "sell" if short else "buy")
            self.assertEqual((final.low - BASE, final.opening.bid - BASE, final.high - BASE),
                             (1550, 1620, 1700) if short else (1300, 1380, 1450))
            self.assertEqual((final.first.source_ms, final.second.source_ms),
                             (midnight() + FIRST, midnight() + SECOND + 60000))
            self.assertEqual(final.bar, bars[SECOND])
            self.assertEqual(final.bar.published_ms, midnight() + END + 1000)
            self.assertEqual([p.stage for p in events if p.proposal()], ["signal"])
            self.assertEqual(len({p.key for p in events if p.box and p.opening}), 1)

        for bound, delay in ((None, 0), (0, 1), (1000, 1001)):
            with self.assertRaisesRegex(InputError, "unsupported-midnight-open"):
                paths(opening_lag_ms=bound, opening_lag=delay)
        delayed = paths(opening_lag_ms=1250, opening_lag=1250)[-1]
        self.assertGreater(delayed.opening.order, delayed.box[-1].order)
        self.assertEqual(delayed.opening.source_ms, midnight() + 1250)
        self.assertIsNotNone(delayed.proposal())

    def test_missing_initial_or_asian_bucket_cannot_be_filled_from_previous_bids(self):
        for offset in (0, ASIA + M15):
            def unavailable(event):
                if type(event) is Quote and event.source_ms == midnight() + offset:
                    return replace(event, tradeable=False)
                return event

            with self.assertRaisesRegex(InputError, "unsupported-midnight-open|empty-open-bucket"):
                paths(edit=unavailable, opening_lag_ms=M5 - 1)

    def test_d02_open_at_either_edge_cannot_use_a_later_inside_quote(self):
        for short in (False, True):
            for bid in (1299, 1300, 1450, 1451):
                events = paths(short=short, opening=bid, overrides=((1, 1380, 10),))
                self.rejected(events, "outside-open")
                opening = events[-1].opening
                self.assertEqual(opening.source_ms, midnight())
                self.assertEqual(opening.bid, BASE + (3000 - bid if short else bid))

    def test_d03_exact_quarter_width_and_one_point_wider(self):
        for short in (False, True):
            valid = paths(short=short, box=(1300, 1600))[-1]
            self.assertEqual(4 * (valid.high - valid.low), valid.plan.high - valid.plan.low)
            self.assertIsNotNone(valid.proposal())
            self.rejected(paths(short=short, box=(1300, 1601)), "wide-box")
            self.rejected(paths(short=short, box=(1300, 1600), reference=(1999, 800, 1700)),
                          "wide-box")
            self.rejected(paths(short=short, box=(1380, 1380)), "flat-box")

    def test_reference_plan_and_spent_objective_precede_the_box(self):
        self.rejected(paths(reference=(2000, 800, 1600)), "neutral")
        for short in (False, True):
            # 16:00:00.001 is between the end of the reference session and
            # its proof at +100 ms. 18:30 still precedes the Asian range.
            for offset in (at(-8) + 1, at(-6, 30)):
                changes = ((offset, 2000, 10), (offset + 1, 1400, 10))
                self.rejected(paths(short=short, overrides=changes), "target-spent")

    def test_d04_wrong_first_breach_ends_attempt_even_if_correct_sequence_follows(self):
        for short in (False, True):
            changes = ((FIRST - 2, 1299, 10), (FIRST - 1, 1380, 10))
            events, bars = observe(short=short, overrides=changes)
            self.rejected(events, "wrong-first")
            self.assertEqual(bars[SECOND].close, BASE + (1610 if short else 1390))
            self.assertFalse(any(p.stage == "second" for p in events))

    def test_equalities_and_repeated_first_side_do_not_restart_or_complete_the_pair(self):
        changes = ((FIRST - 2, 1450, 10), (FIRST - 1, 1300, 10),
                   (FIRST + 1, 1452, 10), (FIRST + 2, 1300, 10))
        for short in (False, True):
            events = paths(short=short, overrides=changes)
            first, = (p for p in events if p.stage == "first")
            self.assertEqual(first.first.source_ms, midnight() + FIRST)
            self.assertEqual(events[-1].second.source_ms, midnight() + SECOND + 60000)
            self.assertIsNotNone(events[-1].proposal())
            tied = ((SECOND + 60000, 1300, 10),)
            self.rejected(paths(short=short, overrides=tied), "no-second")
            self.rejected(paths(short=short, overrides=tied, first=None), "no-first")

    def test_d05_same_bar_needs_proven_order_after_availability_and_valid_close(self):
        for short in (False, True):
            good, forward = observe(short=short, first=None, overrides=excursion(1451, 1260))
            bad, reverse = observe(short=short, first=None, overrides=excursion(1260, 1451))
            self.assertEqual(prices(forward[SECOND]), prices(reverse[SECOND]))
            self.assertEqual(good[-1].bar, forward[SECOND])
            self.assertLess(good[-1].first.order, good[-1].second.order)
            self.assertEqual(good[-1].first.source_ms, midnight() + SECOND + 30000)
            self.assertLess(good[-1].second.order, good[-1].bar.order)
            self.assertEqual([p.stage for p in good if p.proposal()], ["signal"])
            self.rejected(bad, "wrong-first")
            self.rejected(paths(short=short, first=None, overrides=excursion(1451, 1260, 1380)),
                          "failed-recovery")
            self.rejected(paths(short=short, first=None, overrides=excursion(1451, 1260),
                                proofs=((0, SECOND + 40000),)), "breach-before-proof")

    def test_ordered_same_millisecond_keeps_both_source_identities(self):
        def together(q):
            if type(q) is Quote and q.source_ms == midnight() + SECOND + 60000:
                return replace(q, source_ms=q.source_ms - 30000, receipt_ms=q.receipt_ms - 30000)
            return q

        good = paths(first=None, overrides=excursion(1451, 1260), edit=together)[-1]
        self.assertEqual(good.first.source_ms, good.second.source_ms)
        self.assertNotEqual(good.first.key, good.second.key)
        self.assertLess(good.first.order, good.second.order)
        self.assertIsNotNone(good.proposal())
        self.rejected(paths(first=None, overrides=excursion(1260, 1451), edit=together),
                      "wrong-first")

    def test_breach_must_follow_both_box_and_opening_availability(self):
        # Delay the first breakout delivery beyond the proof. Vary its source
        # stamp across the boundary, then repeat with O arriving after proof.
        for opening, bound in ((0, 1000), (2000, 2000)):
            for source in (bound - 1, bound, bound + 1):
                def lag(q):
                    if type(q) is Quote and q.source_ms == midnight() + 3000:
                        return replace(q, source_ms=midnight() + source)
                    return q

                if source < opening:
                    with self.assertRaisesRegex(InputError, "source-inversion"):
                        paths(first=3000, opening_lag=opening, opening_lag_ms=opening, edit=lag)
                    continue
                events = paths(first=3000, opening_lag=opening, opening_lag_ms=opening, edit=lag)
                if source <= bound:
                    self.rejected(events, "breach-before-proof")
                else:
                    self.assertIsNotNone(events[-1].proposal())

        def uncertain(q):
            if type(q) is Quote and q.source_ms == midnight() + 3000:
                return replace(q, source_ms=midnight() + 1001, source_error_ms=1)
            return q

        with self.assertRaisesRegex(InputError, "ambiguous-readiness"):
            paths(first=3000, edit=uncertain)

        def overlap(event):
            if type(event) is Watermark and event.until_ms == midnight():
                return replace(event, receipt_error_ms=1)
            if type(event) is Quote and event.source_ms == midnight() + 3000:
                return replace(event, source_ms=midnight() + 1000)
            return event

        with self.assertRaisesRegex(InputError, "ambiguous-judas-availability"):
            paths(first=3000, edit=overlap)

    def test_d06_recovery_must_clear_midnight_but_stay_strictly_inside(self):
        for short in (False, True):
            for close in (1301, 1379, 1380, 1381, 1449, 1450, 1451):
                events = paths(short=short, overrides=((END - 60000, close, 10),))
                if 1380 < close < 1450:
                    self.assertIsNotNone(events[-1].proposal())
                else:
                    # The next candle begins back at 1390. No later repair.
                    self.rejected(events, "failed-recovery")

    def test_only_first_midnight_bid_sets_recovery_and_s_supplies_adverse_extreme(self):
        # Identical S and later quotes, different first bid. Neither yesterday's
        # final bid, the midpoint nor the first bid of S sets the threshold.
        changes = ((10, 1370, 10), (SECOND + 60000, 1299, 10), (SECOND + M5, 1258, 10),
                   (END, 1391, 10))
        for short in (False, True):
            good, valid = observe(short=short, opening=1389, overrides=changes)
            bad, wrong = observe(short=short, opening=1390, overrides=changes)
            self.assertEqual(prices(valid[SECOND]), prices(wrong[SECOND]))
            self.assertEqual(good[-1].second.bid, BASE + (1701 if short else 1299))
            self.assertEqual(good[-1].proposal().anchor, BASE + (1742 if short else 1258))
            self.rejected(bad, "failed-recovery")
