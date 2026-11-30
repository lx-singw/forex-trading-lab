"""Audit completed-bar opening evidence on an invented receipt tape."""

import argparse
from bisect import bisect_right
from fractions import Fraction

from forex_demo_lab.reconstruction import ohlc
from forex_demo_lab.trendline import data, fills, quotes


def spread_pips(quote):
    return (Fraction(quote.ask) - Fraction(quote.bid)) / fills.PIP


def reconstruct_opening(tape, window, as_of, expires_at):
    sealed_at = window.end + tape.calendar.delay
    result = {
        "start": window.start,
        "end": window.end,
        "scheduled_seal_at": sealed_at,
        "seal_by_expiry": sealed_at <= expires_at,
    }
    if as_of < sealed_at:
        return {**result, "status": "PENDING_COMPLETED_BAR"}

    observed = [quote for quote in tape.prefix(as_of) if window.start <= quote.source < window.end]
    sealed = [quote for quote in observed if quote.time <= sealed_at]
    result["observed_after_seal"] = len(observed) - len(sealed)
    if not sealed:
        return {**result, "status": "MISSING_QUOTE_BY_SEAL"}

    first = sealed[0]
    bar = ohlc([{"bid": quote.bid} for quote in sealed], "bid")
    boundary_pair = first.source == first.time == window.start
    return {
        **result,
        "status": "COMPLETED_BAR_AVAILABLE" if sealed_at <= expires_at else "COMPLETED_BAR_AFTER_EXPIRY",
        "bid_ohlc": {key: fills.text(price) for key, price in bar.items()},
        "first_quote": {
            "source_at": first.source,
            "received_at": first.time,
            "sequence": first.sequence,
            "bid": fills.text(first.bid),
            "ask": fills.text(first.ask),
            "spread_pips": fills.text(spread_pips(first)),
        },
        "source_lag_ms": first.source - window.start,
        "receipt_lag_ms": first.time - window.start,
        "minimum_sealed_spread_pips": fills.text(min(spread_pips(quote) for quote in sealed)),
        "boundary_pair_observed": boundary_pair,
        "sealed_quote_count": len(sealed),
        "sealed_quote_lineage_sha256": data.digest([quote.record() for quote in sealed]),
    }


def audit(tape, *, trigger_end, decision_at, as_of):
    if not isinstance(tape, quotes.Tape) or tape.geometry_source.record()["partition"] != "development":
        raise ValueError("invented development receipt tape required")
    for stamp in (trigger_end, decision_at, as_of):
        data.integer(stamp)
    if not tape.calendar.start <= trigger_end <= decision_at <= as_of <= tape.calendar.end + 60000:
        raise ValueError("ordered trigger, decision and cutoff required within tape scope")
    if tape.liquidation not in tape.starts:
        raise ValueError("Level B liquidation must be a scheduled H1 opening")
    h4 = tape.calendar.frame("H4")
    trigger_index = next((index for index, window in enumerate(h4) if window.end == trigger_end), None)
    if trigger_index is None:
        raise ValueError("declared H4 close required")

    published = tape.publications(tape.prefix(decision_at), decision_at)
    trigger = h4[trigger_index]
    parent = next((bar for bar in published if bar.timeframe == "H4" and bar.start == trigger.start), None)
    expiry = h4[trigger_index + 1].end if trigger_index + 1 < len(h4) else None
    result = {
        "kind": "invented_completed_bar_opening_audit",
        "calendar_sha256": tape.calendar.sha256,
        "trigger_end": trigger_end,
        "decision_at": decision_at,
        "as_of": as_of,
        "h4_available_at": parent.available if parent else None,
        "expires_at": expiry,
        "opening": None,
        "market_source_admitted": False,
        "actual_counts": None,
    }
    if parent is None:
        return {**result, "status": "H4_UNAVAILABLE_AT_DECISION"}
    index = bisect_right(tape.starts, decision_at)
    if expiry is None or index >= len(tape.windows) or tape.starts[index] >= min(expiry, tape.liquidation):
        return {**result, "status": "NO_SCHEDULED_ENTRY"}
    opening = reconstruct_opening(tape, tape.windows[index], as_of, expiry)
    return {**result, "status": opening["status"], "opening": opening}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tape", help="invented development quote tape JSON")
    parser.add_argument("output", help="new JSON diagnostic report path")
    for name in ("trigger-end", "decision-at", "as-of"):
        parser.add_argument(f"--{name}", type=int, required=True)
    args = parser.parse_args()
    document, sha256 = data.read_json(args.tape)
    result = audit(quotes.Tape(document), trigger_end=args.trigger_end, decision_at=args.decision_at, as_of=args.as_of)
    data.write_new(args.output, {**result, "input_sha256": sha256})


if __name__ == "__main__":
    main()
