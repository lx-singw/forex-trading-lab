"""S28. Exact reconciliation of invented USD ledgers on a fixed UTC calendar."""

from dataclasses import dataclass
from datetime import date, timedelta
from fractions import Fraction as F

from .balances import CAPITAL, DAY_MS, ZERO
from .events import InputError, integer
from .panel import CORE, PROFILES
from .sizing import costs


@dataclass(frozen=True, slots=True)
class Mark:
    day: int
    equity: F


@dataclass(frozen=True, slots=True)
class Valuation:
    at_ms: int
    floating: F  # executable remaining value relative to entry, including unpaid costs


@dataclass(frozen=True, slots=True)
class Exit:
    at_ms: int
    steps: int
    gross: F  # spread and slip already included
    kind: str = "close"
    quote_id: int | None = None
    price: int | None = None


@dataclass(frozen=True, slots=True)
class Parent:
    origin: str
    campaign: str
    side: str
    entry_ms: int
    steps: int
    exits: tuple[Exit, ...]
    valuations: tuple[Valuation, ...]
    gross_r: F
    planned_risk: F
    margin: F
    spread: F
    slip: F
    session: str = "other"
    spread_band: str = "normal"
    volatility: str = "normal"
    label: str = "closed"
    signal_ms: int | None = None
    activate_ms: int | None = None
    entry: int | None = None


@dataclass(frozen=True, slots=True)
class Opportunity:
    origin: str
    campaign: str
    day: int
    signal: bool
    attempt: bool
    activation: bool
    fill: bool
    reason: str
    net: F | None
    steps: int = 0
    signal_ms: int | None = None
    activate_ms: int | None = None
    entry_ms: int | None = None
    exit_ms: int | None = None
    entry: int | None = None
    exit: int | None = None
    side: str | None = None
    partial_exits: tuple[tuple[int, int, int | None], ...] = ()
    resolved_ms: int | None = None


@dataclass(frozen=True, slots=True)
class Ledger:
    policy: str
    partition: str
    profile: str
    marks: tuple[Mark, ...]
    parents: tuple[Parent, ...] = ()
    skips: tuple[Opportunity, ...] = ()
    holidays: tuple[int, ...] = ()
    outage_days: tuple[int, ...] = ()
    liabilities: int = 0


@dataclass(frozen=True, slots=True)
class Outcome:
    status: str
    reason: str
    policy: str | None = None
    partition: str | None = None
    profile: str | None = None
    days: tuple[int, ...] = ()
    daily: tuple[F, ...] = ()  # additive USD, numerically equal to basis points at this funding
    start_ms: int | None = None
    end_ms: int | None = None
    active_days: tuple[int, ...] = ()
    holidays: tuple[int, ...] = ()
    opportunities: tuple[Opportunity, ...] = ()
    holds: tuple[tuple[int, int, str], ...] = ()
    stops: tuple[tuple[int, int], ...] = ()
    underwater: tuple[tuple[int, int], ...] = ()
    worst_interval: tuple[int, int] | None = None
    max_drawdown: F | None = None
    longest_drawdown_ms: int | None = None
    unrecovered: bool | None = None
    pauses: int | None = None
    worst_day: F | None = None
    worst_week: F | None = None
    worst_year: F | None = None
    max_stop_overshoot: F | None = None
    losing_streak: int | None = None
    gross: F | None = None
    fees: F | None = None
    carry: F | None = None
    spread: F | None = None
    slip: F | None = None
    net: F | None = None
    net_return: F | None = None
    max_margin: F | None = None
    turnover_lots: F | None = None
    held_ms: int | None = None
    setups: int | None = None
    signals: int | None = None
    attempts: int | None = None
    activations: int | None = None
    exits: int | None = None
    liabilities: int | None = None
    vetoes: tuple[tuple[str, int], ...] = ()
    trades: int | None = None
    wins: int | None = None
    scratches: int | None = None
    losses: int | None = None
    win_rate: F | None = None
    profit_factor: F | None = None
    per_trade: F | None = None
    per_origin: F | None = None
    without_best_trade: F | None = None
    without_best_day: F | None = None
    without_best_quarter: F | None = None
    risks: tuple[tuple[str, F, F, F, F], ...] = ()
    year_counts: tuple[tuple[int, int], ...] = ()
    origins: tuple[tuple[str, F], ...] = ()
    annual: tuple[tuple[str, F], ...] = ()
    quarterly: tuple[tuple[str, F], ...] = ()
    weekdays: tuple[tuple[str, F], ...] = ()
    hours: tuple[tuple[str, F], ...] = ()
    sessions: tuple[tuple[str, F], ...] = ()
    sides: tuple[tuple[str, F], ...] = ()
    spreads: tuple[tuple[str, F], ...] = ()
    volatility: tuple[tuple[str, F], ...] = ()

    @property
    def valid(self):
        return self.status in ("complete-with-trades", "complete-without-trades")


def _require(condition, reason="invalid-ledger"):
    if not condition:
        raise InputError(reason)


def _date(day):
    integer(day, minimum=0)
    _require(day <= (date.max - date(1970, 1, 1)).days, "invalid-date")
    return date(1970, 1, 1) + timedelta(days=day)


def _calendar(days):
    _require(type(days) is tuple and days, "empty-calendar")
    for i, day in enumerate(days):
        _date(day)
        _require(not i or days[i - 1] < day, "unordered-calendar")


def _id(name):
    _require(type(name) is str and 1 <= len(name) <= 32 and "a" <= name[0] <= "z"
             and all(c in "abcdefghijklmnopqrstuvwxyz0123456789-" for c in name),
             "invalid-reference")


def _amount(amount, *, minimum=None):
    _require(type(amount) in (F, int) and (minimum is None or amount >= minimum), "invalid-cash")
    return F(amount)


def example(policy, partition, profile, days, changes, *, cohort=None):
    """Fabricate one parent per nonzero contribution. Flat dates are explicit idle marks."""
    _calendar(days)
    _require(type(changes) is tuple and len(days) == len(changes))
    _require(type(policy) is str and policy in CORE and type(partition) is str
             and partition in ("development", "validation"))
    prefix = cohort if cohort is not None else policy.lower().replace("+", "-plus-")
    _id(prefix)
    _require(len(prefix) <= 20)
    rates = costs(profile)
    equity = CAPITAL
    parents, marks = [], []
    for i, (day, change) in enumerate(zip(days, changes, strict=True), 1):
        delta = _amount(change)
        if delta:
            _require(policy != "CASH", "cash-drift")
            entry = day * DAY_MS + 3600000
            lots = F(2, 100)
            fees = rates.commission * lots
            spread, slip = lots * 10, lots * 2 * rates.slip
            parents.append(Parent(
                f"{prefix}-o{i}", f"{prefix}-c{i}", "buy", entry, 2,
                (Exit(entry + 3600000, 2, delta + fees),),
                (Valuation(entry, -spread - slip - fees / 2),),
                F(2), F(2) + fees + lots * rates.slip, F(220), spread, slip,
                signal_ms=entry - 3000, activate_ms=entry - 1,
            ))
        equity += delta
        marks.append(Mark(day, equity))
    return Ledger(policy, partition, profile, tuple(marks), tuple(parents))


def _skip(row, days, holidays):
    _require(type(row) is Opportunity and type(row.day) is int and row.day in days
             and row.day not in holidays, "invalid-opportunity")
    _id(row.origin)
    _id(row.campaign)
    _require(type(row.reason) is str and row.reason in (
        "miss", "expiry", "busy", "paused", "spread", "margin", "size", "timing",
        "ineligible", "no-signal", "cancelled", "peer-negative", "peer-late", "unknown",
    ), "invalid-reason")
    _require(all(type(b) is bool for b in (row.signal, row.attempt, row.activation))
             and row.signal >= row.attempt >= row.activation and row.fill is False
             and type(row.steps) is int and row.steps == 0
             and all(v is None for v in (row.entry_ms, row.exit_ms, row.entry, row.exit))
             and (row.reason != "miss" or row.activation)
             and (row.side is None or type(row.side) is str and row.side in ("buy", "sell"))
             and type(row.partial_exits) is tuple and not row.partial_exits, "invalid-stage")
    _require(row.net is None if row.reason == "unknown" else _amount(row.net) == 0,
             "invalid-skip-payoff")
    prior = row.day * DAY_MS
    for stamp, present in ((row.signal_ms, row.signal), (row.activate_ms, row.activation),
                           (row.resolved_ms, True)):
        if stamp is not None:
            integer(stamp)
            _require(present and stamp >= prior and stamp // DAY_MS in days
                     and stamp // DAY_MS not in holidays, "invalid-chronology")
            prior = stamp


def _parent(p, days, holidays, available):
    """Validate the closed parent, including residual marks and every exit."""
    _require(type(p) is Parent)
    _id(p.origin)
    _id(p.campaign)
    integer(p.entry_ms)
    integer(p.steps, minimum=1)
    _require(p.steps <= 100 and p.entry_ms >= available, "overlap-or-order")
    _require(type(p.exits) is tuple and p.exits and type(p.valuations) is tuple, "open-parent")
    for value, allowed in ((p.side, ("buy", "sell")), (p.label, ("closed", "scratch")),
                           (p.session, ("London", "NY", "Asia", "other")),
                           (p.spread_band, ("tight", "normal", "wide")),
                           (p.volatility, ("low", "normal", "high"))):
        _require(type(value) is str and value in allowed, "invalid-group")
    for amount in (p.margin, p.spread, p.slip):
        _amount(amount, minimum=0)
    _require(_amount(p.gross_r) > 0 and _amount(p.planned_risk) > 0, "invalid-risk")
    if p.entry is not None:
        integer(p.entry, minimum=1)
    prior = 0
    for stamp in (p.signal_ms, p.activate_ms, p.entry_ms):
        if stamp is not None:
            integer(stamp)
            _require(stamp >= prior and stamp // DAY_MS in days and stamp // DAY_MS not in holidays,
                     "invalid-chronology")
            prior = stamp
    steps = 0
    for i, e in enumerate(p.exits):
        _require(type(e) is Exit)
        integer(e.at_ms)
        integer(e.steps, minimum=1)
        _amount(e.gross)
        _require(e.at_ms >= prior and e.at_ms // DAY_MS in days, "invalid-exit-date")
        _require(type(e.kind) is str and e.kind in ("close", "stop", "first", "target", "clock"))
        if e.quote_id is not None or e.kind == "stop":
            integer(e.quote_id, minimum=1)
        _require(e.kind != "stop" or i == len(p.exits) - 1, "partial-stop")
        if e.price is not None:
            integer(e.price, minimum=1)
            direction = 1 if p.side == "buy" else -1
            _require(p.entry is not None and (e.price - p.entry) * direction * e.steps == e.gross * 100,
                     "inconsistent-exit")
        steps += e.steps
        prior = e.at_ms
    _require(steps == p.steps, "open-parent")
    last = p.exits[-1].at_ms
    prior = p.entry_ms - 1
    for v in p.valuations:
        _require(type(v) is Valuation)
        integer(v.at_ms)
        _amount(v.floating)
        _require(prior < v.at_ms < last and v.at_ms // DAY_MS in days, "invalid-valuation")
        prior = v.at_ms
    observed = {v.at_ms for v in p.valuations}
    _require({p.entry_ms, *(e.at_ms for e in p.exits)} - {last} <= observed,
             "missing-open-mark")
    # No silent carry-forward across a missing open session. Scheduled closures
    # between supported dates may still have a midnight financing liability.
    _require({d for d in range(p.entry_ms // DAY_MS, last // DAY_MS) if d in days}
             <= {t // DAY_MS for t in observed}, "missing-open-day")


def _post(p, rates, cash, events):
    """Reconstruct cash, opening and partial marks, and pre-quote UTC financing."""
    last = p.exits[-1].at_ms
    steps = p.steps
    cash -= rates.commission * steps / 200
    carry = floating = ZERO
    prior = p.entry_ms // DAY_MS
    exits = {}
    for e in p.exits:
        exits.setdefault(e.at_ms, []).append(e)
    values = {v.at_ms: v.floating for v in p.valuations}
    rate = rates.long if p.side == "buy" else rates.short
    for stamp in (*values, last):
        day = stamp // DAY_MS
        for elapsed in range(prior, day):
            weight = (1, 1, 3, 1, 1, 0, 0)[_date(elapsed).weekday()]
            debit = steps * rate * weight / 100
            cash -= debit
            carry += debit
            _require(cash + floating >= F(p.margin) * steps / p.steps, "margin-deficit")
            events.append(((elapsed + 1) * DAY_MS, cash + floating, False))
        for leg in exits.get(stamp, ()):
            cash += leg.gross - rates.commission * leg.steps / 200
            steps -= leg.steps
        floating = values.get(stamp, ZERO)
        if steps:
            _require(cash + floating >= F(p.margin) * steps / p.steps, "margin-deficit")
        events.append((stamp, cash + floating, stamp == p.entry_ms))
        prior = day
    return cash, carry


def _daily(marks, events):
    previous = equity = CAPITAL
    cursor = 0
    daily = []
    for mark in marks:
        while cursor < len(events) and events[cursor][0] < (mark.day + 1) * DAY_MS:
            equity = events[cursor][1]
            cursor += 1
        _require(_amount(mark.equity) == equity, "unreconciled-mark")
        daily.append(equity - previous)
        previous = equity
    _require(cursor == len(events))
    return tuple(daily)


def _drawdowns(events, start, end):
    equity = peak = reference = CAPITAL
    peak_ms = start
    day = None
    paused = False
    depth = ZERO
    longest = pauses = 0
    lower = worst = None
    intervals = []
    for stamp, value, entry in events:
        _require(value > 0, "nonpositive-equity")
        if day != stamp // DAY_MS:
            reference, day, paused = equity, stamp // DAY_MS, False
            if equity == peak:
                peak_ms = day * DAY_MS
        _require(not (entry and paused), "entry-after-pause")
        if not paused and value * 100 <= reference * 99:
            pauses += 1
            paused = True
        if value < peak:
            if lower is None:
                lower = stamp
            loss = 1 - value / peak
            if loss > depth:
                depth, worst = loss, len(intervals)
        else:
            if lower is not None:
                intervals.append((lower, stamp))
                longest = max(longest, stamp - peak_ms)
                lower = None
            peak, peak_ms = value, stamp
        equity = value
    if lower is not None:
        intervals.append((lower, end))
        longest = max(longest, end - peak_ms)
    return dict(underwater=tuple(intervals), worst_interval=intervals[worst] if worst is not None else None,
                max_drawdown=depth, longest_drawdown_ms=longest, unrecovered=lower is not None,
                pauses=pauses)


def _group(pairs):
    buckets = {}
    for key, value in pairs:
        buckets[key] = buckets.get(key, ZERO) + value
    return tuple(sorted(buckets.items()))


def _calendar_stats(days, daily):
    periods = tuple((_date(d), x) for d, x in zip(days, daily, strict=True))
    annual = _group((str(d.year), x) for d, x in periods)
    quarters = _group((f"{d.year}-Q{1 + (d.month - 1) // 3}", x) for d, x in periods)
    weeks = _group((d.isocalendar()[:2], x) for d, x in periods)
    weekdays = _group((str(d.weekday()), x) for d, x in periods)
    net = sum(daily, ZERO)
    return dict(annual=annual, quarterly=quarters, weekdays=weekdays,
                worst_day=min(daily), worst_week=min(v for _, v in weeks),
                worst_year=min(v for _, v in annual), without_best_day=net - max(daily),
                without_best_quarter=net - max(v for _, v in quarters))


def _summarize(ledger, days):
    _require(type(ledger) is Ledger and type(ledger.policy) is str and ledger.policy in CORE
             and type(ledger.partition) is str and ledger.partition in ("development", "validation")
             and type(ledger.profile) is str and ledger.profile in PROFILES, "invalid-cell")
    _require(all(type(t) is tuple for t in (ledger.marks, ledger.parents, ledger.skips,
                                           ledger.holidays, ledger.outage_days)))
    _require(all(type(m) is Mark and type(m.day) is int for m in ledger.marks)
             and tuple(m.day for m in ledger.marks) == days, "different-calendar")
    integer(ledger.liabilities, minimum=0)
    _require(not ledger.liabilities, "open-liability")
    _require(not ledger.outage_days, "unobserved-prices")
    if ledger.holidays:
        _calendar(ledger.holidays)
        _require(set(ledger.holidays) <= set(days), "unknown-holiday")
    _require(ledger.policy != "CASH" or not (ledger.parents or ledger.skips), "cash-activity")

    rates = costs(ledger.profile)
    start, end = days[0] * DAY_MS, (days[-1] + 1) * DAY_MS
    eligible = set(days)
    events, holds, stops, risks, closed = [], [], [], [], []
    years = {_date(d).year: 0 for d in days}
    active = set()
    reasons = {}
    opportunities = list(ledger.skips)
    for skip in ledger.skips:
        _skip(skip, eligible, ledger.holidays)
        _require(ledger.policy != "ICT-H" or skip.reason != "unknown", "missing-peer-evidence")
        reasons[skip.reason] = reasons.get(skip.reason, 0) + 1
    previous = start
    cash = CAPITAL
    gross = fees = carry = ZERO
    streak = longest = 0
    overshoots = []
    for p in ledger.parents:
        _parent(p, eligible, ledger.holidays, previous)
        opening = cash
        cash, charge = _post(p, rates, cash, events)
        result = cash - opening
        gross += sum(e.gross for e in p.exits)
        fees += p.steps * rates.commission / 100
        carry += charge
        streak = streak + 1 if result < 0 else 0
        longest = max(longest, streak)
        last = p.exits[-1]
        previous = last.at_ms
        completed = previous // DAY_MS
        years[_date(completed).year] += 1
        active.update(d for d in range(p.entry_ms // DAY_MS, completed + 1) if d in eligible)
        if previous > p.entry_ms:
            holds.append((p.entry_ms, previous, p.side))
        if last.kind == "stop":
            stops.append((last.quote_id, completed))
            overshoots.append(max(ZERO, -result - p.planned_risk))
        closed.append((p, result))
        risks.append((p.origin, p.gross_r, p.planned_risk, result / p.gross_r, result / p.planned_risk))
        day = (p.signal_ms if p.signal_ms is not None else p.entry_ms) // DAY_MS
        opportunities.append(Opportunity(p.origin, p.campaign, day, True, True, True, True,
                                         last.kind, result, p.steps, p.signal_ms, p.activate_ms,
                                         p.entry_ms, previous, p.entry, last.price, p.side,
                                         tuple((e.at_ms, e.steps, e.price) for e in p.exits[:-1])))
    _require(len({o.origin for o in opportunities}) == len(opportunities), "duplicate-origin")
    _require(len({q for q, _ in stops}) == len(stops), "duplicate-stop")
    daily = _daily(ledger.marks, events)
    net = cash - CAPITAL
    _require(net == sum(daily, ZERO) == gross - fees - carry, "unreconciled-settlement")
    values = [v for _, v in closed]
    trades = len(values)
    gains = sum((v for v in values if v > 0), ZERO)
    losses = sum((v for v in values if v < 0), ZERO)
    wins = sum(v > 0 for v in values)
    setups = len(opportunities)
    opportunities.sort(key=lambda o: (o.day, o.origin))
    return Outcome(
        "complete-with-trades" if trades else "complete-without-trades", "",
        ledger.policy, ledger.partition, ledger.profile, days, daily, start, end,
        active_days=tuple(sorted(active)), holidays=ledger.holidays, opportunities=tuple(opportunities),
        holds=tuple(holds), stops=tuple(stops), max_stop_overshoot=max(overshoots, default=None),
        losing_streak=longest, gross=gross, fees=fees, carry=carry, net=net, net_return=net / CAPITAL,
        spread=sum((p.spread for p in ledger.parents), ZERO), slip=sum((p.slip for p in ledger.parents), ZERO),
        max_margin=max((p.margin for p in ledger.parents), default=ZERO),
        turnover_lots=F(2 * sum(p.steps for p in ledger.parents), 100),
        held_ms=sum(b - a for a, b, _ in holds), setups=setups,
        signals=sum(o.signal for o in opportunities), attempts=sum(o.attempt for o in opportunities),
        activations=sum(o.activation for o in opportunities), exits=sum(len(p.exits) for p in ledger.parents),
        liabilities=0, vetoes=tuple(sorted(reasons.items())), trades=trades, wins=wins,
        scratches=values.count(ZERO), losses=sum(v < 0 for v in values),
        win_rate=F(wins, trades) if trades else None, profit_factor=gains / -losses if losses else None,
        per_trade=net / trades if trades else None,
        per_origin=net / setups if setups and "unknown" not in reasons else None,
        without_best_trade=net - max([ZERO, *values]), risks=tuple(risks),
        year_counts=tuple(sorted(years.items())), origins=tuple((p.origin, v) for p, v in closed),
        hours=_group((f"{p.entry_ms // 3600000 % 24:02}", v) for p, v in closed),
        sessions=_group((p.session, v) for p, v in closed), sides=_group((p.side, v) for p, v in closed),
        spreads=_group((p.spread_band, v) for p, v in closed),
        volatility=_group((p.volatility, v) for p, v in closed),
        **_calendar_stats(days, daily), **_drawdowns(events, start, end),
    )


def summarize(ledger, days):
    """Return no quantitative result for an absent adapter or invalid account."""
    _calendar(days)
    if ledger is None:
        return Outcome("unavailable", "missing-adapter")
    try:
        return _summarize(ledger, days)
    except InputError as exc:
        return Outcome("invalid", exc.code)


def _changes(ledger):
    rates = costs(ledger.profile)
    events = {}
    for r in (*ledger.skips, *ledger.parents):
        if r.signal_ms is not None:
            events[r.signal_ms, "signal", r.origin] = True
        if r.activate_ms is not None:
            events[r.activate_ms, "activation", r.origin] = True
    for r in ledger.skips:
        # A skip outcome has its own clock. Avoid backdating an expiry to a shared signal.
        at, event = r.resolved_ms, "skip"
        if at is None:
            last = max(r.day * DAY_MS, r.signal_ms or 0, r.activate_ms or 0)
            at, event = (last // DAY_MS + 1) * DAY_MS - 1, "skip-summary"
        events[at, event, r.origin] = r.reason, r.signal, r.attempt, r.activation, r.side
    for p in ledger.parents:
        events[p.entry_ms, "entry", p.origin] = p.side, p.entry, p.steps
        events[p.entry_ms, "commission", p.origin] = rates.commission * p.steps / 200
        for v in p.valuations:
            events[v.at_ms, "valuation", p.origin] = v.floating
        for i, e in enumerate(p.exits):
            events[e.at_ms, "exit", p.origin, i] = e
    return events


def first_divergence(base, adverse):
    """Compare recorded events only. Both ledgers must cover the identical calendar."""
    _require(type(base) is Ledger and type(adverse) is Ledger and type(base.marks) is tuple
             and all(type(r) is Mark for r in base.marks), "invalid-pair")
    days = tuple(m.day for m in base.marks)
    _require(summarize(base, days).valid and summarize(adverse, days).valid
             and (base.profile, adverse.profile) == PROFILES and base.policy == adverse.policy
             and base.partition == adverse.partition, "invalid-pair")
    left, right = _changes(base), _changes(adverse)
    order = ("signal", "activation", "entry", "commission", "exit", "valuation", "skip", "skip-summary")
    for key in sorted(left.keys() | right.keys(), key=lambda k: (k[0], order.index(k[1]), k[2:])):
        if left.get(key) != right.get(key):
            return key[:2]
    return None
