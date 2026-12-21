"""S16. One frozen H4 recovery and the optional pre-existing M15 block."""

from dataclasses import dataclass, replace

from .bars import Bar
from .events import InputError, Quote
from .evidence import digest
from .grids import WIDTHS, build_grids
from .jea_a import Panel
from .pivots import PivotCheck, first_visit, pivot_checks


_STEP = WIDTHS["M15"]


@dataclass(frozen=True, slots=True)
class Block:
    z: int | None
    reason: str = ""
    p: Bar | None = None
    q: Bar | None = None
    n: Bar | None = None
    touch: Quote | None = None


@dataclass(frozen=True, slots=True)
class Parent:
    o: Bar
    side: str | None
    e: int | None
    y: int | None
    t: int | None
    start_ms: int
    deadline_ms: int
    block: Block | None = None
    reason: str = ""
    low: PivotCheck | None = None
    high: PivotCheck | None = None
    last: Quote | None = None
    invalidator: Quote | None = None

    @property
    def sign(self):
        return 1 if self.side == "buy" else -1 if self.side == "sell" else 0

    @property
    def number(self):
        # A two-sided excursion cannot create two competing origins.
        return self.o.slot + 1

    @property
    def key(self):
        pivots = tuple((p.center.start_ms, p.center.first_key) if p else None
                       for p in (self.low, self.high))
        return digest(("P23-G0.1/IE", self.o.symbol, self.o.definition_digest,
                       self.o.start_ms, self.o.end_ms, self.side, pivots))


def _children(o, quarters):
    """Call only after the entire S06 batch, including O's sixteenth child."""
    group = tuple(b for b in quarters if o.start_ms <= b.start_ms < o.end_ms)
    if (o.quarter_count != 16 or len(group) != 16
            or any(b.frame != "M15" or b.symbol != o.symbol
                   or b.definition_digest != o.definition_digest
                   or b.start_ms != o.start_ms + i * _STEP or b.end_ms != b.start_ms + _STEP
                   or b.slot != group[0].slot + i or b.order > o.order
                   or b.published_ms > o.published_ms for i, b in enumerate(group))):
        raise InputError("incomplete-ie-children")
    first, last = group[0], group[-1]
    high, low = max(group, key=lambda b: b.high), min(group, key=lambda b: b.low)
    if ((first.open, high.high, low.low, last.close, sum(b.count for b in group)) !=
            (o.open, o.high, o.low, o.close, o.count)
            or (first.first_key, high.high_key, low.low_key, last.last_key) !=
            (o.first_key, o.high_key, o.low_key, o.last_key)
            or (last.order, last.earliest_ms, last.published_ms, last.proof_key) !=
            (o.order, o.earliest_ms, o.published_ms, o.proof_key)):
        raise InputError("unreconciled-ie-children")
    return group


def _references(panel, history, quotes):
    """Only declared omitted H4 buckets can separate eligible neighbors."""
    o = history[-1]
    grid, closures = build_grids(panel.sessions, ("H4",), panel.known_ms, ())
    slots = tuple(b for b in grid if not b.exclusion
                  and history[0].start_ms <= b.start_ms <= o.start_ms)
    if (len(history) != len(slots)
            or any(b.frame != "H4" or b.symbol != o.symbol or b.quarter_count != 16
                   or b.definition_digest != o.definition_digest
                   or (b.start_ms, b.end_ms) != (s.start_ms, s.end_ms)
                   for b, s in zip(history, slots))):
        raise InputError("incomplete-ie-history")
    gaps = tuple((a.end_ms, b.start_ms) for a, b in zip(slots, slots[1:])
                 if a.end_ms < b.start_ms)
    prior = history[:-1]
    points = pivot_checks(prior, "IE", before_ms=o.start_ms, scheduled_breaks=gaps)
    # The scheduled lookback cannot expand when the newest proof is delayed.
    oldest = prior[-40].start_ms if len(prior) >= 40 else history[0].start_ms
    last = next((q for q in reversed(quotes) if q.receipt_bounds[1] < o.start_ms), None)
    if not last:
        return None, None, None, closures
    low = high = None
    for p in points:
        if not p.kind or p.center.start_ms < oldest or first_visit(p, quotes, before_ms=o.start_ms):
            continue
        if p.kind == "low" and p.level < last.bid and (not low or p.level >= low.level):
            low = p
        if p.kind == "high" and p.level > last.bid and (not high or p.level <= high.level):
            high = p
    return last, low, high, closures


def _block(item, children, quotes):
    sign = item.sign
    levels = [b.low if sign == 1 else b.high for b in children]
    if levels.count(item.y) != 1:
        return Block(None, "tied-y")
    i = levels.index(item.y)
    if i in (0, 15):
        return Block(None, "edge-y", q=children[i])
    p, q, n = children[i-1:i+2]
    block = Block(levels[i-1], p=p, q=q, n=n)
    if (block.z - item.e) * sign > 0:
        return replace(block, reason="z-outside")
    if (levels[i+1] - block.z) * sign <= 0:
        return replace(block, reason="no-separation")
    for quote in quotes:
        if quote.source_ms >= n.end_ms and (quote.bid - block.z) * sign <= 0:
            return replace(block, reason="block-spent", touch=quote)
    return block


def _first_start(o, quotes):
    def ceil(t):
        return t + (-t) % _STEP

    start = ceil(o.published_ms)
    if ceil(o.earliest_ms) != start:
        raise InputError("ambiguous-ie-start")
    # A same-time quote already delivered before the proof spends this bucket.
    if quotes and quotes[-1].source_ms >= start:
        start += _STEP
    return start


def recover(panel: Panel, history: tuple[Bar, ...], quarters: tuple[Bar, ...],
            quotes: tuple[Quote, ...]) -> Parent:
    """Inspect O on publication using the complete admitted H4, M15 and bid prefixes."""
    if not history or history[-1].symbol != "EURUSD":
        raise InputError("missing-ie-origin")
    o = history[-1]
    children = _children(o, quarters)
    tape = tuple(q for q in quotes if q.tradeable and q.order <= o.order)
    last, low, high, closures = _references(panel, history, tape)
    start = _first_start(o, tape)
    end = o.end_ms + 24 * _STEP
    item = Parent(o, None, None, None, None, start, end, low=low, high=high, last=last)
    if not last or not low or not high:
        return replace(item, reason="no-bid" if not last else "no-low" if not low else "no-high")
    a, b = low.level, high.level
    # A late pre-O quote may disqualify the frozen pair but never supply a new one.
    for q in tape:
        if (q.source_ms < o.start_ms <= q.receipt_bounds[1]
                and not a < q.bid < b):
            return replace(item, reason="late-visit", invalidator=q)
    if not a < o.open < b:
        return replace(item, reason="open-outside")
    if o.low <= a and o.high >= b:
        return replace(item, reason="both-sides")
    if o.low < a:
        item = replace(item, side="buy", e=a, y=o.low, t=b)
    elif o.high > b:
        item = replace(item, side="sell", e=b, y=o.high, t=a)
    else:
        return replace(item, reason="no-excursion")
    if not a < o.close < b:
        return replace(item, reason="no-recovery")
    if o.start_ms < panel.funded_ms:
        return replace(item, reason="before-funding")
    if any(o.end_ms <= c.close_ms < end for c in closures):
        return replace(item, reason="scheduled-break")
    if panel.partition.last_entry_ms < end:
        return replace(item, reason="entry-cutoff")
    for q in tape:
        if q.source_ms < o.end_ms or q.receipt_bounds[0] >= end:
            continue
        if (q.bid - item.y) * item.sign <= 0 or (q.bid - item.t) * item.sign >= 0:
            if q.receipt_bounds[1] >= end:
                raise InputError("ambiguous-ie-deadline")
            reason = "lost-y" if (q.bid - item.y) * item.sign <= 0 else "target-spent"
            return replace(item, reason=reason, invalidator=q)
    if start >= end:
        return replace(item, reason="late-parent")
    return replace(item, block=_block(item, children, tape))
