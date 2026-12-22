"""One synthetic slot per temporary database. No market access or release mode."""

from contextlib import closing
import json
import os
from pathlib import Path
from select import select
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory


HERE = Path(__file__).resolve()
SLOT = "invented-only/P23-GD/v1"
DENIED, INTERRUPTED = 41, 73


def _require(condition):
    if not condition:
        raise RuntimeError("invented custody invariant")


def _open(path):
    # Never create or initialize a missing ledger on a retry.
    db = sqlite3.connect(path.as_uri() + "?mode=rw", uri=True, timeout=10)
    db.execute("PRAGMA synchronous=FULL")
    return db


def _issue(folder):
    path = Path(folder).resolve() / "invented.sqlite"
    path.touch(mode=0o600, exist_ok=False)
    with closing(_open(path)) as db, db:
        db.execute("""CREATE TABLE slot (
            scope TEXT PRIMARY KEY, state TEXT NOT NULL
            CHECK(state IN ('ready','reserved','spent'))) STRICT""")
        db.execute("INSERT INTO slot VALUES (?, 'ready')", (SLOT,))
    return path


def _reserve(db, scope):
    if type(scope) is not str or scope != SLOT:
        return False
    with db:
        db.execute("BEGIN IMMEDIATE")
        claimed = db.execute("UPDATE slot SET state='reserved' WHERE scope=? AND state='ready'",
                             (scope,)).rowcount
    return claimed == 1  # Commit before the winner can proceed.


def _worker(crash):
    path = Path.cwd() / "invented.sqlite"
    with closing(_open(path)) as db:
        print("ready", flush=True)
        _require(sys.stdin.buffer.read(1) == b"+")  # Parent's start barrier only.
        if not _reserve(db, SLOT):
            return DENIED
        if crash:
            os._exit(INTERRUPTED)  # No cleanup, settlement or acknowledgement.
    # The second transition stands in for a completed use. No payload exists.
    with closing(_open(path)) as fresh, fresh:
        _require(fresh.execute("UPDATE slot SET state='spent' WHERE scope=? AND state='reserved'",
                               (SLOT,)).rowcount == 1)
    return 0


def _run(folder, count=1, crash=False):
    # Separate isolated interpreters also work when check() was loaded by runpy.
    entry = ("import runpy,sys; worker=runpy.run_path(sys.argv[1])['_worker']; "
             "sys.exit(worker(sys.argv[2]=='crash'))")
    cmd = [sys.executable, "-I", "-B", "-c", entry, str(HERE), "crash" if crash else "normal"]
    children = []
    try:
        for _ in range(count):
            children.append(subprocess.Popen(cmd, cwd=folder, stdin=subprocess.PIPE,
                                             stdout=subprocess.PIPE, stderr=subprocess.DEVNULL))
        for child in children:
            _require(select([child.stdout], [], [], 20)[0])
            _require(child.stdout.readline() == b"ready\n")
        for child in children:
            child.stdin.write(b"+")
            child.stdin.close()
        return sorted(child.wait(timeout=20) for child in children)
    finally:
        for child in children:
            if child.poll() is None:
                child.kill()
            child.wait()
            child.stdin.close()
            child.stdout.close()


def _state(path, expected):
    with closing(_open(path)) as db:
        _require(db.execute("SELECT scope, state FROM slot").fetchall() == [(SLOT, expected)])


def check():
    invalid = (None, "", "other", SLOT + "/retry", SLOT.encode())
    with TemporaryDirectory(prefix="invented-gd-") as folder:
        path = _issue(folder)
        with closing(_open(path)) as db:
            for scope in invalid:
                _require(not _reserve(db, scope))
        _state(path, "ready")
        race = _run(folder, count=2)
        _require(race == [0, DENIED])
        _state(path, "spent")
        _require(_run(folder) == [DENIED])
        _state(path, "spent")
    with TemporaryDirectory(prefix="invented-gd-") as folder:
        path = _issue(folder)
        _require(_run(folder, crash=True) == [INTERRUPTED])
        _state(path, "reserved")
        _require(_run(folder) == [DENIED])
        _state(path, "reserved")
    return {"invalid_denied": len(invalid), "contenders": len(race), "completed": race.count(0),
            "race_denied": race.count(DENIED), "restart_denied": 2, "interrupted_reserved": 1}


if __name__ == "__main__":
    if len(sys.argv) != 1:
        raise SystemExit("no arguments accepted")
    print(json.dumps(check(), sort_keys=True))
