"""Inter Equity attribution from the common chart through four independent books."""

from dataclasses import dataclass, replace
from fractions import Fraction

from .balances import Account, ZERO
from .events import Event, InputError, Quote
from .fingerprints import input_digest
from .ie_path import POLICIES, Path
from .intents import Fill, Signal
from .inter_equity import Candidate, Receipt
from .jea_a import Panel
from .pilot import Day, _days, difference
from .prices import Terms
from .sequence import MAX_EVENTS
from .sizing import Size, costs


@dataclass(frozen=True, slots=True)
class Outcome:
    path: Path
    reason: str = ""
    block_at_i: bool | None = None
    trigger: Quote | None = None
    signal: Signal | None = None
    before: Account | None = None
    blocked_by: int | None = None
    decision: Event | None = None
    terms: Terms | None = None
    size: Size | None = None
    entry: Quote | None = None
    exit: Quote | None = None
    fills: tuple[Fill, ...] = ()
    adverse_points: int | None = None
    favorable_points: int | None = None
    gross: Fraction = ZERO
    fees: Fraction = ZERO
    carry: Fraction = ZERO

    @property
    def net(self):
        return self.gross - self.fees - self.carry

    @property
    def distance(self):
        return abs(self.terms.plan.entry - self.terms.plan.stop) if self.terms else None

    @property
    def spread_fraction(self):
        return Fraction(self.terms.spread, self.distance) if self.terms else None

    @property
    def slip_fraction(self):
        return Fraction(costs(self.terms.profile).slip, self.distance) if self.terms else None

    @property
    def gross_r_multiple(self):
        return self.net * 100 / (self.size.steps * self.distance) if self.size else None

    @property
    def risk_multiple(self):
        return self.net / self.size.risk if self.size else None


@dataclass(frozen=True, slots=True)
class Book:
    panel: Panel
    policy: str
    profile: str
    source_digest: str
    state: Account
    days: tuple[Day, ...]
    rows: tuple[Receipt | None, ...]
    outcomes: tuple[Outcome, ...]


def _absent(policy, path):
    if path.parent.reason:
        return path.parent.reason
    if policy == "IE-C" and path.block_reason:
        return path.block_reason
    if not path.u:
        return path.reason
    if not path.turn.i:
        return "no-break"
    if policy == "IE-B" and not path.turn.f:
        return "no-defense"
    return path.reason


def _summarize(policy, rows, state):
    outputs = {}
    for row in rows:
        if row is None:
            continue
        result, update = row.execution, row.update
        event = update.step.event
        for path in row.events:
            n = path.number
            if path.stage == "parent":
                if n in outputs:
                    raise InputError("duplicate-ie-key")
                outputs[n] = Outcome(path)
            current = replace(outputs[n], path=path)
            if path.stage == "i":
                current = replace(current, block_at_i=not path.block_reason)
            outputs[n] = current
        for signal in result.signals:
            n = signal.origin
            item = outputs[n]
            if item.signal or item.path.proposal(policy) != signal:
                raise InputError("invalid-ie-proposal")
            item = replace(item, trigger=event, signal=signal, before=result.before)
            if n != result.selected:
                busy = result.prior
                item = replace(item, blocked_by=busy.signal.origin if busy else result.selected,
                               reason="occupied" if busy else "priority")
            outputs[n] = item

        n = result.prior.signal.origin if result.prior else result.selected
        if n is None:
            continue
        item = outputs[n]
        if result.vetoes:
            item = replace(item, reason=result.vetoes[0], decision=event)
        if update.entered:
            item = replace(item, entry=event, decision=event, terms=result.active.terms,
                           size=update.state.commitment.size, adverse_points=0, favorable_points=0)
        if item.entry and type(event) is Quote and event.tradeable:
            sign = item.path.parent.sign
            side = event.bid if sign == 1 else event.ask
            loss = sign * (item.terms.plan.entry - side)
            if loss > item.adverse_points:
                item = replace(item, adverse_points=loss)
            gain = min(-loss, sign * (item.terms.target - item.terms.plan.entry))
            if gain > item.favorable_points:
                item = replace(item, favorable_points=gain)
        if update.exited:
            item = replace(item, exit=event, reason=result.fills[-1].kind)
        if result.fills or update.carry:
            item = replace(item, fills=item.fills + result.fills, gross=item.gross + update.gross,
                           fees=item.fees + update.fees, carry=item.carry + update.carry)
        outputs[n] = item
    for n, item in outputs.items():
        if not item.signal:
            item = outputs[n] = replace(item, reason=_absent(policy, item.path))
        if (not item.reason or not item.path.terminal or bool(item.entry) != bool(item.exit)
                or not item.entry and (item.gross or item.fees or item.carry)):
            raise InputError("incomplete-ie-outcome")
    for flow in ("gross", "fees", "carry"):
        if sum(getattr(item, flow) for item in outputs.values()) != getattr(state, flow):
            raise InputError("unreconciled-ie-flow")
    return tuple(outputs.values())


def run(panel: Panel, tape: tuple[Event, ...], policy: str, profile: str) -> Book:
    if type(tape) is not tuple or not 1 <= len(tape) <= MAX_EVENTS:
        raise InputError("invalid-ie-tape")
    source = input_digest(tape)
    engine = Candidate(panel, policy, profile)
    rows = tuple(engine.push(e) for e in tape)
    final = engine.finish()
    days = _days(panel, profile, rows, final)
    return Book(panel, policy, profile, source, final, days, rows, _summarize(policy, rows, final))


def _group(left, right):
    if left:
        return "both" if right else "left-only"
    return "right-only" if right else "neither"


@dataclass(frozen=True, slots=True)
class Match:
    left: Outcome
    right: Outcome

    @property
    def raw(self):
        return _group(self.left.trigger, self.right.trigger)

    @property
    def funded(self):
        return _group(self.left.entry, self.right.entry)

    @property
    def contribution(self):
        return self.right.net - self.left.net

    @property
    def delay_ms(self):
        if self.left.entry and self.right.entry:
            return self.right.entry.source_ms - self.left.entry.source_ms
        return None

    @property
    def improvement(self):
        if self.left.entry and self.right.entry:
            return self.left.path.parent.sign * (
                self.left.terms.plan.entry - self.right.terms.plan.entry)
        return None


@dataclass(frozen=True, slots=True)
class Pair:
    """Each contrast is right minus left. An abstention has zero cash contribution."""

    matches: tuple[Match, ...]
    daily: tuple[Fraction, ...]

    def counts(self, side: str, *, funded=False):
        if side not in ("buy", "sell"):
            raise InputError("invalid-ie-side")
        result = dict.fromkeys(("both", "left-only", "right-only", "neither"), 0)
        for m in self.matches:
            if m.left.path.parent.side == side:
                result[m.funded if funded else m.raw] += 1
        return result


def check_origin(s: Outcome, a: Outcome, b: Outcome, c: Outcome):
    """Only trigger sets are nested. Detect divergence before comparing money."""
    if not s.path == a.path == b.path == c.path:
        raise InputError("divergent-ie-origin")
    if (b.trigger and not a.trigger or a.trigger and not s.trigger or c.trigger and not a.trigger):
        raise InputError("invalid-ie-subset")
    for first, second in ((s, a), (a, b)):
        if not second.trigger:
            continue
        if first.trigger != second.trigger or first.signal != second.signal:
            raise InputError("different-ie-trigger")
        # Equal pre-event states imply equal fills for a shared winner.
        # A simultaneous older key can differ across the policy subsets.
        if (first.before == second.before and first.blocked_by is None
                and second.blocked_by is None and
                (first.decision, first.terms, first.size, first.fills, first.net) !=
                (second.decision, second.terms, second.size, second.fills, second.net)):
            raise InputError("different-ie-execution")


@dataclass(frozen=True, slots=True)
class Comparison:
    books: tuple[Book, ...]

    def cell(self, policy):
        if policy not in POLICIES:
            raise InputError("invalid-ie-cell")
        return self.books[POLICIES.index(policy)]

    def pair(self, left, right):
        a, b = self.cell(left), self.cell(right)
        daily = difference(b, a)
        matches = tuple(Match(x, y) for x, y in zip(a.outcomes, b.outcomes, strict=True)
                        if not x.path.parent.reason)
        if sum(m.contribution for m in matches) != sum(daily):
            raise InputError("unreconciled-ie-contrast")
        return Pair(matches, daily)


def compare(panel: Panel, tape: tuple[Event, ...], profile: str, *, reverse=False) -> Comparison:
    order = reversed(POLICIES) if reverse else POLICIES
    cells = {policy: run(panel, tape, policy, profile) for policy in order}
    group = Comparison(tuple(cells[p] for p in POLICIES))
    common = group.books[0]
    for book in group.books[1:]:
        if (common.source_digest != book.source_digest or
                any((l.events if l else None) != (r.events if r else None)
                    for l, r in zip(common.rows, book.rows, strict=True))):
            raise InputError("different-ie-register")
    for items in zip(*(book.outcomes for book in group.books), strict=True):
        check_origin(*items)
    for i, first in enumerate(POLICIES):
        for second in POLICIES[i+1:]:
            group.pair(first, second)
    return group
