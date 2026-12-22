"""S29. Translate settled S27 execution receipts into exact S28 account ledgers."""

from dataclasses import replace
from fractions import Fraction as F

from .balances import CAPITAL, DAY_MS, ZERO
from .events import InputError, Quote, Watermark
from .evidence import digest
from .fingerprints import input_digest
from .intents import Result as Execution
from .outcomes import Exit, Ledger, Mark, Opportunity, Parent, Valuation, summarize
from .panel import CORE, REFERENCES, Result
from .sizing import costs


def _check(ok, reason="inconsistent-settlement"):
    if not ok:
        raise InputError(reason)


def _names(cell, number, side, parent_ms):
    # H1 proposals share one published EURUSD bar. A different direction
    # or abstention belongs to the same campaign but has a different origin.
    if cell.policy in REFERENCES:
        campaign = "h1-" + digest((cell.master, parent_ms))[:22]
        return campaign + "-" + (side or "flat"), campaign
    # A matching local counter cannot establish a cross-chart origin.
    key = digest((cell.master, cell.policy, number, side, parent_ms))[:28]
    return "o-" + key, "c-" + key


def _decline(cell, signal, published, now, reason, *, attempted=False, activated=None):
    name, group = _names(cell, signal.origin, signal.side, signal.parent_ms)
    return Opportunity(name, group, published // DAY_MS, True, attempted, activated is not None,
                       False, reason, ZERO, signal_ms=published, activate_ms=activated,
                       side=signal.side, resolved_ms=now)


def _hourly(cell, row, end, now):
    """Keep abstentions and unavailable capacity on scheduled H1 decisions."""
    proposals = {s.origin: s for s in row.execution.signals}
    for d in row.decisions:
        if d.reason == "context" or d.bar.end_ms >= end:
            continue
        reading = d.reading
        side = {1: "buy", -1: "sell", 0: None}[reading.side]
        if reading.origin in proposals:
            s = proposals.pop(reading.origin)
            _check((s.side, s.parent_ms) == (side, d.bar.end_ms))
            continue
        _check(d.reason != "claim", "missing-hourly-claim")
        reason = "no-signal" if not side else (
            "busy" if d.reason in ("busy", "busy-opening") else "ineligible")
        name, group = _names(cell, reading.origin, side, d.bar.end_ms)
        yield Opportunity(name, group, now // DAY_MS, bool(side), False, False, False,
                          reason, ZERO, signal_ms=now if side else None, side=side,
                          resolved_ms=now)
    _check(not proposals, "missing-hourly-decision")


def _reason(x):
    reasons = x.vetoes
    if "deadline" in reasons:
        return "expiry"
    if "spread" in reasons:
        return "spread"
    if "paused" in reasons:
        return "paused"
    if "insufficient-margin" in reasons:
        return "margin"
    if "below-minimum" in reasons or "no-budget" in reasons:
        return "size"
    if "visit-ended" in reasons:
        return "miss"
    return "cancelled"


def _open(cell, x, signal_ms, activate_ms, now, quote, rates):
    u = x.update
    record = x.before.commitment or u.state.commitment
    _check(record and x.prior and x.fills and x.fills[0].kind == "entry", "missing-entry")
    plan, allocation = record.plan, record.size
    signal = x.prior.signal
    _check(plan.origin == signal.origin and plan.side == signal.side
           and x.fills[0].price == plan.entry and x.fills[0].steps == u.entered == allocation.steps
           and u.protected == plan.stop and "protect" in x.actions, "entry-protection")
    entry_side = quote.ask if plan.sign > 0 else quote.bid
    market = signal.limit is None
    if market:
        _check(plan.entry == entry_side + plan.sign * rates.slip, "entry-price")
    else:
        _check((entry_side - plan.entry) * plan.sign <= 0 and x.before.reserved, "uncrossed-limit")
    qty = F(u.entered, 100)
    gross_r = abs(plan.entry - plan.stop) * qty
    _check(allocation.risk == gross_r + qty * (rates.slip + rates.commission)
           and allocation.margin == qty * plan.entry / 10, "wrong-allocation")
    name, group = _names(cell, plan.origin, plan.side, signal.parent_ms)
    return Parent(name, group, plan.side, now, u.entered, (), (), gross_r,
                  allocation.risk, allocation.margin,
                  (quote.ask - quote.bid) * qty if plan.sign > 0 else ZERO,
                  rates.slip * qty if market else ZERO,
                  signal_ms=signal_ms, activate_ms=activate_ms, entry=plan.entry)


def _mark(parent, x, number, now, quote, rates):
    sign = 1 if parent.side == "buy" else -1
    liquidation = (quote.bid if sign > 0 else quote.ask) - sign * rates.slip
    u = x.update
    exits = []
    spread, slip = parent.spread, parent.slip
    for fill in x.fills[int(bool(u.entered)):]:
        qty = F(fill.steps, 100)
        if sign < 0:
            spread += qty * (quote.ask - quote.bid)
        if fill.kind in ("stop", "clock"):
            _check(fill.price == liquidation, "wrong-liquidation")
            slip += rates.slip * qty
        gross = sign * (fill.price - parent.entry) * qty
        exits.append(Exit(now, fill.steps, gross, fill.kind, number, fill.price))
    _check(u.exited == tuple(e.steps for e in exits)
           and u.gross == sum(e.gross for e in exits)
           and u.fees == rates.commission * sum(f.steps for f in x.fills) / 200,
           "wrong-fill-amount")
    marks = parent.valuations
    if u.state.held:
        # Preserve one post-event mark of residual inventory only.
        floating = (sign * (liquidation - parent.entry) - rates.commission / 2) * u.state.held / 100
        _check(u.state.equity == u.state.cash + floating, "wrong-open-mark")
        marks += (Valuation(now, floating),)
    return replace(parent, exits=parent.exits + tuple(exits), valuations=marks,
                   spread=spread, slip=slip)


def _postings(before, u, rates):
    state = u.state
    _check(state.day == u.step.event.receipt_bounds[0] // DAY_MS
           and before.gross + u.gross == state.gross and before.fees + u.fees == state.fees
           and before.carry + u.carry == state.carry
           and before.held + u.entered - sum(u.exited) == state.held
           and not state.incidents and state.equity is not None
           and (state.held or state.equity == state.cash), "wrong-cash-posting")
    _check(state.day - before.day == len(u.boundaries)
           and u.carry == sum(b.carry for b in u.boundaries), "missing-boundary")
    reference = before.equity
    plan = before.commitment.plan if before.held else None
    for day, b in enumerate(u.boundaries, before.day + 1):
        rate = rates.long if plan and plan.sign > 0 else rates.short
        charge = rate * before.held * (1, 1, 3, 1, 1, 0, 0)[(day + 2) % 7] / 100
        _check((b.day, b.held, b.origin, b.reference, b.carry, b.equity)
               == (day, before.held, plan.origin if plan else None,
                   reference, charge, reference - charge), "wrong-boundary")
        reference = b.equity


def convert(partition: str, result: Result, rows: tuple) -> Ledger:
    """Read one complete S27 result and its private receipt tuple, without replay."""
    try:
        return _convert(partition, result, rows)
    except (AttributeError, IndexError, KeyError, TypeError):
        raise InputError("invalid-receipts") from None


def _convert(partition, result, rows):
    _check(type(result) is Result and type(rows) is tuple and type(result.deliveries) is int
           and len(rows) == result.deliveries and rows and type(result.policy) is str
           and result.policy in CORE and type(partition) is str
           and partition in ("development", "validation") and type(result.offset) is int
           and result.offset >= 0 and all(r is not None for r in rows), "invalid-receipts")
    rates = costs(result.profile)
    events = tuple(r.update.step.event for r in rows)
    _check(type(events[-1]) is Watermark and input_digest(events) == result.source, "wrong-source")
    end = events[-1].until_ms
    first = next((e.receipt_bounds[0] // DAY_MS for e, r in zip(events, rows) if r.funded), None)
    _check(first is not None and first <= (end - 1) // DAY_MS, "no-funded-interval")
    days = tuple(range(first, (end - 1) // DAY_MS + 1))
    entries, marks, parents, skips = [], [], [], []
    before = prior = parent = signal_ms = activated = None
    funded = False
    for local, row in enumerate(rows, 1):
        u = row.update
        event, state = u.step.event, u.state
        _check(event.order == local and type(row.funded) is bool and (row.funded or not funded),
               "changed-delivery-order")
        if not row.funded:
            _check(not state.occupied and state.equity == state.cash == CAPITAL
                   and not (state.gross or state.fees or state.carry or u.entered or u.exited
                            or u.fees or u.gross or u.carry), "warmup-flow")
            before = state
            continue
        funded = True
        x = row.execution
        if before is not None:
            _postings(before, u, rates)
        marks.extend(Mark(b.day - 1, b.reference) for b in u.boundaries if b.day > first)
        if result.policy == "CASH":
            _check(x is None and not state.occupied and state.cash == state.equity == CAPITAL
                   and not (u.entered or u.exited or u.gross or u.fees or u.carry), "cash-activity")
            before = state
            continue
        _check(type(x) is Execution and x.update == u and x.prior == prior
               and (before is None or x.before == before)
               and x.publication.step.event == event, "broken-execution-chain")
        if before is None:
            _check(not x.before.occupied and x.before.cash == x.before.equity == CAPITAL,
                   "unfunded-start")
            _postings(x.before, u, rates)
        now = event.receipt_bounds[1]
        master = result.offset + local
        if result.policy in REFERENCES:
            skips.extend(_hourly(result, row, end, now))
        for s in x.signals:
            if s.origin == x.selected and x.active is not None:
                _check(prior is None and x.active.signal == s, "conflicting-claim")
                signal_ms, activated = now, None
            else:
                reason = "busy" if prior else _reason(x)
                skips.append(_decline(result, s, now, now, reason))
        if x.active and prior is None:
            _check(x.active.signal in x.signals and x.selected == x.active.signal.origin,
                   "missing-claim")
        if x.active and prior:
            _check(x.active.signal == prior.signal, "changed-claim")
        if prior and prior.terms is None and x.active and x.active.terms:
            activated = now
        if prior and not x.active and not (x.before.held or u.entered):
            skips.append(_decline(result, prior.signal, signal_ms, now, _reason(x),
                                  attempted=True, activated=activated))
        quote = type(event) is Quote and event.tradeable
        if u.entered:
            _check(quote and parent is None and signal_ms is not None and activated is not None,
                   "missing-activation")
            entries.append(master)
            parent = _open(result, x, signal_ms, activated, now, event, rates)
        if parent and quote:
            parent = _mark(parent, x, master, now, event, rates)
            if not state.held:
                parents.append(parent)
                parent = None
        else:
            _check(not (x.fills or u.entered or u.exited or u.fees or u.gross), "unmatched-fills")
        _check(bool(parent) == bool(state.held) and bool(x.active) == state.occupied,
               "position-mismatch")
        prior, before = x.active, state
    final = result.state
    _check(before == final and not (parent or prior or final.occupied or final.incidents)
           and tuple(entries) == result.entries, "unfinished-receipts")
    if not marks or marks[-1].day < days[-1]:
        marks.append(Mark(days[-1], final.cash))
    _check(tuple((m.day, m.equity) for m in marks) == result.days, "wrong-daily-marks")
    ledger = Ledger(result.policy, partition, result.profile, tuple(marks), tuple(parents), tuple(skips))
    summary = summarize(ledger, days)
    _check(summary.valid and summary.trades == len(entries)
           and (summary.gross, summary.fees, summary.carry) == (final.gross, final.fees, final.carry)
           and summary.net == sum(summary.daily) == final.cash - CAPITAL
           and (summary.max_drawdown, summary.pauses) == (final.max_drawdown, final.pauses),
           "unreconciled-settlement")
    return ledger
