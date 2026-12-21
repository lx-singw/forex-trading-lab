"""S06 independent OHLC reconciliation, clock gates and schedule disposition."""

from dataclasses import replace
from datetime import date, time
import unittest

from forex_demo_lab.program23 import Clock, InputError, Quote, Watermark
from forex_demo_lab.program23.chart import Chart
from forex_demo_lab.program23.civil import Session, sessions
from forex_demo_lab.program23.pivots import pivot_checks


MIN = 60_000
HOUR = 60 * MIN
MON = date(2026, 3, 9)


def sample(i, t, value, **extra):
    return Quote(seq=i, order=i, source_ms=t, receipt_ms=t, bid=value, ask=value + 8, **extra)


def proof(i, until, lag=0):
    return Watermark(seq=i, order=i, until_ms=until, receipt_ms=until + lag)


def chart(end, frames=("M5",), **options):
    return Chart((Session(MON, 0, end),), frames, known_ms=-1, **options)


class GridTests(unittest.TestCase):
    def test_every_observation_once_per_utc_frame(self):
        # 08:00 to 12:00. Independently reconstruct from original source slices,
        # including 10:10, 10:15 and 10:30. Also deliver the next hour's open.
        start, end = 8 * HOUR, 12 * HOUR
        minutes = {"H4": 240, "H1": 60, "M15": 15, "M10": 10, "M5": 5}
        frames = tuple(reversed(minutes))
        stream = Chart((Session(MON, start, end + 5 * MIN),), frames, known_ms=start - 1)
        times = list(range(start, end, 5 * MIN))
        for minute in (130, 135, 150, 240):
            boundary = start + minute * MIN
            times.extend((boundary - 1, boundary, boundary, boundary + 1))
        tape = []
        for i, t in enumerate(sorted(times), 1):
            bid = 100 + i % 11 if t < end else 900 + i
            q = sample(i, t, bid)
            tape.append(q)
            self.assertFalse(stream.push(q).bars)
            self.assertIsNone(stream.push(q))
        sealed = stream.push(proof(len(tape) + 1, end, 3))
        self.assertEqual([b.frame for b in sealed.bars],
                         [f for f, m in minutes.items() for _ in range(240 // m)])
        self.assertEqual(sealed.bars[0].quarter_count, 16)
        self.assertEqual(sealed.bars[0].frame, "H4")
        for f, width in minutes.items():
            frame = [b for b in sealed.bars if b.frame == f]
            self.assertEqual(sum(b.count for b in frame), len(tape) - 3)
            for i, b in enumerate(frame):
                a = start + i * width * MIN
                expected = [q for q in tape if a <= q.source_ms < a + width * MIN]
                values = [q.bid for q in expected]
                self.assertEqual((b.start_ms, b.end_ms, b.slot), (a, a + width * MIN, i))
                self.assertEqual((b.open, b.high, b.low, b.close),
                                 (values[0], max(values), min(values), values[-1]))
                self.assertEqual((b.first_key, b.high_key, b.low_key, b.last_key),
                                 tuple(expected[j].key for j in
                                       (0, values.index(max(values)), values.index(min(values)), -1)))
                self.assertEqual(b.proof_key, sealed.step.event.key)
                self.assertEqual((b.published_ms, b.order), (end + 3, len(tape) + 1))
        tail = stream.push(proof(len(tape) + 2, end + 5 * MIN))
        self.assertEqual([(b.frame, b.count) for b in tail.bars], [("M5", 3)])
        self.assertEqual(tail.bars[0].first_key, tape[-3].key)
        self.assertEqual({e.frame for e in tail.excluded}, set(minutes) - {"M5"})
        stream.require_complete()

    def test_delayed_proof_publishes_once_without_future_prices(self):
        stream = chart(10 * MIN)
        first = sample(1, 0, 200)
        original = stream.push(first)
        self.assertFalse(original.bars)
        self.assertFalse(stream.push(Clock(seq=1, order=2, receipt_ms=5 * MIN)).bars)
        boundary = replace(sample(2, 5 * MIN, 800), order=3)
        self.assertFalse(stream.push(boundary).bars)
        late = Watermark(seq=3, order=4, until_ms=5 * MIN,
                         receipt_ms=5 * MIN + 120, receipt_error_ms=20)
        update = stream.push(late)
        self.assertEqual(len(update.bars), 1)
        b = update.bars[0]
        self.assertEqual((b.high, b.close, b.count), (200, 200, 1))
        self.assertEqual((b.published_from_ms, b.published_ms), (300100, 300140))
        self.assertIsNone(stream.push(late))
        self.assertFalse(stream.push(replace(late, seq=4, order=5, receipt_ms=300200)).bars)
        with self.assertRaises(AttributeError):
            b.high = 0
        with self.assertRaisesRegex(InputError, "late-after-watermark"):
            stream.push(Quote(seq=5, order=6, source_ms=299999, receipt_ms=301000,
                              bid=300, ask=310))
        self.assertTrue(stream.halted)
        self.assertEqual(b.close, 200)

    def test_no_partial_or_unexplained_substitutes(self):
        stream = chart(2 * HOUR, ("H1",))
        stream.push(sample(1, 0, 100))
        with self.assertRaisesRegex(InputError, "empty-open-bucket"):
            stream.push(proof(2, 2 * HOUR))
        self.assertTrue(stream.halted)
        self.assertFalse(stream.complete)
        with self.assertRaisesRegex(InputError, "halted"):
            stream.push(sample(3, 2 * HOUR, 200))

        sparse = chart(4 * HOUR, ("H4",))
        sparse.push(sample(1, 0, 101))
        h4 = sparse.push(proof(2, 4 * HOUR)).bars
        self.assertEqual(h4[0].quarter_count, 1)
        with self.assertRaisesRegex(InputError, "incomplete-ie-parent"):
            pivot_checks(h4, "IE", before_ms=4 * HOUR + 1)

    def test_schedule_and_evidence_bounds(self):
        for known in (0, 1):
            with self.assertRaisesRegex(InputError, "calendar-not-known"):
                Chart((Session(MON, 0, HOUR),), ("M5",), known_ms=known)
        for options in ({"frames": ("M5", "M5")}, {"frames": ("M1",)},
                        {"frames": ()}, {"max_gap_ms": 0}):
            with self.assertRaises(InputError):
                chart(HOUR, **options)
        for moment in (-1, HOUR):
            with self.assertRaises(InputError):
                chart(HOUR).push(replace(sample(1, moment, 400), receipt_ms=HOUR))
        for bound in (5, 15):
            q = replace(sample(1, bound * MIN, 100), source_error_ms=1,
                        receipt_ms=bound * MIN + 1)
            with self.assertRaisesRegex(InputError, "uncertain-bucket"):
                chart(4 * HOUR, ("M5",) if bound == 5 else ("H4",)).push(q)
        with self.assertRaisesRegex(InputError, "incomplete-chart"):
            chart(HOUR).require_complete()
        with self.assertRaisesRegex(InputError, "outside-calendar-proof"):
            chart(HOUR).push(proof(1, HOUR + 1))

    def test_cannot_mix_chart_definitions_or_reuse_a_child(self):
        records = []
        for frames, gap in ((("M15", "H1"), None), (("H1", "M15"), None),
                            (("H1", "M15"), 15 * MIN)):
            stream = chart(90 * MIN, frames, max_gap_ms=gap)
            for i in range(6):
                stream.push(sample(i + 1, i * 15 * MIN, 100 + i))
            batch = stream.push(proof(7, HOUR, lag=30 * MIN))
            parent, *early = batch.bars
            self.assertEqual(parent.definition_digest, stream.definition_digest)
            self.assertEqual(parent.prefix_digest, batch.step.prefix_digest)
            self.assertTrue(all(not parent.known_before(b.start_ms) for b in early))
            later = stream.push(proof(8, 90 * MIN)).bars
            self.assertFalse(parent.known_before(later[-1].start_ms))
            self.assertFalse(parent.known_before(90 * MIN))
            self.assertTrue(parent.known_before(90 * MIN + 1))
            records.append(early + list(later))
        self.assertEqual(records[0], records[1])
        self.assertNotEqual(records[0][0].definition_digest, records[2][0].definition_digest)
        with self.assertRaisesRegex(InputError, "mixed-pivot-history"):
            pivot_checks(records[0][:4] + records[2][4:], "CL", before_ms=91 * MIN)

    def test_coverage_limits_at_both_edges_and_inside(self):
        for stamps in ((100001,), (0, 100001), (0, 100000, 199999)):
            with self.subTest(stamps=stamps), self.assertRaisesRegex(InputError, "coverage-gap"):
                stream = chart(5 * MIN, max_gap_ms=100000)
                for i, t in enumerate(stamps, 1):
                    stream.push(sample(i, t, 100))
                stream.push(proof(len(stamps) + 1, 5 * MIN))
        stream = chart(5 * MIN, max_gap_ms=100000)
        for i, t in enumerate((100000, 200000), 1):
            stream.push(sample(i, t, 100))
        stream.push(proof(3, 5 * MIN))
        stream.require_complete()

    def test_partial_session_preserves_prices_and_break(self):
        days = (Session(date(2026, 3, 6), 0, 17 * MIN, False),
                Session(MON, 3 * HOUR, 4 * HOUR))
        stream = Chart(days, ("M15",), known_ms=-1)
        stream.push(sample(1, 0, 200))
        last = stream.push(sample(2, 16 * MIN, 90))
        self.assertEqual(last.step.event.bid, 90)
        cutoff = stream.push(proof(3, 17 * MIN))
        self.assertEqual([b.low for b in cutoff.bars], [200])
        self.assertEqual([e.reason for e in cutoff.excluded], ["partial"])
        close, = cutoff.closures
        self.assertEqual((close.close_ms, close.reopen_ms), (17 * MIN, 3 * HOUR))
        self.assertTrue(close.cancel_unfilled and close.preserve_open_risk)
        for i in range(4):
            stream.push(sample(4 + i, (180 + 15 * i) * MIN, 100 + i))
        after = stream.push(proof(8, 4 * HOUR)).bars
        self.assertEqual(len(after), 4)
        self.assertEqual(after[0].slot, 2)
        check, = pivot_checks(cutoff.bars + after, "CL", before_ms=4 * HOUR + 1)
        self.assertIsNone(check.kind)
        self.assertEqual(check.reason, "discontinuous")

    def test_only_a_scheduled_break_restarts_coverage(self):
        first = Session(MON, 0, 300000)
        for gap in (0, 300000):
            following = Session(date(2026, 3, 10), 300000 + gap, 600000 + gap)
            for event in (sample(3, 450000 + gap, 200), proof(3, 300001 + gap)):
                stream = Chart((first, following), ("M5",), known_ms=-1, max_gap_ms=150000)
                stream.push(sample(1, 150000, 100))
                stream.push(proof(2, 300000))
                if gap:
                    self.assertIsNotNone(stream.push(event))
                else:
                    with self.assertRaisesRegex(InputError, "coverage-gap"):
                        stream.push(event)

    def test_predeclared_sessions_are_snapshotted(self):
        day = Session(MON, 0, 300000)
        stream = Chart((day,), ("M5",), known_ms=-1)
        object.__setattr__(day, "end_ms", 100)
        stream.push(sample(1, 1000, 200))
        stream.push(proof(2, 2000))
        self.assertFalse(stream.complete)
        self.assertEqual(len(stream.push(proof(3, 300000)).bars), 1)
        stream.require_complete()

    def test_untradeable_evidence_cannot_create_a_candle(self):
        stream = chart(5 * MIN)
        stream.push(sample(1, 0, 400, tradeable=False))
        with self.assertRaisesRegex(InputError, "empty-session"):
            stream.push(proof(2, 5 * MIN))


class VenueTests(unittest.TestCase):
    def test_edge_holidays_and_sunday_stub(self):
        holidays = (MON, date(2026, 3, 13))
        days = sessions(MON, holidays=holidays)
        stream = Chart(days, ("D1",), known_ms=0, holidays=holidays)
        for i, day in enumerate(days, 1):
            stream.push(sample(i, day.start_ms, 200))
        self.assertEqual(len(stream.push(proof(4, days[-1].end_ms)).bars), 3)
        monday = sessions(MON)[0]
        stub = replace(monday, end_ms=monday.start_ms + HOUR, regular=False)
        with self.assertRaisesRegex(InputError, "invalid-venue-day"):
            Chart((stub,), ("D1",), known_ms=0)

    def test_new_york_close_does_not_split_or_leak_a_utc_h4(self):
        for monday, offset_hour in ((date(2026, 3, 2), 22), (MON, 21),
                                    (date(2026, 10, 26), 21), (date(2026, 11, 2), 22)):
            with self.subTest(monday=monday):
                days = sessions(monday)[:2]
                boundary = days[0].end_ms
                self.assertEqual((boundary // HOUR) % 24, offset_hour)
                stream = Chart(days, ("D1", "H4"), known_ms=days[0].start_ms - 1)
                stamps = sorted({*range(days[0].start_ms, days[-1].end_ms, HOUR), boundary - 1})
                for i, t in enumerate(stamps, 1):
                    stream.push(sample(i, t, 200 if t < boundary else 700))
                batch = stream.push(proof(len(stamps) + 1, days[-1].end_ms))
                daily = [b for b in batch.bars if b.frame == "D1"]
                crossing, = [b for b in batch.bars if b.start_ms < boundary < b.end_ms]
                self.assertEqual([(d.open, d.close, d.count) for d in daily],
                                 [(200, 200, 25), (700, 700, 24)])
                self.assertEqual((crossing.open, crossing.close), (200, 700))
                self.assertEqual(sum(b.count for b in daily), len(stamps))

    def test_holiday_shortened_and_regular_weeks(self):
        holiday = date(2026, 3, 11)
        days = sessions(MON, 2, holidays=(holiday,), early_closes=((date(2026, 3, 13), time(13)),))
        frames = ("D1", "W1", "TM_W1")
        with self.assertRaisesRegex(InputError, "missing-session"):
            Chart(days, frames, known_ms=0)
        stream = Chart(days, frames, known_ms=0, holidays=(holiday,))
        for i, s in enumerate(days, 1):
            stream.push(sample(i, s.start_ms, 100 + i))
        batch = stream.push(proof(len(days) + 1, days[-1].end_ms))
        weekly = [b for b in batch.bars if b.frame == "W1"]
        normal = [b for b in batch.bars if b.frame == "TM_W1"]
        self.assertEqual([b.count for b in weekly], [4, 5])
        self.assertEqual((weekly[0].start_ms, weekly[0].end_ms), (days[0].start_ms, days[3].end_ms))
        self.assertEqual([(b.slot, b.count) for b in normal], [(1, 5)])
        self.assertEqual([(e.slot, e.reason) for e in batch.excluded], [(0, "exceptional-week")])
        self.assertEqual(sum(b.frame == "D1" for b in batch.bars), 9)
        stream.require_complete()

    def test_weekly_proof_requires_each_scheduled_session(self):
        days = sessions(MON)
        stream = Chart(days, ("W1",), known_ms=0)
        stream.push(sample(1, days[0].start_ms, 123))
        with self.assertRaisesRegex(InputError, "empty-session"):
            stream.push(proof(2, days[-1].end_ms))

    def test_120_complete_weeks_with_no_sunday_stub(self):
        days = sessions(MON, 120)
        stream = Chart(days, ("D1", "W1", "TM_W1"), known_ms=0)
        for i, s in enumerate(days, 1):
            stream.push(sample(i, s.start_ms, 100 + i))
        result = stream.push(proof(601, days[-1].end_ms))
        self.assertEqual([sum(b.frame == f for b in result.bars)
                          for f in ("W1", "TM_W1", "D1")], [120, 120, 600])
        self.assertFalse(result.excluded)
        stream.require_complete()
