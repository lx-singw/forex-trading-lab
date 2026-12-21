"""P23-S08 single-policy execution on invented, ordered EURUSD observations."""

from dataclasses import replace
from datetime import date
from fractions import Fraction

from .balances import Account
from .bars import Publication
from .chart import Chart
from .civil import Session
from .cutoffs import Partition, bar_deadline, due
from .dispatch import Decision, resolve
from .events import Clock, Event, EventKey, InputError, Quote, integer
from .fingerprints import _snapshot as snapshot_event
from .funding import Book, Update, _snapshot
from .intents import Fill, Result, Signal, Ticket
from .prices import policy_spec


def _fills(decision: Decision | None, update: Update) -> tuple[Fill, ...]:
    if decision is None:
        return ()
    fills = []
    if update.entered:
        plan = decision.ticket.terms.plan
        if update.protected != plan.stop:
            raise InputError("unprotected-entry")
        fills.append(Fill("entry", plan.entry, update.entered))
    for leg, qty in zip(decision.exits, update.exited, strict=True):
        fills.append(Fill(leg.kind, leg.price, qty))
    return tuple(fills)


class Simulator:
    """One policy and cost cell. Signals contain chart levels, never fills.

    Supply an S05 event once to both the S06 chart and the S07 book. Supply
    setup facts on their publication event. No terminal, data reader, broker
    interface, account selector or strategy callbacks exist here.
    """

    def __init__(self, policy: str, profile: str, *, sessions: tuple[Session, ...],
                 frames: tuple[str, ...], known_ms: int, partition: Partition,
                 holidays: tuple[date, ...] = (), max_gap_ms: int | None = None):
        self._spec = policy_spec(policy)
        self._policy = policy
        self._profile = profile
        if type(partition) is not Partition:
            raise InputError("invalid-partition")
        self._partition = replace(partition)
        self._chart = Chart(sessions, frames, known_ms=known_ms, holidays=holidays,
                            max_gap_ms=max_gap_ms)
        self._start = sessions[0].start_ms
        self._breaks = tuple((a.end_ms, b.start_ms) for a, b in zip(sessions, sessions[1:])
                             if a.end_ms < b.start_ms)
        if self._start >= partition.last_entry_ms or sessions[-1].end_ms != partition.end_ms:
            raise InputError("partition-coverage")
        self._book = Book(profile, funded_ms=self._start)
        self._ticket: Ticket | None = None
        self._consumed: set[int] = set()
        self._seen: dict[EventKey, tuple] = {}
        self._quotes: list[Quote] = []
        self._clocks = 0
        self._halted = False
        self._sealed = False

    @property
    def halted(self) -> bool:
        return self._halted

    @property
    def state(self) -> Account:
        return self._book.state

    @property
    def active(self) -> Ticket | None:
        return _snapshot(self._ticket)

    @property
    def complete(self) -> bool:
        return (not self.halted and self._chart.complete and self._ticket is None
                and not self.state.occupied and not self.state.incidents)

    def require_complete(self) -> None:
        """Seal only after actual finality, flat settlement and no funding incident."""
        if not self.complete:
            self._halted = True
            raise InputError("incomplete-simulation")
        self._sealed = True

    def push(self, event: Event, *, signals: tuple[Signal, ...] = (),
             price_veto: bool = False, invalidated: bool = False,
             free: int | Fraction | None = None, covered: bool = True) -> Result | None:
        """Process one delivery. The two explicit vetoes apply to the prior slot.

        Price vetoes reflect intervening known evidence. Invalidated denotes a
        publication veto on this delivery, including injected tie witnesses.
        """
        if self.halted or self._sealed:
            raise InputError("halted" if self.halted else "sealed")
        try:
            if covered is not True:
                raise InputError("unsupported-coverage")
            if (type(signals) is not tuple or any(type(s) is not Signal for s in signals)
                    or type(price_veto) is not bool or type(invalidated) is not bool
                    or free is not None and type(free) not in (int, Fraction)):
                raise InputError("invalid-delivery")
            event = snapshot_event(event)
            signals = tuple(replace(s) for s in signals)
            instructions = (event, signals, price_veto, invalidated, _snapshot(free))
            if event.key in self._seen:
                if self._seen[event.key] != instructions:
                    raise InputError("conflicting-delivery")
                return None
            if len({s.origin for s in signals}) != len(signals):
                raise InputError("duplicate-origin")
            result = self._deliver(event, signals, price_veto, invalidated, free)
            self._seen[event.key] = instructions
            self._consumed.update(s.origin for s in signals)
            if isinstance(event, Clock):
                self._clocks += 1
            return _snapshot(result)
        except InputError:
            self._halted = True
            raise

    def _deliver(self, event, signals, price_veto, invalidated, free):
        before = self.state
        prior = self._ticket
        if before.held and due(event, self._ticket.end_ms):
            # Advance to the failed deadline only. Never admit a later price
            # into this partition, including a price stamped exactly at expiry.
            if event.order != len(self._seen) + 1:
                raise InputError("delivery-order")
            terminal = Clock(seq=self._clocks + 1, order=event.order, receipt_ms=prior.end_ms)
            if isinstance(event, Clock) and event.seq != terminal.seq:
                raise InputError("missing-sequence")
            publication = self._chart.push(terminal)
            update = self._book.post(terminal, unresolved=True)
            self._halted = True
            return Result(publication, update, (), None, (), prior, ("unresolved",), (), (),
                          before, prior, False, False)

        end = self._partition.end_ms
        if isinstance(event, Quote) and due(event, end):
            raise InputError("outside-partition")
        if event.receipt_bounds[1] > end:
            raise InputError("outside-partition")
        publication = self._chart.push(event)
        if isinstance(event, Quote) and event.tradeable:
            self._quotes.append(event)
        ordered = sorted(signals, key=lambda s: s.rank(self._policy, publication))
        decision = None
        selected = None
        ticket = self._ticket
        claim = None
        vetoes = ()
        if before.occupied:
            decision = resolve(self._policy, self._profile, self._partition, publication,
                               before, ticket, price_veto=price_veto, invalidated=invalidated)
            ticket = decision.ticket
            vetoes = decision.vetoes
        else:
            candidate = next((s for s in ordered if s.origin not in self._consumed), None)
            if candidate:
                selected = candidate.origin
                ticket, vetoes = self._schedule(candidate, publication)
                if ticket:
                    claim = selected

        update = self._book.post(event, claim=claim, free=free,
                                 plan=decision.plan if decision else None,
                                 enter=bool(decision and decision.enter),
                                 exits=decision.exits if decision else (),
                                 cancel=bool(decision and decision.cancel))
        if update.step.event != publication.step.event:
            raise InputError("divergent-cursors")
        if update.rejection:
            vetoes += (update.rejection,)
        self._ticket = ticket if update.state.occupied else None
        blocked = tuple(s.origin for s in ordered
                        if s.origin != selected or claim is None or update.rejection)
        fills = _fills(decision, update)
        actions = self._actions(publication, decision, update, fills, invalidated, blocked,
                                before.pauses, before.waiting is not None)
        return Result(publication, update, signals, selected, blocked, self._ticket,
                      actions, fills, vetoes, before, prior, price_veto, invalidated)

    def _schedule(self, signal: Signal, publication: Publication):
        event = publication.step.event
        now = event.receipt_bounds[1]
        start, end = self._partition.window(self._policy, now)
        if due(event, min(signal.expires_ms, start, self._partition.last_entry_ms)):
            return None, ("deadline",)
        watch = signal.watch_ms
        bound = [bar for bar in publication.bars if bar.frame == signal.frame]
        for close, reopen in self._breaks:
            if close <= now and not due(event, reopen):
                if self._policy != "TM-A" or signal.frame != "TM_W1":
                    return None, ("closure",)
                deadline = bar_deadline(self._policy, bound[-1], opening_ms=reopen)
                if signal.expires_ms > deadline:
                    raise InputError("invalid-weekly-deadline")
        if bound:
            latest = bound[-1].end_ms
            watch = latest if watch is None else min(watch, latest)
        if watch is not None and watch < self._start:
            raise InputError("missing-watch-history")
        # Delayed confirmation must account for already observed touches.
        # A trigger without a separate watch interval still sees its quote.
        recent = (event,) if isinstance(event, Quote) and event.tradeable else ()
        for q in (self._quotes if watch is not None else recent):
            if watch is not None and q.source_bounds[1] < watch:
                continue
            if watch is not None and q.source_bounds[0] < watch:
                raise InputError("ambiguous-watch")
            reason = signal.veto(self._policy, q, resting=False)
            if reason:
                return None, (reason,)
        ready = now + 2000
        integer(ready)
        return Ticket(signal, ready, start, end), ()

    def _actions(self, publication, decision, update, fills, invalidated, blocked, prior_pauses,
                 was_waiting):
        labels = ["roll"] * len(update.boundaries)
        published = [f"publish-{bar.frame}" for bar in publication.bars]
        if invalidated and not published:
            published.append("publish")
        # An already effective commitment always precedes new evidence.
        publish_first = bool(decision and (
            decision.vetoes == ("invalidated",)
            or (was_waiting and self._spec.priority == "publish-first" and not decision.cancel)
        ))
        if decision and "expire" in decision.actions:
            labels.insert(0, "expire")
        if publish_first:
            labels.extend(published)
        if decision and "expire" not in decision.actions:
            labels.extend(decision.actions)
        for fill in fills:
            labels.append(fill.kind)
            if fill.kind == "entry":
                labels.append("protect")
        if decision and decision.plan and update.state.reserved:
            labels.append("reserve")
        if update.rejection:
            labels.append("reject")
        if update.state.pauses > prior_pauses:
            labels.append("pause")
        if not publish_first:
            labels.extend(published)
        if not decision and update.state.waiting:
            labels.append("claim")
        labels.extend("block" for _ in blocked)
        return tuple(labels)
