"""S22 TM/V05. Two actual H4 origins while the first broad purchase stays open."""

from dataclasses import replace

from forex_demo_lab.program23.events import Quote, Watermark

from . import mayne_tapes as m


DAY = 24 * m.HOUR
FIRST = m.END - DAY
SECOND = m.END + DAY

# Wednesday 12:00 through Friday 08:00. The preceding swing low
# is Wednesday's 1213 sweep. A fresh H=1730 and higher R=1250
# support Thursday's new 20:00 break, still below the first T.
_NEXT = (
    (1500, 1650, 1490, 1620),
    (1620, 1660, 1530, 1640),
    (1640, 1730, 1550, 1710),
    (1710, 1715, 1450, 1490),
    (1490, 1590, 1420, 1430),
    (1430, 1500, 1250, 1360),
    (1360, 1510, 1320, 1480),
    (1480, 1510, 1350, 1410),
    (1410, 1960, 1390, 1790),
    (1790, 1920, 1680, 1760),
    (1760, 1840, 1650, 1630),
)


def fixture():
    """Reuse the M5 approach twice. Shift the Friday child prices by 120."""
    base, tape = m.fixture()
    panel = replace(base, funded_ms=m.J - DAY)
    start = m.J - 9 * m.H4
    end = panel.partition.end_ms
    bids = {t: 1200 if t < start - DAY else 1500
            for d in panel.sessions for t in range(d.start_ms, d.end_ms, m.M5)}
    marks = {d.end_ms: d.end_ms for d in panel.sessions[4::5]}
    for event in tape:
        t = event.receipt_ms
        if type(event) is Quote:
            if start <= t < m.END + 180000:
                bids[t - DAY] = event.bid - m.BASE
            if m.J + 3 * m.H4 <= t < m.END + 180000:
                bids[t + DAY] = event.bid - m.BASE + 120
        elif start <= event.until_ms < m.END + 8 * m.M5:
            marks[event.until_ms - DAY] = t - DAY
            if event.until_ms >= m.J + 3 * m.H4:
                marks[event.until_ms + DAY] = t + DAY

    # Wednesday's first sweep is one point too deep. Keep Friday's
    # translated sweep at 1290 + 120 = 1410. Both enter the original zones.
    bids[m.V - DAY + 2 * m.M5 + 10000] = 1213
    for i, values in enumerate(_NEXT, -8):
        boundary = m.J + DAY + i * m.H4
        marks[boundary] = boundary + 100
        for j in range(48):
            bids[boundary + j * m.M5] = values[j // 12]
    bids[SECOND + 180000] = 1960
    bids[SECOND + 181000] = 2000
    bids[end - 1000] = 1500
    requests = [(t, False, bid) for t, bid in bids.items()]
    requests.extend((receipt, True, until) for until, receipt in marks.items())
    events = []
    for n, (t, proof, value) in enumerate(sorted(requests), 1):
        if proof:
            events.append(Watermark(seq=n, order=n, receipt_ms=t, until_ms=value))
        else:
            events.append(Quote(seq=n, order=n, receipt_ms=t, source_ms=t,
                                bid=m.BASE + value, ask=m.BASE + value + 10))
    return panel, tuple(events)
