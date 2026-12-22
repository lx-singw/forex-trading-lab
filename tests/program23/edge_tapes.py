"""S23. One funded tape, three local boxes and two copies of the same turn."""

from dataclasses import replace

from forex_demo_lab.program23 import Quote, Watermark
from forex_demo_lab.program23.civil import ict_windows

from .ict_tapes import BASE, DAY, M5, at
from .london_tapes import M15, fixture as london_history, midnight


MODES = ("untouched", "first", "equal", "expansion")
LONDON_S = at(7, 15)
NEW_YORK_S = at(8, 30)
FIRST = at(0, 1)
RAID = at(0, 2)
RECOVERY = M15
TURN = 2 * M15
EXIT = at(10, 45)


def _turn(mode):
    # S always opens at 1310, reaches 1290 and recovers to 1330.
    # Move one earlier bid, or move M's final bid and hold it to activation.
    first = {"first": 1501, "equal": 1500}.get(mode, 1320)
    close = 1510 if mode == "expansion" else 1340
    return ((0, 1310), (FIRST, first), (RAID, 1290), (M5, 1320), (2 * M5, 1330),
            (RECOVERY, 1330), (RECOVERY + 3000, 1330), (RECOVERY + 4000, 1330),
            (RECOVERY + M5, 1325), (RECOVERY + 2 * M5, 1340), (TURN - 60000, close),
            (TURN, close), (TURN + 3000, close), (TURN + 4000, close))


def fixture(mode="untouched", *, day=DAY, short=False):
    """Signature matches S19 contrast. Only London adds pre-funding history.

    S is repeated at 07:15 London and 08:30 New York. Different reference
    windows all produce the same [1300, 1500] bid box before reflection.
    The 20 London reference dates and the two New York dates use one start
    for funded activity. All three policies see every later quote and proof.
    """
    if mode not in MODES or day.weekday() != 1:
        raise ValueError("use a known edge path on a regular Tuesday")
    earlier, tape = london_history(day=day, history=20, short=short)
    funding = earlier.sessions[-2].start_ms
    london = replace(earlier, funded_ms=funding)
    ny = replace(london, sessions=london.sessions[-2:])
    prefix = tuple(e for e in tape if e.receipt_ms < funding)
    uk = midnight(day)
    windows = ict_windows(day)
    ref = windows["reference"]
    zero = windows["judas"].start_ms
    end = ny.partition.end_ms

    bids = {t: 1400 for t in range(funding, end, M5)}
    # Both preceding closes are in the upper third of their own ranges.
    # London 23:55 stays inside Judas's box even in offset-mismatch weeks.
    bids.update({ref.start_ms: 250, ref.start_ms + M5: 2050,
                 ref.end_ms - M5: 1800, uk - M5: 1480,
                 uk + at(1): 1300, uk + at(2): 1500, zero: 1310})
    # Give the nine preceding New York quarters real 20-point bodies.
    for t in range(zero + NEW_YORK_S - 9 * M15, zero + NEW_YORK_S, M15):
        bids[t], bids[t + 2 * M5] = 1390, 1410
    bids[zero + at(7, 35)] = 1300
    bids[zero + at(8, 5)] = 1500
    for start in (uk + LONDON_S, zero + NEW_YORK_S):
        bids.update((start + t, price) for t, price in _turn(mode))
    bids[zero + EXIT] = 2050

    marks = {s.end_ms: 0 for s in ny.sessions}
    marks.update((t, 1000) for t in (ref.end_ms, uk, *range(zero, zero + at(11, 15), M15)))
    pending = [(t, False, bid) for t, bid in bids.items()]
    pending.extend((t + lag, True, t) for t, lag in marks.items())
    events = []
    for n, (stamp, proof, value) in enumerate(sorted(pending), 1):
        if proof:
            events.append(Watermark(seq=n, order=n, receipt_ms=stamp, until_ms=value))
        else:
            bid = BASE + (3000 - value if short else value)
            events.append(Quote(seq=n, order=n, source_ms=stamp, receipt_ms=stamp,
                                bid=bid, ask=bid + 10))
    shared = tuple(replace(e, order=e.order + len(prefix), seq=e.seq + len(prefix))
                   for e in events)
    return ny, tuple(events), london, prefix + shared
