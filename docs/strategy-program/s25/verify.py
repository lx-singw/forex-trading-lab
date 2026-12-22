"""Verify S25 against frozen hourly challengers and the two voting accounts."""

import ast
from concurrent.futures import ProcessPoolExecutor
import csv
from dataclasses import asdict
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import runpy
import sqlite3
import sys
import unittest


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
S24 = "e3885e7e6eb16426f67894594e810f9e1b98594af809168a3cb24a7f5b5800c0"
BASE = "343f1a0ba6d7b2fafca901af1c6067751e9ae99a"
SOURCE = "src/forex_demo_lab/program23/"
MODULES = ("challengers", "challenger", "challenger_native", "challenger_replay", "challenger_review")
PREFIX = "program23.test_s25_"
TESTS = {"accounts": 11, "native": 7, "protection": 6, "replay": 4, "signals": 14}


def check(ok, reason):
    if not ok:
        raise SystemExit("S25 verification failed: " + reason)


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
    prior = HERE.parent / "s24"
    inventory(prior / "S24.sha256", S24)
    s24 = runpy.run_path(str(prior / "verify.py"))
    s24["release"]()
    expected = {SOURCE + name + ".py" for name in MODULES}
    expected.update("tests/program23/test_s25_" + name + ".py" for name in TESTS)
    expected.update(("tests/program23/challenger_tapes.py", "tests/program23/challenger_reference.py"))
    expected.update("docs/strategy-program/s25/" + name for name in
                    ("CONTRACT.md", "RECONCILIATION.md", "coverage.csv", "verify.py"))
    check(inventory(HERE / "S25.sha256") == expected, "inventory")
    deps = {*MODULES, "balances", "bars", "chart", "checkpoint", "control_replay", "controls",
            "cutoffs", "events", "evidence", "fingerprints", "funding", "grids", "hourly",
            "journal", "native_hour", "reconciliation", "sequence", "simulation", "sizing"}
    for name in MODULES:
        tree = ast.parse((ROOT / SOURCE / (name + ".py")).read_bytes())
        allowed = {"dataclasses", "fractions", "math"}
        if name == "challenger_replay":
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


def evidence():
    """Recompute both mirrored traces in every policy and cost cell."""
    from forex_demo_lab.program23.challenger_review import compare
    from forex_demo_lab.program23.challengers import POLICIES, VOTES
    from forex_demo_lab.program23.evidence import digest
    from forex_demo_lab.program23.reconciliation import Counts
    from program23.challenger_tapes import fixture
    from program23.test_s25_native import check_frozen

    core = tuple(r["id"] for r in records(HERE.parent / "s01/controls.csv") if r["kind"] == "core")
    check(core == ("CASH", "C00", *POLICIES) and len(core) == 12, "incumbent membership")
    terms = {r["id"]: r["rules"] for r in records(HERE.parent / "s02/adaptations.csv")}
    history = {r["id"]: r for r in records(HERE.parent / "s03/coverage.csv")}
    for policy in POLICIES:
        voting = policy in VOTES
        extra = "|votes" if voting else "|amend" if policy in ("C07", "C08") else ""
        check(terms[policy] == "common|hour|grid" + extra, "adaptation " + policy)
        version = ("115" if voting else "030" if policy in ("C07", "C08")
                   else "028" if policy in ("C05", "C06") else "008")
        for profile in ("base", "adverse"):
            for side in (1, -1):
                plan, tape = fixture(policy, profile, side=side)
                result = compare(plan, tape)
                archived = check_frozen(result, restart=True)
                first, second = result.pairs
                counts = Counts(1, 1, 0, 1, 0, 1, 1)
                check(result.observed == result.scheduled == 2 and len(tape) == 237
                      and len(archived.trades) == 1 and archived.trades[0]["side"] == side
                      and first.native_reading == first.decision.reading
                      and first.native_reading.side == side and second.native_reading.side == 0
                      and first.native.attempt.order == 230 and first.decision.bar.order == 231
                      and first.common.attempt.order == 233
                      and first.differences[0] == ("spread-floor" if voting and profile == "adverse"
                                                  else "timing"), "trace " + policy)
                check(history[policy]["dev_" + profile] == history[policy]["val_" + profile]
                      == "BLOCKED", "historical status")
                row = dict(policy=policy, profile=profile, side="buy" if side > 0 else "sell",
                           partition="invented", development="BLOCKED", validation="BLOCKED",
                           source=version, parity="matched_fixture", deliveries=len(tape),
                           scheduled=result.scheduled, observed=result.observed,
                           input_sha256=result.source_digest, plan_sha256=digest(plan),
                           signal=first.native_reading.reason, abstain=second.native_reading.reason,
                           first_change=first.differences[0], publication=first.decision.bar.order)
                for lane in ("native", "common"):
                    leg = getattr(first, lane)
                    check(result.counts(lane, side) == result.counts(lane) == counts
                          and result.counts(lane, -side).raw == 0
                          and leg.steps == (22 if profile == "base" else 21)
                          and leg.exit_kind == "target" and leg.exit_quote.order == 234
                          and leg.net == (F("42.46") if profile == "base" else F("39.90")),
                          "economics " + policy)
                    for k, v in asdict(result.counts(lane)).items():
                        row[lane + "_" + k] = v
                    row[lane + "_order"] = leg.attempt.order
                    for k in ("steps", "entry", "stop", "target", "margin", "mark", "exit_kind",
                              "gross", "fees", "carry", "net"):
                        row[lane + "_" + k] = getattr(leg, k)
                row["evidence_sha256"] = digest((result.pairs, result.daily_equity,
                                                  result.final.state, result.state))
                row["evidence"] = "test_s25_native.py#check_frozen"
                yield {key: str(value) for key, value in row.items()}


def coverage():
    expected = list(evidence())
    check(len(expected) == 40 and expected == records(HERE / "coverage.csv"), "paired trace evidence")
    print("20 invented cells, 40 mirrored traces, 40 blocked historical slots.", flush=True)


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
    from forex_demo_lab.program23.challenger_replay import REVISION
    from program23 import challenger_reference as ref
    check(REVISION == ("P23-S25/invented/v1", BASE, S24), "replay version")
    check(ref.BASE == BASE and len(ref.PINS) == 25, "archive identity")
    ref._definitions()
    print("25 frozen file bindings checked.", flush=True)
    with ProcessPoolExecutor(max_workers=4) as pool:
        checks = list(pool.map(run_module, TESTS.items()))
    check(len(set().union(*checks)) == sum(TESTS.values()), "test inventory")
    coverage()
    print("S25 passed.", sum(TESTS.values()), "tests plus coverage. Invented evidence only.")


if __name__ == "__main__":
    main()
