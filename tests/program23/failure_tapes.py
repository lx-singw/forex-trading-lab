"""S24. Two frozen H4 maps, a full first return and one subsequent retest."""

from forex_demo_lab.program23 import Quote, Watermark

from . import mayne_tapes as m
from .mayne_tapes import BASE, H4, HOUR, J, M5, M15, V


F = J + 3 * H4
INSIDE = F + 2 * HOUR + 10000
END = F + H4
ACTIVATE = END + 2101
TOUCH = END + 60000
FILL = END + 62000
EXIT = END + 180000
EXPIRY = END + 6 * H4
NARROW = (1520, 1540, 1030, 1070)
WIDE = (1520, 1540, 930, 980)


def fixture(*, wide=True, short=True, children=False, failure=None, outcome="target",
            proof=100, overrides=()):
    """Default to a sale on failure of a purchase block. Reflect bids for a buy.

    Failure is the H4 bid OHLC. Quote overrides are absolute UTC ms, bid
    offset and spread before reflection. Proof changes only F's finality.
    The children option retains S22's M15 and M5 paths inside F.
    """
    if outcome not in ("target", "stop", "gap", "miss", "expiry", "clock"):
        raise ValueError("unknown failure example")
    if children and failure is not None:
        raise ValueError("use quote overrides to change the nested example")
    panel, original = m.fixture(outcome="stop")
    candle = failure if failure is not None else WIDE if wide else NARROW
    ticks, marks = {}, {}
    for e in original:
        t = e.receipt_ms
        if type(e) is Watermark:
            marks[e.until_ms] = t
        elif t < F or children and t < F + 2 * HOUR:
            ticks[t] = e.bid - BASE, e.ask - e.bid
        elif t < END:
            ticks[t] = candle[(t - F) // HOUR], 10
        else:
            ticks[t] = 1040, 10

    # Keep the block endpoints at 1150 and 1380. Its 160-point body and
    # the 180-point body immediately before F straddle a median of 170.
    for i in range(12):
        ticks[J - H4 + i * M5] = 1360, 10
        if wide:
            ticks[J - 8 * H4 + 2 * HOUR + i * M5] = 350, 10
            ticks[J - 3 * H4 + 2 * HOUR + i * M5] = 500, 10
            ticks[J + HOUR + i * M5] = 2500, 10
    if children:
        ticks[F] = candle[0], 10
        if wide:
            # 62.5% into the wider leg. Preserve both continuation entries
            # and flush them at their resulting stop before failure is known.
            ticks[V + 2 * M5 + 10000] = 1250, 10
            ticks[m.END + 180000] = 1249, 10
    if failure is None:
        # Price returns to the old edge inside F, before any failure proof.
        ticks[INSIDE] = 1150, 10

    ticks[END + proof + 2000] = 1040, 10
    ticks[END + proof + 2001] = 1040, 10
    if outcome == "expiry":
        ticks[EXPIRY] = 1160, 10
    elif outcome != "miss":
        # Bid equality fills only the short. The reflected ask reaches the
        # numeric long limit on the next update. A gap crosses both stops.
        ticks[TOUCH] = (1550, 20) if outcome == "gap" else (1150, 10)
        ticks[FILL] = 1160, 10
        if outcome == "target":
            ticks[EXIT] = (500 if wide else 1000), 10
        elif outcome == "stop":
            if short:
                ticks[EXIT - 1] = 1378, 10
            ticks[EXIT] = (1378, 13) if short else (1381, 10)
    for t, bid, spread in overrides:
        ticks[t] = bid, spread

    marks[END] = END + proof
    for t in range(END + H4, panel.partition.end_ms, H4):
        if t > END + proof:
            marks[t] = t + 100
    pending = [(t, False, pair) for t, pair in ticks.items()]
    pending.extend((receipt, True, until) for until, receipt in marks.items())
    tape = []
    for n, (t, mark, value) in enumerate(sorted(pending), 1):
        if mark:
            tape.append(Watermark(seq=n, order=n, receipt_ms=t, until_ms=value))
        else:
            price, spread = value
            bid = BASE + (price if short else 3000 - price)
            tape.append(Quote(seq=n, order=n, source_ms=t, receipt_ms=t, bid=bid, ask=bid + spread))
    return panel, tuple(tape)
