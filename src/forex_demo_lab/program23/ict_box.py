"""S23. ICT-E requires a recovery in S and a later M15 expansion beyond the box."""

from dataclasses import dataclass, field, replace
from datetime import date
from fractions import Fraction

from .bars import Bar
from .civil import ict_windows
from .cutoffs import bar_deadline, due
from .events import InputError, Quote
from .evidence import digest
from .grids import WIDTHS
from .ict_morning import Strength
from .ict_plan import Plan, touch
from .intents import Signal
from .judas_path import Register as Calendar


_M15 = WIDTHS["M15"]


def _window(bars, end_ms, count):
    """Fix scheduled M15 identities even when several bars publish together."""
    start_ms = end_ms - count * _M15
    group = tuple(b for b in bars if start_ms <= b.start_ms < end_ms)
    if len(group) != count or any(
            b.frame != "M15" or b.symbol != "EURUSD" or b.slot != group[0].slot + i
            or b.definition_digest != group[0].definition_digest
            or b.start_ms != start_ms + i * _M15 or b.end_ms != b.start_ms + _M15
            for i, b in enumerate(group)):
        raise InputError("incomplete-box-history")
    return group


def _strength(bars, m, sign):
    prior = _window(bars, m.start_ms, 10)
    if (prior[-1].slot + 1 != m.slot or prior[-1].definition_digest != m.definition_digest
            or prior[-1].order > m.order):
        raise InputError("unordered-box-history")
    bodies = sorted(abs(b.close - b.open) for b in prior)
    median = Fraction(bodies[4] + bodies[5], 2)
    body = (m.close - m.open) * sign
    away = m.high - m.close if sign == 1 else m.close - m.low
    reason = ""
    if not median:
        reason = "zero-median"
    elif body < 2 * median:
        reason = "weak-body"
    elif 4 * away > m.high - m.low:
        reason = "weak-close"
    return Strength(prior, median, body, reason)


@dataclass(frozen=True, slots=True)
class Path:
    plan: Plan
    open_ms: int
    raid_end_ms: int
    cutoff_ms: int
    stage: str = "plan"
    reason: str = ""
    opening: Quote | None = None
    box: tuple[Bar, ...] = ()
    low: int | None = None
    high: int | None = None
    breach: Quote | None = None
    s: Bar | None = None
    m: Bar | None = None
    strength: Strength | None = None
    witness: Quote | None = None

    @property
    def number(self):
        return self.plan.day.toordinal()

    @property
    def key(self):
        return digest(("P23-G0.1/ICT-E", self.plan, self.box, self.opening))

    @property
    def sign(self):
        return 1 if self.plan.side == "buy" else -1

    @property
    def terminal(self):
        return bool(self.reason or self.stage == "signal")

    @property
    def far(self):
        return self.high if self.sign == 1 else self.low

    @property
    def adverse(self):
        return self.low if self.sign == 1 else self.high

    @property
    def s_end_ms(self):
        if self.breach:
            return (self.breach.source_ms // _M15 + 1) * _M15
        return None

    @property
    def y(self):
        if self.s:
            return self.s.low if self.sign == 1 else self.s.high
        return None

    def retire(self, reason, witness=None):
        return replace(self, stage="retire", reason=reason, witness=witness)

    def freeze(self, bars):
        group = _window(bars, self.open_ms, 4)
        low, high = min(b.low for b in group), max(b.high for b in group)
        item = replace(self, stage="box", box=group, low=low, high=high)
        if low == high:
            return item.retire("flat-box")
        if 4 * (high - low) > self.plan.high - self.plan.low:
            return item.retire("wide-box")
        if (self.plan.target - item.far) * self.sign <= 0:
            return item.retire("target-inside")
        if not low < self.opening.bid < high:
            return item.retire("outside-open", self.opening)
        return item

    def veto(self, q):
        """After M, even equality at the crossed boundary loses the entry."""
        if (q.bid - self.plan.target) * self.sign >= 0:
            return "target-spent"
        if (q.bid - self.adverse) * self.sign <= 0:
            return "adverse-retest"
        return "" if (q.bid - self.far) * self.sign > 0 else "lost-expansion"

    def _available(self, q):
        last = self.box[-1]
        if q.order <= max(last.order, self.opening.order):
            return False
        first = max(last.earliest_ms, self.opening.receipt_bounds[0])
        latest = max(last.published_ms, self.opening.receipt_bounds[1])
        if first < q.source_bounds[1] <= latest:
            raise InputError("ambiguous-box-availability")
        return q.ready_after(latest)

    def observe(self, q):
        if (q.bid - self.plan.target) * self.sign >= 0:
            return self.retire("target-spent", q)
        adverse = (q.bid - self.adverse) * self.sign
        if self.breach and q.source_ms >= self.s_end_ms:
            # Wicks through the favorable edge are allowed after S. They
            # cannot serve as a confirming close.
            return self.retire("adverse-retest", q) if adverse <= 0 else self
        if (q.bid - self.far) * self.sign >= 0:
            return self.retire("far-edge", q)
        if not self.breach and adverse < 0:
            item = replace(self, stage="breach", breach=q)
            if not self._available(q):
                return item.retire("breach-before-proof", q)
            return item
        return self

    def close(self, bar, bars, quotes):
        if bar.end_ms < self.s_end_ms:
            return self
        if not self.s:
            if bar.end_ms != self.s_end_ms:
                raise InputError("missing-box-excursion")
            item = replace(self, s=bar, stage="recovery")
            if not 0 < (bar.close - self.opening.bid) * self.sign < (
                    self.far - self.opening.bid) * self.sign:
                return item.retire("failed-recovery")
            return item
        elapsed = bar.slot - self.s.slot
        if not 1 <= elapsed <= 4 or bar.start_ms != self.s.end_ms + (elapsed - 1) * _M15:
            raise InputError("discontinuous-box-expansion")
        if (bar.close - self.far) * self.sign <= 0:
            return self.retire("no-expansion") if elapsed == 4 else self
        item = replace(self, m=bar, strength=_strength(bars, bar, self.sign))
        if (bar.open - self.far) * self.sign > 0:
            return item.retire("opened-through")
        if item.strength.reason:
            return item.retire(item.strength.reason)
        if not bar.known_before(min(self.cutoff_ms, bar_deadline("ICT-E", bar))):
            return item.retire("late-publication")
        # No extension to the market clock when the first crossing was
        # published late. Price can return to the box during that wait.
        for q in quotes:
            if q.source_ms >= bar.end_ms and (reason := item.veto(q)):
                return item.retire(reason, q)
        return replace(item, stage="signal")

    def proposal(self):
        if self.stage != "signal":
            return None
        end = min(self.cutoff_ms, bar_deadline("ICT-E", self.m))
        return Signal(self.number, self.plan.side, self.y, self.plan.target, end,
                      parent_ms=self.plan.published_ms, watch_ms=self.m.end_ms, frame="M15")


@dataclass(slots=True)
class Register(Calendar):
    """Share S19 daily admission and publication dispatch, with E's own clock."""

    active: dict[date, Path] = field(default_factory=dict)

    def _start(self, plan, events):
        spans = ict_windows(plan.day)
        cutoff = min(spans["morning"].end_ms, self.study.partition.last_entry_ms)
        path = Path(plan, spans["box"].end_ms, spans["excursion"].end_ms,
                    cutoff, reason=plan.reason)
        events.append(path)
        if plan.side:
            hit = touch(plan, self.quotes)
            if hit:
                events.append(path.retire("target-spent", hit))
            else:
                self.active[plan.day] = path

    def _open(self, path, q):
        latest = q.source_bounds[1] - path.open_ms
        lag = self.opening_lag_ms
        if lag is None or latest >= WIDTHS["M5"] or latest > lag:
            raise InputError("unsupported-box-open")
        return replace(path, stage="opening", opening=q)

    def _advance(self, path, pub, q, released, events):
        event = pub.step.event
        if due(event, path.cutoff_ms):
            if path.cutoff_ms == self.study.partition.last_entry_ms:
                return path.retire("entry-cutoff")
            return path.retire("late-publication")
        if not path.breach and due(event, path.raid_end_ms):
            if not path.opening:
                raise InputError("unsupported-box-open")
            return path.retire("no-excursion" if path.box else "late-publication")
        if not path.box:
            if not path.opening and q and q.source_ms >= path.open_ms:
                path = self._open(path, q)
                events.append(path)
            if q and touch(path.plan, (q,)):
                return path.retire("target-spent", q)
            proof = pub.step.final_before_ms
            if not path.opening or proof is None or proof < path.open_ms:
                return path
            path = path.freeze(self.quarters)
            events.append(path)
            if path.terminal:
                return path
            for past in self.quotes:
                if past.order > path.opening.order:
                    changed = path.observe(past)
                    if changed is not path:
                        return changed
            return path
        if q:
            return path.observe(q)
        if path.breach:
            for bar in released:
                changed = path.close(bar, self.quarters, self.quotes)
                if changed is not path:
                    events.append(changed)
                    path = changed
                    if path.terminal:
                        break
        return path

    def require_complete(self):
        if self.pending or self.active:
            raise InputError("incomplete-ict-box")
