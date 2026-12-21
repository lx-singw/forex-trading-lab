"""Invented W1 direction, two D1 reviews and an H4/H1 turn for P23-S13."""

from datetime import date, time

from forex_demo_lab.program23 import Quote, Watermark
from forex_demo_lab.program23.civil import UTC, civil_ms, sessions
from forex_demo_lab.program23.cutoffs import Partition
from forex_demo_lab.program23.hourly import HOUR
from forex_demo_lab.program23.jea_a import Panel


BASE = 110000
CALENDAR = sessions(date(2000, 5, 1), weeks=16)
FIRST = CALENDAR[64].end_ms
REVIEW = CALENDAR[69].end_ms
OPEN = CALENDAR[70].start_ms
C = civil_ms(CALENDAR[72].day, time(12), UTC)
REOPEN = CALENDAR[75].start_ms


def fixture(*, short=False, target=2100, outcome="target", turn=1, retest=1,
            proof=1000, review_delay=0, overrides=()):
    """Return an independent panel and tape, never precomputed bars or orders.

    turn counts H4 buckets after the contact. retest counts hours from the
    first whole hour following the ordinary one-second turn publication lag.
    Overrides replace or add (UTC ms, bid offset, spread) before reflection.
    """
    if turn not in range(1, 8) or retest not in range(1, 6):
        raise ValueError("unknown turn or retest")
    if outcome not in ("target", "stop", "weekend", "hold"):
        raise ValueError("unknown ending")
    start, end = CALENDAR[0].start_ms, CALENDAR[-1].end_ms
    panel = Panel(CALENDAR, start - 1, CALENDAR[60].start_ms,
                  Partition(end - 1000, end - 1000, end))

    # Weeks 2, 5, 8 and 10 supply the four strict swing centers. Week 8
    # also creates supply. Week 12 forms demand. Week 13 leaves it fresh.
    levels = {2: 1750, 5: 850, 10: 950, 12: 1500, 13: 1500, 14: 1600, 15: 1500}
    bids = {at: levels.get(i // 5, 1400) for i, day in enumerate(CALENDAR)
            for at in range(day.start_ms, day.end_ms, HOUR)}

    def daily(index, candles):
        for i, values in enumerate(candles, index):
            for h in range(24):
                bids[CALENDAR[i].start_ms + h * HOUR] = values[h // 6]

    daily(40, ((target + 30, target + 60, target, target + 30),
               (target + 30, target + 80, target + 10, target + 40),
               (target + 40, target + 50, 1400, 1460), (1460, 1500, 1400, 1420)))
    daily(60, ((1130, 1160, 1050, 1090), (1090, 1150, 1070, 1140),
               (1140, 1470, 1100, 1450), (1450, 1550, 1390, 1500)))

    # Monday 00 UTC to Wednesday 04 UTC. Two declining highs at 1370
    # and 1240 with two right neighbors known strictly before contact.
    for i, level in enumerate((1300, 1300, 1300, 1300, 1370, 1290, 1270,
                               1210, 1220, 1240, 1210, 1200, 1190)):
        for h in range(4):
            bids[C + (4 * i + h - 60) * HOUR] = level
    for h, value in enumerate((1180, 1210, 1080, 1170)):
        bids[C + (h - 8) * HOUR] = value
    finish = C + 4 * (turn - 1) * HOUR
    for at in range(C - 4 * HOUR, finish - 4 * HOUR, HOUR):
        bids[at] = 1170
    for h, value in enumerate((1170, 1300, 1165, 1265)):
        bids[finish + (h - 4) * HOUR] = value

    hold = finish + retest * HOUR
    decision = hold + HOUR
    for at in range(finish, hold, HOUR):
        bids[at] = 1290
    for i, value in enumerate((1265, 1310, 1250, 1290)):
        bids[finish + i * 60_000] = value
    for i, value in enumerate((1290, 1300, 1230, 1270)):
        bids[hold + i * 60_000] = value
    bids[decision] = bids[decision + 3000] = bids[decision + 3001] = 1270
    if decision >= CALENDAR[73].start_ms:
        # Keep a late setup from creating another qualifying D1 departure
        # on Thursday and introducing a second location at the next review.
        bids[CALENDAR[73].end_ms - HOUR] = 1350
    # The next midnight tests financing before the first following exit.
    midnight = (decision // (24 * HOUR) + 1) * 24 * HOUR
    if outcome in ("target", "stop"):
        bids[midnight] = target if outcome == "target" else 1049
    if outcome == "weekend":
        bids[REOPEN] = 900
    bids[end - 1000] = 1500

    spreads = {}
    for stamp, value, spread in overrides:
        if not any(s.start_ms <= stamp < s.end_ms for s in CALENDAR):
            raise ValueError("override outside trading week")
        bids[stamp], spreads[stamp] = value, spread
    pending = [(t, 0, value) for t, value in bids.items()]
    for day in CALENDAR[4::5]:
        delay = review_delay if day.end_ms == REVIEW else 0
        pending.append((day.end_ms + delay, 1, day.end_ms))
    for t in range(OPEN + HOUR, CALENDAR[74].end_ms, HOUR):
        pending.append((t + (proof if t == finish else 1000), 1, t))
    tape = []
    for n, (t, is_proof, value) in enumerate(sorted(pending), 1):
        if is_proof:
            tape.append(Watermark(seq=n, order=n, receipt_ms=t, until_ms=value))
        else:
            bid = BASE + (3000 - value if short else value)
            tape.append(Quote(seq=n, order=n, source_ms=t, receipt_ms=t,
                              bid=bid, ask=bid + spreads.get(t, 10)))
    return panel, tuple(tape)
