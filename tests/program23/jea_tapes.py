"""Invented S11 quotes for the JEA-A card and the independent S10 accounts."""

from datetime import date, time

from forex_demo_lab.program23 import Quote, Watermark
from forex_demo_lab.program23.civil import UTC, civil_ms, sessions
from forex_demo_lab.program23.controls import ControlPlan
from forex_demo_lab.program23.cutoffs import Partition
from forex_demo_lab.program23.hourly import HOUR

BASE = 110000
CALENDAR = sessions(date(2000, 5, 1), weeks=6)
START = civil_ms(CALENDAR[-3].day, time(0), UTC)  # Wednesday 00 UTC
E = START + 16 * HOUR

# The prior Monday through Thursday each has one bid per hour. The four
# values in each row last six hours apiece on the New York session clock.
_DAILY = (
    (1630, 1660, 1600, 1630),
    (1630, 1680, 1610, 1640),
    (1640, 1650, 1230, 1260),
    (1260, 1300, 1000, 1080),
)

# One observed bid per hour starting Monday 00 UTC, in source order.
# Confirm 1150, 850, 1200 and 930. The next two lows are 960 and 970.
_SWINGS = (
    (1000, 1040, 970, 1010),
    (1010, 1070, 980, 1040),
    (1040, 1150, 990, 1110),
    (1110, 1120, 910, 980),
    (980, 1040, 850, 920),
    (920, 1060, 900, 1050),
    (1050, 1100, 980, 1070),
    (1070, 1200, 1040, 1120),
    (1120, 1160, 985, 1040),
    (1040, 1120, 930, 990),
    (990, 1100, 960, 1020),
    (1020, 1090, 970, 1060),
)
_CARD = (
    (1060, 1080, 990, 1010),
    (1010, 1060, 980, 1030),
    (1030, 1280, 1010, 1240),
    (1240, 1340, 1130, 1280),
)


def fixture(*, policy="C00", profile="base", short=False, tail=None, proof=100):
    """Return a plan and raw tape. Tail rows are (ms from E, bid minus BASE, spread).

    Supply actual side prices in a custom tail, including the opening of E.
    Only the default path and earlier quotes are mirrored automatically.
    """
    end = CALENDAR[-1].end_ms
    plan = ControlPlan(policy=policy, profile=profile, sessions=CALENDAR,
                       known_ms=CALENDAR[0].start_ms - 1, funded_ms=START,
                       partition=Partition(end - 1000, end - 1000, end))
    tape = []

    def tick(at, value, width=10):
        n = len(tape) + 1
        tape.append(Quote(seq=n, order=n, receipt_ms=at, source_ms=at,
                          bid=BASE + value, ask=BASE + value + width))

    def publish(at, delay=0):
        n = len(tape) + 1
        tape.append(Watermark(seq=n, order=n, receipt_ms=at + delay, until_ms=at))

    def reflect(value):
        return 2400 - value if short else value

    for i, day in enumerate(CALENDAR):
        for hour in range(24):
            at = day.start_ms + hour * HOUR
            if at >= E:
                break
            if at >= START:
                j, k = divmod((at - START) // HOUR, 4)
                value = _CARD[j][k]
            elif at >= START - 48 * HOUR:
                j, k = divmod((at - START) // HOUR + 48, 4)
                value = _SWINGS[j][k]
            elif 20 <= i < 24:
                value = _DAILY[i - 20][hour // 6]
            else:
                value = 1000
            tick(at, reflect(value))
            if at >= START:
                publish(at, 100)
                tick(at + 2101, reflect(value))
            elif START - 48 * HOUR < at and at % (4 * HOUR) == 0:
                publish(at, 100)
        if i < 25 and i % 5 == 4:
            publish(day.end_ms)

    if tail is None:
        tail = ((0, reflect(1280), 10), (2101, reflect(1280), 10),
                (3000, reflect(1080), 10), (4000, reflect(1070), 10),
                (5000, reflect(900), 15))
    if not tail or tail[0][0] != 0 or any(a[0] >= b[0] for a, b in zip(tail, tail[1:])):
        raise ValueError("supply an ordered tail from offset zero")
    cursor = 0
    for at in range(E, end, HOUR):
        start = cursor
        while cursor < len(tail) and E + tail[cursor][0] < at + HOUR:
            cursor += 1
        rows = tail[start:cursor]
        if not rows:
            # Fresh hourly quotes. Move one point per hour after the eighth
            # H4 end to avoid a 50-hour constant-price equality in C00.
            if at > E + 32 * HOUR:
                value += 1 if short else -1
            rows = ((at - E, value, 10), (at - E + 2101, value, 10))
        delay = proof if at == E else 100
        pending = True
        for offset, value, width in rows:
            if pending and E + offset > at + delay:
                publish(at, delay)
                pending = False
            tick(E + offset, value, width)
        if pending:
            publish(at, delay)
    if cursor != len(tail) or tape[-1].receipt_ms >= end - 1000:
        raise ValueError("tail reached the liquidation window")
    tick(end - 1000, value)
    publish(end)
    return plan, tuple(tape)
