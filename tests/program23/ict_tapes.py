"""S12 synthetic M5 paths with explicit bid, ask and finality perturbations."""

from datetime import date, time, timedelta

from forex_demo_lab.program23 import Quote, Watermark
from forex_demo_lab.program23.civil import NY, civil_ms, sessions
from forex_demo_lab.program23.cutoffs import Partition
from forex_demo_lab.program23.silver import Study


DAY = date(2000, 6, 6)
BASE = 110000
M5 = 300000
CARD = ((1320, 1410, 1320, 1390), (1390, 1500, 1330, 1480), (1480, 1550, 1450, 1510))
WALK = ((1370, 1410, 1320, 1380), (1380, 1510, 1330, 1500), (1500, 1550, 1450, 1490))


def at(hour, minute=0, ms=0):
    return ((hour * 60 + minute) * 60000) + ms


def bars(start, rows=CARD):
    return tuple((start + i * M5 + j, bid, 10) for i, candle in enumerate(rows)
                 for j, bid in enumerate(candle))


def fixture(*, quotes=(), proofs=(), short=False, day=DAY, target=2000,
            reference=None, plan_delay=100):
    """Offsets from the opportunity midnight, quotes first on receipt ties.

    The generator specifies one tick per otherwise unspecified bucket. Every
    tick is a separate observation. The runtime never fills in missing data.
    """
    if day.weekday() not in (1, 2, 3, 4):
        raise ValueError("use two consecutive weekdays")
    previous = day - timedelta(days=1)
    venue = sessions(day - timedelta(days=day.weekday()))[day.weekday()-1:day.weekday()+1]
    zero = civil_ms(day, time(0), NY)
    start, end = venue[0].start_ms, venue[-1].end_ms
    plan = Study(venue, start - 1, start, Partition(end - 1000, end - 1000, end))
    high, low, last = reference or (target, 1000, target - 200)
    explicit = ((at(-24), low, 10), (at(-23), high, 10),
                (at(-9, 55), last, 10), (at(-8), 1400, 10))
    ticks = {}
    for offset, bid, spread in (*explicit, *quotes):
        epoch = zero + offset
        if not start <= epoch < end or epoch in ticks:
            raise ValueError("unexpected tick time")
        ticks[epoch] = (bid, spread)
    pending = [(zero + until + delay, 1, zero + until) for until, delay in proofs]
    ref_end = civil_ms(previous, time(16), NY)
    pending.extend(((ref_end + plan_delay, 1, ref_end), (end, 1, end)))
    ordered = sorted(ticks)
    cursor = 0
    value = 1400
    for stamp in range(start, end, M5):
        prior = cursor
        while cursor < len(ordered) and ordered[cursor] < stamp + M5:
            t = ordered[cursor]
            value, spread = ticks[t]
            pending.append((t, 0, (value, spread)))
            cursor += 1
        if cursor == prior:
            pending.append((stamp, 0, (value, 10)))
    tape = []
    for n, (t, proof, item) in enumerate(sorted(pending), 1):
        if proof:
            tape.append(Watermark(seq=n, order=n, receipt_ms=t, until_ms=item))
        else:
            bid, spread = item
            bid = BASE + (3000 - bid if short else bid)
            tape.append(Quote(seq=n, order=n, receipt_ms=t, source_ms=t, bid=bid, ask=bid + spread))
    return plan, tuple(tape)


def shape(x, y):
    """A bullish P,M,N with near edge x, extreme y and 20 points of separation."""
    return ((y + 5, x - 20, y, x - 25), (x - 25, x + 30, y + 5, x + 25),
            (x + 25, x + 40, x, x + 30))


def paired():
    """One continuous day. Neither account sees a separate or shifted tape."""
    triples = ((3, WALK), (4, shape(1851, 1777)), (10, WALK),
               (11, shape(1850, 1776)), (14, shape(1800, 1711)), (15, shape(1810, 1731)))
    quotes = tuple(q for h, triple in triples for q in bars(at(h), triple)) + (
        (at(3, 15, 1001), 1450, 10), (at(3, 15, 4000), 1490, 10),
        (at(4, 15, 4000), 1881, 10), (at(4, 16), 1841, 10),
        (at(10, 15, 4000), 1490, 10), (at(10, 16), 1440, 10), (at(10, 30), 1319, 10),
        (at(11, 15, 4000), 1880, 10), (at(11, 16), 1840, 10), (at(11, 30), 1775, 10),
        (at(14, 15, 4000), 1830, 10), (at(14, 16), 1790, 10),
        (at(15, 15, 4000), 1840, 10), (at(15, 16), 1800, 10), (at(16), 1900, 10))
    return fixture(quotes=quotes, proofs=tuple((at(h, 15), 1000) for h, _ in triples),
                   reference=(2000, 800, 1700))
