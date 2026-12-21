"""Invented bid/ask paths for S10. No signal, entry or exit instructions."""

from datetime import date

from forex_demo_lab.program23 import Quote, Watermark
from forex_demo_lab.program23.civil import Session
from forex_demo_lab.program23.controls import ControlPlan
from forex_demo_lab.program23.cutoffs import Partition
from forex_demo_lab.program23.hourly import HOUR

OPEN = 335 * HOUR  # Wednesday 23:00 UTC
LEVEL = 111000


def fixture(*, policy="C00", profile="base", side=1, total=700, tail=None,
            first=111068, spread=10, count=201, proof=100, duration=2,
            liquidate=None, start=OPEN, level=LEVEL):
    """Each funded quote is (milliseconds since opening, bid, spread)."""
    close = duration * HOUR
    if liquidate is None:
        liquidate = close - 1000
    session = Session(date(1970, 1, 14), start - count * HOUR, start + close)
    plan = ControlPlan(policy=policy, profile=profile, sessions=(session,),
                       known_ms=session.start_ms - 1, funded_ms=start,
                       partition=Partition(start + liquidate, start + liquidate, start + close))
    tape = []

    def tick(at, bid, width=10):
        n = len(tape) + 1
        tape.append(Quote(seq=n, order=n, receipt_ms=at, source_ms=at, bid=bid, ask=bid + width))

    def publish(at, end):
        n = len(tape) + 1
        tape.append(Watermark(seq=n, order=n, receipt_ms=at, until_ms=end))

    width, extra = divmod(total, 14)
    for i in range(count):
        at = session.start_ms + i * HOUR
        if i >= count - 14:
            low = level - width // 2
            tick(at, low)
            tick(at + 1, low + width + (extra if i == count - 1 else 0))
        tick(at + 2, level + (side if i == count - 1 else 0))
    tick(start, first, spread)
    publish(start + proof, start)
    if tail is None:
        tail = ((2101, first, spread), (HOUR, 111900 if side == 1 else 110100, 10))
    for offset, bid, width in tail:
        tick(start + offset, bid, width)
    publish(start + close, start + close)
    return plan, tuple(tape)


def two_crosses(*, gap=110680, profile="base"):
    """Stop a long, reverse the raw crossover and liquidate in hour two."""
    start = OPEN - 4 * HOUR
    plan, original = fixture(profile=profile, start=start, tail=(
        (2101, 111068, 10), (3000, gap, 10), (HOUR, gap, 10)))
    tape = list(original[:-1])
    # The first range leaving the window is 52, the final one is 48.
    # The 388-point gap hour then gives (700 - 52 + 388) / 7 = 148.
    for i, diff in ((188, 2), (227, -2)):
        q = tape[i]
        tape[i] = Quote(seq=q.seq, order=q.order, receipt_ms=q.receipt_ms, source_ms=q.source_ms,
                        bid=q.bid + diff, ask=q.ask + diff)
    n = len(tape) + 1
    end = plan.partition.end_ms
    tape.append(Watermark(seq=n, order=n, receipt_ms=start + HOUR + 100, until_ms=start + HOUR))
    for i, at in enumerate((start + HOUR + 2101, end - 1000), 1):
        tape.append(Quote(seq=n+i, order=n+i, receipt_ms=at, source_ms=at, bid=gap, ask=gap+10))
    tape.append(Watermark(seq=n+3, order=n+3, receipt_ms=end, until_ms=end))
    return plan, tuple(tape)
