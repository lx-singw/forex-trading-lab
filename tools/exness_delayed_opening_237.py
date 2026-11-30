"""Check the selected openings in two pinned Exness archive samples."""

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter
import csv
import hashlib
import http.client
import json
import zipfile

from forex_demo_lab.exness_diagnostics_b import month_bounds
from forex_demo_lab.trendline import data, historical_calendar
from tools import exness_2022_calendar_220 as schedule
from tools import exness_h4_opening_213 as july
from tools import exness_opening_212 as january

SAMPLES = (
    ("2022-01", january.PATH, january.LENGTH, january.SHA256, 748_560),
    (july.MONTH, july.PATH, july.LENGTH, july.SHA256, 1_626_091),
)
CALENDAR_REPORT = "reports/trendline-source-220/exness-2022-calendar.json"
CALENDAR_SHA256 = "c2b0925223b560bbbcc4623b9bf8fbd6150ba05347c893f1cae7d2cf6665373f"
DELAY = 2000
REGULAR_MODELS = ("clock", "first_archived_quote_label")


def load_calendar():
    receipt, digest = data.read_json(data.ROOT / CALENDAR_REPORT)
    if digest != CALENDAR_SHA256:
        raise ValueError("retained Exness calendar differs from Sprint 220")
    record = receipt["calendar"]
    if data.digest(record) != receipt["calendar_sha256"]:
        raise ValueError("Exness calendar binding mismatch")
    return historical_calendar.Calendar.from_record(
        record, sha256=receipt["calendar_sha256"], start=schedule.START,
        development_start=schedule.START, end=schedule.END, delay=DELAY,
    )


def selection(hours, starts, *, close, expiry, decision, liquidation, month_end):
    index = bisect_right(starts, decision)
    if index >= len(hours):
        return None
    hour = hours[index]
    if hour.start < close or hour.start >= min(expiry, liquidation) or hour.end > month_end:
        return None
    return hour


def classify(calendar, first, month, weekend_reopens):
    """Use quote labels for the scenario and keep actual receipt status unknown."""
    hours, parents = (calendar.frame(frame) for frame in ("H1", "H4"))
    starts = tuple(hour.start for hour in hours)
    month_start, month_end = (int(stamp.timestamp()) * 1000 for stamp in month_bounds(month))
    skips = {name: Counter() for name in REGULAR_MODELS}
    chosen = {name: [] for name in REGULAR_MODELS}
    weekends = {name: [] for name in REGULAR_MODELS}
    n_triggers = 0
    for trigger, next_h4 in zip(parents, parents[1:]):
        if not month_start <= trigger.start < trigger.end <= month_end:
            continue
        n_triggers += 1
        first_candidate = starts[bisect_left(starts, trigger.end)]
        expiry = next_h4.end
        for name in REGULAR_MODELS:
            if any(child not in first for child in trigger.children):
                skips[name]["missing_h4_child"] += 1
                continue
            if name == "first_archived_quote_label" and first_candidate not in first:
                skips[name]["missing_quote_label_for_decision"] += 1
                continue
            release = trigger.end if name == "clock" else first_candidate + first[first_candidate][0]
            decision = release + DELAY
            hour = selection(hours, starts, close=trigger.end, expiry=expiry, decision=decision,
                             liquidation=starts[-1], month_end=month_end)
            if hour is None:
                skips[name]["no_entry_slot_in_sample"] += 1
                continue
            if hour.start not in first:
                skips[name]["missing_selected_opening_pair"] += 1
                continue
            pair = first[hour.start]
            remaining_ms = expiry - (hour.end + calendar.delay)
            chosen[name].append((pair, remaining_ms))
            if first_candidate in weekend_reopens:
                weekends[name].append({
                    "h4_close_ms": trigger.end,
                    "opening_ms": hour.start,
                    "opening_end_ms": hour.end,
                    "source_label_lag_ms": pair[0],
                    "expiry_ms": expiry,
                    "minimum_completed_bar_receipt_minus_expiry_ms": -remaining_ms,
                })

    return {
        "h4_triggers_in_month": n_triggers,
        "models": {
            name: {
                "skips": dict(skips[name]),
                "selected_slot_pairs": january.summarize([pair for pair, _ in chosen[name]]),
                "too_late_as_completed_bar": sum(remaining_ms < 0 for _, remaining_ms in chosen[name]),
                "weekends": weekends[name],
            }
            for name in REGULAR_MODELS
        },
    }


def diagnose(body, sample, calendar):
    month, _, length, digest, row_count = sample
    month_hours, weekend_children = january.month_schedule(month)
    rows = january.archive_rows(body, length=length, sha256=digest, member=f"Exness_EURUSD_{month.replace('-', '_')}.csv")
    first, total, outside = january.first_pairs(rows, month_hours)
    if total != row_count or outside or len(first) != len(month_hours):
        raise ValueError("prior archive coverage did not reproduce")
    reopens = frozenset(stamp for stamp, _ in weekend_children)
    return {"archive_sha256": digest, "archive_rows": total, **classify(calendar, first, month, reopens)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", help="new JSON diagnostic report path")
    args = parser.parse_args()
    scope = (data.ROOT / "docs/trendline/RESULTS-237.md").read_bytes().split(b"\n## Results\n", 1)[0]
    report = {
        "kind": "exness_delayed_entry_opening_evidence_diagnostic",
        "scope_sha256": hashlib.sha256(scope).hexdigest(),
        "status": "stopped",
        "assumed_delay_ms": DELAY,
        "calendar_report_sha256": CALENDAR_SHA256,
        "months": {},
        "observed_receipt_times_available": False,
        "market_source_admitted": False,
        "actual_strategy_counts": None,
    }

    with data.no_links(args.output).open("x", encoding="utf-8", newline="\n") as output:
        month = None
        try:
            calendar = load_calendar()
            for sample in SAMPLES:
                month, path, length, _, _ = sample
                report["months"][month] = diagnose(january.download(path=path, length=length), sample, calendar)
            report["status"] = "complete"
        except (OSError, ValueError, http.client.HTTPException, csv.Error, zipfile.BadZipFile) as error:
            report.update(stopped_at_month=month, error_type=type(error).__name__)
        output.write(json.dumps(report, indent=2) + "\n")
    if report["status"] != "complete":
        raise SystemExit("delayed-entry opening diagnostic stopped")


if __name__ == "__main__":
    main()
