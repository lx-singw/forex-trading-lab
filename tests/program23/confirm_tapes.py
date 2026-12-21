"""S13 A/B card. One complete raw bid/ask stream for both independent books."""

from forex_demo_lab.program23 import Quote, Watermark
from forex_demo_lab.program23.jea_a import Panel

from .jea_tapes import BASE, E, HOUR, fixture as s11


M15 = HOUR // 4
T = E + 14 * HOUR  # Thursday 06:00 UTC
CARD = ((1090, 1100, 1030, 1050), (1050, 1095, 1040, 1080),
        (1080, 1190, 1060, 1170), (1170, 1210, 1120, 1190))


def fixture(*, short=False, variant="card", overrides=()):
    """Extend S11's invented source schedule at quarter-hour resolution.

    Use absolute UTC milliseconds and unreflected bid offsets for overrides.
    No candle, order, pivot or level is supplied to either policy.
    """
    old, prefix = s11()
    panel = Panel(old.sessions, old.known_ms, old.funded_ms, old.partition)
    marks, proofs = {}, {}
    # Repeat the specified hourly value in each invented quarter of the
    # prehistory, so H4 and D1 geometry is the same as on the S11 card.
    for item in prefix:
        if item.receipt_ms >= E:
            break
        if type(item) is Quote:
            if item.source_ms % HOUR == 0:
                for i in range(4):
                    marks[item.source_ms + i * M15] = (item.bid - BASE, 10)
            else:
                marks[item.source_ms] = (item.bid - BASE, 10)
        else:
            proofs[item.until_ms] = item.receipt_ms
    marks[E + 2101] = (1280, 10)
    for stamp in range(E, T, M15):
        marks[stamp] = (1280, 10)
    # Two declining correction highs. The latter's second right neighbor
    # finishes at 05:45, leaving a proven prefix strictly before 06:00.
    for i, bid in enumerate((1170, 1170, 1170, 1190, 1160, 1150,
                             1130, 1120, 1140, 1130, 1120, 1120), -12):
        marks[T + i * M15] = (bid, 10)
    for stamp in range(E, T + 10 * M15, M15):
        proofs[stamp] = stamp + 100
    if variant not in ("card", "loss", "runaway", "bounce"):
        raise ValueError("unknown confirmation path")
    candles = CARD
    if variant == "loss":
        # A is stopped on t. The next two bars supply a distinct clean base.
        candles = ((1090, 1100, 970, 1050), (1050, 1100, 1030, 1050)) + CARD[1:]
    for i, values in enumerate(candles):
        for j, bid in enumerate(values):
            marks[T + i * M15 + j * 10000] = (bid, 10)
    for second, bid in ((11, 1080), (12, 1072), (13, 1070)):
        marks[T + second * 1000] = (bid, 10)
    activation = T + len(candles) * M15
    marks[activation] = (1190, 10)
    marks[activation + 2101] = (1190, 10)
    if variant == "runaway":
        marks[T + M15] = (1600, 10)
    if variant == "bounce":
        marks[activation + 3000] = (1100, 10)
        marks[activation + 4000] = (1101, 10)
    marks[activation + 60000] = (1090 if not short else 1100, 10)
    marks[activation + 300000] = (1600, 10)
    end = panel.partition.end_ms
    for stamp in range(activation + M15, end, M15):
        marks[stamp] = (1500, 10)
    proofs[end] = end
    for stamp, bid, spread in overrides:
        marks[stamp] = (bid, spread)
    messages = [(t, 0, data) for t, data in marks.items()]
    messages.extend((receipt, 1, end_ms) for end_ms, receipt in proofs.items())
    tape = []
    for n, (stamp, proof, data) in enumerate(sorted(messages), 1):
        if proof:
            tape.append(Watermark(seq=n, order=n, receipt_ms=stamp, until_ms=data))
        else:
            offset, spread = data
            bid = BASE + (2400 - offset if short else offset)
            tape.append(Quote(seq=n, order=n, receipt_ms=stamp, source_ms=stamp,
                              bid=bid, ask=bid + spread))
    return panel, tuple(tape)
