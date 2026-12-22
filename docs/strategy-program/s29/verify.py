"""Verify S29 artificial workers, sealed inputs, audit and assigned S04 cases."""

import ast
from collections import Counter
import csv
from contextlib import redirect_stdout
from io import StringIO
from hashlib import sha256
from pathlib import Path
import runpy
import sqlite3
import sys
import unittest


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
S28 = "4ec7fbfefdb64b660bd6056d1c2edf5ef4ee31caeef4993669ee9fd1a8633efc"
SOURCE = "src/forex_demo_lab/program23/"
MODULES = ("rehearsal", "settled", "shards", "matrix", "batch")
PREFIX = "program23.test_s29_"
TESTS = {"access": 12, "dispatch": 7, "matrix": 10, "settled": 6, "rehearsal": 6}
DOCS = ("CONTRACT.md", "ACCESS.md", "MATRIX.md", "CAPACITY.md", "SETTLED.md", "coverage.csv",
        "verify.py", "guard.py", "worker.py", "dispatch.py", "export.py", "capacity.py",
        "retrace.py", "run.py", "expected.sha256")


def check(ok, reason):
    if not ok:
        raise SystemExit("S29 verification failed: " + reason)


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
    prior = HERE.parent / "s28"
    inventory(prior / "S28.sha256", S28)
    with redirect_stdout(StringIO()):
        runpy.run_path(str(prior / "verify.py"))["release"]()
    expected = {SOURCE + n + ".py" for n in MODULES}
    expected.update("tests/program23/test_s29_" + n + ".py" for n in TESTS)
    expected.update("docs/strategy-program/s29/" + n for n in DOCS)
    check(inventory(HERE / "S29.sha256") == expected, "release inventory")
    deps = {*MODULES, "events", "balances", "evidence", "sizing", "panel", "reporting", "study",
            "outcomes", "intents", "civil", "cutoffs", "hourly", "jea_a", "raid_peer", "fingerprints"}
    standard = {"dataclasses", "datetime", "fractions", "hashlib", "itertools", "json"}
    for module in MODULES:
        tree = ast.parse((ROOT / SOURCE / (module + ".py")).read_bytes())
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                if node.level:
                    refs = {node.module} if node.module else {n.name for n in node.names}
                    check(node.level == 1 and refs <= deps, "unexpected dependency")
                else:
                    check(node.module in standard, "unexpected library")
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
    future = [r for r in all_cases if r["sprint"] > "S29"]
    check(Counter(r["sprint"] for r in future) == {"S30": 9}
          and all(r["kind"] == "study" for r in future)
          and sum(len(r["variants"].split("|")) for r in future) == 33, "deferred study scope")
    due = [r for r in all_cases if r["sprint"] <= "S29"]
    check(Counter(r["kind"] for r in due) == dict(chart=60, entry=166, execution=85, study=36),
          "due scope")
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
            if sprint == "S29":
                check(PREFIX + row["test"] in names, "missing S29 result " + key)
        if sprint == "S29":
            check((len(current), len(rows)) == (3, 11), "S29 scope")
    check(len(seen) == 1029, "cumulative assignments")
    print("347 cases / 1,029 variants due. Nine study cases / 33 variants remain for S30.")
    return cases


def registry():
    from forex_demo_lab.program23 import batch, rehearsal

    runpy.run_path(str(HERE.parent / "s28" / "verify.py"))["registry"]()
    check(rehearsal.PRIOR == S28 and len(batch.JOBS) == 6, "scope")
    check(tuple(r["id"] for r in read("s27/accounts.csv") if r["role"] == "candidate")
          == rehearsal.panel.CANDIDATES, "dispatch")
    check(len(set(rehearsal.KEYS)) == 84, "duplicate core cell")
    for scope in rehearsal.SCOPES:
        calls = [rehearsal.permit(scope.partition, kind) for kind in rehearsal.LAYOUTS]
        check(Counter(calls[0].keys) == Counter(calls[1].keys + calls[2].keys), "shard inventory")
    print("Two artificial partitions. 168 core cells, 40 withheld, two execution layouts.")


def flatten(suite):
    for test in suite:
        if isinstance(test, unittest.TestSuite):
            yield from flatten(test)
        else:
            yield test


def environment():
    check(sys.flags.isolated and sys.dont_write_bytecode, "invoke with -I -B")
    check(sys.platform == "linux" and sys.version_info[:3] == (3, 12, 3)
          and sqlite3.sqlite_version == "3.45.1", "unreviewed environment")
    release()


def main():
    check(len(sys.argv) == 1, "no arguments")
    environment()
    sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tests")]
    registry()
    names = []
    for module, count in TESTS.items():
        suite = unittest.defaultTestLoader.loadTestsFromName(PREFIX + module)
        ids = [t.id() for t in flatten(suite)]
        check(len(set(ids)) == len(ids) == count and not set(names).intersection(ids), module)
        result = unittest.TextTestRunner(verbosity=1).run(suite)
        check(result.wasSuccessful() and not result.skipped and not result.expectedFailures
              and result.testsRun == count, "test results " + module)
        names.extend(ids)
        print(module, count, "passed", flush=True)
    check(all(n == "forex_demo_lab.program23" or n.startswith("forex_demo_lab.program23.")
              for n in sys.modules if n.startswith("forex_demo_lab.")), "legacy import")
    trace(names)
    check(len(names) == 41, "incomplete results")
    print("S29 passed. 41 tests, three cases, 11 variants. Run run.py for the complete rehearsal.")


if __name__ == "__main__":
    main()
