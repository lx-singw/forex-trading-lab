"""JEA-D decisions and exact cash on invented raw observations only."""

from copy import deepcopy
from dataclasses import replace
from fractions import Fraction as F
from functools import lru_cache
import unittest

from forex_demo_lab.program23 import InputError, Quote, Watermark
from forex_demo_lab.program23.jea_d import Swing
from forex_demo_lab.program23.pilot import _days

from .weekly_tapes import BASE, C, CALENDAR, HOUR, OPEN, REOPEN, REVIEW, fixture


DELAY = C + 2 * HOUR
FILL = DELAY + 3001


@lru_cache(maxsize=4)
def _prefix(short=False, profile="base"):
    panel, tape = fixture(short=short)
    n = next(i for i, e in enumerate(tape) if e.receipt_ms >= REVIEW)
    run = Swing(panel, profile)
    return run, tape[:n], tuple(run.push(e) for e in tape[:n])


@lru_cache(maxsize=6)
def _account(short=False, profile="base", **options):
    panel, tape = fixture(short=short, **options)
    if options.get("target", 2100) == 2100:
        original, prefix, earlier = _prefix(short, profile)
        if prefix != tape[:len(prefix)]:
            raise AssertionError("witness changed before review")
        run = deepcopy(original)
    else:
        run, earlier = Swing(panel, profile), ()
    rows = earlier + tuple(run.push(e) for e in tape[len(earlier):])
    state = run.finish()
    days = _days(panel, profile, rows, state)
    if len(days) != 27 or state.occupied or state.incidents:
        raise AssertionError("unsettled weekly account")
    return tuple(r for r in rows if r.funded)


def _notes(rows):
    return [event for row in rows for event in row.events]


def _fills(rows):
    return [(r, f) for r in rows for f in r.execution.fills]


def _at(rows, stamp):
    return next(r for r in rows if r.update.step.event.receipt_ms == stamp
                and isinstance(r.update.step.event, Quote))


class WeeklyTests(unittest.TestCase):
    @classmethod
    def tearDownClass(cls):
        _prefix.cache_clear()
        _account.cache_clear()

    def assert_flat(self, rows, reason):
        self.assertFalse(_fills(rows))
        self.assertEqual(rows[-1].update.state.cash, 10000)
        self.assertIn(reason, [w.reason for w in _notes(rows)]
                      + [v for r in rows for v in r.execution.vetoes])

    def test_d01_weekly_to_first_contiguous_hour(self):
        rows = _account()
        watch = _notes(rows)[-1]
        review = watch.review
        self.assertEqual([w.stage for w in _notes(rows)],
                         ["monitor", "retire", "monitor", "contact", "turn", "hold"])
        self.assertEqual([p.level - BASE for p in review.points], [1750, 850, 2180, 950])
        self.assertEqual((review.weekly.close, review.protected.level,
                          review.origin.far, review.origin.near, review.target.near),
                         tuple(BASE + k for k in (1500, 950, 1050, 1160, 2100)))
        self.assertEqual([p.level - BASE for p in watch.pivots], [1370, 1240])
        self.assertTrue(all(p.window[-1].published_ms < watch.start_ms for p in watch.pivots))
        self.assertEqual(watch.contact.source_ms, C - 6 * HOUR)
        self.assertEqual((watch.turn.end_ms, watch.turn.published_ms), (C, C + 1000))
        self.assertEqual((watch.hold.start_ms, watch.hold.low, watch.hold.close),
                         (C + HOUR, BASE + 1230, BASE + 1270))
        self.assertTrue(_at(rows, FILL - 1).update.state.waiting)
        (row, buy), (_, sell) = _fills(rows)
        self.assertEqual(row.update.step.event.source_ms, FILL)
        self.assertEqual(row.execution.prior.signal.expires_ms, DELAY + HOUR)
        self.assertEqual(row.execution.actions, ("entry", "protect"))
        self.assertEqual((buy.price, row.update.protected, sell.price, buy.steps),
                         (BASE + 1282, BASE + 1049, BASE + 2100, 10))
        self.assertEqual(row.update.state.commitment.size.risk, F("24.20"))

    def test_d02_short_uses_ask_protection_and_target(self):
        rows = _account(True)
        w = _notes(rows)[-1]
        self.assertEqual((w.review.protected.level, w.review.origin.near,
                          w.review.origin.far, w.k, w.review.target.near),
                         tuple(BASE + k for k in (2050, 1840, 1950, 1760, 900)))
        (row, sell), (close, buy) = _fills(rows)
        self.assertEqual((sell.price, row.update.protected, buy.price, sell.steps),
                         (BASE + 1728, BASE + 1961, BASE + 910, 10))
        self.assertEqual(row.update.protected - sell.price, 233)
        self.assertEqual(close.update.step.event.ask, buy.price)
        self.assertEqual(close.update.state.cash, F("10080.65"))

    def test_d03_incomplete_and_revised_week(self):
        original, tape, earlier = _prefix(False, "base")
        self.assertEqual([w.number for r in earlier if r.funded for w in r.reviews], [13])
        self.assertFalse(any(r.update.state.occupied for r in earlier))
        with self.assertRaises(InputError):
            deepcopy(original).finish()
        run = deepcopy(original)
        proof = fixture()[1][len(tape)]
        self.assertIsInstance(proof, Watermark)
        self.assertEqual(run.push(proof).reviews[0].number, 14)
        self.assertIsNone(run.push(proof))
        friday = tape[-1]
        with self.assertRaises(InputError):
            run.push(replace(friday, bid=friday.bid + 1))
        self.assertTrue(run.halted)
        with self.assertRaises(InputError):
            run.push(proof)

    def test_d03_reopening_is_exclusive(self):
        for delay in (OPEN - REVIEW, OPEN - REVIEW + 1):
            rows = _account(review_delay=delay)
            self.assertEqual([w.reason for r in rows for w in r.reviews if w.number == 14],
                             ["late-review"])
            self.assertFalse(_fills(rows))
            self.assertFalse(any(w.contact for w in _notes(rows)))

    def test_d04_repeat_review_single_use_origin(self):
        rows = _account()
        first, second, spent, end = [w for r in rows for w in r.reviews]
        self.assertNotEqual(first.key, second.key)
        self.assertEqual(first.origin.key, second.origin.key)
        self.assertEqual(first.target.key, second.target.key)
        self.assertEqual([w.review.number for w in _notes(rows) if w.stage == "contact"], [14])
        self.assertEqual((spent.reason, spent.origin, end.reason),
                         ("no-location", None, "no-following-week"))
        for price, reason in ((1049, "jump-through"), (1160, "partial-contact")):
            attempt = _account(overrides=((OPEN, price, 10),))
            self.assert_flat(attempt, reason)
            self.assertIsNone(next(w.origin for r in attempt for w in r.reviews if w.number == 15))

    def test_d04_new_location_and_protected_weekly_close(self):
        # A second, higher fresh demand forms without revisiting [1050,1160].
        # Its early contact cannot hand the week back to the lower demand.
        candles = ((1260, 1290, 1180, 1220), (1220, 1280, 1200, 1270),
                   (1270, 1480, 1250, 1450), (1450, 1550, 1390, 1500))
        patch = tuple((CALENDAR[i].start_ms + h * HOUR, values[h // 6], 10)
                      for i, values in enumerate(candles, 64) for h in range(24))
        for edits, expected in ((patch, "no-pair"), (((REVIEW - HOUR, 950, 10),),
                                                    "lost-weekly-pivot")):
            panel, tape = fixture(overrides=edits)
            run = Swing(panel, "base")
            rows = [run.push(e) for e in tape]
            self.assertEqual(run.finish().cash, 10000)
            one, two = [w for r in rows for w in r.reviews if w.number in (13, 14)]
            self.assertEqual(one.origin.near, BASE + 1160)
            if edits == patch:
                self.assertEqual(two.origin.near, BASE + 1290)
                self.assertEqual(two.target, one.target)
                self.assert_flat(rows, expected)
            else:
                self.assertEqual(two.reason, expected)
                self.assertIsNone(two.origin)

    def test_d05_six_turns_four_hours(self):
        w = _notes(_account(turn=6, retest=4))[-1]
        self.assertEqual((w.stage, w.turn.end_ms, w.hold.start_ms),
                         ("hold", C + 20 * HOUR, C + 24 * HOUR))
        self.assertEqual(_fills(_account(turn=6, retest=4))[0][0].update.step.event.source_ms,
                         FILL + 23 * HOUR)
        self.assert_flat(_account(turn=7), "turn-expired")
        self.assert_flat(_account(retest=5), "retest-expired")
        self.assert_flat(_account(overrides=((C - 5 * HOUR, 1241, 10),)), "contact-break")
        wick = _account(overrides=((C - HOUR, 1240, 10),))
        self.assert_flat(wick, "retest-expired")
        self.assertEqual(_notes(wick)[-1].turn.end_ms, C + 4 * HOUR)

    def test_d05_missed_and_failed_retest(self):
        for stamp in (C, C + 500, C + 60_000):
            self.assert_flat(_account(overrides=((stamp, 1240, 10),)), "missed-retest")
        failed = _account(retest=2, overrides=((C + HOUR, 1240, 10),))
        self.assert_flat(failed, "failed-hold")
        self.assertEqual(_notes(failed)[-1].hold.start_ms, C + HOUR)
        # Exact publication at 12:00 admits that same hour.
        on_time = _account(proof=0, overrides=((C + 60_000, 1240, 10),
                                              (C + HOUR + 3001, 1270, 10)))
        self.assertEqual(_notes(on_time)[-1].hold.start_ms, C)
        self.assertTrue(_fills(on_time))

    def test_d05_count_complete_buckets_over_short_session(self):
        day = CALENDAR[72]
        calendar = (*CALENDAR[:72], replace(day, regular=False, end_ms=C), *CALENDAR[73:])
        resume = day.end_ms
        retest = ((resume, 1230, 10), (resume + 60_000, 1270, 10),
                  (resume + HOUR + 3001, 1270, 10))
        for turn, patch, expected in ((1, retest, resume), (7, (), C + 25 * HOUR)):
            panel, tape = fixture(turn=turn, overrides=patch)
            run = Swing(replace(panel, sessions=calendar), "base")
            kept = [e for e in tape if not (isinstance(e, Quote) and C <= e.source_ms < resume)]
            rows = [run.push(replace(e, order=i, seq=i)) for i, e in enumerate(kept, 1)]
            self.assertFalse(run.finish().occupied)
            self.assertEqual(_notes(rows)[-1].hold.start_ms, expected)
            self.assertEqual(_fills(rows)[0][0].update.step.event.source_ms, expected + HOUR + 3001)

    def test_d06_slipped_room_cutoff(self):
        rows = _account(target=1981)
        (r, buy), (_, sell) = _fills(rows)
        self.assertEqual(sell.price - buy.price, 3 * (buy.price - r.update.protected))
        self.assert_flat(_account(target=1980), "room")
        self.assert_flat(_account(profile="adverse", target=1981), "room")
        self.assert_flat(_account(overrides=((FILL, 1270, 16),)), "spread")
        self.assert_flat(_account(overrides=((FILL, 1240, 10),)), "price-veto")

    def test_d06_weekend_reopening_and_no_automatic_3r(self):
        stamp = C + 4 * HOUR
        rows = _account(outcome="weekend", overrides=((stamp, 1981, 10),))
        (entry, buy), (stop, sell) = _fills(rows)
        self.assertEqual(_at(rows, stamp).update.state.held, 10)
        friday = next(r for r in rows if any(w.number == 15 for w in r.reviews))
        self.assertEqual(friday.execution.active, entry.execution.active)
        self.assertEqual(friday.update.state.held, buy.steps)
        self.assertEqual((stop.update.step.event.source_ms, sell.kind, sell.price),
                         (REOPEN, "stop", BASE + 898))
        self.assertEqual([r.update.carry for r in rows if r.update.carry],
                         [F("0.90"), F("0.30"), F("0.30")])
        self.assertEqual(stop.update.state.cash, F("9959.40"))
        self.assertGreater(10000 - stop.update.state.cash, entry.update.state.commitment.size.risk)

    def test_market_chart_stop_and_quote_clock_are_distinct(self):
        for lag in (500, 3000):
            self.assert_flat(_account(overrides=((DELAY + lag, 1049, 10),)), "lost-anchor")
            intact = _account(overrides=((DELAY + lag, 1050, 10),))
            self.assertEqual(_fills(intact)[0][0].update.step.event.source_ms, FILL)
        self.assert_flat(_account(overrides=((DELAY + 500, 2100, 10),)), "target-spent")

    def test_market_expiry_precedes_uncertain_readiness(self):
        original, prefix, _ = _prefix(False, "base")
        run = deepcopy(original)
        tape = fixture()[1]
        for e in tape[len(prefix):]:
            if e.receipt_ms == FILL:
                # Source interval crosses the processing bound. Receipt is
                # exactly the exclusive end, so there is no price decision.
                e = replace(e, receipt_ms=DELAY + HOUR, source_error_ms=1, bid=BASE + 1240)
                row = run.push(e)
                self.assertEqual(row.execution.vetoes, ("deadline",))
                self.assertEqual(row.execution.actions, ("expire",))
                self.assertFalse(row.update.state.occupied)
                return
            run.push(e)
        self.fail("missing decision quote")

    def test_x11_exact_carry_and_cash(self):
        for short, profile, steps, charge, fees, win, loss in (
                (False, "base", 10, "0.90", "0.70", "80.20", "-25.10"),
                (True, "base", 10, "0.45", "0.70", "80.65", "-24.65"),
                (False, "adverse", 9, "1.62", "0.90", "70.83", "-24.21"),
                (True, "adverse", 9, "0.81", "0.90", "71.64", "-23.40")):
            for kind, net in (("target", win), ("stop", loss)):
                rows = _account(short, profile, outcome=kind)
                (entry, fill), (exit_row, close) = _fills(rows)
                self.assertEqual((fill.steps, close.kind), (steps, kind))
                self.assertEqual([r.update.carry for r in rows if r.update.carry], [F(charge)])
                self.assertEqual(exit_row.update.step.event.source_ms, C + 12 * HOUR)
                final = rows[-1].update.state
                self.assertEqual((final.fees, final.carry, final.cash),
                                 (F(fees), F(charge), 10000 + F(net)))
                self.assertEqual(final.gross - final.carry - final.fees, F(net))
                self.assertEqual(entry.update.protected, entry.execution.active.terms.plan.stop)
