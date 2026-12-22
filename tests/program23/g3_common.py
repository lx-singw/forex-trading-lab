"""One invented EURUSD source. The final two venue hours reproduce S25 'all'."""

from dataclasses import replace
from datetime import date

from forex_demo_lab.program23 import Quote, Watermark
from forex_demo_lab.program23.civil import sessions
from forex_demo_lab.program23.cutoffs import Partition
from forex_demo_lab.program23.hourly import HOUR
from forex_demo_lab.program23.jea_a import Panel
from forex_demo_lab.program23.panel import Path
from forex_demo_lab.program23.raid_peer import Peer

from .challenger_tapes import bars, FIRST, LEVEL


def fixture():
    days = sessions(date(2000, 1, 3), weeks=5)[-23:]
    end = days[-1].end_ms
    start = end - 2 * HOUR
    part = Partition(end - 1000, end - 1000, end)
    plan = Panel(days, days[0].start_ms - 1, start, part)
    path = []

    def tick(t, bid):
        n = len(path) + 1
        path.append(Quote(order=n, seq=n, source_ms=t, receipt_ms=t, bid=bid, ask=bid + 10))

    def proof(t, lag=100):
        n = len(path) + 1
        path.append(Watermark(order=n, seq=n, receipt_ms=t + lag, until_ms=t))

    shape = {b.start_ms: b for b in bars(start=start)[-21:]}
    for day in days:
        step = HOUR // (12 if day.day >= days[-9].day else 4)
        for t in range(day.start_ms, day.end_ms, step):
            if t == start - HOUR:
                proof(t, 0)
            if t == start:
                tick(t, FIRST)
                proof(t)
                tick(t + 2100, FIRST)
                tick(t + 2101, FIRST)
                tick(t + 3000, FIRST + 400)
            elif t > start:
                tick(t, FIRST + 400)
                if t == start + HOUR:
                    proof(t)
            else:
                bar = shape.get(t - t % HOUR)
                if bar and t == bar.start_ms:
                    tick(t, bar.open)
                    tick(t + 1, bar.high)
                else:
                    tick(t, bar.close if bar else LEVEL)
    tick(end - 1000, FIRST + 400)
    proof(end, 0)
    pound = tuple(replace(e, seq=i, order=i, symbol="GBPUSD")
                  for i, e in enumerate((q for q in path if q.receipt_ms >= days[-2].start_ms), 1))
    return Path(plan, tuple(path), Peer(pound))
