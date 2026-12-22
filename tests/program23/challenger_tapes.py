"""S25. Invented H1 bids, executable tails and independent publication evidence."""

from datetime import date, timedelta

from forex_demo_lab.program23 import Quote, Watermark
from forex_demo_lab.program23.bars import Bar
from forex_demo_lab.program23.civil import Session
from forex_demo_lab.program23.cutoffs import Partition
from forex_demo_lab.program23.hourly import HOUR


OPEN = (2000 * 7 * 24 + 335) * HOUR  # Wednesday 23:00 UTC
LEVEL = 111000
FIRST = 111068


def bars(pattern="all", *, side=1, count=201, total=700, start=OPEN):
    """Construct the same pre-funding prices as the delivered quote tape."""
    closes = [0] * max(count, 201)
    if pattern in ("all", "two"):
        closes[-21:-1] = [-1 if pattern == "all" else 1] * 20
        closes[-1] = 40
    elif pattern == "opposed":
        # The older SMA50 observation exits with the opposite sign. The
        # fast cross sells while breakout and slow trend both buy.
        closes[-51], closes[-50], closes[-21], closes[-1] = -60, 65, 15, 40
    elif pattern == "reversion":
        closes[-2] = -20
    elif pattern != "flat":
        raise ValueError("unknown H1 pattern")
    width, extra = divmod(total, 14)
    result = []
    for i, close in enumerate(closes[len(closes) - count:]):
        at = start + (i - count) * HOUR
        low = high = close
        if i >= count - 14:
            low = -5 if close == 40 else -(width // 2)
            high = low + width + (extra if i == count - 1 else 0)
        opening, extreme, last = (LEVEL + side * n for n in (low, high, close))
        result.append(Bar(symbol="EURUSD", frame="H1", slot=i, start_ms=at, end_ms=at + HOUR,
                          open=opening, high=max(opening, extreme), low=min(opening, extreme),
                          close=last, count=3 if i >= count - 14 else 1,
                          published_ms=at + HOUR, order=i + 1))
    return tuple(result)


def fixture(policy="C01", profile="base", *, side=1, pattern=None, total=700, tail=None,
            first=FIRST, spread=10, count=201, proof=100, duration=2, liquidate=None, start=OPEN):
    """Tail quotes use (ms from funding, absolute bid, spread) in either direction."""
    from forex_demo_lab.program23.challenger import Plan

    if pattern is None:
        pattern = "reversion" if policy == "C03" else "all"
    close = duration * HOUR
    if liquidate is None:
        liquidate = close - 1000
    day = date(1970, 1, 1) + timedelta(days=start // (24 * HOUR))
    session = Session(day, start - count * HOUR, start + close)
    plan = Plan(policy=policy, profile=profile, sessions=(session,),
                known_ms=session.start_ms - 1, funded_ms=start,
                partition=Partition(start + liquidate, start + liquidate, start + close))
    points = []
    for b in bars(pattern, side=side, count=count, total=total, start=start):
        prices = (b.open, b.high if side == 1 else b.low, b.close)
        for delta, bid in enumerate(prices[:b.count]):
            points.append((b.start_ms + delta, bid, 10))
    points.append((start, first, spread))
    if tail is None:
        end_bid = first + 400 * side
        tail = ((2100, first, spread), (2101, first, spread), (3000, end_bid, 10))
        tail += tuple((i * HOUR, end_bid, 10) for i in range(1, duration))
    points.extend((start + ms, bid, width) for ms, bid, width in tail)
    # A single proof may release several hours. Its lag never moves the
    # source boundaries or admits a fill from the confirming candle.
    points.extend((start + i * HOUR + proof, None, start + i * HOUR)
                  for i in range(duration) if i * HOUR + proof < close)
    points.append((start + close, None, start + close))
    points.sort(key=lambda x: x[0])
    tape = []
    for n, (stamp, bid, value) in enumerate(points, 1):
        if bid is None:
            tape.append(Watermark(order=n, seq=n, receipt_ms=stamp, until_ms=value))
        else:
            tape.append(Quote(order=n, seq=n, receipt_ms=stamp, source_ms=stamp,
                              bid=bid, ask=bid + value))
    return plan, tuple(tape)


def amendment(policy="C07", profile="base", *, side=1, outcome="stop"):
    """Same fills for both clocks. Move from one point short to net half risk."""
    slip, offset = (2, 9) if profile == "base" else (5, 15)
    entry = FIRST + (10 if side == 1 else 0) + side * slip

    def quote(at, distance):
        bid = entry + side * distance - (10 if side == -1 else 0)
        return at, bid, 10

    start, duration = OPEN, 1
    tail = [(2100, FIRST, 10), (2101, FIRST, 10), quote(3000, offset + 49)]
    if outcome == "rollover":
        # Thursday and Friday both debit one unit. Round up the first
        # overnight cost to an executable point on a base sale.
        start, duration = OPEN + 24 * HOUR, 26
        debit = (3 if side == 1 else 2) if profile == "base" else (6 if side == 1 else 3)
        stop = offset + debit
        tail.extend(quote(i * HOUR, stop + 50) for i in range(1, 26))
        tail.extend((quote(25 * HOUR + 1000, stop), quote(25 * HOUR + 1001, stop - 1)))
    else:
        exits = {"stop": offset, "gap": offset - 120, "target": 220, "direct": 220,
                 "safe": offset - 1}
        trigger = 220 if outcome == "direct" else offset + 50 + (outcome == "safe")
        tail.extend((quote(4000, trigger), quote(5000, exits[outcome])))
    # Supply a liquidation quote even when an unmodified parent survives.
    tail.append((duration * HOUR - 1000, *tail[-1][1:]))
    return fixture(policy, profile, side=side, tail=tail, duration=duration, start=start)


def capacity(policy="C07", profile="base"):
    """An amended exit releases capacity ahead of a second 20-hour breakout."""
    trigger, stop = (139, 89) if profile == "base" else (148, 98)
    tail = ((2100, FIRST, 10), (2101, FIRST, 10), (3000, LEVEL + trigger, 10),
            (4000, LEVEL + stop, 10), (5000, LEVEL + 40, 10),
            (HOUR, LEVEL + 50, 10), (HOUR + 3000, LEVEL + 180, 10),
            (2 * HOUR, LEVEL + 180, 10), (2 * HOUR + 2100, LEVEL + 180, 10),
            (2 * HOUR + 2101, LEVEL + 180, 10), (2 * HOUR + 3000, LEVEL + 530, 10))
    return fixture(policy, profile, tail=tail, duration=3, start=OPEN - 4 * HOUR)
