"""Launch only frozen, isolated synthetic checks inside a fresh local clone."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import sys
from time import monotonic_ns

sys.path.insert(0, str(Path(__file__).resolve().parent))
import review
import verify


ROOT = Path(__file__).resolve().parents[3]
BASE = "0caac546d0ff5c5e2a3ace1e760aa05fd4f714fc"
TREE = "68c1ea309786ccb74d14224b74d7157eea4392ab"
SUITE = tuple(f"s{i:02}" for i in range(1, 30))
SUMMARY = "S30 verifier passed. 40 checks. Clean pair and reviewer decision required for G4."


def clean_env(root):
    return dict(HOME=str(root / "home"), TMPDIR=str(root / "tmp"), TZ="UTC",
                LANG="C.UTF-8", PATH="/usr/bin:/bin", GIT_CONFIG_NOSYSTEM="1")


def launch(root, names):
    here = root / "source"
    env = clean_env(root)
    for name in names:
        args = [sys.executable, "-I", "-B", "-u"]
        if name == "replay":
            args += ["docs/strategy-program/s29/run.py", "--publish"]
        else:
            args += [f"docs/strategy-program/{name}/verify.py"]
        start = monotonic_ns()
        log = root / (name + ".log")
        with log.open("xb") as out:
            proc = subprocess.run(args, stdin=subprocess.DEVNULL, stdout=out,
                                  stderr=subprocess.STDOUT, cwd=here, env=env)
        receipt = dict(job=name, exit=proc.returncode, elapsed_ns=monotonic_ns() - start,
                       log_hash=hashlib.sha256(log.read_bytes()).hexdigest())
        with (root / (name + ".json")).open("x") as out:
            json.dump(receipt, out, sort_keys=True)
        print(root.name, name, proc.returncode, round(receipt["elapsed_ns"]/10**9, 2), flush=True)

def git(root, *args):
    return subprocess.check_output(["/usr/bin/git", *args], env=clean_env(root),
                                   cwd=root / "source", stdin=subprocess.DEVNULL)


def baseline(root, clean=False):
    review.check(git(root, "log", "-1", "--format=%H %T").decode().strip() == BASE + " " + TREE
                 and not git(root, "remote") and not git(root, "status", "--porcelain", "-uall"),
                 "changed-checkout")
    if clean:
        review.check(not git(root, "status", "--porcelain", "--ignored", "-uall"),
                     "not-empty")


def prepare(root):
    root.mkdir(mode=0o700)
    for d in ("home", "tmp"):
        (root / d).mkdir(mode=0o700)
    subprocess.run(["/usr/bin/git", "clone", "--quiet", "--local", "--no-hardlinks",
                    "--no-checkout", "--single-branch", "-b", "main", str(ROOT), "source"],
                   stdin=subprocess.DEVNULL, cwd=root, env=clean_env(root), check=True)
    git(root, "checkout", "--quiet", "--detach", BASE)
    git(root, "remote", "remove", "origin")
    baseline(root, clean=True)


def histories(root, jobs):
    """Every job gets one exclusive transcript and one exit receipt."""
    logs = []
    for name in jobs:
        log = (root / (name + ".log")).read_bytes()
        row = json.loads((root / (name + ".json")).read_bytes())
        review.check(row["job"] == name and row["exit"] == 0 and row["elapsed_ns"] > 0
                     and log.strip() and row["log_hash"] == review.hash_bytes(log)
                     and not any(marker in log for marker in
                                 (b"Traceback (most recent call last)", b"FAILED (", b"ERROR: ",
                                  b"skipped=", b"unexpected successes=", b"FAIL: ")), "job-" + name)
        if name == "replay":
            review.check(log.count(b"Verified worker exit ") == 6
                         and review.PROOF.encode() in log and review.INDEX.encode() in log
                         and log.rstrip().endswith(b"Verified publication at reports/p23-s29/index.html"),
                         "unconfirmed-replay")
        if name == "s30":
            review.check(log.rstrip().endswith(SUMMARY.encode()), "acceptance-suite")
        logs.append(row)
    return logs


def baseline_pair(roots):
    a, b = roots
    for folder in ("source", "source/.git/objects", "source/reports", "tmp", "home"):
        review.check(not (a / folder).samefile(b / folder), "shared-storage")
    for root in roots:
        baseline(root)
        histories(root, (*SUITE, "replay"))
        review.check({p.name for p in root.glob("*.json")} ==
                     {n + ".json" for n in (*SUITE, "replay")}, "additional-attempt")


def overlay(root):
    # Keep the committed engine tree intact. Only the frozen S30 acceptance files
    # are added, without importing anything from the developer's test environment.
    for name in sorted(verify.names() | {"docs/strategy-program/s30/S30.sha256"}):
        p = root / "source" / name
        review.check(p.resolve() == p, "alias")
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("xb") as f:
            f.write((ROOT / name).read_bytes())
    launch(root, ("s30",))


def finish(roots):
    summary = []
    additions = verify.names() | {"docs/strategy-program/s30/S30.sha256"}
    for root in roots:
        statuses = git(root, "status", "--porcelain", "-uall").decode().splitlines()
        review.check(set(statuses) == {"?? " + n for n in additions}
                     and all((root / "source" / n).read_bytes() == (ROOT / n).read_bytes()
                             for n in additions), "unexpected-overlay")
        jobs = histories(root, (*SUITE, "replay", "s30"))
        summary.append(dict(verification_exits=[j["exit"] for j in jobs if j["job"] != "replay"],
                            replay_exit=jobs[-2]["exit"], logs=review.stamp(jobs),
                            verification_seconds={j["job"]: round(j["elapsed_ns"] / 10**9, 3)
                                                  for j in jobs}))
    result = review.paired(*(r / "source/reports/p23-s29" for r in roots))
    return dict(result, base=BASE, tree=TREE, histories=summary, scope="INVENTED_ONLY",
                acceptance=review.hash_bytes((verify.HERE / "S30.sha256").read_bytes()))


def main():
    review.check(len(sys.argv) == 1, "no-arguments")
    verify.release()
    # Preserve both original attempt directories on any failure. Never reuse them.
    scratch = TemporaryDirectory(prefix="p23-g4-", dir="/tmp", delete=False)
    try:
        folder = scratch.name
        roots = [Path(folder) / n for n in "ab"]
        for root in roots:
            prepare(root)
        with ThreadPoolExecutor(max_workers=4) as pool:
            running = [pool.submit(launch, r, work) for work in (("replay",), SUITE) for r in roots]
            for job in running:
                job.result()
            baseline_pair(roots)
            list(pool.map(overlay, roots))
        result = finish(roots)
        print(json.dumps(result, sort_keys=True, separators=(",", ":")), flush=True)
    except BaseException:
        print("G4 incomplete. Private evidence retained at", scratch.name, file=sys.stderr)
        raise
    scratch.cleanup()


if __name__ == "__main__":
    main()
