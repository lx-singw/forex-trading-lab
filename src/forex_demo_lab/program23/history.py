"""S27 minimum-history tests on invented summaries. Never authorizes a data read."""

from dataclasses import dataclass

from .events import InputError, integer
from .panel import CORE, REFERENCES


@dataclass(frozen=True, slots=True)
class History:
    policy: str
    start_ms: int
    as_of_ms: int
    eligible_weeks: int
    observed: tuple[tuple[str, int], ...]
    continuous: bool = True
    flat: bool = True


def minima(policy):
    """Numeric history floors only. Keep intraday setup evidence in the actual detector."""
    if type(policy) is not str or policy not in CORE:
        raise InputError("unknown-history")
    if policy in REFERENCES:
        return {} if policy == "CASH" else {"H1": 201}
    if policy.startswith("CL-"):
        return dict(H4=120, H1=201, M15=120, M5=120)
    if policy.startswith("JEA-"):
        return dict(W1=120, D1=120, H4=120, H1=201, M15=120, M10=120)
    if policy.startswith("IE-"):
        # Count complete parents individually. Aggregate child totals can hide holes.
        return dict(H4=120, H1=201, complete_sixteens=120)
    if policy.startswith("TM-"):
        result = dict(full_W1=120, H4=120, H1=201, M15=240, M5=240)
        if policy in ("TM-E", "TM-E0"):
            result.update(regular_London_days=20, overnight_quarters=28)
        return result
    return dict(prior_regular_NY_day=1, evening=1)


def shortfalls(start_ms: int, histories: tuple[History, ...]) -> tuple[tuple[str, str], ...]:
    """Hold a common start on any shortage. Never roll one account forward."""
    integer(start_ms, minimum=1)
    if type(histories) is not tuple or len(histories) != len(CORE):
        raise InputError("missing-history")
    issues, seen = [], set()
    for row in histories:
        if type(row) is not History:
            raise InputError("invalid-history")
        p = row.policy
        floors = minima(p)
        integer(row.start_ms)
        integer(row.as_of_ms)
        integer(row.eligible_weeks, minimum=0)
        if (p in seen or row.start_ms != start_ms or row.as_of_ms > start_ms
                or type(row.observed) is not tuple or row.continuous is not True
                or row.flat is not True):
            raise InputError("incompatible-history")
        seen.add(p)
        if row.eligible_weeks < 120:
            issues.append((p, "eligible_weeks"))
        counts = {}
        for item in row.observed:
            if (type(item) is not tuple or len(item) != 2 or type(item[0]) is not str
                    or item[0] not in floors or item[0] in counts):
                raise InputError("invalid-history-grid")
            integer(item[1], minimum=0)
            counts[item[0]] = item[1]
        issues.extend((p, grid) for grid, minimum in floors.items() if counts.get(grid, 0) < minimum)
    return tuple(sorted(issues))
