import unittest

from forex_demo_lab.elliott_sessions_146 import HOUR
from tools.exness_benchmark_windows_239 import native_window


class NativeBenchmarkWindowTests(unittest.TestCase):
    def test_sunday_partial_and_following_whole_hour(self):
        partial = native_window(22 * HOUR + 300_000, 23 * HOUR)
        self.assertEqual(22 * HOUR, partial["native_start_ms"])
        self.assertEqual(23 * HOUR, partial["native_end_ms"])
        self.assertEqual(300_000, partial["outside_selected_before_ms"])
        self.assertEqual(0, partial["outside_selected_after_ms"])
        self.assertFalse(partial["same_interval"])
        self.assertTrue(native_window(23 * HOUR, 24 * HOUR)["same_interval"])

    def test_trailing_partial_and_invalid_window(self):
        partial = native_window(21 * HOUR, 22 * HOUR - 60_000)
        self.assertEqual(60_000, partial["outside_selected_after_ms"])
        for start, end in ((HOUR, HOUR), (HOUR - 1, HOUR + 1)):
            with self.subTest(start=start, end=end), self.assertRaises(ValueError):
                native_window(start, end)
