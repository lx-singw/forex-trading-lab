"""Verify the pinned Market History gap metadata against the EV holiday scenario."""

import argparse
from collections import Counter
from datetime import UTC, datetime

from forex_demo_lab.trendline import data
from tools.ev_calendar_224 import ordinary_open
from tools.ev_holiday_calendar_232 import HOLIDAY_RANGES, START

MINUTE = 60
HOUR = 60 * MINUTE
REPORTS = data.ROOT / "reports/trendline-source-240"
CASES = (
    ("new-year-2020", 0, "684bdf1ef153b5121447209a35b4d56e14a42a9a9b9c50f0d4e13a1e59d9a05b"),
    ("christmas-2020", HOUR, "d6d332e964b7ed57e18ee6a4db77890ce6a8f9783c40e76cb5711447cb432953"),
    ("new-year-2021", HOUR, "0bcfcac7661258dd2b51708d3ada1052e0c06bcf9f69e07b28c72abede4e2361"),
)


def utc_minute(label):
    stamp = datetime.fromisoformat(label)
    if stamp.utcoffset() != UTC.utcoffset(stamp) or stamp.second or stamp.microsecond:
        raise ValueError(f"expected a UTC minute label: {label}")
    return int(stamp.timestamp())


def compare(response, start, end, before):
    identity = {"dataset": "fx/global", "feed": "swfx", "ticker": "EURUSD", "timeframe": "1m",
                "references": 8, "reliable": True}
    if any(response.get(key) != value for key, value in identity.items()):
        raise ValueError("unexpected gap-map identity")
    first, stop = start - before, end + HOUR
    if (utc_minute(response["start"]), utc_minute(response["end"]) + MINUTE) != (first, stop):
        raise ValueError("query bounds differ from the declared scope")
    minutes = {}
    reasons = Counter()
    for row in response["ranges"]:
        left, right = utc_minute(row["start"]), utc_minute(row["end"])
        slots = range(left, right, MINUTE)
        if not first <= left < right <= stop or len(slots) != row["bars"] or minutes.keys() & slots:
            raise ValueError("invalid or overlapping gap range")
        minutes.update(dict.fromkeys(slots, row["kind"]))
        if row.get("reason") and row["kind"] != "venue_break":
            reasons[row["reason"]] += len(slots)
    missing = Counter(minutes.values())
    breakdown = {kind: missing[kind] for kind in ("venue_break", "this_ticker", "market_wide")}
    size = (stop - first) // MINUTE
    if (response["bars"] != size or response["present"] + len(minutes) != size
            or sum(breakdown.values()) != len(minutes)
            or response["missing"] != {**breakdown, "reasons": dict(reasons)}):
        raise ValueError("gap counts do not reconcile")
    holiday = set(range(start, end, MINUTE))
    if not all(minutes.get(slot) == "venue_break" for slot in holiday):
        raise ValueError("an EV holiday minute lacks venue-break corroboration")
    # The API clips missing ranges to the query. Its break labels include the final minute.
    (notice,) = response["breaks"]
    left = utc_minute(notice["start"])
    right = utc_minute(notice["end"]) + MINUTE
    if {slot for slot in range(first, stop, MINUTE) if left <= slot < right} != {
        slot for slot, kind in minutes.items() if kind == "venue_break"
    }:
        raise ValueError("published break and in-query venue gaps differ")
    notice_hours = set(range(max(left, START // 1000), right, HOUR))
    if left % HOUR or right % HOUR or {slot for slot in notice_hours if ordinary_open(slot)} != set(
        range(start, end, HOUR)
    ):
        raise ValueError("break adds or removes ordinary session hours relative to the EV scenario")
    return {
        "ev_hours_corroborated": (end - start) // HOUR,
        "tested_missing_minutes": len(holiday),
        "query_minutes": size,
        "present_minutes": response["present"],
        "missing": breakdown,
        "following_hour": dict(Counter(minutes.get(slot, "present") for slot in range(end, stop, MINUTE))),
        "break_end_exclusive_utc": datetime.fromtimestamp(right, UTC).isoformat(),
    }


def report():
    results = {}
    for (name, before, expected_digest), (start, end) in zip(CASES, HOLIDAY_RANGES, strict=True):
        response, digest = data.read_json(REPORTS / f"{name}-response.json")
        if digest != expected_digest:
            raise ValueError(f"{name}: gap-map digest differs from Sprint 240")
        results[name] = {"response_sha256": digest, **compare(response, utc_minute(start), utc_minute(end), before)}
    return {
        "kind": "market_history_swfx_gap_metadata_audit",
        "cases": results,
        "ev_hours_corroborated": sum(row["ev_hours_corroborated"] for row in results.values()),
        "calendar_qualified": False,
        "market_source_admitted": False,
        "market_data_read": False,
        "actual_counts": None,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", help="new JSON diagnostic report path")
    args = parser.parse_args()
    data.write_new(args.output, report())


if __name__ == "__main__":
    main()
