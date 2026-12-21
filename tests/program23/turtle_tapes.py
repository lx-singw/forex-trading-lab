"""S17 invented hourly gap, unfinished raid and recovery on a single quote stream."""

from .ict_tapes import BASE, DAY, M5, at, fixture as day_tape
from .ote_tapes import OPEN, PREFIX, midnight


RAID = at(8, 35)
BREACH = RAID + 5000
CONTACT = RAID + 10000
RETURN = RAID + 70000
EXIT = RAID + 7 * M5

# Earlier than the morning map. The low of 04:00 is the fresh near edge.
HOURLY = ((1100, 1150, 1060, 1130), (1130, 1270, 1110, 1250),
          (1250, 1300, 1200, 1280))


def fixture(*, day=DAY, short=False, overrides=(), outcome="target", proofs=(), through=RAID,
            reference=(2000, 800, 1700)):
    """Use New York wall-ms offsets, ten-point spread and the S12 bid reflection.

    Each override supplies (offset, unreflected bid, spread). Proof overrides
    supply (scheduled end, receipt lag) and supersede intervening watermarks.
    The raid starts at through. The original morning snapshot stays at 08:30.
    """
    if outcome not in ("target", "stop", "gap", "clock"):
        raise ValueError("unknown turtle outcome")
    ticks = {}
    for hour, candle in enumerate(HOURLY, 2):
        for j, bid in enumerate(candle):
            ticks[at(hour, j * 15)] = (bid, 10)
    for i, candle in enumerate(PREFIX):
        start = at(7, 45) + i * M5
        if start < through:
            for j, bid in enumerate(candle):
                ticks[start + j * 60000] = (bid, 10)
    for start in range(RAID, through, M5):
        ticks[start] = (1260, 10)

    # Include a readiness tie after each trigger, then the worked decision.
    for delta, bid in ((0, 1260), (5000, 1219), (10000, 1195), (12000, 1194),
                       (13000, 1190), (30000, 1180), (70000, 1225), (72000, 1226),
                       (73000, 1230), (120000, 1300), (240000, 1240)):
        ticks[through + delta] = (bid, 10)

    # M and N eventually form a separate bullish M5 gap. Neither is known at entry.
    for delta, bid in ((0, 1240), (30000, 1210), (180000, 1410), (240000, 1390),
                       (M5, 1390), (M5 + 60000, 1340), (M5 + 120000, 1420),
                       (M5 + 240000, 1400)):
        ticks[through + M5 + delta] = (bid, 10)
    if outcome != "clock":
        ticks[through + 7 * M5] = ({"target": 2000, "stop": 1149, "gap": 1100}[outcome], 10)
    ticks[at(16)] = (1510, 10)
    for stamp, bid, spread in overrides:
        ticks[stamp] = bid, spread

    delays = {at(h): 1000 for h in range(7)}
    delays.update((t, 1000) for t in range(at(6, 5), at(11, 5), M5))
    for end, lag in proofs:
        delays = {t: d for t, d in delays.items() if not end < t <= end + lag}
        delays[end] = lag
    return day_tape(day=day, short=short, reference=reference,
                    quotes=tuple((stamp, *quote) for stamp, quote in ticks.items()),
                    proofs=tuple(delays.items()))
