"""A small invented session with an independent set of control totals.

All deadlines, age bounds and intervals here are test values. No reader or policy
authorization. This witness cannot be used to qualify a source.
"""

from forex_demo_lab.program23.events import InputError, Quote, Watermark
from forex_demo_lab.program23.sequence import Sequencer


M5 = 300_000
END = 3 * M5
# Unique quote count in each slot, first and last source times, longest gap,
# exact redeliveries, and the required exclusive watermark.
CONTROL = ((2, 0, 2), 0, 899_900, 300_100, 1, END)


def example():
    quotes = tuple(Quote(seq=i, order=i, source_ms=t, receipt_ms=t+2,
                         bid=100_000+i, ask=100_010+i)
                   for i, t in enumerate((0, 299_900, 600_000, 899_900), 1))
    return (quotes[0], *quotes, Watermark(seq=5, order=5, until_ms=END, receipt_ms=END+5))


def _require(ok, reason):
    if not ok:
        raise InputError(reason)


def reconcile(events):
    """Require evidence for the entire invented interval, including its quiet middle."""
    cursor = Sequencer()
    counts = [0, 0, 0]
    times = []
    duplicates = 0
    bid_since = ask_since = None
    for item in events:
        _require(type(item) in (Quote, Watermark), "unexpected-record")
        if cursor.push(item) is None:
            duplicates += 1
            continue
        hi = item.receipt_bounds[1]
        if type(item) is Watermark:
            _require(item.until_ms == END and hi <= END + 10, "finality")
            continue
        first, last = item.source_bounds
        _require(0 <= first <= last < END and first // M5 == last // M5, "slot-uncertain")
        _require(hi - first <= 5, "transport")
        if item.bid_updated:
            bid_since = first
        if item.ask_updated:
            ask_since = first
        _require(item.tradeable and hi - min(bid_since, ask_since) <= 100, "side-unavailable")
        slot = first // M5
        if slot == 2 and not counts[2]:
            _require(hi < 2*M5 + 5, "opening")
        counts[slot] += 1
        times.append(item.source_ms)
        if slot in (0, 2) and counts[slot] == 2:
            deadline = (slot + 1) * M5
            _require(hi < deadline and deadline - min(bid_since, ask_since) <= 100, "mark")
    _require(cursor.final_before_ms == END, "unproven-quiet")
    _require(len(times) >= 2, "missing-history")
    longest = max(b-a for a, b in zip(times, times[1:]))
    observed = tuple(counts), times[0], times[-1], longest, duplicates, cursor.final_before_ms
    _require(cursor.count == 5 and observed == CONTROL, "control-totals")
    return observed
