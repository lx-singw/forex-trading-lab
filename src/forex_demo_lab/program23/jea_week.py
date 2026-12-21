"""Weekly review and untouched daily location selection on published S06 evidence."""

from dataclasses import dataclass

from .bars import Bar
from .events import InputError, Quote
from .evidence import digest
from .grids import Bucket
from .jea_zones import Zone, first_touch, zone
from .pivots import PivotCheck, trend


@dataclass(frozen=True, slots=True)
class Review:
    weekly: Bar
    closing_day: Bar
    following: Bucket | None
    points: tuple[PivotCheck, ...]
    protected: PivotCheck | None
    origin: Zone | None
    target: Zone | None
    reason: str

    @property
    def number(self):
        return self.weekly.slot + 1

    @property
    def published_ms(self):
        return max(self.weekly.published_ms, self.closing_day.published_ms)

    @property
    def key(self):
        # A new decision on the same unvisited location has a new weekly ID.
        return digest(("P23-G0.1/JEA-D", self))


def select(weeks: tuple[Bar, ...], days: tuple[Bar, ...], quotes: list[Quote],
           following: Bucket | None, funded_ms: int) -> Review:
    """Freeze this week's mark, direction, location and destination together."""
    w = weeks[-1]
    if (w.frame != "W1" or not days or days[-1].frame != "D1"
            or (days[-1].end_ms, days[-1].close, days[-1].last_key)
            != (w.end_ms, w.close, w.last_key)):
        raise InputError("unreconciled-week")
    d = days[-1]
    known = max(w.published_ms, d.published_ms)
    earliest = max(w.earliest_ms, d.earliest_ms)
    reading = trend(weeks, "JEA", before_ms=known + 1)
    protected = origin = target = None

    def result(reason):
        return Review(w, d, following, reading.points, protected, origin, target, reason)

    if w.end_ms < funded_ms or known <= funded_ms:
        return result("context")
    if earliest <= funded_ms:
        raise InputError("ambiguous-review-start")
    if following is None:
        return result("no-following-week")
    if earliest >= following.start_ms:
        return result("late-review")
    if known >= following.start_ms:
        raise InputError("ambiguous-review-open")
    if not reading.direction:
        return result(reading.reason)
    buy = reading.direction == "up"
    sign = 1 if buy else -1
    side = "buy" if buy else "sell"
    protected = next(p for p in reversed(reading.points) if p.kind == ("low" if buy else "high"))
    if (w.close - protected.level) * sign <= 0:
        return result("lost-weekly-pivot")
    locations, targets = [], []
    history = days[-120:]
    for i in range(3, len(history)):
        area = zone(history[i-3:i+1])
        if not area or first_touch(area, quotes):
            continue
        if area.side == side:
            if (area.far - protected.level) * sign > 0 and (w.close - area.near) * sign > 0:
                locations.append(area)
        elif (area.near - w.close) * sign > 0:
            targets.append(area)
    if not locations:
        return result("no-location")
    origin = min(locations, key=lambda z: (-sign * z.near, -z.end_ms, z.key))
    if not targets:
        return result("no-target")
    target = min(targets, key=lambda z: (sign * z.near, -z.end_ms, z.key))
    return result("")
