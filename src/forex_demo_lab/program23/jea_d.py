"""P23-S13. JEA-D synthetic weekly plan, H4 turn and first hourly retest."""

from dataclasses import dataclass, fields, replace

from .bars import Bar
from .chart import Chart
from .checkpoint import _verify_transition
from .cutoffs import bar_deadline, due
from .events import Event, InputError, Quote
from .evidence import digest
from .fingerprints import _snapshot as snapshot_event
from .funding import _snapshot
from .grids import WIDTHS, build_grids
from .intents import Result, Signal
from .jea_a import Panel
from .jea_turn import broken, freeze
from .jea_week import Review, select
from .journal import RecoveryError
from .pivots import PivotCheck
from .simulation import Simulator


_HOUR, _FOUR = WIDTHS["H1"], WIDTHS["H4"]
_FRAMES = ("W1", "D1", "H4", "H1")


def _ceil_hour(ms):
    return -(-ms // _HOUR) * _HOUR


@dataclass(frozen=True, slots=True)
class Watch:
    review: Review
    stage: str = "monitor"
    contact: Quote | None = None
    pivots: tuple[PivotCheck, ...] = ()
    turn: Bar | None = None
    hold: Bar | None = None
    reason: str = ""

    @property
    def sign(self):
        return 1 if self.review.origin.side == "buy" else -1

    @property
    def k(self):
        return self.pivots[-1].level

    @property
    def start_ms(self):
        return self.contact.source_ms // _FOUR * _FOUR


@dataclass(frozen=True, slots=True)
class Receipt:
    funded: bool
    reviews: tuple[Review, ...]
    events: tuple[Watch, ...]
    execution: Result

    @property
    def update(self):
        return self.execution.update


class _MarketSignal(Signal):
    """D watches the unslipped chart stop Y ± 1, including proof lag."""

    __slots__ = ()

    def veto(self, policy, quote, *, resting):
        if quote.bid == self.anchor:
            return ""
        return super().veto(policy, quote, resting=resting)


class _MarketSimulator(Simulator):
    def _schedule(self, signal, publication):
        # Keep the original far edge for S08 translated pricing. Apply D's
        # strict crossing rule both retrospectively and while waiting.
        internal = _MarketSignal(**{f.name: getattr(signal, f.name) for f in fields(signal)})
        return super()._schedule(internal, publication)


class Swing:
    """A weekly review may replace a watch, never an existing position."""

    def __init__(self, panel: Panel, profile: str, holidays=()):
        if type(panel) is not Panel:
            raise InputError("invalid-panel")
        self._panel = panel = _snapshot(panel)
        self._profile = profile
        params = dict(known_ms=panel.known_ms, max_gap_ms=panel.max_gap_ms,
                      frames=_FRAMES, sessions=panel.sessions, holidays=holidays)
        self._chart = Chart(**params)
        self._sim = _MarketSimulator("JEA-D", profile, partition=panel.partition, **params)
        grid, _ = build_grids(panel.sessions, _FRAMES, panel.known_ms, holidays)
        weeks = [b for b in grid if b.frame == "W1"]
        self._next = {a.end_ms: b for a, b in zip(weeks, weeks[1:])}
        self._full = {(b.frame, b.start_ms) for b in grid if not b.exclusion}
        self._breaks = tuple(a.end_ms for a, b in zip(panel.sessions, panel.sessions[1:])
                             if a.end_ms < b.start_ms)
        self._weeks: list[Bar] = []
        self._days: list[Bar] = []
        self._four: list[Bar] = []
        self._quotes: list[Quote] = []
        self._watch: Watch | None = None
        self._halted = self._finished = False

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
        return digest({**vars(self), "_sim": vars(self._sim)})

    def _record(self, events, stage, reason="", **changes):
        note = replace(self._watch, stage=stage, reason=reason, **changes)
        events.append(note)
        self._watch = None if stage == "retire" else note

    def _first_hour(self, w, published_ms):
        # A scheduled short session can remove several UTC grid slots.
        lower = _ceil_hour(published_ms)
        end = w.review.following.end_ms
        return next((t for t in range(lower, end, _HOUR) if ("H1", t) in self._full), end)

    def _count(self, frame, first, last):
        return sum((frame, t) in self._full for t in range(first, last + 1, WIDTHS[frame]))

    def _review(self, bars, events):
        reviews = []
        self._days.extend(b for b in bars if b.frame == "D1")
        for w in bars:
            if w.frame != "W1":
                continue
            self._weeks.append(w)
            days = tuple(d for d in self._days if d.end_ms <= w.end_ms)
            review = select(tuple(self._weeks), days, self._quotes,
                            self._next.get(w.end_ms), self._panel.funded_ms)
            reviews.append(review)
            if not review.reason:
                self._watch = Watch(review)
                events.append(self._watch)
        return tuple(reviews)

    def _quote(self, q, events):
        w = self._watch
        if not w or w.stage == "hold" or q.source_bounds[1] < w.review.following.start_ms:
            return
        z = w.review.origin
        if (q.bid - w.review.target.near) * w.sign >= 0:
            self._record(events, "retire", "target-spent")
        elif w.stage == "monitor" and (q.bid - z.near) * w.sign <= 0:
            start = q.source_ms // _FOUR * _FOUR
            pair = freeze(tuple(self._four), start, z.side)
            if (q.bid - z.far) * w.sign < 0:
                self._record(events, "retire", "jump-through", contact=q)
            elif ("H4", start) not in self._full:
                self._record(events, "retire", "partial-contact", contact=q)
            elif not pair or (pair[-1].level - z.near) * w.sign <= 0:
                self._record(events, "retire", "no-pair", contact=q)
            else:
                self._record(events, "contact", contact=q, pivots=pair)
        elif (w.turn and q.source_ms < self._first_hour(w, w.turn.published_ms)
              and (q.bid - w.k) * w.sign <= 0):
            self._record(events, "retire", "missed-retest")

    def _four_hour(self, b, events):
        w = self._watch
        if w.stage != "contact" or b.start_ms < w.start_ms:
            return
        elapsed = self._count("H4", w.start_ms + _FOUR, b.start_ms)
        if not elapsed and broken(tuple(self._four[:-1]), w.pivots[-1], w.review.origin.side):
            self._record(events, "retire", "broken-k")
        elif (b.close - w.k) * w.sign > 0 and elapsed <= 6:
            if not elapsed:
                self._record(events, "retire", "contact-break")
                return
            first = self._first_hour(w, b.published_ms)
            if first != self._first_hour(w, b.earliest_ms):
                raise InputError("ambiguous-retest-start")
            self._record(events, "turn", turn=b)
            if any(b.end_ms <= q.source_ms < first and (q.bid - w.k) * w.sign <= 0
                   for q in self._quotes):
                self._record(events, "retire", "missed-retest")
        elif elapsed >= 6:
            self._record(events, "retire", "turn-expired")

    def _hour(self, b, events):
        w = self._watch
        if w.stage != "turn":
            return
        first = self._first_hour(w, w.turn.published_ms)
        if b.start_ms < first:
            return
        hour = self._count("H1", first, b.start_ms)
        touched = b.low if w.sign == 1 else b.high
        if hour <= 4 and (touched - w.k) * w.sign <= 0:
            if (b.close - w.k) * w.sign <= 0:
                self._record(events, "retire", "failed-hold", hold=b)
            elif ("H1", b.end_ms) not in self._full:
                self._record(events, "retire", "no-next-hour", hold=b)
            else:
                self._record(events, "hold", hold=b)
        elif hour >= 4:
            self._record(events, "retire", "retest-expired")

    def _bars(self, bars, events):
        for b in bars:
            if b.frame == "H4":
                self._four.append(b)
            w = self._watch
            if not w or b.start_ms < w.review.following.start_ms:
                continue
            if b.frame == "D1" and (b.close - w.review.protected.level) * w.sign < 0:
                self._record(events, "retire", "lost-weekly-pivot")
            elif b.frame == "H4":
                if (b.close - w.review.origin.far) * w.sign < 0:
                    self._record(events, "retire", "daily-edge")
                else:
                    self._four_hour(b, events)
            elif b.frame == "H1":
                self._hour(b, events)

    def _signal(self):
        w = self._watch
        r = w.review
        deadline = bar_deadline("JEA-D", w.hold, weekly_close_ms=r.following.end_ms)
        end = min([deadline] + [t for t in self._breaks if t >= w.hold.end_ms])
        return Signal(r.number, r.origin.side, r.origin.far, r.target.near, end,
                      watch_ms=w.hold.end_ms, parent_ms=r.published_ms, frame="H1")

    def push(self, event: Event) -> Receipt | None:
        if self.halted or self._finished:
            raise InputError("inactive-swing")
        try:
            return _snapshot(self._deliver(snapshot_event(event)))
        except (InputError, RecoveryError):
            self._halted = True
            raise

    def _deliver(self, event):
        prior, before = self.active, self.state
        partition = self._panel.partition
        if before.held and due(event, partition.end_ms):
            result = self._sim.push(event)
            _verify_transition(self._sim, result, before, prior, self._profile)
            return Receipt(True, (), (), result)
        publication = self._chart.push(event)
        if publication is None:
            return None
        event = publication.step.event
        funded = due(event, self._panel.funded_ms)
        events = []
        w = self._watch
        if w and due(event, min(partition.last_entry_ms, w.review.following.end_ms)):
            self._record(events, "retire", "deadline")
        q = event if type(event) is Quote and event.tradeable else None
        if q:
            self._quotes.append(q)
            self._quote(q, events)
        reviews = self._review(publication.bars, events)
        self._bars(publication.bars, events)
        signals = ()
        veto = False
        if before.waiting:
            expiry = min(prior.signal.expires_ms, prior.liquidate_ms, partition.last_entry_ms)
            # Test k only at the attempted market decision. Hard expiry and
            # already-observed stop/target breaches precede readiness in S08.
            veto = bool(q and not due(q, expiry) and not publication.closures
                        and not prior.signal.veto("JEA-D", q, resting=False)
                        and (q.bid - w.k) * w.sign <= 0 and q.ready_after(prior.ready_ms))
        elif self._watch and self._watch.stage == "hold":
            signals = (self._signal(),)
        invalid = bool(before.waiting and self._watch is None)
        result = self._sim.push(event, signals=signals, price_veto=veto, invalidated=invalid)
        if result.publication != publication:
            raise InputError("divergent-publication")
        _verify_transition(self._sim, result, before, prior, self._profile)
        if self._watch and self._watch.stage == "hold" and not result.update.state.waiting:
            self._watch = None
        return Receipt(funded, reviews, tuple(events), result)

    def finish(self):
        if self.halted or self._finished:
            raise InputError("inactive-swing")
        try:
            self._chart.require_complete()
            self._sim.require_complete()
            self._finished = True
            return self.state
        except InputError:
            self._halted = True
            raise
