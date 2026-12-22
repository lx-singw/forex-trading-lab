"""Reviewed S29 export set. All external names and links are fixed by this module."""

import csv
from hashlib import sha256
from html import escape
from io import StringIO
from time import monotonic_ns

from forex_demo_lab.program23 import batch, panel, rehearsal as r, reporting, shards, study
from forex_demo_lab.program23.evidence import encode
from forex_demo_lab.program23.inference import BLOCKS, DRAWS, GENERATOR, SEED


COMMON = ("index.html", "manifest.json", "matrix.json", "cells.csv", "daily.csv")
PARTS = tuple(p + suffix for p in r.PARTITIONS
              for suffix in (".html", ".json", "-observations.json", "-accounts.jsonl"))
NAMES = (*COMMON, *PARTS, "resources.json")
MIB = 1024**2
DISK_LIMIT = 128 * MIB
RESERVE = DISK_LIMIT // 4
WALL_LIMIT_NS = 7200 * 10**9


def _csv(header, rows):
    out = StringIO(newline="")
    sink = csv.writer(out, lineterminator="\n")
    sink.writerow(header.split())
    for row in rows:
        # Fixed registry IDs, closed status enums, digests and exact amounts.
        r.require(all(type(v) is not str or not v.startswith(("=", "+", "@", "-", "\t", "\r"))
                      for v in row), "unexpected-text")
        sink.writerow(row)
    return out.getvalue().encode("ascii")


def _cells(inventory, records):
    for c in inventory.combined.cells:
        item = records.get((c.partition, c.profile, c.policy))
        r.require((item is None) == (c.policy in study.WITHHELD), "bad-account-index")
        x = item or {}
        yield (c.partition, c.profile, c.policy, c.status, c.reason, c.trades, c.net,
               c.input_digest, x.get("master"), x.get("source"), x.get("trace"),
               c.ledger_digest, x.get("result"))


def _daily(reports):
    for _, report, _ in reports:
        for p in report.panels:
            for cell in p.cells:
                if not cell.valid:
                    continue
                o = cell.outcome
                equity = 10000
                for day, net in zip(o.days, o.daily, strict=True):
                    yield (o.partition, o.profile, o.policy, reporting._date(day), equity, net,
                           equity + net, cell.ledger_digest)
                    equity += net
                r.require(equity == 10000 + o.net, "unreconciled-daily-export")


def _details(scope, items, report, receipts):
    return dict(
        scope=reporting._value(scope), days=list(scope.days),
        ordered_results=dict(zip(panel.PROFILES, receipts, strict=True)),
        cells=len(items), delivery_count=sum(x["deliveries"] for x in items),
        peer_count=sum(x["peer"] for x in items), input_digest=report.input_digest,
        account_records=shards.stamp(items),
        execution=shards.stamp([x["events"] for x in items]),
        traces=shards.stamp([x["trace"] for x in items]),
        money=shards.stamp([(x["marks"], x["state"]) for x in items]),
        disposition=shards.stamp([(p.profile, c.policy, c.status, c.reason)
                                  for p in report.panels for c in p.cells]),
        panel_digests=[shards.stamp(reporting._value(p)) for p in report.panels],
        shared_draws=[x.index_digest for x in report.runs],
    )


def _manifest(scopes):
    return dict(
        study=r.VERSION, rules=study.RULES, prior=r.PRIOR, mode="invented",
        purpose="closed two-partition software rehearsal", historical_trials=0,
        owner_authorization="invented-only", data_admission=False, gate="G4 pending S30",
        scope_limits=["reduced warmup", "short funded windows", "no portfolio or ranking",
                      "prior S27 path reused for development", "no historical interpretation"],
        schedule=scopes, profiles=panel.PROFILES, core=panel.CORE, withheld=study.WITHHELD,
        layout=dict(serial="policy order within profile", even="reverse of even zero-based cells",
                    odd="reverse of odd zero-based cells", equivalence="exact"),
        worker_bindings=[shards.digest(r.permit(*job)) for job in batch.JOBS],
        inference=dict(generator=GENERATOR, seed=SEED, blocks=BLOCKS, draws=DRAWS,
                       primary="validation/adverse", slots=len(study.QUESTIONS), method="Holm 5%"),
        failure="reject batch before publication", outputs=NAMES,
        runtime="Linux CPython 3.12.3", time_limit_ns=WALL_LIMIT_NS,
        payload_limit_bytes=DISK_LIMIT, reserve_bytes=RESERVE,
    )


def _index(reports, manifest):
    cards = []
    counts = []
    for (items, report, _), info in zip(reports, manifest["schedule"], strict=True):
        name = report.calendar.partition
        days = [reporting._date(d) for d in report.calendar.days]
        cards.append(f'<article><small>{escape(" to ".join(dict.fromkeys(days)))}</small>'
                     f'<h2>{name.title()}</h2><p>{len(days)} UTC {"mark" if len(days) == 1 else "marks"}'
                     f' · {info["delivery_count"]:,} primary deliveries</p>'
                     f'<a class="button" href="{name}.html">Open report →</a>'
                     f'<p><a href="{name}.json">Exact results</a> · '
                     f'<a href="{name}-accounts.jsonl">Accounts</a> · '
                     f'<a href="{name}-observations.json">Observations</a></p></article>')
        for p in report.panels:
            valid = [c.outcome for c in p.cells if c.valid]
            counts.append((name.title(), p.profile, len(valid), sum(o.trades > 0 for o in valid),
                           sum(o.trades == 0 for o in valid), sum(o.trades for o in valid),
                           sum(o.carry > 0 for o in valid), sum(o.net < 0 for o in valid),
                           sum(x.status == "complete" for x in p.pairs)))
    body = reporting._table("panels", "Partition|Cost|Settled|Active|Idle|Trades|Paid carry|Losses|Pairs",
                            counts)
    fills = sum(c.outcome.trades for _, report, _ in reports for section in report.panels
                for c in section.cells if c.policy in panel.CANDIDATES)
    note = ("None of the 23 candidates traded on either path. Their positive differences "
            "against C00 reflect losses in that control." if not fills else
            f"The candidate accounts closed {fills} parents across these exercises.")
    tests = reports[1][1].questions
    tested = sum(q.reason == "tested" for q in tests)
    flat = sum(q.reason == "zero-variance" for q in tests)
    r.require(tested + flat == len(tests) == 57, "unexpected-unavailable-hypothesis")
    return ("""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Artificial replay · S29</title><style>""" + reporting._STYLE + """
.split{display:grid;grid-template-columns:1fr 1fr;gap:1.2rem;margin-top:28px}
article{background:#fff;border:1px solid #d9e1dc;border-radius:12px;padding:24px}
.button{display:inline-block;background:#126960;color:white;padding:10px 15px;border-radius:6px;
text-decoration:none}.resources{display:flex;flex-wrap:wrap;gap:18px}
@media(max-width:810px){.split{grid-template-columns:1fr}}
</style></head><body><header>
<div class="brand">FOREX DEMO LAB <span>PHASE 4 &nbsp; / &nbsp; S29</span></div>
<h1>Two artificial partitions</h1>
<p class="notice">Invented observations only. No evidence of market performance.</p>
<div class="tiles"><div><b>168 / 168</b>Settled core cells</div>
<div><b>40</b>Withheld slots</div><div><b>4 / 4</b>Matching cost panels</div>
<div><b>0</b>Historical trials</div></div></header><main>
<div class="split">""" + "".join(cards) + """</div>
<section><small>01 / Reconciliation</small><h2>Independent accounts</h2>
<p>Every account starts with USD 10,000. The serial and sharded runs matched exactly.
Each table row counts the 42 core policies once. The remaining ten references stay withheld.</p>"""
            + body + f"""<p class="callout">The validation exercise has just two daily marks.
Of 57 registered comparisons, {tested} vary and {flat} have zero variance.
{note} All 23 assessments remain inconclusive.</p></section>
<section><small>02 / Audit</small><h2>Follow the receipts</h2>
<p>Start with a policy and cost in the cell register. Use the partition's account record to
locate the master order in its observations. Daily changes include overnight charges once.
The comparison inventory includes the original ComLucro and JeaFx designs.</p>
<div class="resources"><a href="cells.csv">Cell register</a><a href="daily.csv">Daily changes</a>
<a href="matrix.json">Comparison inventory</a><a href="manifest.json">Study manifest</a>
<a href="resources.json">Runtime measurements</a><a href="COMPLETE.sha256">Checksums</a>
</div></section></main></body></html>\n""").encode()


def render(reports, inventory):
    """Keep nonrepeatable resource diagnostics outside the scientific receipt."""
    content, records, scopes = {}, {}, []
    for scope, (items, report, receipts) in zip(r.SCOPES, reports, strict=True):
        name = scope.partition
        r.require(name == report.calendar.partition, "report-calendar")
        path = r.source(r.permit(name, "serial"))
        scopes.append(_details(scope, items, report, receipts))
        for x in items:
            records[name, x["cost"], x["policy"]] = x
        content[name + "-observations.json"] = encode(path) + b"\n"
        content[name + "-accounts.jsonl"] = b"".join(shards.canonical(x) + b"\n" for x in items)
        content[name + ".json"] = reporting.machine(report)
        page = reporting.html(report)
        # Carry the S29 scope even when a reviewer opens a detail page directly.
        edits = (
            ("Invented ledgers · S28</title>", f"{name.title()} · S29</title>"),
            ("S28</span>", "S29</span>"),
            ("<h1>Paired account study</h1>", f"<h1>{name.title()} · Paired account study</h1>"),
            ("<nav>", '<nav><a href="index.html">Overview</a>'),
            ('href="evidence.json"', f'href="{name}.json"'),
        )
        for old, new in edits:
            r.require(page.count(old.encode()) == 1, "report-link")
            page = page.replace(old.encode(), new.encode())
        if name == "validation":
            r.require(all(c.outcome.trades == 0 for p in report.panels for c in p.cells
                          if c.policy in panel.CANDIDATES)
                      and all(next(c.outcome.net for c in p.cells if c.policy == "C00") < 0
                              for p in report.panels), "unexpected-validation-activity")
            page = page.replace(b"<main>", b'<main><p class="callout">All 23 candidates stayed flat. '
                                b'Positive differences against C00 come from its losses. '
                                b'Two daily marks cannot establish an edge.</p>', 1)
        content[name + ".html"] = page
    manifest = _manifest(scopes)
    content["manifest.json"] = shards.canonical(manifest) + b"\n"
    content["index.html"] = _index(reports, manifest)
    content["matrix.json"] = shards.canonical(reporting._value(inventory)) + b"\n"
    content["cells.csv"] = _csv("partition profile policy status reason trades net_usd "
                                "study_input master source trace ledger result", _cells(inventory, records))
    content["daily.csv"] = _csv("partition profile policy date_utc prior_usd change_usd equity_usd "
                                "ledger", _daily(reports))
    r.require(set(content) == set(COMMON + PARTS) and len(records) == 168, "export-inventory")
    return content


def proof(content):
    """Hash the ordered names and digests of all canonical files, never wall-clock data."""
    r.require(set(content) == set(COMMON + PARTS), "incomplete-scientific-record")
    return shards.stamp([(f, sha256(content[f]).hexdigest()) for f in sorted(content)])


def _worker_stats(job, record):
    request = r.permit(*job)
    r.require(set(record) == {"bytes", "timings", "peak_kib", "envelope",
                              "cpu_ns", "wall_ns", "elapsed_ns"}, "resource-fields")
    for field in ("bytes", "cpu_ns", "peak_kib", "elapsed_ns", "wall_ns"):
        r.require(type(record[field]) is int and record[field] > 0, "resource-measurement")
    r.require(record["bytes"] <= 32 * MIB and record["elapsed_ns"] <= record["wall_ns"]
              and record["wall_ns"] <= WALL_LIMIT_NS and record["peak_kib"] <= 768 * 1024,
              "worker-limit")
    timings = record["timings"]
    r.require(type(timings) is list and len(timings) == len(request.keys)
              and all(type(row) is list and len(row) == 4 and tuple(row[:2]) == key
                      and all(type(k) is int and k > 0 for k in row[2:])
                      for row, key in zip(timings, request.keys, strict=True))
              and sum(x[2] for x in timings) <= record["elapsed_ns"]
              and sum(x[3] for x in timings) <= record["cpu_ns"], "worker-timings")
    deliveries = sum(c["deliveries"] for c in record["envelope"]["cells"])
    return dict(partition=job[0], layout=job[1], primary_deliveries=deliveries,
                primary_per_second=deliveries * 10**9 // record["wall_ns"],
                **{k: v for k, v in record.items() if k != "envelope"})


def _resources(workers, elapsed_ns, reduction_ns, files, probes):
    r.require(type(elapsed_ns) is int and type(reduction_ns) is int
              and 0 < elapsed_ns < elapsed_ns + reduction_ns <= WALL_LIMIT_NS, "wall-budget")
    stats = [_worker_stats(job, workers[job]) for job in batch.JOBS]
    r.require(max(s["wall_ns"] for s in stats) <= elapsed_ns, "timing-mismatch")
    serial = sum(s["primary_deliveries"] for s in stats if s["layout"] == "serial")
    delivered = sum(s["primary_deliveries"] for s in stats)
    r.require(delivered == 2 * serial, "wrong-workload")
    cpu = sum(s["cpu_ns"] for s in stats)
    return dict(scope="INVENTED_ONLY", canonical_files_digest=proof(files),
                worker_timings_columns=["policy", "profile", "wall_ns", "cpu_ns"], workers=stats,
                measurements=dict(replay_ns=elapsed_ns, reduction_ns=reduction_ns, worker_cpu_ns=cpu,
                                  summed_worker_peak_kib=sum(s["peak_kib"] for s in stats),
                                  canonical_bytes=sum(map(len, files.values())),
                                  primary_per_second=delivered * 10**9 // elapsed_ns),
                work=dict(core_cells=168, repeated_cells=168, primary_once=serial,
                          primary_both=delivered, draws_per_build=DRAWS * len(BLOCKS),
                          builds_with_inference=2, supplied_daily_marks=252),
                planning=dict(repeat_with_25_percent_headroom_ns=(elapsed_ns + reduction_ns) * 5 // 4,
                              wall_limit_ns=WALL_LIMIT_NS, disk_limit_bytes=DISK_LIMIT,
                              reserve_bytes=RESERVE, historical_estimate=None),
                checkpoint_probes=probes)


def assemble(workers, elapsed_ns, probes):
    start = monotonic_ns()
    r.require(set(workers) == set(batch.JOBS), "missing-worker")
    reports, inventory = batch.close({k: rec["envelope"] for k, rec in workers.items()})
    files = render(reports, inventory)
    stats = _resources(workers, elapsed_ns, monotonic_ns() - start, files, probes)
    files["resources.json"] = shards.canonical(stats) + b"\n"
    r.require(sum(map(len, files.values())) + 4096 <= DISK_LIMIT - RESERVE, "publication-budget")
    return files, stats
