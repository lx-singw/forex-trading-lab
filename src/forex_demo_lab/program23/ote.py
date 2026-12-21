"""S15 New York morning opportunities shared by ICT-B and its midpoint control."""

from dataclasses import dataclass, field
from datetime import date, timedelta

from .bars import Bar, Publication
from .civil import NY, eligible, ict_windows, local_at
from .cutoffs import bar_deadline, due
from .events import InputError, Quote
from .evidence import digest
from .ict_morning import Leg, Morning, evaluate, freeze
from .ict_plan import Gap, Plan, daily, gap, touch
from .intents import Signal
from .silver import Study


POLICIES = ("ICT-B", "ICT-B50-ICT")


@dataclass(frozen=True, slots=True)
class Decision:
    morning: Morning
    leg: Leg | None
    reason: str

    @property
    def number(self):
        return self.morning.plan.day.toordinal()

    @property
    def key(self):
        return digest(("P23-G0.1/ICT-morning", self.morning))

    def price(self, policy):
        if policy not in POLICIES:
            raise InputError("invalid-ote-policy")
        if self.leg is None:
            return None
        return self.leg.ote if policy == "ICT-B" else self.leg.midpoint

    def proposal(self, policy):
        price = self.price(policy)
        if self.reason or not price or price.reason:
            return None
        plan = self.morning.plan
        m = self.leg.m
        return Signal(self.number, plan.side, self.leg.u, plan.target, bar_deadline(policy, m),
                      limit=price.limit, parent_ms=plan.published_ms, watch_ms=m.end_ms, frame="M5")


@dataclass(frozen=True, slots=True)
class Successor:
    """Later diagnostic only. The two retracement candidates committed at M."""

    number: int
    n: Bar
    area: Gap | None


@dataclass(frozen=True, slots=True)
class Target:
    day: date
    quote: Quote


@dataclass(slots=True)
class Mornings:
    study: Study
    bars: list[Bar] = field(default_factory=list)
    quotes: list[Quote] = field(default_factory=list)
    pending: dict[date, int] = field(default_factory=dict)
    plans: dict[date, Plan] = field(default_factory=dict)
    maps: dict[date, Morning] = field(default_factory=dict)
    spent: dict[date, Quote] = field(default_factory=dict)
    done: set[date] = field(default_factory=set)
    successors: dict[int, int] = field(default_factory=dict)

    def __post_init__(self):
        s = self.study
        dates = sorted([d.day for d in s.sessions] + list(s.holidays))
        for day in dates:
            w = ict_windows(day)
            ref = w["reference"]
            if (ref.start_ms < s.funded_ms and day.weekday() and day not in s.holidays
                    and day - timedelta(days=1) not in s.holidays):
                self.plans[day] = Plan(day, ref.start_ms, ref.end_ms, w["exit"].end_ms,
                                       "outside-partition")
            elif not eligible(day, s.sessions, NY):
                self.plans[day] = daily(day, s.sessions, s.holidays, ())
            else:
                self.pending[day] = ref.end_ms

    def _visit(self, plan, quotes, events):
        if plan.side and plan.day not in self.spent:
            q = touch(plan, quotes)
            if q:
                self.spent[plan.day] = q
                events.append(Target(plan.day, q))

    def _decision(self, morning, leg, reason, events):
        events.append(Decision(morning, leg, reason))
        self.done.add(morning.plan.day)

    def _bar(self, b, event, events):
        self.bars.append(b)
        if b.start_ms in self.successors:
            number = self.successors.pop(b.start_ms)
            events.append(Successor(number, b, gap(tuple(self.bars[-3:]))))
        day = local_at(b.start_ms, NY).date()
        plan = self.plans.get(day)
        if not plan or not plan.side or day in self.done:
            return
        window = ict_windows(day)["raids"]
        if b.end_ms < window.start_ms:
            return
        if day not in self.maps:
            # Wait for complete pre-open raw evidence. freeze separately
            # enforces the strict publication cutoff on individual pivots.
            morning = freeze(plan, tuple(self.bars), tuple(self.quotes))
            self.maps[day] = morning
            events.append(morning)
            if morning.reason:
                self._decision(morning, None, morning.reason, events)
                return
        if b.start_ms < window.start_ms:
            return
        morning = self.maps[day]
        leg = evaluate(morning, tuple(self.bars), tuple(self.quotes))
        if leg:
            end = min(self.study.partition.last_entry_ms, bar_deadline("ICT-B", b))
            reason = leg.reason
            if not reason:
                if day in self.spent and not due(self.spent[day], end):
                    reason = "target-spent"
                elif due(event, end):
                    reason = "deadline"
            self._decision(morning, leg, reason, events)
            self.successors[b.end_ms] = day.toordinal()
        elif b.end_ms >= window.end_ms:
            self._decision(morning, None, "no-break", events)

    def observe(self, pub: Publication):
        event = pub.step.event
        events = list(self.plans.values()) if event.order == 1 else []
        if type(event) is Quote and event.tradeable:
            self.quotes.append(event)
            for plan in self.plans.values():
                self._visit(plan, (event,), events)
        for b in pub.bars:
            if b.frame != "M5":
                continue
            self._bar(b, event, events)
            # A batch can span an entire date. Release the plan on the
            # reference close, before admitting any later opportunity bars.
            for day, end in tuple(self.pending.items()):
                if b.end_ms == end:
                    plan = daily(day, self.study.sessions, self.study.holidays, tuple(self.bars))
                    self.plans[day] = plan
                    events.append(plan)
                    self._visit(plan, self.quotes, events)
                    del self.pending[day]
        return tuple(events)
