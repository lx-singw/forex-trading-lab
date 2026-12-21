"""P23-S14. Raw invented quotes for the ComLucro H4 and M15 worked cards."""

from datetime import date, time

from forex_demo_lab.program23 import Quote, Watermark
from forex_demo_lab.program23.civil import UTC, civil_ms, sessions
from forex_demo_lab.program23.cutoffs import Partition
from forex_demo_lab.program23.hourly import HOUR
from forex_demo_lab.program23.jea_a import Panel


BASE = 110000
M15 = HOUR // 4
CALENDAR = sessions(date(2000, 5, 1), weeks=6)
E = civil_ms(CALENDAR[-2].day, time(8), UTC)  # Thursday H4 confirmation end.
START = E - 60 * HOUR
T = E + HOUR
C = T + 3 * M15

# From the hand chart in docs/comlucro/VERIFICATION.md. Four successive
# hourly values produce each H4 candle, except the last, detailed below.
_PARENT = (
    (950, 990, 890, 920),
    (920, 965, 820, 845),
    (845, 905, 790, 870),
    (870, 1030, 840, 990),
    (990, 1130, 945, 1090),
    (1090, 1190, 1020, 1140),
    (1140, 1160, 1010, 1040),
    (1040, 1080, 910, 950),
    (950, 1010, 850, 905),
    (905, 970, 890, 960),
    (960, 1270, 950, 1240),
    (1240, 1330, 1050, 1300),
    (1300, 1450, 1240, 1380),
    (1380, 1410, 1160, 1175),
)
# The last H4 bar is 1175/1200/1060/1080. Its internal observations
# confirm the lower highs 1180 and 1110, with a prior low at 1060.
_PULLBACK = (1175, 1200, 1160, 1140, 1180, 1150, 1130, 1100,
             1090, 1080, 1060, 1080, 1100, 1110, 1090, 1080)


def fixture(branch="CL-A", *, short=False, outcome="target", overrides=()):
    """Return only a Panel and event tape. All overrides precede reflection.

    Each override is (absolute UTC ms, bid offset, spread). The branch
    selects an invented price path. Neither account receives this label.
    """
    if branch not in ("CL-A", "CL-B"):
        raise ValueError("unknown price path")
    if outcome not in ("target", "stop", "both", "miss", "reject"):
        raise ValueError("unknown ending")
    end = CALENDAR[-1].end_ms
    panel = Panel(CALENDAR, CALENDAR[0].start_ms - 1, START,
                  Partition(end - 1000, end - 1000, end))
    marks = {t: (950 if t < START else 1300, 10) for day in CALENDAR
             for t in range(day.start_ms, day.end_ms, M15)}
    for i, candle in enumerate(_PARENT):
        for j in range(16):
            marks[START + (16 * i + j) * M15] = (candle[j // 4], 10)
    for i, bid in enumerate(_PULLBACK, -16):
        marks[E + i * M15] = (bid, 10)
    for stamp in range(E, T, M15):
        marks[stamp] = (1080, 10)

    # Within each quarter the low precedes the high. For B the very
    # last quote after reaching 1200 stays above the intended bid entry.
    a = branch == "CL-A"
    candles = ((1080, 1000, 1085, 1065), (1065, 1005, 1105, 1100),
               (1100, 1095, 1160, 1140) if a else (1100, 1070, 1200, 1140))
    for i, candle in enumerate(candles):
        for j, bid in enumerate(candle):
            marks[T + i * M15 + j * 10000] = (bid, 10)
    if outcome == "reject":
        if a:
            marks[T] = (1065, 10)  # Doji. No opposite candle on the leg.
        else:
            marks[C - M15 + 25000] = (1059, 10)  # Return inside c after V.

    for delta in (0, 2100, 2101):
        marks[C + delta] = (1140, 10)
    entry = 1084 if a else 1059
    first = 1287 if a else 1209
    if outcome == "miss":
        marks[C + 3000] = (entry + (2 if a else 1), 10)
    else:
        marks[C + 3000] = (entry, 10)
        marks[C + 4000] = (1451 if outcome == "both" else first, 10)
        marks[C + 5000] = (999 if outcome == "stop" else 1450, 10)
    marks[end - 1000] = (1300, 10)
    for stamp, bid, spread in overrides:
        marks[stamp] = (bid, spread)

    # Declare finality after the boundary quote throughout the decision
    # period. Each prehistory week and the last week close with a full proof.
    pending = [(at, 0, values) for at, values in marks.items()]
    pending.extend((day.end_ms, 1, day.end_ms) for day in CALENDAR[4::5])
    pending.extend((at + 100, 1, at) for at in range(START, E, 4 * HOUR))
    pending.extend((at + 100, 1, at) for at in range(E, end, M15))
    tape = []
    for n, (stamp, proof, data) in enumerate(sorted(pending), 1):
        if proof:
            tape.append(Watermark(seq=n, order=n, receipt_ms=stamp, until_ms=data))
        else:
            offset, spread = data
            bid = BASE + (2400 - offset if short else offset)
            tape.append(Quote(seq=n, order=n, source_ms=stamp, receipt_ms=stamp,
                              bid=bid, ask=bid + spread))
    return panel, tuple(tape)
