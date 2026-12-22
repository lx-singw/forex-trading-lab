"""Reproduce the S31 metadata review and print its sanitized JSON decision."""

from contextlib import redirect_stdout
from hashlib import sha256
import io
import json
from pathlib import Path
import runpy
import sys
import unittest


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PRIOR = {
    "s03/S03.sha256": "a56eccd62106f128d559616faa32ef0884eda60ee556a0c4d152a988b9c9ac41",
    "s26/S26.sha256": "e3c8ecd702b9d48b41eecd39188bb18e04a603a57aad5b7e22375aaf4711195f",
    "s30/G4.sha256": "33588f1f0e269667051028ad019701c9d0eee7abe469ef5b003813f1976668cd",
    "s30/S30.sha256": "8644e88331a3d075f22888cbd999430b2d7109d8ea6a425e288612d29d6bb1d0",
}
FILES = ("ACCOUNTS.md", "CUSTODY.md", "EXPOSURE.md", "QUALITY.md", "accounts.py",
         "admission.py", "cells.csv", "exposure.py", "proofs.csv", "quality.py",
         "routes.csv", "verify.py")
TESTS = dict(accounts=12, exposure=10, gate=11, quality=12)


def check(ok, why):
    if not ok:
        raise ValueError(why)


def read(path):
    check(path.resolve() == path and path.is_file() and path.stat().st_nlink == 1,
          "unsafe-dependency")
    return path.read_bytes()


def verify_index(label, paths):
    expected = "".join(f"{sha256(read(p)).hexdigest()}  {p.relative_to(ROOT)}\n"
                       for p in sorted(paths))
    check(read(HERE / label) == expected.encode(), "changed-index-" + label)


def release():
    check(sys.flags.isolated and sys.dont_write_bytecode, "use -I -B")
    paths = [HERE / name for name in FILES]
    paths.extend(ROOT / f"tests/program23/test_s31_{suffix}.py" for suffix in TESTS)
    verify_index("S31.sha256", paths)
    for name, digest in PRIOR.items():
        check(sha256(read(HERE.parent / name)).hexdigest() == digest, "prior-index")
    # Only pinned indexes supply paths. S03 uses local names. No evidence links followed.
    for name in PRIOR:
        index = HERE.parent / name
        base = index.parent if name.startswith("s03/") else ROOT
        for entry in read(index).decode().splitlines():
            stamp, relative = entry.split("  ")
            check(sha256(read(base / relative)).hexdigest() == stamp, "prior-revision")
    return runpy.run_path(str(HERE.parent / "s30/verify.py"))["release"]()


def run():
    with redirect_stdout(sys.stderr):
        previous = release()
        sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tests")]
        previous["registry"]()
        passing = set()
        for suffix, count in TESTS.items():
            module = "program23.test_s31_" + suffix
            cases = unittest.defaultTestLoader.loadTestsFromName(module)
            names = {t.id() for t in previous["flatten"](cases)}
            check(len(names) == count and not passing.intersection(names)
                  and all(n.startswith(module + ".") for n in names), "test-inventory")
            result = unittest.TextTestRunner().run(cases)
            check(result.wasSuccessful() and not result.skipped and not result.expectedFailures
                  and result.testsRun == count, "mandatory-check")
            passing.update(names)
        exposure = runpy.run_path(str(HERE / "exposure.py"))["check"]()
        accounts = runpy.run_path(str(HERE / "accounts.py"))["check"]()
        report = runpy.run_path(str(HERE / "admission.py"))["decision"](exposure, accounts)
        report.update(tests=len(passing), manifest=sha256(read(HERE / "S31.sha256")).hexdigest())
    return (json.dumps(report, sort_keys=True, separators=(",", ":")) + "\n").encode("ascii")


if __name__ == "__main__":
    if len(sys.argv) != 1:
        raise SystemExit("S31 takes no arguments")
    sys.stdout.buffer.write(run())
