"""S19. Two ordered breaches and recovery through New York's own opening bid."""

from dataclasses import dataclass, field, replace
from datetime import date

from .bars import Bar, Publication
from .civil import ict_windows
from .cutoffs import bar_deadline, due
from .events import InputError, Quote, integer
from .evidence import digest
from .grids import WIDTHS
from .ict_plan import Plan, daily, touch
from .intents import Signal
from .ote import Mornings
from .silver import Study


_M15 = WIDTHS["M15"]


def _box(bars, midnight):
    start = midnight - 20 * _M15
    group = tuple(b for b in bars if start <= b.start_ms < midnight)
    if (len(group) != 20 or any(
            b.frame != "M15" or b.symbol != "EURUSD" or b.slot != group[0].slot + i
            or b.definition_digest != group[0].definition_digest
            or b.start_ms != start + i * _M15 or b.end_ms != b.start_ms + _M15
            for i, b in enumerate(group))):
        raise InputError("incomplete-asian-box")
    return group


@dataclass(frozen=True, slots=True)
class Path:
    plan: Plan
    midnight_ms: int
    cutoff_ms: int
    stage: str = "plan"
    reason: str = ""
    opening: Quote | None = None
    box: tuple[Bar, ...] = ()
    low: int | None = None
    high: int | None = None
    first: Quote | None = None
    second: Quote | None = None
    bar: Bar | None = None
    witness: Quote | None = None

    @property
    def number(self):
        return self.plan.day.toordinal()

    @property
    def key(self):
        return digest(("P23-G0.1/ICT-D", self.plan, self.box, self.opening))

    @property
    def sign(self):
        return 1 if self.plan.side == "buy" else -1

    @property
    def terminal(self):
        return bool(self.reason or self.stage == "signal")

    @property
    def second_end_ms(self):
        # S06 has established the same bucket for both source bounds.
        return (self.second.source_ms // _M15 + 1) * _M15

    def retire(self, reason, witness=None):
        return replace(self, stage="retire", reason=reason, witness=witness)

    def freeze(self, candles):
        group = _box(candles, self.midnight_ms)
        low, high = min(b.low for b in group), max(b.high for b in group)
        item = replace(self, stage="box", box=group, low=low, high=high)
        if low == high:
            return item.retire("flat-box")
        if 4 * (high - low) > self.plan.high - self.plan.low:
            return item.retire("wide-box")
        if not low < self.opening.bid < high:
            return item.retire("outside-open", self.opening)
        return item

    def inside(self, bid):
        if self.sign == 1:
            return self.opening.bid < bid < self.high
        return self.low < bid < self.opening.bid

    def veto(self, q):
        if (q.bid - self.plan.target) * self.sign >= 0:
            return "target-spent"
        return "" if self.inside(q.bid) else "escaped-interval"

    def _available(self, q):
        last = self.box[-1]
        if q.order <= max(last.order, self.opening.order):
            return False
        first = max(last.earliest_ms, self.opening.receipt_bounds[0])
        latest = max(last.published_ms, self.opening.receipt_bounds[1])
        if first < q.source_bounds[1] <= latest:
            raise InputError("ambiguous-judas-availability")
        return q.ready_after(latest)

    def observe(self, q):
        if (q.bid - self.plan.target) * self.sign >= 0:
            return self.retire("target-spent", q)
        if self.second:
            if q.source_ms >= self.second_end_ms and not self.inside(q.bid):
                return self.retire("escaped-interval", q)
            return self
        if self.low <= q.bid <= self.high:
            return self
        favorable = q.bid > self.high if self.sign == 1 else q.bid < self.low
        if not self.first:
            item = replace(self, stage="first", first=q)
            if not self._available(q):
                return item.retire("breach-before-proof", q)
            return item if favorable else item.retire("wrong-first", q)
        if favorable:
            return self
        return replace(self, stage="second", second=q)

    def close(self, bar):
        if bar.end_ms != self.second_end_ms or bar.frame != "M15":
            raise InputError("missing-judas-close")
        item = replace(self, bar=bar)
        if not item.inside(bar.close):
            return item.retire("failed-recovery")
        if not bar.known_before(min(self.cutoff_ms, bar_deadline("ICT-D", bar))):
            return item.retire("late-publication")
        return replace(item, stage="signal")

    def proposal(self):
        if self.stage != "signal":
            return None
        stop_anchor = self.bar.low if self.sign == 1 else self.bar.high
        expires = min(self.cutoff_ms, bar_deadline("ICT-D", self.bar))
        return Signal(self.number, self.plan.side, stop_anchor, self.plan.target, expires,
                      parent_ms=self.plan.published_ms, watch_ms=self.bar.end_ms, frame="M15")


@dataclass(slots=True)
class Register:
    """One independent path per eligible date. No account or future observations."""

    study: Study
    opening_lag_ms: int | None = 0
    five: list[Bar] = field(default_factory=list)
    quarters: list[Bar] = field(default_factory=list)
    quotes: list[Quote] = field(default_factory=list)
    pending: dict[date, int] = field(init=False)
    exclusions: tuple[Plan, ...] = field(init=False)
    active: dict[date, Path] = field(default_factory=dict)

    def __post_init__(self):
        if self.opening_lag_ms is not None:
            integer(self.opening_lag_ms, minimum=0)
        # Only the calendar and funded reference admission are shared with B.
        calendar = Mornings(self.study)
        self.pending = calendar.pending
        self.exclusions = tuple(calendar.plans.values())

    def _start(self, plan, events):
        window = ict_windows(plan.day)["judas"]
        cutoff = min(window.end_ms, self.study.partition.last_entry_ms)
        path = Path(plan, window.start_ms, cutoff, reason=plan.reason)
        events.append(path)
        if plan.side:
            hit = touch(plan, self.quotes)
            if hit:
                events.append(path.retire("target-spent", hit))
            else:
                self.active[plan.day] = path

    def _open(self, path, q):
        lag = self.opening_lag_ms
        latest = q.source_bounds[1] - path.midnight_ms
        if lag is None or latest >= WIDTHS["M5"] or latest > lag:
            raise InputError("unsupported-midnight-open")
        return replace(path, stage="opening", opening=q)

    def _advance(self, path, pub, q, released, events):
        event = pub.step.event
        # The scheduled end of S is known on the second crossing. Even if
        # finality is late, later prices cannot change an expired decision.
        cutoff = path.cutoff_ms
        if path.second:
            cutoff = min(cutoff, path.second_end_ms + _M15)
        if due(event, cutoff):
            if cutoff == self.study.partition.last_entry_ms:
                return path.retire("entry-cutoff")
            if not path.opening:
                raise InputError("unsupported-midnight-open")
            if path.second or not path.box:
                return path.retire("late-publication")
            return path.retire("no-second" if path.first else "no-first")

        if not path.box:
            if not path.opening and q and q.source_ms >= path.midnight_ms:
                path = self._open(path, q)
                events.append(path)
            if q and touch(path.plan, (q,)):
                return path.retire("target-spent", q)
            proof = pub.step.final_before_ms
            if not path.opening or proof is None or proof < path.midnight_ms:
                return path
            path = path.freeze(self.quarters)
            events.append(path)
            if path.terminal:
                return path
            # Replay only the observed prefix. A crossing during publication
            # consumes the attempt, even if price subsequently came back.
            for past in self.quotes:
                if past.order > path.opening.order:
                    changed = path.observe(past)
                    if changed is not path:
                        return changed
            return path

        if q:
            return path.observe(q)
        if path.second:
            for candle in released:
                if candle.end_ms >= path.second_end_ms:
                    return path.close(candle)
        return path

    def observe(self, pub: Publication) -> tuple[Path, ...]:
        event = pub.step.event
        events = []
        if event.order == 1:
            for plan in self.exclusions:
                self._start(plan, events)
        q = event if type(event) is Quote and event.tradeable else None
        if q:
            self.quotes.append(q)
        released = tuple(b for b in pub.bars if b.frame == "M15")
        self.quarters.extend(released)
        self.five.extend(b for b in pub.bars if b.frame == "M5")
        proof = pub.step.final_before_ms
        for day, end in tuple(self.pending.items()):
            if proof is not None and proof >= end:
                plan = daily(day, self.study.sessions, self.study.holidays, tuple(self.five))
                del self.pending[day]
                self._start(plan, events)
        for day, previous in tuple(self.active.items()):
            path = self._advance(previous, pub, q, released, events)
            if path is previous:
                continue
            if not events or events[-1] is not path:
                events.append(path)
            if path.terminal:
                del self.active[day]
            else:
                self.active[day] = path
        return tuple(events)

    def require_complete(self):
        if self.pending or self.active:
            raise InputError("incomplete-judas")
