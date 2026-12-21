"""Shared ICT daily bid references, target history and directional M5 geometry."""

from dataclasses import dataclass
from datetime import date, timedelta

from .bars import Bar
from .civil import NY, Session, eligible, ict_windows
from .events import InputError, Quote
from .evidence import digest
from .grids import WIDTHS


_M5 = WIDTHS["M5"]


@dataclass(frozen=True, slots=True)
class Plan:
    """An opportunity date and the preceding New York civil reference.

    Keep the bars identifying the extremes and last bid, and bind every
    intervening source and proof in the digest. Neither cost nor account
    selection belongs in this identity.
    """

    day: date
    start_ms: int
    end_ms: int
    cutoff_ms: int
    reason: str
    side: str | None = None
    high_bar: Bar | None = None
    low_bar: Bar | None = None
    close_bar: Bar | None = None
    reference_digest: str = ""

    @property
    def published_ms(self) -> int | None:
        return self.close_bar.published_ms if self.close_bar else None

    @property
    def high(self) -> int | None:
        return self.high_bar.high if self.high_bar else None

    @property
    def low(self) -> int | None:
        return self.low_bar.low if self.low_bar else None

    @property
    def close(self) -> int | None:
        return self.close_bar.close if self.close_bar else None

    @property
    def target(self) -> int | None:
        if self.side is None:
            return None
        return self.high if self.side == "buy" else self.low

    @property
    def key(self) -> str:
        return digest(("ICT-plan-v1", self))


def _calendar(day, sessions, holidays):
    regular = eligible(day, sessions, NY)
    if (type(holidays) is not tuple
            or any(type(d) is not date or d.weekday() >= 5 for d in holidays)
            or len(set(holidays)) != len(holidays)
            or any(type(s) is not Session or s.day in holidays for s in sessions)):
        raise InputError("invalid-ict-calendar")
    if day.weekday() not in (1, 2, 3, 4):
        return "weekday"
    prior = day - timedelta(days=1)
    if day in holidays:
        return "holiday"
    if prior in holidays:
        return "prior-holiday"
    if not {day, prior} <= {s.day for s in sessions}:
        raise InputError("missing-session")
    return "" if regular else "irregular-session"


def _consecutive(bars):
    """Require a single S06 M5 series and ordered finality, including batches."""
    for b in bars:
        if (type(b) is not Bar or b.frame != "M5" or b.symbol != "EURUSD"
                or b.start_ms % _M5 or b.end_ms - b.start_ms != _M5
                or b.definition_digest != bars[0].definition_digest):
            raise InputError("invalid-ict-series")
    for a, b in zip(bars, bars[1:]):
        if a.end_ms != b.start_ms or a.slot + 1 != b.slot:
            return False
        if a.order == b.order:
            if (a.published_ms, a.earliest_ms, a.proof_key) != (
                    b.published_ms, b.earliest_ms, b.proof_key):
                raise InputError("inconsistent-ict-proof")
        elif a.order > b.order or a.published_ms > b.earliest_ms:
            raise InputError("unordered-ict-proof")
    return True


def daily(day: date, sessions: tuple[Session, ...], holidays: tuple[date, ...],
          bars: tuple[Bar, ...]) -> Plan:
    """Freeze one plan after proof of [00:00,16:00) on the preceding weekday.

    Supply the admitted M5 publication prefix. A scheduled exclusion needs
    no bars. Lost coverage on an eligible date is an error, never abstention.
    """
    windows = ict_windows(day)
    span = windows["reference"]
    identity = (day, span.start_ms, span.end_ms, windows["exit"].end_ms)
    reason = _calendar(day, sessions, holidays)
    if reason:
        return Plan(*identity, reason)
    group = tuple(b for b in bars if span.start_ms <= b.start_ms < span.end_ms)
    if (len(group) != 192 or group[0].start_ms != span.start_ms
            or group[-1].end_ms != span.end_ms or not _consecutive(group)):
        raise InputError("incomplete-ict-reference")
    high = max(group, key=lambda b: b.high)
    low = min(group, key=lambda b: b.low)
    last = group[-1]
    side = None
    width = high.high - low.low
    third = 3 * (last.close - low.low)
    if not last.known_before(windows["asia"].start_ms):
        reason = "late-plan"
    elif width == 0:
        reason = "flat"
    elif third > 2 * width:
        side = "buy"
    elif third < width:
        side = "sell"
    else:
        reason = "neutral"
    return Plan(*identity, reason, side, high, low, last, digest(group))


def touch(plan: Plan, quotes: tuple[Quote, ...] | list[Quote]) -> Quote | None:
    """First observed bid touch after reference end, including the proof delay.

    The caller retains the full admitted prefix, including intervening hours.
    Translated ask exits and account capacity are separate decisions.
    """
    if plan.side is None:
        return None
    previous = 0
    for q in quotes:
        if type(q) is not Quote or q.symbol != "EURUSD" or q.order <= previous:
            raise InputError("invalid-ict-quotes")
        previous = q.order
        if not q.tradeable:
            continue
        reached = q.bid >= plan.target if plan.side == "buy" else q.bid <= plan.target
        if reached:
            lo, hi = q.source_bounds
            if hi < plan.end_ms or lo >= plan.cutoff_ms:
                continue
            if lo < plan.end_ms or hi >= plan.cutoff_ms:
                raise InputError("ambiguous-ict-touch")
            return q
    return None


@dataclass(frozen=True, slots=True)
class Gap:
    bars: tuple[Bar, ...]
    side: str
    near: int
    far: int
    anchor: int

    @property
    def end_ms(self) -> int:
        return self.bars[-1].end_ms

    @property
    def key(self) -> str:
        return digest(("ICT-gap-v1", self.side, self.bars))


def gap(bars: tuple[Bar, ...]) -> Gap | None:
    """Check the latest complete triple. The caller supplies the hour and bias."""
    group = tuple(bars[-3:])
    if len(group) != 3 or not _consecutive(group):
        return None
    p, m, n = group
    if m.close > m.open and n.low > p.high:
        return Gap(group, "buy", n.low, p.high, min(b.low for b in group))
    if m.close < m.open and n.high < p.low:
        return Gap(group, "sell", n.high, p.low, max(b.high for b in group))
    return None
