"""S31. Reconcile the fixed GD decisions. No evidence loader or admission mode."""

from collections import Counter
import csv
from hashlib import sha256
import io
from pathlib import Path


HERE = Path(__file__).resolve().parent
PROGRAM = HERE.parent
SOURCES = {
    "s02": "f470f3d1f8175f84714adf8b2822f90c83e87126b8168330db7df68a91934664",
    "s03": "d98b22fbef908b70dbaba8ce491b037a5c33142c3fefc642eabe13702477fd5d",
    "s26": "6bf5c6acc03d6c3c807a06caf0006bfd7eb18f54df16dae3d02345c088afc2ae",
    "s27": "3011e6ddce17432a6974d330551cb22df68561188ca2a0da9be472618073163e",
    "history": "0ce759b7e8a1c1b2d60bfe4d68ae80432a3cbaab99005258e713baba6dc1bcb5",
}
FIELDS = ("id", "role", "partition", "profile", "status", "blocker", "basis", "grids", "clock",
          "peer", "history", "risk", "exit", "marks", "reduced")
EXITS = {"split": "split + terminal", "full": "full + terminal", "none": "marks only",
         "NY16": "16:00-16:15 NY", "London16": "16:00-16:15 London"}
PARTITIONS = {"development": "dev", "validation": "val"}
PROFILES = ("base", "adverse")


def _require(condition, reason):
    if not condition:
        raise ValueError(reason)


def _read(path, source=None):
    _require(path.resolve() == path and path.is_file() and path.stat().st_nlink == 1,
             "unsafe-account-source")
    data = path.read_bytes()
    if source:
        _require(sha256(data).hexdigest() == SOURCES[source], "account-source-revision")
    return data.decode("utf-8")


def _registry(sprint, filename):
    records = csv.DictReader(io.StringIO(_read(PROGRAM / sprint / filename, sprint)), strict=True)
    return {record["id"]: record for record in records}


def _history_key(policy, role):
    if role == "incumbent":
        return "CASH" if policy == "CASH" else "HOURLY"
    if policy in ("TM-E", "TM-E0"):
        return "TM_LONDON"
    return policy.split("-")[0]


def _obligations():
    """Crosswalk by canonical ID. S27 dispatch and S03 coverage order differ."""
    definitions = _registry("s02", "adaptations.csv")
    previous = _registry("s03", "coverage.csv")
    extra = _registry("s26", "coverage.csv")
    core = _registry("s27", "accounts.csv")
    _read(PROGRAM.parents[1] / "src/forex_demo_lab/program23/history.py", "history")
    _require(len(previous) == 52 and len(extra) == 10
             and set(previous) == set(definitions) == set(core) | set(extra)
             and not set(core) & set(extra)
             and Counter(a["role"] for a in core.values()) ==
             {"candidate": 23, "incumbent": 12, "matched": 7}, "account-roster")
    for policy, old in previous.items():
        definition = definitions[policy]
        peer = policy == "ICT-H"
        _require(old["instrument"] == "EURUSD" and old["scope"] == definition["scope"]
                 and old["direct_peer"] == ("GBPUSD" if peer else ""), "account-dependencies")
        if policy in core:
            record = core[policy]
            role = record["role"]
            _require(record["scope"] == "INVENTED_ONLY" and old["scope"] == "core"
                     and definition["kind"] == ("core" if role == "incumbent" else role)
                     and all(record[k] == definition[k] for k in ("parent", "entry", "exit", "rules"))
                     and old["exit"] == EXITS[record["exit"]], "core-definition")
            status = "BLOCKED"
            grids = old["grids"]
            history = _history_key(policy, role)
            risk = "flat" if policy == "CASH" else "UTC"
        else:
            record = extra[policy]
            role = "conditional"
            _require(definition["kind"] == "optional" and definition["rules"] == "defer"
                     and old["scope"] == "withheld" and old["basis"] == record["basis"] == "midpoint"
                     and old["clock"] == record["clock"] and old["grids"] == record["s03_grids"]
                     and record["parity"] == "COMPONENT_ONLY"
                     and record["development_gate"] == "GD_PENDING", "conditional-definition")
            status = "WITHHELD"
            grids = record["dependencies"]
            history = record["history"]
            risk = "native+UTC"
        for partition, short in PARTITIONS.items():
            blocker = "NO_SCOPE" if partition == "development" else "NO_SEAL"
            if policy in extra:
                blocker = "COMPONENT_ONLY"
            for profile in PROFILES:
                key = f"{short}_{profile}"
                _require(old[key] == status and (policy in core or record[key] == status),
                         "prior-disposition")
                yield (policy, role, partition, profile, status, blocker, old["basis"], grids,
                       old["clock"], "GBPUSD_M5" if peer else "none", history, risk,
                       old["exit"], "UTC", "NO")


def _reconcile(content):
    rows = csv.reader(io.StringIO(content, newline=""), strict=True)
    _require(tuple(next(rows, ())) == FIELDS, "account-schema")
    expected = tuple(_obligations())
    cells = tuple(map(tuple, rows))
    _require(len(cells) == len(expected) == 208, "account-cell-count")
    for n, (actual, required) in enumerate(zip(cells, expected), 2):
        _require(len(actual) == len(FIELDS), "account-cell-width")
        for field, item, wanted in zip(FIELDS, actual, required):
            _require(item == wanted, f"account-line-{n}-{field}")
    decisions = [dict(zip(FIELDS, row)) for row in cells]
    totals = Counter(r["status"] for r in decisions)
    return {
        "policies": len({r["id"] for r in decisions}),
        "core": len({r["id"] for r in decisions if r["role"] != "conditional"}),
        "conditional": len({r["id"] for r in decisions if r["role"] == "conditional"}),
        "cells": len(cells), "blocked": totals["BLOCKED"], "withheld": totals["WITHHELD"],
        "direct_peer_cells": sum(r["peer"] == "GBPUSD_M5" for r in decisions),
        "admitted": totals["ADMITTED"],
        "reduced_approvals": sum(r["reduced"] != "NO" for r in decisions),
        "partitions": {p: dict(Counter(r["status"] for r in decisions if r["partition"] == p))
                       for p in PARTITIONS},
    }


def check():
    """Check only the authored register and fixed local protocol metadata."""
    return _reconcile(_read(HERE / "cells.csv"))
