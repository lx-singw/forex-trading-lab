"""Reconcile all 42 G3 records, cumulative assignments and the invented S27 tests."""

import ast
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import csv
from hashlib import sha256
from pathlib import Path
import runpy
import sqlite3
import sys
import unittest


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
S26 = "e3c8ecd702b9d48b41eecd39188bb18e04a603a57aad5b7e22375aaf4711195f"
SOURCE = "src/forex_demo_lab/program23/"
MODULES = ("panel", "history", "opportunities")
PREFIX = "program23.test_s27_"
TESTS = {"panel": 2, "routes": 2, "prefix": 8, "funnels": 7, "parity": 3,
         "isolation": 4, "history": 3, "cards": 3, "cash": 6}
DOCS = ("CONTRACT.md", "G3.md", "PREFIX.md", "FUNNELS.md", "LEDGERS.md",
        "accounts.csv", "coverage.csv", "verify.py")
FIXTURES = ("g3_ledger", "g3_tapes", "g3_common")


def check(ok, reason):
    if not ok:
        raise SystemExit("S27 verification failed: " + reason)


def inventory(path, expected=None):
    raw = path.read_bytes()
    check(path.resolve() == path and (expected is None or sha256(raw).hexdigest() == expected),
          "manifest " + path.name)
    names = set()
    for line in raw.decode().splitlines():
        stamp, name = line.split("  ")
        p = ROOT / name
        check(name not in names and p.resolve() == p and p.is_relative_to(ROOT) and p.is_file()
              and sha256(p.read_bytes()).hexdigest() == stamp, "changed or duplicate " + name)
        names.add(name)
    return names


def release():
    prior = HERE.parent / "s26"
    inventory(prior / "S26.sha256", S26)
    previous = runpy.run_path(str(prior / "verify.py"))
    previous["release"]()
    previous["inventory_checks"](previous["records"](prior / "archive.csv"))
    previous["availability"]()
    expected = {SOURCE + n + ".py" for n in MODULES}
    expected.update("tests/program23/test_s27_" + n + ".py" for n in TESTS)
    expected.update("tests/program23/" + n + ".py" for n in FIXTURES)
    expected.update("docs/strategy-program/s27/" + n for n in DOCS)
    check(inventory(HERE / "S27.sha256") == expected, "release inventory")
    deps = {*MODULES, "events", "balances", "challenger", "challengers", "evidence", "funding",
            "fingerprints", "sequence", "raid_peer", "breaker", "challenger_review", "comlucro",
            "expansion", "failure", "five_minute", "fourth", "inter_equity", "jea_a", "jea_b",
            "jea_d", "judas", "raid", "raid_review", "reconciliation", "silver", "turn", "turtle"}
    for module in MODULES:
        tree = ast.parse((ROOT / SOURCE / (module + ".py")).read_bytes())
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                if node.level:
                    refs = {node.module} if node.module else {n.name for n in node.names}
                    check(node.level == 1 and refs <= deps, "unexpected dependency")
                else:
                    check(node.module in {"fractions", "dataclasses"}, "unexpected library")
            elif isinstance(node, ast.Import):
                check(False, "unexpected import")
            elif isinstance(node, ast.Call):
                name = getattr(node.func, "id", "") or getattr(node.func, "attr", "")
                check(name not in {"open", "exec", "eval", "__import__", "connect", "order_send",
                                   "popen", "system", "load_extension"}, "unexpected capability")


def read(name):
    with (HERE.parent / name).open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file, strict=True))
    check(rows and all(None not in r and None not in r.values() for r in rows), name)
    return rows


def trace(names):
    all_cases = read("s04/entries.csv") + read("s04/shared.csv")
    cases = {r["case"]: r for r in all_cases}
    check(len(cases) == len(all_cases) == 356, "source case identity")
    future = [r for r in all_cases if r["sprint"] > "S27"]
    check(Counter(r["sprint"] for r in future) == {"S28": 11, "S29": 3, "S30": 9}
          and all(r["kind"] == "study" for r in future)
          and sum(len(r["variants"].split("|")) for r in future) == 87, "deferred study scope")
    due = [r for r in all_cases if r["sprint"] <= "S27"]
    check(Counter(r["kind"] for r in due) == dict(chart=60, entry=166, execution=85, study=22),
          "G3 scope")
    methods, seen = {}, set()
    for sprint in sorted({r["sprint"] for r in due}):
        current = [r for r in due if r["sprint"] == sprint]
        wanted = {f"{r['case']}/{i:02}": label for r in current
                  for i, label in enumerate(r["variants"].split("|"), 1)}
        if sprint == "S05":
            # S05 predates per-variant CSVs. Its S04 method replays both identity witnesses.
            check({r["case"] for r in current} == {"JEA/X03", "ICT/X16"} and len(wanted) == 6,
                  "identity assignments")
            rows = [dict(variant=k, obligation=v, test="cursor.CursorWitnesses.test_s04_delivery_traces")
                    for k, v in wanted.items()]
        else:
            rows = read(sprint.lower() + "/coverage.csv")
        check(len(rows) == len(wanted), "coverage count " + sprint)
        for row in rows:
            key = row["variant"]
            check(key not in seen and wanted.get(key) == row["obligation"], "assignment " + key)
            seen.add(key)
            module, cls, method = row["test"].split(".")
            file = ROOT / "tests/program23" / f"test_{sprint.lower()}_{module}.py"
            if file not in methods:
                tree = ast.parse(file.read_bytes())
                methods[file] = {(c.name, f.name) for c in tree.body if isinstance(c, ast.ClassDef)
                                 for f in c.body if isinstance(f, ast.FunctionDef)
                                 and f.name.startswith("test_")}
            check((cls, method) in methods[file], "missing method " + key)
            if sprint == "S27":
                check(PREFIX + row["test"] in names, "missing S27 result " + key)
        if sprint == "S27":
            check((len(current), len(rows)) == (21, 70), "S27 scope")
    check(len(seen) == 975, "cumulative assignments")
    print("333 cases / 975 variants due. 23 study cases / 87 variants remain for S28-30.")
    return cases


def accounts(names, cases):
    from forex_demo_lab.program23 import panel
    from forex_demo_lab.program23.prices import policy_spec

    archive = read("s26/archive.csv")
    eligible = {r["id"]: r for r in read("s03/coverage.csv") if r["scope"] == "core"}
    core = {r["id"]: r for r in archive if r["status"] == "BLOCKED"}
    definitions = {r["id"]: r for r in read("s02/adaptations.csv") if r["scope"] == "core"}
    rows = read("s27/accounts.csv")
    check(len(core) == 42 and set(core) == set(eligible) == set(definitions)
          and list(core) == [r["id"] for r in rows], "registry mismatch")
    for role, group in (("candidate", panel.CANDIDATES), ("matched", panel.MATCHES),
                        ("incumbent", panel.REFERENCES)):
        check(tuple(r["id"] for r in rows if r["role"] == role) == group, "dispatch " + role)
    check(set(panel.CORE) == core.keys() and panel.PROFILES == ("base", "adverse"), "cost cells")
    for r in rows:
        p = r["id"]
        a, d = core[p], definitions[p]
        check(all(r[k] == a[k] for k in ("role", "receipt", "parent"))
              and all(r[k] == d[k] for k in ("rules", "entry", "exit"))
              and r["review"] == "Q" and r["scope"] == "INVENTED_ONLY", "record " + p)
        if p != "CASH":
            spec = policy_spec(p)
            check((spec.entry, spec.room, spec.exit, spec.priority)
                  == tuple(d[k] for k in ("entry", "room", "exit", "waiting_attempt")), "terms " + p)
        if p in panel.REFERENCES:
            check(r["family"] == "reference" and PREFIX + r["challenge"] in names, "control " + p)
        else:
            parent = a["parent"] or p
            case = cases[r["challenge"]]
            check(case["scope"] == parent and r["receipt"] == case["sprint"]
                  and core[parent]["family"] == r["family"], "entry witness " + p)
        shared = int(p in panel.REFERENCES and p not in ("CASH", "C03"))
        active = 0 if p == "CASH" else 2 if p in ("ICT-C", "ICT-C+1h") else 1
        check((int(r["shared_entries"]), int(r["active_entries"])) == (shared, active), "count " + p)
    wider = read("s26/coverage.csv")
    check(len(wider) == 10 and {r["id"] for r in wider} ==
          {r["id"] for r in archive if r["status"] == "WITHHELD"}
          and all(r[k] == "WITHHELD" for r in wider
                  for k in ("dev_base", "dev_adverse", "val_base", "val_adverse")), "optional scope")
    questions = read("s01/questions.csv")
    check(len({r["id"] for r in questions}) == len(questions) == 57
          and all(r["candidate"] in panel.CANDIDATES and r["reference"] in core
                  for r in questions), "comparison slots")
    print("23 + 7 + 12 core accounts. Ten withheld. 57 questions unchanged.")


def flatten(suite):
    for test in suite:
        if isinstance(test, unittest.TestSuite):
            yield from flatten(test)
        else:
            yield test


def run_test(name):
    suite = unittest.defaultTestLoader.loadTestsFromName(name)
    check([t.id() for t in flatten(suite)] == [name], "test identity")
    result = unittest.TestResult()
    suite.run(result)
    for test, trace_text in result.errors + result.failures:
        print(test.id(), trace_text, file=sys.stderr)
    check(result.wasSuccessful() and not result.skipped and not result.expectedFailures
          and result.testsRun == 1, name)
    check(all(n == "forex_demo_lab.program23" or n.startswith("forex_demo_lab.program23.")
              for n in sys.modules if n.startswith("forex_demo_lab.")), "legacy import")
    print(name.removeprefix(PREFIX), "passed", flush=True)
    return name


def suite_names():
    queue = []
    for module, count in TESTS.items():
        suite = unittest.defaultTestLoader.loadTestsFromName(PREFIX + module)
        ids = [t.id() for t in flatten(suite)]
        check(len(set(ids)) == len(ids) == count and not set(ids).intersection(queue), module)
        queue.extend(ids)
    return queue


def main():
    check(sys.flags.isolated and sys.dont_write_bytecode, "invoke with -I -B")
    check(sys.platform == "linux" and sys.version_info[:3] == (3, 12, 3)
          and sqlite3.sqlite_version == "3.45.1", "unreviewed environment")
    release()
    sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tests")]
    queue = suite_names()
    accounts(queue, trace(queue))
    with ProcessPoolExecutor(max_workers=4) as pool:
        completed = list(pool.map(run_test, queue))
    check(completed == queue and len(completed) == 38, "incomplete results")
    print("S27 passed. 38 tests, 21 cases, 70 variants. Invented inputs only.")


if __name__ == "__main__":
    main()
