"""P23-S28. Fixed comparisons on already invented, reconciled accounts only."""

from dataclasses import dataclass
from datetime import date, timedelta
from fractions import Fraction as F
from itertools import combinations
from statistics import median

from . import inference
from .contrasts import Contrast, compare
from .events import InputError
from .evidence import digest
from .outcomes import Ledger, Outcome, first_divergence, summarize
from .panel import CANDIDATES, CORE, PROFILES, REFERENCES


VERSION = "P23-S28/invented/v1"
RULES = "P23-G0.1"
S27 = "90ca0e1b7d0bae9551a46d5494d00fd59fac28b35902336a6240ca2ae176fadd"
WITHHELD = ("T12_D", "MR20_D", "MIX50_D", "EWPB_D124", "EW_FULL_V1", "TRL_BRK3_E1",
            "TRL_FXR_M", "TRL_BRK2_E1", "TRL_BNC_E1", "TRL_BRK3_E1_D1")
ALL = CORE + WITHHELD
FAMILIES = (
    ("JEA-A", "ICT-C"),
    ("CL-A", "CL-B", "JEA-B", "JEA-D", "TM-D", "ICT-B"),
    ("IE-A", "IE-B", "IE-C", "ICT-G"),
    ("TM-A", "TM-E"),
    ("ICT-D",),
    ("CL-C", "TM-B", "ICT-A", "ICT-F", "ICT-H"),
    ("JEA-C", "ICT-E"),
    ("TM-C",),
)
EDUCATORS = ("CL", "JEA", "IE", "TM", "ICT")
EXTRA = (
    ("JEA-B", "JEA-A"), ("IE-A", "IE-S"), ("IE-B", "IE-A"), ("IE-C", "IE-A"),
    ("TM-B", "TM-B50"), ("TM-E", "TM-E0"), ("ICT-A", "ICT-A0"), ("ICT-B", "ICT-B50-ICT"),
    ("ICT-C", "ICT-C+1h"), ("ICT-G", "ICT-G-return"), ("ICT-H", "ICT-A"),
)
QUESTIONS = tuple((p, q) for p in CANDIDATES
                  for q in ("CASH", "C00", *(b for a, b in EXTRA if a == p)))
EPOCH = date(1970, 1, 1)


def _check(ok, reason):
    if not ok:
        raise InputError(reason)


def family_id(policy):
    return next(("F" + str(i) for i, group in enumerate(FAMILIES, 1) if policy in group), None)


@dataclass(frozen=True, slots=True)
class Calendar:
    """The exogenous date list precedes every ledger. Missing marks never redefine it."""

    partition: str
    days: tuple[int, ...]
    closures: tuple[int, ...] = ()

    def __post_init__(self):
        _check(type(self.partition) is str and self.partition in ("development", "validation"),
               "invalid-partition")
        for dates in (self.days, self.closures):
            _check(type(dates) is tuple and all(type(d) is int and
                   0 <= d <= (date.max - EPOCH).days for d in dates)
                   and all(x < y for x, y in zip(dates, dates[1:])), "invalid-calendar")
        _check(self.days and not set(self.days).intersection(self.closures), "invalid-calendar")
        declared = set(self.days + self.closures)
        # Weekend gaps are scheduled closures unless actually listed as scored.
        _check(all((d + 3) % 7 >= 5 or d in declared
                   for d in range(min(declared), max(declared) + 1)), "undeclared-gap")

    @property
    def full_years(self):
        dates = self.days + self.closures
        start, end = (EPOCH + timedelta(days=i) for i in (min(dates), max(dates)))
        return tuple(y for y in range(start.year, end.year + 1)
                     if start <= date(y, 1, 1) and end >= date(y, 12, 31))


@dataclass(frozen=True, slots=True)
class Cell:
    policy: str
    status: str
    reason: str
    ledger_digest: str | None
    outcome: Outcome | None

    @property
    def valid(self):
        return self.outcome is not None and self.outcome.valid


@dataclass(frozen=True, slots=True)
class Pair:
    left: str
    right: str
    group: str
    status: str
    contrast: Contrast | None


@dataclass(frozen=True, slots=True)
class Overlap:
    planned: int
    available: int
    defined_exposures: int
    median_exposure: F | None
    defined_fills: int
    median_fills: F | None
    shared_origins: int
    shared_campaigns: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Group:
    name: str
    members: tuple[str, ...]
    available: int
    low: F | None
    median: F | None
    high: F | None
    positive: int
    drawdown_ok: int
    trade_counts_ok: int
    within: Overlap
    across: Overlap


@dataclass(frozen=True, slots=True)
class Panel:
    profile: str
    cells: tuple[Cell, ...]
    pairs: tuple[Pair, ...]
    groups: tuple[Group, ...]


@dataclass(frozen=True, slots=True)
class Question:
    id: str
    reason: str
    active_days: int | None
    nonzero_days: int | None
    decisions_agree: bool | None
    all_blocks_positive: bool | None
    by_year: tuple[tuple[str, F], ...] = ()
    by_quarter: tuple[tuple[str, F], ...] = ()


@dataclass(frozen=True, slots=True)
class Sensitivity:
    policy: str
    first_change: tuple[int, str] | None
    adverse_minus_base: F | None
    sign_changed: bool | None


@dataclass(frozen=True, slots=True)
class Screen:
    policy: str
    failures: tuple[str, ...]
    additional: str | None
    additional_failures: tuple[str, ...]
    disposition: str


@dataclass(frozen=True, slots=True)
class Report:
    version: str
    rules: str
    prerequisite: str
    calendar: Calendar
    input_digest: str
    panels: tuple[Panel, ...]
    sensitivity: tuple[Sensitivity, ...]
    questions: tuple[Question, ...]
    runs: tuple[inference.Run, ...]
    screens: tuple[Screen, ...]


def _pair(a, b):
    # combinations() always places candidates first in registry order. The
    # eleven directed contrasts below are independent of this display sign.
    kind = "other"
    if a.policy in CANDIDATES:
        if b.policy in CANDIDATES:
            kind = "candidate"
        elif b.policy in REFERENCES:
            kind = "incumbent"
        elif b.policy in WITHHELD:
            kind = "conditional"
        else:
            kind = "matched"
    status = "complete"
    if not (a.valid and b.valid):
        status = next(s for s in ("withheld", "invalid", "unavailable")
                      if s in (a.status, b.status))
    return Pair(a.policy, b.policy, kind, status,
                compare(a.outcome, b.outcome) if status == "complete" else None)


def _median(values):
    return median(values) if values else None


def _overlap(pairs):
    valid = [p.contrast for p in pairs if p.contrast]
    times = [p.exposure.overlap for p in valid if p.exposure.overlap is not None]
    fills = [p.opportunities.fills.overlap for p in valid
             if p.opportunities.fills.overlap is not None]
    campaigns = {key for p in valid for key in p.opportunities.campaigns}
    origins = {(o.day, o.campaign, o.origin) for p in valid for o in p.opportunities.origins}
    return Overlap(len(pairs), len(valid), len(times), _median(times), len(fills), _median(fills),
                   len(origins), tuple(sorted(campaigns)))


def _enough(outcome, years):
    by_year = dict(outcome.year_counts)
    return bool(years) and outcome.trades >= 100 and all(by_year.get(y, 0) >= 20 for y in years)


def _groups(cells, pairs, years):
    candidates = [p for p in pairs if p.group == "candidate"]
    groups = [(f"F{i}", group) for i, group in enumerate(FAMILIES, 1)]
    groups += [(e, tuple(p for p in CANDIDATES if p.startswith(e + "-"))) for e in EDUCATORS]
    for name, members in groups:
        valid = [c.outcome for c in cells if c.policy in members and c.valid]
        values = [o.net for o in valid]
        within = [p for p in candidates if p.left in members and p.right in members]
        across = [p for p in candidates if (p.left in members) != (p.right in members)]
        yield Group(name, members, len(valid), min(values, default=None), _median(values),
                    max(values, default=None), sum(v > 0 for v in values),
                    sum(o.max_drawdown <= F(1, 10) for o in valid),
                    sum(_enough(o, years) for o in valid), _overlap(within), _overlap(across))


def _panel(calendar, profile, registry):
    cells = []
    for p in CORE:
        ledger = registry.get((p, profile))
        row = summarize(ledger, calendar.days)
        cells.append(Cell(p, row.status, row.reason, digest(ledger) if row.valid else None, row))
    cells.extend(Cell(p, "withheld", "S26", None, None) for p in WITHHELD)
    pairs = tuple(_pair(a, b) for a, b in combinations(cells, 2))
    return Panel(profile, tuple(cells), pairs, tuple(_groups(cells, pairs, calendar.full_years)))


def _changes(registry, cells):
    for p in CORE:
        left, right = (cells[p, c] for c in PROFILES)
        if not left.valid or not right.valid:
            yield Sensitivity(p, None, None, None)
            continue
        base, adverse = left.outcome.net, right.outcome.net
        change = first_divergence(registry[p, "base"], registry[p, "adverse"])
        yield Sensitivity(p, change, adverse - base,
                          (base > 0, base < 0) != (adverse > 0, adverse < 0))


def _tests(calendar, cells):
    """Use adverse validation only. Never swap directions to obtain a smaller tail."""
    columns, issues, activity = {}, {}, {}
    validation = calendar.partition == "validation"
    for p, q in QUESTIONS:
        key = p + ">" + q
        left, right = (cells[k, "adverse"] for k in (p, q))
        if not validation:
            issues[key] = "descriptive-only"
        elif not left.valid or not right.valid:
            issues[key] = ",".join(f"{c.policy}/{c.status}/{c.reason}"
                                   for c in (left, right) if not c.valid)
        if key in issues:
            columns[key] = activity[key] = None
        else:
            a, b = left.outcome, right.outcome
            columns[key] = tuple(v - w for v, w in zip(a.daily, b.daily, strict=True))
            activity[key] = len(set(a.active_days) | set(b.active_days))
    runs = inference.family(columns, length=len(calendar.days)) if validation else ()
    by_id = {key: [] for key in columns}
    for run in runs:
        for result in run.results:
            by_id[result.id].append(result)
    questions = []
    for key, values in columns.items():
        results = by_id.get(key, ())
        if values is None:
            questions.append(Question(key, issues[key], None, None, None, None))
            continue
        mean = sum(values) / len(values)
        _check(len(results) == 3 and all(r.mean == mean for r in results), "changed-effect")
        tested = results[0].status == "tested"
        left, right = (cells[p, "adverse"].outcome for p in key.split(">"))
        questions.append(Question(key, results[0].status, activity[key],
                                  sum(v != 0 for v in values),
                                  len({r.reject for r in results}) == 1 if tested else None,
                                  all(r.reject and r.mean > 0 for r in results) if tested else None,
                                  _periods(left.annual, right.annual),
                                  _periods(left.quarterly, right.quarterly)))
    return tuple(questions), runs


def _periods(left, right):
    """Signed contributions for review. A quarter never gets its own test."""
    values = []
    for (lkey, lvalue), (rkey, rvalue) in zip(left, right, strict=True):
        _check(lkey == rkey, "misaligned-period")
        values.append((lkey, lvalue - rvalue))
    return tuple(values)


def _screens(calendar, cells, questions):
    outcomes = {q.id: q for q in questions}
    years = calendar.full_years
    issues = []
    if calendar.partition != "validation":
        issues.append("descriptive-only")
    if len(years) < 2:
        issues.append("short-horizon")
    if len(calendar.days) < 400:
        issues.append("short-calendar")
    if any(not cells[p, c].valid for p in CORE for c in PROFILES):
        issues.append("incomplete-core")
    for p in CANDIDATES:
        failed, extra = issues.copy(), []
        for profile in PROFILES:
            cell = cells[p, profile]
            if not cell.valid:
                failed.append(profile + "-" + cell.status)
                continue
            o = cell.outcome
            if not _enough(o, years):
                failed.append(profile + "-trade-count")
            if o.net <= 0:
                failed.append(profile + "-nonpositive")
            if o.max_drawdown > F(1, 10):
                failed.append(profile + "-drawdown")
            if profile == "adverse" and o.without_best_trade <= 0:
                failed.append("winner-concentration")
        for q in ("CASH", "C00"):
            if not outcomes[p + ">" + q].all_blocks_positive:
                failed.append("unconfirmed-" + q)
        opponent = dict(EXTRA).get(p)
        if opponent:
            if not outcomes[p + ">" + opponent].all_blocks_positive:
                extra.append("unconfirmed-" + opponent)
            for profile in PROFILES:
                cell = cells[opponent, profile]
                if not cell.valid or not _enough(cell.outcome, years):
                    extra.append(profile + "-opponent-sample")
            # No automatic judgment of economic materiality from a differing row.
            extra.append("review-opportunity-differences")
        yield Screen(p, tuple(failed), opponent, tuple(extra),
                     "inconclusive" if failed else "requires-independent-review")


def build(calendar: Calendar, ledgers: tuple[Ledger, ...]) -> Report:
    """No loader, external mode, strategy callbacks, historical scores or trial selection."""
    _check(type(calendar) is Calendar and type(ledgers) is tuple, "invalid-study")
    calendar = Calendar(calendar.partition, calendar.days, calendar.closures)
    registry = {}
    for row in ledgers:
        _check(type(row) is Ledger and type(row.policy) is str and row.policy in CORE
               and type(row.profile) is str and row.profile in PROFILES
               and type(row.partition) is str and row.partition == calendar.partition,
               "foreign-cell")
        key = row.policy, row.profile
        _check(key not in registry, "duplicate-cell")
        registry[key] = row
    panels = tuple(_panel(calendar, cost, registry) for cost in PROFILES)
    cells = {(c.policy, panel.profile): c for panel in panels for c in panel.cells}
    bound = tuple((key, c.status, c.reason, c.ledger_digest) for key, c in cells.items())
    fingerprint = digest((VERSION, RULES, S27, calendar, bound, QUESTIONS))
    questions, runs = _tests(calendar, cells)
    return Report(VERSION, RULES, S27, calendar, fingerprint, panels,
                  tuple(_changes(registry, cells)), questions, runs,
                  tuple(_screens(calendar, cells, questions)))
