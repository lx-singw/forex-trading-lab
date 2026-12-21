"""Resolve only a previously claimed slot, before considering fresh signals."""

from dataclasses import dataclass, replace

from .balances import Account, Plan
from .bars import Publication
from .cutoffs import Partition, due, eligible_close
from .events import InputError, Quote
from .funding import Exit
from .intents import Ticket
from .prices import policy_spec, prices, select_exits


@dataclass(frozen=True, slots=True)
class Decision:
    ticket: Ticket
    cancel: bool = False
    plan: Plan | None = None
    enter: bool = False
    exits: tuple[Exit, ...] = ()
    actions: tuple[str, ...] = ()
    vetoes: tuple[str, ...] = ()


def _retire(ticket: Ticket, *reasons: str, action: str = "retire") -> Decision:
    return Decision(ticket, cancel=True, actions=(action,), vetoes=tuple(reasons))


def _working(policy: str, profile: str, ticket: Ticket, quote: Quote | None,
             vetoes: tuple[str, ...]) -> Decision:
    """A proven trigger wins over any prospective price or publication veto."""
    terms = ticket.terms
    if quote:
        pay = quote.ask if terms.plan.sign == 1 else quote.bid
        if (pay - terms.plan.entry) * terms.plan.sign <= 0:
            exits = select_exits(terms, profile, quote, partial=False, forced=False)
            return Decision(ticket, enter=True, exits=exits)
    if vetoes:
        return _retire(ticket, *vetoes)
    if quote and policy == "JEA-A":
        # First continuous bid visit can end without the ask ever trading.
        inside = (quote.bid - ticket.signal.limit) * ticket.signal.sign <= 0
        if ticket.visited and not inside:
            return _retire(ticket, "visit-ended")
        if inside and not ticket.visited:
            return Decision(replace(ticket, visited=True), actions=("visit",))
    return Decision(ticket, actions=("wait",))


def resolve(policy: str, profile: str, partition: Partition, publication: Publication,
            state: Account, ticket: Ticket, *, price_veto: bool, invalidated: bool) -> Decision:
    event = publication.step.event
    quote = event if isinstance(event, Quote) and event.tradeable else None
    if not state.held:
        expiry = min(ticket.signal.expires_ms, ticket.liquidate_ms, partition.last_entry_ms)
        if due(event, expiry):
            return _retire(ticket, "deadline", action="expire")
        if publication.closures:
            return _retire(ticket, "closure", action="expire")
    if quote and ticket.effective_ms is not None and quote.source_bounds[0] < ticket.effective_ms:
        raise InputError("unproven-execution-order")
    if state.held:
        if not quote:
            return Decision(ticket)
        partial = state.held < state.commitment.size.steps
        exits = select_exits(ticket.terms, profile, quote, partial=partial, forced=False)
        # The liquidation boundary only matters for a surviving quantity.
        if (not exits or exits[-1].kind == "first") and eligible_close(
                quote, ticket.liquidate_ms, ticket.end_ms):
            exits = select_exits(ticket.terms, profile, quote, partial=partial, forced=True)
        return Decision(ticket, exits=exits)

    signal = ticket.signal
    observed = signal.veto(policy, quote, resting=bool(state.reserved)) if quote else ""
    before = tuple(reason for reason in (observed, "price-veto" if price_veto else "") if reason)
    after = ("invalidated",) if invalidated else ()
    if state.reserved:
        return _working(policy, profile, ticket, quote, before + after)
    if before or (after and policy_spec(policy).priority == "publish-first"):
        return _retire(ticket, *before, *after)
    if not quote or not quote.ready_after(ticket.ready_ms):
        if after:
            return _retire(ticket, *after)
        return Decision(ticket, actions=("wait",))

    terms, reason = prices(policy, profile, quote, origin=signal.origin, side=signal.side,
                           anchor=signal.anchor, target=signal.target, limit=signal.limit)
    if terms is None:
        return _retire(ticket, reason, action="reject")
    armed = replace(ticket, terms=terms, effective_ms=quote.receipt_bounds[1])
    if signal.limit is not None:
        return Decision(armed, plan=terms.plan)
    # Market prices are already slipped. An invalid stop at the decision
    # cannot authorize the exposure. Gaps on working limits are handled above.
    side = quote.bid if signal.sign == 1 else quote.ask
    if (side - terms.plan.stop) * signal.sign <= 0:
        return _retire(ticket, "invalid-stop", action="reject")
    return Decision(armed, plan=terms.plan, enter=True)
