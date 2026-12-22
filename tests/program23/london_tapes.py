"""S18 invented London weekday history, overnight range and first reclaim."""

from datetime import time, timedelta

from forex_demo_lab.program23 import Quote, Watermark
from forex_demo_lab.program23.civil import LONDON, civil_ms, sessions
from forex_demo_lab.program23.cutoffs import Partition
from forex_demo_lab.program23.silver import Study

from .ict_tapes import BASE, DAY, at


M15 = 900000
OPEN = at(7)
RAID = at(7, 15)
RECLAIM = RAID + M15
CONFIRM = RECLAIM + M15
EXIT = at(11)
CLOSE = at(16)
CUTOFF = CLOSE + M15


def midnight(day=DAY):
    return civil_ms(day, time(0), LONDON)


def _calendar(day, history, holidays, early_closes):
    if day.weekday() > 4 or not 1 <= history <= 39:
        raise ValueError("invalid London fixture history")
    first = day
    for _ in range(history):
        first -= timedelta(days=3 if first.weekday() == 0 else 1)
    monday = first - timedelta(days=first.weekday())
    venue = sessions(monday, (day - monday).days // 7 + 1, holidays=holidays,
                     early_closes=early_closes)
    return tuple(s for s in venue if first <= s.day <= day)


def fixture(*, day=DAY, short=False, overrides=(), proofs=(), through=RAID,
            reference=(2100, 900, 1800), width=400, outcome="target", holidays=(),
            early_closes=(), history=26):
    """Offsets are milliseconds from London midnight on the funded date.

    Supply (offset, bid, spread) before the optional reflection, or (end,
    proof lag) to defer a publication and suppress intervening proofs. Older
    dates have range 900, with the prior weekday set by (high, low, close).
    Quotes win delivery ties. No quote is generated in a scheduled closure.
    """
    if outcome not in ("target", "stop", "gap", "clock"):
        raise ValueError("unknown London outcome")
    venue = _calendar(day, history, holidays, early_closes)
    start, end = venue[0].start_ms, venue[-1].end_ms
    zero = midnight(day)
    study = Study(venue, start - 1, min(zero, end - 2000),
                  Partition(end - 1000, end - 1000, end), holidays=holidays)

    # Materialize every scheduled M15 bucket, including Friday's final one.
    # Reference dates follow London midnight, independently of NY closes.
    ticks = {stamp - zero: (1400, 10)
             for s in venue for stamp in range(s.start_ms, s.end_ms, M15)}
    for session in venue:
        if session.day >= day:
            continue
        base = midnight(session.day) - zero
        high, low, last = reference if session.day == day - timedelta(days=1) else (1900, 1000, 1400)
        for offset, price in ((base, low), (base + M15, high), (base + at(23, 45), last)):
            if offset in ticks:
                ticks[offset] = price, 10

    morning = {t: 1200 + width // 2 for t in range(0, OPEN, M15)}
    morning[0], morning[M15] = 1200, 1200 + width
    morning.update((t, 1220) for t in range(OPEN, at(10), M15))
    morning[OPEN] = 1200
    for minute, bid in enumerate((1220, 1230, 1180, 1210)):
        morning[through + minute * 60000] = bid
    for delta, bid in ((0, 1215), (3000, 1218), (4000, 1220), (180000, 1238),
                       (M15, 1239), (M15 + 3000, 1239), (M15 + 4000, 1240)):
        morning[through + M15 + delta] = bid
    morning[EXIT] = {"target": 1200 + width, "stop": 1179, "gap": 1100, "clock": 1400}[outcome]
    morning[CLOSE] = 1500
    for offset, bid in morning.items():
        if offset - offset % M15 in ticks:
            ticks[offset] = bid, 10
    for offset, bid, spread in overrides:
        if offset - offset % M15 not in ticks:
            raise ValueError("override outside London fixture")
        ticks[offset] = bid, spread

    marks = {s.end_ms - zero: 0 for s in venue}
    for t in (0, *range(OPEN, at(10, 45), M15)):
        if start <= zero + t < end - 1000:
            marks[t] = 1000
    for t, lag in proofs:
        marks = {k: v for k, v in marks.items() if not t < k <= t + lag}
        marks[t] = lag
    pending = [(zero + t, 0, pair) for t, pair in ticks.items()]
    pending.extend((zero + t + lag, 1, zero + t) for t, lag in marks.items())
    tape = []
    for n, (stamp, proof, value) in enumerate(sorted(pending), 1):
        if proof:
            tape.append(Watermark(seq=n, order=n, receipt_ms=stamp, until_ms=value))
        else:
            price, spread = value
            bid = BASE + (3000 - price if short else price)
            tape.append(Quote(seq=n, order=n, receipt_ms=stamp, source_ms=stamp,
                              bid=bid, ask=bid + spread))
    return study, tuple(tape)
