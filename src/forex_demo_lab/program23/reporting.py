"""Pure JSON and offline HTML views of the same immutable invented study."""

from dataclasses import fields, is_dataclass
from datetime import timedelta
from decimal import Decimal, ROUND_HALF_EVEN, localcontext
from fractions import Fraction
from hashlib import sha256
from html import escape
from json import dumps

from .events import InputError
from .evidence import digest
from .inference import ALPHA, BLOCKS, DRAWS, GENERATOR, SEED
from .study import ALL, CANDIDATES, CORE, EPOCH, QUESTIONS, RULES, S27, VERSION, Report


def _value(obj):
    if obj is None or type(obj) in (str, int, bool):
        return obj
    if type(obj) is Fraction:
        return str(obj)
    if type(obj) is tuple:
        return [_value(item) for item in obj]
    if is_dataclass(obj) and not isinstance(obj, type):
        return {field.name: _value(getattr(obj, field.name)) for field in fields(obj)}
    raise InputError("unsupported-report-value")


def machine(report: Report) -> bytes:
    """Stable ordering, explicit nulls, exact rational strings and no floating point."""
    if type(report) is not Report or (report.version, report.rules, report.prerequisite) != (
            VERSION, RULES, S27):
        raise InputError("foreign-report")
    ids = tuple(a + ">" + b for a, b in QUESTIONS)
    blocks = BLOCKS if report.calendar.partition == "validation" else ()
    if (tuple(q.id for q in report.questions) != ids
            or tuple(run.block for run in report.runs) != blocks
            or any(tuple(r.id for r in run.results) != tuple(sorted(ids))
                   or (run.length, run.seed, run.draws, run.generator)
                   != (len(report.calendar.days), SEED, DRAWS, GENERATOR) for run in report.runs)
            or tuple(s.policy for s in report.screens) != CANDIDATES
            or tuple(d.policy for d in report.sensitivity) != CORE
            or tuple(p.profile for p in report.panels) != ("base", "adverse")
            or any(tuple(c.policy for c in p.cells) != ALL or len(p.pairs) != 1326
                   or len(p.groups) != 13 for p in report.panels)):
        raise InputError("incomplete-report")
    payload = dict(
        scope="INVENTED_ONLY", historical_cells=0, qualified=False,
        initial_usd=10000, day_epoch=EPOCH.isoformat(), time_zone="UTC",
        daily_unit="bp on initial capital (1 bp = 1 USD)", ratios="unit fractions",
        numbers="Rational strings are integers or n/d. Correlations are decimal strings.",
        undefined=None, primary="adverse validation, left minus right, 20 days",
        run_digests=[digest((report.input_digest, run)) for run in report.runs],
        reviewer="independent qualification pending",
        adjustment=dict(method="Holm", alpha=str(ALPHA), slots=len(ids)),
        report=_value(report),
    )
    return (dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()


def _date(day):
    return (EPOCH + timedelta(days=day)).isoformat()


def _number(value, digits=3):
    if value is None:
        return None
    with localcontext() as ctx:
        ctx.prec = 48
        ctx.rounding = ROUND_HALF_EVEN
        if type(value) is Fraction:
            value = Decimal(value.numerator) / Decimal(value.denominator)
        rounded = format(Decimal(value), f".{digits}f").rstrip("0").rstrip(".")
        return "0" if rounded == "-0" else rounded


def _cell(value):
    if value is None:
        return '<td class="na" aria-label="Undefined or unavailable">—</td>'
    return "<td>" + escape(str(value)) + "</td>"


def _table(key, headings, rows):
    head = "".join('<th scope="col">' + escape(t) + "</th>" for t in headings.split("|"))
    body = "".join("<tr>" + "".join(_cell(x) for x in row) + "</tr>" for row in rows)
    return (f'<div class="scroll" tabindex="0"><table id="{key}"><thead><tr>{head}</tr></thead>'
            f'<tbody>{body}</tbody></table></div>')


def _section(anchor, label, title, detail):
    return (f'<section id="{anchor}"><small>{label}</small><h2>{title}</h2>'
            f'<p>{detail}</p>')


def _intro(report):
    days = report.calendar.days
    complete = sum(c.valid for panel in report.panels for c in panel.cells)
    questions = report.questions
    tested = sum(q.reason == "tested" for q in questions)
    flat = sum(q.reason == "zero-variance" for q in questions)
    changed = sum(q.decisions_agree is False for q in questions)
    cards = ((f"{complete} / {2 * len(CORE)}", "Complete core cells"),
             (f"{tested} / {len(questions)}", "Testable questions"),
             (flat, "Constant differences"), (changed, "Decisions that vary by block"))
    tiles = "".join(f"<div><b>{number}</b>{label}</div>" for number, label in cards)
    return (
        '<header><div class="brand">FOREX DEMO LAB <span>23 STRATEGIES &nbsp; / &nbsp; S28</span></div>'
        '<h1>Paired account study</h1>'
        '<p class="notice">Invented ledgers only. No historical performance evidence.</p>'
        f'<p>{escape(report.calendar.partition.title())} exercise &nbsp; · &nbsp; '
        f'{len(days)} UTC marks &nbsp; · &nbsp; {_date(days[0])} to {_date(days[-1])}</p>'
        f'<div class="tiles">{tiles}</div></header>'
        '<nav><a href="#questions">Tests</a><a href="#accounts">Accounts</a>'
        '<a href="#reviews">Screens</a><a href="#groups">Groups</a>'
        '<a href="#comparisons">Pairs</a><a href="#method">Receipt</a></nav><main>')


def _decision(r):
    return "untestable" if r.status != "tested" else ("reject" if r.reject else "retain")


def _questions(report):
    intro = _section("questions", "01 / Inference", "One family of 57 questions",
                     "The first policy minus the second gives the daily effect in bp. "
                     "Both idle and active dates count. Each column uses the same sampled dates.")
    if not report.runs:
        return intro + "<p>Development is descriptive only. All 57 tests are reserved.</p>" + _table(
            "tests", "Question|Scope", ((q.id, q.reason) for q in report.questions)) + "</section>"
    primary, short, long = ({v.id: v for v in run.results} for run in report.runs)
    stop = min((r.rank for r in primary.values() if not r.reject), default=None)
    note = f"Holm stopped at rank {stop}." if stop else "All 57 nulls were rejected."
    counts = [(run.block, sum(r.status == "tested" for r in run.results),
               sum(r.reject for r in run.results),
               sum(primary[r.id].reject != r.reject for r in run.results))
              for run in report.runs]
    rows = []
    for q in report.questions:
        r = primary[q.id]
        interval = None if r.low is None else f"[{_number(r.low)}, {_number(r.high)}]"
        rows.append((q.id, q.reason, q.active_days, q.nonzero_days, _number(r.mean), interval,
                     _number(r.p, 6), _number(r.adjusted, 6), r.rank, _number(r.threshold, 6),
                     _decision(r), _decision(short[q.id]), _decision(long[q.id])))
    return (intro + f'<p class="callout">{note} The 20-day column is primary. '
            'The 5- and 60-day columns check sensitivity. Missing evidence and constant '
            'differences retain p = 1 for bookkeeping. A dash marks an undefined or unavailable '
            'value. Intervals are marginal. Decisions use exact values before rounding.</p>'
            + _table("blocks", "Mean block days|Tested|Holm rejections|Changed from primary", counts)
            + "<h3>Directed tests in registration order</h3>"
            + _table("tests", "Question|Evidence|Active|Nonzero|bp/day|95% interval|Raw p|Holm p|"
                     "Rank|Cutoff|20 days|5 days|60 days", rows) + "</section>")


def _accounts(report):
    intro = _section("accounts", "02 / Accounting", "Both cost profiles",
                     "Each core account begins at USD 10,000. Net includes fees and carry. "
                     "Trade counts use closed parents. Drawdown uses event equity. "
                     "Ten conditional references remain withheld in each panel.")
    rows = []
    for panel in report.panels:
        for cell in panel.cells:
            o = cell.outcome
            metrics = (None,) * 10
            if cell.valid:
                metrics = (o.trades, o.scratches, _number(o.win_rate),
                           _number(o.profit_factor), _number(o.net), _number(100 * o.max_drawdown),
                           _number(o.worst_day), _number(o.without_best_trade),
                           _number(o.without_best_day), _number(o.without_best_quarter))
            evidence = cell.status + (" · " + cell.reason if cell.reason else "")
            rows.append((cell.policy, panel.profile, evidence, *metrics))
    return (intro + _table("cells", "Policy|Cost|Evidence|Trades|Flat|Win share|Profit factor|"
                           "Net USD|DD %|Worst day|Ex top trade|Ex top day|Ex top quarter", rows)
            + "<h3>First recorded difference between costs</h3>"
            + _table("costs", "Policy|Adverse − base USD|Sign changed|UTC ms|Event",
                     ((s.policy, _number(s.adverse_minus_base), s.sign_changed,
                       *(s.first_change or (None, None))) for s in report.sensitivity))
            + "</section>")


def _reviews(report):
    return (_section("reviews", "03 / Eligibility", "Evidence limits",
                     "Sample, drawdown, concentration and inference checks are separate from the "
                     "extra condition. Regime stability, dependence and materiality need independent "
                     "review. No example can authorize a strategy.")
            + _table("screens", "Policy|Policy status|Unmet checks|Extra opponent|Extra checks",
                     ((s.policy, s.disposition, ", ".join(s.failures) or None, s.additional,
                       ", ".join(s.additional_failures) or None) for s in report.screens))
            + "</section>")


def _groups(report):
    rows = []
    for panel in report.panels:
        for g in panel.groups:
            rows.append((g.name, panel.profile, ", ".join(g.members), g.available,
                         _number(g.low), _number(g.median), _number(g.high), g.positive,
                         g.drawdown_ok, g.trade_counts_ok, _number(g.within.median_exposure),
                         _number(g.across.median_exposure), len(g.within.shared_campaigns)))
    return (_section("groups", "04 / Coverage", "Eight families and five educators",
                     "Net ranges are in USD. Count columns use complete members. Overlap is the "
                     "median share of time held together when either account had exposure. "
                     "Campaigns are distinct shared parents within each group.")
            + _table("group-list", "Group|Cost|Members|Valid|Min|Median|Max|Positive|DD ≤ 10%|"
                     "Sample OK|Within|Across|Campaigns", rows) + "</section>")


def _pairs(report):
    for panel in report.panels:
        for p in panel.pairs:
            c = p.contrast
            metrics = (None,) * 10
            if c:
                metrics = (_number(c.left_net), _number(c.right_net), _number(c.mean),
                           _number(c.correlation), _number(c.active_correlation),
                           len(c.shared_losses), _number(c.exposure.overlap),
                           c.opportunities.shared, c.opportunities.fills.both,
                           _number(c.opportunities.fills.overlap))
            yield p.left, p.right, panel.profile, p.group, p.status, *metrics


def _comparisons(report):
    options = "".join(f"<option>{escape(policy)}</option>" for policy in ALL)
    return (_section("comparisons", "05 / Matrix", "Every unordered pair",
                     "Left minus right, once per cost. Each panel includes 253 candidate pairs, "
                     "276 candidate–incumbent pairs and 230 candidate–conditional slots. "
                     "Shared fills use matching opportunity IDs. Filtering changes only this view.")
            + '<form id="filters" hidden><label>Either policy <select id="policy">'
            f'<option value="">All policies</option>{options}</select></label>'
            '<label>Cost <select id="profile"><option value="">Both</option><option>base</option>'
            '<option>adverse</option></select></label><label>Evidence <select id="status">'
            '<option value="">All states</option><option>complete</option><option>invalid</option>'
            '<option>unavailable</option><option>withheld</option></select></label>'
            '<output id="shown" aria-live="polite"></output></form>'
            + _table("pairs", "Left|Right|Cost|Group|Status|Left USD|Right USD|bp/day|Corr.|"
                     "Active corr.|Loss dates|Time overlap|Origins|Both filled|Fill overlap",
                     _pairs(report)) + _origins(report) + "</section>")


def _origins(report):
    rows = []
    for panel in report.panels:
        for pair in panel.pairs:
            if pair.contrast is None:
                continue
            for item in pair.contrast.opportunities.origins:
                rows.append((pair.left, pair.right, panel.profile, _date(item.day), item.campaign,
                             item.origin, item.first_difference or "same", item.left_reason,
                             item.right_reason, _number(item.left_net), _number(item.right_net),
                             item.left_steps, item.right_steps))
    return ("<h3>Shared opportunities across all pairs</h3>"
            "<p>Each payoff belongs to the account that earned it. A known skip has zero cash. "
            "Multiple observations in one campaign do not add independent votes.</p>"
            + (_table("origins", "Left|Right|Cost|Day|Campaign|Origin|First difference|Left reason|"
                      "Right reason|Left USD|Right USD|Left steps|Right steps", rows)
               if rows else "<p>No shared observations.</p>"))


def _method(report, receipt):
    clock = report.calendar
    rows = [
        ("Scope", "Invented only · 0 historical trials · independent qualification pending"),
        ("Version", report.version + " · " + report.rules),
        ("S27 manifest SHA-256", report.prerequisite), ("Input receipt", report.input_digest),
        ("Evidence JSON SHA-256", receipt),
        ("Eligible UTC dates", ", ".join(map(_date, clock.days))),
        ("Declared closures", ", ".join(map(_date, clock.closures)) or "None"),
        ("Calendar", "Unlisted weekends are closed. Each account uses the full ordered calendar."),
    ]
    if report.runs:
        rows.extend([
            ("Generator", f"{GENERATOR} · seed {SEED} · {DRAWS:,} draws per run"),
            ("Procedure", "Stationary bootstrap, centered upper tail, add one, Holm at 5%."),
            ("Intervals", "Marginal 95% uncentered bootstrap percentiles, ranks 1250 and 48750."),
        ])
        for run in report.runs:
            rows.append((f"{run.block} days · index SHA-256", run.index_digest))
    return (_section("method", "06 / Reproduction", "Evidence receipt",
                     'Open the <a href="evidence.json">exact JSON record</a> for daily paths, '
                     'fees, risk, parent contributions, exposures, shared opportunities and every '
                     'test result. Reported classifications apply only to this exercise.')
            + _table("receipt", "Item|Record", rows) + "</section>")


_STYLE = """
*{box-sizing:border-box}body{margin:0;background:#f4f5f1;color:#163039;
font:16px/1.5 system-ui,sans-serif;font-variant-numeric:tabular-nums}
header,main,nav{padding:0 max(5vw,calc((100vw - 1440px)/2))}
header{background:#0f2d37;color:#fff;padding-top:32px;padding-bottom:34px}
.brand,small{letter-spacing:.14em;font-size:12px;font-weight:750;color:#11756e}
.brand{color:#92e0cd;display:flex;justify-content:space-between;gap:1em;flex-wrap:wrap}
h1,h2{line-height:1.08;letter-spacing:-.04em}h1{font-size:clamp(34px,5vw,62px);margin:36px 0 16px}
.notice{font-weight:650;color:#ffda96}header p{margin:5px 0;color:#c9d7da}
.tiles{display:grid;grid-template-columns:repeat(4,1fr);gap:22px;margin-top:32px}
.tiles div{border-top:1px solid #68828a;padding:10px 0;color:#cededf;font-size:14px}
b{display:block;font-size:30px;color:#fff;font-weight:580;letter-spacing:-.03em}
nav{display:flex;background:#fff;overflow:auto;border-bottom:1px solid #d3ddd9;gap:26px}
a{color:#096863;font-weight:650;text-underline-offset:4px}nav a{padding:14px 0;text-decoration:none}
a:hover,a:focus{text-decoration:underline}section{padding-top:44px}main{padding-bottom:80px}
h2{font-size:clamp(26px,3vw,36px);margin:10px 0}h3{margin-top:32px}
main p{max-width:90ch;color:#415961;margin:12px 0 21px}
.callout{padding:14px 18px;border-left:4px solid #dca64a;background:#fff7e5;color:#644718}
.scroll{max-height:65vh;overflow:auto;border:1px solid #d0dbda;border-radius:9px;background:#fff}
table{width:100%;border-spacing:0;font-size:13px;text-align:right;white-space:nowrap}
td,th{padding:10px 12px;border-bottom:1px solid #e1e9e6}
th{position:sticky;top:0;background:#22424b;color:white;z-index:2;font-weight:620}
th:first-child,td:first-child{position:sticky;left:0;text-align:left;font-weight:650}
th:first-child{z-index:3}td:first-child{background:inherit;z-index:1}
tr{background:#fff}tr:nth-child(even){background:#f5f9f8}tbody tr:hover{background:#daf3ea}
.na{color:#748887}#screens,#receipt{white-space:normal;text-align:left;overflow-wrap:anywhere}
#receipt td+td{font-family:ui-monospace,monospace}#receipt td:first-child{width:26%}
form:not([hidden]){display:flex;gap:18px;align-items:center;flex-wrap:wrap;margin-bottom:16px}
select{font:inherit;background:white;border:1px solid #86aaa3;padding:6px;border-radius:6px}
output{color:#116a64;font-weight:650}
@media(max-width:720px){.tiles{grid-template-columns:1fr 1fr}nav{gap:16px}td,th{padding:8px}}
@media print{.scroll{max-height:none;overflow:visible}table{font-size:7pt}td,th{padding:2px}
header,nav{color:#163039;background:white}header *{color:#163039!important}}
"""

_SCRIPT = """
const byId = id => document.getElementById(id);
const rows = Array.from(byId('pairs').tBodies[0].rows);
function filterPairs() {
  const p = byId('policy').value, cost = byId('profile').value, status = byId('status').value;
  let shown = 0;
  for (const row of rows) {
    const cells = row.cells;
    row.hidden = Boolean((p && cells[0].textContent !== p && cells[1].textContent !== p) ||
                         (cost && cells[2].textContent !== cost) ||
                         (status && cells[4].textContent !== status));
    if (!row.hidden) shown++;
  }
  byId('shown').textContent = shown + ' of ' + rows.length + ' rows';
}
byId('filters').addEventListener('change', filterPairs);
byId('filters').hidden = false;
filterPairs();
"""


def html(report: Report) -> bytes:
    receipt = sha256(machine(report)).hexdigest()
    return "".join((
        '<!doctype html><html lang="en"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width,initial-scale=1">',
        '<title>Paired account study · Invented ledgers · S28</title><style>', _STYLE,
        '</style></head><body>', _intro(report), _questions(report), _accounts(report),
        _reviews(report), _groups(report), _comparisons(report), _method(report, receipt),
        '</main><script>', _SCRIPT, '</script></body></html>\n',
    )).encode()
