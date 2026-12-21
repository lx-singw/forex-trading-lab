"""Offline G0 definition checks. No strategy imports, feed, order or chart replay."""

import csv
import hashlib
import io
import itertools
import json
import math
import os
import re
import subprocess
import sys
from collections import Counter
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
S01 = "a3c7b41c0f652fd8722a68990abaa19d7e0f5de2"
SOURCE = "77e7d6a7fde1f77d762700aa872e0bbdb05fd335"


def check(condition, name):
    if not condition:
        raise ValueError(name)


def blob(revision, path):
    return subprocess.check_output(
        ["git", "--no-replace-objects", "cat-file", "blob", f"{revision}:{path}"],
        cwd=HERE.parents[2], env={**os.environ, "GIT_NO_LAZY_FETCH": "1"},
    )


def inventory(name):
    path = f"docs/strategy-program/s01/{name}.csv"
    data = blob(S01, path)
    check((HERE.parent / "s01" / (name + ".csv")).read_bytes() == data, path)
    return list(csv.DictReader(io.StringIO(data.decode()), strict=True))


def verify_ledger():
    candidates = {r["id"]: r for r in inventory("participants")}
    controls = {r["id"]: r for r in inventory("controls")}
    with (HERE / "adaptations.csv").open(encoding="utf8", newline="") as f:
        rows = list(csv.DictReader(f, strict=True))
    ids = {r["id"] for r in rows}
    check(len(ids) == len(rows) == 52 and ids == candidates.keys() | controls.keys(), "IDs")
    for row in rows:
        key = row["id"]
        spec = controls.get(key, {"parent": "", "kind": "candidate"})
        kind, parent = spec["kind"], spec["parent"]
        check((row["kind"], row["parent"]) == (kind, parent), f"parent {key}")
        target = parent or key
        family = target.split("-")[0]
        if kind == "optional":
            expected = ["withheld", "native"] + ["withheld"] * 5 + ["defer"]
        elif key == "CASH":
            expected = ["core", "flat", "pre"] + ["none"] * 4 + ["cash"]
        elif kind == "core":
            tags = "common|hour|grid"
            if key in ("C07", "C08"):
                tags += "|amend"
            if key in ("AGREE2", "UNANIMOUS"):
                tags += "|votes"
            expected = ["core", "native", "pre", "attempt-first", "market", "fixed2", "full", tags]
        else:
            day = "post" if family == "ICT" else "pre"
            timing = "publish-first" if family in ("CL", "JEA") else "attempt-first"
            room = "ge3" if family == "IE" or target == "JEA-D" else "ge2"
            exit_rule = {"CL": "split", "ICT": "NY16"}.get(family, "full")
            tags = "common|day" if day == "post" else "common"
            if key == "ICT-H":
                tags += "|H08"
            if parent:
                tags += "|match"
            expected = ["core", day, "pre", timing, candidates[target]["order"].lower(),
                        "gt2" if family == "CL" else room,
                        "London16" if target == "TM-E" else exit_rule, tags]
        fields = "scope source_day common_day waiting_attempt entry room exit rules"
        check([row[k] for k in fields.split()] == expected, f"adaptation {key}")

    modes = Counter(r["waiting_attempt"] for r in rows)
    check(modes == {"publish-first": 7, "attempt-first": 34, "none": 1, "withheld": 10},
          "priority scope")
    core = [r["id"] for r in rows if r["scope"] == "core"]
    cells = set(itertools.product(core, ("base", "adverse"), ("development", "validation")))
    check(len(core) == 42 and len(cells) == 168, "core cells")

    comparisons = {f"{key}>{ref}" for key in candidates for ref in ("CASH", "C00")}
    comparisons.update({"JEA-B>JEA-A", "IE-A>IE-S", "IE-B>IE-A", "IE-C>IE-A",
                        "TM-B>TM-B50", "TM-E>TM-E0", "ICT-A>ICT-A0",
                        "ICT-B>ICT-B50-ICT", "ICT-C>ICT-C+1h", "ICT-G>ICT-G-return",
                        "ICT-H>ICT-A"})
    questions = inventory("questions")
    check(len(questions) == len(comparisons) == 57 and
          {r["id"] for r in questions} == comparisons, "57 directions")
    for r in questions:
        a, b = r["candidate"], r["reference"]
        check(a in candidates and b in core and r["id"] == a + ">" + b, r["id"])


def verify_numbers():
    # Exact arithmetic on the specified inputs, independent of implementation.
    for suffix, fee, slip, debits, day_one, lots, end in [
        ("", 7, 2, (3, F("1.5")), "23.80", [19, 20], ["10087.92", "10117.60"]),
        ("-adverse", 10, 5, (6, 3), "24.64", [19, 19], ["10086.51", "10111.15"]),
    ]:
        terms = json.loads(blob(SOURCE, f"config/tick-pilot-003{suffix}.json"), parse_float=F)
        check(terms["commission_per_lot_round_turn"] == fee and
              terms["slippage_pips"] * 10 == slip and terms["triple_swap_weekday"] == 2 and
              (-terms["swap_long_per_lot"], -terms["swap_short_per_lot"]) == debits, "003 costs")
        check(terms["risk_fraction"] == F(1, 400) and terms["daily_loss_fraction"] == F(1, 100)
              and terms["lot_min"] == terms["lot_step"] == F(1, 100)
              and terms["initial_equity"] == 10000, "funding")
        check(3 * debits[0] * F("0.11") == (F("1.98") if suffix else F("0.99")), "R03")
        tuesday_cost = 1340 - 1179 + slip + fee
        steps = 2500 // tuesday_cost
        loss = F(steps * tuesday_cost, 100)
        check(steps == 14 and loss == F(day_one), "H08 Tuesday")
        opening = [10000 - loss, F(10000)]
        risk = 1305 - 1189 + slip + fee
        sizes = [w * F(1, 400) * 100 // risk for w in opening]
        check(sizes == lots, "H08 Wednesday sizing")
        closing = [w + F(n * (1900 - 1305 - fee), 100) for w, n in zip(opening, sizes)]
        check(closing == list(map(F, end)), "H08 Wednesday settlement")
    check(F("24.9405") < F(2486 + 2 + 7, 100) <= 25, "H08 minimum")
    for fee, mark in [(10, 9895), (F("1.89"), 9899)]:
        check(F(99, 100) * (10000 - fee) < mark <= 9900, "R01/R02")
    check(F("0.21") * 3 * 3 == F("1.89"), "Wednesday debit")
    check([100 * room // 180 for room in (6, 1, 0)] == [3, 0, 0] and
          F(10010, 400) == F("25.025"), "R04")
    check(10000 - F("0.10") * F("1.50") == F("9999.85"), "R05")
    check([math.ceil(F(n, 7)) for n in (700, 701)] == [100, 101] and
          math.ceil(2 + 7 + F("1.5")) == 11, "hourly grid")
    check([970 - u for u in (2, 5)] == [968, 965], "P02")
    check([1109 + u for u in (2, 5)] == [1111, 1114], "P04")
    check(min(50 * 60 + 900, 3600) == 45 * 60 + 900 == 3600, "P11")


def main():
    remaining = {"DEFINITIONS.md", "PRIORITY.md", "H08.md", "adaptations.csv", "verify.py"}
    for line in (HERE / "G0.sha256").read_text(encoding="utf8").splitlines():
        expected, name = line.split("  ")
        check(name in remaining, f"duplicate or unexpected file {name}")
        remaining.remove(name)
        path = HERE / name
        check(path.parent == HERE and not path.is_symlink() and
              hashlib.sha256(path.read_bytes()).hexdigest() == expected, name)
    check(not remaining, f"incomplete definition manifest {sorted(remaining)}")
    verify_ledger()
    verify_numbers()
    for file, prefix, count in [("DEFINITIONS.md", "R", 6), ("PRIORITY.md", "P", 12)]:
        text = (HERE / file).read_text(encoding="utf8")
        labels = re.findall(r"^\| (" + prefix + r"\d\d) \|", text, re.M)
        check(labels == [f"{prefix}{i:02d}" for i in range(1, count + 1)], file)
    print("G0 definitions verified: 42 core, 10 withheld, 168 core cells, 57 directed questions.")
    print("6 rollover and 12 priority records indexed. Selected arithmetic and H08 both costs passed.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, csv.Error, subprocess.CalledProcessError) as exc:
        sys.exit(f"G0 check failed: {exc}")
