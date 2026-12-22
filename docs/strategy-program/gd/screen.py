"""Invented, integer-only preflight. No request, account, file reader or purchase."""

from dataclasses import dataclass, replace
from datetime import date, timedelta


@dataclass(frozen=True)
class Slice:
    symbol: str
    first: int
    end: int
    receiver: bool = True
    ordered: bool = True
    revision: str = "invented-v1"


@dataclass(frozen=True)
class Proposal:
    slices: tuple
    channel: str = "invented-bounded"
    scope: str = "invented-development"
    retry: bool = False
    prior_cents: int = 0
    maximum_cents: tuple = (300, 700)
    credit_only: bool = True


def _screen(p):
    # The safe interval [10, 100) includes prehistory and settlement. Both
    # whole physical objects are required. [100, ...) is never readable.
    if (type(p) is not Proposal or p.channel != "invented-bounded"
            or p.scope != "invented-development" or p.retry is not False):
        return "access"
    if type(p.slices) is not tuple or len(p.slices) != 2:
        return "pair"
    for record, symbol in zip(p.slices, ("EURUSD", "GBPUSD")):
        if (type(record) is not Slice or record.symbol != symbol
                or record.revision != "invented-v1"):
            return "identity"
        if type(record.first) is not int or type(record.end) is not int:
            return "bounds"
        if record.first < 10 or record.end > 100:
            return "exposure"
        if record.first != 10 or record.end != 100:
            return "incomplete"
        if record.receiver is not True or record.ordered is not True:
            return "chronology"
    if (type(p.maximum_cents) is not tuple or len(p.maximum_cents) != 2
            or p.credit_only is not True
            or any(type(c) is not int or c < 0 for c in (*p.maximum_cents, p.prior_cents))
            or p.prior_cents + sum(p.maximum_cents) > 1000):
        return "budget"
    return "fixture-only"


def _weeks(start, end):
    """Optimistic count of Sunday through Friday spans, no holiday assumptions."""
    first = start + timedelta(days=(6 - start.weekday()) % 7)
    return max(0, ((end - first).days - 6) // 7 + 1)


def check():
    trial = Proposal((Slice("EURUSD", 10, 100), Slice("GBPUSD", 10, 100)))
    bad = [(replace(trial, channel=c), "access")
           for c in ("automatic-sync", "preview", "redirect", "cache", "unbounded", "terminal")]
    bad.extend([(replace(trial, scope="validation"), "access"),
                (replace(trial, retry=True), "access"),
                (replace(trial, slices=trial.slices[:1]), "pair"),
                (replace(trial, slices=trial.slices[::-1]), "identity")])
    for index in (0, 1):
        for change, reason in ((dict(first=9), "exposure"), (dict(end=101), "exposure"),
                               (dict(first=11), "incomplete"), (dict(end=99), "incomplete"),
                               (dict(first=None), "bounds"), (dict(ordered=False), "chronology"),
                               (dict(receiver=False), "chronology"), (dict(revision="new"), "identity")):
            objects = list(trial.slices)
            objects[index] = replace(objects[index], **change)
            bad.append((replace(trial, slices=tuple(objects)), reason))
    for change in (dict(credit_only=False), dict(prior_cents=1), dict(prior_cents=-1),
                   dict(maximum_cents=(True, 0)), dict(maximum_cents=(500, 501)),
                   dict(maximum_cents=(0, None)), dict(maximum_cents=(1000,))):
        bad.append((replace(trial, **change), "budget"))
    if _screen(trial) != "fixture-only" or any(_screen(p) != reason for p, reason in bad):
        raise ValueError("preflight")
    start, end = date(2010, 10, 1), date(2013, 1, 1)
    count = _weeks(start, end)
    if count != 117 or (end - start).days != 823 or 119 * 7 <= 823:
        raise ValueError("weekly-bound")
    return dict(denied=len(bad), maximum_normal_weeks=count, days=823, minimum_open_spacing=833,
                databento_credit_ceiling_cents=1000, spent_cents=0)
