"""Reconcile paired ICT hours, including abstentions and money left after costs."""

from dataclasses import dataclass
from fractions import Fraction

from .balances import Account, CAPITAL, ZERO
from .civil import Window, ict_windows
from .events import Event, InputError, Quote
from .fingerprints import input_digest
from .ict_plan import Plan
from .pilot import Day, _days
from .pivots import pivot_checks
from .sequence import MAX_EVENTS
from .silver import POLICIES, Attempt, Receipt, Room, Silver, Study, hours


@dataclass(frozen=True, slots=True)
class Context:
    """Optional observations only. None means no applicable, proven reference."""

    strong: bool
    raid: bool | None
    close_beyond_k: bool | None


def _context(attempt, bars, quotes):
    # Compute only from the M5 prefix through N. A is a separate experiment.
    _, m, n = attempt.gap.bars
    before = [b for b in bars if b.slot < m.slot][-10:]
    bodies = sorted(abs(b.close - b.open) for b in before)
    buy = attempt.gap.side == "buy"
    strong = (len(bodies) == 10 and bodies[4] + bodies[5] > 0
              and abs(m.close - m.open) >= bodies[4] + bodies[5]
              and 4 * (m.high - m.close if buy else m.close - m.low) <= m.high - m.low)
    windows = ict_windows(attempt.plan.day)
    scope = windows["pivots"]
    unknown = Context(strong, None, None)
    if n.end_ms <= scope.end_ms:
        return unknown
    morning = tuple(b for b in bars if scope.start_ms <= b.start_ms < scope.end_ms)
    # A tie that matters only to the descriptive map must not invalidate C.
    if any(b.earliest_ms < scope.end_ms <= b.published_ms for b in morning):
        return unknown
    checks = pivot_checks(morning, "ICT", before_ms=scope.end_ms)
    j = next((p for p in reversed(checks) if p.kind == ("low" if buy else "high")), None)
    k = next((p for p in reversed(checks) if p.kind == ("high" if buy else "low")), None)
    sign = 1 if buy else -1
    if (not j or not k or k.center.slot <= j.center.slot
            or (k.level - j.level) * sign <= 0 or (attempt.plan.target - k.level) * sign <= 0):
        return unknown
    earlier = [q for q in quotes if j.center.end_ms <= q.source_ms < scope.end_ms]
    if (not earlier or (earlier[-1].bid - j.level) * sign <= 0
            or (earlier[-1].bid - k.level) * sign >= 0
            or any((q.bid - j.level) * sign < 0 or q.source_ms >= k.center.end_ms
                   and (q.bid - k.level) * sign > 0 for q in earlier)):
        return unknown
    stop = min(m.start_ms, windows["raids"].end_ms)
    raid = any((q.bid - j.level) * sign < 0 for q in quotes if scope.end_ms <= q.source_ms < stop)
    return Context(strong, raid, (m.close - k.level) * sign > 0)


@dataclass(frozen=True, slots=True)
class Hour:
    plan: Plan
    window: Window
    reason: str
    attempt: Attempt | None = None
    context: Context | None = None
    room: Room | None = None
    entry: Quote | None = None
    exit: Quote | None = None
    steps: int = 0
    remaining_ms: int | None = None
    net: Fraction = ZERO


@dataclass(frozen=True, slots=True)
class Report:
    policy: str
    profile: str
    source_digest: str
    rows: tuple[Receipt | None, ...]
    state: Account
    days: tuple[Day, ...]
    windows: tuple[Hour, ...]


def _hours(study, policy, rows):
    plans, attempts, steps = {}, {}, {}
    bars, quotes = [], []
    for row in rows:
        if row is None:
            continue
        r, event = row.execution, row.update.step.event
        for plan in row.plans:
            plans[plan.day] = plan
        if type(event) is Quote and event.tradeable:
            quotes.append(event)
        bars.extend(b for b in r.publication.bars if b.frame == "M5")
        for a in row.attempts:
            if a.window.start_ms in attempts:
                raise InputError("duplicate-window")
            attempts[a.window.start_ms] = a, _context(a, bars, quotes)
        if r.prior:
            steps.setdefault(r.prior.signal.origin, []).append(row)
        if r.selected is not None:
            steps.setdefault(r.selected, []).append(row)
    for day, plan in sorted(plans.items()):
        for w in hours(day, policy):
            if w.start_ms not in attempts:
                yield Hour(plan, w, plan.reason or "no-aligned-gap")
                continue
            a, context = attempts[w.start_ms]
            reason = a.vetoes[0] if a.vetoes else ""
            room = entry = exit_quote = remaining = None
            net, volume = ZERO, 0
            for row in steps.pop(a.number, ()):
                r, update = row.execution, row.update
                if row.room:
                    room = row.room
                if r.vetoes:
                    reason = r.vetoes[0]
                if update.entered:
                    entry, volume = update.step.event, update.entered
                    start = study.partition.window(policy, w.start_ms)[0]
                    remaining = start - entry.receipt_bounds[1]
                if update.exited:
                    exit_quote, reason = update.step.event, r.fills[-1].kind
                net += update.gross - update.fees - update.carry
            if not reason or bool(entry) != bool(exit_quote):
                raise InputError("unfinished-window")
            yield Hour(plan, w, reason, a, context, room, entry, exit_quote, volume, remaining, net)
    if steps:
        raise InputError("orphaned-order")


def assess(study: Study, tape: tuple[Event, ...], policy: str, profile: str) -> Report:
    if type(tape) is not tuple or not 1 <= len(tape) <= MAX_EVENTS:
        raise InputError("invalid-silver-tape")
    source = input_digest(tape)
    run = Silver(study, policy, profile)
    rows = tuple(run.push(event) for event in tape)
    state = run.finish()
    days = _days(study, profile, rows, state)
    windows = tuple(_hours(study, policy, rows))
    if (len(windows) != 3 * (len(study.sessions) + len(study.holidays))
            or CAPITAL + sum(w.net for w in windows) != state.cash):
        raise InputError("unreconciled-hours")
    return Report(policy, profile, source, rows, state, days, windows)


def paired(study: Study, tape: tuple[Event, ...], profile: str, *, reverse=False):
    """Each lane rebuilds its own triples and capacity. Return primary first."""
    order = reversed(POLICIES) if reverse else POLICIES
    runs = {policy: assess(study, tape, policy, profile) for policy in order}
    primary, later = (runs[p] for p in POLICIES)
    if (primary.source_digest != later.source_digest
            or [d.day for d in primary.days] != [d.day for d in later.days]
            or [w.plan for w in primary.windows] != [w.plan for w in later.windows]):
        raise InputError("unpaired-silver")
    return primary, later
