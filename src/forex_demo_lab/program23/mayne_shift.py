"""Mayne D. Freeze a child reference, test one closing break and its successor."""

from dataclasses import dataclass, replace
from fractions import Fraction

from .bars import Bar
from .events import InputError, Quote
from .grids import WIDTHS
from .mayne_map import Origin
from .pivots import PivotCheck, first_visit, pivot_checks


@dataclass(frozen=True, slots=True)
class Strength:
    median: Fraction | None
    body: int
    span: int
    reason: str = ""


@dataclass(frozen=True, slots=True)
class Gap:
    low: int
    high: int
    limit: int


def _sign(side):
    if side not in ("buy", "sell"):
        raise InputError("invalid-mayne-side")
    return 1 if side == "buy" else -1


def _adjacent(left, right):
    if (left.symbol, left.frame, left.definition_digest) != (
            right.symbol, right.frame, right.definition_digest):
        raise InputError("mixed-mayne-history")
    if left.order == right.order:
        ordered = (left.published_ms, left.earliest_ms) == (right.published_ms, right.earliest_ms)
    else:
        ordered = left.order < right.order and left.published_ms <= right.earliest_ms
    if not ordered:
        raise InputError("unordered-mayne-history")
    return left.end_ms == right.start_ms and left.slot + 1 == right.slot


def strength(bars: tuple[Bar, ...], side: str) -> Strength:
    """Evaluate at publication. The preceding ten slots never shift for a late proof."""
    sign = _sign(side)
    window = bars[-11:]
    if not window or window[-1].frame not in ("M5", "H4"):
        raise InputError("invalid-mayne-strength-frame")
    b = window[-1]
    body, span = abs(b.close - b.open), b.high - b.low
    if len(window) != 11 or not all(_adjacent(a, c) for a, c in zip(window, window[1:])):
        return Strength(None, body, span, "strength-history")
    bodies = sorted(abs(a.close - a.open) for a in window[:-1])
    median = Fraction(bodies[4] + bodies[5], 2)
    reason = ""
    if not median:
        reason = "zero-median"
    elif not span:
        reason = "zero-range"
    elif (b.close - b.open) * sign * 2 < 3 * median:
        reason = "weak-body"
    elif 5 * body < 3 * span:
        reason = "body-share"
    elif 4 * (b.high - b.close if sign == 1 else b.close - b.low) > span:
        reason = "close-location"
    return Strength(median, body, span, reason)


def gap(bars: tuple[Bar, ...], side: str) -> Gap | None:
    """Strict outer wicks around the middle break. Round toward the passive side."""
    sign = _sign(side)
    if len(bars) < 3:
        return None
    p, m, n = bars[-3:]
    if n.frame != "M5" or not _adjacent(p, m) or not _adjacent(m, n):
        return None
    low, high = (p.high, n.low) if sign == 1 else (n.high, p.low)
    if low >= high:
        return None
    return Gap(low, high, (low + high + int(sign == -1)) // 2)


@dataclass(frozen=True, slots=True)
class Shift:
    origin: Origin
    start_ms: int
    pivot: PivotCheck | None = None
    last: Bar | None = None
    y: int | None = None
    m: Bar | None = None
    n: Bar | None = None
    power: Strength | None = None
    gap: Gap | None = None
    reason: str = ""

    @property
    def k(self):
        return self.pivot.level if self.pivot else None

    @property
    def limit(self):
        return self.gap.limit if self.gap else None


def contact(origin: Origin, bars: tuple[Bar, ...], quotes: tuple[Quote, ...]) -> Shift:
    """Freeze K before V starts. A later touch can veto it but cannot promote another."""
    q = origin.contact
    if origin.stage != "visit" or not q or not origin.t or not origin.block:
        raise InputError("missing-mayne-visit")
    width = WIDTHS["M5"]
    start = q.source_ms // width * width
    if q.source_bounds[0] < start or q.source_bounds[1] >= start + width:
        raise InputError("ambiguous-mayne-visit")
    shift = Shift(origin, start)
    sign = origin.sign
    if (q.bid - origin.far) * sign < 0:
        return replace(shift, reason="skipped-block")
    if origin.t.window[-1].earliest_ms <= start < origin.published_ms:
        raise InputError("ambiguous-mayne-target")
    if start < origin.published_ms:
        return replace(shift, reason="late-target")
    if bars and (bars[-1].symbol != q.symbol or bars[-1].frame != "M5"):
        raise InputError("invalid-mayne-child")
    checks = pivot_checks(bars, "TM", before_ms=start)
    k = next((p for p in reversed(checks) if p.kind == origin.h.kind
              and first_visit(p, quotes, before_ms=start) is None), None)
    if not k:
        return replace(shift, reason="no-k")
    shift = replace(shift, pivot=k)
    if not 0 < sign * (k.level - origin.near) < sign * (origin.target - origin.near):
        return replace(shift, reason="k-location")
    if any(a.tradeable and a.order <= q.order and a.source_ms >= k.center.end_ms
           and (a.bid - k.level) * sign >= 0 for a in quotes):
        return replace(shift, reason="k-spent")
    return shift


def advance(shift: Shift, bars: tuple[Bar, ...]) -> Shift:
    """Consume exactly one new M5 publication. Terminal choices cannot reopen."""
    if shift.reason or shift.gap:
        return shift
    b = bars[-1]
    if b.frame != "M5" or b.symbol != shift.origin.j.symbol:
        raise InputError("invalid-mayne-child")
    if b.start_ms < shift.start_ms:
        return shift
    if (shift.last is None and b.start_ms != shift.start_ms
            or shift.last and (len(bars) < 2 or bars[-2] != shift.last
                               or not _adjacent(shift.last, b))):
        return replace(shift, reason="child-discontinuity")
    item = replace(shift, last=b)
    side, sign = item.origin.side, item.origin.sign
    extreme = b.low if sign == 1 else b.high
    if item.m:
        item = replace(item, n=b)
        if (extreme - item.y) * sign <= 0:
            return replace(item, reason="n-lost-y")
        interval = gap(bars, side)
        return replace(item, gap=interval, reason="" if interval else "no-gap")

    through = (b.close - item.k) * sign > 0
    if b.start_ms == item.start_ms:
        return replace(item, y=extreme, reason="visit-break" if through else "")
    if not through:
        y = min(item.y, extreme) if sign == 1 else max(item.y, extreme)
        expired = b.start_ms >= item.start_ms + 6 * WIDTHS["M5"]
        return replace(item, y=y, reason="break-expired" if expired else "")

    item = replace(item, m=b, power=strength(bars, side))
    if (b.open - item.k) * sign > 0:
        return replace(item, reason="break-open")
    if (extreme - item.y) * sign <= 0:
        return replace(item, reason="m-lost-y")
    return replace(item, reason=item.power.reason)
