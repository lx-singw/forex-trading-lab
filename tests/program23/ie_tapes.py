"""S16 invented Inter Equity walkthrough. All classifications come from raw quotes."""

from datetime import date, time

from forex_demo_lab.program23 import Quote, Watermark
from forex_demo_lab.program23.civil import UTC, civil_ms, sessions
from forex_demo_lab.program23.cutoffs import Partition
from forex_demo_lab.program23.jea_a import Panel


BASE = 110000
M15 = 900_000
HOUR = 4 * M15
H4 = 4 * HOUR
CALENDAR = sessions(date(2000, 5, 1), weeks=5)
DAY = civil_ms(CALENDAR[-3].day, time(0), UTC)


def at(hour, minute=0, second=0, ms=0):
    return DAY + hour * HOUR + minute * 60000 + second * 1000 + ms


O = at(4)
END = at(8)
U = at(10, 16, 1)
W = at(10, 20)
EXIT = at(10, 25)
SHIFT = 32 * HOUR

# The eight H4 high/low pairs preceding O. Both second right neighbors
# publish before the 04:00 open. The final H4 bucket closes at 1140.
_PRIOR = ((1450, 1220), (1500, 1150), (1600, 1110), (1490, 1090),
          (1450, 1060), (1400, 1100), (1320, 1080), (1250, 1070))

# Four observations for each non-flat quarter, in open/high/low/close order.
_NESTED = (
    (1140, 1170, 1130, 1140), (1140, 1140, 1090, 1090),
    (1090, 1100, 1040, 1050), (1050, 1080, 1000, 1070), (1070, 1110, 1055, 1100),
    (1100, 1140, 1100, 1140),
)
_AFTER = (
    (1140, 1160, 1120, 1140),
    (1140, 1160, 1130, 1150), (1150, 1180, 1145, 1160), (1160, 1172, 1120, 1130),
    (1130, 1140, 1100, 1120), (1120, 1165, 1110, 1160), (1160, 1190, 1150, 1186),
    (1186, 1196, 1155, 1170), (1170, 1192, 1112, 1184),
)


def _setup(bids, marks, shift):
    for start, candles in ((O + 6 * M15, _NESTED), (END, _AFTER)):
        for i, candle in enumerate(candles):
            for j, value in enumerate(candle):
                bids[start + shift + i * M15 + j * 10000] = (value, 10)
    for t, value in ((at(10, 15), 1184), (U - 1000, 1100), (U, 1099), (U + 2000, 1097),
                     (U + 3000, 1096), (W, 1040), (W + 3000, 1036)):
        bids[t + shift] = (value, 10)
    for t in range(O + M15, END + 6 * HOUR + M15, M15):
        marks[t + shift] = t + shift + 1000


def fixture(*, short=False, outcome="target", overrides=(), proofs=(), capacity=False,
            compact=False):
    """Override (UTC ms, unreflected bid offset, spread) or (bar end, proof lag).

    The full calendar includes four warmup weeks. Compact probes keep the
    same funded dates with a shorter lookback. Delayed proofs supersede any
    intervening scheduled publications. Quotes precede proofs on ties.
    """
    if outcome not in ("target", "stop", "gap", "carry") or capacity and outcome == "carry":
        raise ValueError("unknown path")
    venue = CALENDAR[-10:] if compact else CALENDAR
    end = venue[-1].end_ms
    panel = Panel(venue, venue[0].start_ms - 1, O, Partition(end - 1000, end - 1000, end))
    bids = {t: (1140, 10) for s in venue for t in range(s.start_ms, s.end_ms, M15)}
    for i, (high, low) in enumerate(_PRIOR, -8):
        for j in range(16):
            value = high if j == 0 else low if j == 1 else max(low, 1140)
            bids[O + i * H4 + j * M15] = (value, 10)
    marks = {s.end_ms: s.end_ms for s in venue[4::5]}
    for t in range(O - 8 * H4, end, H4):
        marks[t] = t + 1000
    _setup(bids, marks, 0)
    if capacity:
        # The first F misses the band by one. E2 is a new, confirmed H4
        # pivot at 1080. O2 reaches 1000 without hitting the old 999 stop.
        bids[at(10, 0, 20)] = (1121, 10)
        bids[at(20)] = (1080, 10)
        _setup(bids, marks, SHIFT)
    if outcome == "carry":
        bids[at(24)] = (999, 10)
    else:
        bids[EXIT + (SHIFT if capacity else 0)] = {
            "target": (1600, 10), "stop": (999, 10), "gap": (900, 15)}[outcome]
    bids[end - 1000] = (1140, 10)
    for t, price, spread in overrides:
        bids[t] = price, spread
    for t, lag in proofs:
        marks = {k: v for k, v in marks.items() if not t < k <= t + lag}
        marks[t] = t + lag
    pending = [(t, 0, sides) for t, sides in bids.items()]
    pending.extend((receipt, 1, until) for until, receipt in marks.items())
    tape = []
    for n, (stamp, proof, value) in enumerate(sorted(pending), 1):
        if proof:
            tape.append(Watermark(seq=n, order=n, receipt_ms=stamp, until_ms=value))
        else:
            offset, spread = value
            bid = BASE + (2600 - offset if short else offset)
            tape.append(Quote(seq=n, order=n, source_ms=stamp, receipt_ms=stamp, bid=bid, ask=bid + spread))
    return panel, tuple(tape)
