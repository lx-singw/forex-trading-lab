"""Single-writer multi-grid chart builder, restricted to invented S05 deliveries."""

from bisect import bisect_left, bisect_right
from dataclasses import replace
from datetime import date
from operator import attrgetter

from .bars import FRAMES, Bar, Exclusion, Publication
from .civil import Session, TZDB
from .events import Event, InputError, Quote, Watermark, integer
from .fingerprints import _digest
from .grids import WIDTHS, Bucket, build_grids
from .sequence import Sequencer


def _aggregate(bucket: Bucket, quotes: list[Quote], proof: Watermark, prefix: str,
               definition: str) -> Bar:
    """Select the half-open source slice *after* evidence of completeness."""
    left = bisect_left(quotes, bucket.start_ms, key=attrgetter("source_ms"))
    right = bisect_left(quotes, bucket.end_ms, key=attrgetter("source_ms"))
    if left == right:
        raise InputError("empty-open-bucket")
    members = quotes[left:right]
    # min/max retain the first identity on ties. Later touches remain in the tape.
    high = max(members, key=attrgetter("bid"))
    low = min(members, key=attrgetter("bid"))
    quarters = 0
    if bucket.frame == "H4":
        quarters = len({q.source_ms // WIDTHS["M15"] for q in members})
    earliest, latest = proof.receipt_bounds
    return Bar(symbol=proof.symbol, frame=bucket.frame, slot=bucket.slot,
               start_ms=bucket.start_ms, end_ms=bucket.end_ms,
               open=members[0].bid, high=high.bid, low=low.bid, close=members[-1].bid,
               published_from_ms=earliest, published_ms=latest, order=proof.order,
               count=len(members), quarter_count=quarters, first_key=members[0].key,
               high_key=high.key, low_key=low.key, last_key=members[-1].key,
               proof_key=proof.key, prefix_digest=prefix, definition_digest=definition)


class Chart:
    """A finite, predeclared calendar plus a private S05 cursor.

    Feed one original message at a time. A supported partial session still
    exposes its actual quotes in the step, never as a full intraday bar.
    """

    def __init__(self, sessions: tuple[Session, ...], frames: tuple[str, ...], *,
                 known_ms: int, symbols: tuple[str, ...] = ("EURUSD",),
                 holidays: tuple[date, ...] = (), max_gap_ms: int | None = None):
        if max_gap_ms is not None:
            integer(max_gap_ms, minimum=1)
        if (type(sessions) is not tuple or not 1 <= len(sessions) <= 1024
                or any(type(s) is not Session for s in sessions)):
            raise InputError("invalid-calendar")
        sessions = tuple(replace(s) for s in sessions)
        self._plan, closures = build_grids(sessions, frames, known_ms, holidays)
        self._closures = {c.close_ms: c for c in closures}
        self._cursor = Sequencer(symbols=symbols, deadlines_ms=tuple(self._closures))
        self._days = sessions
        # A date change alone never restarts the coverage clock.
        starts = []
        for i, day in enumerate(sessions):
            joined = i and sessions[i - 1].end_ms == day.start_ms
            starts.append(starts[-1] if joined else day.start_ms)
        self._starts = tuple(starts)
        # H4 quarter coverage is itself evidence, even without a separate M15 chart.
        self._widths = {WIDTHS[f] for f in frames if f in WIDTHS}
        if "H4" in frames:
            self._widths.add(WIDTHS["M15"])
        self._known = known_ms
        self._max_gap = max_gap_ms
        self._quotes: dict[str, list[Quote]] = {s: [] for s in symbols}
        self._next = dict.fromkeys(symbols, 0)
        self._checked = dict.fromkeys(symbols, 0)
        self._halted = False
        self._definition = _digest("S06-chart-v1", [
            TZDB, sorted(frames), sorted(symbols), known_ms, max_gap_ms,
            [(s.day.isoformat(), s.start_ms, s.end_ms, s.regular) for s in sessions],
            sorted(d.isoformat() for d in holidays),
        ])

    @property
    def definition_digest(self) -> str:
        return self._definition

    @property
    def halted(self) -> bool:
        return self._halted

    @property
    def complete(self) -> bool:
        end = self._cursor.final_before_ms
        return not self.halted and end is not None and end >= self._days[-1].end_ms

    def require_complete(self) -> None:
        """A terminal check. Never flush, imply finality, or borrow another quote."""
        if not self.complete:
            self._halted = True
            raise InputError("incomplete-chart")

    def push(self, event: Event) -> Publication | None:
        if self.halted:
            raise InputError("halted")
        try:
            step = self._cursor.push(event)
            if step is None:
                return None
            item = step.event
            if item.receipt_bounds[0] <= self._known:
                raise InputError("unknown-calendar")
            closures = tuple(self._closures[t] for t in step.due_ms)
            if isinstance(item, Quote):
                self._observe(item)
            elif isinstance(item, Watermark):
                bars, excluded = self._publish(item, step.prefix_digest)
                return Publication(step, closures, bars, excluded)
            return Publication(step, closures, (), ())
        except InputError:
            # The private cursor is never exposed or reused after a failed update.
            self._halted = True
            raise

    def _observe(self, q: Quote):
        lo, hi = q.source_bounds
        i = bisect_right(self._days, lo, key=attrgetter("start_ms")) - 1
        if i < 0 or self._days[i].end_ms <= hi:
            raise InputError("outside-or-ambiguous-session")
        if any(lo // width != hi // width for width in self._widths):
            raise InputError("uncertain-bucket")
        if not q.tradeable:
            return
        tape = self._quotes[q.symbol]
        if self._max_gap is not None:
            last = self._starts[i]
            if tape and tape[-1].source_ms >= last:
                last = tape[-1].source_bounds[0]
            if hi - last > self._max_gap:
                raise InputError("coverage-gap")
        tape.append(replace(q))

    def _check_coverage(self, symbol: str, until: int):
        """Require each completed venue day, even for weekly-only consumers."""
        tape = self._quotes[symbol]
        index = self._checked[symbol]
        while index < len(self._days):
            day = self._days[index]
            if day.start_ms >= until:
                break
            stop = min(day.end_ms, until)
            pos = bisect_left(tape, stop, key=attrgetter("source_ms"))
            last = tape[pos - 1] if pos and tape[pos - 1].source_ms >= day.start_ms else None
            if last is None and stop == day.end_ms:
                raise InputError("empty-session")
            if self._max_gap is not None:
                lower = self._starts[index]
                if pos and tape[pos - 1].source_ms >= lower:
                    lower = tape[pos - 1].source_bounds[0]
                if stop - lower > self._max_gap:
                    raise InputError("coverage-gap")
            if stop < day.end_ms:
                break
            index += 1
        self._checked[symbol] = index

    def _publish(self, proof: Watermark, prefix: str):
        if not self._days[0].start_ms <= proof.until_ms <= self._days[-1].end_ms:
            raise InputError("outside-calendar-proof")
        self._check_coverage(proof.symbol, proof.until_ms)
        start = self._next[proof.symbol]
        stop = bisect_right(self._plan, proof.until_ms, lo=start, key=attrgetter("proof_ms"))
        due = sorted(self._plan[start:stop], key=lambda b: (FRAMES.index(b.frame), b.start_ms))
        bars, excluded = [], []
        for bucket in due:
            if bucket.exclusion:
                excluded.append(Exclusion(bucket.frame, bucket.slot, bucket.start_ms,
                                          bucket.end_ms, bucket.exclusion))
            else:
                bars.append(_aggregate(bucket, self._quotes[proof.symbol], proof, prefix,
                                       self._definition))
        self._next[proof.symbol] = stop
        return tuple(bars), tuple(excluded)
