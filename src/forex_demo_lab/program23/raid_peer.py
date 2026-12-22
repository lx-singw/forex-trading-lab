"""S20. Freeze the pound's evidence at the euro's N publication."""

from dataclasses import dataclass, field, replace

from .bars import Bar
from .chart import Chart
from .events import Event, EventKey, InputError, Quote, Watermark
from .evidence import digest
from .peer import diagnose_peer, peer_at
from .sequence import MAX_EVENTS


@dataclass(frozen=True, slots=True)
class Peer:
    """Independent invented GBPUSD cursor, with optional proven cross-clock ties.

    Each pair names earlier and later proof identities at one exact timestamp.
    Symbol-local sequence numbers alone never establish that relationship.
    """

    tape: tuple[Event, ...] = ()
    reliable: bool = True
    ties: tuple[tuple[EventKey, EventKey], ...] = ()

    def __post_init__(self):
        if (type(self.tape) is not tuple or len(self.tape) > MAX_EVENTS
                or type(self.reliable) is not bool or type(self.ties) is not tuple
                or any(type(e) not in (Quote, Watermark) or e.symbol != "GBPUSD"
                       for e in self.tape)):
            raise InputError("invalid-peer-source")
        for pair in self.ties:
            if (type(pair) is not tuple or len(pair) != 2
                    or any(type(k) is not EventKey for k in pair)
                    or {k.stream for k in pair} != {"EURUSD", "GBPUSD"}):
                raise InputError("invalid-peer-order")
        if len({frozenset(pair) for pair in self.ties}) != len(self.ties):
            raise InputError("contradictory-peer-order")


@dataclass(frozen=True, slots=True)
class Verdict:
    status: str
    cutoff_ms: int
    bars: tuple[Bar, ...] = ()
    reference: int | None = None
    later: int | None = None
    phase: str = ""
    proof_ms: int | None = None
    proof_key: EventKey | None = None
    reason: str = ""

    @property
    def admitted(self):
        return self.status == "admit"


def _extension(path, bars):
    buy = path.plan.side == "buy"
    sign = 1 if buy else -1
    prices = tuple(b.low if buy else b.high for b in bars)
    later = min(prices[1:]) if buy else max(prices[1:])
    phase = ""
    for b, price in zip(bars[1:], prices[1:], strict=True):
        if sign * (price - prices[0]) < 0:
            phase = "n" if b.start_ms == path.n.start_ms else (
                "m" if b.start_ms == path.m.start_ms else "before-m")
            break
    return Verdict("admit" if phase else "negative", path.n.published_ms, bars,
                   prices[0], later, phase, bars[-1].published_ms, bars[-1].proof_key)


@dataclass(slots=True)
class Observer:
    """Keep the two S06 cursors independent. Only EURUSD advances execution."""

    source: Peer
    chart: Chart
    euro_definition: str
    index: int = 0
    bars: list[Bar] = field(default_factory=list)
    issue: str = ""

    def _advance(self, last, *, audit):
        if not self.source.reliable:
            self.issue = "unreliable"
        while not self.issue and self.index < len(self.source.tape):
            if self.bars and self.bars[-1].end_ms >= last.end_ms:
                break
            event = self.source.tape[self.index]
            if not audit and event.receipt_bounds[1] > last.earliest_ms:
                break
            self.index += 1
            try:
                pub = self.chart.push(event)
            except InputError as exc:
                self.issue = str(exc)
                break
            if pub:
                self.bars.extend(b for b in pub.bars if b.frame == "M5")

    def _views(self, primary, bars):
        """Check the two known symbol-specific definitions before grid pairing.

        The charts are constructed with the same parameters except symbol.
        S06 includes the symbol list in each definition. Keep native bars in
        receipts, using the joint definition only for the S06 comparison.
        """
        pound = self.chart.definition_digest
        if (any(b.definition_digest != self.euro_definition for b in primary)
                or any(b.definition_digest != pound for b in bars)):
            raise InputError("incompatible-peer-grid")
        grid = digest((self.euro_definition, pound))
        # Only N's proof needs a cross-stream comparison. A proved tie puts
        # the admitted GBP prefix before it. Count that prefix in the
        # cutoff rank and count the EUR prefix in a proved later rank.
        eur_offset, after = 0, None
        if bars:
            a, b = primary[-1], bars[-1]
            if a.earliest_ms == a.published_ms == b.earliest_ms == b.published_ms:
                if (b.proof_key, a.proof_key) in self.source.ties:
                    eur_offset = b.order
                elif (a.proof_key, b.proof_key) in self.source.ties:
                    prior = [p for p in bars if p.order < b.order]
                    if not prior or prior[-1].published_ms < a.earliest_ms:
                        eur_offset = prior[-1].order if prior else 0
                        after = b.proof_key

        eur = tuple(replace(b, definition_digest=grid, order=b.order + eur_offset)
                    for b in primary)
        gbp = tuple(replace(b, definition_digest=grid,
                            order=b.order + (primary[-1].order if b.proof_key == after else 0))
                    for b in bars)
        return eur, gbp, bool(eur_offset or after)

    def decide(self, path, *, audit=False):
        """An audit may distinguish a late miss. It cannot authorize a new order."""
        last = path.n
        self._advance(last, audit=audit)
        bars = tuple(b for b in self.bars if path.s.start_ms <= b.start_ms < last.end_ms)
        primary, peer, ordered = self._views(path.window, bars)
        # A later outage cannot erase an already proved earlier window.
        issue = "" if bars and bars[-1].end_ms == last.end_ms else self.issue
        window = peer_at(primary, peer, ordered=ordered, reliable=not issue)
        if window.status == "timely":
            return _extension(path, bars)
        if audit and diagnose_peer(window, peer, reliable=not issue) == "late":
            return Verdict("late", last.published_ms, proof_ms=bars[-1].published_ms,
                           proof_key=bars[-1].proof_key)
        return Verdict("unknown", last.published_ms, reason=issue or "unproved-finality")

    def coverage(self):
        """After settlement, check the remainder without revising any decision."""
        if not self.source.reliable:
            return "unreliable"
        if self.issue:
            return self.issue
        try:
            for event in self.source.tape[self.index:]:
                self.chart.push(event)
                self.index += 1
            self.chart.require_complete()
        except InputError as exc:
            self.issue = str(exc)
        return self.issue
