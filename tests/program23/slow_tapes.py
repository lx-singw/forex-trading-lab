"""S23. Independent H4 destination, hourly break and M10 slowing approach."""

from datetime import date, time

from forex_demo_lab.program23 import Quote, Watermark
from forex_demo_lab.program23.civil import UTC, civil_ms, sessions
from forex_demo_lab.program23.cutoffs import Partition
from forex_demo_lab.program23.jea_a import Panel

from .jea_tapes import BASE, HOUR, _SWINGS


CALENDAR = sessions(date(2000, 5, 1), weeks=2)
M10 = HOUR // 6
DAY = civil_ms(CALENDAR[-1].day, time(0), UTC)
START = DAY + 9 * HOUR
D = START + 2 * HOUR
E = D + 2 * HOUR
END = DAY + 15 * HOUR
T = END - 2 * M10
ENTRY = END + 2101
EXIT = END + 3000

# OHLC in chart points. Timestamp the actual bids in order O, H, L, C.
BASES = ((1320, 1355, 1320, 1340), (1340, 1360, 1328, 1340),
         (1340, 1345, 1230, 1250), (1250, 1290, 1210, 1240))
APPROACH = ((1120, 1140, 1100, 1120), (1120, 1180, 1110, 1170),
            (1170, 1230, 1160, 1220), (1220, 1265, 1215, 1260),
            (1260, 1290, 1250, 1270), (1270, 1292, 1258, 1275),
            (1275, 1291, 1260, 1280))
SWEEP = (1280, 1348, 1270, 1284)
TURN = (1284, 1290, 1220, 1232)


def fixture(*, short=True, outcome="target", overrides=(), proof=100, approach=APPROACH,
            sweep=SWEEP, turns=(TURN,), nested=BASES, suppress=()):
    """Overrides use absolute UTC ms, bid offset and spread before reflection."""
    if outcome not in ("target", "stop", "clock", "quiet", "gap"):
        raise ValueError("unknown slowdown path")
    end = CALENDAR[-1].end_ms
    panel = Panel(CALENDAR, CALENDAR[0].start_ms - 1, START,
                  Partition(end - 1000, end - 1000, end))
    ticks = {t: (1120 if t < END else 1230, 10)
             for d in CALENDAR for t in range(d.start_ms, d.end_ms, M10)}
    for i, values in enumerate(((740, 800, 700, 760), (760, 790, 720, 770),
                                (770, 1100, 730, 1080), (1080, 1200, 950, 1120))):
        for j in range(24):
            ticks[DAY - 24 * HOUR + (4 * i * HOUR) + j * M10] = (values[j // 6], 10)
    # Mirror the S11 alternating swings on H1 with K 1170 and P 1500.
    for i, values in enumerate(_SWINGS):
        for j, p in enumerate((*values, values[3], values[3])):
            bid = 2400 - p
            if (i, j) == (7, 1):
                bid = 1170
            if (i, j) == (9, 2):
                bid = 1500
            ticks[START + (i - 12) * HOUR + j * M10] = (bid, 10)
    for i, values in enumerate(((1370, 1430, 1300, 1340, 1330, 1340),
                                (1340, 1420, 1310, 1330, 1320, 1340),
                                (1340, 1250, 1220, 1190, 1140, 1110),
                                (1110, 1230, 1100, 1125, 1120, 1120))):
        for j, bid in enumerate(values):
            ticks[START + i * HOUR + j * M10] = (bid, 10)
    for start, candles in ((D - 2 * M10, nested), (T - 7 * M10, approach),
                           (T, (sweep, *turns))):
        for i, candle in enumerate(candles):
            for j, bid in enumerate(candle):
                ticks[start + i * M10 + j * 10000] = (bid, 10)
    close = T + (1 + len(turns)) * M10
    if outcome != "quiet":
        ticks[close + proof + 2000] = (1230, 10)
        ticks[close + proof + 2001] = (1230, 10)
        if outcome != "clock":
            ticks[close + proof + 2900] = ({"target": 800, "stop": 1361, "gap": 1550}[outcome], 10)
    ticks[end - 1000] = (1230, 10)
    for t, bid, spread in overrides:
        ticks[t] = (bid, spread)
    marks = {d.end_ms: 0 for d in CALENDAR[4::5]}
    marks.update((t, proof) for t in range(START - 12 * HOUR, D, HOUR))
    marks.update((t, proof) for t in range(D, end, M10) if t not in suppress)
    pending = [(t, 0, pair) for t, pair in ticks.items()]
    pending.extend((t + lag, 1, t) for t, lag in marks.items())
    tape = []
    for n, (stamp, mark, data) in enumerate(sorted(pending), 1):
        if mark:
            tape.append(Watermark(seq=n, order=n, receipt_ms=stamp, until_ms=data))
        else:
            bid, spread = data
            bid = BASE + (bid if short else 2400 - bid)
            tape.append(Quote(seq=n, order=n, source_ms=stamp, receipt_ms=stamp,
                              bid=bid, ask=bid + spread))
    return panel, tuple(tape)
