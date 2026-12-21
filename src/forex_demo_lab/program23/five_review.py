"""S15. Reconcile complete synthetic cells and compare the two morning prices."""

from dataclasses import dataclass
from fractions import Fraction

from .balances import Account, CAPITAL, ZERO
from .cutoffs import bar_deadline, due
from .events import Event, InputError, Quote
from .fingerprints import input_digest
from .five_minute import Candidate, Receipt
from .intents import Fill, Signal
from .jea_a import Panel
from .mayne_map import Origin
from .mayne_shift import Shift
from .ote import Decision, POLICIES
from .pilot import Day, _days, difference
from .prices import Terms
from .sequence import MAX_EVENTS
from .silver import Study
from .sizing import Size


@dataclass(frozen=True, slots=True)
class Outcome:
    chart: Decision | Origin | Shift
    reason: str
    signal: Signal | None
    activation: Quote | None
    terms: Terms | None
    size: Size | None
    entry: Quote | None
    exit: Quote | None
    fills: tuple[Fill, ...]
    net: Fraction


@dataclass(frozen=True, slots=True)
class Report:
    panel: Panel | Study
    policy: str
    profile: str
    source_digest: str
    rows: tuple[Receipt | None, ...]
    state: Account
    days: tuple[Day, ...]
    outcomes: tuple[Outcome, ...]


def _outcomes(rows, policy):
    charts, signals, blocked, steps = {}, {}, {}, {}
    for row in rows:
        if row is None:
            continue
        for item in row.events:
            if isinstance(item, (Decision, Origin)):
                charts[item.number] = item
            elif isinstance(item, Shift):
                charts[item.origin.number] = item
        r = row.execution
        for signal in r.signals:
            if signal.origin in signals:
                raise InputError("duplicate-proposal")
            signals[signal.origin] = signal
            if signal.origin != r.selected:
                blocked[signal.origin] = "occupied" if r.prior else "priority"
        if r.prior or r.selected is not None:
            n = r.prior.signal.origin if r.prior else r.selected
            steps.setdefault(n, []).append(row)
    for number, item in charts.items():
        signal = signals.pop(number, None)
        reason = item.reason or blocked.get(number, "")
        if isinstance(item, Decision) and not reason and item.leg:
            reason = item.price(policy).reason
        activation = terms = size = entry = exit_quote = None
        net, fills = ZERO, []
        for row in steps.pop(number, ()):
            r, update = row.execution, row.update
            if r.vetoes:
                reason = r.vetoes[0]
            if r.active and r.active.terms and not terms:
                activation, terms = update.step.event, r.active.terms
                size = update.state.commitment.size
            if update.entered:
                entry = update.step.event
            if update.exited:
                exit_quote, reason = update.step.event, r.fills[-1].kind
            fills.extend(r.fills)
            net += update.gross - update.fees - update.carry
        if not reason or bool(entry) != bool(exit_quote):
            raise InputError("incomplete-five-outcome")
        yield Outcome(item, reason, signal, activation, terms, size, entry, exit_quote,
                      tuple(fills), net)
    if signals or steps:
        raise InputError("orphaned-five-order")


def run(panel: Panel | Study, tape: tuple[Event, ...], policy: str, profile: str) -> Report:
    if type(tape) is not tuple or not 1 <= len(tape) <= MAX_EVENTS:
        raise InputError("invalid-five-tape")
    source = input_digest(tape)
    cell = Candidate(panel, policy, profile)
    rows = tuple(cell.push(event) for event in tape)
    state = cell.finish()
    days = _days(panel, profile, rows, state)
    outcomes = tuple(_outcomes(rows, policy))
    if CAPITAL + sum(o.net for o in outcomes) != state.cash:
        raise InputError("unreconciled-five")
    return Report(panel, policy, profile, source, rows, state, days, outcomes)


@dataclass(frozen=True, slots=True)
class Match:
    key: str
    category: str
    deep: Outcome
    midpoint: Outcome
    extreme: Quote | None
    depth: Fraction | None


def _match(left, right, rows, partition):
    item = left.chart
    if item != right.chart:
        raise InputError("different-morning")
    if left.entry:
        category = "both" if right.entry else "deep-only"
    else:
        category = "midpoint-only" if right.entry else "neither"
    leg = item.leg
    extreme = depth = None
    if leg and not leg.reason:
        # A descriptive path even after a fill or cancellation. Never feed a
        # later extension or the future lowest ask back into the decision.
        end = min(bar_deadline("ICT-B", leg.m), partition.last_entry_ms)
        buy = item.morning.plan.side == "buy"
        for row in rows:
            if not row:
                continue
            q = row.update.step.event
            if q.order <= leg.v_quote.order:
                continue
            if due(q, end):
                break
            if type(q) is Quote and q.tradeable:
                value = Fraction(leg.v - (q.ask if buy else q.bid), leg.v - leg.u)
                if depth is None or value > depth:
                    depth, extreme = value, q
    return Match(item.key, category, left, right, extreme, depth)


@dataclass(frozen=True, slots=True)
class Comparison:
    deep: Report
    midpoint: Report
    matches: tuple[Match, ...]
    daily_difference: tuple[Fraction, ...]


def compare(study: Study, tape: tuple[Event, ...], profile: str, *, reverse=False) -> Comparison:
    order = reversed(POLICIES) if reverse else POLICIES
    cells = {policy: run(study, tape, policy, profile) for policy in order}
    a, b = (cells[p] for p in POLICIES)
    if (tuple(r.events if r else None for r in a.rows)
            != tuple(r.events if r else None for r in b.rows)):
        raise InputError("divergent-morning-path")
    matches = tuple(_match(x, y, a.rows, study.partition)
                    for x, y in zip(a.outcomes, b.outcomes, strict=True))
    daily = difference(a, b)
    if sum(daily) != sum(m.deep.net - m.midpoint.net for m in matches):
        raise InputError("unreconciled-pair")
    return Comparison(a, b, matches, daily)
