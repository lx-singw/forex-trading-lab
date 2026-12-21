"""Common CL-A/B opportunity ledger, with an independent split-fill cash audit."""

from dataclasses import dataclass, replace
from fractions import Fraction

from .balances import Account, CAPITAL, DAY_MS, ZERO
from .comlucro import Candidate, Opportunity, POLICIES, Receipt
from .events import Event, InputError, Quote
from .fingerprints import input_digest
from .funding import _snapshot
from .intents import Fill
from .jea_a import Panel
from .pilot import Day
from .prices import Terms
from .sequence import MAX_EVENTS
from .sizing import costs


@dataclass(frozen=True, slots=True)
class Outcome:
    decision: Opportunity
    reason: str
    activation: Quote | None = None
    terms: Terms | None = None
    reserved: int = 0
    risk: Fraction = ZERO
    entry: Quote | None = None
    exit: Quote | None = None
    fills: tuple[Fill, ...] = ()
    gross: Fraction = ZERO
    fees: Fraction = ZERO
    carry: Fraction = ZERO

    @property
    def net(self):
        return self.gross - self.fees - self.carry

    @property
    def touch(self):
        if not self.entry:
            return None
        plan = self.terms.plan
        price = self.entry.ask if plan.side == "buy" else self.entry.bid
        return "exact" if price == plan.entry else "through"

    @property
    def exposure_ms(self):
        if self.entry and self.exit:
            return self.exit.receipt_ms - self.entry.receipt_ms
        return None


@dataclass(frozen=True, slots=True)
class AccountRun:
    panel: Panel
    policy: str
    profile: str
    source_digest: str
    rows: tuple[Receipt | None, ...]
    state: Account
    days: tuple[Day, ...]
    outcomes: tuple[Outcome, ...]


@dataclass(frozen=True, slots=True)
class Comparison:
    a: AccountRun
    b: AccountRun

    @property
    def counts(self):
        return tuple((label, sum(o.decision.choice == label for o in self.a.outcomes))
                     for label in (*POLICIES, "neither"))


def _require(test, reason="unreconciled-cl-account"):
    if not test:
        raise InputError(reason)


def _days(panel, profile, rows, final):
    """Independently rebuild quantities, money and UTC pre-debit marks."""
    rates = costs(profile)
    day = panel.funded_ms // DAY_MS
    last = (panel.partition.end_ms - 1) // DAY_MS
    days = []
    previous = equity = CAPITAL
    gross = fees = carry = ZERO
    sign = entry = stop = original = left = 0
    for row in rows:
        if row is None:
            continue
        u = row.update
        if not row.funded:
            _require(not u.state.occupied and u.state.equity == CAPITAL
                     and u.gross == u.fees == u.carry == 0)
            continue
        for boundary in u.boundaries:
            if boundary.day <= day:
                continue
            _require((boundary.day, boundary.reference, boundary.held) == (day + 1, equity, left))
            days.append(Day(day, equity, equity - previous))
            previous = equity
            multiplier = (1, 1, 3, 1, 1, 0, 0)[(day + 3) % 7]
            charge = Fraction(left, 100) * (rates.long if sign == 1 else rates.short) * multiplier
            carry += charge
            equity -= charge
            _require((boundary.carry, boundary.equity) == (charge, equity))
            day += 1

        q = u.step.event
        for f in row.execution.fills:
            _require(type(q) is Quote and q.tradeable and f.steps > 0)
            fees += rates.commission * f.steps / 200
            if f.kind == "entry":
                _require(not left and f.steps % 2 == 0 and u.protected is not None)
                original = left = f.steps
                entry, stop = f.price, u.protected
                sign = 1 if entry > stop else -1
            else:
                _require(0 < f.steps <= left)
                if f.kind == "first":
                    _require(left == original == 2 * f.steps and f.price == entry + 2 * (entry - stop))
                elif f.kind == "target":
                    _require(left == f.steps and 2 * left == original)
                else:
                    _require(f.kind in ("stop", "clock") and f.steps == left)
                gross += Fraction(sign * (f.price - entry) * f.steps, 100)
                left -= f.steps

        cash = CAPITAL + gross - fees - carry
        if type(q) is Quote and q.tradeable:
            mark = q.bid if sign == 1 else q.ask
            equity = cash + Fraction(left, 100) * (sign * (mark - entry) - rates.slip
                                                   - rates.commission / 2)
        state = u.state
        _require((state.day, state.gross, state.fees, state.carry, state.cash, state.equity,
                  state.held, state.stop) == (day, gross, fees, carry, cash, equity, left,
                                              stop if left else None))
    if day == last:
        days.append(Day(day, equity, equity - previous))
    _require([d.day for d in days] == list(range(panel.funded_ms // DAY_MS, last + 1))
             and not left and not final.occupied and not final.incidents
             and CAPITAL + sum(d.change for d in days) == final.cash == final.equity)
    return tuple(days)


def _outcomes(policy, rows, state):
    """Partition before admission, including expired, blocked and no-trade keys."""
    seen = {}
    outcomes = {}
    for row in rows:
        if row is None:
            continue
        for item in row.events:
            n = item.number
            _require(seen.setdefault(n, item.parent) == item.parent, "changed-cl-origin")
            if item.stage == "decision":
                _require(n not in outcomes, "duplicate-cl-decision")
                reason = item.reason or ("other-branch" if item.choice != policy else "")
                outcomes[n] = Outcome(item, reason)
            elif item.stage == "cancel" and outcomes[n].decision.choice == policy:
                outcomes[n] = replace(outcomes[n], reason=item.reason)

        r, u = row.execution, row.update
        for signal in r.signals:
            n = signal.origin
            _require(n in outcomes and outcomes[n].decision.choice == policy, "wrong-cl-branch")
            if n != r.selected:
                outcomes[n] = replace(outcomes[n], reason="occupied" if r.before.occupied else "priority")
        n = r.prior.signal.origin if r.prior else r.selected
        if n is None:
            continue
        _require(n in outcomes and outcomes[n].decision.choice == policy, "unknown-cl-order")
        result = outcomes[n]
        if r.vetoes:
            result = replace(result, reason=r.vetoes[0])
        if u.state.reserved and not r.before.reserved:
            result = replace(result, activation=u.step.event, terms=r.active.terms,
                             reserved=u.state.reserved, risk=u.state.reserved_risk)
        if u.entered:
            result = replace(result, entry=u.step.event)
        if u.exited and not u.state.held:
            result = replace(result, exit=u.step.event, reason=r.fills[-1].kind)
        if r.fills or u.carry:
            result = replace(result, fills=result.fills + r.fills, gross=result.gross + u.gross,
                             fees=result.fees + u.fees, carry=result.carry + u.carry)
        outcomes[n] = result
    _require(len({p.key for p in seen.values()}) == len(seen) == len(outcomes)
             and all(o.reason and bool(o.entry) == bool(o.exit) for o in outcomes.values()),
             "incomplete-cl-partition")
    for field in ("gross", "fees", "carry"):
        _require(sum(getattr(x, field) for x in outcomes.values()) == getattr(state, field))
    return tuple(outcomes[n] for n in seen)


def reconcile(panel, policy, profile, tape, rows, final) -> AccountRun:
    """A sealed account must reconcile on both the day and the impulse key."""
    _require(len(tape) == len(rows) and policy in POLICIES, "unpaired-cl-input")
    observed = {}
    last = None
    for row, event in zip(rows, tape):
        if event.key in observed:
            _require(row is None and observed[event.key] == event, "changed-cl-redelivery")
        else:
            _require(row is not None and row.update.step.event == event, "missing-cl-receipt")
            observed[event.key] = event
            last = row.update.state
    _require(last is not None and final == last)
    return AccountRun(panel, policy, profile, input_digest(tape), rows, final,
                      _days(panel, profile, rows, final), _outcomes(policy, rows, final))


def pair(a: AccountRun, b: AccountRun) -> Comparison:
    _require((a.policy, b.policy) == POLICIES and a.panel == b.panel
             and a.source_digest == b.source_digest and a.profile == b.profile
             and len(a.rows) == len(b.rows)
             and tuple(d.day for d in a.days) == tuple(d.day for d in b.days),
             "unpaired-cl-input")
    for x, y in zip(a.rows, b.rows):
        _require(x is None and y is None or x is not None and y is not None
                 and x.events == y.events and x.update.step == y.update.step, "unpaired-cl-chart")
    _require(tuple(o.decision for o in a.outcomes) == tuple(o.decision for o in b.outcomes),
             "unpaired-cl-decisions")
    return Comparison(a, b)


def compare(panel: Panel, tape: tuple[Event, ...], profile: str, *, reverse=False) -> Comparison:
    """Use two isolated chart and account replays on the same invented observations."""
    if (type(panel) is not Panel or type(tape) is not tuple or not 1 <= len(tape) <= MAX_EVENTS
            or type(reverse) is not bool):
        raise InputError("invalid-cl-tape")
    panel = _snapshot(panel)
    accounts = {}
    for policy in reversed(POLICIES) if reverse else POLICIES:
        engine = Candidate(panel, policy, profile)
        rows = tuple(engine.push(e) for e in tape)
        accounts[policy] = reconcile(panel, policy, profile, tape, rows, engine.finish())
    return pair(accounts["CL-A"], accounts["CL-B"])
