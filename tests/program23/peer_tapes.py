"""S20 invented GBPUSD deliveries on an independent receipt clock."""

from dataclasses import replace

from forex_demo_lab.program23.events import Quote, Watermark
from forex_demo_lab.program23.raid_peer import Peer

from .ict_tapes import M5, at
from .ote_tapes import midnight


PEER_BASE = 130000


def fixture(study, mode="timely", *, short=False, modes=(), shift=1):
    """One peer scenario per opportunity day following the prior reference.

    The first crossing is shift scheduled M5 buckets after the raid at
    08:35 New York. Ordinals here are local to GBPUSD. They cannot prove
    the order of simultaneous EURUSD and GBPUSD receipts.
    """
    if mode == "absent":
        return Peer(())
    dates = [session.day for session in study.sessions[1:]]
    cases = modes or (mode,) * len(dates)
    bids = {t: 5400 for session in study.sessions
            for t in range(session.start_ms, session.end_ms, M5)}
    marks = {study.sessions[-1].end_ms: (0, 0)}
    for day, case in zip(dates, cases, strict=True):
        s = midnight(day) + at(8, 35)
        m = s + shift * M5
        end = m + 2 * M5
        for t in range(s + M5, end + 1, M5):
            marks[t] = 900, 0
        bids[s + 60000] = 5300
        bids[m + 60000] = 5310
        if case in ("timely", "late", "tie", "overlap", "stale"):
            bids[m + 60000] = 5290
            if case == "late":
                marks[end] = 1100, 0
            elif case == "tie":
                marks[end] = 1000, 0
            elif case == "overlap":
                marks[end] = 1000, 1
        elif case == "point":
            bids[m + 60000] = 5299
        elif case == "equal":
            bids[m + 60000] = 5300
        elif case == "contradictory":
            bids[m + 120000] = 5410
        elif case == "s-only":
            bids[s + M5 - 1] = 5290
        elif case == "before-m" and shift > 1:
            bids[s + M5] = 5290
        elif case == "n":
            bids[end - 1] = 5290
        elif case == "after-n":
            bids[end] = 5290
        elif case == "missing":
            # An empty middle interval cannot be imputed from S or N.
            del bids[m], bids[m + 60000]
            bids[end - 1] = 5290
        elif case != "negative":
            raise ValueError("unexpected peer scenario")

    events = [(stamp, bid, 0, 0) for stamp, bid in bids.items()]
    events.extend((end + lag, None, end, error) for end, (lag, error) in marks.items())
    tape = []
    for seq, (stamp, bid, until, error) in enumerate(sorted(events), 1):
        args = dict(symbol="GBPUSD", order=seq, seq=seq, receipt_ms=stamp)
        if bid is None:
            tape.append(Watermark(**args, until_ms=until, receipt_error_ms=error))
        else:
            level = PEER_BASE + (11000 - bid if short else bid)
            tape.append(Quote(**args, source_ms=stamp, bid=level, ask=level + 12))
    return Peer(tuple(tape), reliable="stale" not in cases)


def paired(study, tape):
    """S02 H08. Both N proofs share a stamp and the peer arrives first."""
    feed = fixture(study, modes=("equal", "timely"))
    cutoffs = {midnight(s.day) + at(8, 50) for s in study.sessions[1:]}
    eur = {e.until_ms: e for e in tape if type(e) is Watermark and e.until_ms in cutoffs}
    peer, order = [], []
    for event in feed.tape:
        if type(event) is Watermark and event.until_ms < study.partition.end_ms:
            event = replace(event, receipt_ms=event.until_ms + 1000)
            if event.until_ms in cutoffs:
                primary = eur[event.until_ms]
                if event.receipt_ms != primary.receipt_ms:
                    raise ValueError("expected simultaneous proofs")
                order.append((event.key, primary.key))
        peer.append(event)
    return Peer(tuple(peer), ties=tuple(order))
