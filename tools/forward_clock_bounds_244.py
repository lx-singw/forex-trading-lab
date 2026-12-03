"""Compare invented opening receipts with bounded source and collector clocks."""

import argparse
from dataclasses import dataclass

from forex_demo_lab.trendline import data
from tools.forward_opening_receipts_243 import utc_nanoseconds


@dataclass(frozen=True)
class UtcBounds:
    """Inclusive earliest and latest UTC epoch nanoseconds."""

    earliest: int
    latest: int

    def __post_init__(self):
        data.integer(self.earliest)
        data.integer(self.latest)
        if self.earliest > self.latest:
            raise ValueError("clock bounds are reversed")

    def contains(self, instant):
        return self.earliest <= instant <= self.latest


def decision_position(decision, opening):
    if decision is None:
        return "UNRESOLVED"
    if decision.latest < opening:
        return "BEFORE_OPENING"
    if decision.earliest >= opening:
        return "AT_OR_AFTER_OPENING"
    return "UNRESOLVED"


def compare_opening(opening, *, source, receipt, decision, local_decision_ordinal, local_quote_ordinal):
    """Check UTC timing and known local event order independently."""
    for value in (opening, local_decision_ordinal, local_quote_ordinal):
        data.integer(value)
    if local_decision_ordinal == local_quote_ordinal:
        raise ValueError("local decision and quote require distinct ordinals")
    local_precedes = local_decision_ordinal < local_quote_ordinal

    contradiction = source is not None and receipt is not None and source.earliest > receipt.latest
    if decision is not None and receipt is not None:
        earlier, later = (decision, receipt) if local_precedes else (receipt, decision)
        contradiction = contradiction or earlier.earliest > later.latest
    if not local_precedes and source is not None and decision is not None:
        contradiction = contradiction or source.earliest > decision.latest

    boundary = UtcBounds(opening, opening)
    if contradiction:
        pair = "CLOCK_CONTRADICTION"
    elif source == boundary == receipt:
        pair = "AT_BOUNDARY"
    elif any(bounds is not None and not bounds.contains(opening) for bounds in (source, receipt)):
        pair = "OUTSIDE_BOUNDARY"
    else:
        pair = "UNRESOLVED"

    return {
        "paired_quote_boundary": pair,
        "decision_vs_opening": decision_position(decision, opening) if not contradiction else "CLOCK_CONTRADICTION",
        "local_decision_before_quote": local_precedes,
    }


def report():
    opening = utc_nanoseconds("2027-01-06T14:00:00Z")
    exact = UtcBounds(opening, opening)
    near = UtcBounds(opening - 1_000_000, opening + 1_000_000)
    late = UtcBounds(opening + 10_000_000, opening + 12_000_000)
    earlier = UtcBounds(opening - 20_000_000, opening - 10_000_000)
    cases = {
        "exact": (exact, exact, earlier, 7, 8),
        "uncertain_with_known_local_order": (near, near, near, 7, 8),
        "receipt_definitely_late": (near, late, earlier, 7, 8),
        "unknown_source_clock": (None, exact, earlier, 7, 8),
        "decision_exactly_at_opening": (exact, exact, exact, 7, 8),
        "source_cannot_precede_receipt": (late, near, earlier, 7, 8),
        "local_order_conflicts_with_utc_bounds": (exact, exact, late, 7, 8),
    }
    return {
        "kind": "invented_forward_opening_clock_bounds",
        "cases": {
            name: compare_opening(opening, source=source, receipt=receipt, decision=decision,
                                  local_decision_ordinal=decision_order, local_quote_ordinal=quote_order)
            for name, (source, receipt, decision, decision_order, quote_order) in cases.items()
        },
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
