"""P23-S15. Invented H4 breakout and the nested M5/M15 Mayne walkthrough."""

from datetime import date, time

from forex_demo_lab.program23 import Quote, Watermark
from forex_demo_lab.program23.civil import UTC, civil_ms, sessions
from forex_demo_lab.program23.cutoffs import Partition
from forex_demo_lab.program23.jea_a import Panel


BASE = 110000
M5 = 300_000
M15 = 3 * M5
HOUR = 12 * M5
H4 = 4 * HOUR
CALENDAR = sessions(date(2000, 5, 1), weeks=2)
J = civil_ms(CALENDAR[-3].day, time(20), UTC)
V = civil_ms(CALENDAR[-2].day, time(9, 15), UTC)
M = V + 4 * M5
N = M + M5
END = N + M5

# Bid values in OHLC order. H at J-6 and R at J-3 both have
# published right neighbors strictly before J starts.
_LARGE = (
    (1200, 1300, 1050, 1100),
    (1100, 1200, 850, 1150),
    (1150, 1450, 1030, 1400),
    (1400, 1650, 1300, 1620),
    (1620, 1630, 1260, 1490),
    (1490, 1540, 1200, 1300),
    (1300, 1450, 1000, 1220),
    (1220, 1380, 1100, 1350),
    (1350, 1380, 1150, 1200),
    (1200, 2000, 1180, 1750),
    (1750, 1800, 1510, 1690),
    (1690, 1730, 1490, 1510),
)

# From 08:00 UTC. The first three quarters also match the M15 approach.
_SMALL = (
    (1510, 1530, 1480, 1490), (1490, 1500, 1460, 1465), (1465, 1470, 1440, 1450),
    (1450, 1450, 1430, 1440), (1440, 1445, 1400, 1410), (1410, 1430, 1410, 1420),
    (1420, 1445, 1410, 1440), (1440, 1452, 1435, 1450), (1450, 1460, 1440, 1450),
    (1450, 1455, 1438, 1440), (1440, 1452, 1426, 1430), (1430, 1448, 1420, 1435),
    (1435, 1442, 1420, 1425), (1425, 1439, 1415, 1435), (1435, 1436, 1417, 1425),
    (1425, 1430, 1370, 1380), (1380, 1390, 1310, 1320), (1320, 1340, 1290, 1320),
    (1320, 1360, 1310, 1330), (1330, 1530, 1320, 1500), (1500, 1540, 1480, 1510),
)


def fixture(*, short=False, outcome="target", proof=100, overrides=()):
    """Raw bid and ask observations only. Reflect bids after applying overrides.

    Overrides are (absolute UTC ms, bid offset, spread). The three-bar
    example uses +100ms proofs by default and +1000ms for the hand clock.
    """
    if outcome not in ("target", "stop", "miss") or proof not in (100, 1000):
        raise ValueError("unknown example")
    end = CALENDAR[-1].end_ms
    panel = Panel(CALENDAR, CALENDAR[0].start_ms - 1, J, Partition(end - 1000, end - 1000, end))
    bids = {t: (1200 if t < J else 1500, 10)
            for day in CALENDAR for t in range(day.start_ms, day.end_ms, M5)}
    for i, values in enumerate(_LARGE, -9):
        for j in range(48):
            bids[J + i * H4 + j * M5] = (values[j // 12], 10)
    for i, (o, h, l, c) in enumerate(_SMALL):
        for j, price in enumerate((o, l, h, c)):
            bids[J + 3 * H4 + i * M5 + j * 10000] = (price, 10)
    for offset, price in ((proof, 1510), (proof + 2000, 1505),
                          (2101 if proof == 100 else 4000, 1504), (60000, 1460), (62000, 1450)):
        bids[END + offset] = (price, 10)
    if outcome != "miss":
        bids[END + 120000] = (1420, 10)
        bids[END + 124000] = (1410, 10)
        bids[END + 180000] = (2000 if outcome == "target" else 1289, 10)
    bids[end - 1000] = (1500, 10)
    for stamp, price, spread in overrides:
        bids[stamp] = (price, spread)
    proofs = {day.end_ms: day.end_ms for day in CALENDAR[4::5]}
    for close in range(J - 9 * H4, J + 3 * H4, H4):
        proofs[close] = close + proof
    for close in range(J + 3 * H4, END + 8 * M5, M5):
        proofs[close] = close + proof
    pending = [(t, 0, data) for t, data in bids.items()]
    pending.extend((receipt, 1, until) for until, receipt in proofs.items())
    tape = []
    for n, (t, is_proof, value) in enumerate(sorted(pending), 1):
        if is_proof:
            tape.append(Watermark(seq=n, order=n, receipt_ms=t, until_ms=value))
        else:
            offset, spread = value
            bid = BASE + (3000 - offset if short else offset)
            tape.append(Quote(seq=n, order=n, source_ms=t, receipt_ms=t, bid=bid, ask=bid + spread))
    return panel, tuple(tape)
