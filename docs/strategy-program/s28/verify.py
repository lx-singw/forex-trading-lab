"""Verify S28 on invented ledgers, frozen question IDs and the cumulative S04 assignments."""

import ast
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
import runpy
import sqlite3
import sys
import unittest


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
S27 = "90ca0e1b7d0bae9551a46d5494d00fd59fac28b35902336a6240ca2ae176fadd"
SOURCE = "src/forex_demo_lab/program23/"
MODULES = ("outcomes", "contrasts", "inference", "study", "illustration", "reporting")
PREFIX = "program23.test_s28_"
TESTS = {"outcomes": 13, "contrasts": 9, "inference": 8, "study": 9, "reporting": 5}
DOCS = ("CONTRACT.md", "INFERENCE.md", "OUTCOMES.md", "CONTRASTS.md", "coverage.csv",
        "verify.py", "preview.py")


def check(ok, reason):
    if not ok:
        raise SystemExit("S28 verification failed: " + reason)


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
    prior = HERE.parent / "s27"
    inventory(prior / "S27.sha256", S27)
    runpy.run_path(str(prior / "verify.py"))["release"]()
    expected = {SOURCE + n + ".py" for n in MODULES}
    expected.update("tests/program23/test_s28_" + n + ".py" for n in TESTS)
    expected.update("docs/strategy-program/s28/" + n for n in DOCS)
    check(inventory(HERE / "S28.sha256") == expected, "release inventory")
    deps = {*MODULES, "events", "balances", "evidence", "sizing", "panel"}
    standard = {"dataclasses", "datetime", "decimal", "fractions", "hashlib", "html", "itertools",
                "json", "math", "statistics", "struct"}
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
    future = [r for r in all_cases if r["sprint"] > "S28"]
    check(Counter(r["sprint"] for r in future) == {"S29": 3, "S30": 9}
          and all(r["kind"] == "study" for r in future)
          and sum(len(r["variants"].split("|")) for r in future) == 44, "deferred study scope")
    due = [r for r in all_cases if r["sprint"] <= "S28"]
    check(Counter(r["kind"] for r in due) == dict(chart=60, entry=166, execution=85, study=33),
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
            if sprint == "S28":
                check(PREFIX + row["test"] in names, "missing S28 result " + key)
        if sprint == "S28":
            check((len(current), len(rows)) == (11, 43), "S28 scope")
    check(len(seen) == 1018, "cumulative assignments")
    print("344 cases / 1,018 variants due. 12 study cases / 44 variants remain for S29-30.")
    return cases


def registry():
    from forex_demo_lab.program23 import study

    register = read("s01/questions.csv")
    questions = [(r["id"], r["candidate"], r["reference"]) for r in register]
    check(len(set(questions)) == 57 and questions == [(a + ">" + b, a, b)
                                                     for a, b in study.QUESTIONS], "questions")
    sources = read("s01/participants.csv")
    check(tuple(r["id"] for r in sources) == study.CANDIDATES
          and all(r["family"] == study.family_id(r["id"]) for r in sources), "membership")
    # S27's register prints incumbents before matches. Its dispatcher reverses
    # those two groups. Preserve every ID and the ordering within each role.
    accounts = read("s27/accounts.csv")
    dispatched = tuple(r["id"] for role in ("candidate", "matched", "incumbent")
                       for r in accounts if r["role"] == role)
    check(len(accounts) == 42 and dispatched == study.CORE
          and study.S27 == S27 and study.RULES == "P23-G0.1", "core receipt")
    check(tuple(r["id"] for r in read("s26/archive.csv") if r["status"] == "WITHHELD")
          == study.WITHHELD, "withheld receipt")
    print("42 core accounts, 10 withheld, 57 directed questions. Invented only.", flush=True)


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
    check(len(names) == 44, "incomplete results")
    print("S28 passed. 44 tests, 11 cases, 43 variants. G4 remains pending.")


if __name__ == "__main__":
    main()
