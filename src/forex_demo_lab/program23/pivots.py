"""Strict swing evidence on a single ordered history of published bid bars."""

from collections.abc import Iterable
from dataclasses import dataclass

from .bars import Bar
from .events import InputError, Quote, integer


@dataclass(frozen=True, slots=True)
class PivotCheck:
    """The whole confirming window, including rejected centers for diagnostics."""

    window: tuple[Bar, ...]
    kind: str | None
    reason: str

    @property
    def center(self) -> Bar:
        return self.window[len(self.window) // 2]

    @property
    def level(self) -> int | None:
        if self.kind == "high":
            return self.center.high
        if self.kind == "low":
            return self.center.low
        return None

    @property
    def published_ms(self) -> int:
        return self.window[-1].published_ms

    @property
    def order(self) -> int:
        return self.window[-1].order


def _history(bars: Iterable[Bar], collection: str, before_ms: int,
             start_ms: int | None) -> tuple[Bar, ...]:
    integer(before_ms)
    if start_ms is not None:
        integer(start_ms)
        if start_ms >= before_ms:
            raise InputError("invalid-pivot-range")
    if collection not in ("CL", "JEA", "IE", "TM", "ICT"):
        raise InputError("invalid-pivot-collection")
    visible = []
    previous = None
    for bar in bars:
        if type(bar) is not Bar:
            raise InputError("invalid-pivot-input")
        if not bar.known_before(before_ms):
            break
        if previous is not None:
            if (bar.symbol, bar.frame, bar.definition_digest) != (
                    previous.symbol, previous.frame, previous.definition_digest):
                raise InputError("mixed-pivot-history")
            if bar.order == previous.order:
                ordered = (bar.published_ms, bar.published_from_ms) == (
                    previous.published_ms, previous.published_from_ms)
            else:
                ordered = bar.order > previous.order and bar.earliest_ms >= previous.published_ms
            if not ordered or bar.slot <= previous.slot or bar.start_ms < previous.end_ms:
                raise InputError("unordered-pivot-history")
        previous = bar
        if start_ms is not None and bar.start_ms < start_ms:
            continue
        if collection == "IE" and bar.frame == "H4" and bar.quarter_count != 16:
            raise InputError("incomplete-ie-parent")
        visible.append(bar)
    # Both neighbors on each side must also be within the CL/JEA search window.
    return tuple(visible[-120:] if collection in ("CL", "JEA") else visible)


def _check(window: tuple[Bar, ...], collection: str,
           scheduled_breaks: tuple[tuple[int, int], ...]) -> PivotCheck:
    frame = window[0].frame
    for left, right in zip(window, window[1:]):
        # Only IE H4 counts eligible neighbors across an explicitly documented
        # closure. The skipped interval still matters to the raw visit check.
        if (collection == "IE" and frame == "H4" and left.end_ms < right.start_ms
                and (left.end_ms, right.start_ms) in scheduled_breaks):
            continue
        if right.slot != left.slot + 1 or (
                frame not in ("D1", "W1", "TM_W1") and left.end_ms != right.start_ms):
            return PivotCheck(window, None, "discontinuous")

    middle = len(window) // 2
    center = window[middle]
    neighbors = window[:middle] + window[middle + 1:]
    high = max(bar.high for bar in neighbors)
    low = min(bar.low for bar in neighbors)
    if center.high > high and center.low < low:
        return PivotCheck(window, None, "dual-extreme")
    if center.high > high:
        return PivotCheck(window, "high", "confirmed")
    if center.low < low:
        return PivotCheck(window, "low", "confirmed")
    if center.high == high:
        return PivotCheck(window, None, "equal-high")
    if center.low == low:
        return PivotCheck(window, None, "equal-low")
    return PivotCheck(window, None, "not-extreme")


def pivot_checks(bars: Iterable[Bar], collection: str, *, before_ms: int,
                 start_ms: int | None = None,
                 scheduled_breaks: tuple[tuple[int, int], ...] = ()) -> tuple[PivotCheck, ...]:
    """Inspect only complete windows published strictly before the supplied cutoff.

    Use the market calendar for ICT's 06:00 start and 08:30 cutoff. An earlier
    center with insufficient published right neighbors cannot appear here.
    """
    return _checks(_history(bars, collection, before_ms, start_ms), collection, scheduled_breaks)


def _checks(history: tuple[Bar, ...], collection: str,
            scheduled_breaks: tuple[tuple[int, int], ...]) -> tuple[PivotCheck, ...]:
    if not history:
        return ()
    frame = history[0].frame
    if (collection == "IE" and frame not in ("H4", "M15")
            or collection == "ICT" and frame != "M5"
            or collection == "TM" and frame not in ("TM_W1", "H4", "M15", "M5")):
        raise InputError("unsupported-pivot-frame")
    wide = collection in ("CL", "JEA") or (collection == "IE" and frame == "H4")
    radius = 2 if wide else 1
    first = radius
    if collection == "TM" or (collection == "IE" and frame == "H4"):
        # The center counts toward the 40 bars. Its left neighbors need not.
        first = max(first, len(history) - 40)
    return tuple(_check(history[i - radius:i + radius + 1], collection, scheduled_breaks)
                 for i in range(first, len(history) - radius))


@dataclass(frozen=True, slots=True)
class Trend:
    direction: str | None
    reason: str
    points: tuple[PivotCheck, ...]
    break_bar: Bar | None = None


def trend(bars: Iterable[Bar], collection: str, *, before_ms: int) -> Trend:
    """CL parent structure or JEA alternating context, independent of any setup."""
    if collection not in ("CL", "JEA"):
        raise InputError("unsupported-trend")
    history = _history(bars, collection, before_ms, None)
    checks = _checks(history, collection, ())
    highs = [p for p in checks if p.kind == "high"][-2:]
    lows = [p for p in checks if p.kind == "low"][-2:]
    points = tuple(sorted(highs + lows, key=lambda p: p.center.slot))
    if len(points) < 4:
        return Trend(None, "insufficient-pivots", points)
    if any(a.kind == b.kind for a, b in zip(points, points[1:])):
        return Trend(None, "unordered-pivots", points)
    if highs[1].level > highs[0].level and lows[1].level > lows[0].level:
        direction, sign, terminal = "up", 1, "high"
    elif highs[1].level < highs[0].level and lows[1].level < lows[0].level:
        direction, sign, terminal = "down", -1, "low"
    else:
        return Trend(None, "mixed-or-flat", points)
    if collection == "JEA":
        return Trend(direction, "alternating", points)
    if points[-1].kind != terminal:
        return Trend(None, "wrong-terminal", points)
    # CL continuity BOS. The old level must already have been confirmed
    # before the breaking candle closed, even when several bars publish together.
    _, level, protected, target = points
    for bar in history:
        if (protected.center.slot < bar.slot <= target.center.slot
                and level.published_ms < bar.end_ms and (bar.close - level.level) * sign > 0):
            return Trend(direction, "closing-break", points, bar)
    return Trend(None, "no-closing-break", points)


def first_visit(pivot: PivotCheck, quotes: Iterable[Quote], *, before_ms: int) -> Quote | None:
    """First known IE/TM touch, including raw observations from partial buckets.

    Supply the full admitted quote prefix for this instrument, not just the
    post-confirmation suffix. None alone cannot establish coverage.
    """
    integer(before_ms)
    if pivot.kind is None or pivot.published_ms >= before_ms:
        raise InputError("unavailable-pivot")
    previous = 0
    for q in quotes:
        if type(q) is not Quote:
            raise InputError("invalid-visit-history")
        if q.receipt_bounds[0] >= before_ms:
            break
        if q.receipt_bounds[1] >= before_ms:
            raise InputError("ambiguous-visit")
        if q.symbol != pivot.center.symbol or q.order <= previous:
            raise InputError("invalid-visit-history")
        previous = q.order
        if not q.tradeable or q.source_bounds[1] < pivot.center.end_ms:
            continue
        touched = q.bid >= pivot.level if pivot.kind == "high" else q.bid <= pivot.level
        if touched:
            if q.source_bounds[0] < pivot.center.end_ms:
                raise InputError("ambiguous-visit")
            return q
    return None
