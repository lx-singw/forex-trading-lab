"""S23. A fresh H1 break, nested M10 base and one slowing approach."""

from dataclasses import dataclass, field, replace

from .bars import Bar, Publication
from .cutoffs import bar_deadline, due
from .events import InputError, Quote
from .grids import WIDTHS
from .intents import Signal
from .jea_a import Panel
from .jea_zones import Parent, Zone, first_touch, intact, zone
from .pivots import trend


_M10 = WIDTHS["M10"]


def _parent(bars):
    """Apply the S11 structure rule on H1, freezing strictly before d."""
    area = zone(tuple(bars[-4:]))
    if not area:
        return None
    d = bars[-2]
    context = trend(bars[:-2], "JEA", before_ms=d.start_ms)
    buy = area.side == "buy"
    if context.direction != ("up" if buy else "down"):
        return None
    parent = Parent(area, context.points)
    if parent.p.kind != ("low" if buy else "high"):
        return None
    sign = 1 if buy else -1
    k = parent.k.level
    if (k - area.near) * sign <= 0 or (d.close - k) * sign <= 0:
        return None
    after = parent.k.window[-1].slot
    if any(b.slot > after and (b.close - k) * sign > 0 for b in bars[:-2]):
        return None
    return parent


def _target(area, catalog, mark, quotes):
    sign = 1 if area.side == "buy" else -1
    choices = (z for z in catalog if z.side != area.side and (z.near - mark.bid) * sign > 0
               and (z.near - area.near) * sign > 0 and first_touch(z, quotes) is None)
    return min(choices, key=lambda z: (sign * z.near, -z.end_ms, z.key), default=None)


def nested_reason(area: Zone, nested: Zone | None):
    if not nested or area.side != nested.side:
        return "no-nested-zone"
    d = area.bars[-2]
    starts = tuple(d.start_ms + i * _M10 for i in (-2, -1, 0, 1))
    if (tuple(b.start_ms for b in nested.bars) != starts
            or any(b.frame != "M10" or b.end_ms != b.start_ms + _M10 for b in nested.bars)):
        return "wrong-nesting-hour"
    low, high = sorted((area.near, area.far))
    if not (low <= nested.near <= high and low <= nested.far <= high):
        return "outside-parent"
    return ""


@dataclass(frozen=True, slots=True)
class Shelf:
    bars: tuple[Bar, ...]
    e: int
    f: int
    j: int
    k: int
    touches: int
    movement: int
    total_range: int
    spreads: tuple[int, ...]

    @property
    def w(self):
        return abs(self.j - self.k)

    @property
    def duration_ms(self):
        return self.bars[-1].end_ms - self.bars[0].start_ms

    def rejection(self):
        if self.e <= 0:
            return "no-progress"
        if self.f < 0 or 2 * self.f > self.e:
            return "no-slowdown"
        if not self.w or 2 * self.w > self.e:
            return "shelf-width"
        return "isolated-extreme" if self.touches < 2 else ""


def measure(bars: tuple[Bar, ...], side: str, quotes) -> Shelf:
    """Use the seven fixed predecessors. Preserve descriptive movement separately."""
    if (side not in ("buy", "sell") or len(bars) != 7
            or any(b.frame != "M10" for b in bars)
            or any(b.end_ms != c.start_ms or b.slot + 1 != c.slot
                   for b, c in zip(bars, bars[1:]))):
        raise InputError("invalid-shelf-history")
    closes = [b.close for b in bars]
    high = max(b.high for b in bars[-3:])
    low = min(b.low for b in bars[-3:])
    if side == "sell":
        a, j, k = 1, high, low
        touches = sum(j - b.high <= 2 for b in bars[-3:])
    else:
        a, j, k = -1, low, high
        touches = sum(b.low - j <= 2 for b in bars[-3:])
    spreads = tuple(q.ask - q.bid for q in quotes
                    if bars[0].start_ms <= q.source_ms < bars[-1].end_ms)
    return Shelf(bars, a * (closes[3] - closes[0]), a * (closes[6] - closes[3]),
                 j, k, touches, sum(abs(x - y) for x, y in zip(closes, closes[1:])),
                 sum(b.high - b.low for b in bars), spreads)


@dataclass(frozen=True, slots=True)
class Path:
    number: int
    parent: Parent
    nested: Zone | None
    target: Zone | None
    deadline_ms: int
    contact: Quote | None = None
    t: Bar | None = None
    shelf: Shelf | None = None
    c: Bar | None = None
    reason: str = ""

    @property
    def key(self):
        return self.parent.zone.key

    @property
    def sign(self):
        return 1 if self.parent.zone.side == "buy" else -1

    @property
    def terminal(self):
        return bool(self.reason or self.c)

    @property
    def extreme(self):
        return self.t.low if self.sign == 1 else self.t.high

    @property
    def anchor(self):
        if self.t:
            return min(self.extreme, self.nested.far) if self.sign == 1 else max(
                self.extreme, self.nested.far)
        return None

    def retire(self, reason):
        return replace(self, reason=reason)

    def proposal(self):
        if not self.c or self.reason:
            return None
        z = self.parent.zone
        end = bar_deadline("JEA-C", self.c, parent_end_ms=z.end_ms)
        return Signal(self.number, z.side, self.anchor, self.target.near, min(end, self.deadline_ms),
                      parent_ms=z.bars[-1].published_ms, watch_ms=self.c.end_ms, frame="M10")


def _contact(item, q):
    start = q.source_ms // _M10 * _M10
    if q.source_bounds[0] < start or q.source_bounds[1] >= start + _M10:
        raise InputError("ambiguous-slow-contact")
    area = item.parent.zone
    item = replace(item, contact=q)
    if not area.bars[-1].known_before(start):
        return item.retire("contact-before-monitoring")
    if (q.bid - area.far) * item.sign < 0:
        return item.retire("jump-through-parent")
    return item


def _sweep(item, bars, quotes):
    t = bars[-1]
    if len(bars) < 8 or bars[-8].start_ms + 7 * _M10 != t.start_ms:
        return item.retire("shelf-discontinuity")
    z = item.parent.zone
    shelf = measure(tuple(bars[-8:-1]), z.side, quotes)
    item = replace(item, t=t, shelf=shelf)
    sign = item.sign
    if shelf.rejection():
        return item.retire(shelf.rejection())
    if (shelf.j - z.near) * sign <= 0:
        return item.retire("shelf-inside")
    nested = next((q for q in quotes if t.start_ms <= q.source_ms < t.end_ms
                   and (q.bid - item.nested.near) * sign <= 0), None)
    if not nested:
        return item.retire("parent-only")
    if (nested.bid - item.nested.far) * sign < 0:
        return item.retire("jump-through-nested")
    if (item.extreme - shelf.j) * sign >= 0:
        return item.retire("no-sweep")
    other = t.high if sign == 1 else t.low
    if (other - shelf.k) * sign > 0:
        return item.retire("both-edges")
    if not 0 < (t.close - shelf.j) * sign < shelf.w:
        return item.retire("no-reclaim")
    return item


def _advance(item, bars, quotes):
    b = bars[-1]
    if not item.contact or b.end_ms <= item.contact.source_ms:
        return item
    if not item.t:
        if b.start_ms > item.contact.source_ms:
            return item.retire("missing-contact-bar")
        return _sweep(item, bars, quotes)
    sign, shelf = item.sign, item.shelf
    elapsed = b.slot - item.t.slot
    if b.start_ms != item.t.start_ms + elapsed * _M10 or not 1 <= elapsed <= 3:
        return item.retire("turn-discontinuity")
    adverse = b.low if sign == 1 else b.high
    if (adverse - item.extreme) * sign < 0:
        return item.retire("extended-sweep")
    if (b.close - shelf.j) * sign <= 0:
        return item.retire("lost-shelf")
    if (b.close - shelf.k) * sign <= 0:
        return item.retire("turn-expired") if elapsed == 3 else item
    item = replace(item, c=b)
    if (b.close - b.open) * sign < shelf.w:
        return item.retire("weak-reversal")
    return item


@dataclass(slots=True)
class Register:
    panel: Panel
    hours: list[Bar] = field(default_factory=list)
    fours: list[Bar] = field(default_factory=list)
    tens: list[Bar] = field(default_factory=list)
    quotes: list[Quote] = field(default_factory=list)
    catalog: list[Zone] = field(default_factory=list)
    active: dict[int, Path] = field(default_factory=dict)
    count: int = 0

    def _record(self, item, events):
        events.append(item)
        if item.terminal:
            self.active.pop(item.number, None)
        else:
            self.active[item.number] = item

    def _lost_direction(self, parent, first):
        # A later candle in a delayed batch cannot reverse a previous veto.
        return any(not intact(parent, tuple(self.hours[:n]))
                   for n in range(first, len(self.hours) + 1))

    def _select(self, parent, index, event):
        area = parent.zone
        close = next((d.end_ms for d, n in zip(self.panel.sessions, self.panel.sessions[1:])
                      if area.end_ms <= d.end_ms < n.start_ms), self.panel.partition.end_ms)
        deadline = min(area.end_ms + 8 * WIDTHS["H1"], close, self.panel.partition.last_entry_ms)
        start = area.bars[-2].start_ms
        group = tuple(b for b in self.tens[-120:]
                      if start - 2 * _M10 <= b.start_ms < start + 2 * _M10)
        nested = zone(group)
        target = _target(area, self.catalog, self.quotes[-1], self.quotes)
        self.count += 1
        item = Path(10000 + self.count, parent, nested, target, deadline)
        if due(event, deadline):
            return item.retire("deadline")
        if index - 4 < len(self.hours) - 120:
            return item.retire("outside-window")
        if first_touch(area, self.quotes):
            return item.retire("spent-parent")
        if self._lost_direction(parent, index):
            return item.retire("lost-direction")
        if not target:
            return item.retire("no-target")
        reason = nested_reason(area, nested)
        if reason:
            return item.retire(reason)
        if first_touch(nested, self.quotes):
            return item.retire("spent-nested")
        return item

    def observe(self, pub: Publication) -> tuple[Path, ...]:
        event, events = pub.step.event, []
        q = event if type(event) is Quote and event.tradeable else None
        if q:
            self.quotes.append(q)
        candidates = []
        previous = len(self.hours)
        for b in pub.bars:
            if b.frame == "H4":
                self.fours.append(b)
                found = zone(tuple(self.fours[-4:]))
                if found:
                    self.catalog.append(found)
                self.catalog = [z for z in self.catalog if z.bars[0].slot >= self.fours[-120:][0].slot]
            elif b.frame == "H1":
                self.hours.append(b)
                if len(self.hours) >= 4 and self.hours[-4].start_ms >= self.panel.funded_ms:
                    found = _parent(self.hours)
                    if found:
                        candidates.append((found, len(self.hours)))
        # Use only nested M10 zones already known before this publication.
        new = tuple(self._select(p, i, event)
                    for p, i in sorted(candidates, key=lambda x: x[0].zone.key))
        for item in tuple(self.active.values()):
            if due(event, item.deadline_ms):
                self._record(item.retire("deadline"), events)
            elif q and (q.bid - item.target.near) * item.sign >= 0:
                self._record(item.retire("target-spent"), events)
            elif self._lost_direction(item.parent, previous + 1):
                self._record(item.retire("lost-direction"), events)
            elif any(not p.reason for p in new):
                self._record(item.retire("superseded"), events)
            elif q and not item.contact and (q.bid - item.parent.zone.near) * item.sign <= 0:
                self._record(_contact(item, q), events)
        for item in new:
            self._record(item, events)
        for b in pub.bars:
            if b.frame == "M10":
                self.tens.append(b)
                for item in tuple(self.active.values()):
                    child = _advance(item, self.tens, self.quotes)
                    if child is not item:
                        self._record(child, events)
        if due(event, self.panel.funded_ms):
            for series, count in ((self.fours, 4), (self.hours, 201), (self.tens, 120)):
                if len(series) < count or series[count - 1].end_ms > self.panel.funded_ms:
                    raise InputError("insufficient-slow-history")
        return tuple(events)

    def veto(self, pending, pub, ready_ms):
        """Run after observing this publication, only while the slot awaits entry."""
        q = pub.step.event
        if due(q, pending.proposal().expires_ms):
            return False, False
        stale = (type(q) is Quote and q.tradeable and q.ready_after(ready_ms)
                 and (q.bid - pending.shelf.k) * pending.sign <= 0)
        previous = len(self.hours) - sum(b.frame == "H1" for b in pub.bars)
        invalid = self._lost_direction(pending.parent, previous + 1)
        return stale, invalid

    def require_complete(self):
        if self.active:
            raise InputError("incomplete-slow-monitor")
