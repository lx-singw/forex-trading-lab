"""Verify TM-C block failures, competing retests and shared TM-B/C/D origins."""

import ast
from concurrent.futures import ProcessPoolExecutor
import csv
from hashlib import sha256
from pathlib import Path
import re
import runpy
import sqlite3
import sys
import unittest


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
S23 = "ac38b0bfba9a22a81d86a302de9ed348551af0aec9b522f78fd0ffcf4120e215"
SOURCE = "src/forex_demo_lab/program23/"
MODULES = ("failure", "failure_replay", "failure_review", "mayne_failure")
PREFIX = "program23.test_s24_"
TESTS = {"origins": 7, "replay": 3, "retest": 10, "rivals": 6, "chart": 10}


def check(ok, reason):
    if not ok:
        raise SystemExit("S24 verification failed: " + reason)


def inventory(path, expected=None):
    raw = path.read_bytes()
    check(path.resolve() == path and (expected is None or sha256(raw).hexdigest() == expected),
          "wrong manifest")
    rows = [line.split("  ") for line in raw.decode().splitlines()]
    names = {name for _, name in rows}
    check(len(names) == len(rows), "duplicate path")
    for stamp, name in rows:
        p = ROOT / name
        check(p.resolve() == p and p.is_file() and sha256(p.read_bytes()).hexdigest() == stamp,
              "changed " + name)
    return names


def release():
    prior = HERE.parent / "s23"
    inventory(prior / "S23.sha256", S23)
    s23 = runpy.run_path(str(prior / "verify.py"))
    s23["release"]()
    expected = {SOURCE + name + ".py" for name in MODULES}
    expected.update("tests/program23/test_s24_" + name + ".py" for name in TESTS)
    expected.update(("tests/program23/failure_tapes.py", "tests/program23/rival_tapes.py"))
    expected.update("docs/strategy-program/s24/" + name for name in
                    ("CONTRACT.md", "coverage.csv", "verify.py"))
    check(inventory(HERE / "S24.sha256") == expected, "inventory")
    s11 = runpy.run_path(str(HERE.parent / "s11/verify.py"))
    source = s11["pinned"](HERE.parent / "s01/sources.sha256", s11["S01"])
    pins = {path: stamp for stamp, path in
            (row.split("  ") for row in source.decode().splitlines())}
    for chapter in ("BENCHMARKS", "RULES", "EXECUTION", "STUDY", "VERIFICATION",
                    "WALKTHROUGH", "strategies/B", "strategies/C", "strategies/D"):
        file = f"docs/trader-mayne/{chapter}.md"
        s11["pinned"](ROOT / file, pins[file])
    deps = {*MODULES, "balances", "bars", "breaker_review", "chart", "checkpoint", "control_replay",
            "cutoffs", "events", "evidence", "expansion_review", "fingerprints", "five_minute",
            "five_review", "funding", "grids", "intents", "jea_a", "journal", "mayne_breaker",
            "mayne_map", "mayne_shift", "pilot", "pivots", "prices", "sequence", "simulation", "sizing"}
    for name in MODULES:
        tree = ast.parse((ROOT / SOURCE / (name + ".py")).read_bytes())
        allowed = {"dataclasses", "fractions"}
        if name == "failure_replay":
            allowed.update({"pathlib", "sqlite3"})
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.level:
                refs = [node.module] if node.module else [n.name for n in node.names]
                check(node.level == 1 and set(refs) <= deps, f"unexpected import in {name} {refs}")
            elif isinstance(node, (ast.Import, ast.ImportFrom)):
                refs = {node.module} if isinstance(node, ast.ImportFrom) else {a.name for a in node.names}
                check(refs <= allowed, "unexpected library")
            elif isinstance(node, ast.Call):
                target = getattr(node.func, "id", "") or getattr(node.func, "attr", "")
                check(target not in {"open", "exec", "eval", "order_send", "__import__", "connect",
                                     "system", "popen", "load_extension"}, "unexpected capability")


def records(path):
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file, strict=True))


def coverage(names):
    cases = [r for file in ("entries.csv", "shared.csv")
             for r in records(HERE.parent / "s04" / file) if r["sprint"] == "S24"]
    obligations = [(f"{r['case']}/{n:02}", label) for r in cases
                   for n, label in enumerate(r["variants"].split("|"), 1)]
    mapped = records(HERE / "coverage.csv")
    check(len(cases) == len({r["case"] for r in cases}) == 9 and len(obligations) == 20
          and all(r["check"] == "test" for r in cases), "S04 scope")
    check([(r["variant"], r["obligation"]) for r in mapped] == obligations, "S04 coverage")
    for r in mapped:
        case = r["variant"].split("/")[1].lower()
        check(PREFIX + r["test"] in names and ".test_" + case + "_" in r["test"],
              "unverified " + case)


def entry_map():
    """Audit every candidate's S04 entry links without executing historical code."""
    participants = records(HERE.parent / "s01/participants.csv")
    cases = records(HERE.parent / "s04/entries.csv")
    identities = {r["id"]: r["family"].lower() for r in participants}
    check(len(identities) == 23 and len(set(identities.values())) == 8
          and identities == {r["scope"]: r["topic"] for r in cases}
          and all(identities[r["scope"]] == r["topic"] for r in cases), "families")
    wanted = {f"{r['case']}/{i:02}": (r["sprint"], label) for r in cases
              for i, label in enumerate(r["variants"].split("|"), 1)}
    check(len(cases) == len({r["case"] for r in cases}) == 166 and len(wanted) == 407,
          "entry counts")
    seen, methods = set(), {}
    for number in range(11, 25):
        sprint = f"s{number}"
        for row in records(HERE.parent / sprint / "coverage.csv"):
            key = row["variant"]
            if key not in wanted:
                continue
            check(key not in seen and wanted[key] == (sprint.upper(), row["obligation"]),
                  "entry assignment " + key)
            seen.add(key)
            module, cls, method = row["test"].split(".")
            path = ROOT / "tests/program23" / f"test_{sprint}_{module}.py"
            if path not in methods:
                tree = ast.parse(path.read_bytes())
                methods[path] = {(c.name, f.name) for c in tree.body if isinstance(c, ast.ClassDef)
                                 for f in c.body if isinstance(f, ast.FunctionDef)
                                 and f.name.startswith("test_")}
            check((cls, method) in methods[path], "entry test " + key)
    check(seen == wanted.keys(), "incomplete entry links")
    print("23 candidates, 8 families, 166 entry cases and 407 variant links checked.")


def fixtures():
    """Bind labels, delivery counts and full input hashes to the worked examples."""
    from forex_demo_lab.program23.fingerprints import input_digest
    from program23 import failure_tapes as ft, rival_tapes as rt

    examples = [("Near target", ft.fixture(wide=False)),
                ("Wider sale", ft.fixture()), ("Reflected purchase", ft.fixture(short=False)),
                ("Ask stop", ft.fixture(outcome="stop")), ("Gap sale", ft.fixture(outcome="gap")),
                ("Expiry", ft.fixture(outcome="expiry")),
                ("Shared purchase origin", ft.fixture(children=True)),
                ("Shared sale origin", ft.fixture(children=True, short=False)),
                ("Lost retest", ft.fixture(children=True, outcome="miss")),
                ("Two origins", rt.fixture()), ("Reflected rivals", rt.fixture(buy=True)),
                ("Tied publication", rt.fixture(tied=True)),
                ("Room refusal", rt.fixture(narrow=True)),
                ("Occupied across midnight", rt.fixture(staggered=True))]
    contract = (HERE / "CONTRACT.md").read_text(encoding="utf-8")
    _, header, table = contract.partition("| Example | Deliveries | S05 input digest |")
    check(header and table.count(header) == 0, "input table")
    rows = re.findall(r"\| ([^|\n]+) \| (\d+) \| `([0-9a-f]{64})` \|", table)
    check(len(rows) == 14 and rows == [(label, str(len(t)), input_digest(t))
                                       for label, (_, t) in examples], "published inputs")


def run_module(item):
    module, count = item
    suite = unittest.defaultTestLoader.loadTestsFromName(PREFIX + module)
    names = {t.id() for t in flatten(suite)}
    result = unittest.TestResult()
    suite.run(result)
    for test, trace in result.errors + result.failures:
        print(test.id(), trace, file=sys.stderr)
    check(result.wasSuccessful() and not result.skipped and not result.expectedFailures
          and result.testsRun == len(names) == count, module + " checks")
    check(all(n == "forex_demo_lab.program23" or n.startswith("forex_demo_lab.program23.")
              for n in sys.modules if n.startswith("forex_demo_lab.")), "legacy import")
    print(module, count, "passed", flush=True)
    return names


def flatten(suite):
    for test in suite:
        if isinstance(test, unittest.TestSuite):
            yield from flatten(test)
        else:
            yield test


def main():
    check(sys.flags.isolated and sys.dont_write_bytecode, "invoke with -I -B")
    check(sys.platform == "linux" and sys.version_info[:3] == (3, 12, 3)
          and sqlite3.sqlite_version == "3.45.1", "unreviewed environment")
    release()
    sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tests")]
    from forex_demo_lab.program23.failure_replay import REVISION
    check(REVISION == ("P23-S24/invented/v1", "P23-G0.1", S23), "replay version")
    entry_map()
    fixtures()
    # Each worker owns its accounts. Only verified test IDs cross processes.
    with ProcessPoolExecutor(max_workers=4) as pool:
        names = set().union(*pool.map(run_module, TESTS.items()))
    coverage(names)
    print("S24 passed.", len(names), "tests, 9 cases, 20 variants. Invented evidence only.")


if __name__ == "__main__":
    main()
