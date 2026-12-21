"""P23-S15. A fixed New York J/K map and independent ICT-B retracements."""

from dataclasses import dataclass, replace
from fractions import Fraction

from .bars import Bar
from .civil import ict_windows
from .events import InputError, Quote, integer
from .grids import WIDTHS
from .ict_plan import Plan, _consecutive
from .pivots import PivotCheck, pivot_checks


@dataclass(frozen=True, slots=True)
class Morning:
    plan: Plan
    origin: PivotCheck | None = None
    cross: PivotCheck | None = None
    last: Quote | None = None
    reason: str = ""

    @property
    def j(self):
        return self.origin.level if self.origin else None

    @property
    def k(self):
        return self.cross.level if self.cross else None


@dataclass(frozen=True, slots=True)
class Strength:
    history: tuple[Bar, ...]
    median: Fraction
    body: int
    reason: str


@dataclass(frozen=True, slots=True)
class Price:
    raw: Fraction
    rounded: int
    band: tuple[Fraction, Fraction] | None
    reason: str = ""
    spent: Quote | None = None

    @property
    def limit(self):
        return None if self.reason else self.rounded


@dataclass(frozen=True, slots=True)
class Leg:
    morning: Morning
    m: Bar
    u_bar: Bar
    u: int
    v: int
    v_quote: Quote
    strength: Strength
    reason: str
    ote: Price
    midpoint: Price


def _sign(side):
    if side not in ("buy", "sell"):
        raise InputError("invalid-side")
    return 1 if side == "buy" else -1


def _path(quotes, start, end):
    """Select by source time, preserving distinct deliveries at the same stamp."""
    prior = None
    for q in quotes:
        if type(q) is not Quote or q.symbol != "EURUSD":
            raise InputError("invalid-ict-quotes")
        lo, hi = q.source_bounds
        if hi < start or not q.tradeable:
            continue
        if lo >= end:
            break
        if lo < start or hi >= end or lo // WIDTHS["M5"] != hi // WIDTHS["M5"]:
            raise InputError("ambiguous-ict-boundary")
        if prior and (q.order <= prior.order or lo < prior.source_bounds[1]):
            raise InputError("unordered-ict-path")
        prior = q
        yield q


def _integrity(morning, quotes):
    """Pre-open bids in bars still awaiting finality can invalidate either level."""
    end = ict_windows(morning.plan.day)["pivots"].end_ms
    sign = _sign(morning.plan.side)
    last = None
    for q in _path(quotes, morning.origin.center.end_ms, end):
        last = q
        if (q.bid - morning.j) * sign < 0:
            return replace(morning, last=q, reason="broken-j")
        if q.source_ms >= morning.cross.center.end_ms and (q.bid - morning.k) * sign > 0:
            return replace(morning, last=q, reason="broken-k")
    if last is None:
        raise InputError("missing-pre-open-tape")
    inside = morning.j * sign < last.bid * sign < morning.k * sign
    return replace(morning, last=last, reason="" if inside else "outside-map")


def freeze(plan: Plan, bars: tuple[Bar, ...], quotes: tuple[Quote, ...]) -> Morning:
    """Freeze only pre-08:30 published pivots. Never replace an unmatched latest J."""
    if plan.reason:
        return Morning(plan, reason=plan.reason)
    sign = _sign(plan.side)
    window = ict_windows(plan.day)["pivots"]
    marks = pivot_checks(bars, "ICT", start_ms=window.start_ms, before_ms=window.end_ms)
    kind, opposite = ("low", "high") if sign == 1 else ("high", "low")
    j = next((p for p in reversed(marks) if p.kind == kind), None)
    if not j:
        return Morning(plan, reason="missing-j")
    k = next((p for p in reversed(marks) if p.kind == opposite and p.center.slot > j.center.slot
              and (p.level - j.level) * sign > 0), None)
    if not k:
        return Morning(plan, j, reason="missing-k")
    if (plan.target - k.level) * sign <= 0:
        return Morning(plan, j, k, reason="k-outside-target")
    return _integrity(Morning(plan, j, k), quotes)


def strength(bars: tuple[Bar, ...], side: str) -> Strength:
    """Evaluate the ten fixed predecessors only once the crossing bar is final."""
    sign = _sign(side)
    group = tuple(bars[-11:])
    if len(group) != 11 or not _consecutive(group):
        raise InputError("incomplete-ict-strength")
    prior, m = group[:-1], group[-1]
    bodies = sorted(abs(b.close - b.open) for b in prior)
    median = Fraction(bodies[4] + bodies[5], 2)
    body = (m.close - m.open) * sign
    width = m.high - m.low
    away = m.high - m.close if sign == 1 else m.close - m.low
    reason = ""
    if not median:
        reason = "zero-median"
    elif width <= 0:
        reason = "zero-range"
    elif body < 2 * median:
        reason = "weak-body"
    elif 4 * away > width:
        reason = "weak-close"
    return Strength(prior, median, body, reason)


def retracement(u: int, v: int, side: str, *, midpoint=False) -> Price:
    """Round from V toward U once. The midpoint has no OTE band."""
    integer(u, minimum=1)
    integer(v, minimum=1)
    sign = _sign(side)
    if (v - u) * sign <= 0 or type(midpoint) is not bool:
        raise InputError("invalid-ict-leg")
    raw = Fraction(u + v, 2) if midpoint else Fraction(380 * v + 620 * u, 1000)
    rounded = sign * ((sign * raw) // 1)
    band = None
    if not midpoint:
        deep = Fraction(210 * v + 790 * u, 1000)
        band = min(raw, deep), max(raw, deep)
    reason = ""
    if not u * sign < rounded * sign < v * sign:
        reason = "at-anchor"
    elif band and not band[0] <= rounded <= band[1]:
        reason = "outside-band"
    return Price(raw, rounded, band, reason)


def _extreme(m, quotes, sign):
    path = tuple(_path(quotes, m.start_ms, m.end_ms))
    if not path or m.count and m.count != len(path):
        raise InputError("incomplete-ict-break")
    high = max(path, key=lambda q: q.bid)
    low = min(path, key=lambda q: q.bid)
    for q, level, key in ((path[0], m.open, m.first_key), (high, m.high, m.high_key),
                          (low, m.low, m.low_key), (path[-1], m.close, m.last_key)):
        if q.bid != level or key is not None and key != q.key:
            raise InputError("unreconciled-ict-break")
    # max and min preserve the first quote on ties. A later V never resets the watch.
    first = high if sign == 1 else low
    return first, tuple(q for q in path if q.order > first.order)


def _price(u, v, side, midpoint, common, after_v):
    price = retracement(u, v, side, midpoint=midpoint)
    if common:
        return replace(price, reason=common)
    if not price.reason:
        for q in after_v:
            if (q.bid - price.rounded) * _sign(side) <= 0:
                return replace(price, reason="spent-entry", spent=q)
    return price


def evaluate(morning: Morning, bars: tuple[Bar, ...], quotes: tuple[Quote, ...]) -> Leg | None:
    """Use a prefix ending at M. A first crossing close consumes both chart tests."""
    if morning.reason or not bars:
        return None
    m = bars[-1]
    plan = morning.plan
    sign = _sign(plan.side)
    span = ict_windows(plan.day)["raids"]
    if (m.start_ms < span.start_ms or m.end_ms > span.end_ms
            or (m.close - morning.k) * sign <= 0):
        return None
    move = tuple(b for b in bars if b.start_ms >= morning.origin.center.start_ms)
    if not move or move[0] != morning.origin.center or not _consecutive(move):
        raise InputError("incomplete-ict-move")
    if any(b.start_ms >= span.start_ms and (b.close - morning.k) * sign > 0 for b in move[:-1]):
        return None
    proof = strength(bars, plan.side)
    anchor = min(move[:-1], key=lambda b: b.low) if sign == 1 else max(move[:-1], key=lambda b: b.high)
    u = anchor.low if sign == 1 else anchor.high
    first, later = _extreme(m, quotes, sign)
    v = first.bid
    unsafe = m.low <= u if sign == 1 else m.high >= u
    reason = _integrity(morning, quotes).reason
    if not reason:
        if (m.open - morning.k) * sign > 0:
            reason = "opened-through"
        elif proof.reason:
            reason = proof.reason
        elif unsafe:
            reason = "lost-u"
        elif not u * sign < morning.k * sign < v * sign < plan.target * sign:
            reason = "outside-leg"
    return Leg(morning, m, anchor, u, v, first, proof, reason,
               _price(u, v, plan.side, False, reason, later),
               _price(u, v, plan.side, True, reason, later))
