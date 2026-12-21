"""P23-S11 first six synthetic cells. One input, independent accounts, exact days."""

from dataclasses import dataclass
from fractions import Fraction

from .balances import Account, CAPITAL, DAY_MS, ZERO
from .controls import Observation
from .events import Event, InputError, Quote
from .fingerprints import input_digest
from .funding import _snapshot
from .jea_a import Direct, Panel, Receipt
from .reconciliation import Comparison, compare
from .sequence import MAX_EVENTS
from .sizing import costs


CELLS = tuple((p, c) for p in ("CASH", "C00", "JEA-A") for c in ("base", "adverse"))


@dataclass(frozen=True, slots=True)
class Day:
    day: int
    equity: Fraction
    change: Fraction


@dataclass(frozen=True, slots=True)
class Cell:
    policy: str
    profile: str
    panel: Panel
    source_digest: str
    rows: tuple[Receipt | Observation | None, ...]
    state: Account
    days: tuple[Day, ...]
    control: Comparison | None


def _check(condition):
    if not condition:
        raise InputError("unreconciled-pilot")


def _days(panel, profile, rows, final):
    """Rebuild each pre-debit mark and all cash from common execution receipts."""
    rates = costs(profile)
    day = panel.funded_ms // DAY_MS
    last = (panel.partition.end_ms - 1) // DAY_MS
    result = []
    previous = equity = CAPITAL
    gross = fees = carry = lots = ZERO
    direction = entry = 0
    for row in rows:
        if not row:
            continue
        update = row.update
        if not row.funded:
            _check(not update.state.occupied and update.state.equity == CAPITAL
                   and update.gross == update.fees == update.carry == 0)
            continue
        for b in update.boundaries:
            if b.day <= day:
                continue
            _check(b.day == day + 1 and b.reference == equity and b.held == lots * 100)
            result.append(Day(day, equity, equity - previous))
            previous = equity
            multiplier = (1, 1, 3, 1, 1, 0, 0)[(day + 3) % 7]
            charge = lots * (rates.long if direction == 1 else rates.short) * multiplier
            carry += charge
            equity -= charge
            _check(b.carry == charge and b.equity == equity)
            day += 1
        q = update.step.event
        for f in row.execution.fills if row.execution else ():
            _check(type(q) is Quote and q.tradeable and f.steps > 0)
            volume = Fraction(f.steps, 100)
            fees += volume * rates.commission / 2
            if f.kind == "entry":
                _check(not lots)
                entry, lots = f.price, volume
                direction = 1 if update.protected < entry else -1
            else:
                _check(f.kind in ("stop", "target", "clock") and lots == volume)
                gross += lots * direction * (f.price - entry)
                lots = ZERO
        cash = CAPITAL + gross - fees - carry
        if type(q) is Quote and q.tradeable:
            executable = q.bid if direction == 1 else q.ask
            equity = cash + lots * (direction * (executable - entry) - rates.slip
                                    - rates.commission / 2)
        s = update.state
        _check((s.day, s.gross, s.fees, s.carry, s.cash, s.held, s.equity)
               == (day, gross, fees, carry, cash, lots * 100, equity))
    if day == last:
        result.append(Day(day, equity, equity - previous))
    _check([d.day for d in result] == list(range(panel.funded_ms // DAY_MS, last + 1))
           and not lots and not final.occupied and not final.incidents
           and CAPITAL + sum(d.change for d in result) == final.cash == final.equity)
    return tuple(result)


def run_cell(panel: Panel, tape: tuple[Event, ...], policy: str, profile: str) -> Cell:
    if (type(panel) is not Panel or type(tape) is not tuple or not 1 <= len(tape) <= MAX_EVENTS
            or (policy, profile) not in CELLS):
        raise InputError("invalid-pilot")
    panel = _snapshot(panel)
    source = input_digest(tape)
    control = None
    if policy == "JEA-A":
        cell = Direct(panel, profile)
        rows = tuple(cell.push(event) for event in tape)
        final = cell.finish()
    else:
        control = compare(panel.control(policy, profile), tape)
        rows, final = control.rows, control.state
        _check(control.source_digest == source)
    days = _days(panel, profile, rows, final)
    if control:
        _check(tuple((d.day, d.equity) for d in days) == control.daily_equity)
    return Cell(policy, profile, panel, source, rows, final, days, control)


def comparison(panel: Panel, tape: tuple[Event, ...], *, reverse: bool = False) -> tuple[Cell, ...]:
    """Return the fixed registry order even when execution order is reversed."""
    order = reversed(CELLS) if reverse else CELLS
    runs = {key: run_cell(panel, tape, *key) for key in order}
    cells = tuple(runs[k] for k in CELLS)
    _check(len({r.source_digest for r in cells}) == 1)
    return cells


def difference(left: Cell, right: Cell) -> tuple[Fraction, ...]:
    """Daily left minus right in fixed-capital bps. Here USD 1 equals 1 bp."""
    _check(left.source_digest == right.source_digest and left.panel == right.panel
           and left.profile == right.profile
           and tuple(d.day for d in left.days) == tuple(d.day for d in right.days))
    return tuple(a.change - b.change for a, b in zip(left.days, right.days, strict=True))
