"""S24. Reconcile the reversal with both continuations on the original H4 keys."""

from dataclasses import dataclass, replace
from fractions import Fraction

from . import breaker_review, five_review, pilot
from .balances import Account, ZERO
from .events import Event, InputError, Quote
from .expansion_review import Geometry
from .failure import Candidate, Receipt
from .fingerprints import input_digest
from .five_minute import _signals
from .funding import _snapshot
from .intents import Fill, Signal
from .jea_a import Panel
from .mayne_breaker import Breaker
from .mayne_failure import Failure
from .mayne_map import Origin
from .mayne_shift import Shift
from .prices import Terms
from .sequence import MAX_EVENTS
from .sizing import Size


@dataclass(frozen=True, slots=True)
class Outcome:
    chart: Origin | Failure
    reason: str
    signal: Signal | None
    before: Account
    ready_ms: int | None = None
    decision: Event | None = None
    geometry: Geometry | None = None
    activation: Quote | None = None
    terms: Terms | None = None
    size: Size | None = None
    entry: Quote | None = None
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
    panel: Panel
    profile: str
    source_digest: str
    rows: tuple[Receipt | None, ...]
    state: Account
    days: tuple[pilot.Day, ...]
    outcomes: tuple[Outcome, ...]
    policy: str = "TM-C"


def _audit(o):
    """Recover actual spread at activation, including an unreserved 2R refusal."""
    if not o.reason or bool(o.entry) != bool(o.exit) or (
            not o.entry and (o.fills or o.gross or o.fees or o.carry)):
        raise InputError("incomplete-failure-account")
    if not o.activation and o.reason != "room":
        return o
    q, s = o.decision, o.signal
    if (type(q) is not Quote or not q.ready_after(o.ready_ms)
            or q.receipt_bounds[1] >= s.expires_ms):
        raise InputError("mistimed-failure-decision")
    offset = q.ask - q.bid if s.sign == -1 else 0
    g = Geometry(s.limit, s.anchor - s.sign + offset, s.target + offset)
    if o.activation:
        p = o.terms.plan
        if (q != o.activation or g.surplus < 0 or p.side != s.side
                or g != Geometry(p.entry, p.stop, o.terms.target)):
            raise InputError("wrong-failure-terms")
    elif g.surplus >= 0:
        raise InputError("wrong-failure-room")
    if o.entry:
        side = o.entry.bid if s.sign == -1 else o.entry.ask
        if (side - s.limit) * s.sign > 0 or o.fills[0].price != s.limit:
            raise InputError("wrong-retest-side")
    return replace(o, geometry=g)


def _outcomes(rows, final):
    seen, decisions = {}, {}
    for row in rows:
        if not row:
            continue
        r, offers = row.execution, []
        for item in row.events:
            n = item.number
            if n in decisions or seen.setdefault(n, item.key) != item.key:
                raise InputError("repeated-failure-origin")
            if isinstance(item, Origin):
                if item.reason:
                    decisions[n] = Outcome(item, item.reason, None, r.before)
                continue
            if not item.terminal:
                continue
            signal, reason = item.proposal(), item.reason
            if signal:
                if (item.f.order != row.update.step.order or signal.watch_ms != item.f.end_ms
                        or signal.sign != -item.origin.sign or signal.origin != n):
                    raise InputError("wrong-failure-proof")
                offers.append(signal)
                if r.selected != n:
                    reason = "occupied" if r.before.occupied else "priority"
            decisions[n] = Outcome(item, reason, signal, r.before)
        if tuple(offers) != r.signals:
            raise InputError("different-failure-offer")
        n = r.prior.signal.origin if r.prior else r.selected
        if n is not None:
            # Same passive-limit accounting as B, with C's own signal and terms.
            o = breaker_review._charge(decisions[n], row)
            if o.decision is None and (r.vetoes or o.activation):
                o = replace(o, decision=row.update.step.event)
            decisions[n] = o
    if seen.keys() != decisions.keys() or len(set(seen.values())) != len(seen):
        raise InputError("incomplete-failure-origins")
    for flow in ("gross", "fees", "carry"):
        if sum(getattr(o, flow) for o in decisions.values()) != getattr(final, flow):
            raise InputError("unreconciled-failure")
    return tuple(_audit(decisions[n]) for n in seen)


def run(panel: Panel, tape: tuple[Event, ...], profile: str) -> Book:
    if type(tape) is not tuple or not 1 <= len(tape) <= MAX_EVENTS:
        raise InputError("invalid-failure-tape")
    source = input_digest(tape)
    cell = Candidate(panel, profile)
    rows = tuple(cell.push(e) for e in tape)
    final = cell.finish()
    return Book(_snapshot(panel), profile, source, rows, final,
                pilot._days(panel, profile, rows, final), _outcomes(rows, final))


_POLICIES = ("TM-B", "TM-C", "TM-D")


@dataclass(frozen=True, slots=True)
class Match:
    origin: Origin
    b: breaker_review.Outcome
    c: Outcome
    d: five_review.Outcome

    @property
    def key(self):
        return self.origin.key

    @property
    def directions(self):
        """Intended branch sides, even on a rejected or unfilled opportunity."""
        side = self.origin.side
        return side, "sell" if side == "buy" else "buy", side

    def _stage(self, field):
        return tuple(p for p, o in zip(_POLICIES, (self.b, self.c, self.d), strict=True)
                     if getattr(o, field))

    @property
    def raw(self):
        return self._stage("signal")

    @property
    def activated(self):
        return self._stage("activation")

    @property
    def funded(self):
        return self._stage("entry")


@dataclass(frozen=True, slots=True)
class Comparison:
    b: breaker_review.Book
    c: Book
    d: five_review.Report
    matches: tuple[Match, ...]
    b_minus_c: tuple[Fraction, ...]
    b_minus_d: tuple[Fraction, ...]
    c_minus_d: tuple[Fraction, ...]


def _origin(o):
    return o.chart if isinstance(o.chart, Origin) else o.chart.origin


def match(b, c, d) -> Match:
    origin = _origin(b)
    if origin != _origin(c) or origin != _origin(d):
        raise InputError("different-mayne-origin")
    m = Match(origin, b, c, d)
    for policy, cls, o, side in zip(_POLICIES, (Breaker, Failure, Shift), (b, c, d),
                                   m.directions, strict=True):
        if isinstance(o.chart, Origin):
            if not origin.reason:
                raise InputError("missing-mayne-branch")
            expected = None
        elif type(o.chart) is not cls:
            raise InputError("wrong-mayne-branch")
        elif policy == "TM-B":
            expected = o.chart.proposal(policy)
        elif policy == "TM-C":
            expected = o.chart.proposal()
        else:
            expected = next(_signals((o.chart,), policy), None)
        if o.signal != expected or (o.signal and (o.signal.side != side
                                                 or o.signal.origin != origin.number)):
            raise InputError("different-mayne-signal")
        if o.terms and (not o.signal or o.terms.plan.side != side
                        or o.terms.plan.origin != origin.number):
            raise InputError("wrong-mayne-commitment")
    return m


def _index(book):
    items = {_origin(o).key: o for o in book.outcomes}
    if len(items) != len(book.outcomes):
        raise InputError("duplicate-mayne-key")
    return items


def reconcile(b, c, d) -> Comparison:
    """Join all origins by shared identity, including skips before first contact."""
    if (b.policy, c.policy, d.policy) != _POLICIES:
        raise InputError("wrong-mayne-accounts")
    bc, bd, cd = pilot.difference(b, c), pilot.difference(b, d), pilot.difference(c, d)
    if not len(b.rows) == len(c.rows) == len(d.rows):
        raise InputError("different-mayne-deliveries")
    for rows in zip(b.rows, c.rows, d.rows, strict=True):
        if any(row is None for row in rows):
            if not all(row is None for row in rows):
                raise InputError("different-mayne-deliveries")
            continue
        histories = [tuple(e for e in row.events if isinstance(e, Origin)) for row in rows]
        if not histories[0] == histories[1] == histories[2]:
            raise InputError("different-mayne-history")
    left, middle, right = map(_index, (b, c, d))
    if not left.keys() == middle.keys() == right.keys():
        raise InputError("different-mayne-keys")
    matches = tuple(match(left[k], middle[k], right[k]) for k in left)
    for a, z, daily in (("b", "c", bc), ("b", "d", bd), ("c", "d", cd)):
        if sum(daily) != sum(getattr(m, a).net - getattr(m, z).net for m in matches):
            raise InputError("unreconciled-mayne-returns")
    return Comparison(b, c, d, matches, bc, bd, cd)


def compare(panel: Panel, tape: tuple[Event, ...], profile: str, *, reverse=False) -> Comparison:
    cells = {}
    for policy in (reversed(_POLICIES) if reverse else _POLICIES):
        if policy == "TM-C":
            cells[policy] = run(panel, tape, profile)
        else:
            runner = breaker_review.run if policy == "TM-B" else five_review.run
            cells[policy] = runner(panel, tape, policy, profile)
    return reconcile(*(cells[p] for p in _POLICIES))
