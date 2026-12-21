"""P23 civil boundaries for predeclared, synthetic FX schedules.

Only the three pinned system time-zone files are read, at calendar construction.
No date, holiday or clock is inferred from price observations or the host clock.
"""

from dataclasses import dataclass
from datetime import UTC as _UTC, date, datetime, time, timedelta
from functools import cache
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from types import MappingProxyType
from zoneinfo import ZoneInfo

from .events import InputError, integer

NY = "America/New_York"
LONDON = "Europe/London"
JOHANNESBURG = "Africa/Johannesburg"
UTC = "UTC"
TZDB = "2026f"
# Exact TZif bytes used in the reviewed Ubuntu fixture. Environment overrides
# and fallbacks to the system's current offset are deliberately excluded.
_PINS = MappingProxyType({
    NY: "e9ed07d7bee0c76a9d442d091ef1f01668fee7c4f26014c0a868b19fe6c18a95",
    LONDON: "c85495070dca42687df6a1c3ee780a27cbcb82f1844750ea6f642833a44d29b4",
    JOHANNESBURG: "6c1bcc752668e77585a308ae8543bd0bccd8e813865626e809bf94f3fe3d977e",
})
_DAY = timedelta(days=1)
_MS = timedelta(milliseconds=1)
_EPOCH = datetime(1970, 1, 1, tzinfo=_UTC)


@cache
def _load(name: str) -> ZoneInfo:
    if name not in _PINS:
        raise InputError("invalid-zone")
    try:
        raw = (Path("/usr/share/zoneinfo") / name).read_bytes()
    except OSError:
        raise InputError("missing-zone-rules") from None
    if sha256(raw).hexdigest() != _PINS[name]:
        raise InputError("changed-zone-rules")
    return ZoneInfo.from_file(BytesIO(raw), key=name)


def _zone(name: str):
    if type(name) is not str or (name != UTC and name not in _PINS):
        raise InputError("invalid-zone")
    return _UTC if name == UTC else _load(name)


def _day(day: date) -> None:
    if type(day) is not date or not date.min < day < date.max:
        raise InputError("invalid-civil-day")


def civil_ms(day: date, local: time, zone: str) -> int:
    """Resolve an unambiguous local instant to an integer UTC epoch millisecond."""
    _day(day)
    if (type(local) is not time or local.tzinfo is not None or local.fold
            or local.microsecond % 1000):
        raise InputError("invalid-wall-time")
    rules = _zone(zone)
    wall = datetime.combine(day, local)
    first = wall.replace(tzinfo=rules)
    instant = first.astimezone(_UTC)
    if instant.astimezone(rules).replace(tzinfo=None) != wall:
        raise InputError("nonexistent-wall-time")
    if first.utcoffset() != first.replace(fold=1).utcoffset():
        raise InputError("ambiguous-wall-time")
    return (instant - _EPOCH) // _MS


def local_at(ms: int, zone: str) -> datetime:
    """Return the named civil date, time, offset and fold of a known UTC instant."""
    integer(ms)
    try:
        return (_EPOCH + ms * _MS).astimezone(_zone(zone))
    except OverflowError:
        raise InputError("invalid-civil-instant") from None


@dataclass(frozen=True, slots=True)
class Session:
    """Half-open scheduled interval labelled by the New York closing weekday."""

    day: date
    start_ms: int
    end_ms: int
    regular: bool = True

    def __post_init__(self):
        _day(self.day)
        integer(self.start_ms)
        integer(self.end_ms)
        if self.day.weekday() >= 5 or self.start_ms >= self.end_ms or type(self.regular) is not bool:
            raise InputError("invalid-session")


def sessions(monday: date, weeks: int = 1, *, holidays: tuple[date, ...] = (),
             early_closes: tuple[tuple[date, time], ...] = ()) -> tuple[Session, ...]:
    """Construct whole synthetic venue weeks with explicitly scheduled exceptions."""
    _day(monday)
    integer(weeks, minimum=1)
    if monday.weekday() or weeks > (date.max - monday).days // 7:
        raise InputError("invalid-venue-weeks")
    if type(holidays) is not tuple or type(early_closes) is not tuple:
        raise InputError("invalid-exceptions")
    exceptions = {}
    for day in holidays:
        _day(day)
        if day in exceptions:
            raise InputError("duplicate-exception")
        exceptions[day] = None
    for item in early_closes:
        if type(item) is not tuple or len(item) != 2:
            raise InputError("invalid-early-close")
        day, at = item
        _day(day)
        if day in exceptions:
            raise InputError("duplicate-exception")
        if type(at) is not time or at.tzinfo is not None or at >= time(17):
            raise InputError("invalid-early-close")
        exceptions[day] = at
    if any(day.weekday() >= 5 or not 0 <= (day - monday).days < 7 * weeks for day in exceptions):
        raise InputError("exception-outside-schedule")
    result = []
    for week in range(weeks):
        for weekday in range(5):
            day = monday + (7 * week + weekday) * _DAY
            close = exceptions.get(day, time(17))
            if close is not None:
                result.append(Session(day, civil_ms(day - _DAY, time(17), NY),
                                      civil_ms(day, close, NY), day not in exceptions))
    return tuple(result)


@dataclass(frozen=True, slots=True)
class Window:
    """Named civil rule boundaries represented as [start_ms, end_ms)."""

    zone: str
    start_ms: int
    end_ms: int

    def __post_init__(self):
        _zone(self.zone)
        integer(self.start_ms)
        integer(self.end_ms)
        if self.start_ms >= self.end_ms:
            raise InputError("invalid-civil-window")

    @property
    def start(self) -> datetime:
        return local_at(self.start_ms, self.zone)

    @property
    def end(self) -> datetime:
        return local_at(self.end_ms, self.zone)


def ict_windows(day: date) -> MappingProxyType:
    """New York clock definitions only. Eligibility and evidence are separate."""
    _day(day)
    prior = day - _DAY

    def ny(hour, minute=0, *, on=day):
        return civil_ms(on, time(hour, minute), NY)

    return MappingProxyType({
        "reference": Window(NY, ny(0, on=prior), ny(16, on=prior)),
        "evening": Window(NY, ny(16, on=prior), ny(0)),
        "asia": Window(NY, ny(19, on=prior), ny(0)),
        "judas": Window(NY, ny(0), ny(5)),
        "pivots": Window(NY, ny(6), ny(8, 30)),
        "box": Window(NY, ny(7, 30), ny(8, 30)),
        "excursion": Window(NY, ny(8, 30), ny(10)),
        "raids": Window(NY, ny(8, 30), ny(10, 30)),
        "morning": Window(NY, ny(8, 30), ny(11)),
        **{f"C-{h:02}": Window(NY, ny(h), ny(h + 1)) for h in (3, 10, 14)},
        **{f"C+1h-{h:02}": Window(NY, ny(h), ny(h + 1)) for h in (4, 11, 15)},
        "exit": Window(NY, ny(16), ny(16, 15)),
    })


def london_windows(day: date) -> MappingProxyType:
    """TM-E prior civil day, 28 M15 intervals, morning and exclusive close cutoff."""
    _day(day)

    def london(hour, minute=0, *, on=day):
        return civil_ms(on, time(hour, minute), LONDON)

    return MappingProxyType({
        "reference": Window(LONDON, london(0, on=day - _DAY), london(0)),
        "range": Window(LONDON, london(0), london(7)),
        "attempt": Window(LONDON, london(7), london(10)),
        "exit": Window(LONDON, london(16), london(16, 15)),
    })


def eligible(day: date, schedule: tuple[Session, ...], zone: str) -> bool:
    """Calendar gate for ICT and TM-E. Never infer a valid schedule from ticks."""
    _day(day)
    if type(zone) is not str or zone not in (NY, LONDON) or type(schedule) is not tuple:
        raise InputError("invalid-eligibility-scope")
    if day.weekday() not in (1, 2, 3, 4):
        return False
    prior = day - _DAY
    pair = []
    last = None
    for s in schedule:
        if type(s) is not Session or (last and (s.day <= last.day or s.start_ms < last.end_ms)):
            raise InputError("invalid-schedule-order")
        if s.day in (prior, day):
            pair.append(s)
        last = s
    if len(pair) != 2 or not all(s.regular for s in pair):
        return False
    # No substitution across a missing Monday. Require complete declared venue
    # days and actual overlap with the civil reference through the closing window.
    if any(s.start_ms != civil_ms(s.day - _DAY, time(17), NY)
           or s.end_ms != civil_ms(s.day, time(17), NY) for s in pair):
        return False
    return (pair[0].start_ms <= civil_ms(prior, time(0), zone)
            and civil_ms(day, time(16, 15), zone) <= pair[1].end_ms)
