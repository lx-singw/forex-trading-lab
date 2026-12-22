"""S20. One EURUSD raid and two consecutive opportunities with real prior plans."""

from dataclasses import replace
from datetime import timedelta

from forex_demo_lab.program23 import Quote, Watermark

from .ict_tapes import BASE, DAY, M5, at, fixture as day_tape
from .ote_tapes import OPEN, PREFIX, midnight


S = at(8, 35)
M = S + M5
N = M + M5
END = N + M5
FILL = END + 120000
EXIT = END + 4 * M5
CLOSE = at(16)


def fixture(*, day=DAY, short=False, raid=S, shift=M, target=2000, delay=1000,
            outcome="target", overrides=(), proofs=()):
    """All offsets are New York wall milliseconds before reflection.

    The raid and shift arguments set the scheduled starts of S and M. The
    overrides are (offset, bid, spread). Proofs are (scheduled end, lag).
    """
    if outcome not in ("target", "stop", "gap", "clock"):
        raise ValueError("invalid raid outcome")
    if shift < raid + M5 or raid < OPEN or raid % M5 or shift % M5:
        raise ValueError("invalid raid or shift")
    ticks = {}
    for i, candle in enumerate(PREFIX):
        start = at(7, 45) + i * M5
        if start < raid:
            for j, bid in enumerate(candle):
                ticks[start + j * 60000] = (bid, 10)
    for t in (*range(S, raid, M5), *range(raid + M5, shift, M5)):
        ticks[t], ticks[t + 60000] = (1260, 10), (1300, 10)

    for delta, bid in ((0, 1260), (5000, 1219), (10000, 1195), (13000, 1190),
                       (30000, 1180), (70000, 1225), (73000, 1230), (120000, 1300),
                       (240000, 1240)):
        ticks[raid + delta] = bid, 10
    for delta, bid in ((0, 1240), (30000, 1210), (180000, 1410), (240000, 1390)):
        ticks[shift + delta] = bid, 10
    for delta, bid in ((0, 1390), (3000, 1390), (4000, 1390), (60000, 1340),
                       (120000, 1420), (240000, 1400)):
        ticks[shift + M5 + delta] = bid, 10

    # At the first return the bid trades through 1340, but the ask misses.
    end = shift + 2 * M5
    for delta, bid in ((0, 1400), (3000, 1400), (4000, 1400), (60000, 1338), (120000, 1330)):
        ticks[end + delta] = bid, 10
    if outcome != "clock":
        ticks[end + 4 * M5] = {"target": target, "stop": 1179, "gap": 1100}[outcome], 10
    ticks[CLOSE] = 1350, 10
    for stamp, bid, spread in overrides:
        ticks[stamp] = bid, spread

    marks = {t: 1000 for t in range(at(6, 5), at(11, 5), M5)}
    for boundary, lag in ((end, delay), *proofs):
        marks = {t: d for t, d in marks.items() if not boundary < t <= boundary + lag}
        marks[boundary] = lag
    return day_tape(day=day, short=short, plan_delay=1000,
                    reference=(target, 800, target - 300 if target == 2000 else target - 200),
                    quotes=tuple((stamp, *q) for stamp, q in ticks.items()),
                    proofs=tuple(marks.items()))


def two_days():
    """S02 H08. Keep all of Tuesday as Wednesday's actual daily reference."""
    first, tuesday = fixture(outcome="stop", overrides=((at(12), 1900, 10),
                                                        (at(15, 55), 1800, 10)))
    second, wednesday = fixture(day=DAY + timedelta(days=1), target=1900,
                                overrides=((S + 30000, 1190, 10), (N + 60000, 1305, 10),
                                           (FILL, 1295, 10)))
    start, join, end = first.funded_ms, first.partition.end_ms, second.partition.end_ms
    plan = replace(first, sessions=first.sessions + second.sessions[-1:], partition=second.partition)
    quotes = [q for q in tuesday if type(q) is Quote]
    quotes.extend(q for q in wednesday if type(q) is Quote and q.source_ms >= join)
    # Rebuild a single cursor. Each M5 closes one second after its boundary
    # except the final watermark that seals the synthetic partition at end.
    marks = [Watermark(seq=1, order=1, receipt_ms=min(end, t + 1000), until_ms=t)
             for t in range(start + M5, end + 1, M5)]
    ordered = sorted(quotes + marks, key=lambda e: e.receipt_ms)
    return plan, tuple(replace(e, seq=n, order=n) for n, e in enumerate(ordered, 1))
