"""Independent UTC expectations for S06 calendar fixtures. No price history."""

from datetime import UTC as utc, date, datetime, time, timedelta
import unittest
from unittest.mock import patch

from forex_demo_lab.program23 import InputError, civil
from forex_demo_lab.program23.civil import (
    JOHANNESBURG, LONDON, NY, UTC, Session, civil_ms, eligible, ict_windows,
    local_at, london_windows, sessions,
)


def utc_ms(stamp):
    instant = datetime.fromisoformat(stamp + "+00:00")
    return (instant - datetime(1970, 1, 1, tzinfo=utc)) // timedelta(milliseconds=1)


class CivilClockTests(unittest.TestCase):
    def test_ict_q04_new_york_london_and_johannesburg(self):
        for day, hour, offset in ((5, 15, -5), (12, 14, -4)):
            win = ict_windows(date(2026, 3, day))["C-10"]
            self.assertEqual(win.start_ms, utc_ms(f"2026-03-{day:02}T{hour}:00"))
            self.assertEqual(win.start.utcoffset(), timedelta(hours=offset))
            self.assertEqual(win.start.tzinfo.key, NY)
            self.assertEqual(win.end.time(), time(11))
            self.assertEqual(local_at(win.start_ms, JOHANNESBURG).time(), time(hour + 2))
            self.assertEqual(local_at(win.start_ms, LONDON).time(), time(hour))

    def test_tm_v03_independent_offsets_at_both_transitions(self):
        # London 07:00 and New York 10:00, converted independently per date.
        for day, london, new_york in (
            ("03-05", 7, 15), ("03-12", 7, 14), ("04-02", 6, 14),
            ("10-22", 6, 14), ("10-29", 7, 14), ("11-05", 7, 15),
        ):
            with self.subTest(day=day):
                when = date.fromisoformat(f"2026-{day}")
                opening = london_windows(when)["attempt"].start_ms
                self.assertEqual(opening, utc_ms(f"2026-{day}T{london:02}:00"))
                self.assertEqual(ict_windows(when)["C-10"].start_ms,
                                 utc_ms(f"2026-{day}T{new_york}:00"))

    def test_nonexistent_and_ambiguous_local_instants(self):
        for zone, day, hour, reason in (
            (NY, "03-08", 2, "nonexistent"), (NY, "11-01", 1, "ambiguous"),
            (LONDON, "03-29", 1, "nonexistent"), (LONDON, "10-25", 1, "ambiguous"),
        ):
            with self.subTest(zone=zone, day=day), self.assertRaisesRegex(InputError, reason):
                civil_ms(date.fromisoformat(f"2026-{day}"), time(hour, 30), zone)
        a = local_at(utc_ms("2026-11-01T05:30"), NY)
        b = local_at(utc_ms("2026-11-01T06:30"), NY)
        self.assertEqual(a.time(), b.time())
        self.assertEqual((a.fold, b.fold), (0, 1))
        self.assertNotEqual(a.utcoffset(), b.utcoffset())

    def test_exact_milliseconds_and_no_implicit_clock(self):
        self.assertEqual(civil_ms(date(1969, 12, 31), time(23, 59, 59, 999000), UTC), -1)
        for at in (time(0, microsecond=1), time(0, tzinfo=utc), time(0, fold=1), "12:00"):
            with self.subTest(at=at), self.assertRaises(InputError):
                civil_ms(date(2026, 1, 1), at, NY)
        with self.assertRaises(InputError):
            local_at(True, UTC)

    def test_only_pinned_zone_bytes_at_setup(self):
        civil._load.cache_clear()
        self.addCleanup(civil._load.cache_clear)
        with patch.object(civil.Path, "read_bytes", return_value=b"changed") as read:
            for key in ("../data", "Etc/UTC", "EST", 12345, []):
                with self.assertRaisesRegex(InputError, "invalid-zone"):
                    local_at(0, key)
            read.assert_not_called()
            with self.assertRaisesRegex(InputError, "changed-zone-rules"):
                local_at(0, NY)
            read.assert_called_once()
        with patch.object(civil.Path, "read_bytes", side_effect=FileNotFoundError):
            with self.assertRaisesRegex(InputError, "missing-zone-rules"):
                local_at(0, NY)
        local_at(0, NY)
        with patch.object(civil.Path, "read_bytes", side_effect=AssertionError):
            self.assertEqual(local_at(0, NY).time(), time(19))


class VenueTests(unittest.TestCase):
    def test_jea_g10_sunday_reopen_and_short_long_weekends(self):
        for start, opening, hours in (
            (date(2026, 3, 2), "2026-03-08T21:00", 47),
            (date(2026, 10, 26), "2026-11-01T22:00", 49),
        ):
            days = sessions(start, weeks=2)
            self.assertEqual(len(days), 10)
            self.assertEqual(days[5].start_ms, utc_ms(opening))
            self.assertEqual(days[5].start_ms - days[4].end_ms, hours * 3_600_000)
            self.assertEqual([s.day.weekday() for s in days], list(range(5)) * 2)
            for s in days:
                self.assertTrue(s.regular)
                self.assertEqual(local_at(s.end_ms, NY).time(), time(17))
                self.assertEqual(local_at(s.end_ms, NY).date(), s.day)
                self.assertEqual(s.end_ms - s.start_ms, 86_400_000)

    def test_jea_g10_holiday_and_short_closing_session(self):
        mon, tue, wed = date(2026, 3, 9), date(2026, 3, 10), date(2026, 3, 11)
        days = sessions(mon, holidays=(tue,), early_closes=((wed, time(13)),))
        self.assertEqual(len(days), 4)
        self.assertEqual(days[0].end_ms, utc_ms("2026-03-09T21:00"))
        self.assertEqual(days[1], Session(wed, utc_ms("2026-03-10T21:00"),
                                         utc_ms("2026-03-11T17:00"), regular=False))
        self.assertEqual(days[2].start_ms, utc_ms("2026-03-11T21:00"))
        self.assertFalse(any(s.day == tue for s in days))
        with self.assertRaises(AttributeError):
            days[1].regular = True

    def test_no_friday_substitution_or_short_day(self):
        monday = date(2026, 3, 9)
        tuesday = date(2026, 3, 10)
        regular = sessions(monday)
        absent = sessions(date(2026, 3, 2), 2, holidays=(monday,))
        short = sessions(monday, early_closes=((tuesday, time(9)),))
        for zone in (NY, LONDON):
            self.assertTrue(eligible(tuesday, regular, zone))
            self.assertFalse(eligible(monday, regular, zone))
            self.assertFalse(eligible(tuesday, absent, zone))
            self.assertFalse(eligible(tuesday, short, zone))
            self.assertFalse(eligible(date(2026, 3, 11), short, zone))
            self.assertTrue(eligible(date(2026, 3, 12), short, zone))
            with self.assertRaises(InputError):
                eligible(tuesday, regular[::-1], zone)

    def test_exclusive_intraday_windows_and_exits(self):
        day = date(2026, 3, 12)
        london = london_windows(day)
        ny = ict_windows(day)
        self.assertEqual(london["range"].end_ms, london["attempt"].start_ms)
        self.assertEqual(london["range"].end_ms - london["range"].start_ms, 28 * 900_000)
        self.assertEqual(london["attempt"].end_ms, utc_ms("2026-03-12T10:00"))
        self.assertEqual(ny["reference"].end_ms, ny["evening"].start_ms)
        self.assertEqual(ny["asia"].end_ms, ny["judas"].start_ms)
        self.assertEqual(ny["asia"].end_ms - ny["asia"].start_ms, 20 * 900_000)
        self.assertEqual(ny["box"].end_ms, ny["raids"].start_ms)
        self.assertEqual(ny["pivots"].end_ms, utc_ms("2026-03-12T12:30"))
        self.assertEqual(ny["C+1h-15"].end_ms, ny["exit"].start_ms)
        for windows, hour in ((ny, 20), (london, 16)):
            close = windows["exit"]
            self.assertEqual(close.start_ms, utc_ms(f"2026-03-12T{hour}:00"))
            self.assertEqual(close.end_ms, close.start_ms + 900_000)
            with self.assertRaises(TypeError):
                windows["exit"] = None

    def test_declared_exceptions_and_session_shape_are_strict(self):
        monday = date(2026, 3, 9)
        for options in (
            {"weeks": True}, {"weeks": 0}, {"holidays": [monday]},
            {"holidays": (monday, monday)}, {"holidays": (date(2026, 3, 14),)},
            {"holidays": (date(2026, 3, 16),)}, {"early_closes": ((monday, time(17)),)},
            {"holidays": (monday,), "early_closes": ((monday, time(10)),)},
        ):
            with self.subTest(options=options), self.assertRaises(InputError):
                sessions(monday, **options)
        with self.assertRaises(InputError):
            sessions(date(2026, 3, 10))
        with self.assertRaises(InputError):
            Session(monday, 5, 5)
