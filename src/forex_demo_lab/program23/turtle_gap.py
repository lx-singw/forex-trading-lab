"""ICT-G. Freeze one pre-existing hourly gap on the New York morning map."""

from dataclasses import dataclass

from .bars import Bar
from .civil import ict_windows
from .events import InputError, Quote
from .grids import WIDTHS
from .ict_morning import Morning, _path
from .ict_plan import Gap


_HOUR = WIDTHS["H1"]


@dataclass(frozen=True, slots=True)
class Candidate:
    gap: Gap
    reason: str = ""
    touch: Quote | None = None


@dataclass(frozen=True, slots=True)
class Selection:
    morning: Morning
    gap: Gap | None
    reason: str
    candidates: tuple[Candidate, ...] = ()


def _hours(hours, midnight, end):
    """Seven third-candle ends need nine full H1 bars, starting the prior evening."""
    start = midnight - 3 * _HOUR
    group = tuple(b for b in hours if start <= b.start_ms < end)
    if (len(group) * _HOUR != end - start
            or any(b.frame != "H1" or b.symbol != "EURUSD"
                   or b.definition_digest != group[0].definition_digest
                   or b.start_ms != start + i * _HOUR or b.end_ms != b.start_ms + _HOUR
                   or b.slot != group[0].slot + i for i, b in enumerate(group))):
        raise InputError("incomplete-turtle-hours")
    for left, right in zip(group, group[1:]):
        if left.order == right.order:
            if (left.earliest_ms, left.published_ms, left.proof_key) != (
                    right.earliest_ms, right.published_ms, right.proof_key):
                raise InputError("inconsistent-turtle-proof")
        elif left.order > right.order or left.published_ms > right.earliest_ms:
            raise InputError("unordered-turtle-hours")
    return group


def _area(group):
    # S12's M5 gap uses all three extrema for protection. Turtle Soup uses
    # the far edge of the old space, irrespective of the eventual M5 low/high.
    p, m, n = group
    if m.close > m.open and n.low > p.high:
        return Gap(group, "buy", n.low, p.high, p.high)
    if m.close < m.open and n.high < p.low:
        return Gap(group, "sell", n.high, p.low, p.low)
    return None


def _inspect(morning, gap, tape, cutoff):
    plan = morning.plan
    if gap.side != plan.side:
        return Candidate(gap, "opposite")
    sign = 1 if gap.side == "buy" else -1
    if (gap.near - morning.j) * sign >= 0:
        return Candidate(gap, "not-beyond-j")
    if (not plan.low <= gap.far <= plan.high
            or (2 * gap.near - plan.high - plan.low) * sign >= 0):
        return Candidate(gap, "outside-half")
    for q in tape:
        if q.source_ms >= gap.end_ms and (q.bid - gap.near) * sign <= 0:
            if q.receipt_bounds[0] < cutoff <= q.receipt_bounds[1]:
                raise InputError("ambiguous-turtle-touch")
            reason = "spent" if q.receipt_bounds[1] < cutoff else "late-touch"
            return Candidate(gap, reason, q)
    return Candidate(gap)


def _nearest(j, choices):
    # A pre-open disqualifier delivered late can veto the frozen choice.
    # It cannot move the morning to another area that happened to survive.
    return min((c for c in choices if c.reason in ("", "late-touch")),
               key=lambda c: (abs(j - c.gap.near), -c.gap.end_ms), default=None)


def select(morning: Morning, hours: tuple[Bar, ...], quotes: tuple[Quote, ...]) -> Selection:
    """Supply S06 H1 history and all admitted bids through the pre-open interval."""
    if morning.reason:
        return Selection(morning, None, morning.reason)
    windows = ict_windows(morning.plan.day)
    midnight, pivots = windows["asia"].end_ms, windows["pivots"]
    group = _hours(hours, midnight, pivots.start_ms)
    tape = tuple(_path(quotes, midnight, pivots.end_ms))
    if not tape or tape[-1].source_ms < pivots.start_ms:
        raise InputError("missing-turtle-bids")
    results = []
    for i in range(2, len(group)):
        if not group[i].known_before(pivots.end_ms):
            break
        gap = _area(group[i-2:i+1])
        if gap:
            results.append(_inspect(morning, gap, tape, pivots.end_ms))
    pick = _nearest(morning.j, results)
    if pick is None:
        return Selection(morning, None, "no-fresh-gap", tuple(results))
    return Selection(morning, pick.gap, pick.reason, tuple(results))
