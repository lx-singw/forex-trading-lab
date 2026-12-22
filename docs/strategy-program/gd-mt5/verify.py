"""Offline GD-R2. No operational input, broker connection or approval path."""

from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = HERE.parent / "gd"
PRIOR_INDEX = "5bcc0ecacf6dd6cf281167bcce8c7750503c0fd0d348df5102201d300e4dda08"
PRIOR_RECEIPT = "f568e599012a30f90b60a82ed9f8ba2e00b8f63495ce66dd19ee697e88d2dec8"


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def read(path):
    require(path.resolve() == path and path.is_file() and path.stat().st_nlink == 1,
            "unsafe-source")
    return path.read_bytes()


def release():
    require(sys.flags.isolated and sys.dont_write_bytecode, "use -I -B")
    paths = [HERE / n for n in ("README.md", "TIMING.md", "verify.py")]
    lines = [f"{sha256(read(p)).hexdigest()}  {p.relative_to(ROOT)}\n" for p in paths]
    require(read(HERE / "GD-R2.sha256") == "".join(lines).encode(), "changed-index")
    index = read(PARENT / "GD-R1.sha256")
    require(sha256(index).hexdigest() == PRIOR_INDEX, "changed-parent")
    for line in index.decode().splitlines():
        expected, name = line.split("  ")
        require(sha256(read(ROOT / name)).hexdigest() == expected, "changed-parent-file")


def parent():
    result = subprocess.run([sys.executable, "-I", "-B", str(PARENT / "verify.py")],
                            stdin=subprocess.DEVNULL, cwd=ROOT, check=True,
                            capture_output=True, timeout=180)
    require(sha256(result.stdout).hexdigest() == PRIOR_RECEIPT, "parent-receipt")
    review = json.loads(result.stdout)
    require(review["gate"] == "BLOCKED" and review["validation"] == "METADATA_ONLY"
            and not review["historical_access"] and not review["counts_authorized"]
            and review["unresolved"] == 19, "parent-scope")
    return review


def timing():
    """Only vary finality, clock support and cross-stream order on an invented raid."""
    from forex_demo_lab.program23.events import Quote, Watermark
    from forex_demo_lab.program23.raid_review import compare
    from program23.peer_tapes import fixture as pound
    from program23.raid_tapes import fixture, midnight, END
    from program23.test_s20_pair import tied

    study, primary = fixture()
    simultaneous = pound(study, "tie")
    end = midnight() + END
    mark, = (e for e in simultaneous.tape if type(e) is Watermark and e.until_ms == end)

    def shift(delta):
        proof = replace(mark, receipt_ms=mark.receipt_ms + delta)
        return replace(simultaneous, tape=tuple(proof if e is mark else e
                                                for e in simultaneous.tape))

    # Every complete quote object is unchanged, including flags and source timestamps.
    # Watermarks and cross-stream ties cannot be recovered from those quote objects.
    def quotes(peer):
        return tuple(e for e in peer.tape if type(e) is Quote)

    cases = (
        ("early_1ms", shift(-1), "admit"),
        ("late_1ms", shift(1), "late"),
        ("tie_peer_first", tied(study, primary), "admit"),
        ("tie_primary_first", tied(study, primary, after=True), "late"),
        ("tie_unordered", simultaneous, "unknown"),
        ("clock_overlap", pound(study, "overlap"), "unknown"),
        ("unsupported_clock", pound(study, "stale"), "unknown"),
    )
    baseline = None
    results = {}
    for label, peer, expected in cases:
        require(quotes(peer) and quotes(peer) == quotes(simultaneous), "quote-drift")
        report = compare(study, primary, "base", peer=peer)
        receipts = (report.a.rows, report.a0.rows)
        if baseline is None:
            baseline = receipts
        require(receipts == baseline and report.a.outcomes[-1].entry, "primary-drift")
        h = report.h.outcomes[-1]
        require(mark.receipt_ms == report.a.outcomes[-1].published_ms == h.peer.cutoff_ms,
                "shifted-cutoff")
        require(h.peer.status == expected and bool(h.entry) == (expected == "admit"),
                "wrong-peer-result")
        require((report.h_minus_a is None) == (expected == "unknown"), "unknown-scored")
        results[label] = h.peer.status
    return results


def run():
    release()
    review = parent()
    sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tests")]
    return dict(revision="P23-GD-R2", gate=review["gate"], validation=review["validation"],
                counts_authorized=False, unresolved=review["unresolved"],
                prior_checks=review["prior_checks"], invented=timing())


if __name__ == "__main__":
    if len(sys.argv) != 1:
        raise SystemExit("GD-R2 takes no arguments")
    print(json.dumps(run(), sort_keys=True, separators=(",", ":")))
