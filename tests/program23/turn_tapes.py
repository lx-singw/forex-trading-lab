"""S21. Three funded policies on one invented 09:00 New York M5 break."""

from datetime import date

from forex_demo_lab.program23.civil import sessions
from forex_demo_lab.program23.cutoffs import Partition
from forex_demo_lab.program23.events import Quote, Watermark
from forex_demo_lab.program23.jea_a import Panel
from forex_demo_lab.program23.silver import Study

from .cameron_tapes import BASE, CALENDAR, E, HOUR, M5, hourly
from .ote_tapes import PREFIX, at, midnight


DAY = CALENDAR[-1].day
ZERO = midnight(DAY)
BREAK = ZERO + at(9)
RETURN = BREAK + 120000


def fixture(*, early=True, completed=True, lose_context=False):
    """One quote varies the return. One bid defines the earlier gap or equality."""
    # The extra Friday supplies a complete H1 warm-up even before funding
    # the prior New York reference. All three accounts start together.
    venue = sessions(date(2000, 4, 24))[-1:] + CALENDAR
    start, end = ZERO - 24 * HOUR, venue[-1].end_ms
    args = venue, venue[0].start_ms - 1, start, Partition(end - 1000, end - 1000, end)
    bids = {t: 950 if t < start else 1400 for d in venue for t in range(d.start_ms, d.end_ms, M5)}
    bids[start], bids[start + HOUR], bids[start + 16 * HOUR - M5] = 800, 2000, 1700
    for stamp, (bid, _) in hourly().items():
        # H1 impulse confirmed at 07:00 local, with a separate 1900 target.
        bids[stamp + 3 * HOUR] = 1900 if bid == 1450 else bid
    # Retain the lower 06:00 hour only for the parent veto. Its low then
    # becomes a newly confirmed swing at the same 09:00 publication as c.
    for t in range(E + (3 if lose_context else 2) * HOUR, BREAK, M5):
        bids[t] = 1260
    for i, candle in enumerate(PREFIX):
        stamp = ZERO + at(7, 45) + i * M5
        for j, bid in enumerate(candle):
            bids[stamp + j * 60000] = bid
    for i, candle in enumerate(((1260, 1300, 1180, 1240), (1240, 1310, 1210, 1300),
                                (1320, 1480, 1310 if completed else 1300, 1460)), -3):
        for j, bid in enumerate(candle):
            bids[BREAK + i * M5 + j * 60000] = bid
    for offset, bid in ((0, 1460), (3000, 1460), (4000, 1460),
                        (120000, 1305 if early else 1340), (240000, 1450),
                        (M5, 1450), (M5 + 3000, 1450), (M5 + 4000, 1450),
                        (M5 + 120000, 1330), (2 * M5, 2000)):
        bids[BREAK + offset] = bid
    marks = {d.end_ms: 0 for d in venue}
    marks.update((t, 1000) for t in range(start - HOUR, ZERO + at(6), HOUR))
    marks.update((t, 1000) for t in range(ZERO + at(6), end, M5))
    pending = [(t, 0, b) for t, b in bids.items()]
    pending.extend((t + lag, 1, t) for t, lag in marks.items())
    tape = []
    for n, (t, proof, value) in enumerate(sorted(pending), 1):
        if proof:
            tape.append(Watermark(seq=n, order=n, receipt_ms=t, until_ms=value))
        else:
            tape.append(Quote(seq=n, order=n, source_ms=t, receipt_ms=t,
                              bid=BASE + value, ask=BASE + value + 10))
    return Panel(*args), Study(*args), tuple(tape)
