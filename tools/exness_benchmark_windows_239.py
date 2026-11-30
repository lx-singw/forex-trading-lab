"""Map the reviewed weekend selection metadata to nominal H1 benchmark windows."""

import argparse
from collections import Counter

from forex_demo_lab.elliott_sessions_146 import HOUR
from forex_demo_lab.trendline import data
from tools.exness_delayed_opening_237 import load_calendar

EVIDENCE_PATH = "reports/trendline-source-237/openings.json"
EVIDENCE_SHA256 = "adb653100f3d7cb5485f07cdee6d403bc3c8ea68bda2a949eb904442a08cbde5"


def native_window(start, end):
    """Compare a scheduled interval with the whole-hour H1 on the same clock."""
    grid_start = start - start % HOUR
    grid_end = grid_start + HOUR
    if not grid_start <= start < end <= grid_end:
        raise ValueError("one nonempty interval within a nominal H1 is required")
    return {
        "native_start_ms": grid_start,
        "native_end_ms": grid_end,
        "outside_selected_before_ms": start - grid_start,
        "outside_selected_after_ms": grid_end - end,
        "same_interval": (start, end) == (grid_start, grid_end),
    }


def report():
    receipt, digest = data.read_json(data.ROOT / EVIDENCE_PATH)
    if digest != EVIDENCE_SHA256 or receipt["status"] != "complete":
        raise ValueError("exact Sprint 237 opening diagnostic required")
    calendar = load_calendar()
    scheduled = {window.start: window.end for window in calendar.frame("H1")}
    rows = []
    for month, audit in receipt["months"].items():
        for model, evidence in audit["models"].items():
            for opening in evidence["weekends"]:
                start, end = opening["opening_ms"], opening["opening_end_ms"]
                if scheduled.get(start) != end:
                    raise ValueError("sampled opening does not match the retained calendar")
                rows.append({
                    "month": month,
                    "model": model,
                    **opening,
                    **native_window(start, end),
                    "completed_bar_deadline_met": opening["minimum_completed_bar_receipt_minus_expiry_ms"] <= 0,
                })

    by_model = {}
    for row in rows:
        counts = by_model.setdefault(row["model"], Counter())
        counts["windows"] += 1
        counts["same_interval"] += row["same_interval"]
        counts["completed_bar_deadline_met"] += row["completed_bar_deadline_met"]

    return {
        "kind": "exness_nominal_h1_benchmark_windows",
        "opening_report_sha256": digest,
        "calendar_sha256": calendar.sha256,
        "summary": {name: dict(counts) for name, counts in by_model.items()},
        "windows": rows,
        "benchmark_observed": False,
        "market_source_admitted": False,
        "market_data_read": False,
        "actual_counts": None,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", help="new JSON benchmark window report path")
    args = parser.parse_args()
    data.write_new(args.output, report())


if __name__ == "__main__":
    main()
