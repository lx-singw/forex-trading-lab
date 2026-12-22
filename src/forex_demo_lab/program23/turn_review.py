"""S21. Audit each structural turn, including unused orders and partial sales."""

from dataclasses import dataclass, replace
from fractions import Fraction

from . import cameron, cl_ledger, ict_breaker, pilot, raid_review
from .balances import Account, ZERO
from .events import Event, InputError, Quote
from .fingerprints import input_digest
from .funding import _snapshot
from .intents import Fill, Signal
from .jea_a import Panel
from .prices import Terms
from .sequence import MAX_EVENTS
from .silver import Study
from .sizing import Size
from .turn import Candidate, Receipt


@dataclass(frozen=True, slots=True)
class Outcome:
    path: ict_breaker.Path | cameron.Path
    reason: str
    signal: Signal | None
    ready_ms: int | None = None
    activation: Quote | None = None
    terms: Terms | None = None
    size: Size | None = None
    entry: Quote | None = None
    first: Quote | None = None
    exit: Quote | None = None
    fills: tuple[Fill, ...] = ()
    gross: Fraction = ZERO
    fees: Fraction = ZERO
    carry: Fraction = ZERO

    @property
    def net(self):
        return self.gross - self.fees - self.carry


@dataclass(frozen=True, slots=True)
class Book:
    panel: Study | Panel
    policy: str
    profile: str
    source_digest: str
    rows: tuple[Receipt | None, ...]
    state: Account
    days: tuple[pilot.Day, ...]
    outcomes: tuple[Outcome, ...]


def _charge(o, row):
    r, u = row.execution, row.update
    q = u.step.event
    if r.vetoes:
        o = replace(o, reason=r.vetoes[0])
    if r.selected is not None and r.active:
        o = replace(o, ready_ms=r.active.ready_ms)
    if u.state.reserved and not r.before.reserved:
        if not q.ready_after(o.ready_ms) or q.receipt_bounds[1] >= o.signal.expires_ms:
            raise InputError("mistimed-turn")
        o = replace(o, activation=q, terms=r.active.terms, size=u.state.commitment.size)
    if u.entered:
        if not o.activation or q.order <= o.activation.order or q.receipt_bounds[1] >= o.signal.expires_ms:
            raise InputError("invalid-turn-entry")
        o = replace(o, entry=q)
    if any(f.kind == "first" for f in r.fills):
        o = replace(o, first=q)
    if u.exited and not u.state.held:
        o = replace(o, exit=q, reason=r.fills[-1].kind)
    if r.fills or u.carry:
        o = replace(o, fills=o.fills + r.fills, gross=o.gross + u.gross,
                    fees=o.fees + u.fees, carry=o.carry + u.carry)
    return o


def _outcomes(panel, rows, final):
    seen, decisions = set(), {}
    for row in rows:
        if row is None:
            continue
        r, offered = row.execution, []
        for p in row.events:
            n = p.number
            if n in decisions:
                raise InputError("repeated-turn")
            seen.add(n)
            if not p.terminal:
                continue
            signal, reason = p.proposal(), p.reason
            if signal:
                confirmation = p.c if isinstance(p, cameron.Path) else p.m
                if confirmation.order != row.update.step.order or signal.watch_ms != confirmation.end_ms:
                    raise InputError("wrong-turn-proof")
                offered.append(signal)
                if n != r.selected:
                    reason = "occupied" if r.before.occupied else "priority"
            decisions[n] = Outcome(p, reason, signal)
        if tuple(offered) != r.signals:
            raise InputError("different-turn-offer")
        n = r.prior.signal.origin if r.prior else r.selected
        if n is not None:
            decisions[n] = _charge(decisions[n], row)
    if type(panel) is Study:
        expected = {s.day.toordinal() for s in panel.sessions}
        expected.update(d.toordinal() for d in panel.holidays)
        if expected != seen:
            raise InputError("missing-turn-date")
    if seen != decisions.keys() or len({o.path.key for o in decisions.values()}) != len(seen):
        raise InputError("incomplete-turn-partition")
    for o in decisions.values():
        if (not o.reason or bool(o.entry) != bool(o.exit)
                or not o.entry and (o.gross or o.fees or o.carry or o.fills)):
            raise InputError("incomplete-turn-account")
    for name in ("gross", "fees", "carry"):
        if sum(getattr(o, name) for o in decisions.values()) != getattr(final, name):
            raise InputError("unreconciled-turn-flow")
    return tuple(decisions[n] for n in sorted(seen))


def run(panel: Study | Panel, tape: tuple[Event, ...], policy: str, profile: str) -> Book:
    if type(tape) is not tuple or not 1 <= len(tape) <= MAX_EVENTS:
        raise InputError("invalid-turn-tape")
    source = input_digest(tape)
    cell = Candidate(panel, policy, profile)
    rows = tuple(cell.push(event) for event in tape)
    final = cell.finish()
    account = cl_ledger if policy == "CL-C" else pilot
    return Book(_snapshot(panel), policy, profile, source, rows, final,
                account._days(panel, profile, rows, final), _outcomes(panel, rows, final))


@dataclass(frozen=True, slots=True)
class Match:
    f: Outcome
    a: raid_review.Outcome

    @property
    def funded(self):
        if self.f.entry:
            return "both" if self.a.entry else "f-only"
        return "a-only" if self.a.entry else "neither"


@dataclass(frozen=True, slots=True)
class Comparison:
    f: Book
    a: raid_review.Book
    matches: tuple[Match, ...]
    f_minus_a: tuple[Fraction, ...]


def compare(study: Study, tape: tuple[Event, ...], profile: str) -> Comparison:
    """Compare every New York date, retaining rejections before the first raid."""
    f = run(study, tape, "ICT-F", profile)
    a = raid_review.run(study, tape, "ICT-A", profile)
    matches = []
    for x, y in zip(f.outcomes, a.outcomes, strict=True):
        left, right = x.path, y.path
        if (left.plan != right.plan or left.morning != right.morning
                or left.breach and (left.key != right.key or left.s != right.s)
                or left.m and left.m != right.m):
            raise InputError("different-raid-reference")
        matches.append(Match(x, y))
    daily = pilot.difference(f, a)
    if sum(daily) != sum(m.f.net - m.a.net for m in matches):
        raise InputError("unreconciled-turn-pair")
    return Comparison(f, a, tuple(matches), daily)
