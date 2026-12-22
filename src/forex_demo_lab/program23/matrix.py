"""S29. Reconcile the combined and original CL and JEA budgets on two invented reports."""

from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations

from . import study
from .events import InputError
from .evidence import digest
from .outcomes import Outcome
from .panel import CANDIDATES, CORE, PROFILES, REFERENCES


CL = ("CL-A", "CL-B", "CL-C")
JEA = ("JEA-A", "JEA-B", "JEA-C", "JEA-D")


@dataclass(frozen=True, slots=True)
class Cell:
    partition: str
    profile: str
    policy: str
    days: tuple[int, ...]
    input_digest: str
    ledger_digest: str | None
    status: str
    reason: str
    trades: int | None
    net: Fraction | None
    vetoes: tuple[tuple[str, int], ...]


@dataclass(frozen=True, slots=True)
class Pair:
    partition: str
    profile: str
    left: str
    right: str
    group: str
    status: str
    net: Fraction | None
    mean: Fraction | None


@dataclass(frozen=True, slots=True)
class Design:
    core: tuple[str, ...]
    extensions: tuple[str, ...]
    cells: tuple[Cell, ...]
    pairs: tuple[Pair, ...]


@dataclass(frozen=True, slots=True)
class Inventory:
    combined: Design
    cl: Design
    jea: Design


def _require(ok, reason):
    if not ok:
        raise InputError(reason)


def _verify_cell(cell, profile, calendar):
    o = cell.outcome
    if cell.policy in study.WITHHELD:
        _require(cell == study.Cell(cell.policy, "withheld", "S26", None, None),
                 "changed-withholding")
        return
    _require(type(o) is Outcome and (cell.status, cell.reason) == (o.status, o.reason),
             "matrix-cell-status")
    if not o.valid:
        _require(cell.ledger_digest is None and o == Outcome(o.status, o.reason)
                 and (o.status == "invalid" and o.reason
                      or (o.status, o.reason) == ("unavailable", "missing-adapter")),
                 "matrix-invalid-amount")
        return
    stamp = cell.ledger_digest
    _require(type(stamp) is str and len(stamp) == 64 and all(c in "0123456789abcdef" for c in stamp),
             "matrix-cell-digest")
    _require((o.policy, o.partition, o.profile) == (cell.policy, calendar.partition, profile)
             and o.days == calendar.days and len(o.daily) == len(calendar.days)
             and all(type(v) is Fraction for v in o.daily) and sum(o.daily) == o.net
             and o.liabilities == 0 and type(o.trades) is int and o.trades >= 0
             and (o.trades > 0) == (o.status == "complete-with-trades"), "matrix-cell-alignment")
    if cell.policy == "CASH":
        _require(o.trades == 0 and o.setups == 0 and all(v == 0 for v in o.daily), "matrix-cash")


def _verify_pair(pair, a, b, days):
    group = "other"
    if a.policy in CANDIDATES:
        group = ("candidate" if b.policy in CANDIDATES else
                 "incumbent" if b.policy in REFERENCES else
                 "conditional" if b.policy in study.WITHHELD else "matched")
    _require(type(pair) is study.Pair and pair.group == group
             and (pair.left, pair.right) == (a.policy, b.policy),
             "matrix-pair-key")
    if not (a.valid and b.valid):
        reason = next(k for k in ("withheld", "invalid", "unavailable") if k in (a.status, b.status))
        _require(pair.status == reason and pair.contrast is None, "matrix-missing-contrast")
        return
    c = pair.contrast
    left, right = a.outcome, b.outcome
    _require(pair.status == "complete" and c is not None
             and (c.left, c.right, c.days) == (a.policy, b.policy, days)
             and (c.left_net, c.right_net) == (left.net, right.net)
             and c.daily == tuple(x - y for x, y in zip(left.daily, right.daily, strict=True))
             and type(c.mean) is Fraction and c.net == left.net - right.net == c.mean * len(days), "matrix-difference")


def _verify(report, partition):
    _require(type(report) is study.Report and type(report.calendar) is study.Calendar
             and report.calendar.partition == partition
             and (report.version, report.rules, report.prerequisite)
             == (study.VERSION, study.RULES, study.S27), "matrix-report")
    calendar = report.calendar
    _require(type(report.panels) is tuple and all(type(p) is study.Panel for p in report.panels)
             and tuple(p.profile for p in report.panels) == PROFILES, "matrix-costs")
    bound = []
    for panel in report.panels:
        _require(type(panel.cells) is tuple and all(type(c) is study.Cell for c in panel.cells)
                 and tuple(c.policy for c in panel.cells) == study.ALL, "matrix-registry")
        for cell in panel.cells:
            _verify_cell(cell, panel.profile, calendar)
            bound.append(((cell.policy, panel.profile), cell.status, cell.reason, cell.ledger_digest))
        _require(len(panel.pairs) == 1326, "matrix-pair-count")
        for pair, (a, b) in zip(panel.pairs, combinations(panel.cells, 2), strict=True):
            _verify_pair(pair, a, b, calendar.days)
    expected = digest((study.VERSION, study.RULES, study.S27, calendar, tuple(bound), study.QUESTIONS))
    _require(expected == report.input_digest, "matrix-input-digest")


def _project(reports, candidates, core, extensions):
    # These are views of existing accounts. No refunding, new runs or repeated tests.
    comparisons = [("internal", a, b) for a, b in combinations(candidates, 2)]
    comparisons.extend(("control", a, b) for a in candidates for b in REFERENCES)
    comparisons.extend(("extension", a, b) for a in candidates for b in extensions)
    cells, pairs = [], []
    for report in reports:
        partition = report.calendar.partition
        for panel in report.panels:
            index = {c.policy: c for c in panel.cells}
            for p in core + extensions:
                cell = index[p]
                o = cell.outcome if cell.valid else None
                cells.append(Cell(partition, panel.profile, p, report.calendar.days,
                                  report.input_digest, cell.ledger_digest, cell.status, cell.reason,
                                  o.trades if o else None, o.net if o else None,
                                  o.vetoes if o else ()))
            source = {(r.left, r.right): r for r in panel.pairs}
            for group, a, b in comparisons:
                # The JEA extension lists JeaFx first, opposite to S28's CL-first order.
                row = source.get((a, b)) or source[b, a]
                sign = 1 if row.left == a else -1
                c = row.contrast
                pairs.append(Pair(partition, panel.profile, a, b, group, row.status,
                                  sign * c.net if c else None, sign * c.mean if c else None))
    return Design(core, extensions, tuple(cells), tuple(pairs))


def inventory(development: study.Report, validation: study.Report) -> Inventory:
    """Check the two S28 grids and project all scheduled cells and requested pairs."""
    _verify(development, "development")
    _verify(validation, "validation")
    a, b = development.calendar, validation.calendar
    _require(max(a.days + a.closures) < min(b.days + b.closures), "matrix-overlap")
    reports = development, validation
    return Inventory(
        _project(reports, CANDIDATES, CORE, study.WITHHELD),
        _project(reports, CL, CL + REFERENCES, study.WITHHELD),
        _project(reports, JEA, JEA + REFERENCES, CL + study.WITHHELD),
    )
