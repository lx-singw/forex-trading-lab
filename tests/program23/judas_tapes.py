"""S19 invented New York midnight, ordered Asian excursions and daily target."""

from .ict_tapes import BASE, DAY, M5, at, fixture as day_tape
from .ote_tapes import midnight


M15 = 3 * M5
ASIA = at(-5)
FIRST = at(0, 42)
SECOND = at(3)
END = SECOND + M15
EXIT = at(6)
CLOSE = at(16)
CUTOFF = CLOSE + M15


def fixture(*, day=DAY, short=False, reference=(2000, 800, 1700), box=(1300, 1450),
            opening=1380, opening_lag=0, first=FIRST, second=SECOND, overrides=(),
            proofs=(), outcome="target", plan_delay=100):
    """Offsets are milliseconds from New York midnight, before bid reflection.

    The second breach bar starts at second. Omit the earlier high with
    first=None. Overrides are (offset, bid, spread). Proofs are (end, lag)
    and suppress intervening marks. Quotes arrive first on receipt ties.
    """
    if outcome not in ("target", "stop", "gap", "clock"):
        raise ValueError("invalid Judas outcome")
    low, high = box
    ticks = {t: ((low + high) // 2, 10) for t in range(ASIA, 0, M15)}
    ticks[ASIA], ticks[ASIA + M15] = (low, 10), (high, 10)
    ticks[opening_lag] = opening, 10
    if first is not None:
        ticks[first] = high + 1, 10
    for delta, bid in ((0, 1380), (60000, 1260), (840000, 1390), (M15, 1390),
                       (M15 + 3000, 1390), (M15 + 4000, 1390)):
        ticks[second + delta] = bid, 10
    ticks[EXIT] = {"target": reference[0], "stop": 1259, "gap": 1200, "clock": 1500}[outcome], 10
    ticks[CLOSE] = 1500, 10
    for t, bid, spread in overrides:
        ticks[t] = bid, spread

    delays = {t: 1000 for t in range(0, at(5) + 1, M15)}
    for end, lag in proofs:
        delays = {t: d for t, d in delays.items() if not end < t <= end + lag}
        delays[end] = lag
    return day_tape(day=day, short=short, reference=reference, plan_delay=plan_delay,
                    quotes=tuple((t, *quote) for t, quote in ticks.items()),
                    proofs=tuple(delays.items()))
