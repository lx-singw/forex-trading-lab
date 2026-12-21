"""P23-S07. Single-account synthetic ledger with explicit, atomic deliveries."""

from dataclasses import dataclass, fields, is_dataclass, replace
from fractions import Fraction

from .balances import DAY_MS, Account, Boundary, Plan, advance, incident, mark
from .events import Clock, Event, EventKey, InputError, Quote, integer
from .postings import Exit, fill, reserve, settle
from .sequence import Sequencer, Step
from .sizing import costs


def _snapshot(value):
    """Detach validated records. deepcopy alone shares Fraction instances."""
    if type(value) is Fraction:
        return Fraction(value.numerator, value.denominator)
    if type(value) is tuple:
        return tuple(_snapshot(item) for item in value)
    if is_dataclass(value):
        return replace(value, **{f.name: _snapshot(getattr(value, f.name)) for f in fields(value)})
    return value


@dataclass(frozen=True, slots=True)
class Update:
    step: Step
    state: Account
    boundaries: tuple[Boundary, ...]
    gross: Fraction
    fees: Fraction
    carry: Fraction
    entered: int
    protected: int | None
    exited: tuple[int, ...]
    rejection: str


@dataclass(frozen=True, slots=True)
class _Request:
    plan: Plan | None
    claim: int | None
    enter: bool
    exits: tuple[Exit, ...]
    cancel: bool
    unresolved: bool
    free: Fraction | None

    @property
    def origin(self) -> int | None:
        return self.plan.origin if self.plan else self.claim


def _request(plan, claim, enter, exits, cancel, unresolved, free) -> _Request:
    if plan is not None and type(plan) is not Plan:
        raise InputError("invalid-plan")
    if claim is not None:
        integer(claim, minimum=1)
    if type(exits) is not tuple or len(exits) > 2 or any(type(e) is not Exit for e in exits):
        raise InputError("invalid-exits")
    if any(type(flag) is not bool for flag in (cancel, enter, unresolved)):
        raise InputError("invalid-instruction")
    if (claim is not None and plan is not None or cancel and enter
            or unresolved and (plan or claim or enter or exits or cancel)):
        raise InputError("conflicting-instructions")
    if free is not None and type(free) not in (int, Fraction):
        raise InputError("invalid-available-funds")
    return _Request(_snapshot(plan), claim, enter,
                    tuple(replace(e) for e in exits), cancel, unresolved,
                    None if free is None else Fraction(free))


class Book:
    """One fully funded USD cell. The caller supplies admitted invented events only.

    A claim holds the slot during decision latency. A plan sizes once, at
    activation. Enter either books that reservation or accompanies an immediate
    market plan. The execution layer remains responsible for selecting fills.
    """

    def __init__(self, profile: str, *, funded_ms: int):
        integer(funded_ms)
        self._rates = costs(profile)
        self._profile = profile
        self._funded = funded_ms
        self._state = Account(day=funded_ms // DAY_MS, peak_ms=funded_ms)
        self._cursor = Sequencer()
        self._seen: dict[EventKey, _Request] = {}
        self._origins: set[int] = set()
        self._halted = False

    @property
    def state(self) -> Account:
        return _snapshot(self._state)

    @property
    def halted(self) -> bool:
        return self._halted

    def post(self, event: Event, *, plan: Plan | None = None, claim: int | None = None,
             enter: bool = False, exits: tuple[Exit, ...] = (), cancel: bool = False,
             unresolved: bool = False, free: int | Fraction | None = None,
             covered: bool = True) -> Update | None:
        """Consume one event. Redelivery must match the funding instructions too.

        Free is a tighter total deposit ceiling before this reservation. Covered
        asserts continuous evidence or declared closures through this delivery.
        """
        if self.halted:
            raise InputError("halted")
        try:
            if covered is not True:
                raise InputError("unsupported-coverage")
            request = _request(plan, claim, enter, exits, cancel, unresolved, free)
            step = self._cursor.push(event)
            if step is None:
                if self._seen[event.key] != request:
                    raise InputError("conflicting-posting")
                return None
            update = self._apply(step, request)
            self._seen[step.event.key] = request
            if request.origin is not None:
                self._origins.add(request.origin)
            self._state = update.state
            return _snapshot(update)
        except InputError:
            self._halted = True
            raise

    def _apply(self, step: Step, request: _Request) -> Update:
        before = self._state
        event = step.event
        lo, hi = event.receipt_bounds
        if lo < self._funded or lo // DAY_MS != hi // DAY_MS:
            raise InputError("unsupported-funding-clock")
        if before.equity is None:
            raise InputError("unresolved-settlement")
        quote = event if isinstance(event, Quote) and event.tradeable else None
        if request.unresolved and type(event) is not Clock:
            raise InputError("invalid-terminal-marker")
        if not quote and (request.enter or request.exits or request.plan):
            raise InputError("missing-executable-quote")

        # Expiry precedes an equal-time quote. Releasing capacity cannot
        # license a different origin on the same delivery.
        state = before
        if request.cancel:
            if not state.occupied or state.held or request.exits:
                raise InputError("invalid-cancellation")
            state = replace(state, waiting=None, commitment=None)
        state, boundaries = advance(state, lo // DAY_MS, self._rates)
        entered, protected, exited, rejection = 0, None, (), ""
        if request.unresolved:
            if not state.held:
                raise InputError("missing-liability")
            state = incident(replace(state, equity=None), "unresolved-settlement")
        else:
            standing = bool(state.reserved)
            if standing and quote and not request.enter:
                resting = state.commitment.plan
                pay = quote.ask if resting.sign == 1 else quote.bid
                if (pay - resting.entry) * resting.sign <= 0:
                    raise InputError("missing-committed-fill")
            if request.origin is not None:
                state, rejection = self._admit(before, state, request, quote)
            if request.enter and (standing or not rejection):
                state = fill(state, self._rates, quote, not standing, request.free)
                entered, protected = state.held, state.stop
            if quote:
                if state.held:
                    state, exited = settle(state, self._rates, quote, request.exits)
                elif request.exits:
                    raise InputError("exit-without-position")
                else:
                    state = mark(state, hi, state.cash)
        return Update(step, state, boundaries, state.gross - before.gross,
                      state.fees - before.fees, state.carry - before.carry,
                      entered, protected, exited, rejection)

    def _admit(self, before: Account, state: Account, request: _Request,
               quote: Quote | None) -> tuple[Account, str]:
        activating = request.plan is not None and state.waiting == request.origin
        if not activating and request.origin in self._origins:
            return state, "consumed"
        if before.occupied and not activating:
            return state, "busy"
        if activating:
            state = replace(state, waiting=None)
        if state.incidents:
            return state, "incident"
        if state.paused:
            return state, "paused"
        if request.claim is not None:
            return replace(state, waiting=request.claim), ""
        return reserve(state, self._profile, quote, request.plan, request.enter, request.free)
