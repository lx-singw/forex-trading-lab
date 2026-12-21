"""Verify S05 release files, inherited witness pins and the isolated input suite."""

import ast
import csv
from hashlib import sha256
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PROGRAM = "src/forex_demo_lab/program23/"
MODULES = ("__init__", "__main__", "events", "fingerprints", "runs", "sequence")
TESTS = ("boundary", "cursor", "demo", "inputs", "watermarks")
EXPECTED = {PROGRAM + m + ".py" for m in MODULES}
EXPECTED.update("tests/program23/test_s05_" + m + ".py" for m in TESTS)
EXPECTED.update(("docs/strategy-program/s05/verify.py", "docs/strategy-program/s05/CONTRACT.md"))

# Only these existing modules are needed to compare against the independent
# timing witnesses. Check the entire S04 assignment table before loading tests.
S04 = "675c10e0d5db61bff277b59e7582297f458c49b3da3043b84819caa7a9347ef4"
PARENT = "5161ea257431a0b75b09e6c76721a27dbe02a2d740ab06d1164a80321bdfbff2"


def check(ok, reason):
    if not ok:
        raise SystemExit("S05 verification failed: " + reason)


def pinned(name, expected):
    path = ROOT / name
    check(path.resolve() == path and path.is_file(), "invalid reviewed file")
    raw = path.read_bytes()
    check(sha256(raw).hexdigest() == expected, f"changed {name}")
    return raw


def check_imports(raw):
    # Review aid, not a sandbox. The run-boundary tests also trap I/O attempts.
    allowed = {"bisect", "dataclasses", "enum", "hashlib", "json", "sys", "typing"}
    for node in ast.walk(ast.parse(raw)):
        if isinstance(node, ast.Import):
            check(all(module.name in allowed for module in node.names), "runtime dependency")
        elif isinstance(node, ast.ImportFrom):
            check((node.level == 0 and node.module in allowed) or
                  (node.level == 1 and node.module in MODULES), "runtime dependency")
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            check(node.func.id not in {"open", "__import__", "exec", "eval", "compile"},
                  "payload access or dynamic code")


def release():
    remaining = EXPECTED.copy()
    for line in (HERE / "S05.sha256").read_text(encoding="utf-8").splitlines():
        digest, name = line.split("  ")
        check(name in remaining, "unexpected or duplicate binding")
        remaining.remove(name)
        raw = pinned(name, digest)
        if name.startswith(PROGRAM):
            check_imports(raw)
    check(not remaining, "incomplete release")
    pinned("src/forex_demo_lab/__init__.py", PARENT)
    previous = pinned("docs/strategy-program/s04/S04.sha256", S04)
    pins = {name: value for value, name in
            (line.split("  ") for line in previous.decode().splitlines())}
    for module in ("__init__", "harness", "ledgers", "timing"):
        name = f"tests/program23/{module}.py"
        pinned(name, pins[name])
    table = "docs/strategy-program/s04/shared.csv"
    rows = csv.DictReader(pinned(table, pins[table]).decode().splitlines(), strict=True)
    scope = {r["case"]: len(r["variants"].split("|")) for r in rows if r["sprint"] == "S05"}
    check(scope == {"JEA/X03": 4, "ICT/X16": 2}, "S04 assignment mismatch")


def main():
    release()
    sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tests")]
    from forex_demo_lab.program23 import manifest, replay

    names = [f"program23.test_s05_{module}" for module in TESTS]
    suite = unittest.defaultTestLoader.loadTestsFromNames(names)
    outcome = unittest.TextTestRunner().run(suite)
    check(outcome.wasSuccessful() and not outcome.skipped and outcome.testsRun == 41,
          "missing, skipped or failed checks")
    check(all(name == "forex_demo_lab.program23" or name.startswith("forex_demo_lab.program23.")
              for name in sys.modules if name.startswith("forex_demo_lab.")), "legacy import")
    receipt = replay(manifest())
    print("S04 cursor witnesses matched for JEA/X03 and ICT/X16.")
    print(f"Invented replay: {receipt.count} accepted, {receipt.redeliveries} inert redelivery, "
          f"paired finality before {receipt.final_before_ms} ms.")
    print("Run fingerprint:", receipt.run_digest)


if __name__ == "__main__":
    main()
