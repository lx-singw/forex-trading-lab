"""S21. Independent H1 impulse, M5 sweep and the gap already complete at c."""

from dataclasses import dataclass, field, replace
from fractions import Fraction

from .bars import Bar, Publication
from .cl_context import Parent, _breach, intact
from .cl_leg import Gap, gaps, spent
from .cutoffs import bar_deadline, due
from .events import InputError, Quote
from .grids import WIDTHS
from .ict_morning import _path
from .intents import Signal
from .jea_a import Panel
from .pivots import PivotCheck, pivot_checks, trend


@dataclass(frozen=True, slots=True)
class Hourly(Parent):
    """CL's structural key and P/T integrity without the H4 gap requirement."""

    @property
    def deadline_ms(self):
        return self.bar.end_ms + 8 * WIDTHS["H1"]


def _impulse(hours, quotes):
    bar = hours[-1]
    context = trend(hours, "CL", before_ms=bar.published_ms + 1)
    if not context.direction or context.points[-1].window[-1] != bar:
        return None
    parent = Hourly(bar, context, None)
    if _breach(parent, hours):
        return replace(parent, reason="lost-protection")
    # Include the wait for proof of the two right neighbors.
    stop = context.points[-1].center.end_ms
    for q in reversed(quotes):
        if q.source_ms < stop:
            break
        if (q.bid - parent.target) * parent.sign >= 0:
            return replace(parent, reason="target-spent")
    return parent


@dataclass(frozen=True, slots=True)
class Path:
    parent: Hourly
    deadline_ms: int
    stage: str = "arm"
    reason: str = ""
    pullback: tuple[PivotCheck, ...] = ()
    reference: PivotCheck | None = None
    s: Bar | None = None
    c: Bar | None = None
    u_quote: Quote | None = None
    v: int | None = None
    gaps: tuple[Gap, ...] = ()
    raw: Fraction | None = None
    level: int | None = None

    @property
    def number(self):
        return self.parent.bar.slot + 1

    @property
    def key(self):
        return self.parent.key

    @property
    def terminal(self):
        return self.stage == "decision"

    @property
    def j(self):
        return self.reference.level if self.reference else None

    @property
    def k(self):
        return self.pullback[-1].level if self.pullback else None

    @property
    def u(self):
        return self.u_quote.bid if self.u_quote else None

    @property
    def limit(self):
        return self.level if self.terminal and not self.reason else None

    def retire(self, reason):
        return replace(self, stage="decision", reason=reason)

    def proposal(self):
        if self.limit is None:
            return None
        return Signal(self.number, self.parent.side, self.u, self.parent.target, self.deadline_ms,
                      limit=self.limit, parent_ms=self.parent.bar.published_ms,
                      watch_ms=self.c.end_ms, frame="M5")


def _passed(mark, start, quotes):
    """A strict earlier excursion spends the level, even in a late bar."""
    sign = 1 if mark.kind == "high" else -1
    for q in reversed(quotes):
        if q.source_ms < mark.center.end_ms:
            break
        if q.source_ms < start and (q.bid - mark.level) * sign > 0:
            return True
    return False


def _sweep(w, bars, quotes):
    t = bars[-1]
    if not w.parent.bar.known_before(t.start_ms):
        return w
    sign = w.parent.sign
    # Right neighbors known at or after the boundary cannot license this t.
    end = len(bars) - 1
    while end and not bars[end - 1].known_before(t.start_ms):
        end -= 1
    points = pivot_checks(bars[max(0, end - 120):end], "CL", before_ms=t.start_ms)
    kind, opposite = ("low", "high") if sign == 1 else ("high", "low")
    ref = next((p for p in reversed(points) if p.kind == kind), None)
    extreme = t.low if sign == 1 else t.high
    if (not ref or (extreme - ref.level) * sign >= 0
            or _passed(ref, t.start_ms, quotes)):
        return w
    pair = tuple(p for p in points if p.kind == opposite)[-2:]
    test = replace(w, stage="sweep", s=t, reference=ref, pullback=pair)
    if (t.close - test.j) * sign <= 0:
        return replace(test, stage="spent", reason="spent-j")
    other = t.high if sign == 1 else t.low
    if (pair and (other - test.k) * sign > 0 and (t.close - test.k) * sign < 0
            and not _passed(pair[-1], t.start_ms, quotes)):
        return test.retire("double-sweep")
    if len(pair) < 2 or (pair[0].level - pair[1].level) * sign <= 0:
        return test.retire("no-pullback")
    if any(b.slot > pair[-1].center.slot and (b.close - test.k) * sign > 0
           for b in bars[:-1]):
        return test.retire("broken-k")
    if (t.close - test.k) * sign > 0:
        return test.retire("sweep-break")
    return test


def _confirm(w, bars, quotes):
    c = bars[-1]
    sign = w.parent.sign
    elapsed = c.slot - w.s.slot
    if c.start_ms != w.s.start_ms + elapsed * WIDTHS["M5"] or elapsed < 1:
        raise InputError("discontinuous-cl-turn")
    if (c.close - w.j) * sign <= 0:
        return w.retire("lost-j")
    if (c.close - w.k) * sign <= 0:
        return w.retire("turn-expired") if elapsed >= 8 else w
    end = bar_deadline("CL-C", c, parent_end_ms=w.parent.bar.end_ms)
    # S06 retains the first occurrence of a tied extreme. CL needs the last
    # actual bid, which can remove a whole triple from the eligible window.
    path = tuple(_path(quotes, w.s.start_ms, c.end_ms))
    u = min(reversed(path), key=lambda q: q.bid * sign)
    leg = tuple(b for b in bars[-elapsed - 1:] if b.end_ms > u.source_ms)
    v = max(b.high for b in leg) if sign == 1 else min(b.low for b in leg)
    choices = gaps(leg, w.parent.side)
    item = replace(w, stage="decision", c=c, u_quote=u, v=v, gaps=choices,
                   deadline_ms=min(w.deadline_ms, end))
    if not c.known_before(item.deadline_ms):
        return item.retire("late-publication")
    if u.bid == v:
        return item.retire("zero-distance")
    if not choices:
        return item.retire("missing-gap")
    latest = choices[-1]
    raw = Fraction(latest.high + latest.low, 2)
    item = replace(item, raw=raw, level=sign * ((raw * sign) // 1))
    if spent(latest, leg):
        return item.retire("spent-gap")
    if (c.close - item.level) * sign <= 0:
        return item.retire("spent-entry")
    return item


@dataclass(slots=True)
class Register:
    panel: Panel
    hours: list[Bar] = field(default_factory=list)
    five: list[Bar] = field(default_factory=list)
    quotes: list[Quote] = field(default_factory=list)
    keys: set[str] = field(default_factory=set)
    watch: Path | None = None

    def _hour(self, bar, event, events):
        self.hours.append(bar)
        if bar.end_ms <= self.panel.funded_ms:
            return
        history = tuple(self.hours)
        parent = _impulse(history, self.quotes)
        if self.watch and (parent or not intact(self.watch.parent, history)):
            events.append(self.watch.retire("replacement" if parent else "lost-context"))
            self.watch = None
        if not parent:
            return
        if parent.key in self.keys:
            raise InputError("duplicate-cl-hour")
        self.keys.add(parent.key)
        sessions = self.panel.sessions
        close = next((s.end_ms for s, n in zip(sessions, sessions[1:])
                      if bar.end_ms <= s.end_ms < n.start_ms), self.panel.partition.end_ms)
        end = min(parent.deadline_ms, self.panel.partition.last_entry_ms, close)
        item = Path(parent, end)
        if parent.reason or due(event, end):
            events.append(item.retire(parent.reason or "deadline"))
        else:
            self.watch = item
            events.append(item)

    def _child(self, bar, events):
        self.five.append(bar)
        prior = self.watch
        if not prior:
            return
        check = _confirm if prior.s else _sweep
        item = check(prior, self.five, self.quotes)
        if item is prior:
            return
        events.append(item)
        if item.stage != "spent":
            self.watch = None if item.terminal else item

    def observe(self, pub: Publication) -> tuple[Path, ...]:
        event, events = pub.step.event, []
        if self.watch and due(event, self.watch.deadline_ms):
            events.append(self.watch.retire("deadline"))
            self.watch = None
        if type(event) is Quote and event.tradeable:
            self.quotes.append(event)
            if self.watch:
                p = self.watch.parent
                if (event.bid - p.target) * p.sign >= 0:
                    events.append(self.watch.retire("target-spent"))
                    self.watch = None
        # S06 publishes H1 first. A newly armed parent cannot adopt an
        # already-started child bar, even in a batch of delayed publications.
        for bar in pub.bars:
            if bar.frame == "H1":
                self._hour(bar, event, events)
            elif bar.frame == "M5":
                self._child(bar, events)
        if due(event, self.panel.funded_ms):
            for history, needed in ((self.hours, 201), (self.five, 120)):
                if len(history) < needed or history[needed - 1].end_ms > self.panel.funded_ms:
                    raise InputError("insufficient-cl-history")
        return tuple(events)

    def invalidates(self, pending, previous):
        return any(not intact(pending.parent, tuple(self.hours[:n]))
                   for n in range(previous + 1, len(self.hours) + 1))

    def require_complete(self):
        if self.watch:
            raise InputError("incomplete-cl-turn")
