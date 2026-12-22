"""S18. Reconcile weekly origins and compare London dates before and after funding."""

from dataclasses import dataclass, replace
from datetime import time, timedelta
from fractions import Fraction

from .balances import Account, ZERO
from .civil import NY, civil_ms, local_at
from .events import Event, InputError, Quote
from .fingerprints import input_digest
from .fourth import LONDON, Candidate, Path, Receipt
from .funding import _snapshot
from .intents import Fill, Signal
from .pilot import Day, _days, difference
from .prices import Terms
from .sequence import MAX_EVENTS
from .silver import Study
from .sizing import Size


@dataclass(frozen=True, slots=True)
class Outcome:
    path: Path
    reason: str = ""
    offered: Path | None = None
    signal: Signal | None = None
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
    def room(self):
        if self.terms:
            plan = self.terms.plan
            return Fraction(self.terms.target - plan.entry, plan.entry - plan.stop)
        return None

    @property
    def weekly_closes(self):
        """New York Friday boundaries crossed by a funded position."""
        if not self.entry:
            return 0
        start, end = self.entry.receipt_bounds[1], self.exit.receipt_bounds[1]
        day = local_at(start, NY).date()
        friday = day + timedelta(days=(4 - day.weekday()) % 7)
        count = 0
        while (close := civil_ms(friday, time(17), NY)) <= end:
            count += start < close
            friday += timedelta(days=7)
        return count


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


def _charge(item, row):
    r, u = row.execution, row.update
    event = u.step.event
    if r.selected is not None and r.active:
        item = replace(item, ready_ms=r.active.ready_ms)
    if r.vetoes:
        item = replace(item, decision=event, reason=row.veto or r.vetoes[0])
    if u.entered:
        if (not event.ready_after(item.ready_ms)
                or event.receipt_bounds[1] >= item.signal.expires_ms
                or item.signal.frame == "TM_W1" and event.source_bounds[0] < item.path.opening_ms):
            raise InputError("mistimed-f4-entry")
        item = replace(item, decision=event, entry=event, terms=r.active.terms,
                       size=u.state.commitment.size)
    if u.exited:
        item = replace(item, exit=event, reason=r.fills[-1].kind)
    if r.fills or u.carry:
        item = replace(item, fills=item.fills + r.fills, gross=item.gross + u.gross,
                       fees=item.fees + u.fees, carry=item.carry + u.carry)
    return item


def _outcomes(policy, rows, final):
    origins = {}
    for row in rows:
        if not row:
            continue
        r = row.execution
        proposals = {}
        for path in row.events:
            n = path.number
            prior = origins.get(n)
            if prior and prior.path.terminal:
                raise InputError("repeated-f4-origin")
            origins[n] = replace(prior, path=path) if prior else Outcome(path)
            proposal = path.proposal(policy)
            if proposal:
                proposals[n] = path, proposal
        if tuple(s for _, s in proposals.values()) != r.signals:
            raise InputError("different-f4-offer")
        for n, (path, signal) in proposals.items():
            if origins[n].signal or signal.origin != n:
                raise InputError("repeated-f4-attempt")
            reason = "" if r.selected == n else "occupied"
            origins[n] = replace(origins[n], offered=path, signal=signal, reason=reason)
        # A new weekly failure may publish while an older trade is still held.
        n = r.prior.signal.origin if r.prior else r.selected
        if n is not None:
            origins[n] = _charge(origins[n], row)
    for n, result in origins.items():
        path = result.path
        if not result.signal:
            reason = path.reason if policy == "TM-A" else path.skip(policy)
            result = origins[n] = replace(result, reason=reason)
        if (not path.terminal or not result.reason
                or bool(result.entry) != bool(result.exit)
                or not result.entry and (result.gross or result.fees or result.carry)):
            raise InputError("incomplete-f4-opportunity")
    for flow in ("gross", "fees", "carry"):
        if sum(getattr(o, flow) for o in origins.values()) != getattr(final, flow):
            raise InputError("unreconciled-f4-flow")
    return tuple(origins[n] for n in sorted(origins))


def run(study: Study, tape: tuple[Event, ...], policy: str, profile: str) -> Book:
    if type(tape) is not tuple or not 1 <= len(tape) <= MAX_EVENTS:
        raise InputError("invalid-f4-tape")
    source = input_digest(tape)
    cell = Candidate(study, policy, profile)
    rows = tuple(cell.push(e) for e in tape)
    state = cell.finish()
    outcomes = _outcomes(policy, rows, state)
    if policy in LONDON and len(outcomes) != len(study.sessions) + len(study.holidays):
        raise InputError("missing-london-date")
    return Book(_snapshot(study), policy, profile, source, rows, state,
                _days(study, profile, rows, state), outcomes)


def _group(turn, reclaim):
    if turn:
        return "both" if reclaim else "turn-only"
    return "reclaim-only" if reclaim else "neither"


@dataclass(frozen=True, slots=True)
class Match:
    turn: Outcome
    reclaim: Outcome

    @property
    def raw(self):
        return _group(self.turn.signal, self.reclaim.signal)

    @property
    def funded(self):
        return _group(self.turn.entry, self.reclaim.entry)

    @property
    def contribution(self):
        return self.turn.net - self.reclaim.net

    @property
    def delay_ms(self):
        if self.turn.entry and self.reclaim.entry:
            return self.turn.entry.source_ms - self.reclaim.entry.source_ms
        return None


@dataclass(frozen=True, slots=True)
class Comparison:
    turn: Book
    reclaim: Book
    matches: tuple[Match, ...]
    daily_difference: tuple[Fraction, ...]


def pair(turn: Book, reclaim: Book) -> Comparison:
    """Align all funded London dates including both skips and one-sided fills."""
    if ((turn.policy, reclaim.policy) != LONDON or turn.source_digest != reclaim.source_digest
            or turn.panel != reclaim.panel or turn.profile != reclaim.profile
            or len(turn.rows) != len(reclaim.rows) or len(turn.outcomes) != len(reclaim.outcomes)
            or any((a and (a.update.step.event, a.events)) != (b and (b.update.step.event, b.events))
                   for a, b in zip(turn.rows, reclaim.rows, strict=True))):
        raise InputError("incompatible-london-books")
    for book in (turn, reclaim):
        if (book.outcomes != _outcomes(book.policy, book.rows, book.state)
                or book.days != _days(book.panel, book.profile, book.rows, book.state)):
            raise InputError("altered-london-summary")
    matches = []
    for a, b in zip(turn.outcomes, reclaim.outcomes, strict=True):
        if a.path != b.path:
            raise InputError("different-london-origin")
        if a.path.opening.start_ms >= turn.panel.funded_ms:
            matches.append(Match(a, b))
    daily = difference(turn, reclaim)
    if sum(daily) != sum(m.contribution for m in matches):
        raise InputError("unreconciled-london-difference")
    return Comparison(turn, reclaim, tuple(matches), daily)


def compare(study: Study, tape: tuple[Event, ...], profile: str, *, reverse=False) -> Comparison:
    order = reversed(LONDON) if reverse else LONDON
    books = {policy: run(study, tape, policy, profile) for policy in order}
    return pair(*(books[policy] for policy in LONDON))
