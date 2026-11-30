"""Check exact-time ordering on invented forward EURUSD opening receipts."""

import argparse
import re
from datetime import UTC, datetime

from forex_demo_lab.trendline import data

EPOCH = datetime(1970, 1, 1, tzinfo=UTC)
NANOSECONDS = 1_000_000_000
NS_PER_MS = 1_000_000
UTC_LABEL = re.compile(r"(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})(?:\.(\d{1,9}))?Z")


def utc_nanoseconds(label):
    match = UTC_LABEL.fullmatch(label)
    if match is None:
        raise ValueError("UTC timestamp with up to nine fractional digits required")
    whole, fraction = match.groups()
    elapsed = datetime.fromisoformat(whole + "+00:00") - EPOCH
    return (elapsed.days * 86_400 + elapsed.seconds) * NANOSECONDS + int((fraction or "").ljust(9, "0"))


def opening_timing(opening_at, source_at, received_at, decision_at, *, quote_ordinal, decision_ordinal):
    """Compare one invented paired quote and one decision on a shared clock."""
    opening, source, received, decision = map(utc_nanoseconds, (opening_at, source_at, received_at, decision_at))
    for ordinal in (quote_ordinal, decision_ordinal):
        data.integer(ordinal)
    if source > received:
        raise ValueError("source leads the receipt on the declared shared clock")
    if received == decision and quote_ordinal == decision_ordinal:
        raise ValueError("distinct receipt ordinals required at a timestamp tie")

    exact_boundary = source == opening == received
    rounded_boundary = source // NS_PER_MS == opening // NS_PER_MS == received // NS_PER_MS
    ordered = (decision, decision_ordinal) < (received, quote_ordinal)
    return {
        "source_offset_ns": source - opening,
        "receipt_offset_ns": received - opening,
        "decision_offset_ns": decision - opening,
        "exact_boundary_pair": exact_boundary,
        "false_boundary_if_floored_to_ms": rounded_boundary and not exact_boundary,
        "decision_precedes_receipt": ordered,
        "opening_is_strictly_after_decision": opening > decision,
    }


def report():
    weekday = "2027-01-06T14:00:00"
    sunday = "2027-01-10T22:00:00"
    cases = (
        ("exact_open", weekday, "Z", "Z", "2027-01-06T13:59:59.999999999Z", 5, 4),
        ("late_source_and_receipt", weekday, ".000000001Z", ".000000002Z", "2027-01-06T13:59:59.999999999Z", 5, 4),
        ("on_time_source_late_receipt", weekday, "Z", ".000000001Z", "2027-01-06T13:59:59.999999999Z", 5, 4),
        ("decision_then_quote_at_boundary", weekday, "Z", "Z", weekday + "Z", 5, 4),
        ("reopen_quote_before_decision", sunday, ".020Z", ".070Z", sunday + ".130Z", 5, 6),
    )
    return {
        "kind": "invented_forward_opening_receipt_diagnostic",
        "cases": {
            name: opening_timing(start + "Z", start + source, start + received, decision,
                                 quote_ordinal=quote_order, decision_ordinal=decision_order)
            for name, start, source, received, decision, quote_order, decision_order in cases
        },
        "market_data_read": False,
        "market_source_admitted": False,
        "actual_counts": None,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", help="new JSON diagnostic report path")
    args = parser.parse_args()
    data.write_new(args.output, report())


if __name__ == "__main__":
    main()
