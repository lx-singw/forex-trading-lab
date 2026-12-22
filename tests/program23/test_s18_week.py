"""S18 weekly swings, scheduled exceptions, fresh targets and delayed publication."""

from dataclasses import replace
from datetime import date, time, timedelta
import unittest

from forex_demo_lab.program23 import InputError, Quote, Watermark
from forex_demo_lab.program23.chart import Chart
from forex_demo_lab.program23.civil import NY, UTC, civil_ms, local_at
from forex_demo_lab.program23.mayne_week import Register

from .week_tapes import BASE, FLAT, HOUR, MONDAY, fixture, reopen


def play(panel, tape):
    chart = Chart(panel.sessions, ("D1", "TM_W1"), known_ms=panel.known_ms,
                  holidays=panel.holidays)
    register = Register(panel)
    records, days = [], []
    for event in tape:
        pub = chart.push(event)
        records.extend((event, p) for p in register.observe(pub))
        days.extend(b for b in pub.bars if b.frame == "D1")
    chart.require_complete()
    register.require_complete()
    return records, days


def first(**changes):
    study, tape = fixture(**changes)
    records, _ = play(study, tape)
    return tuple(p for _, p in records if p.bucket.start_ms == study.funded_ms)


class WeeklyTests(unittest.TestCase):
    def test_a01_only_completed_recovered_week_can_propose(self):
        for short, count in ((False, 120), (True, 5)):
            panel, tape = fixture(warmup=count, short=short)
            records, days = play(panel, tape)
            self.assertEqual(len(days), (count + 2) * 5)
            (opening, plan), (q, breach), (proof, final) = records[:3]
            self.assertEqual((plan.stage, breach.stage, final.stage), ("map", "breach", "signal"))
            self.assertEqual(plan.number, count + 1)
            self.assertEqual(plan.key, breach.key)
            self.assertEqual(plan.key, final.key)
            self.assertIsNone(plan.proposal("TM-A"))
            self.assertIsNone(breach.proposal("TM-A"))
            self.assertEqual(q, final.breach)
            self.assertIsInstance(proof, Watermark)
            self.assertEqual((final.week.proof_key, final.week.first_key), (proof.key, opening.key))
            self.assertGreater(proof.receipt_ms, final.week.end_ms)
            self.assertEqual((plan.low.level, plan.high.level), (BASE + 1100, BASE + 1900))
            self.assertEqual((final.elapsed_ms, final.excursion), (48 * HOUR, 50))
            expected = (1600, 1950, 1350, 1850) if short else (1400, 1650, 1050, 1150)
            w = final.week
            self.assertEqual((w.open, w.high, w.low, w.close), tuple(BASE + n for n in expected))
            sig = final.proposal("TM-A")
            self.assertEqual((sig.side, sig.anchor - BASE, sig.target - BASE),
                             ("sell", 1950, 1100) if short else ("buy", 1050, 1900))
            self.assertEqual((sig.parent_ms, sig.watch_ms, sig.frame),
                             (proof.receipt_ms, final.week.end_ms, "TM_W1"))
            self.assertIsNone(final.proposal("TM-E"))
            self.assertEqual(sum(bool(p.proposal("TM-A")) for _, p in records), 1)

    def test_a02_equal_extreme_and_equal_close_fail(self):
        for short in (False, True):
            for low, close, why in ((1100, 1150, "no-breach"), (1050, 1100, "outside-close")):
                path = first(short=short, test=(1400, 1650, low, close))[-1]
                self.assertEqual(path.reason, why)
                self.assertFalse(path.proposal("TM-A"))
                self.assertEqual(path.breach is None, low == 1100)

    def test_a03_reopening_reclaim_cannot_repair_last_close(self):
        for short in (False, True):
            records, _ = play(*fixture(short=short, test=(1400, 1650, 1050, 1090)))
            (proof, missed), (returned, following) = records[2:4]
            self.assertEqual((missed.reason, missed.terminal), ("outside-close", True))
            self.assertGreater(returned.order, proof.order)
            self.assertTrue(missed.low.level < returned.bid < missed.high.level)
            self.assertGreater(following.number, missed.number)
            self.assertFalse(any(p.proposal("TM-A") for _, p in records))

    def test_a04_both_edges_or_bad_open_retire_the_key(self):
        for short in (False, True):
            for opening, high, reason in ((1400, 1900, "both-sides"), (1400, 1901, "both-sides"),
                                          (1100, 1650, "outside-open"), (1090, 1650, "outside-open")):
                final = first(short=short, test=(opening, high, 1050, 1150))[-1]
                self.assertEqual(final.reason, reason)
                self.assertIsNone(final.proposal("TM-A"))

    def test_a07_sunday_hour_follows_new_york_and_holidays_omit_weeks(self):
        for monday, hour, hours_closed in ((MONDAY, 21, 47), (date(2000, 10, 23), 22, 49),
                                           (date(2000, 11, 6), 22, 48)):
            final = first(monday=monday)[-1]
            self.assertEqual(local_at(final.opening_ms, NY).time(), time(17))
            self.assertEqual(local_at(final.opening_ms, UTC).hour, hour)
            self.assertEqual(final.opening_ms - final.week.end_ms, hours_closed * HOUR)
            self.assertEqual(final.proposal("TM-A").expires_ms, final.opening_ms + HOUR)
        for offset in (2, 7, 9):
            holiday = MONDAY + timedelta(days=offset)
            records, days = play(*fixture(holidays=(holiday,), extra=1))
            omitted, = [p for _, p in records if p.reason == "exceptional-week"]
            self.assertIsNone(omitted.week)
            self.assertEqual(omitted.bucket.slot, 5 + offset // 7)
            self.assertEqual(len(days), 39)
            self.assertFalse(any(local_at(d.end_ms, NY).date() == holiday for d in days))
            self.assertFalse(any(p.proposal("TM-A") for _, p in records))
            if offset >= 7:
                self.assertEqual(records[2][1].reason, "no-regular-opening")
        early = ((MONDAY + timedelta(days=9), time(14)),)
        self.assertEqual(first(early_closes=early)[-1].reason, "no-regular-opening")

    def test_a08_late_publication_preserves_the_map_without_extension(self):
        for delay in (HOUR, HOUR + 1, 2 * HOUR):
            plan, _, final = first(publication=delay, outcome="clock")
            self.assertEqual(final.reason, "late-publication")
            self.assertEqual((final.low, final.high, final.key), (plan.low, plan.high, plan.key))
            self.assertEqual(final.week.published_ms, reopen() + delay)
            self.assertEqual(final.deadline_ms, reopen() + HOUR)
            self.assertFalse(final.proposal("TM-A"))

    def test_first_penetration_and_later_extreme_remain_separate(self):
        t = civil_ms(MONDAY - timedelta(days=1), time(17), NY)
        changes = ((t + 10 - reopen(), 1100, 10), (t + 11 - reopen(), 1099, 10))
        final = first(overrides=changes)[-1]
        self.assertEqual((final.elapsed_ms, final.excursion), (11, 50))
        self.assertEqual(final.breach.bid, BASE + 1099)
        self.assertEqual(final.proposal("TM-A").anchor, BASE + 1050)

    def test_nearest_untouched_swing_and_raw_visit_in_a_partial_week(self):
        far = (-7, (1500, 1700, 1000, 1500))
        prior = (far, (-3, (1500, 1900, 1250, 1500)), (-2, FLAT))
        a = first(warmup=8, history=prior)[0]
        self.assertEqual(a.low.level, BASE + 1100)
        touch = (-1, (1500, 1700, 1100, 1500))
        # The preceding shortened week's raw tie consumes the nearer center.
        holiday = (MONDAY - timedelta(days=4),)
        b = first(warmup=8, history=prior + (touch,), holidays=holiday)[0]
        self.assertEqual(b.low.level, BASE + 1000)
        self.assertEqual(b.high.level, a.high.level)

    def test_last_forty_eligible_centers_can_use_an_older_left_neighbor(self):
        for slot, expected in ((-40, True), (-41, False)):
            history = ((slot, (1500, 1700, 1100, 1500)), (-4, FLAT))
            plan = first(warmup=42, history=history)[0]
            self.assertEqual(bool(plan.low), expected)
        holiday = (MONDAY - timedelta(weeks=12),)
        old = first(warmup=42, history=history, holidays=holiday)[0]
        self.assertEqual(old.low.center.slot, 1)

    def test_right_neighbor_proof_must_strictly_precede_week_start(self):
        for offset, ready in ((-1, True), (0, False), (1, False)):
            paths = first(proofs=((-1, 48 * HOUR + offset),))
            self.assertEqual(bool(paths[0].high), ready)
            self.assertEqual(bool(paths[-1].proposal("TM-A")), ready)
            if not ready:
                self.assertEqual(paths[-1].reason, "missing-pair")

    def test_late_prior_quote_can_only_veto_the_frozen_references(self):
        history = ((-7, (1500, 1700, 1000, 1500)), (-3, (1500, 1900, 1250, 1500)), (-2, FLAT))
        study, tape = fixture(warmup=8, history=history, proofs=((-1, 48 * HOUR + 1),))
        late = max(q.order for q in tape if type(q) is Quote and q.source_ms < study.funded_ms)
        delayed = tuple(replace(q, receipt_ms=study.funded_ms, bid=BASE + 1100,
                                ask=BASE + 1110) if q.order == late else q for q in tape)
        records, _ = play(study, delayed)
        final = next(p for _, p in records if p.terminal)
        self.assertEqual((final.reason, final.low.level), ("late-visit", BASE + 1100))
        self.assertEqual(final.witness.order, late)
        self.assertFalse(final.proposal("TM-A"))

    def test_pre_funding_and_entry_cutoff(self):
        study, tape = fixture()
        records, _ = play(replace(study, funded_ms=study.funded_ms + 1), tape)
        self.assertTrue(all(p.bucket.start_ms >= reopen() for _, p in records))
        for offset in (0, 500):
            limit = reopen() + offset
            panel = replace(study, partition=replace(study.partition, last_entry_ms=limit))
            records, _ = play(panel, tape)
            final = next(p for _, p in records if p.terminal)
            self.assertEqual(final.deadline_ms, limit)
            self.assertEqual(bool(final.proposal("TM-A")), offset > 0)
        with self.assertRaisesRegex(InputError, "incomplete-tm-weeks"):
            Register(study).require_complete()

    def test_unsafe_quotes_before_weekly_proof_consume_reopening(self):
        for short in (False, True):
            for bid, reason in ((1090, "lost-level"), (1100, "lost-level"),
                                (1900, "target-spent"), (1950, "target-spent")):
                final = first(publication=2500, short=short, overrides=((0, bid, 10),))[-1]
                self.assertEqual((final.reason, final.witness.source_ms), (reason, reopen()))
                self.assertFalse(final.proposal("TM-A"))
