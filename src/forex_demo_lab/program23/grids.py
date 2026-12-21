"""Predeclare eligible civil sessions and half-open UTC intervals before the tape."""

from dataclasses import dataclass
from datetime import date, time, timedelta
from itertools import groupby
from types import MappingProxyType

from .bars import FRAMES, Closure
from .civil import NY, Session, civil_ms
from .events import InputError, integer

MINUTE = 60_000
WIDTHS = MappingProxyType({f: m * MINUTE for f, m in
                           (("M5", 5), ("M10", 10), ("M15", 15), ("H1", 60), ("H4", 240))})
_DAY = timedelta(days=1)


@dataclass(frozen=True, slots=True)
class Bucket:
    frame: str
    slot: int
    start_ms: int
    end_ms: int
    # An incomplete last bucket can be disposed of at the scheduled close.
    proof_ms: int
    exclusion: str = ""


def _venue_days(days: tuple[Session, ...], holidays: tuple[date, ...], weekly: bool):
    """Daily and weekly views require explicit exceptions to a complete FX schedule."""
    if (type(holidays) is not tuple or len(holidays) > 1500
            or any(type(d) is not date or d.weekday() >= 5 for d in holidays)
            or len(set(holidays)) != len(holidays)):
        raise InputError("invalid-holidays")
    start = min((days[0].day, *holidays))
    end = max((days[-1].day, *holidays))
    if (end - start).days > 1500:
        raise InputError("calendar-limit")
    if weekly:
        start -= _DAY * start.weekday()
        end += _DAY * (4 - end.weekday())
    expected = {start + i * _DAY for i in range((end - start).days + 1)
                if (start.weekday() + i) % 7 < 5}
    given = {s.day for s in days}
    if given - expected or expected - given != set(holidays):
        raise InputError("missing-session")
    for session in days:
        opening = civil_ms(session.day - _DAY, time(17), NY)
        regular_end = civil_ms(session.day, time(17), NY)
        if (session.start_ms != opening
                or not civil_ms(session.day, time(0), NY) <= session.end_ms <= regular_end
                or session.regular != (session.end_ms == regular_end)):
            raise InputError("invalid-venue-day")


def _intraday(frame, periods):
    width = WIDTHS[frame]
    ends = {}
    for start, end in periods:
        for stamp in range(start - start % width, end, width):
            complete = start <= stamp and stamp + width <= end
            ends[stamp] = (min(stamp + width, end), complete)
    return tuple(Bucket(frame, i, t, t + width, stop, "" if whole else "partial")
                 for i, (t, (stop, whole)) in enumerate(ends.items()))


def _weeks(frame, days):
    def monday(s):
        return s.day - _DAY * s.day.weekday()

    result = []
    for week, group in groupby(days, key=monday):
        members = tuple(group)
        slot = (week - monday(days[0])).days // 7
        normal = len(members) == 5 and all(s.regular for s in members)
        reason = "exceptional-week" if frame == "TM_W1" and not normal else ""
        end = members[-1].end_ms
        result.append(Bucket(frame, slot, members[0].start_ms, end, end, reason))
    return tuple(result)


def build_grids(days: tuple[Session, ...], frames: tuple[str, ...], known_ms: int,
                holidays: tuple[date, ...]) -> tuple[tuple[Bucket, ...], tuple[Closure, ...]]:
    integer(known_ms)
    if (type(days) is not tuple or not 1 <= len(days) <= 1024
            or any(type(d) is not Session for d in days)):
        raise InputError("invalid-calendar")
    if (type(frames) is not tuple or not frames or any(type(f) is not str or f not in FRAMES
                                                     for f in frames)
            or len(set(frames)) != len(frames)):
        raise InputError("invalid-frames")
    if known_ms >= days[0].start_ms:
        raise InputError("calendar-not-known")
    if any(a.end_ms > b.start_ms or a.day >= b.day for a, b in zip(days, days[1:])):
        raise InputError("calendar-order")
    if ((days[-1].day - days[0].day).days > 1500
            or days[-1].end_ms - days[0].start_ms > 1500 * 86_400_000):
        raise InputError("calendar-limit")
    weekly = "W1" in frames or "TM_W1" in frames
    if weekly or "D1" in frames:
        _venue_days(days, holidays, weekly)
    elif type(holidays) is not tuple or holidays:
        raise InputError("unused-holidays")

    # Merge uninterrupted availability for UTC bars only. A New York 17:00
    # day boundary need not interrupt a four-hour UTC candle.
    periods = []
    start = days[0].start_ms
    for previous, following in zip(days, days[1:]):
        if previous.end_ms != following.start_ms:
            periods.append((start, previous.end_ms))
            start = following.start_ms
    periods.append((start, days[-1].end_ms))
    breaks = tuple(Closure(end, periods[i + 1][0] if i + 1 < len(periods) else None)
                   for i, (_, end) in enumerate(periods))
    result = []
    for frame in FRAMES:
        if frame not in frames:
            continue
        if frame in WIDTHS:
            if sum((t - s) // WIDTHS[frame] for s, t in periods) > 8192:
                raise InputError("grid-limit")
            result.extend(_intraday(frame, periods))
        elif frame == "D1":
            result.extend(Bucket(frame, i, d.start_ms, d.end_ms, d.end_ms)
                          for i, d in enumerate(days))
        else:
            result.extend(_weeks(frame, days))
    # Each horizon is contiguous only within its own venue. A single proof
    # releasing many dates is sorted again by dependency in the chart.
    return tuple(sorted(result, key=lambda b: b.proof_ms)), breaks
