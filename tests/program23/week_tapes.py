"""S18 weekly quotes and finality on a declared New York venue calendar."""

from datetime import date, time, timedelta

from forex_demo_lab.program23 import Quote, Watermark
from forex_demo_lab.program23.civil import NY, civil_ms, sessions
from forex_demo_lab.program23.cutoffs import Partition
from forex_demo_lab.program23.silver import Study


MONDAY = date(2000, 3, 27)
BASE = 110000
HOUR = 3600000
FLAT = (1500, 1700, 1250, 1500)
TEST = (1400, 1650, 1050, 1150)


def reopen(monday=MONDAY):
    """Immediately following Sunday at 17:00 New York."""
    return civil_ms(monday + timedelta(days=6), time(17), NY)


def fixture(*, monday=MONDAY, warmup=5, short=False, test=TEST, publication=None,
            overrides=(), outcome="target", exit_ms=60000, extra=0, holidays=(),
            early_closes=(), history=(), proofs=()):
    """Offsets in milliseconds from reopening, mirror all bid prices last.

    Week zero is the test. History pairs a relative week with its four
    unreflected bids. Proofs pair relative weeks with receipt lags from
    their closes. Publication overrides the test proof relative to reopen.
    """
    first = monday - timedelta(weeks=warmup)
    venue = sessions(first, warmup + 2 + extra, holidays=holidays, early_closes=early_closes)
    beginning = civil_ms(monday - timedelta(days=1), time(17), NY)
    zero, end = reopen(monday), venue[-1].end_ms
    panel = Study(venue, venue[0].start_ms - 1, beginning,
                  Partition(end - 1000, end - 1000, end), holidays)
    samples = {-4: (1500, 1700, 1100, 1500), -2: (1500, 1900, 1250, 1500), 0: test}
    samples.update(history)
    closes, ticks = {}, {}
    for session in venue:
        number = (session.day - monday).days // 7
        closes[number] = session.end_ms
        if number <= 0:
            points = samples.get(number, FLAT)
            bid = points[min(3, session.day.weekday())]
        else:
            bid = 1400
        ticks[session.start_ms] = bid, 10

    for offset in (0, 2000, 3000):
        if any(s.start_ms <= zero + offset < s.end_ms for s in venue):
            ticks[zero + offset] = 1140, 10
    if outcome != "clock":
        bid = {"target": 1900, "stop": 1049, "jump": 2100, "gap": 1000}[outcome]
        if any(s.start_ms <= zero + exit_ms < s.end_ms for s in venue):
            ticks[zero + exit_ms] = bid, 10
    ticks[end - 1000] = 1400, 10
    for offset, bid, spread in overrides:
        ticks[zero + offset] = bid, spread

    lags = dict(proofs)
    pending = []
    for number, close in closes.items():
        at = close + lags.get(number, 1000)
        if number == 0 and publication is not None:
            at = zero + publication
        pending.append((end if close == end else at, 1, close))
    pending.extend((stamp, 0, point) for stamp, point in ticks.items())
    tape = []
    for n, (t, proof, item) in enumerate(sorted(pending), 1):
        if proof:
            tape.append(Watermark(seq=n, order=n, receipt_ms=t, until_ms=item))
        else:
            bid, spread = item
            bid = BASE + (3000 - bid if short else bid)
            tape.append(Quote(seq=n, order=n, receipt_ms=t, source_ms=t, bid=bid, ask=bid + spread))
    return panel, tuple(tape)
