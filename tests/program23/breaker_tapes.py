"""S22. Shared Mayne origins, executable returns and Wednesday financing."""

from dataclasses import replace

from forex_demo_lab.program23 import Quote, Watermark

from .mayne_tapes import BASE, END, H4, HOUR, J, M5, M15, V, fixture as shared


ACTIVATE = END + 2101
FILL = END + 62000
EXIT = END + 180000
DAY = 24 * HOUR
ROLLOVER = J + H4  # Thursday 00:00 UTC


def _wednesday(short, proof, overrides):
    """Move the entire H4 setup and its proofs one day earlier within week two."""
    panel, tape = shared(short=short, proof=proof, outcome="miss")
    start = J - 9 * H4
    end = END + 9 * M5
    events = []
    for e in tape:
        if e.receipt_ms < start - DAY or e.receipt_ms >= end:
            events.append(e)
        elif e.receipt_ms >= start:
            if isinstance(e, Watermark):
                events.append(replace(e, receipt_ms=e.receipt_ms - DAY, until_ms=e.until_ms - DAY))
            else:
                events.append(replace(e, receipt_ms=e.receipt_ms - DAY, source_ms=e.source_ms - DAY))

    # The unchanged calendar continues after the moved pattern. Keep the
    # bid stable through midnight, then hit the normal stop on the next M5.
    ticks = {stamp: (1500, 10) for stamp in range(end - DAY, end, M5)}
    ticks[ROLLOVER + M5] = (1289, 10)
    for stamp, bid, spread in overrides:
        ticks[stamp] = bid, spread
    events = [e for e in events if not isinstance(e, Quote) or e.source_ms not in ticks]
    for stamp, (price, spread) in ticks.items():
        bid = BASE + (3000 - price if short else price)
        events.append(Quote(seq=1, order=1, source_ms=stamp, receipt_ms=stamp,
                            bid=bid, ask=bid + spread))
    events.sort(key=lambda e: (e.receipt_ms, isinstance(e, Watermark)))
    panel = replace(panel, funded_ms=panel.funded_ms - DAY)
    return panel, tuple(replace(e, seq=i, order=i) for i, e in enumerate(events, 1))


def fixture(*, short=False, outcome="target", proof=100, overrides=()):
    """Use the S15 bid reflection and absolute UTC overrides, before reflection."""
    if outcome == "wednesday":
        return _wednesday(short, proof, overrides)
    if outcome in ("gap", "miss"):
        # D's ordinary miss still reaches B. Keep both B sides passive until
        # the gap or expiry. A caller can explicitly set a different return.
        changes = ((END + 60000, 1461, 10), (FILL, 1200 if outcome == "gap" else 1461, 10))
        overrides = changes + tuple(overrides)
        outcome = "miss"
    return shared(short=short, outcome=outcome, proof=proof, overrides=overrides)
