"""Independent calendar and boundary checks for S08 synthetic execution."""

from dataclasses import FrozenInstanceError, replace
from datetime import datetime, timedelta, timezone
import unittest

from forex_demo_lab.program23 import Clock, InputError, Quote, Watermark
from forex_demo_lab.program23.bars import Bar
from forex_demo_lab.program23.cutoffs import (
    Partition, bar_deadline, due, eligible_close, ie_deadline, raid_deadline,
)


MIN = 60000
HOUR = 60 * MIN


def utc(month, day, hour=0, minute=0):
    at = datetime(2026, month, day, hour, minute, tzinfo=timezone.utc)
    return (at - datetime(1970, 1, 1, tzinfo=timezone.utc)) // timedelta(milliseconds=1)


def quote(source, received=None, **errors):
    return Quote(seq=1, order=1, source_ms=source, bid=100, ask=110,
                 receipt_ms=source if received is None else received, **errors)


def candle(frame, end, lag=0):
    minutes = {"M5": 5, "M10": 10, "M15": 15, "H1": 60, "H4": 240, "TM_W1": 5 * 1440}
    return Bar(symbol="EURUSD", frame=frame, slot=0, start_ms=end - minutes[frame] * MIN,
               end_ms=end, open=100, high=125, low=95, close=110, published_ms=end + lag, order=1)


class CutoffTests(unittest.TestCase):
    def test_partition_shape_and_local_earliest_deadlines(self):
        end = utc(3, 12, 20)
        policy = "ICT-A"
        at = utc(3, 12, 13)
        for bad in ((0, -1, 3), (0, 3, 3), (True, 2, 3), (1, 2, 3.0)):
            with self.assertRaises(InputError):
                Partition(*bad)
        # Last entry controls new risk. A prior limit can still be active.
        partition = Partition(at, end - MIN, end + MIN)
        self.assertEqual(partition.window(policy, at), (end - MIN, end + MIN))
        self.assertEqual(Partition(at, at, end + HOUR).window(policy, at), (at, end + 15 * MIN))
        for other in ("CL-A", "IE-B", "JEA-A", "TM-B", "C00", "AGREE2"):
            self.assertEqual(partition.window(other, at), (end - MIN, end + MIN))
        with self.assertRaises(FrozenInstanceError):
            partition.end_ms = at

    def test_london_and_new_york_exits_are_distinct(self):
        # Mar 12 and Oct 29 are between DST changes, so London stays on UTC.
        for month, day, london, new_york in (
                (3, 5, 16, 21), (3, 12, 16, 20), (4, 2, 15, 20),
                (10, 22, 15, 20), (10, 29, 16, 20), (11, 5, 16, 21)):
            date = utc(month, day)
            scope = Partition(date + 22 * HOUR, date + 23 * HOUR, date + 24 * HOUR)
            for policy, hour in (("TM-E", london), ("TM-E0", london), ("ICT-D", new_york),
                                 ("ICT-C+1h", new_york), ("ICT-G-return", new_york)):
                start = date + hour * HOUR
                self.assertEqual(scope.window(policy, date + 9 * HOUR), (start, start + 15 * MIN))

    def test_due_precedes_equal_quote_and_uses_receipt(self):
        for event in (Clock(seq=1, order=1, receipt_ms=100), quote(99, 100),
                      Watermark(seq=1, order=1, until_ms=90, receipt_ms=100)):
            self.assertTrue(due(event, 99))
            self.assertTrue(due(event, 100))
            self.assertFalse(due(event, 101))
        uncertain = quote(90, 100, receipt_error_ms=1)
        self.assertTrue(due(uncertain, 99))
        self.assertFalse(due(uncertain, 102))
        for boundary in (100, 101):
            with self.assertRaisesRegex(InputError, "ambiguous-deadline"):
                due(uncertain, boundary)
        with self.assertRaises(InputError):
            due(object(), 0)

    def test_first_executable_quote_and_missing_exit(self):
        # P09, ICT/X14-X15. Both source and receipt must be within [16:00, 16:15).
        start = utc(3, 12, 20)
        end = start + 15 * MIN
        for source, receipt, expected in (
                (start - 1, start, False), (start, start, True), (start + 1, end - 1, True),
                (end - 1, end, False), (end, end, False), (end + 1, end + 1, False)):
            self.assertEqual(eligible_close(quote(source, receipt), start, end), expected)
        self.assertFalse(eligible_close(quote(start, tradeable=False), start, end))
        for event in (quote(start, start + 1, source_error_ms=1),
                      quote(end - 2, end - 1, receipt_error_ms=1)):
            with self.assertRaisesRegex(InputError, "ambiguous-liquidation"):
                eligible_close(event, start, end)
        self.assertTrue(eligible_close(quote(start + 1, end - 2, source_error_ms=1,
                                             receipt_error_ms=1), start, end))
        with self.assertRaises(InputError):
            eligible_close(quote(start), end, end)
        with self.assertRaises(InputError):
            eligible_close(quote(start, symbol="GBPUSD"), start, end)

    def test_cl_and_jea_child_or_parent_expires_first(self):
        # CL/E03, P03. Publication lag consumes the window instead of shifting it.
        for policy, frame, minutes in (("CL-A", "M15", 60), ("CL-B", "M15", 60),
                                       ("CL-C", "M5", 20), ("JEA-B", "M15", 60),
                                       ("JEA-C", "M10", 10)):
            confirmation = candle(frame, HOUR, lag=75 * MIN)
            end = bar_deadline(policy, confirmation, parent_end_ms=0)
            self.assertEqual(end, HOUR + minutes * MIN)
            self.assertTrue(due(quote(confirmation.published_ms), end))
            self.assertTrue(due(quote(end), end))
            self.assertFalse(due(quote(end - 1), end))
        self.assertEqual(bar_deadline("CL-A", candle("M15", 32 * HOUR - 15 * MIN),
                                      parent_end_ms=0), 32 * HOUR)
        self.assertEqual(bar_deadline("JEA-C", candle("M10", 8 * HOUR), parent_end_ms=0), 8 * HOUR)
        self.assertEqual(bar_deadline("JEA-A", candle("H4", 0)), 32 * HOUR)
        self.assertEqual(bar_deadline("JEA-D", candle("H1", 0), weekly_close_ms=HOUR), HOUR)

    def test_mayne_weekly_reopen_and_intraday_clocks(self):
        # First regular hour of the new week after 47- and 49-hour DST weekends.
        for close, opening in ((utc(3, 6, 22), utc(3, 8, 21)), (utc(10, 30, 21), utc(11, 1, 22))):
            fri = candle("TM_W1", close)
            self.assertEqual(bar_deadline("TM-A", fri, opening_ms=opening), opening + HOUR)
            for exception in (opening - HOUR, opening + HOUR, opening + 168 * HOUR):
                with self.assertRaisesRegex(InputError, "invalid-weekly-open"):
                    bar_deadline("TM-A", fri, opening_ms=exception)
        for policy, frame, minutes in (("TM-B", "M15", 60), ("TM-B50", "M15", 60),
                                       ("TM-C", "H4", 1440), ("TM-D", "M5", 30)):
            self.assertEqual(bar_deadline(policy, candle(frame, 0)), minutes * MIN)
        for policy in ("TM-E", "TM-E0"):
            self.assertEqual(bar_deadline(policy, candle("M15", utc(4, 2, 9))), utc(4, 2, 9))

    def test_ict_signal_end_and_exclusive_civil_cap(self):
        # 08:50 New York plus four M5 candles, then cap a late confirmation at 11:00.
        for policy in ("ICT-A", "ICT-A0", "ICT-B", "ICT-B50-ICT", "ICT-H", "ICT-F"):
            at = utc(3, 12, 12, 50)
            self.assertEqual(bar_deadline(policy, candle("M5", at, lag=1000)), utc(3, 12, 13, 10))
            late = utc(3, 12, 14, 55)
            self.assertEqual(bar_deadline(policy, candle("M5", late)), utc(3, 12, 15))
        for policy, hour in (("ICT-D", 9), ("ICT-E", 15)):
            end = utc(3, 12, hour)
            self.assertEqual(bar_deadline(policy, candle("M15", end)), end)
        for suffix, hours in (("C", (3, 10, 14)), ("C+1h", (4, 11, 15))):
            for hour in hours:
                at = utc(3, 12, hour + 4, 15)
                self.assertEqual(bar_deadline("ICT-" + suffix, candle("M5", at)), at + 45 * MIN)
        with self.assertRaisesRegex(InputError, "outside-hour-window"):
            bar_deadline("ICT-C", candle("M5", utc(3, 12, 15, 15)))
        self.assertEqual(raid_deadline(utc(3, 12, 12, 30)), utc(3, 12, 12, 35))
        self.assertEqual(raid_deadline(utc(3, 12, 14, 30) - 1), utc(3, 12, 14, 30))
        with self.assertRaises(InputError):
            raid_deadline(utc(3, 12, 14, 30))

    def test_ie_elapsed_clocks_are_exclusive(self):
        # P11. Source U and W govern the deadline even after delayed publication.
        parent = 8 * HOUR
        u = 10 * HOUR
        for policy in ("IE-A", "IE-B", "IE-S"):
            self.assertEqual(ie_deadline(policy, parent, u + 45 * MIN), 11 * HOUR)
        self.assertEqual(ie_deadline("IE-C", parent, u, w_ms=u + 50 * MIN), 11 * HOUR)
        self.assertEqual(ie_deadline("IE-C", parent, u, w_ms=u), u + 15 * MIN)
        self.assertEqual(ie_deadline("IE-A", parent, 14 * HOUR - 1), 14 * HOUR)
        for w in (u - 1, u + HOUR, None):
            with self.assertRaises(InputError):
                ie_deadline("IE-C", parent, u, w_ms=w)
        with self.assertRaises(InputError):
            ie_deadline("IE-A", parent, u, w_ms=u)

    def test_hourly_and_invalid_deadline_inputs(self):
        hour = candle("H1", HOUR)
        for policy in ("C00", "C08", "UNANIMOUS", "AGREE2"):
            self.assertEqual(bar_deadline(policy, hour), 2 * HOUR)
        for bar in (replace(hour, symbol="GBPUSD"), replace(hour, start_ms=1),
                    candle("M15", HOUR)):
            with self.assertRaises(InputError):
                bar_deadline("C00", bar)
        for policy in ("CL-C", "JEA-D", "TM-A", "CASH", "ICT-G", "invalid"):
            with self.assertRaises(InputError):
                bar_deadline(policy, hour)
