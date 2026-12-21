"""ComLucro gap inventory and mutually exclusive A/B chart decisions at c."""

from dataclasses import dataclass, replace
from fractions import Fraction

from .bars import Bar
from .events import EventKey, InputError, Quote
from .grids import WIDTHS


@dataclass(frozen=True, slots=True)
class Gap:
    bars: tuple[Bar, Bar, Bar]
    side: str
    low: int
    high: int

    @property
    def end_ms(self):
        return self.bars[-1].end_ms


def _check(bars, side):
    if side not in ("buy", "sell"):
        raise InputError("invalid-side")
    previous = None
    for bar in bars:
        if (type(bar) is not Bar or bar.frame not in WIDTHS
                or bar.end_ms - bar.start_ms != WIDTHS[bar.frame]
                or bar.start_ms % WIDTHS[bar.frame]):
            raise InputError("invalid-cl-bar")
        if previous:
            if (bar.symbol, bar.frame, bar.definition_digest) != (
                    previous.symbol, previous.frame, previous.definition_digest):
                raise InputError("mixed-cl-history")
            if (bar.slot <= previous.slot or bar.start_ms < previous.end_ms
                    or bar.order < previous.order or bar.published_ms < previous.published_ms):
                raise InputError("unordered-cl-history")
        previous = bar


def _adjacent(left, right):
    return left.slot + 1 == right.slot and left.end_ms == right.start_ms


def gaps(bars: tuple[Bar, ...], side: str) -> tuple[Gap, ...]:
    """All directional triples in time order, including subsequently spent ones."""
    _check(bars, side)
    result = []
    for x, y, z in zip(bars, bars[1:], bars[2:]):
        if not _adjacent(x, y) or not _adjacent(y, z):
            continue
        if side == "buy" and y.close > y.open and z.low > x.high:
            result.append(Gap((x, y, z), side, x.high, z.low))
        if side == "sell" and y.close < y.open and z.high < x.low:
            result.append(Gap((x, y, z), side, z.high, x.low))
    return tuple(result)


def spent(gap: Gap, bars: tuple[Bar, ...]) -> bool:
    """The third candle defines an edge. Test overlaps only after its end."""
    return any(b.start_ms >= gap.end_ms and b.low <= gap.high and b.high >= gap.low
               for b in bars)


@dataclass(frozen=True, slots=True)
class Leg:
    bars: tuple[Bar, ...]  # U's bar through c
    side: str
    u: int
    v: int
    u_key: EventKey
    v_key: EventKey | None
    gaps: tuple[Gap, ...]
    block: Bar | None = None
    band: tuple[Fraction, Fraction] | None = None
    raw: Fraction | None = None
    rounded: int | None = None
    failures: tuple[str, ...] = ()

    @property
    def branch(self):
        return "CL-A" if self.gaps else "CL-B"

    @property
    def reason(self):
        return self.failures[0] if self.failures else ""

    @property
    def limit(self):
        return None if self.failures else self.rounded

    @property
    def length(self):
        return len(self.bars)

    @property
    def short_leg(self):
        return self.length < 3

    @property
    def watch_ms(self):
        return self.bars[-1].end_ms


def _path(bars, quotes):
    """Recover repeated extreme observations that cannot be ordered from OHLC."""
    by_start = {b.start_ms: [] for b in bars}
    start, end = bars[0].start_ms, bars[-1].end_ms
    width = WIDTHS["M15"]
    previous = None
    for q in quotes:
        if q.source_bounds[1] < start or not q.tradeable:
            continue
        if q.source_bounds[0] >= end:
            break
        lo, hi = q.source_bounds
        if lo // width != hi // width or q.symbol != bars[0].symbol:
            raise InputError("ambiguous-leg-quote")
        if previous and (q.seq <= previous.seq or q.order <= previous.order
                         or lo < previous.source_bounds[1]):
            raise InputError("unordered-leg")
        by_start[q.source_ms // width * width].append(q)
        previous = q

    for b in bars:
        group = by_start[b.start_ms]
        if not group or b.count and len(group) != b.count:
            raise InputError("incomplete-leg")
        high = max(group, key=lambda q: q.bid)
        low = min(group, key=lambda q: q.bid)
        for quote, level, key in ((group[0], b.open, b.first_key), (high, b.high, b.high_key),
                                  (low, b.low, b.low_key), (group[-1], b.close, b.last_key)):
            if quote.bid != level or key is not None and quote.key != key:
                raise InputError("unreconciled-leg")
    return tuple(q for group in by_start.values() for q in group)


def _block(leg):
    gap = leg.gaps[-1]
    failures = ["spent-gap"] if spent(gap, leg.bars) else []
    sign = 1 if leg.side == "buy" else -1
    _, middle, third = gap.bars
    block = next((b for b in reversed(leg.bars) if b.end_ms <= middle.start_ms
                  and sign * (b.close - b.open) < 0), None)
    if block is None:
        return replace(leg, failures=(*failures, "no-block"))

    edge = block.high if sign == 1 else block.low
    boundary = gap.low if sign == 1 else gap.high
    if (edge - boundary) * sign > 0:
        failures.append("block-overlap")
    if (middle.close - edge) * sign <= 0:
        failures.append("no-departure")
    # The third bar is already subject to this check. A jump beyond the
    # entire block also exhausts it, even without an overlapping range.
    if any(b.start_ms >= third.start_ms and (b.low <= edge if sign == 1 else b.high >= edge)
           for b in leg.bars):
        failures.append("spent-block")
    return replace(leg, block=block, raw=Fraction(edge), rounded=edge, failures=tuple(failures))


def _retracement(leg, after_v):
    if leg.v == leg.u:
        return replace(leg, failures=("zero-distance",))
    if leg.v_key is None:
        return replace(leg, failures=("v-before-u",))
    step = Fraction(leg.u - leg.v, 1000)
    raw = leg.v + 702 * step
    shallow, deep = leg.v + 618 * step, leg.v + 786 * step
    band = min(shallow, deep), max(shallow, deep)
    sign = 1 if leg.side == "buy" else -1
    rounded = sign * ((sign * raw) // 1)
    failures = []
    if not band[0] <= rounded <= band[1]:
        failures.append("outside-band")
    if (rounded - leg.u) * sign <= 0:
        failures.append("at-origin")
    if any((q.bid - rounded) * sign <= 0 for q in after_v):
        failures.append("spent-entry")
    return replace(leg, raw=raw, band=band, rounded=rounded, failures=tuple(failures))


def classify(bars: tuple[Bar, ...], quotes: tuple[Quote, ...], side: str) -> Leg:
    """Freeze the branch before an order, spread, funding or capacity check."""
    _check(bars, side)
    if (not bars or bars[0].frame != "M15" or len(bars) > 9
            or any(not _adjacent(x, y) for x, y in zip(bars, bars[1:]))):
        raise InputError("invalid-cl-leg")
    path = _path(bars, quotes)
    buy = side == "buy"
    # S06 stores the first observation on a tie. U needs the last one.
    u = (min if buy else max)(reversed(path), key=lambda q: q.bid)
    move = tuple(b for b in bars if b.end_ms > u.source_ms)
    v = max(b.high for b in move) if buy else min(b.low for b in move)
    first = next((i for i, q in enumerate(path) if q.order > u.order and q.bid == v), None)
    leg = Leg(move, side, u.bid, v, u.key, path[first].key if first is not None else None,
              gaps(move, side))
    if leg.gaps:
        return _block(leg)
    return _retracement(leg, path[first + 1:] if first is not None else ())
