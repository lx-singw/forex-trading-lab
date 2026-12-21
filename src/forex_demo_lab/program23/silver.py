"""Causal ICT-C and C+1h on the bounded, invented P23 simulator."""

from dataclasses import dataclass
from datetime import date

from .bars import Bar
from .chart import Chart
from .checkpoint import _verify_transition
from .civil import NY, Session, Window, eligible, ict_windows, local_at
from .cutoffs import Partition, bar_deadline, due
from .events import Event, InputError, Quote, integer
from .evidence import digest
from .fingerprints import _snapshot as snapshot_event
from .funding import _snapshot
from .ict_plan import Gap, Plan, daily, gap, touch
from .intents import Result, Signal
from .journal import RecoveryError
from .simulation import Simulator


POLICIES = ("ICT-C", "ICT-C+1h")


@dataclass(frozen=True, slots=True)
class Study:
    sessions: tuple[Session, ...]
    known_ms: int
    funded_ms: int
    partition: Partition
    holidays: tuple[date, ...] = ()
    max_gap_ms: int | None = None

    def __post_init__(self):
        integer(self.funded_ms)
        if (type(self.sessions) is not tuple or not self.sessions
                or any(type(s) is not Session for s in self.sessions)
                or type(self.partition) is not Partition
                or not self.sessions[0].start_ms <= self.funded_ms < self.partition.last_entry_ms):
            raise InputError("invalid-ict-study")


def hours(day: date, policy: str) -> tuple[Window, ...]:
    if type(policy) is not str or policy not in POLICIES:
        raise InputError("invalid-silver-policy")
    prefix = policy.removeprefix("ICT-") + "-"
    return tuple(w for name, w in ict_windows(day).items() if name.startswith(prefix))


@dataclass(frozen=True, slots=True)
class Attempt:
    policy: str
    window: Window
    plan: Plan
    gap: Gap
    vetoes: tuple[str, ...]

    @property
    def key(self):
        return digest(("P23-G0.1", self.policy, self.window, self.plan.key, self.gap.key))

    @property
    def number(self):
        # One symbol, one grid, one terminal candle per origin within this book.
        return self.gap.bars[-1].slot + 1

    @property
    def deadline_ms(self):
        return self.window.end_ms

    @property
    def chart_room(self):
        return (self.plan.target - self.gap.near) * (1 if self.gap.side == "buy" else -1)

    def proposal(self):
        return Signal(self.number, self.gap.side, self.gap.anchor, self.plan.target,
                      self.deadline_ms, limit=self.gap.near, parent_ms=self.plan.published_ms,
                      watch_ms=self.gap.end_ms, frame="M5")


@dataclass(frozen=True, slots=True)
class Room:
    """Freeze the executable geometry on the first actionable quote only."""

    number: int
    quote: Quote
    stop: int
    objective: int
    distance: int
    reward: int


def _room(policy, prior, q, event, partition):
    if (prior is None or prior.terms or q is None
            or due(event, min(prior.signal.expires_ms, partition.last_entry_ms, prior.liquidate_ms))
            or prior.signal.veto(policy, q, resting=False) or not q.ready_after(prior.ready_ms)):
        return None
    s = prior.signal
    extra = q.ask - q.bid if s.side == "sell" else 0
    stop = s.anchor - s.sign + extra
    target = s.target + extra
    return Room(s.origin, q, stop, target, (s.limit - stop) * s.sign, (target - s.limit) * s.sign)


@dataclass(frozen=True, slots=True)
class Receipt:
    funded: bool
    plans: tuple[Plan, ...]
    touches: tuple[tuple[date, Quote], ...]
    ignored: tuple[tuple[Gap, str], ...]
    attempts: tuple[Attempt, ...]
    room: Room | None
    execution: Result

    @property
    def update(self):
        return self.execution.update


class Silver:
    """One independent account. No supplied bias, gap, signal, quantity or fill."""

    def __init__(self, study: Study, policy: str = "ICT-C", profile: str = "base"):
        if type(study) is not Study or type(policy) is not str or policy not in POLICIES:
            raise InputError("invalid-silver-setup")
        self._study = study = _snapshot(study)
        self._policy, self._profile = policy, profile
        params = dict(sessions=study.sessions, frames=("D1", "M5"), known_ms=study.known_ms,
                      holidays=study.holidays, max_gap_ms=study.max_gap_ms)
        self._chart = Chart(**params)
        self._sim = Simulator(policy, profile, partition=study.partition, **params)
        self._bars: list[Bar] = []
        self._quotes: list[Quote] = []
        self._plans: dict[date, Plan] = {}
        self._pending = {}
        self._touched = {}
        self._reached = set()
        self._claimed = set()
        self._finished = self._halted = False
        self._dates = tuple(sorted([s.day for s in study.sessions] + list(study.holidays)))
        self._hours = {day: hours(day, policy) for day in self._dates}
        for day in self._dates:
            w = ict_windows(day)
            ref = w["reference"]
            if ref.start_ms < study.funded_ms and day.weekday() and not (
                    day in study.holidays or ref.start.date() in study.holidays):
                # A prior candle imported as context cannot fund a new ICT plan.
                self._plans[day] = Plan(day, ref.start_ms, ref.end_ms, w["exit"].end_ms,
                                        "outside-partition")
            elif not eligible(day, study.sessions, NY):
                self._plans[day] = daily(day, study.sessions, study.holidays, ())
            else:
                self._pending[day] = ref.end_ms

    @property
    def state(self):
        return self._sim.state

    @property
    def active(self):
        return self._sim.active

    @property
    def halted(self):
        return self._halted or self._sim.halted

    def fingerprint(self):
        return digest(vars(self))

    def _publish(self, publication):
        study = self._study
        new = list(self._plans.values()) if publication.step.order == 1 else []
        self._bars.extend(b for b in publication.bars if b.frame == "M5")
        frontier = publication.step.final_before_ms
        for day, end in tuple(self._pending.items()):
            if frontier is not None and frontier >= end:
                plan = daily(day, study.sessions, study.holidays, tuple(self._bars))
                self._plans[day] = plan
                new.append(plan)
                del self._pending[day]
        return tuple(new)

    def _visits(self, new, q):
        for day, plan in self._plans.items():
            if plan.side and day not in self._touched and (q or plan in new):
                hit = touch(plan, self._quotes if plan in new else (q,))
                if hit:
                    self._touched[day] = hit
                    yield day, hit

    def _scan(self, publication, start, before):
        attempts, ignored = [], []
        for i in range(start, len(self._bars)):
            b = self._bars[i]
            day = local_at(b.start_ms, NY).date()
            plan = self._plans.get(day)
            if not plan or not plan.side:
                continue
            span = next((w for w in self._hours[day] if w.start_ms <= b.start_ms < w.end_ms), None)
            if not span:
                continue
            area = gap(tuple(self._bars[max(0, i-2):i+1]))
            if not area:
                continue
            if area.bars[0].start_ms < span.start_ms:
                ignored.append((area, "straddled"))
            elif area.side != plan.side:
                ignored.append((area, "opposite"))
            elif span.start_ms in self._claimed:
                ignored.append((area, "already-selected"))
            else:
                # Spend before timing, room and account checks. A batched
                # proof can contain a better-looking successor to a veto.
                self._claimed.add(span.start_ms)
                deadline = bar_deadline(self._policy, b)
                if deadline != span.end_ms:
                    raise InputError("divergent-hour")
                event = publication.step.event
                sign = 1 if area.side == "buy" else -1
                checks = (("deadline", due(event, min(deadline, self._study.partition.last_entry_ms))),
                          ("target-spent", day in self._touched or day in self._reached),
                          ("chart-room", (plan.target - area.near) * sign < 150),
                          ("busy", before.occupied))
                attempts.append(Attempt(self._policy, span, plan, area,
                                        tuple(k for k, veto in checks if veto)))
        return tuple(attempts), tuple(ignored)

    def push(self, event: Event) -> Receipt | None:
        if self.halted or self._finished:
            raise InputError("inactive-silver")
        try:
            return _snapshot(self._deliver(snapshot_event(event)))
        except (InputError, RecoveryError):
            self._halted = True
            raise

    def _deliver(self, event):
        prior, before = self.active, self.state
        if before.held and due(event, prior.end_ms):
            # S08 supplies the missed local or partition deadline clock.
            # Never admit the quote at or beyond that deadline into the chart.
            result = self._sim.push(event)
            _verify_transition(self._sim, result, before, prior, self._profile)
            return Receipt(True, (), (), (), (), None, result)
        pub = self._chart.push(event)
        if pub is None:
            return None
        event = pub.step.event
        funded = due(event, self._study.funded_ms)
        q = event if type(event) is Quote and event.tradeable else None
        if q:
            self._quotes.append(q)
        start = len(self._bars)
        new = self._publish(pub)
        touches = tuple(self._visits(new, q))
        attempts, ignored = self._scan(pub, start, before)
        signals = tuple(a.proposal() for a in attempts if not a.vetoes)
        room = _room(self._policy, prior, q, event, self._study.partition)
        result = self._sim.push(event, signals=signals)
        if result.publication != pub:
            raise InputError("divergent-publication")
        _verify_transition(self._sim, result, before, prior, self._profile)
        if any(f.kind == "target" for f in result.fills):
            # A narrowing spread can settle a short before bid reaches T.
            self._reached.add(local_at(prior.signal.expires_ms, NY).date())
        if room and result.active:
            terms = result.active.terms
            if not terms or (terms.plan.stop, terms.target) != (room.stop, room.objective):
                raise InputError("divergent-room")
        return Receipt(funded, new, touches, ignored, attempts, room, result)

    def finish(self):
        if self.halted or self._finished:
            raise InputError("inactive-silver")
        try:
            self._chart.require_complete()
            self._sim.require_complete()
            if self._pending or self.state.carry:
                raise InputError("incomplete-ict-day")
            self._finished = True
            return self.state
        except InputError:
            self._halted = True
            raise
