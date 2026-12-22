"""Independent acceptance of a complete S29 publication. No application imports."""

from collections import Counter
import csv
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
import json
import os
from pathlib import Path
import stat

import independent
import money


HERE = Path(__file__).resolve().parent
INDEX = "c1b718788955e0adbcc4077757ff2898d19c6071678cf4064e220586433e1ae2"
PROOF = "12c60e4ad33becd8c634b4d8c20d5c7b902789bc9e1a64faf868827d91e3e64b"
COSTS = ("base", "adverse")
ROLES = ("development", "validation")
PROBES = (
    ("sparse", 27, 176128, "35009adb1b6673e33942700b371d110afa13f1a6489d74b83d9ecc8ad1a5b479"),
    ("dense", 99, 573440, "86165053bc3e0d311f135d67d3597bfe0bde33fe37a048ec6444ee9a279ee10d"),
    ("bursty", 99, 573440, "09bea75401601f326ea26918fd050c8e8bec8feef9e98b2e5b0a4e512de9ba4e"),
    ("long", 123, 786432, "8952f236f597186147d93adbfc21000fcae4055023eb5d2d9c36a0f5a1337a11"),
)


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def hash_bytes(raw):
    return sha256(raw).hexdigest()


def stamp(obj):
    return hash_bytes(json.dumps(obj, sort_keys=True, separators=(",", ":"),
                                 allow_nan=False).encode("ascii"))


def rows(file):
    with file.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream, strict=True))


def registry():
    source = rows(HERE.parent / "s27/accounts.csv")
    order = [r["id"] for g in ("candidate", "matched", "incumbent")
             for r in source if r["role"] == g]
    extras = rows(HERE.parent / "s26/coverage.csv")
    withheld = [r["id"] for r in extras]
    check(len(source) == len(order) == 42 and len(extras) == 10
          and len(set(order + withheld)) == 52
          and all(r[k] == "WITHHELD" for r in extras
                  for k in ("dev_base", "dev_adverse", "val_base", "val_adverse")), "scope")
    return order, withheld


def canonical(folder):
    index = (HERE.parent / "s29/expected.sha256").read_bytes()
    check(hash_bytes(index) == INDEX, "foreign-index")
    expected = {name: h for h, name in (line.split("  ") for line in index.decode().splitlines())}
    check(len(expected) == 13 and stamp(sorted(expected.items())) == PROOF, "index")
    names = {*expected, "resources.json", "COMPLETE.sha256"}
    check(folder.resolve() == folder and folder.is_dir() and folder.stat().st_uid == os.geteuid()
          and stat.S_IMODE(folder.stat().st_mode) == 0o700
          and {p.name for p in folder.iterdir()} == names, "invalid-publication")
    files = {}
    for name in sorted(names):
        file = folder / name
        info = file.lstat()
        check(stat.S_ISREG(info.st_mode) and info.st_uid == os.geteuid()
              and info.st_nlink == 1 and stat.S_IMODE(info.st_mode) == 0o600
              and 0 < info.st_size <= (65536 if name == "resources.json" else 4 * 1024**2),
              "invalid-file")
        files[name] = file.read_bytes()
    marker = files.pop("COMPLETE.sha256")
    hashes = {n: hash_bytes(b) for n, b in files.items()}
    check(marker == "".join(f"{h}  {n}\n" for n, h in hashes.items()).encode(), "incomplete")
    variable = files.pop("resources.json")
    hashes.pop("resources.json")
    check(hashes == expected, "changed-export")
    return files, json.loads(variable), hash_bytes(marker)


def resource_checks(r, size, core):
    check(r["scope"] == "INVENTED_ONLY" and r["canonical_files_digest"] == PROOF, "resource-scope")
    m, work, limits = (r[k] for k in ("measurements", "work", "planning"))
    workers = r["workers"]
    check(work == dict(core_cells=168, repeated_cells=168, primary_once=396012,
                       primary_both=792024, draws_per_build=150000,
                       builds_with_inference=2, supplied_daily_marks=252), "work")
    check([(w["partition"], w["layout"]) for w in workers]
          == [(p, layout) for layout in ("serial", "even", "odd") for p in ROLES], "layouts")
    keys = [(policy, profile) for profile in COSTS for policy in core]
    for w in workers:
        layout = w["layout"]
        dispatch = keys if layout == "serial" else keys[int(layout == "odd")::2][::-1]
        check([(p, c) for p, c, _, _ in w["timings"]] == dispatch
              and all(type(x) is int and x > 0 for row in w["timings"] for x in row[2:])
              and 0 < w["elapsed_ns"] <= w["wall_ns"] <= m["replay_ns"]
              and 0 < w["cpu_ns"] <= 3601 * 10**9 and 0 < w["peak_kib"] <= 768 * 1024
              and 0 < w["bytes"] <= 32 * 1024**2, "worker")
    elapsed = m["replay_ns"] + m["reduction_ns"]
    check(sum(w["primary_deliveries"] for w in workers) == work["primary_both"]
          and sum(w["cpu_ns"] for w in workers) == m["worker_cpu_ns"]
          and sum(w["peak_kib"] for w in workers) == m["summed_worker_peak_kib"]
          and m["primary_per_second"] == work["primary_both"] * 10**9 // m["replay_ns"]
          and m["reduction_ns"] > 0 and elapsed <= limits["wall_limit_ns"] == 7200 * 10**9
          and limits["repeat_with_25_percent_headroom_ns"] == elapsed * 5 // 4
          and m["canonical_bytes"] == size and limits["historical_estimate"] is None
          and limits["disk_limit_bytes"] == 128 * 1024**2
          and limits["reserve_bytes"] == 32 * 1024**2, "budget")
    probes = r["checkpoint_probes"]["probes"]
    for item, wanted in zip(probes, PROBES, strict=True):
        check(tuple(item[k] for k in ("shape", "deliveries", "journal_bytes", "journal_tip"))
              == wanted and item["recover_ns"] > 0 and item["sealed_reopen_ns"] > 0,
              "checkpoint")
    return dict(elapsed_ns=elapsed, peak_kib=max(w["peak_kib"] for w in workers),
                cpu_ns=m["worker_cpu_ns"], per_second=m["primary_per_second"],
                recovered_ns=[x["recover_ns"] for x in probes])


def run_hash(source, run):
    # Reconstruct the S09 tagged representation from the S28 JSON fields.
    prefix = "forex_demo_lab.program23.inference."
    results = []
    for row in run["results"]:
        fields = row.copy()
        for key in ("mean", "low", "high", "p", "adjusted", "threshold"):
            if row[key] is not None:
                n = F(row[key])
                fields[key] = ["ratio", n.numerator, n.denominator]
        results.append([prefix + "Result", fields])
    return stamp(["tuple", [source, [prefix + "Run", dict(run, results=["tuple", results])]]])


def pair_checks(designs, cells):
    for label, nc, np, complete in (("combined", 208, 3036, 2116),
                                    ("cl", 100, 276, 156), ("jea", 116, 424, 264)):
        view = designs[label]
        check(len(view["cells"]) == nc and len(view["pairs"]) == np
              and Counter(p["status"] for p in view["pairs"]) ==
              {"complete": complete, "withheld": np - complete}, "pair-count")
        for c in view["cells"]:
            a = cells[c["partition"], c["profile"], c["policy"]]
            check(a["status"] == c["status"] and a["ledger"] == (c["ledger_digest"] or ""),
                  "view")
        for p in view["pairs"]:
            left, right = [cells[p["partition"], p["profile"], p[k]] for k in ("left", "right")]
            if p["status"] == "complete":
                delta = F(left["net_usd"]) - F(right["net_usd"])
                check(delta == F(p["net"]) and F(p["mean"]) ==
                      delta / (1 if p["partition"] == ROLES[0] else 2), "pair-sign")
            else:
                check(p["net"] is p["mean"] is None and
                      "withheld" in (left["status"], right["status"]), "missing-pair")

def daily_path(account, outcome):
    prior = F(10000)
    for (day, equity), expected_day, net in zip(account["marks"], outcome["days"],
                                               outcome["daily"], strict=True):
        check(day == expected_day and F(equity) - prior == F(net), "daily-transfer")
        prior = F(equity)
    check(F(account["state"]["max_drawdown"]) == F(outcome["max_drawdown"]), "risk-transfer")


def check_partition(name, data, scope, cells, core, withheld):
    path = json.loads(data[name + "-observations.json"])
    report = json.loads(data[name + ".json"])
    body = report["report"]
    tape = [q for _, q in path[1]["tape"][1]]
    peer = [q for _, q in path[1]["peer"][1]["tape"][1]]
    limit = scope["scope"]
    master = stamp(path)
    check(name == limit["partition"] and master == limit["master"]
          and (len(tape), len(peer)) == (limit["deliveries"], limit["peer"])
          and report["scope"] == "INVENTED_ONLY" and not report["qualified"]
          and not report["historical_cells"] and scope["input_digest"] == body["input_digest"],
          "source")
    for symbol, events in (("EURUSD", tape), ("GBPUSD", peer)):
        last = limit["first_ms"]
        for i, q in enumerate(events, 1):
            check(last <= q["receipt_ms"] <= limit["end_ms"] and q["symbol"] == symbol
                  and q["order"] == q["seq"] == i and q["complete"] and not q["correction"],
                  "event")
            last = q["receipt_ms"]
    check(hash_bytes(data[name + ".json"]).encode() in data[name + ".html"]
          and report["run_digests"] == [run_hash(body["input_digest"], r) for r in body["runs"]]
          and scope["panel_digests"] == [stamp(p) for p in body["panels"]], "report-link")
    accounts = list(map(json.loads, data[name + "-accounts.jsonl"].splitlines()))
    check([(x["cost"], x["policy"]) for x in accounts]
          == [(cost, k) for cost in COSTS for k in core]
          and sum(x["deliveries"] for x in accounts) == scope["delivery_count"]
          and sum(x["peer"] for x in accounts) == scope["peer_count"], "ordering")
    lookup = {(x["cost"], x["policy"]): x for x in accounts}
    dispositions = []
    for panel, cost in zip(body["panels"], COSTS, strict=True):
        check(panel["profile"] == cost and [c["policy"] for c in panel["cells"]] == core + withheld
              and [(p["left"], p["right"]) for p in panel["pairs"]]
              == list(combinations(core + withheld, 2))
              and Counter(r["status"] for r in panel["pairs"]) == {"complete": 861, "withheld": 465},
              "pair-inventory")
        for cell in panel["cells"]:
            k = cell["policy"]
            a = cells[name, cost, k]
            dispositions.append((cost, k, cell["status"], cell["reason"]))
            check((a["status"], a["reason"], a["ledger"]) ==
                  (cell["status"], cell["reason"], cell["ledger_digest"] or ""), "disposition")
            if k in withheld:
                check(a["reason"] == "S26" and a["status"] == "withheld"
                      and not any(a[z] for z in ("ledger", "trace", "master", "trades", "net_usd")),
                      "promoted")
            else:
                o = cell["outcome"]
                daily_path(lookup[cost, k], o)
                check(F(o["net"]) == F(a["net_usd"]) and o["trades"] == int(a["trades"])
                      and (o["start_ms"], o["end_ms"]) == (limit["funded_ms"], limit["end_ms"]),
                      "wrong-account")
    evidence = dict(account_records=stamp(accounts), execution=stamp([x["events"] for x in accounts]),
                    traces=stamp([x["trace"] for x in accounts]), disposition=stamp(dispositions),
                    money=stamp([(x["marks"], x["state"]) for x in accounts]))
    check(all(scope[k] == h for k, h in evidence.items()), "misbound-evidence")
    results = []
    for x in accounts:
        c = cells[name, x["cost"], x["policy"]]
        check(x["partition"] == name and x["master"] == master and x["offset"] >= 0
              and x["offset"] + x["deliveries"] == len(tape)
              and x["peer"] == (len(peer) if x["policy"] == "ICT-H" else 0)
              and c["study_input"] == body["input_digest"] and int(c["trades"]) == len(x["entries"])
              and all(c[z] == x[z] for z in ("master", "source", "result", "trace"))
              and stamp(x["ledger"]) == x["ledger_digest"] == c["ledger"]
              and F(x["state"]["equity"]) == 10000 + F(c["net_usd"]), "ledger-link")
        results.append(money.verify(x, limit, tape))
    counts = tuple(map(sum, zip(*results, strict=True)))
    check(counts == ((20, 20, 0) if name == ROLES[0] else (6042, 22, 20)), "trace-inventory")
    return evidence


def assess(folder):
    files, resource, receipt = canonical(folder)
    core, withheld = registry()
    size = sum(map(len, files.values()))
    used = sum(p.stat().st_size for p in folder.iterdir())
    check(used <= 96 * 1024**2, "disk")
    stats = resource_checks(resource, size, core)
    manifest = json.loads(files["manifest.json"])
    check(manifest["core"] == core and manifest["withheld"] == withheld
          and manifest["mode"] == "invented" and manifest["historical_trials"] == 0
          and not manifest["data_admission"], "scope")
    csv_cells = rows(folder / "cells.csv")
    cells = {(r["partition"], r["profile"], r["policy"]): r for r in csv_cells}
    check(len(cells) == len(csv_cells) == 208 and len({r["ledger"] for r in csv_cells if r["ledger"]})
          == 168 and Counter(r["status"] for r in csv_cells)
          == {"complete-without-trades": 126, "complete-with-trades": 42, "withheld": 40},
          "coverage")
    evidence = {name: check_partition(name, files, s, cells, core, withheld)
                for name, s in zip(ROLES, manifest["schedule"], strict=True)}
    pair_checks(json.loads(files["matrix.json"]), cells)
    analysis = independent.check(folder)
    again, after, marker = canonical(folder)
    check((again, after, marker) == (files, resource, receipt), "changed-during-review")
    return dict(analysis=analysis, partitions=evidence, proof=PROOF, canonical_bytes=size,
                diagnostics=dict(**stats, folder_bytes=used, completion=receipt))


def paired(left, right):
    check(not left.samefile(right), "same-root")
    first, second = assess(left), assess(right)
    check(canonical(left)[0] == canonical(right)[0], "changed-bytes")
    measures = [e.pop("diagnostics") for e in (first, second)]
    check(first == second, "independent-disagreement")
    return dict(**first, measurements=measures)
