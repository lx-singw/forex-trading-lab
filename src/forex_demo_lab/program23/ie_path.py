"""S16. One chronological recovery and breach register shared by four policies."""

from dataclasses import dataclass, field, replace

from .bars import Bar, Publication
from .cutoffs import due, ie_deadline
from .events import InputError, Quote
from .grids import WIDTHS
from .ie_outer import Parent, recover
from .ie_turn import Turn, advance, known
from .intents import Signal
from .jea_a import Panel


POLICIES = ("IE-S", "IE-A", "IE-B", "IE-C")


def _expired(event, first, last):
    if due(event, first) != due(event, last):
        raise InputError("ambiguous-ie-expiry")
    return due(event, first)


@dataclass(frozen=True, slots=True)
class Path:
    """A new immutable version on each change. Only this event's triggers are emitted."""

    turn: Turn
    stage: str = "parent"
    u: Quote | None = None
    w: Quote | None = None
    lost_z: Quote | None = None
    reason: str = ""
    witness: Quote | None = None
    triggers: tuple[str, ...] = ()

    @property
    def parent(self) -> Parent:
        return self.turn.parent

    @property
    def number(self):
        return self.parent.number

    @property
    def key(self):
        return self.parent.key

    @property
    def block_reason(self):
        if self.lost_z:
            return "block-spent"
        return self.parent.block.reason if self.parent.block else "no-block"

    @property
    def terminal(self):
        return bool(self.reason or self.w)

    def retire(self, reason, q=None):
        return replace(self, stage="retire", reason=reason, witness=q, triggers=())

    def deadlines(self, policy):
        """Source uncertainty is retained through the account decision."""
        origin = self.parent.o.end_ms
        return tuple(ie_deadline(policy, origin, u, w_ms=self.w.source_bounds[i]
                                 if policy == "IE-C" else None)
                     for i, u in enumerate(self.u.source_bounds))

    def proposal(self, policy):
        if policy not in self.triggers:
            return None
        o = self.parent
        line = o.block.z if policy == "IE-C" else self.turn.l
        return Signal(o.number, o.side, o.y, o.t, self.deadlines(policy)[0], line=line,
                      parent_ms=o.o.published_ms, center_ms=o.o.start_ms)

    def on_event(self, event):
        if self.terminal:
            return self
        o = self.parent
        if self.u:
            first, last = (t + WIDTHS["H1"] for t in self.u.source_bounds)
            if _expired(event, min(first, o.deadline_ms), min(last, o.deadline_ms)):
                if first < o.deadline_ms <= last:
                    raise InputError("ambiguous-ie-first-cutoff")
                reason = "contact-expired" if last < o.deadline_ms else "parent-expired"
                return self.retire(reason)
        elif due(event, o.deadline_ms):
            return self.retire("parent-expired")
        if type(event) is not Quote or not event.tradeable:
            return self
        q, sign = event, o.sign
        if (q.bid - o.y) * sign <= 0:
            return self.retire("lost-y", q)
        if (q.bid - o.t) * sign >= 0:
            return self.retire("target-spent", q)
        touch = not self.block_reason and (q.bid - o.block.z) * sign <= 0
        if self.u:
            if (q.bid - self.turn.k) * sign >= 0:
                return self.retire("recovered-k", q)
            if touch:
                return replace(self, stage="contact", w=q, triggers=("IE-C",))
            return self
        if self.turn.l is None or (q.bid - self.turn.l) * sign >= 0:
            if touch:
                return replace(self, stage="block-spent", lost_z=q)
            return self

        # First strict breach consumes U even when I or F is still in flight.
        if not known(self.turn.l_pivot.window[-1], q):
            return self.retire("stale-l", q)
        has_i = known(self.turn.i, q)
        has_f = known(self.turn.f, q)
        picks = ("IE-S",)
        if has_i:
            picks += ("IE-A",)
            if has_f:
                picks += ("IE-B",)
        reason = self.block_reason
        if not has_i:
            reason = reason or "no-break"
        elif not reason and touch:
            return replace(self, stage="breach-contact", u=q, w=q, triggers=picks + ("IE-C",))
        return replace(self, stage="breach", u=q, triggers=picks, reason=reason)


@dataclass(slots=True)
class Register:
    panel: Panel
    hours: list[Bar] = field(default_factory=list)
    quarters: list[Bar] = field(default_factory=list)
    quotes: list[Quote] = field(default_factory=list)
    pending: dict[int, Path] = field(default_factory=dict)

    def _record(self, item, events):
        events.append(item)
        if item.terminal:
            self.pending.pop(item.number, None)
        else:
            self.pending[item.number] = item

    def _child(self, item, bar, events):
        if item.u or bar.start_ms < item.parent.start_ms:
            return
        old = item.turn
        turn = advance(old, bar)
        changed = replace(item, turn=turn)
        if turn.reason:
            self._record(changed.retire(turn.reason), events)
            return
        for attr in ("k", "l", "i", "f"):
            if getattr(old, attr) is None and getattr(turn, attr) is not None:
                if attr == "l":
                    # The confirming window can lag the raw price stream.
                    since = turn.l_pivot.center.end_ms
                    stale = next((q for q in self.quotes if q.source_ms >= since
                                  and (q.bid - turn.l) * item.parent.sign < 0), None)
                    if stale:
                        self._record(changed.retire("stale-l", stale), events)
                        return
                self._record(replace(changed, stage=attr), events)
                return
        self.pending[item.number] = changed

    def observe(self, pub: Publication) -> tuple[Path, ...]:
        event, events = pub.step.event, []
        if type(event) is Quote and event.tradeable:
            self.quotes.append(event)
        for item in tuple(self.pending.values()):
            update = item.on_event(event)
            if update is not item:
                self._record(update, events)

        # S06 publishes H4 before the last M15 child. Evaluate O against
        # its own sixteen children once the entire batch is available.
        self.quarters.extend(b for b in pub.bars if b.frame == "M15")
        for b in pub.bars:
            if b.frame == "H4":
                self.hours.append(b)
                if self.panel.funded_ms <= b.start_ms < self.panel.partition.last_entry_ms:
                    parent = recover(self.panel, tuple(self.hours), tuple(self.quarters),
                                     tuple(self.quotes))
                    self._record(Path(Turn(parent), reason=parent.reason), events)
            elif b.frame == "M15":
                for item in tuple(self.pending.values()):
                    self._child(item, b, events)
        return tuple(events)
