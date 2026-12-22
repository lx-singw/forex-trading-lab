"""S19. Shared bid paths with independent London and New York reference clocks."""

from dataclasses import replace

from forex_demo_lab.program23 import Quote, Watermark
from forex_demo_lab.program23.civil import ict_windows

from .ict_tapes import BASE, DAY, M5, at
from .london_tapes import M15, fixture as london_history, midnight


FIRST = at(7, 16)
SECOND = at(7, 46)
TURN = at(7, 45)
RECOVERY = at(8)
EXIT = at(9)


def fixture(*, day=DAY, short=False, high_first=True):
    """Give London its 20 regular weekdays and both policies every funded update.

    All offsets in this fixture use London midnight. For a purchase the two
    quotes that change places are 1601 and 1290. The first bar always closes
    at 1330, its successor at 1340 and the second excursion bar at 1330.
    """
    if day.weekday() != 1:
        raise ValueError("use a Tuesday after a regular Monday")
    earlier, tape = london_history(day=day, history=20, short=short)
    funding = earlier.sessions[-2].start_ms
    london = replace(earlier, funded_ms=funding)
    ny = replace(london, sessions=london.sessions[-2:])
    prefix = tuple(e for e in tape if e.receipt_ms < funding)
    start = midnight(day)
    windows = ict_windows(day)
    ref = windows["reference"]
    opening = windows["judas"].start_ms
    end = ny.partition.end_ms

    # Retain every M5 observation for both reference intervals. London
    # midnight falls at 19:00 or 20:00 NY for the dates exercised here.
    bids = {t: 1400 for t in range(funding, end, M5)}
    bids.update({ref.start_ms: 600, ref.start_ms + M5: 2000,
                 ref.end_ms - M5: 1700, start - M5: 1550,
                 start + at(1): 1300, start + at(2): 1600, opening: 1310})
    first, second = (1601, 1290) if high_first else (1290, 1601)
    for offset, price in ((at(7), 1320), (at(7, 15), 1320), (FIRST, first),
                          (at(7, 20), 1320), (at(7, 25), 1330),
                          (at(7, 30), 1330), (at(7, 35), 1335), (at(7, 40), 1340),
                          (TURN, 1340), (TURN + 3000, 1340), (TURN + 4000, 1340),
                          (SECOND, second), (at(7, 50), 1320), (at(7, 55), 1330),
                          (RECOVERY, 1330), (RECOVERY + 3000, 1330),
                          (RECOVERY + 4000, 1330), (EXIT, 2000)):
        bids[start + offset] = price

    marks = {s.end_ms: 0 for s in ny.sessions}
    for t in (ref.end_ms, start, *range(opening, start + at(10, 15), M15)):
        marks[t] = 1000
    pending = [(t, 0, bid) for t, bid in bids.items()]
    pending.extend((t + lag, 1, t) for t, lag in marks.items())
    suffix = []
    for n, (t, proof, value) in enumerate(sorted(pending), 1):
        if proof:
            suffix.append(Watermark(seq=n, order=n, receipt_ms=t, until_ms=value))
        else:
            price = BASE + (3000 - value if short else value)
            suffix.append(Quote(seq=n, order=n, receipt_ms=t, source_ms=t,
                                bid=price, ask=price + 10))
    shared = tuple(replace(e, seq=e.seq + len(prefix), order=e.order + len(prefix)) for e in suffix)
    return ny, tuple(suffix), london, prefix + shared
