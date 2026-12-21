"""JEA-A bid geometry over admitted S06 publication and quote prefixes."""

from dataclasses import dataclass

from .bars import Bar
from .events import InputError, Quote, integer
from .evidence import digest
from .pivots import PivotCheck, trend


Quotes = tuple[Quote, ...] | list[Quote]


@dataclass(frozen=True, slots=True)
class Zone:
    bars: tuple[Bar, ...]
    side: str
    near: int
    far: int

    @property
    def end_ms(self) -> int:
        return self.bars[-1].end_ms

    @property
    def key(self) -> str:
        # Bar evidence binds the definition, instrument, slots, source keys,
        # proof and input prefix. Later observations cannot rewrite the key.
        return digest(("JEA-zone-v1", self.side, self.bars))


@dataclass(frozen=True, slots=True)
class Parent:
    zone: Zone
    points: tuple[PivotCheck, ...]

    @property
    def k(self) -> PivotCheck:
        return self.points[-2]

    @property
    def p(self) -> PivotCheck:
        return self.points[-1]


def zone(bars: tuple[Bar, ...]) -> Zone | None:
    """Catalogue the latest complete formation, independently of structure."""
    if len(bars) < 4:
        return None
    group = tuple(bars[-4:])
    for left, right in zip(group, group[1:]):
        if (left.symbol, left.frame, left.definition_digest) != (
                right.symbol, right.frame, right.definition_digest):
            raise InputError("mixed-zone-history")
        if (right.slot != left.slot + 1 or right.start_ms < left.end_ms
                or left.frame != "D1" and right.start_ms != left.end_ms):
            return None
    a, b, departure, separation = group
    if min(a.high, b.high) <= max(a.low, b.low):
        return None
    low = min(a.low, b.low)
    high = max(a.high, b.high)
    if not low <= departure.open <= high:
        return None
    width = high - low
    body = departure.close - departure.open
    if body >= width and departure.close > high and separation.low > high:
        return Zone(group, "buy", high, low)
    if body <= -width and departure.close < low and separation.high < low:
        return Zone(group, "sell", low, high)
    return None


def parent(bars: tuple[Bar, ...]) -> Parent | None:
    """Freeze the last usable alternating quartet strictly before departure.

    Supply the full published H4 prefix. Trimming to 120 at separation would
    lose eligible pivots at departure. Only the S06 snapshot trims that window.
    """
    area = zone(bars)
    if area is None:
        return None
    departure = bars[-2]
    if departure.frame != "H4":
        raise InputError("invalid-parent-frame")
    context = trend(bars[:-2], "JEA", before_ms=departure.start_ms)
    buy = area.side == "buy"
    if context.direction != ("up" if buy else "down"):
        return None
    candidate = Parent(area, context.points)
    if candidate.p.kind != ("low" if buy else "high"):
        return None
    k = candidate.k.level
    sign = 1 if buy else -1
    if (k - area.near) * sign <= 0 or (departure.close - k) * sign <= 0:
        return None
    # A delayed publication can reveal an earlier breaking close. Include
    # every intervening candle after the final confirming neighbor of K.
    after = candidate.k.window[-1].slot
    if any(bar.slot > after and (bar.close - k) * sign > 0 for bar in bars[:-2]):
        return None
    return candidate


def intact(parent: Parent, bars: tuple[Bar, ...]) -> bool:
    """Apply at separation and every subsequent H4 publication until retired."""
    buy = parent.zone.side == "buy"
    context = trend(bars, "JEA", before_ms=bars[-1].published_ms + 1)
    if context.direction != ("up" if buy else "down"):
        return False
    # Either alternating order now suffices. Keep the original P even when
    # a newer swing enters the rolling context.
    sign = 1 if buy else -1
    return not any(bar.slot > parent.p.center.slot and (bar.close - parent.p.level) * sign < 0
                   for bar in bars)


def first_touch(zone: Zone, quotes: Quotes) -> Quote | None:
    """First bid reaching or jumping the edge since e ended, even before proof."""
    previous = 0
    for quote in quotes:
        if quote.symbol != zone.bars[-1].symbol or quote.order <= previous:
            raise InputError("invalid-zone-quote-history")
        previous = quote.order
        if not quote.tradeable or quote.source_bounds[1] < zone.end_ms:
            continue
        if quote.source_bounds[0] < zone.end_ms:
            raise InputError("ambiguous-zone-touch")
        touched = quote.bid <= zone.near if zone.side == "buy" else quote.bid >= zone.near
        if touched:
            return quote
    return None


def destination(parent: Parent, bid: int, catalog: tuple[Zone, ...],
                quotes: Quotes) -> Zone | None:
    """Select once from D1 formations in the currently published 120-bar window.

    The caller maintains the window and supplies all observed quotes. Reward
    and funding tests happen later and cannot influence this choice.
    """
    integer(bid, minimum=1)
    area = parent.zone
    sign = 1 if area.side == "buy" else -1
    choices = []
    for candidate in catalog:
        end = candidate.bars[-1]
        if end.frame != "D1" or end.symbol != area.bars[-1].symbol:
            raise InputError("invalid-target-catalog")
        if (candidate.side != area.side and (candidate.near - bid) * sign > 0
                and (candidate.near - area.near) * sign > 0
                and first_touch(candidate, quotes) is None):
            choices.append(candidate)
    return min(choices, key=lambda z: (sign * z.near, -z.end_ms, z.key), default=None)
