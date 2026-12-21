"""S15 invented New York mornings for the 62% and 50% accounts."""

from datetime import time

from forex_demo_lab.program23.civil import NY, civil_ms

from .ict_tapes import BASE, DAY, M5, at, fixture as day_tape


OPEN = at(8, 30)
M = at(8, 40)
END = M + M5
PREFIX = ((1400, 1420, 1340, 1360), (1360, 1370, 1310, 1320),
          (1320, 1330, 1270, 1280), (1280, 1300, 1230, 1240),
          (1240, 1290, 1220, 1280), (1280, 1300, 1235, 1240),
          (1260, 1320, 1250, 1300), (1300, 1310, 1255, 1260),
          (1260, 1310, 1250, 1300), (1300, 1305, 1248, 1260))


def midnight(day=DAY):
    return civil_ms(day, time(0), NY)


def fixture(*, short=False, day=DAY, reach="both", outcome="target", through=M,
            target=2000, overrides=(), delay=1000):
    """Offsets and levels are New York wall milliseconds and unreflected bids."""
    if reach not in ("both", "midpoint", "neither") or outcome not in ("target", "stop", "clock"):
        raise ValueError("unknown witness")
    ticks = {}
    for i, (opening, high, low, close) in enumerate(PREFIX):
        start = at(7, 45) + i * M5
        for j, bid in enumerate((opening, high, low, close)):
            ticks[start + j * 60000] = (bid, 10)
    # The pre-M candle establishes U. Keep the intervening candles intact
    # for the separate 10:30-inclusive search cutoff witness.
    for t in range(OPEN + M5, through - M5, M5):
        ticks[t], ticks[t + 60000] = (1260, 10), (1300, 10)
    for delta, bid in ((0, 1260), (5000, 1219), (10000, 1195), (13000, 1190),
                       (30000, 1180), (70000, 1225), (73000, 1230), (120000, 1300),
                       (240000, 1240)):
        ticks[through - M5 + delta] = (bid, 10)
    end = through + M5
    for delta, bid in ((0, 1240), (30000, 1210), (180000, 1410), (240000, 1390)):
        ticks[through + delta] = (bid, 10)
    for delta, bid in ((0, 1390), (3000, 1390), (4000, 1390), (60000, 1340),
                       (120000, 1420), (240000, 1400), (304000, 1400),
                       (360000, 1338), (420000, 1330), (480000, 1310)):
        ticks[end + delta] = (bid, 10)
    if reach != "neither":
        ticks[end + 540000] = (1285, 10)
    if reach == "both":
        ticks[end + 600000] = (1257, 10)
    ticks[end + 12 * 60000] = (1500, 10)
    if outcome != "clock":
        ticks[end + 25 * 60000] = (target if outcome == "target" else 1179, 10)
    ticks[at(16)] = (1510, 10)
    for stamp, bid, spread in overrides:
        ticks[stamp] = bid, spread
    proofs = [(stamp, delay if stamp == end else 1000)
              for stamp in range(at(6, 5), at(11, 5), M5)]
    if delay >= M5:
        proofs = [(t, lag) for t, lag in proofs if not end < t <= end + delay]
    last = target - (300 if target == 2000 else 200)
    return day_tape(day=day, short=short, reference=(target, 800, last),
                    quotes=tuple((stamp, *value) for stamp, value in ticks.items()),
                    proofs=tuple(proofs))
