"""S22. One H4 return, one frozen M15 pair, two decisions about the sweep."""

from dataclasses import dataclass, field, replace
from fractions import Fraction

from .bars import Bar, Publication
from .cutoffs import bar_deadline, due
from .events import InputError, Quote, integer
from .grids import WIDTHS
from .intents import Signal
from .jea_a import Panel
from .mayne_map import Map, Origin
from .mayne_shift import _adjacent
from .pivots import PivotCheck, first_visit, pivot_checks


POLICIES = ("TM-B", "TM-B50")


def depth(r: int, t: int, y: int) -> Fraction:
    """Signed distances mirror both directions without rounding a price."""
    for value in (r, t, y):
        integer(value, minimum=1)
    if t == r:
        raise InputError("empty-mayne-range")
    return Fraction(t - y, t - r)


def in_band(value: Fraction) -> bool:
    if type(value) is not Fraction:
        raise InputError("inexact-mayne-depth")
    d = value.denominator
    return 618 * d <= 1000 * value.numerator <= 786 * d


@dataclass(frozen=True, slots=True)
class Breaker:
    origin: Origin
    start_ms: int
    pivot: PivotCheck | None = None
    reference: PivotCheck | None = None
    s: Bar | None = None
    push: bool = False
    last: Bar | None = None
    m: Bar | None = None
    reason: str = ""

    @property
    def k(self):
        return self.pivot.level if self.pivot else None

    @property
    def l(self):
        return self.reference.level if self.reference else None

    @property
    def y(self):
        if self.s:
            return self.s.low if self.origin.sign == 1 else self.s.high
        return None

    @property
    def depth(self):
        if self.s:
            return depth(self.origin.r.level, self.origin.target, self.y)
        return None

    @property
    def narrow(self):
        return self.s is not None and in_band(self.depth)

    @property
    def terminal(self):
        return bool(self.reason or self.m)

    def rejection(self, policy):
        if type(policy) is not str or policy not in POLICIES:
            raise InputError("invalid-breaker-policy")
        # S decides the depth screen even if the broad path subsequently fails.
        if policy == "TM-B" and self.push and not self.narrow:
            return "depth"
        return self.reason

    def proposal(self, policy) -> Signal | None:
        if self.rejection(policy) or not self.m:
            return None
        o = self.origin
        return Signal(o.number, o.side, self.y, o.target, bar_deadline(policy, self.m),
                      limit=self.k, parent_ms=o.published_ms, center_ms=o.j.start_ms,
                      watch_ms=self.m.end_ms, frame="M15")


def contact(origin: Origin, bars: list[Bar], quotes: list[Quote]) -> Breaker:
    """K and L are frozen from the same prefix before the contact quarter."""
    q = origin.contact
    if origin.stage != "visit" or not q or not origin.t or not origin.block:
        raise InputError("missing-mayne-visit")
    width = WIDTHS["M15"]
    start = q.source_ms // width * width
    if q.source_bounds[0] < start or q.source_bounds[1] >= start + width:
        raise InputError("ambiguous-mayne-visit")
    item = Breaker(origin, start)
    sign = origin.sign
    if (q.bid - origin.far) * sign < 0:
        return replace(item, reason="skipped-block")
    if origin.t.window[-1].earliest_ms <= start < origin.published_ms:
        raise InputError("ambiguous-mayne-target")
    if start < origin.published_ms:
        return replace(item, reason="late-target")
    if bars and (bars[-1].symbol != q.symbol or bars[-1].frame != "M15"):
        raise InputError("invalid-mayne-child")
    points = pivot_checks(bars, "TM", before_ms=start)
    k = next((p for p in reversed(points) if p.kind == origin.h.kind
              and first_visit(p, quotes, before_ms=start) is None), None)
    if not k:
        return replace(item, reason="no-k")
    item = replace(item, pivot=k)
    if not 0 < (k.level - origin.near) * sign < (origin.target - origin.near) * sign:
        return replace(item, reason="k-location")
    if (k.center.close - k.center.open) * sign <= 0:
        return replace(item, reason="wrong-k")
    prior = [p for p in points if p.kind == origin.r.kind and p.center.slot < k.center.slot]
    ref = next((p for p in reversed(prior) if first_visit(p, quotes, before_ms=start) is None), None)
    if not ref:
        return replace(item, reason="prior-l" if prior else "no-l")
    item = replace(item, reference=ref)
    if not 0 < (ref.level - origin.near) * sign < (k.level - origin.near) * sign:
        return replace(item, reason="l-location")
    # Quotes received after the freeze can disqualify the chosen pair.
    # No observation from S may become a replacement reference.
    for a in reversed(quotes):
        if a.source_ms < ref.center.end_ms:
            break
        if a.source_ms < start and (a.bid - ref.level) * sign <= 0:
            return replace(item, reason="prior-l")
        if a.source_ms >= k.center.end_ms and (a.bid - k.level) * sign >= 0:
            return replace(item, reason="touched-k")
    return item


def _sweep(item, bars):
    b = bars[-1]
    sign = item.origin.sign
    item = replace(item, s=b, last=b)
    # A predecessor not yet published at contact can veto the final-color
    # test when S closes. It must never promote a new K.
    for prior in reversed(bars[:-1]):
        if prior.slot <= item.pivot.center.slot:
            break
        if (prior.close - prior.open) * sign > 0:
            return replace(item, reason="superseded-k")
    other = b.high if sign == 1 else b.low
    if (other - item.k) * sign >= 0:
        return replace(item, reason="touched-k")
    if (b.open - item.l) * sign <= 0:
        return replace(item, reason="open-l")
    if (b.close - item.l) * sign >= 0:
        return replace(item, reason="wick-only")
    if not 0 <= (item.y - item.origin.far) * sign <= (item.origin.near - item.origin.far) * sign:
        return replace(item, reason="outside-block")
    return replace(item, push=True)


def advance(item: Breaker, bars: list[Bar]) -> Breaker:
    """Accept the first closing break only in the four full bars after S."""
    if item.terminal:
        return item
    b = bars[-1]
    if b.frame != "M15" or b.symbol != item.origin.j.symbol:
        raise InputError("invalid-mayne-child")
    if b.start_ms < item.start_ms:
        return item
    if not item.s:
        if b.start_ms != item.start_ms:
            return replace(item, reason="child-discontinuity")
        return _sweep(item, bars)
    if len(bars) < 2 or bars[-2] != item.last or not _adjacent(item.last, b):
        return replace(item, reason="child-discontinuity")
    item = replace(item, last=b)
    sign = item.origin.sign
    if ((b.low if sign == 1 else b.high) - item.y) * sign <= 0:
        return replace(item, reason="lost-y")
    if (b.close - item.k) * sign > 0:
        return replace(item, m=b)
    return replace(item, reason="break-expired") if b.slot - item.s.slot >= 4 else item


@dataclass(slots=True)
class Register:
    panel: Panel
    parents: Map = field(init=False)
    bars: list[Bar] = field(default_factory=list)
    quotes: list[Quote] = field(default_factory=list)
    children: dict[int, Breaker] = field(default_factory=dict)

    def __post_init__(self):
        self.parents = Map(self.panel.funded_ms, self.panel.partition.last_entry_ms)

    def _record(self, item, events):
        events.append(item)
        number = item.origin.number
        if item.terminal:
            self.children.pop(number, None)
        else:
            self.children[number] = item

    def observe(self, pub: Publication) -> tuple[Origin | Breaker, ...]:
        events = []
        event = pub.step.event
        q = event if type(event) is Quote and event.tradeable else None
        if q:
            self.quotes.append(q)
        for item in tuple(self.children.values()):
            o = item.origin
            reason = ""
            if pub.closures:
                reason = "closure"
            elif due(event, self.panel.partition.last_entry_ms):
                reason = "entry-cutoff"
            elif q and (q.bid - o.far) * o.sign < 0:
                reason = "lost-block"
            elif q and (q.bid - o.target) * o.sign >= 0:
                reason = "target-spent"
            elif q and item.s and (q.bid - item.y) * o.sign <= 0:
                reason = "lost-y"
            if reason:
                self._record(replace(item, reason=reason), events)
        for origin in self.parents.observe(pub):
            events.append(origin)
            if origin.stage == "visit":
                self._record(contact(origin, self.bars, self.quotes), events)
        for b in pub.bars:
            if b.frame == "M15":
                self.bars.append(b)
                for item in tuple(self.children.values()):
                    new = advance(item, self.bars)
                    if new is not item:
                        self._record(new, events)
        return tuple(events)

    def require_complete(self):
        if self.children or self.parents._pending:
            raise InputError("incomplete-mayne-breaker")
