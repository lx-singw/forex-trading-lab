"""Published synthetic setup facts and immutable execution receipts."""

from dataclasses import dataclass

from .balances import Account
from .bars import FRAMES, Publication
from .events import InputError, Quote, integer
from .funding import Update
from .prices import Terms, policy_spec


@dataclass(frozen=True, slots=True)
class Signal:
    """One already eligible origin. Prices are absolute integer bid points.

    The caller supplies a policy deadline and any earlier price-watch start.
    Receipt of this signal, never the parent time, starts its processing delay.
    """

    origin: int
    side: str
    anchor: int
    target: int
    expires_ms: int
    limit: int | None = None
    parent_ms: int | None = None
    center_ms: int | None = None
    line: int | None = None
    watch_ms: int | None = None
    frame: str | None = None

    def __post_init__(self):
        integer(self.origin, minimum=1)
        integer(self.anchor, minimum=1)
        integer(self.target, minimum=0)
        integer(self.expires_ms)
        for value in (self.limit, self.line):
            if value is not None:
                integer(value, minimum=1)
        for value in (self.parent_ms, self.center_ms, self.watch_ms):
            if value is not None:
                integer(value)
        if type(self.side) is not str or self.side not in ("buy", "sell"):
            raise InputError("invalid-side")
        if self.frame is not None and (type(self.frame) is not str or self.frame not in FRAMES):
            raise InputError("invalid-signal-frame")

    @property
    def sign(self) -> int:
        return 1 if self.side == "buy" else -1

    def rank(self, policy: str, publication: Publication) -> tuple[int, int, str]:
        spec = policy_spec(policy)
        if (self.limit is None) != (spec.entry == "market"):
            raise InputError("invalid-order-type")
        if not self.target and spec.room != "fixed2":
            raise InputError("invalid-target")
        if self.line is not None and not policy.startswith("IE-"):
            raise InputError("invalid-line")
        if self.frame is not None and not any(b.frame == self.frame for b in publication.bars):
            raise InputError("missing-confirmation")
        now = publication.step.event.receipt_bounds[1]
        parent = self.parent_ms if self.parent_ms is not None else now
        center = self.center_ms if self.center_ms is not None else parent
        if center > parent or parent > now or self.watch_ms is not None and self.watch_ms > now:
            raise InputError("future-origin")
        tie = center if policy.startswith(("IE-", "TM-")) else 0
        return parent, tie, str(self.origin)

    def veto(self, policy: str, quote: Quote, *, resting: bool) -> str:
        """Facts on known levels. An active executable crossing takes priority."""
        if policy_spec(policy).room == "fixed2":
            return ""
        if (quote.bid - self.target) * self.sign >= 0:
            return "target-spent"
        if resting:
            return ""
        if self.limit is not None and (quote.bid - self.limit) * self.sign <= 0:
            return "missed-entry"
        if (quote.bid - self.anchor) * self.sign <= 0:
            return "lost-anchor"
        if self.line is not None:
            distance = (quote.bid - self.line) * self.sign
            if distance > 0 or distance == 0 and policy != "IE-C":
                return "lost-line"
        return ""


@dataclass(frozen=True, slots=True)
class Ticket:
    signal: Signal
    ready_ms: int
    liquidate_ms: int
    end_ms: int
    terms: Terms | None = None
    visited: bool = False
    effective_ms: int | None = None


@dataclass(frozen=True, slots=True)
class Fill:
    kind: str
    price: int
    steps: int


@dataclass(frozen=True, slots=True)
class Result:
    publication: Publication
    update: Update
    signals: tuple[Signal, ...]
    selected: int | None
    blocked: tuple[int, ...]
    active: Ticket | None
    actions: tuple[str, ...]
    fills: tuple[Fill, ...]
    vetoes: tuple[str, ...]
    before: Account
    prior: Ticket | None
    price_veto: bool
    invalidated: bool
