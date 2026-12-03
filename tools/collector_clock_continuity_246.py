"""Check a clock-only trace and its external reference brackets."""

import argparse
from collections import Counter
from dataclasses import dataclass

from forex_demo_lab.trendline import data
from tools.collector_utc_reference_245 import ClockSample, assess_attempt

SAMPLE_COUNT = 121
MAX_READ_BRACKET_NS = 2_000_000
MAX_GAP_NS = 750_000_000
ELAPSED_TOLERANCE_NS = 2_000_000
RAW_DRIFT_PPM = 1_000


@dataclass(frozen=True)
class Sample(ClockSample):
    raw_ns: int
    boot_ns: int

    def __post_init__(self):
        super().__post_init__()
        data.integer(self.raw_ns)
        data.integer(self.boot_ns)


def _distance_from_range(value, lower, upper):
    return max(lower - value, value - upper, 0)


def compare_samples(previous, current):
    elapsed_min = current.monotonic_before_ns - previous.monotonic_after_ns
    elapsed_max = current.monotonic_after_ns - previous.monotonic_before_ns
    if elapsed_min < 0:
        raise ValueError("local monotonic read brackets overlap or reverse")
    wall_error = _distance_from_range(current.wall_ns - previous.wall_ns, elapsed_min, elapsed_max)
    boot_error = _distance_from_range(current.boot_ns - previous.boot_ns, elapsed_min, elapsed_max)
    raw_error = _distance_from_range(current.raw_ns - previous.raw_ns, elapsed_min, elapsed_max)
    raw_limit = ELAPSED_TOLERANCE_NS + (RAW_DRIFT_PPM * elapsed_max + 999_999) // 1_000_000
    return {
        "gap_ns": elapsed_min,
        "wall_outside_monotonic_ns": wall_error,
        "boot_outside_monotonic_ns": boot_error,
        "raw_outside_monotonic_ns": raw_error,
        "issues": [
            name for name, detected in (
                ("sampling_gap", elapsed_min > MAX_GAP_NS),
                ("wall_clock_discontinuity", wall_error > ELAPSED_TOLERANCE_NS),
                ("boot_clock_divergence", boot_error > ELAPSED_TOLERANCE_NS),
                ("raw_clock_divergence", raw_error > raw_limit),
            ) if detected
        ],
    }


def _reference_check(opening, closing, first, last):
    references = {
        "opening": assess_attempt(opening),
        "closing": assess_attempt(closing),
    }
    statuses = tuple(row["outcome"] for row in references.values())
    if statuses != ("usable_sample", "usable_sample"):
        return {"status": "REFERENCE_MISSING", "exchanges": references}
    if (opening["after"]["monotonic_after_ns"] > first.monotonic_before_ns
            or closing["before"]["monotonic_before_ns"] < last.monotonic_after_ns):
        return {"status": "REFERENCES_DO_NOT_BRACKET_WINDOW", "exchanges": references}
    first_range, last_range = (row["utc_minus_local_ns"] for row in references.values())
    intersection = [max(first_range[0], last_range[0]), min(first_range[1], last_range[1])]
    event = "OFFSET_INTERVALS_OVERLAP" if intersection[0] <= intersection[1] else "OFFSET_INTERVALS_DISJOINT"
    return {"status": event, "exchanges": references,
            "interval_overlap_ns": intersection if event == "OFFSET_INTERVALS_OVERLAP" else None}


def report(receipt):
    frames = receipt["samples"]
    if type(frames) is not list or len(frames) != SAMPLE_COUNT:
        raise ValueError("exact clock-only sample count required")
    readings = [Sample(**row) for row in frames]
    issues = []
    widths = [row.monotonic_after_ns - row.monotonic_before_ns for row in readings]
    steps = [compare_samples(old, new) for old, new in zip(readings, readings[1:])]
    for index, width in enumerate(widths):
        flagged = ["wide_read_bracket"] if width > MAX_READ_BRACKET_NS else []
        if index:
            flagged.extend(steps[index - 1]["issues"])
        if flagged:
            issues.append({"sample": index, "issues": flagged})
    first, last = readings[0], readings[-1]
    reference = _reference_check(receipt["opening_ntp"], receipt["closing_ntp"], first, last)
    return {
        "kind": "collector_clock_continuity_dry_run",
        "samples": len(readings),
        "elapsed_lower_bound_ns": last.monotonic_before_ns - first.monotonic_after_ns,
        "widest_read_bracket_ns": max(widths),
        **{f"max_{key}": max(row[key] for row in steps)
           for key in ("gap_ns", "wall_outside_monotonic_ns", "boot_outside_monotonic_ns", "raw_outside_monotonic_ns")},
        "local_continuity": "FLAGGED" if issues else "NO_ISSUES_OBSERVED",
        "sample_issue_counts": dict(Counter(key for row in issues for key in row["issues"])),
        "sample_issues": issues,
        "reference_comparison": reference,
        "clock_calibrated": False,
        "market_data_read": False,
        "actual_counts": None,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("receipt", help="retained clock-only observation")
    parser.add_argument("output", help="new JSON diagnostic report")
    args = parser.parse_args()
    receipt, digest = data.read_json(args.receipt)
    data.write_new(args.output, {**report(receipt), "receipt_sha256": digest})


if __name__ == "__main__":
    main()
