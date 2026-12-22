"""S21. Hourly trend and M5 sweep, with no gap on the parent impulse."""

from datetime import date, time

from forex_demo_lab.program23 import Quote, Watermark
from forex_demo_lab.program23.civil import UTC, civil_ms, sessions
from forex_demo_lab.program23.cutoffs import Partition
from forex_demo_lab.program23.jea_a import Panel

from .cl_tapes import BASE, HOUR, _PARENT


M5 = HOUR // 12
CALENDAR = sessions(date(2000, 5, 1), weeks=2)
E = civil_ms(CALENDAR[-1].day, time(8), UTC)
START = E - 15 * HOUR
HIGH = E - 4 * M5
J = E + 4 * M5
K = E + 8 * M5
T = E + 14 * M5
C = T + 3 * M5
ACTIVATE = C + 2101
FILL = C + 3000
FIRST = C + 4000
EXIT = C + 5000
SWEEP = ((1080, 1085, 1000, 1010), (1010, 1105, 1005, 1100),
         (1100, 1160, 1095, 1140))

# The higher wick on bar six and the exact K close on seven do not confirm.
EIGHTH = (SWEEP[0], (1010, 1090, 1009, 1085), (1085, 1098, 1060, 1090),
          (1090, 1096, 1040, 1080), (1090, 1096, 1060, 1080), (1090, 1096, 1060, 1080),
          (1080, 1116, 1070, 1100), (1100, 1115, 1098, 1110), (1120, 1160, 1117, 1140))


def hourly():
    """Reuse S14's sequence on H1, with a deeper wick to remove the gap."""
    prices = {}
    for i, candle in enumerate(_PARENT):
        if i == 11:
            candle = (1240, 1330, 960, 1300)
        for j in range(12):
            prices[START + i * HOUR + j * M5] = candle[j // 3], 10
    for i, bid in enumerate((1175, 1200, 1170, 1160, 1150, 1140,
                             1130, 1140, 1180, 1120, 1100, 1080), -12):
        prices[E + i * M5] = bid, 10
    return prices


def fixture(*, short=False, outcome="target", candles=None, overrides=(), proofs=(), delay=100):
    """Absolute UTC stamps. Reflect bids only, after all updates.

    Replace the entire M5 turn with candles in OHLC order. Each override
    is (stamp, bid offset, spread). A proof (end, lag) replaces the mark
    for that boundary and suppresses intervening proofs. Quotes win ties.
    """
    if outcome not in ("target", "stop", "gap", "both", "miss", "quiet"):
        raise ValueError("unknown CL-C outcome")
    end = CALENDAR[-1].end_ms
    panel = Panel(CALENDAR, CALENDAR[0].start_ms - 1, START,
                  Partition(end - 1000, end - 1000, end))
    ticks = {stamp: (950 if stamp < START else 1140, 10) for day in CALENDAR
             for stamp in range(day.start_ms, day.end_ms, M5)}
    ticks.update(hourly())
    for stamp in range(E, T, M5):
        ticks[stamp] = (1008 if stamp == J else 1110 if stamp == K else 1080), 10

    turn = SWEEP if candles is None else candles
    for i, (opening, high, low, close) in enumerate(turn):
        for j, bid in enumerate((opening, low, high, close)):
            ticks[T + i * M5 + j * 10000] = bid, 10
    cutoff = T + len(turn) * M5
    if outcome != "quiet":
        for delta in (0, 2100, 2101):
            ticks[cutoff + delta] = 1140, 10
        ticks[cutoff + 2500] = (1091, 10) if short else (1090, 11)
        if outcome != "miss":
            ticks[cutoff + 3000] = (900 if outcome == "gap" else 1089), 10
            ticks[cutoff + 4000] = (1460 if outcome == "both" else 1302), 10
            ticks[cutoff + 5000] = (999 if outcome == "stop" else 1450), 10
    ticks[end - 1000] = 1140, 10
    for stamp, bid, spread in overrides:
        ticks[stamp] = bid, spread

    marks = {day.end_ms: 0 for day in CALENDAR[4::5]}
    marks.update((t, 100) for t in range(START - HOUR, E - HOUR, HOUR))
    marks.update((t, 100) for t in range(E - HOUR, end, M5))
    for boundary, lag in ((cutoff, delay), *proofs):
        marks = {t: d for t, d in marks.items() if not boundary < t <= boundary + lag}
        marks[boundary] = lag

    pending = [(stamp, 0, value) for stamp, value in ticks.items()]
    pending.extend((stamp + lag, 1, stamp) for stamp, lag in marks.items())
    tape = []
    for n, (stamp, proof, item) in enumerate(sorted(pending), 1):
        if proof:
            tape.append(Watermark(seq=n, order=n, receipt_ms=stamp, until_ms=item))
        else:
            bid, spread = item
            bid = BASE + (2400 - bid if short else bid)
            tape.append(Quote(seq=n, order=n, source_ms=stamp, receipt_ms=stamp,
                              bid=bid, ask=bid + spread))
    return panel, tuple(tape)
