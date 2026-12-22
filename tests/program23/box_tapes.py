"""S23 invented New York M15 box, adverse excursion and separate expansion."""

from .ict_tapes import BASE, DAY, M5, at, fixture as day_tape
from .ote_tapes import midnight


M15 = 3 * M5
OPEN = S = at(8, 30)
BOX = OPEN - 4 * M15
M = S + M15
END = M + M15
ATTEMPT = END + 4000
EXIT = END + 2 * M15
CLOSE = at(16)
PREFIX = ((1300, 1350, 1280, 1340), (1340, 1345, 1270, 1300),
          (1300, 1350, 1280, 1340), (1340, 1345, 1270, 1300),
          (1300, 1310, 1240, 1260), (1260, 1320, 1200, 1300),
          (1300, 1350, 1250, 1260), (1260, 1310, 1230, 1300),
          (1300, 1320, 1240, 1260))


def fixture(*, day=DAY, short=False, outcome="target", reference=(2000, 800, 1700),
            raid=S, expansion=None, opening=1280, opening_lag=0, overrides=(),
            proofs=(), plan_delay=100):
    """Offsets are milliseconds from New York midnight, before bid reflection.

    Raid and expansion give M15 starts. Override (offset, bid, spread).
    Proofs replace the lag of a scheduled end and suppress intervening marks.
    """
    if outcome not in ("target", "stop", "gap", "clock", "room"):
        raise ValueError("invalid box outcome")
    expansion = raid + M15 if expansion is None else expansion
    if raid < OPEN or expansion <= raid or raid % M15 or expansion % M15:
        raise ValueError("invalid box clock")
    ticks = {}
    for i, candle in enumerate(PREFIX, -len(PREFIX)):
        for delta, bid in zip((0, 60000, 120000, 840000), candle, strict=True):
            ticks[OPEN + i * M15 + delta] = bid, 10
    for t in range(OPEN, raid, M15):
        ticks[t], ticks[t + 840000] = (1250, 10), (1290, 10)
    for delta, bid in ((0, 1280), (60000, 1150), (840000, 1300)):
        ticks[raid + delta] = bid, 10
    del ticks[OPEN]
    ticks[OPEN + opening_lag] = opening, 10
    for t in range(raid + M15, expansion, M15):
        ticks[t], ticks[t + 840000] = (1260, 10), (1300, 10)
    for delta, bid in ((0, 1300), (60000, 1290), (120000, 1410), (840000, 1400),
                       (M15, 1400), (M15 + 3000, 1400), (M15 + 4000, 1400)):
        ticks[expansion + delta] = bid, 10
    if outcome == "room":
        ticks[expansion + M15 + 4000] = 1428, 10
    if outcome != "clock":
        ticks[expansion + 3 * M15] = {"target": reference[0], "stop": 1149,
                                      "room": reference[0], "gap": 1000}[outcome], 10
    ticks[CLOSE] = 1500, 10
    for t, bid, spread in overrides:
        ticks[t] = bid, spread

    delays = {t: 1000 for t in range(OPEN, at(11) + 1, M15)}
    for end, lag in proofs:
        delays = {t: d for t, d in delays.items() if not end < t <= end + lag}
        delays[end] = lag
    return day_tape(day=day, short=short, reference=reference, plan_delay=plan_delay,
                    quotes=tuple((t, *quote) for t, quote in ticks.items()),
                    proofs=tuple(delays.items()))
