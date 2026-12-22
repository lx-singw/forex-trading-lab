"""TM-A. Freeze two weekly swings and allow only the next regular opening hour."""

from dataclasses import dataclass, field, replace

from .bars import Bar, Publication
from .cutoffs import bar_deadline
from .events import InputError, Quote
from .evidence import digest
from .grids import Bucket, build_grids
from .intents import Signal
from .pivots import PivotCheck, first_visit, pivot_checks
from .silver import Study


@dataclass(frozen=True, slots=True)
class Path:
    bucket: Bucket
    stage: str = "map"
    reason: str = ""
    last: Quote | None = None
    low: PivotCheck | None = None
    high: PivotCheck | None = None
    breach: Quote | None = None
    week: Bar | None = None
    side: str | None = None
    opening_ms: int | None = None
    deadline_ms: int | None = None
    witness: Quote | None = None

    @property
    def number(self):
        return self.bucket.slot + 1

    @property
    def key(self):
        return digest(("P23-G0.1/TM-A", self.bucket, self.low, self.high))

    @property
    def terminal(self):
        return self.stage in ("signal", "retire")

    @property
    def elapsed_ms(self):
        return self.breach.source_ms - self.bucket.start_ms if self.breach else None

    @property
    def excursion(self):
        if self.week and self.breach:
            if self.breach.bid < self.low.level:
                return self.low.level - self.week.low
            return self.week.high - self.high.level
        return None

    def retire(self, reason, q=None):
        return replace(self, stage="retire", reason=reason, witness=q)

    def proposal(self, policy):
        if policy != "TM-A" or self.stage != "signal":
            return None
        buy = self.side == "buy"
        return Signal(self.number, self.side, self.week.low if buy else self.week.high,
                      self.high.level if buy else self.low.level, self.deadline_ms,
                      parent_ms=self.week.published_ms, watch_ms=self.week.end_ms, frame="TM_W1")

    def veto(self, policy, q):
        if policy != "TM-A" or not self.side:
            raise InputError("invalid-tm-week-veto")
        if q.bid <= self.low.level:
            return "lost-level" if self.side == "buy" else "target-spent"
        if q.bid >= self.high.level:
            return "target-spent" if self.side == "buy" else "lost-level"
        return ""


def _nearest(points, kind, last, quotes, start):
    sign = 1 if kind == "high" else -1
    choices = (p for p in points if p.kind == kind and (p.level - last.bid) * sign > 0
               and first_visit(p, quotes, before_ms=start) is None)
    return min(choices, default=None, key=lambda p: (abs(p.level - last.bid), -p.center.slot))


def _freeze(bucket, history, quotes, earliest):
    """Use the prefix strictly available before Sunday, including partial weeks."""
    start = bucket.start_ms
    points = tuple(p for p in pivot_checks(history, "TM", before_ms=start)
                   if p.center.slot >= earliest)
    last = None
    for q in quotes:
        if q.receipt_bounds[0] >= start:
            break
        if q.receipt_bounds[1] >= start:
            raise InputError("ambiguous-tm-last-bid")
        last = q
    if not last:
        return Path(bucket, reason="missing-prior-bid")
    low = _nearest(points, "low", last, quotes, start)
    high = _nearest(points, "high", last, quotes, start)
    item = Path(bucket, last=last, low=low, high=high)
    if not low or not high:
        return replace(item, reason="missing-pair")
    # A late prior-session disqualifier may veto, never replace, a fixed pair.
    for q in reversed(quotes):
        if q.order == last.order:
            break
        if not low.level < q.bid < high.level:
            return replace(item, reason="late-visit", witness=q)
    return item


def _finish(path, bar, following, cutoff, quotes):
    item = replace(path, week=bar)
    if item.reason:
        return item.retire(item.reason, item.witness)
    low, high = item.low.level, item.high.level
    if not low < bar.open < high:
        return item.retire("outside-open")
    if bar.low <= low and bar.high >= high:
        return item.retire("both-sides")
    if not item.breach:
        return item.retire("no-breach")
    if not low < bar.close < high:
        return item.retire("outside-close")
    item = replace(item, side="buy" if bar.low < low else "sell")
    if not following or following.exclusion:
        return item.retire("no-regular-opening")
    opening = following.start_ms
    deadline = min(cutoff, bar_deadline("TM-A", bar, opening_ms=opening))
    item = replace(item, opening_ms=opening, deadline_ms=deadline)
    if opening >= deadline:
        return item.retire("entry-cutoff")
    if not bar.known_before(deadline):
        return item.retire("late-publication")
    # An opening bid can arrive before the weekly proof. The stricter
    # boundary is the old level, even if price never revisits the wick.
    for q in quotes:
        if q.source_ms >= opening:
            reason = item.veto("TM-A", q)
            if reason:
                return item.retire(reason, q)
    return replace(item, stage="signal")


@dataclass(slots=True)
class Register:
    study: Study
    weeks: dict[int, Bucket] = field(init=False)
    active: dict[int, Path] = field(default_factory=dict)
    history: list[Bar] = field(default_factory=list)
    quotes: list[Quote] = field(default_factory=list)
    published: set[int] = field(default_factory=set)

    def __post_init__(self):
        s = self.study
        weeks, _ = build_grids(s.sessions, ("TM_W1",), s.known_ms, s.holidays)
        self.weeks = {w.slot: w for w in weeks}

    def _quote(self, q, events):
        bucket = next(w for w in self.weeks.values() if w.start_ms <= q.source_ms < w.end_ms)
        slot = bucket.slot
        if not bucket.exclusion and bucket.start_ms >= self.study.funded_ms:
            if slot not in self.active:
                prior = [w.slot for w in self.weeks.values() if w.slot < slot and not w.exclusion]
                earliest = prior[-40] if len(prior) >= 40 else 0
                item = _freeze(bucket, self.history, self.quotes, earliest)
                self.active[slot] = item
                events.append(item)
            item = self.active[slot]
            if (not item.reason and not item.breach
                    and (q.bid < item.low.level or q.bid > item.high.level)):
                item = replace(item, stage="breach", breach=q)
                self.active[slot] = item
                events.append(item)
        self.quotes.append(q)

    def observe(self, pub: Publication) -> tuple[Path, ...]:
        q, events = pub.step.event, []
        if type(q) is Quote and q.tradeable:
            self._quote(q, events)
        for candle in (*pub.bars, *pub.excluded):
            if candle.frame != "TM_W1":
                continue
            slot = candle.slot
            bucket = self.weeks[slot]
            self.published.add(slot)
            if bucket.exclusion:
                if bucket.start_ms >= self.study.funded_ms:
                    events.append(Path(bucket).retire(bucket.exclusion))
                continue
            self.history.append(candle)
            if bucket.start_ms >= self.study.funded_ms:
                if slot not in self.active:
                    raise InputError("missing-tm-week-map")
                events.append(_finish(self.active.pop(slot), candle, self.weeks.get(slot + 1),
                                      self.study.partition.last_entry_ms, self.quotes))
        return tuple(events)

    def require_complete(self):
        if self.active or self.published != self.weeks.keys():
            raise InputError("incomplete-tm-weeks")
