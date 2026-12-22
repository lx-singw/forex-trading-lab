"""Trusted S29 process supervisor. Never pass data, files or callables to a worker."""

from concurrent.futures import ThreadPoolExecutor, as_completed
from json import loads
from pathlib import Path
import subprocess
import sys
from time import monotonic_ns


HERE = Path(__file__).resolve().parent
JOBS = tuple((partition, layout) for layout in ("serial", "even", "odd")
             for partition in ("development", "validation"))
LIMIT_NS = 7200 * 10**9


def check(ok, code):
    if not ok:
        raise ValueError(code)


def capture(job):
    check(type(job) is tuple and job in JOBS and all(type(s) is str for s in job), "unknown-worker")
    start = monotonic_ns()
    try:
        child = subprocess.run([sys.executable, "-I", "-B", str(HERE / "worker.py"), *job],
                               cwd=HERE, env={}, stdin=subprocess.DEVNULL, close_fds=True,
                               capture_output=True, timeout=LIMIT_NS // 10**9)
    except (OSError, subprocess.TimeoutExpired):
        raise ValueError("worker-interrupted") from None
    check(child.returncode == 0 and not child.stderr, "worker-interrupted")
    check(0 < len(child.stdout) <= 32 * 1024**2, "worker-size")
    try:
        record = loads(child.stdout)
    except (ValueError, RecursionError):
        raise ValueError("broken-channel") from None
    check(type(record) is dict and set(record) == {"envelope", "timings", "elapsed_ns",
                                                  "cpu_ns", "peak_kib"}, "worker-record")
    record["wall_ns"] = monotonic_ns() - start
    record["bytes"] = len(child.stdout)
    return record


def collect():
    # One serial reference per partition plus two independent reversed shards.
    # Every invocation starts fresh. There is no automatic retry or file resume.
    start = monotonic_ns()
    results = {}
    with ThreadPoolExecutor(max_workers=len(JOBS)) as pool:
        pending = {pool.submit(capture, job): job for job in JOBS}
        for future in as_completed(pending):
            job = pending[future]
            results[job] = future.result()
            print("Verified worker exit", *job, flush=True)
    elapsed = monotonic_ns() - start
    check(results.keys() == set(JOBS) and elapsed <= LIMIT_NS, "batch-budget")
    return results, elapsed
