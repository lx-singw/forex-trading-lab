"""A single-writer cursor over synthetic deliveries. Never sort or read ahead."""

from bisect import bisect_right
from dataclasses import dataclass

from .events import SYMBOLS, Clock, Event, EventKey, InputError, Quote, Watermark, integer
from .fingerprints import _digest, _event_digest, _snapshot

MAX_EVENTS = 4096
Frontiers = tuple[tuple[str, int | None], ...]


def _joint(frontiers: Frontiers) -> int | None:
    if any(until is None for _, until in frontiers):
        return None
    return min(until for _, until in frontiers if until is not None)


@dataclass(frozen=True, slots=True)
class Step:
    """An accepted event, the deadlines due first, and evidence known after delivery."""

    order: int
    event: Event
    due_ms: tuple[int, ...]
    watermarks: Frontiers
    final_before_ms: int | None
    prefix_digest: str


class Sequencer:
    """Accept immutable observations one at a time on a bounded invented clock.

    Quote and proof messages share each instrument's source cursor. The scheduler
    has its own cursor. All three use one proven local delivery order. State is
    terminal after a fault. Previously emitted evidence remains inspectable.
    """

    def __init__(self, *, symbols: tuple[str, ...] = ("EURUSD",), revision: int = 1,
                 segment: int = 1, deadlines_ms: tuple[int, ...] = (),
                 max_events: int = MAX_EVENTS):
        integer(revision, minimum=1)
        integer(segment, minimum=1)
        integer(max_events, minimum=1)
        if max_events > MAX_EVENTS:
            raise InputError("invalid-budget")
        if (type(symbols) is not tuple or not 1 <= len(symbols) <= len(SYMBOLS)
                or any(type(s) is not str or s not in SYMBOLS for s in symbols)
                or len(set(symbols)) != len(symbols)):
            raise InputError("invalid-streams")
        if type(deadlines_ms) is not tuple or len(deadlines_ms) > MAX_EVENTS:
            raise InputError("invalid-deadlines")
        for i, deadline in enumerate(deadlines_ms):
            integer(deadline)
            if i and deadlines_ms[i - 1] >= deadline:
                raise InputError("invalid-deadlines")

        self._revision = revision
        self._segment = segment
        self._limit = max_events
        self._deadlines = deadlines_ms
        self._next_due = 0
        self._frontiers = {s: None for s in sorted(symbols)}
        self._next = dict.fromkeys((*self._frontiers, "clock"), 1)
        self._seen: dict[EventKey, str] = {}
        self._last: dict[str, tuple[int, int, int]] = {}
        self._receipt_hi: int | None = None
        self._halted = False
        # Never seed a published prefix with the full tape or future schedule.
        self._prefix = _digest("start", ["invented", sorted(symbols), revision, segment])

    @property
    def count(self) -> int:
        return len(self._seen)

    @property
    def halted(self) -> bool:
        return self._halted

    @property
    def prefix_digest(self) -> str:
        return self._prefix

    @property
    def final_before_ms(self) -> int | None:
        return _joint(tuple(self._frontiers.items()))

    def push(self, event: Event) -> Step | None:
        """Return None only for an exact redelivery. A rejected event advances nothing."""
        if self._halted:
            raise InputError("halted")
        try:
            return self._accept(_snapshot(event))
        except InputError:
            self._halted = True
            raise

    def _accept(self, event: Event) -> Step | None:
        key = event.key
        digest = _event_digest(event)
        if key in self._seen:
            if self._seen[key] != digest:
                raise InputError("conflicting-identity")
            return None
        if self.count >= self._limit:
            raise InputError("event-budget")
        if not isinstance(event, Clock):
            if (event.symbol not in self._frontiers or event.revision != self._revision
                    or event.segment != self._segment):
                raise InputError("stream-mismatch")
        if event.seq != self._next[key.stream]:
            raise InputError("missing-sequence")
        if event.order != self.count + 1:
            raise InputError("delivery-order")

        lo, hi = event.receipt_bounds
        if self._receipt_hi is not None and lo < self._receipt_hi:
            raise InputError("receipt-inversion")
        # A deadline equal to the earliest supported receipt is already due.
        end = bisect_right(self._deadlines, lo, lo=self._next_due)
        if end < len(self._deadlines) and self._deadlines[end] <= hi:
            raise InputError("ambiguous-deadline")
        due = self._deadlines[self._next_due:end]

        updated = self._frontiers.copy()
        if isinstance(event, Quote):
            self._check_quote(event)
        elif isinstance(event, Watermark):
            prior = updated[event.symbol]
            if prior is not None and event.until_ms < prior:
                raise InputError("regressing-watermark")
            updated[event.symbol] = event.until_ms
        frontiers = tuple(updated.items())
        prefix = _digest("step", [self._prefix, digest, due, frontiers])
        step = Step(event.order, event, due, frontiers, _joint(frontiers), prefix)

        # Commit only after validating the whole event. No state shares a
        # mutable object with a caller's input or the returned observation.
        self._seen[key] = digest
        self._next[key.stream] += 1
        self._next_due = end
        self._receipt_hi = hi
        self._frontiers = updated
        self._prefix = prefix
        if isinstance(event, Quote):
            self._last[event.symbol] = event.source_bounds[1], event.bid, event.ask
        return step

    def _check_quote(self, event: Quote) -> None:
        lower = event.source_bounds[0]
        proof = self._frontiers[event.symbol]
        if proof is not None and lower < proof:
            raise InputError("late-after-watermark")
        prior = self._last.get(event.symbol)
        if prior is None:
            if not (event.bid_updated and event.ask_updated):
                raise InputError("missing-initial-side")
            return
        last_upper, bid, ask = prior
        if lower < last_upper:
            raise InputError("source-inversion")
        if ((not event.bid_updated and bid != event.bid)
                or (not event.ask_updated and ask != event.ask)):
            raise InputError("unflagged-change")
