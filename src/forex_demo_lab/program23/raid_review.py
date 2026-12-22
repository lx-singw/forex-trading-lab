"""S20. Reconcile A0, A and H independently before comparing their orders."""

from dataclasses import dataclass, fields, replace
from fractions import Fraction

from .balances import Account, ZERO
from .events import Event, InputError, Quote
from .evidence import digest
from .fingerprints import input_digest
from .funding import _snapshot
from .intents import Fill, Signal
from .pilot import Day, _days, difference
from .prices import Terms
from .raid import Candidate, POLICIES, Receipt
from .raid_peer import Peer, Verdict
from .raid_shift import Path
from .sequence import MAX_EVENTS
from .silver import Study
from .sizing import Size


@dataclass(frozen=True, slots=True)
class Outcome:
    path: Path
    reason: str
    signal: Signal | None
    peer: Verdict | None
    before: Account | None = None
    published_ms: int | None = None
    ready_ms: int | None = None
    activation: Quote | None = None
    terms: Terms | None = None
    size: Size | None = None
    entry: Quote | None = None
    exit: Quote | None = None
    fills: tuple[Fill, ...] = ()
    gross: Fraction = ZERO
    fees: Fraction = ZERO

    @property
    def net(self):
        return self.gross - self.fees


@dataclass(frozen=True, slots=True)
class Book:
    panel: Study
    policy: str
    profile: str
    source_digest: str
    peer_digest: str
    rows: tuple[Receipt | None, ...]
    state: Account
    days: tuple[Day, ...]
    outcomes: tuple[Outcome, ...]
    coverage_issue: str

    @property
    def comparable(self):
        return not self.coverage_issue and all(
            o.peer is None or o.peer.status != "unknown" for o in self.outcomes)


def _terminal(path, policy, row, cell):
    signal = path.proposal(policy)
    reason = path.reason
    if policy != "ICT-A0" and path.strength and path.strength.reason:
        reason = path.strength.reason
    peer = None
    if policy == "ICT-H" and signal:
        peer = cell.audit(path.number) or row.peer
        if not peer or peer.cutoff_ms != path.n.published_ms:
            raise InputError("missing-raid-verdict")
        if not peer.admitted:
            reason, signal = "peer-" + peer.status, None
    if not signal:
        return Outcome(path, reason, None, peer)
    r = row.execution
    if path.n.order != row.update.step.order:
        raise InputError("different-raid-publication")
    return Outcome(path, "" if signal.origin == r.selected else "occupied", signal, peer,
                   r.before, path.n.published_ms)


def _charge(item, row):
    r, u = row.execution, row.update
    if r.vetoes:
        item = replace(item, reason=r.vetoes[0])
    if r.selected is not None and r.active:
        item = replace(item, ready_ms=r.active.ready_ms)
    if r.active and r.active.terms and not item.activation:
        q = u.step.event
        if (not q.ready_after(item.ready_ms) or q.receipt_bounds[1] >= item.signal.expires_ms
                or not u.state.reserved or u.entered):
            raise InputError("mistimed-raid-reservation")
        item = replace(item, activation=q, terms=r.active.terms, size=u.state.commitment.size)
    if u.entered:
        if not item.activation or u.step.order <= item.activation.order:
            raise InputError("premature-raid-fill")
        item = replace(item, entry=u.step.event)
    if u.exited:
        item = replace(item, exit=u.step.event, reason=r.fills[-1].kind)
    if r.fills:
        item = replace(item, fills=item.fills + r.fills, gross=item.gross + u.gross,
                       fees=item.fees + u.fees)
    return item


def _outcomes(study, policy, rows, cell):
    plans = {}
    for row in rows:
        if not row:
            continue
        r, offers = row.execution, []
        for path in row.events:
            if path.number in plans:
                raise InputError("repeated-raid")
            if path.terminal:
                o = plans[path.number] = _terminal(path, policy, row, cell)
                if o.signal:
                    offers.append(o.signal)
        if tuple(offers) != r.signals:
            raise InputError("different-raid-offer")
        n = r.prior.signal.origin if r.prior else r.selected
        if n is not None:
            plans[n] = _charge(plans[n], row)
    expected = {s.day.toordinal() for s in study.sessions}
    expected.update(day.toordinal() for day in study.holidays)
    if plans.keys() != expected:
        raise InputError("missing-raid-date")
    for item in plans.values():
        if (not item.reason or bool(item.entry) != bool(item.exit)
                or not item.entry and (item.fees or item.gross or item.fills)):
            raise InputError("incomplete-raid-account")
    for name in ("gross", "fees"):
        if sum(getattr(o, name) for o in plans.values()) != getattr(cell.state, name):
            raise InputError("unreconciled-raid-flow")
    return tuple(plans[n] for n in sorted(plans))


def run(study: Study, tape: tuple[Event, ...], policy: str, profile: str, *,
        peer: Peer = Peer()) -> Book:
    if type(tape) is not tuple or not 1 <= len(tape) <= MAX_EVENTS:
        raise InputError("invalid-raid-tape")
    source = input_digest(tape)
    cell = Candidate(study, policy, profile, peer=peer)
    rows = tuple(cell.push(event) for event in tape)
    final = cell.finish()
    return Book(_snapshot(study), policy, profile, source, digest(peer), rows, final,
                _days(study, profile, rows, final), _outcomes(study, policy, rows, cell),
                cell.coverage_issue)


@dataclass(frozen=True, slots=True)
class Comparison:
    a0: Book
    a: Book
    h: Book
    a_minus_a0: tuple[Fraction, ...]
    h_minus_a: tuple[Fraction, ...] | None


def _check(left, right, label):
    """Report the first disagreement in chronological order, before computing P&L."""
    for x, y in zip(left.outcomes, right.outcomes, strict=True):
        context = f"{label} {x.path.plan.day} "
        if x.path != y.path:
            raise InputError(context + "chart")
        if not y.signal:
            continue
        if not x.signal:
            raise InputError(context + "missing-parent")
        if x.published_ms != y.published_ms:
            raise InputError(context + "published_ms")
        for field in fields(Signal):
            if getattr(x.signal, field.name) != getattr(y.signal, field.name):
                raise InputError(context + field.name)
        if x.before == y.before:
            for name in ("ready_ms", "activation", "terms", "size", "entry", "exit", "fills", "fees",
                         "gross", "reason"):
                if getattr(x, name) != getattr(y, name):
                    raise InputError(context + name)


def reconcile(a0: Book, a: Book, h: Book) -> Comparison:
    if (tuple(b.policy for b in (a0, a, h)) != POLICIES
            or any((b.panel, b.profile, b.source_digest, b.peer_digest)
                   != (a.panel, a.profile, a.source_digest, a.peer_digest) for b in (a0, h))):
        raise InputError("incompatible-raid-books")
    _check(a0, a, "A0/A")
    _check(a, h, "A/H")
    return Comparison(a0, a, h, difference(a, a0), difference(h, a) if h.comparable else None)


def compare(study: Study, tape: tuple[Event, ...], profile: str, *,
            peer: Peer = Peer(), reverse=False) -> Comparison:
    order = reversed(POLICIES) if reverse else POLICIES
    books = {policy: run(study, tape, policy, profile, peer=peer) for policy in order}
    return reconcile(*(books[p] for p in POLICIES))
