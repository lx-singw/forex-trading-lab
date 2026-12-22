"""Verify the S30 acceptance tools. Run reproduce.py for the full G4 decision inputs."""

import ast
from collections import Counter
import csv
from hashlib import sha256
import os
from pathlib import Path
import runpy
import sys
import unittest


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
S29 = "20f7feb8f4e7cd5b4b58e298a4ebec523e4355239b1854cd21d7fc8bcf76f523"
PROTOCOL = "8dbea46ef941b0f7328682711a987ae18665facc5cf9b66613ee4e325fa0a889"
COUNTS = {"boundary": 13, "faults": 9, "independent": 6, "publication": 5, "repeat": 7}
PREFIX = "program23.test_s30_"
FILES = ("BOUNDARY.md", "FAULTS.md", "INDEPENDENT.md", "PROTOCOL.md", "REHEARSAL.md",
         "coverage.csv", "independent.py", "money.py", "review.py", "witness.py",
         "reproduce.py", "verify.py")


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def names():
    return ({f"docs/strategy-program/s30/{n}" for n in FILES}
            | {f"tests/program23/test_s30_{k}.py" for k in COUNTS}
            | {"src/forex_demo_lab/program23/eligibility.py"})


def release():
    check(sys.flags.isolated and sys.dont_write_bytecode, "use -I -B")
    check(sys.platform == "linux" and os.uname().machine == "x86_64", "unreviewed-architecture")
    previous = HERE.parent / "s29"
    check(sha256((previous / "S29.sha256").read_bytes()).hexdigest() == S29, "prior")
    records = (HERE / "S30.sha256").read_bytes()
    inventory = []
    for key in sorted(names()):
        p = ROOT / key
        check(p.is_file() and p.resolve() == p, "unsafe-source")
        inventory.append(f"{sha256(p.read_bytes()).hexdigest()}  {key}\n")
    check("".join(inventory).encode() == records, "candidate-changed")
    check(sha256((HERE / "PROTOCOL.md").read_bytes()).hexdigest() == PROTOCOL, "protocol")
    prior = runpy.run_path(str(previous / "verify.py"))
    prior["environment"]()
    check(not any(n.startswith("forex_demo_lab.") for n in sys.modules), "early-import")
    allowed = {"csv", "collections", "datetime", "fractions", "hashlib", "itertools", "json",
               "os", "pathlib", "stat", "typing", "independent", "money"}
    for file in ("money.py", "review.py", "witness.py", "independent.py"):
        for node in ast.walk(ast.parse((HERE / file).read_bytes())):
            if isinstance(node, ast.Import):
                check(all(a.name in allowed for a in node.names), "unexpected-import")
            if isinstance(node, ast.ImportFrom):
                check(not node.level and node.module in allowed, "unexpected-review-dependency")
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                check(node.func.id not in ("eval", "exec", "__import__"), "dynamic-review-import")
    tree = ast.parse((ROOT / "src/forex_demo_lab/program23/eligibility.py").read_bytes())
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            check((node.level == 1 and node.module in
                   ("balances", "events", "evidence", "history", "panel"))
                  or (not node.level and node.module == "dataclasses"), "eligibility-dependency")
        if isinstance(node, ast.Call):
            f = getattr(node.func, "id", "") or getattr(node.func, "attr", "")
            check(f not in {"open", "connect", "exec", "eval", "__import__", "order_send",
                            "load_extension", "system", "popen"}, "unexpected-capability")
        check(not isinstance(node, ast.Import), "unexpected-import")
    return prior


def csv_rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, strict=True))


def trace(prior, passed):
    # S29 checks every earlier variant against S04 and the registered test method.
    registered = prior["trace"]({prior["PREFIX"] + row["test"]
                                  for row in csv_rows(HERE.parent / "s29/coverage.csv")})
    due = {name: row for name, row in registered.items() if row["sprint"] == "S30"}
    check(set(due) == {"CL/V05", "CL/V07", "JEA/V05", "JEA/V08", "IE/V06", "TM/V04",
                       "ICT/V06", "ICT/V11", "ICT/V12"}, "cases")
    wanted = {f"{name}/{i:02}": variant for name, row in due.items()
              for i, variant in enumerate(row["variants"].split("|"), 1)}
    rows = csv_rows(HERE / "coverage.csv")
    check(len(rows) == len(wanted) == 33 and all(set(r) == {"variant", "obligation", "test"}
                                                 for r in rows), "coverage-count")
    check({r["variant"]: r["obligation"] for r in rows} == wanted
          and all(PREFIX + r["test"] in passed for r in rows), "missing-obligation")
    check(len(registered) == 356
          and sum(len(r["variants"].split("|")) for r in registered.values()) == 1062
          and Counter(r["kind"] for r in registered.values())
          == dict(entry=166, chart=60, execution=85, study=45), "total")
    print("S30 closes the remaining 9 cases and 33 variants in that assignment index.")
    print("356 cases and 1,062 variants mapped. Both full verification histories are required.")


def main():
    check(len(sys.argv) == 1, "no arguments")
    prior = release()
    sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tests")]
    prior["registry"]()
    passed = set()
    for module, expected in COUNTS.items():
        tests = unittest.defaultTestLoader.loadTestsFromName(PREFIX + module)
        ids = {case.id() for case in prior["flatten"](tests)}
        check(len(ids) == expected and not ids.intersection(passed), "wrong-tests")
        result = unittest.TextTestRunner(verbosity=2).run(tests)
        check(result.wasSuccessful() and not result.skipped and not result.expectedFailures
              and not result.unexpectedSuccesses and result.testsRun == expected, "test-failed")
        passed.update(ids)
    check(len(passed) == 40, "test-count")
    check(all(n == "forex_demo_lab.program23" or n.startswith("forex_demo_lab.program23.")
              for n in sys.modules if n.startswith("forex_demo_lab.")), "parked-dependency")
    trace(prior, passed)
    print("S30 verifier passed. 40 checks. Clean pair and reviewer decision required for G4.")


if __name__ == "__main__":
    main()
