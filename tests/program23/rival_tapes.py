"""S24. Two eligible H4 maps compete on the same bar or across a rollover."""

from forex_demo_lab.program23 import Quote, Watermark
from forex_demo_lab.program23.cutoffs import Partition
from forex_demo_lab.program23.jea_a import Panel

from . import mayne_tapes as m


BASE = m.BASE
H4 = m.H4
M5 = m.M5
FIRST = m.J - 24 * m.HOUR
TIED_FIRST = FIRST + 5 * H4
SECOND = FIRST + 8 * H4
F = SECOND + 3 * H4
END = F + H4
ACTIVATE = END + 2101
FILL = END + 4000
EXIT = END + 60000


# Descending lows into the second R avoid an intervening pivot low.
# The second R is the bearish origin candle. Its low equals the edge,
# so only the first R can be the nearest pivot strictly beyond both.
_LATER = (
    (1200, 2500, 1180, 1920),   # First J and its T center
    (1920, 1960, 1840, 1900),
    (1900, 1930, 1790, 1880),
    (1880, 2050, 1740, 1950),   # Second H
    (1950, 2000, 1670, 1760),
    (1740, 1750, 1550, 1590),   # Second R and block
    (1590, 1800, 1560, 1720),
    (1720, 1880, 1700, 1840),
    (1840, 2300, 1780, 2170),   # Second J and its T center
    (2170, 2200, 1920, 2080),
    (2080, 2110, 1830, 1880),
)


# Cross the newer H (1650) and then the earlier surviving H (2050).
# Both have the same R, distinct origin candles and one shared T center.
_TIED = (
    (1200, 1300, 250, 1150),
    (1150, 1500, 1050, 1330),
    (1330, 2050, 1100, 1320),
    (1320, 1450, 350, 1400),
    *m._LARGE[3:6],
    (1300, 1450, 500, 1220),
    *m._LARGE[7:9],
    (1200, 1830, 1180, 1790),
    (1790, 1880, 1450, 1820),
    (1820, 1950, 1550, 1700),
    (1700, 3500, 1620, 2170),
    (2170, 2200, 2010, 2080),
    (2080, 2110, 1990, 2050),
)


def fixture(*, narrow=False, buy=False, tied=False, staggered=False, overrides=()):
    """One publication can confirm both failures, even when the older lacks room.

    Overrides are (absolute UTC ms, bid offset, spread) before reflection.
    Buy means purchase on failure of two previously bearish maps.
    """
    end = m.CALENDAR[-1].end_ms
    if (tied or staggered) and (narrow or buy or tied and staggered):
        raise ValueError("use the wider sale for a publication tie or a staggered visit")
    first = TIED_FIRST if tied else FIRST
    panel = Panel(m.CALENDAR, m.CALENDAR[0].start_ms - 1, first,
                  Partition(end - 1000, end - 1000, end))
    target, low, close = (1000, 1030, 1070) if narrow else (500, 930, 980)
    bids = {t: (1200 if t < FIRST else target, 10)
            for day in panel.sessions for t in range(day.start_ms, day.end_ms, M5)}
    history = list(_TIED if tied else (*m._LARGE[:9], *_LATER))
    if not tied:
        history[1] = (1100, 1200, 350, 1150)
        history[6] = (1300, 1450, target, 1220)
    for i, values in enumerate(history, 11 - len(history)):
        for j in range(48):
            bids[FIRST + i * H4 + j * M5] = values[j // 12], 10
    # Visit the newer block at 1700 first, then the older one at 1370.
    # In the staggered case, the newer sale fills before the second visit.
    if staggered:
        returns = ((1880, 1700, 1420, 1450), (1450, 1370, low, close))
        fill = 1550
    else:
        returns = ((2050 if tied else 1880, 1700, 1370, low, close),)
        fill = 1160 if buy else 1150
    for start, path in enumerate(returns):
        for i in range(48):
            bids[F + start * H4 + i * M5] = path[min(i, len(path) - 1)], 10
    last = F + len(returns) * H4
    for stamp in (END, ACTIVATE - 1, ACTIVATE):
        bids[stamp] = returns[0][-1], 10
    bids[FILL] = fill, 10
    bids[last] = close, 10
    bids[last + 60000] = bids[end - 1000] = target, 10
    for stamp, bid, spread in overrides:
        bids[stamp] = bid, spread

    marks = {d.end_ms: d.end_ms for d in panel.sessions[4::5]}
    marks.update((t, t + 100) for t in range(FIRST - 9 * H4, last + H4, H4))
    pending = [(t, False, data) for t, data in bids.items()]
    pending.extend((stamp, True, until) for until, stamp in marks.items())
    tape = []
    for n, (stamp, proof, data) in enumerate(sorted(pending), 1):
        if proof:
            tape.append(Watermark(seq=n, order=n, receipt_ms=stamp, until_ms=data))
        else:
            price, spread = data
            bid = BASE + (3000 - price if buy else price)
            tape.append(Quote(seq=n, order=n, receipt_ms=stamp, source_ms=stamp,
                              bid=bid, ask=bid + spread))
    return panel, tuple(tape)
