import unittest

from tools.collector_utc_reference_245 import ClockSample, PACKET, SECOND_NS, analyze_reply, client_stamp


class CollectorUtcReferenceTests(unittest.TestCase):
    def setUp(self):
        self.wall = 1_796_000_000 * SECOND_NS
        self.before = ClockSample(self.wall, 10, 10)
        self.after = ClockSample(self.wall + SECOND_NS // 2, SECOND_NS // 2 + 10, SECOND_NS // 2 + 10)
        self.fields = [0x24, 2, 0, -10, 0, 0, b"\0" * 4, 0, client_stamp(self.wall),
                       client_stamp(self.wall + SECOND_NS // 8), client_stamp(self.wall + SECOND_NS // 4)]

    def test_round_trip_asymmetry_is_preserved_in_offset_bounds(self):
        row = analyze_reply(PACKET.pack(*self.fields), self.before, self.after)
        margin = row["server_reported_uncertainty_ns"] + 1_000_000
        self.assertEqual([-SECOND_NS // 4 - margin, SECOND_NS // 8 + margin], row["utc_minus_local_ns"])
        self.assertEqual(3 * SECOND_NS // 8, row["path_delay_ns"])

    def test_uncertainty_expands_with_reported_root_dispersion(self):
        original = analyze_reply(PACKET.pack(*self.fields), self.before, self.after)
        self.fields[5] = 8192
        expanded = analyze_reply(PACKET.pack(*self.fields), self.before, self.after)
        low, high = original["utc_minus_local_ns"]
        self.assertEqual([low - SECOND_NS // 8, high + SECOND_NS // 8], expanded["utc_minus_local_ns"])

    def test_mismatched_origin_leap_and_local_clock_step_are_rejected(self):
        for field, replacement, message in (
            (8, self.fields[8] + 1, "origin stamp"), (0, 0xE4, "without leap"), (1, 0, "synchronized"),
        ):
            modified = self.fields.copy()
            modified[field] = replacement
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, message):
                analyze_reply(PACKET.pack(*modified), self.before, self.after)

        shifted = ClockSample(self.after.wall_ns + 2_000_000, self.after.monotonic_before_ns,
                              self.after.monotonic_after_ns)
        with self.assertRaisesRegex(ValueError, "clocks disagree"):
            analyze_reply(PACKET.pack(*self.fields), self.before, shifted)

    def test_version_three_requires_a_separate_analysis(self):
        self.fields[0] = 0x1C
        reply = PACKET.pack(*self.fields)
        with self.assertRaisesRegex(ValueError, "expected NTP version 4, received 3"):
            analyze_reply(reply, self.before, self.after)
        self.assertEqual(3, analyze_reply(reply, self.before, self.after, expected_version=3)["version"])
        self.fields[5] = 1 << 31
        with self.assertRaisesRegex(ValueError, "negative NTPv3 root dispersion"):
            analyze_reply(PACKET.pack(*self.fields), self.before, self.after, expected_version=3)
