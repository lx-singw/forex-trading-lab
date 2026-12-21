"""Mayne's shared H4 origin, first target confirmation and first return."""

from dataclasses import dataclass, field, replace

from .bars import Bar, Publication
from .cutoffs import due
from .events import InputError, Quote
from .evidence import digest
from .grids import WIDTHS
from .pivots import PivotCheck, pivot_checks


_LIFE = 48 * WIDTHS["H1"]


@dataclass(frozen=True, slots=True)
class Origin:
    side: str
    h: PivotCheck
    j: Bar
    previous: PivotCheck | None
    r: PivotCheck | None
    block: Bar | None
    stage: str = "break"
    t: PivotCheck | None = None
    contact: Quote | None = None
    reason: str = ""

    @property
    def sign(self):
        return 1 if self.side == "buy" else -1

    @property
    def key(self):
        return digest(("P23-G0.1/TM-H4", self.j.symbol, self.side, self.h.center.first_key,
                       self.h.center.start_ms, self.j.first_key, self.j.start_ms,
                       self.block.first_key if self.block else None,
                       self.block.start_ms if self.block else None))

    @property
    def number(self):
        return 2 * self.j.slot + (1 if self.sign == 1 else 2)

    @property
    def near(self):
        return self.block.high if self.sign == 1 else self.block.low

    @property
    def far(self):
        return self.block.low if self.sign == 1 else self.block.high

    @property
    def target(self):
        return self.t.level if self.t else None

    @property
    def published_ms(self):
        return self.t.published_ms if self.t else None

    @property
    def deadline_ms(self):
        return self.published_ms + _LIFE if self.t else None

    def retire(self, reason):
        return replace(self, stage="retire", reason=reason)


def _break(history, side, last_close):
    """Freeze H and R strictly before J. Late closes can veto that selection."""
    j = history[-1]
    sign = 1 if side == "buy" else -1
    kind, opposite = ("high", "low") if sign == 1 else ("low", "high")
    prior = history[:-1]
    points = pivot_checks(prior, "TM", before_ms=j.start_ms)
    h = next((p for p in reversed(points) if p.kind == kind
              and not any(b.start_ms > p.center.start_ms and b.known_before(j.start_ms)
                          and (b.close - p.level) * sign > 0 for b in prior)), None)
    if not h or (j.close - h.level) * sign <= 0:
        return None

    # Only the first crossing close counts, even when it failed a different
    # test. An intervening unpublished close cannot promote an older H.
    if any(b.start_ms > h.center.start_ms and (b.close - h.level) * sign > 0 for b in prior):
        return None
    lows = tuple(p for p in reversed(points) if p.kind == opposite)
    previous = next((p for p in lows if p.center.start_ms < h.center.start_ms), None)
    r = next((p for p in lows if p.center.start_ms > h.center.start_ms), None)
    leg = tuple(b for b in history if r and b.start_ms >= r.center.start_ms)
    block = next((b for b in reversed(leg[:-1]) if (b.close - b.open) * sign < 0), None)
    item = Origin(side, h, j, previous, r, block)
    if (j.open - h.level) * sign > 0:
        return item.retire("open-beyond-h")
    if not r or not previous or (r.level - previous.level) * sign <= 0:
        return item.retire("no-rising-base" if sign == 1 else "no-falling-base")
    if (last_close is not None and r.center.start_ms < last_close
            or any(a.end_ms != b.start_ms for a, b in zip(leg, leg[1:]))):
        return item.retire("closure")
    if any(((b.low if sign == 1 else b.high) - r.level) * sign <= 0 for b in leg[1:]):
        return item.retire("spent-r")
    if not block:
        return item.retire("no-block")
    if (j.close - item.near) * sign <= 0:
        return item.retire("block-not-cleared")
    return item


def _target(item, history, quotes):
    """On the first pivot, freeze its location or retire the whole origin."""
    b = history[-1]
    if b.start_ms != history[-2].end_ms:
        return item.retire("closure")
    if ((b.low if item.sign == 1 else b.high) - item.near) * item.sign <= 0:
        return item.retire("early-return")
    t, = pivot_checks(history[-3:], "TM", before_ms=b.published_ms + 1)
    if t.kind != item.h.kind:
        return item.retire("target-expired") if b.slot >= item.j.slot + 6 else item

    armed = replace(item, stage="arm", t=t)
    if (t.level - item.h.level) * item.sign <= 0:
        return armed.retire("target-not-beyond-h")
    if ((item.far - item.r.level) * item.sign < 0
            or (2 * item.near - item.r.level - t.level) * item.sign >= 0):
        return armed.retire("block-location")
    if any(q.source_ms >= t.center.end_ms and (q.bid - t.level) * item.sign >= 0
           for q in quotes):
        return armed.retire("target-spent")
    return armed


def _price(item, q):
    if item.t and (q.bid - item.target) * item.sign >= 0:
        return item.retire("target-spent")
    if (q.bid - item.near) * item.sign > 0:
        return item
    if not item.t:
        return item.retire("early-return")
    # The first bid can skip the entire zone. Preserve it for failure
    # analysis. Each continuation branch must require an in-zone bid.
    return replace(item, stage="visit", contact=q)


@dataclass(slots=True)
class Map:
    """Consume all S06 publications independently of any account or child."""

    funded_ms: int
    last_entry_ms: int
    _hours: list[Bar] = field(default_factory=list)
    _quotes: list[Quote] = field(default_factory=list)
    _pending: dict[int, Origin] = field(default_factory=dict)
    _last_close: int | None = None

    def _record(self, item, events):
        events.append(item)
        if item.stage in ("arm", "break"):
            self._pending[item.number] = item
        else:
            self._pending.pop(item.number, None)

    def _clock(self, pub, events):
        event = pub.step.event
        if pub.closures:
            self._last_close = pub.closures[-1].close_ms
        for item in tuple(self._pending.values()):
            end, reason = self.last_entry_ms, "entry-cutoff"
            if pub.closures and pub.closures[0].close_ms <= end:
                end, reason = pub.closures[0].close_ms, "closure"
            if item.t:
                earliest = item.t.window[-1].earliest_ms + _LIFE
                if due(event, min(earliest, end)) != due(event, min(item.deadline_ms, end)):
                    raise InputError("ambiguous-visit-expiry")
                if item.deadline_ms < end:
                    end, reason = item.deadline_ms, "visit-expired"
            if due(event, end):
                self._record(item.retire(reason), events)

    def _bar(self, b, event, events):
        self._hours.append(b)
        history = tuple(self._hours)
        for item in tuple(self._pending.values()):
            if item.t is None:
                result = _target(item, history, self._quotes)
                if result is not item:
                    self._record(result, events)

        if not self.funded_ms <= b.start_ms < self.last_entry_ms:
            return
        for side in ("buy", "sell"):
            item = _break(history, side, self._last_close)
            if item is None:
                continue
            if item.stage == "break":
                if due(event, self.last_entry_ms):
                    item = item.retire("entry-cutoff")
                elif any(q.source_ms >= b.end_ms and (q.bid - item.near) * item.sign <= 0
                         for q in self._quotes):
                    # Include all observed prices in the J publication delay.
                    item = item.retire("early-return")
            self._record(item, events)

    def observe(self, publication: Publication) -> tuple[Origin, ...]:
        events = []
        self._clock(publication, events)
        event = publication.step.event
        if type(event) is Quote and event.tradeable:
            self._quotes.append(event)
            for item in tuple(self._pending.values()):
                result = _price(item, event)
                if result is not item:
                    self._record(result, events)
        for bar in publication.bars:
            if bar.frame == "H4":
                self._bar(bar, event, events)
        return tuple(events)
