"""S17. One morning, one breach candle and one common first contact."""

from dataclasses import dataclass, field, replace
from datetime import date

from .bars import Bar, Publication
from .civil import ict_windows
from .cutoffs import due, raid_deadline
from .events import InputError, Quote
from .evidence import digest
from .ict_morning import freeze
from .ict_plan import Plan, daily, touch
from .intents import Signal
from .ote import Mornings
from .silver import Study
from .turtle_gap import Selection, select


POLICIES = ("ICT-G", "ICT-G-return")


@dataclass(frozen=True, slots=True)
class Path:
    """Immutable versions shared by both books, independent of execution."""

    plan: Plan
    deadline_ms: int
    stage: str = "plan"
    selection: Selection | None = None
    breach: Quote | None = None
    contact: Quote | None = None
    recovery: Quote | None = None
    reason: str = ""
    witness: Quote | None = None

    @property
    def number(self):
        return self.plan.day.toordinal()

    @property
    def key(self):
        return digest(("P23-G0.1/ICT-G", self.plan, self.selection))

    @property
    def sign(self):
        return 1 if self.plan.side == "buy" else -1

    @property
    def terminal(self):
        return bool(self.reason or self.recovery)

    def retire(self, reason, q=None):
        return replace(self, stage="retire", reason=reason, witness=q)

    def proposal(self, policy):
        if (policy, self.stage) not in (("ICT-G", "contact"), ("ICT-G-return", "recovery")):
            return None
        return Signal(self.number, self.plan.side, self.selection.gap.far, self.plan.target,
                      self.deadline_ms, parent_ms=self.plan.published_ms)

    def veto(self, policy, q):
        """Only an outstanding decision is subject to these quote tests."""
        gap, morning = self.selection.gap, self.selection.morning
        if (q.bid - self.plan.target) * self.sign >= 0:
            return "target-spent"
        if (q.bid - gap.far) * self.sign <= 0:
            return "far-edge"
        if (q.bid - morning.k) * self.sign >= 0:
            return "reached-k"
        if policy == "ICT-G":
            return "escaped-gap" if (q.bid - gap.near) * self.sign > 0 else ""
        return "lost-recovery" if (q.bid - morning.j) * self.sign <= 0 else ""

    def observe(self, q):
        """The first breach fixes S. Contact on that quote is admissible."""
        gap, morning = self.selection.gap, self.selection.morning
        sign = self.sign
        if (q.bid - self.plan.target) * sign >= 0:
            return self.retire("target-spent", q)
        if self.breach is None:
            if (q.bid - morning.k) * sign > 0:
                return self.retire("prior-k-break", q)
            if (q.bid - morning.j) * sign >= 0:
                return self
            first, last = (raid_deadline(t) for t in q.source_bounds)
            if first != last:
                raise InputError("ambiguous-turtle-raid")
            item = replace(self, breach=q, deadline_ms=min(first, self.deadline_ms), stage="breach")
            if due(q, item.deadline_ms):
                return item.retire("late-breach", q)
        else:
            item = self
            if (q.bid - morning.k) * sign >= 0:
                return item.retire("reached-k", q)
        if (q.bid - gap.far) * sign <= 0:
            return item.retire("far-edge", q)
        if not item.contact:
            if (q.bid - morning.j) * sign >= 0:
                return item.retire("returned-before-contact", q)
            if (q.bid - gap.near) * sign <= 0:
                return replace(item, contact=q, stage="contact")
        elif (q.bid - morning.j) * sign > 0:
            return replace(item, recovery=q, stage="recovery")
        return item


@dataclass(slots=True)
class Register:
    study: Study
    hours: list[Bar] = field(default_factory=list)
    bars: list[Bar] = field(default_factory=list)
    quotes: list[Quote] = field(default_factory=list)
    pending: dict[date, int] = field(default_factory=dict)
    active: dict[date, Path] = field(default_factory=dict)
    exclusions: tuple[Plan, ...] = ()

    def __post_init__(self):
        # Reuse the S15 calendar admission only. G has no closing-break test.
        calendar = Mornings(self.study)
        self.pending = calendar.pending
        self.exclusions = tuple(calendar.plans.values())

    def _add(self, plan, events):
        end = min(self.study.partition.last_entry_ms, ict_windows(plan.day)["raids"].end_ms)
        item = Path(plan, end, reason=plan.reason)
        events.append(item)
        if not item.terminal:
            self.active[plan.day] = item

    def observe(self, pub: Publication) -> tuple[Path, ...]:
        event, events = pub.step.event, []
        q = event if type(event) is Quote and event.tradeable else None
        if q:
            self.quotes.append(q)
        if event.order == 1:
            for plan in self.exclusions:
                self._add(plan, events)
        self.hours.extend(b for b in pub.bars if b.frame == "H1")
        self.bars.extend(b for b in pub.bars if b.frame == "M5")
        proof = pub.step.final_before_ms
        for day, end in tuple(self.pending.items()):
            if proof is not None and proof >= end:
                plan = daily(day, self.study.sessions, self.study.holidays, tuple(self.bars))
                del self.pending[day]
                self._add(plan, events)
                if plan.side:
                    hit = touch(plan, self.quotes)
                    if hit:
                        events.append(self.active.pop(day).retire("target-spent", hit))

        for day, path in tuple(self.active.items()):
            if due(event, path.deadline_ms):
                if path.deadline_ms == self.study.partition.last_entry_ms:
                    reason = "entry-cutoff"
                else:
                    reason = "no-raid" if not path.breach else (
                        "no-recovery" if path.contact else "no-contact")
                item = path.retire(reason)
            else:
                item = self._observe(path, proof, q, events)
            if item is path:
                continue
            if not events or events[-1] is not item:
                events.append(item)
            if item.terminal:
                del self.active[day]
            else:
                self.active[day] = item
        return tuple(events)

    def _observe(self, path, proof, q, events):
        if path.selection is None:
            start = ict_windows(path.plan.day)["raids"].start_ms
            if q and q.source_bounds[0] < start <= q.source_bounds[1]:
                raise InputError("ambiguous-turtle-open")
            if (proof is None or proof < start) and (not q or q.source_ms < start):
                if q and touch(path.plan, (q,)):
                    return path.retire("target-spent", q)
                return path
            # The first in-window source quote also ends the ordered pre-open
            # bid prefix. It need not wait for the 08:25 bar's final proof.
            quotes = tuple(self.quotes)
            morning = freeze(path.plan, tuple(self.bars), quotes)
            picked = select(morning, tuple(self.hours), quotes)
            path = replace(path, stage="map", selection=picked, reason=picked.reason)
            events.append(path)
        if path.terminal or not q:
            return path
        return path.observe(q)
