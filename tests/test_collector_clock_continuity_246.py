from dataclasses import asdict, replace
import unittest

from tools.collector_clock_continuity_246 import SAMPLE_COUNT, Sample, compare_samples, report
from tools.collector_utc_reference_245 import PACKET, client_stamp

WALL = 1_796_000_000_000_000_000
PERIOD = 250_000_000


def read(offset):
    return Sample(WALL + offset, offset, offset + 1_000, offset, offset)


def reference(monotonic, offset=0):
    wall = WALL + monotonic
    after = wall + 20_000_000
    reply = PACKET.pack(0x24, 2, 0, -20, 0, 0, b"\0" * 4, 0, client_stamp(wall),
                        client_stamp(wall + 10_000_000 + offset), client_stamp(after - 9_000_000 + offset))
    return {"outcome": "response", "reply": reply.hex(),
            "before": {"wall_ns": wall, "monotonic_before_ns": monotonic, "monotonic_after_ns": monotonic + 1_000},
            "after": {"wall_ns": after, "monotonic_before_ns": monotonic + 20_000_000,
                      "monotonic_after_ns": monotonic + 20_001_000}}


class CollectorClockContinuityTests(unittest.TestCase):
    def test_detects_forward_and_backward_wall_steps(self):
        previous, next_read = read(PERIOD), read(2 * PERIOD)
        self.assertEqual([], compare_samples(previous, next_read)["issues"])
        for shift in (-5_000_000, 5_000_000):
            step = replace(next_read, wall_ns=next_read.wall_ns + shift)
            with self.subTest(shift=shift):
                self.assertEqual(["wall_clock_discontinuity"], compare_samples(previous, step)["issues"])

    def test_distinguishes_missing_samples_boot_gap_and_raw_drift(self):
        previous, next_read = read(PERIOD), read(2 * PERIOD)
        late = read(5 * PERIOD)
        boot_step = replace(next_read, boot_ns=next_read.boot_ns + 1_000_000_000)
        raw_step = replace(next_read, raw_ns=next_read.raw_ns - 8_000_000)
        self.assertEqual(["sampling_gap"], compare_samples(previous, late)["issues"])
        self.assertEqual(["boot_clock_divergence"], compare_samples(previous, boot_step)["issues"])
        self.assertEqual(["raw_clock_divergence"], compare_samples(previous, raw_step)["issues"])
        with self.assertRaisesRegex(ValueError, "overlap or reverse"):
            compare_samples(next_read, previous)

    def test_reference_overlap_disjoint_unbracketed_and_missing(self):
        samples = [asdict(read((index + 1) * PERIOD)) for index in range(SAMPLE_COUNT)]
        end = (SAMPLE_COUNT + 1) * PERIOD
        opening = reference(10_000_000)
        for closing, expected in (
            (reference(end), "OFFSET_INTERVALS_OVERLAP"),
            (reference(end, 100_000_000), "OFFSET_INTERVALS_DISJOINT"),
            (reference(end - 2 * PERIOD), "REFERENCES_DO_NOT_BRACKET_WINDOW"),
            ({"outcome": "socket_timeout"}, "REFERENCE_MISSING"),
        ):
            with self.subTest(expected=expected):
                result = report({"samples": samples, "opening_ntp": opening, "closing_ntp": closing})
                self.assertEqual(expected, result["reference_comparison"]["status"])
                self.assertFalse(result["clock_calibrated"])
                self.assertEqual("NO_ISSUES_OBSERVED", result["local_continuity"])
        samples[40]["wall_ns"] += 2_000_000_000
        result = report({"samples": samples, "opening_ntp": opening, "closing_ntp": reference(end)})
        self.assertEqual("OFFSET_INTERVALS_OVERLAP", result["reference_comparison"]["status"])
        self.assertEqual("FLAGGED", result["local_continuity"])
        self.assertEqual({"wall_clock_discontinuity": 2}, result["sample_issue_counts"])

    def test_wide_sample_is_explicit(self):
        samples = [asdict(read((index + 1) * PERIOD)) for index in range(SAMPLE_COUNT)]
        samples[1]["monotonic_after_ns"] += 4_000_000
        failure = {"outcome": "socket_timeout"}
        result = report({"samples": samples, "opening_ntp": failure, "closing_ntp": failure})
        self.assertEqual([{"sample": 1, "issues": ["wide_read_bracket"]}], result["sample_issues"])
