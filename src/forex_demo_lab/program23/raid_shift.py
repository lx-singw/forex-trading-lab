"""S20. One EURUSD raid, first closing shift and immediate successor for A, A0 and H."""

from dataclasses import dataclass, field, replace
from datetime import date

from .bars import Bar, Publication
from .civil import Window, ict_windows
from .cutoffs import bar_deadline, due
from .events import InputError, Quote
from .evidence import digest
from .ict_morning import Morning, Strength, _path, freeze, strength
from .ict_plan import Gap, Plan, _consecutive, daily, gap, touch
from .intents import Signal
from .ote import Mornings
from .silver import Study


POLICIES = ("ICT-A0", "ICT-A", "ICT-H")


@dataclass(frozen=True, slots=True)
class Path:
    """An immutable chart observation before the peer and funding tests."""

    plan: Plan
    raids: Window
    deadline_ms: int
    stage: str = "plan"
    reason: str = ""
    morning: Morning | None = None
    breach: Quote | None = None
    window: tuple[Bar, ...] = ()
    m: Bar | None = None
    strength: Strength | None = None
    n: Bar | None = None
    area: Gap | None = None
    witness: Quote | None = None

    @property
    def number(self):
        return self.plan.day.toordinal()

    @property
    def key(self):
        return digest(("P23-G0.1/ICT-A", self.plan, self.morning, self.breach))

    @property
    def terminal(self):
        return bool(self.reason or self.stage == "signal")

    @property
    def sign(self):
        return 1 if self.plan.side == "buy" else -1

    @property
    def s(self):
        return self.window[0] if self.window else None

    @property
    def y(self):
        if self.s:
            return self.s.low if self.sign == 1 else self.s.high
        return None

    @property
    def level(self):
        return self.area.near if self.area else None

    def retire(self, reason, q=None):
        return replace(self, stage="retire", reason=reason, witness=q)

    def proposal(self, policy):
        """H still needs its independent GBPUSD test at this same publication."""
        if policy not in POLICIES:
            raise InputError("invalid-raid-policy")
        if self.stage != "signal" or policy != "ICT-A0" and self.strength.reason:
            return None
        return Signal(self.number, self.plan.side, self.y, self.plan.target, self.deadline_ms,
                      limit=self.level, parent_ms=self.plan.published_ms,
                      watch_ms=self.n.end_ms, frame="M5")

    def raid(self, bar, quotes):
        """A strict prior K break retires the day. Even equality anywhere in S fails."""
        contact = None
        item = self
        for q in _path(quotes, bar.start_ms, bar.end_ms):
            if (q.bid - self.plan.target) * self.sign >= 0:
                return item.retire("target-spent", q)
            distance = (q.bid - self.morning.k) * self.sign
            if distance > 0 and not item.breach:
                return item.retire("prior-k-break", q)
            if distance >= 0 and not contact:
                contact = q
            if not item.breach and (q.bid - self.morning.j) * self.sign < 0:
                item = replace(self, stage="raid", breach=q, window=(bar,))
            if item.breach and contact:
                return item.retire("touched-k", contact)
        if not item.breach and bar.end_ms >= self.raids.end_ms:
            return self.retire("no-raid")
        return item

    def advance(self, bars, quotes):
        """Consume one published M5. S is fixed, P is always the bar just before M."""
        bar = bars[-1]
        if not self.s:
            return self.raid(bar, quotes)
        window = self.window + (bar,)
        if not _consecutive(window):
            raise InputError("incomplete-raid-window")
        item = replace(self, window=window, stage="hold")
        for q in _path(quotes, bar.start_ms, bar.end_ms):
            if (q.bid - self.plan.target) * self.sign >= 0:
                return item.retire("target-spent", q)
            if (q.bid - self.y) * self.sign <= 0:
                return item.retire("lost-y", q)

        crossed = (bar.close - self.morning.k) * self.sign > 0
        if not self.m:
            if not crossed:
                return item.retire("no-shift") if len(window) == 5 else item
            item = replace(item, m=bar, stage="shift")
            if (bar.open - self.morning.k) * self.sign > 0:
                return item.retire("opened-through")
            # Weakness consumes A and H. Only A0 can still await this M's N.
            return replace(item, strength=strength(tuple(bars[-11:]), self.plan.side))

        end = min(self.deadline_ms, bar_deadline("ICT-A", bar))
        item = replace(item, n=bar, area=gap(window), deadline_ms=end)
        if not bar.known_before(end):
            return item.retire("late-publication")
        if not item.area or item.area.side != self.plan.side:
            return item.retire("missing-gap")
        if not crossed:
            return item.retire("failed-n-close")
        return replace(item, stage="signal")


@dataclass(slots=True)
class Register:
    """One path per scheduled date. Peer availability cannot move a EURUSD deadline."""

    study: Study
    bars: list[Bar] = field(default_factory=list)
    quotes: list[Quote] = field(default_factory=list)
    pending: dict[date, int] = field(init=False)
    exclusions: tuple[Plan, ...] = field(init=False)
    active: dict[date, Path] = field(default_factory=dict)

    def __post_init__(self):
        calendar = Mornings(self.study)
        self.pending = calendar.pending
        self.exclusions = tuple(calendar.plans.values())

    def _start(self, plan, events):
        windows = ict_windows(plan.day)
        end = min(windows["morning"].end_ms, self.study.partition.last_entry_ms)
        item = Path(plan, windows["raids"], end, reason=plan.reason)
        events.append(item)
        if plan.side:
            hit = touch(plan, self.quotes)
            if hit:
                events.append(item.retire("target-spent", hit))
            else:
                self.active[plan.day] = item

    def _bar(self, b, events):
        self.bars.append(b)
        for day, end in tuple(self.pending.items()):
            if b.end_ms == end:
                del self.pending[day]
                self._start(daily(day, self.study.sessions, self.study.holidays,
                                  tuple(self.bars)), events)

        for day, path in tuple(self.active.items()):
            start = path.raids.start_ms
            if b.end_ms < start:
                continue
            if b.end_ms == start:
                # Use the entire pre-open quote path, even in a batched release.
                # freeze() separately requires pivot proof strictly before 08:30.
                morning = freeze(path.plan, tuple(self.bars), tuple(self.quotes))
                item = replace(path, stage="map", morning=morning, reason=morning.reason)
            elif not path.morning:
                raise InputError("incomplete-raid-map")
            else:
                item = path.advance(self.bars, self.quotes)
            if item is path:
                continue
            events.append(item)
            if item.terminal:
                del self.active[day]
            else:
                self.active[day] = item

    def observe(self, pub: Publication) -> tuple[Path, ...]:
        event, events = pub.step.event, []
        if event.order == 1:
            for plan in self.exclusions:
                self._start(plan, events)
        q = event if type(event) is Quote and event.tradeable and event.symbol == "EURUSD" else None
        if q:
            self.quotes.append(q)
        for day, path in tuple(self.active.items()):
            if due(event, path.deadline_ms):
                reason = ("entry-cutoff" if path.deadline_ms == self.study.partition.last_entry_ms
                          else "late-publication")
                events.append(path.retire(reason))
                del self.active[day]
            elif q and q.source_ms < path.raids.start_ms and touch(path.plan, (q,)):
                events.append(path.retire("target-spent", q))
                del self.active[day]
        # Inspect quotes only within each complete bucket. S08 checks the
        # entire observed prefix from N's scheduled end through activation.
        for bar in pub.bars:
            if bar.frame == "M5" and bar.symbol == "EURUSD":
                self._bar(bar, events)
        return tuple(events)

    def require_complete(self):
        if self.pending or self.active:
            raise InputError("incomplete-raid-shift")
