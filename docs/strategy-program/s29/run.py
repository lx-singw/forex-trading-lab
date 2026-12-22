"""S29 full artificial reproduction. Deliberately no input or directory switches."""

from hashlib import sha256
from json import loads
from pathlib import Path
import runpy
import subprocess
import sys


HERE = Path(__file__).resolve().parent
TIPS = (
    "35009adb1b6673e33942700b371d110afa13f1a6489d74b83d9ecc8ad1a5b479",
    "86165053bc3e0d311f135d67d3597bfe0bde33fe37a048ec6444ee9a279ee10d",
    "09bea75401601f326ea26918fd050c8e8bec8feef9e98b2e5b0a4e512de9ba4e",
    "8952f236f597186147d93adbfc21000fcae4055023eb5d2d9c36a0f5a1337a11",
)


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def checkpoints():
    proc = subprocess.run([sys.executable, "-I", "-B", str(HERE / "capacity.py")],
                          env={}, close_fds=True, stdin=subprocess.DEVNULL,
                          capture_output=True, timeout=1800)
    check(proc.returncode == 0 and not proc.stderr and len(proc.stdout) <= 16384, "capacity-failed")
    return loads(proc.stdout)


def finish(workers, elapsed_ns, probes, *, publish=False):
    import export
    import guard
    from forex_demo_lab.program23 import batch

    check(probes["scope"] == "INVENTED_ONLY"
          and tuple(row["shape"] for row in probes["probes"]) == ("sparse", "dense", "bursty", "long")
          and tuple(row["journal_tip"] for row in probes["probes"]) == TIPS, "checkpoint-receipts")
    check(type(publish) is bool and set(workers) == set(batch.JOBS), "invalid-rehearsal")
    files, stats = export.assemble(workers, elapsed_ns, probes)
    expected = (HERE / "expected.sha256").read_bytes()
    canonical = {name: data for name, data in files.items() if name != "resources.json"}
    check(guard._manifest(canonical, export.COMMON + export.PARTS) == expected, "changed-artifacts")
    print("Exact worker streams, account results and reports matched.")
    print("Canonical receipt", stats["canonical_files_digest"])
    print("Canonical file index", sha256(expected).hexdigest())
    print("Payload bytes", sum(map(len, files.values())))
    if publish:
        guard.publish(files, export.NAMES)
        print("Verified publication at reports/p23-s29/index.html")
    return files, stats


def main():
    if sys.argv[1:] not in ([], ["--publish"]):
        raise SystemExit("usage: python3 -I -B docs/strategy-program/s29/run.py [--publish]")
    verify = runpy.run_path(str(HERE / "verify.py"))
    verify["environment"]()
    root = verify["ROOT"]
    sys.path[:0] = [str(root / "src"), str(HERE)]
    verify["registry"]()
    import dispatch

    measures = checkpoints()
    workers, elapsed_ns = dispatch.collect()
    finish(workers, elapsed_ns, measures, publish=bool(sys.argv[1:]))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        raise SystemExit("S29 run failed. Do not use any partial output.") from None
