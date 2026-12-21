"""P23-S03 desk exercise. Invented descriptions only, no payload reader or grant."""

from dataclasses import dataclass, replace
from datetime import datetime, timedelta, timezone


@dataclass(frozen=True)
class Description:
    instrument: str
    start: str
    until: str
    offset_hours: int | None = 0  # explicit and constant for this invented chunk only


# The fixture registry, rather than the caller's display name, supplies the
# instrument and entire stored chunk. The keys below are invented identities.
FIXTURES = {
    "spent": Description("EURUSD", "2025-07-01", "2025-07-02"),
    "wide": Description("EURUSD", "2025-12-31", "2026-01-03"),
    "peer": Description("GBPUSD", "2026-11-01", "2026-11-02"),
    "alias": Description("EURUSD", "2024-10-15", "2024-10-16"),
    "legacy": Description("EURUSD", "2023-07-01", "2023-07-02"),
    "early": Description("EURUSD", "2018-10-08", "2018-10-09"),
    "unassigned": Description("EURUSD", "2026-01-01", "2026-01-03"),
    "shifted": Description("EURUSD", "2026-01-01", "2026-01-03", 2),
    "tail": Description("EURUSD", "2026-09-30", "2026-10-01"),
    "unknown-clock": Description("EURUSD", "2026-01-01", "2026-01-02", None),
    "bad-range": Description("EURUSD", "2026-01-02", "2026-01-01"),
}


@dataclass(frozen=True)
class Request:
    identity: str
    display_name: str
    use: str = "development"
    before: timedelta = timedelta()
    after: timedelta = timedelta()


def screen(request, windows):
    """Explain a block. Dates are illustrative UTC bounds, never actual feed mappings."""
    item = FIXTURES.get(request.identity)
    if not item:
        return "UNVERIFIED_IDENTITY"
    if item.offset_hours is None:
        return "UNKNOWN_CLOCK"
    if request.use not in ("warmup", "development", "validation", "settlement"):
        return "UNKNOWN_USE"
    if min(request.before, request.after) < timedelta():
        return "BAD_RANGE"
    zone = timezone(timedelta(hours=item.offset_hours))
    start, end = (datetime.fromisoformat(t).replace(tzinfo=zone).astimezone(timezone.utc)
                  for t in (item.start, item.until))
    if end <= start:
        return "BAD_RANGE"
    # Screen the *whole* chunk plus any context, correction or settlement margin.
    start -= request.before
    end += request.after
    reasons = set()
    for row in windows:
        if row["instrument"] != item.instrument:
            continue
        a = row["start_label"] or "0001-01-01"
        b = row["until_label_exclusive"] or "9999-12-31"
        if start < datetime.fromisoformat(b).replace(tzinfo=timezone.utc) and (
                datetime.fromisoformat(a).replace(tzinfo=timezone.utc) < end):
            if row[request.use] != "CLOSED":
                raise ValueError("unexpected permission in desk register")
            reasons.add(row["policy"])
    reasons.discard("UNASSIGNED")
    return "+".join(sorted(reasons)) or "NO_ASSIGNMENT"


def demonstrate(windows):
    original = Request("spent", "holdout-2025.csv", "validation")
    cases = [
        (original, "CONSUMED"),
        (replace(original, display_name="unused-2032.csv"), "CONSUMED"),
        (Request("alias", "EURUSD.other.csv"), "OCTOBER_EXCLUDED"),
        (Request("wide", "January-2026-only.csv"), "CONSUMED"),
        (Request("legacy", "alternative-broker.csv"), "LEGACY_BLOCK"),
        (Request("peer", "benchmark.csv", "warmup"), "RESERVED"),
        (Request("early", "independent.csv"), "DISPLAYED_LABELS"),
        (Request("unassigned", "boundary.csv"), "NO_ASSIGNMENT"),
        (Request("unassigned", "history.csv", "warmup", before=timedelta(seconds=1)), "CONSUMED"),
        (Request("shifted", "server-midnight.csv"), "CONSUMED"),
        (Request("tail", "on-boundary.csv"), "NO_ASSIGNMENT"),
        (Request("tail", "last-exit.csv", "settlement", after=timedelta(seconds=1)), "QUARANTINE"),
        (Request("unknown-clock", "UTC.csv"), "UNKNOWN_CLOCK"),
        (Request("unknown", "unused-2032.csv"), "UNVERIFIED_IDENTITY"),
        (Request("bad-range", "incorrect.csv"), "BAD_RANGE"),
        (Request("tail", "preview.csv", "preview"), "UNKNOWN_USE"),
    ]
    for request, expected in cases:
        result = screen(request, windows)
        if result != expected:
            raise ValueError(f"{request.display_name}: {result} instead of {expected}")
        print(f"  {request.display_name} ({request.identity}) -> {result}")
    return len(cases)


def adjacent_weeks(weeks):
    """Count opportunities allowed by a hypothetical calendar, before chart rules."""
    # A None state is an unresolved schedule. Do not silently drop it.
    if any(not isinstance(flag, bool) for week in weeks for flag in week):
        return None
    return sum(full and next_open for (full, _), (_, next_open) in zip(weeks, weeks[1:]))


def check_calendar():
    regular = [(True, True)] * 105
    lost_opens = regular.copy()
    for i in (7, 26, 45, 73, 98):
        lost_opens[i] = (True, False)
    # One interrupted week can remove two distinct pairs. Do not compress time.
    interrupted = regular.copy()
    interrupted[50] = (False, False)
    unknown = regular.copy()
    unknown[50] = (None, True)
    counts = [adjacent_weeks(group) for group in (regular, lost_opens, interrupted, unknown)]
    if counts != [104, 99, 102, None]:
        raise ValueError(f"calendar check failed: {counts}")
    return counts
