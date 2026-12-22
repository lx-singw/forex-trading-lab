"""S28 descriptive contrasts on already reconciled, invented common accounts."""

from dataclasses import dataclass
from fractions import Fraction
from math import isqrt

from .balances import DAY_MS
from .events import InputError
from .outcomes import Outcome


@dataclass(frozen=True, slots=True)
class Shares:
    either: Fraction
    same: Fraction
    opposite: Fraction
    alone: Fraction


@dataclass(frozen=True, slots=True)
class Exposure:
    total_ms: int
    either_ms: int
    same_ms: int
    opposite_ms: int
    alone_ms: int
    left_only_ms: int
    right_only_ms: int
    of_elapsed: Shares
    of_active: Shares | None
    overlap: Fraction | None
    closure_ms: int
    closure_either_ms: int
    closure_both_ms: int
    overnight_either: int
    overnight_both: int
    common_stops: tuple[tuple[int, int], ...]
    common_stop_days: tuple[int, ...]
    underwater_together_ms: int
    worst_overlap_ms: int


@dataclass(frozen=True, slots=True)
class Stage:
    both: int
    left_only: int
    right_only: int
    neither: int
    unknown: int
    overlap: Fraction | None


@dataclass(frozen=True, slots=True)
class Origin:
    day: int
    campaign: str
    origin: str
    first_difference: str
    left_reason: str
    right_reason: str
    left_net: Fraction | None
    right_net: Fraction | None
    left_steps: int
    right_steps: int


@dataclass(frozen=True, slots=True)
class Opportunities:
    shared: int
    unmatched_left: int
    unmatched_right: int
    campaigns: tuple[str, ...]
    signals: Stage
    attempts: Stage
    activations: Stage
    fills: Stage
    origins: tuple[Origin, ...]


@dataclass(frozen=True, slots=True)
class Contrast:
    left: str
    right: str
    days: tuple[int, ...]
    active_days: tuple[int, ...]
    left_net: Fraction
    right_net: Fraction
    daily: tuple[Fraction, ...]
    net: Fraction
    mean: Fraction
    variance: Fraction | None
    correlation: str | None
    active_correlation: str | None
    shared_losses: tuple[int, ...]
    exposure: Exposure
    opportunities: Opportunities


def _correlation(x, y):
    """Exact centered products, then Pearson r rounded to 12 decimals, ties to even."""
    n = len(x)
    if n < 2:
        return None
    sx, sy = sum(x), sum(y)
    xx = n * sum(a * a for a in x) - sx * sx
    yy = n * sum(b * b for b in y) - sy * sy
    if not xx or not yy:
        return None
    xy = n * sum(a * b for a, b in zip(x, y, strict=True)) - sx * sy
    scale = 10**12
    squared = Fraction((scale * xy) ** 2, xx * yy)
    floor = isqrt(squared.numerator // squared.denominator)
    # Compare squared distances to the midpoint without approximating sqrt.
    gap = 4 * squared - (2 * floor + 1) ** 2
    rounded = floor + int(gap > 0 or gap == 0 and floor % 2)
    sign = "-" if xy < 0 and rounded else ""
    return f"{sign}{rounded // scale}.{rounded % scale:012d}"


def _intersection(left, right):
    """Length of intersection between sorted, disjoint runs of underwater time."""
    i = j = total = 0
    while i < len(left) and j < len(right):
        a, b = left[i]
        c, d = right[j]
        total += max(0, min(b, d) - max(a, c))
        if b <= d:
            i += 1
        if d <= b:
            j += 1
    return total


def _exposure(left, right):
    start, end = left.start_ms, left.end_ms
    days = set(left.days)
    cuts = {start, end}
    for day in days:
        cuts.update(t for t in (day * DAY_MS, (day + 1) * DAY_MS) if start < t < end)
    changes = ({}, {})
    for book, stream in zip((left, right), changes, strict=True):
        last = start
        for a, b, side in book.holds:
            if not last <= a <= b <= end or side not in ("buy", "sell"):
                raise InputError("unsupported-hold")
            # A round trip on one tick can move cash but occupies no elapsed time.
            stream[a], stream[b] = side, None
            last = b
        cuts.update(stream)

    points = sorted(cuts)
    same = opposite = only_left = only_right = 0
    closed = closed_either = closed_both = nights = both_nights = 0
    x = y = None
    for a, b in zip(points, points[1:]):
        x = changes[0].get(a, x)
        y = changes[1].get(a, y)
        elapsed = b - a
        closure = a // DAY_MS not in days
        if closure:
            closed += elapsed
        if not (x or y):
            continue
        # Count risk at UTC midnight immediately before the debit and any exits.
        resets = b // DAY_MS - a // DAY_MS - int(b == end and end % DAY_MS == 0)
        nights += resets
        if closure:
            closed_either += elapsed
        if x and y:
            both_nights += resets
            if closure:
                closed_both += elapsed
            if x == y:
                same += elapsed
            else:
                opposite += elapsed
        elif x:
            only_left += elapsed
        else:
            only_right += elapsed

    alone = only_left + only_right
    both = same + opposite
    either = alone + both

    def shares(denominator):
        return Shares(*(Fraction(q, denominator) for q in (either, same, opposite, alone)))

    common_stops = set(left.stops) & set(right.stops)
    stop_days = {d for _, d in left.stops} & {d for _, d in right.stops}
    worst = _intersection((left.worst_interval,), (right.worst_interval,)) if (
        left.worst_interval and right.worst_interval) else 0
    return Exposure(end - start, either, same, opposite, alone, only_left, only_right,
                    shares(end - start), shares(either) if either else None,
                    Fraction(both, either) if either else None, closed, closed_either, closed_both,
                    nights, both_nights, tuple(sorted(common_stops)), tuple(sorted(stop_days)),
                    _intersection(left.underwater, right.underwater), worst)


def _first_difference(a, b):
    if a.net is None or b.net is None:
        return "unknown"
    for field in ("signal", "signal_ms", "attempt", "activation", "activate_ms", "fill",
                  "entry_ms", "entry", "steps", "partial_exits", "exit_ms", "exit",
                  "resolved_ms", "reason", "net"):
        if getattr(a, field) != getattr(b, field):
            return field
    return ""


def _opportunities(left, right):
    def index(rows):
        by_origin = {(r.day, r.campaign, r.origin): r for r in rows}
        if len(by_origin) != len(rows):
            raise InputError("duplicate-opportunity")
        return by_origin

    x, y = index(left), index(right)
    keys = sorted(k for k in x.keys() & y.keys()
                  if x[k].side is None or y[k].side is None or x[k].side == y[k].side)
    campaigns = {o.campaign for o in left} & {o.campaign for o in right}
    origins = []
    counts = [[0] * 5 for _ in range(4)]
    for key in keys:
        a, b = x[key], y[key]
        difference = _first_difference(a, b)
        origins.append(Origin(*key, difference, a.reason, b.reason, a.net, b.net, a.steps, b.steps))
        for i, stage in enumerate(("signal", "attempt", "activation", "fill")):
            first, second = getattr(a, stage), getattr(b, stage)
            if difference == "unknown":
                counts[i][4] += 1
            elif first and second:
                counts[i][0] += 1
            elif first:
                counts[i][1] += 1
            elif second:
                counts[i][2] += 1
            else:
                counts[i][3] += 1

    def summary(values):
        union = sum(values[:3])
        return Stage(*values, Fraction(values[0], union) if union else None)

    return Opportunities(len(keys), len(x) - len(keys), len(y) - len(keys),
                         tuple(sorted(campaigns)), *map(summary, counts), tuple(origins))


def compare(left: Outcome, right: Outcome) -> Contrast:
    """Left minus right, including both-flat days. Never repair missing dates."""
    if (type(left) is not Outcome or type(right) is not Outcome or not left.valid or not right.valid
            or left.policy == right.policy or left.profile != right.profile
            or left.partition != right.partition or not left.days or left.days != right.days
            or left.start_ms != right.start_ms or left.end_ms != right.end_ms
            or left.end_ms <= left.start_ms):
        raise InputError("incompatible-contrast")
    n = len(left.days)
    x, y = left.daily, right.daily
    if (len(x) != n or len(y) != n or any(a >= b for a, b in zip(left.days, left.days[1:]))
            or sum(x) != left.net or sum(y) != right.net):
        raise InputError("unreconciled-contrast")

    daily = tuple(a - b for a, b in zip(x, y, strict=True))
    net = sum(daily)
    mean = Fraction(net, n)
    variance = sum((q - mean) ** 2 for q in daily) / (n - 1) if n > 1 else None
    active = set(left.active_days) | set(right.active_days)
    indices = tuple(i for i, day in enumerate(left.days) if day in active)
    losses = tuple(day for day, a, b in zip(left.days, x, y, strict=True) if a < 0 and b < 0)
    return Contrast(left.policy, right.policy, left.days, tuple(left.days[i] for i in indices),
                    left.net, right.net, daily, net, mean, variance, _correlation(x, y),
                    _correlation(tuple(x[i] for i in indices), tuple(y[i] for i in indices)),
                    losses, _exposure(left, right),
                    _opportunities(left.opportunities, right.opportunities))
