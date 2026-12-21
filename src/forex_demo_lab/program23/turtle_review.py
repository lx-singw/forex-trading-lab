"""S17. Pair the two real-time decisions on every invented New York morning."""

from dataclasses import dataclass, replace
from fractions import Fraction

from .balances import Account, ZERO
from .events import Event, InputError, Quote
from .fingerprints import input_digest
from .intents import Fill, Signal
from .pilot import Day, _days, difference
from .prices import Terms
from .sequence import MAX_EVENTS
from .silver import Study
from .sizing import Size
from .turtle import POLICIES, Candidate, Path, Receipt


@dataclass(frozen=True, slots=True)
class Outcome:
    path: Path
    reason: str = ""
    signal: Signal | None = None
    trigger: Quote | None = None
    ready_ms: int | None = None
    decision: Event | None = None
    entry: Quote | None = None
    exit: Quote | None = None
    terms: Terms | None = None
    size: Size | None = None
    fills: tuple[Fill, ...] = ()
    gross: Fraction = ZERO
    fees: Fraction = ZERO
    carry: Fraction = ZERO

    @property
    def net(self):
        return self.gross - self.fees - self.carry

    @property
    def remaining_ms(self):
        if self.entry:
            return self.signal.expires_ms - self.entry.receipt_bounds[1]
        return None

    @property
    def room(self):
        if not self.terms:
            return None
        plan = self.terms.plan
        return Fraction(self.terms.target - plan.entry, plan.entry - plan.stop)

    @property
    def stop_gap(self):
        if self.reason == "stop":
            side = self.exit.bid if self.path.sign == 1 else self.exit.ask
            return self.path.sign * (self.terms.plan.stop - side)
        return None


@dataclass(frozen=True, slots=True)
class Book:
    panel: Study
    policy: str
    profile: str
    source_digest: str
    rows: tuple[Receipt | None, ...]
    state: Account
    days: tuple[Day, ...]
    outcomes: tuple[Outcome, ...]


def _outcomes(policy, rows, final):
    plans = {}
    for row in rows:
        if not row:
            continue
        r, u = row.execution, row.update
        event = u.step.event
        for path in row.events:
            if path.stage == "plan":
                if path.number in plans:
                    raise InputError("duplicate-turtle-day")
                plans[path.number] = Outcome(path)
            else:
                plans[path.number] = replace(plans[path.number], path=path)
        for signal in r.signals:
            n = signal.origin
            item = plans[n]
            if item.trigger or item.path.proposal(policy) != signal:
                raise InputError("invalid-turtle-attempt")
            reason = "" if r.selected == n else "occupied"
            plans[n] = replace(item, signal=signal, trigger=event, reason=reason)
        n = r.prior.signal.origin if r.prior else r.selected
        if n is None:
            continue
        item = plans[n]
        if r.selected and r.active:
            item = replace(item, ready_ms=r.active.ready_ms)
        if r.vetoes:
            item = replace(item, decision=event, reason=row.veto or r.vetoes[0])
        if u.entered:
            if (not event.ready_after(item.ready_ms)
                    or event.receipt_bounds[1] >= item.signal.expires_ms):
                raise InputError("mistimed-turtle-entry")
            item = replace(item, decision=event, entry=event, terms=r.active.terms,
                           size=u.state.commitment.size)
        if u.exited:
            item = replace(item, exit=event, reason=r.fills[-1].kind)
        if r.fills or u.carry:
            item = replace(item, fills=item.fills + r.fills, gross=item.gross + u.gross,
                           fees=item.fees + u.fees, carry=item.carry + u.carry)
        plans[n] = item
    for n, result in plans.items():
        path = result.path
        expected = path.contact if policy == "ICT-G" else path.recovery
        if not result.trigger:
            result = plans[n] = replace(result, reason=path.reason)
        if (not path.terminal or not result.reason or expected != result.trigger
                or bool(result.entry) != bool(result.exit)
                or not result.entry and (result.gross or result.fees or result.carry)):
            raise InputError("incomplete-turtle-day")
    for flow in ("gross", "fees", "carry"):
        if sum(getattr(o, flow) for o in plans.values()) != getattr(final, flow):
            raise InputError("unreconciled-turtle-flow")
    return tuple(plans[n] for n in sorted(plans))


def run(study: Study, tape: tuple[Event, ...], policy: str, profile: str) -> Book:
    if type(tape) is not tuple or not 1 <= len(tape) <= MAX_EVENTS:
        raise InputError("invalid-turtle-tape")
    source = input_digest(tape)
    cell = Candidate(study, policy, profile)
    rows = tuple(cell.push(e) for e in tape)
    state = cell.finish()
    days = _days(study, profile, rows, state)
    outcomes = _outcomes(policy, rows, state)
    if len(outcomes) != len(study.sessions) + len(study.holidays):
        raise InputError("missing-turtle-day")
    return Book(study, policy, profile, source, rows, state, days, outcomes)


def _group(g, control):
    if g:
        return "both" if control else "breach-only"
    return "return-only" if control else "neither"


@dataclass(frozen=True, slots=True)
class Match:
    immediate: Outcome
    recovery: Outcome

    @property
    def raw(self):
        return _group(self.immediate.trigger, self.recovery.trigger)

    @property
    def funded(self):
        return _group(self.immediate.entry, self.recovery.entry)

    @property
    def contribution(self):
        return self.immediate.net - self.recovery.net

    @property
    def delay_ms(self):
        if self.immediate.entry and self.recovery.entry:
            return self.recovery.entry.source_ms - self.immediate.entry.source_ms
        return None

    @property
    def improvement(self):
        if self.immediate.entry and self.recovery.entry:
            return self.immediate.path.sign * (
                self.recovery.terms.plan.entry - self.immediate.terms.plan.entry)
        return None


@dataclass(frozen=True, slots=True)
class Comparison:
    immediate: Book
    recovery: Book
    matches: tuple[Match, ...]
    daily_difference: tuple[Fraction, ...]


def pair(g: Book, control: Book) -> Comparison:
    if ((g.policy, control.policy) != POLICIES or g.source_digest != control.source_digest
            or g.panel != control.panel or g.profile != control.profile
            or len(g.rows) != len(control.rows) or len(g.outcomes) != len(control.outcomes)
            or any((a and (a.update.step.event, a.events)) != (b and (b.update.step.event, b.events))
                   for a, b in zip(g.rows, control.rows, strict=True))):
        raise InputError("incompatible-turtle-books")
    for book in (g, control):
        if (book.outcomes != _outcomes(book.policy, book.rows, book.state)
                or book.days != _days(book.panel, book.profile, book.rows, book.state)):
            raise InputError("altered-turtle-summary")
    matches = []
    for a, b in zip(g.outcomes, control.outcomes, strict=True):
        if a.path != b.path or b.trigger and not a.trigger:
            raise InputError("different-turtle-opportunity")
        if a.path.plan.side:
            matches.append(Match(a, b))
    daily = difference(g, control)
    if sum(daily) != sum(m.contribution for m in matches):
        raise InputError("unreconciled-turtle-difference")
    return Comparison(g, control, tuple(matches), daily)


def compare(study: Study, tape: tuple[Event, ...], profile: str, *, reverse=False) -> Comparison:
    order = reversed(POLICIES) if reverse else POLICIES
    books = {policy: run(study, tape, policy, profile) for policy in order}
    return pair(*(books[policy] for policy in POLICIES))
