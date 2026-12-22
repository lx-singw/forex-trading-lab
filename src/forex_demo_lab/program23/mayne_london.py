"""S18. First London breach, same-bar reclaim and independent confirmation."""

from dataclasses import dataclass, field, replace
from datetime import date, timedelta
from fractions import Fraction

from .bars import Bar, Publication
from .civil import LONDON, eligible, london_windows
from .cutoffs import bar_deadline, due
from .events import InputError, Quote
from .evidence import digest
from .grids import WIDTHS
from .intents import Signal
from .silver import Study


POLICIES = ("TM-E", "TM-E0")
_DAY = timedelta(days=1)
_WIDTH = WIDTHS["M15"]


@dataclass(frozen=True, slots=True)
class Span:
    day: date
    start_ms: int
    end_ms: int


@dataclass(frozen=True, slots=True)
class Range:
    span: Span
    low: int
    high: int
    last: Bar

    @property
    def width(self):
        return self.high - self.low


def _range(span, bars):
    """Each scheduled quarter must have its own complete S06 publication."""
    group = [bars.get(t) for t in range(span.start_ms, span.end_ms, _WIDTH)]
    if (not group or any(not b or b.frame != "M15" or b.symbol != "EURUSD"
                         or b.start_ms != span.start_ms + i * _WIDTH
                         or b.end_ms != b.start_ms + _WIDTH
                         or b.slot != group[0].slot + i
                         or b.definition_digest != group[0].definition_digest
                         for i, b in enumerate(group)) or group[-1].end_ms != span.end_ms):
        raise InputError("incomplete-london-range")
    return Range(span, min(b.low for b in group), max(b.high for b in group), group[-1])


@dataclass(frozen=True, slots=True)
class Path:
    day: date
    opening: Span
    cutoff_ms: int
    stage: str = "plan"
    reason: str = ""
    history: tuple[Range, ...] = ()
    box: Range | None = None
    median: Fraction | None = None
    side: str | None = None
    breach: Quote | None = None
    reclaim: Bar | None = None
    turn: Bar | None = None
    witness: Quote | None = None
    early_reason: str = ""

    @property
    def key(self):
        return digest(("P23-G0.1/TM-E", self.day))

    @property
    def number(self):
        return self.day.toordinal()

    @property
    def terminal(self):
        return bool(self.reason or self.turn)

    @property
    def sign(self):
        return 1 if self.side == "buy" else -1

    @property
    def near(self):
        return self.box.low if self.sign == 1 else self.box.high

    @property
    def target(self):
        return self.box.high if self.sign == 1 else self.box.low

    @property
    def breach_start_ms(self):
        # The S06 chart rejects source uncertainty across an M15 boundary.
        return self.breach.source_ms // _WIDTH * _WIDTH

    def skip(self, policy):
        """A later missed turn cannot erase the earlier control proposal."""
        if policy == "TM-E0" and self.reclaim:
            return self.early_reason
        return self.reason

    def retire(self, reason, witness=None):
        return replace(self, stage="retire", reason=reason, witness=witness)

    def freeze(self, prior, bars):
        history = tuple(_range(span, bars) for span in prior)
        last = history[-1]
        pos = 3 * (last.last.close - last.low)
        side = "buy" if pos > 2 * last.width else "sell" if pos < last.width else None
        box = _range(self.opening, bars)
        widths = sorted(r.width for r in history)
        median = Fraction(widths[9] + widths[10], 2)
        reason = ""
        if not side:
            reason = "neutral"
        elif not box.width:
            reason = "flat-range"
        elif 2 * box.width > median:
            reason = "wide-range"
        return replace(self, stage="map", history=history, median=median,
                       side=side, box=box, reason=reason)

    def proposal(self, policy):
        if self.skip(policy) or (policy, self.stage) not in (
                ("TM-E0", "reclaim"), ("TM-E", "turn")):
            return None
        signal_bar = self.reclaim if policy == "TM-E0" else self.turn
        anchor = self.reclaim.low if self.sign == 1 else self.reclaim.high
        expiry = min(self.cutoff_ms, bar_deadline(policy, signal_bar))
        return Signal(self.number, self.side, anchor, self.target, expiry,
                      parent_ms=self.reclaim.published_ms, center_ms=self.reclaim.start_ms,
                      watch_ms=self.reclaim.end_ms, frame="M15")

    def veto(self, policy, q):
        if (q.bid - self.target) * self.sign >= 0:
            return "target-spent"
        return "retested-near" if (q.bid - self.near) * self.sign <= 0 else ""

    def on_quote(self, q):
        if self.breach and q.source_ms >= self.breach_start_ms + _WIDTH:
            # Strictly inside from S end, including bids observed while the
            # proof of S or either subsequent candle is still in flight.
            reason = self.veto("TM-E", q)
            return self.retire(reason, q) if reason else self
        if (q.bid - self.target) * self.sign >= 0:
            return self.retire("both-edges" if self.breach else "target-spent", q)
        if self.breach or (q.bid - self.near) * self.sign >= 0:
            return self
        first = replace(self, stage="breach", breach=q)
        # A delayed bid from before publication still consumes the first
        # breach. Neither clock can backdate that event into a usable setup.
        if (self.box.last.order >= q.order
                or not self.box.last.known_before(q.source_bounds[1])
                or not q.ready_after(self.box.last.published_ms)):
            return first.retire("breach-before-proof", q)
        return first

    def on_bar(self, b, event):
        if not self.breach or b.start_ms < self.breach_start_ms:
            return self
        if not self.reclaim:
            if b.start_ms != self.breach_start_ms:
                raise InputError("missing-london-reclaim")
            if not self.box.low < b.close < self.box.high:
                return self.retire("outside-close")
            # A late proof can close E0's decision bucket without ruling
            # out a later, independently timely turn on the E account.
            late = due(event, bar_deadline("TM-E0", b))
            return replace(self, stage="reclaim", reclaim=b,
                           early_reason="late-reclaim" if late else "")
        index = b.slot - self.reclaim.slot
        if index not in (1, 2) or b.start_ms != self.reclaim.start_ms + index * _WIDTH:
            raise InputError("missing-london-turn")
        edge = self.reclaim.high if self.sign == 1 else self.reclaim.low
        if (b.close - edge) * self.sign > 0:
            if due(event, bar_deadline("TM-E", b)):
                return self.retire("late-turn")
            return replace(self, stage="turn", turn=b)
        return self.retire("no-turn") if index == 2 else self


@dataclass(slots=True)
class Register:
    study: Study
    plans: list[Path] = field(default_factory=list)
    history: dict[date, tuple[Span, ...]] = field(default_factory=dict)
    pending: dict[date, Path] = field(default_factory=dict)
    bars: dict[int, Bar] = field(default_factory=dict)
    awaiting: dict[date, list[Quote]] = field(default_factory=dict)

    def __post_init__(self):
        days = {s.day: s for s in self.study.sessions}
        prior = []
        for day in sorted((*days, *self.study.holidays)):
            windows = london_windows(day)
            opening = windows["range"]
            span = Span(day, opening.start_ms, opening.end_ms)
            cutoff = min(windows["attempt"].end_ms, self.study.partition.last_entry_ms)
            if opening.start_ms < self.study.funded_ms:
                reason = "before-funding"
            elif not day.weekday():
                reason = "monday"
            elif not eligible(day, self.study.sessions, LONDON):
                reason = "exceptional-calendar"
            elif cutoff <= opening.end_ms:
                reason = "entry-cutoff"
            elif len(prior) < 20 or prior[-1].day != day - _DAY:
                reason = "insufficient-history"
            else:
                reason = ""
                self.history[day] = tuple(prior[-20:])
                self.awaiting[day] = []
            path = Path(day, span, cutoff, reason=reason)
            self.plans.append(path)
            if not reason:
                self.pending[day] = path

            # Regular Friday ends at the NY weekly close. Other complete
            # London days continue across the NY venue roll to local midnight.
            s, following = days.get(day), days.get(day + _DAY)
            if not s or not s.regular or s.start_ms > span.start_ms:
                continue
            end = s.end_ms
            if day.weekday() != 4:
                end = london_windows(day + _DAY)["range"].start_ms
                if not following or s.end_ms != following.start_ms or following.end_ms < end:
                    continue
            prior.append(Span(day, span.start_ms, end))

    def observe(self, pub: Publication) -> tuple[Path, ...]:
        event = pub.step.event
        changes = list(self.plans) if event.order == 1 else []
        released = tuple(b for b in pub.bars if b.frame == "M15")
        self.bars.update((b.start_ms, b) for b in released)
        for day, old in tuple(self.pending.items()):
            path = old
            if due(event, path.cutoff_ms):
                if path.cutoff_ms == self.study.partition.last_entry_ms:
                    reason = "entry-cutoff"
                elif path.reclaim:
                    reason = "late-turn"
                elif path.breach:
                    reason = "late-reclaim"
                else:
                    reason = "no-breach" if path.box else "late-range"
                path = path.retire(reason)
            elif type(event) is Quote and event.tradeable and event.source_ms >= path.opening.end_ms:
                if path.box:
                    path = path.on_quote(event)
                else:
                    self.awaiting[day].append(event)
            elif released:
                if not path.box and released[-1].end_ms >= path.opening.end_ms:
                    path = path.freeze(self.history[day], self.bars)
                    changes.append(path)
                    for q in self.awaiting.pop(day):
                        if path.terminal:
                            break
                        path = path.on_quote(q)
                for b in released:
                    if path.terminal:
                        break
                    path = path.on_bar(b, event)
                    if path.stage == "reclaim" and b == path.reclaim:
                        changes.append(path)
            if path is old:
                continue
            if not changes or changes[-1] is not path:
                changes.append(path)
            if path.terminal:
                self.pending.pop(day)
                self.awaiting.pop(day, None)
            else:
                self.pending[day] = path
        return tuple(changes)

    def require_complete(self):
        if self.pending or self.awaiting:
            raise InputError("incomplete-london")
