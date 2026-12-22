"""S29. Dedicated audit-hook probes and private scratch publication faults."""

import errno
import fcntl
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import os
from pathlib import Path
import stat
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / "docs/strategy-program/s29"
SPEC = spec_from_file_location("guard29", HERE / "guard.py")
guard = module_from_spec(SPEC)
SPEC.loader.exec_module(guard)

FILES = {"index.html": b"<p>Invented</p>\n", "one.json": b"[]\n", "traces.csv": b"id\n1\n"}
NAMES = tuple(FILES)
SENTINEL = "=".join(("invented_password", "SYNTHETIC-ONLY-SECRET-23"))
PRELUDE = """
import os, sys
sys.path[:0] = ['src', 'docs/strategy-program/s29']
import guard

def blocked(action):
    try:
        action()
    except guard.Denied as exc:
        assert str(exc) == 'worker-access-denied'
    else:
        raise RuntimeError('missing denial')
"""


class AccessTests(unittest.TestCase):
    def setUp(self):
        space = TemporaryDirectory(prefix="p23-s29-guard-")
        self.addCleanup(space.cleanup)
        self.root = Path(space.name)
        self.reports = self.root / "reports"
        self.reports.mkdir(mode=0o700)
        self.out = self.reports / "p23-s29"
        self.marker = self.out / "COMPLETE.sha256"
        self.enterContext(patch.object(guard, "_ROOT", self.root))

    def worker(self, code, *args, fds=()):
        process = subprocess.run(
            [sys.executable, "-I", "-B", "-c", PRELUDE + code, *args],
            cwd=ROOT, pass_fds=fds, capture_output=True, input=SENTINEL, text=True,
            env={"P23_SENTINEL": SENTINEL}, timeout=60)
        self.assertNotIn(SENTINEL, process.stdout + process.stderr)
        return process

    def test_clean_worker(self):
        with (self.root / "extra").open("wb") as extra:
            proc = self.worker("""
import json, resource, time, zlib
from datetime import date
from forex_demo_lab.program23 import civil, outcomes
extra = int(sys.argv[1])
assert os.environ.get('P23_SENTINEL')
os.fstat(extra)
guard.seal()
assert not os.environ and os.read(0, 80) == b''
assert resource.getrlimit(resource.RLIMIT_NOFILE) == (3, 3)
try:
    os.fstat(extra)
except OSError:
    pass
else:
    raise RuntimeError('unexpected inherited descriptor')
assert len(civil.sessions(date(2000, 1, 3), weeks=1)) == 5
ledger = outcomes.example('C00', 'development', 'base', (10959, 10960), (1, -1))
assert outcomes.summarize(ledger, (10959, 10960)).net == 0
assert resource.getrusage(resource.RUSAGE_SELF).ru_maxrss > 0
assert zlib.compress(json.dumps([time.perf_counter()]).encode())
guard.check()
print('clean')
""", str(extra.fileno()), fds=(extra.fileno(),))
        self.assertEqual((proc.returncode, proc.stdout, proc.stderr), (0, "clean\n", ""))

    def test_alias_preview_and_write(self):
        # A disallowed payload, including a chunk spanning two roles, has no read route.
        payload = self.root / "spanning-chunk.csv"
        payload.write_text("development\nvalidation\n" + SENTINEL)
        alias = self.root / "renamed.csv"
        alias.symlink_to(payload)
        hard = self.root / "other.csv"
        hard.hardlink_to(payload)
        new = self.root / "unapproved.json"
        proc = self.worker("""
from pathlib import Path
payload, alias, hard, new = map(Path, sys.argv[1:])
guard.seal()
for p in (payload, alias, hard, alias.parent / 'reports' / '..' / alias.name):
    blocked(lambda: p.read_bytes()[:1])
    blocked(lambda: os.open(p, os.O_RDONLY))
    blocked(lambda: p.write_bytes(b'changed'))
blocked(lambda: os.listdir(payload.parent))
blocked(lambda: new.write_text('invalid'))
blocked(lambda: os.rename(payload, new))
try:
    guard.check()
except guard.Denied as exc:
    print(exc)
""", payload, alias, hard, new)
        self.assertEqual((proc.returncode, proc.stdout, proc.stderr), (0, "worker-not-clean\n", ""))
        self.assertEqual(payload.read_text(), "development\nvalidation\n" + SENTINEL)
        self.assertFalse(new.exists())

    def test_unsupported_capabilities(self):
        proc = self.worker("""
import socket, sqlite3
compiled = compile('n=1', '<invented>', 'exec')
guard.seal()
blocked(lambda: socket.socket())
blocked(lambda: sqlite3.connect(':memory:'))
blocked(lambda: __import__('p23_invented_broker_bridge'))
blocked(lambda: exec(compiled))
blocked(lambda: compile('n=2', '<invented>', 'exec'))
blocked(lambda: os.posix_spawn('/does-not-exist-s29', ['probe'], {}))
blocked(lambda: os.putenv('P23_SENTINEL', 'x'))
blocked(lambda: sys.audit('subprocess.Popen', None, None, None, None))
blocked(lambda: sys.audit('socket.connect', None, None))
blocked(lambda: sys.audit('ctypes.dlopen', None))
blocked(lambda: sys.audit('p23.unregistered-mode'))
try:
    guard.seal()
except guard.Denied as exc:
    print(exc)
""")
        self.assertEqual((proc.returncode, proc.stdout, proc.stderr),
                         (0, "worker-already-sealed\n", ""))

    def test_failed_install_and_redaction(self):
        proc = self.worker("""
def suppress(event, args):
    if event == 'sys.addaudithook':
        raise RuntimeError('suppressed')

sys.addaudithook(suppress)
try:
    guard.seal()
except guard.Denied as exc:
    print(exc)
""")
        self.assertEqual((proc.returncode, proc.stdout, proc.stderr), (0, "worker-not-clean\n", ""))
        crash = self.worker("""
value = os.environ['P23_SENTINEL']
guard.seal()
raise RuntimeError(value)
""")
        self.assertNotEqual(crash.returncode, 0)
        self.assertEqual((crash.stdout, crash.stderr), ("", "S29 worker stopped\n"))

    def test_exact_private_exports(self):
        files = {**FILES, "large.json": b" " * (2 ** 20 + 1) + b"{}"}
        names = tuple(reversed(files))
        proof = guard.publish(files, names)
        self.assertEqual(proof, self.marker.read_bytes())
        self.assertEqual(proof, "".join(f"{sha256(files[n]).hexdigest()}  {n}\n"
                                        for n in sorted(names)).encode())
        self.assertEqual(stat.S_IMODE(self.out.stat().st_mode), 0o700)
        self.assertEqual({p.name for p in self.out.iterdir()}, {*names, self.marker.name})
        for name, expected in {**files, self.marker.name: proof}.items():
            path = self.out / name
            self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)
            self.assertEqual(path.read_bytes(), expected)
        with self.assertRaises(guard.Denied):
            guard.publish(FILES, NAMES)
        self.assertEqual(self.marker.read_bytes(), proof)

    def test_manifest_rejected_before_writes(self):
        for bad in ("../escape.json", "/absolute.json", "a\\b.csv", ".hidden.html", "NUL.txt",
                    "one..two.txt", "index.html.", "name.exe", "complete.SHA256", "COMPLETE.sha256",
                    "reports/target.json", "name\nheader.csv", "one.txt\x00"):
            with self.assertRaises(guard.Denied):
                guard.publish({bad: b"{}"}, (bad,))
        for files, names in ((FILES, NAMES[1:]), ({}, ()), (FILES, list(NAMES)), (FILES, NAMES * 2),
                             ({"A.txt": b"a", "a.txt": b"b"}, ("A.txt", "a.txt")),
                             ({**FILES, "one.json": bytearray(b"[]")}, NAMES),
                             ({**FILES, "one.json": b""}, NAMES)):
            with self.assertRaises(guard.Denied):
                guard.publish(files, names)
        self.assertFalse(self.out.exists())

    def test_symlink_and_outside_targets(self):
        foreign = self.root / "elsewhere"
        foreign.mkdir()
        self.out.symlink_to(foreign)
        with self.assertRaises(guard.Denied):
            guard.publish(FILES, NAMES)
        self.reports.rename(self.root / "original")
        self.reports.symlink_to(foreign)
        with self.assertRaises(guard.Denied):
            guard.publish(FILES, NAMES)
        self.assertFalse(list(foreign.iterdir()))

        # In a separate private export, replace an already synced inode before readback.
        scratch = self.root / "scratch"
        (scratch / "reports").mkdir(mode=0o700, parents=True)
        target = scratch / "reports/p23-s29"
        payload = foreign / "alias.json"
        payload.write_text(SENTINEL)
        store = guard._store

        def substitute(folder, name, data):
            result = store(folder, name, data)
            if name == NAMES[-1]:
                (target / NAMES[0]).rename(target / "displaced")
                (target / NAMES[0]).symlink_to(payload)
            return result

        with patch.object(guard, "_ROOT", scratch), patch.object(guard, "_store", substitute):
            with self.assertRaisesRegex(guard.Denied, "publication-binding"):
                guard.publish(FILES, NAMES)
        self.assertEqual(payload.read_text(), SENTINEL)
        self.assertFalse((target / self.marker.name).exists())

    def _reject(self, reason):
        with self.assertRaises(guard.Denied) as denied:
            guard.publish(FILES, NAMES)
        self.assertEqual(str(denied.exception), reason)
        self.assertFalse(self.marker.exists())

    def test_disk_full(self):
        with patch.object(guard.os, "write", side_effect=OSError(errno.ENOSPC, SENTINEL)):
            self._reject("publication-io-failure")
        with self.assertRaises(guard.Denied):  # failed attempt cannot be overwritten
            guard.publish(FILES, NAMES)

    def test_short_write(self):
        write = os.write
        with patch.object(guard.os, "write", lambda fd, data: write(fd, data[:-1])):
            self._reject("publication-short-write")

    def test_corrupt_write(self):
        write = os.write
        with patch.object(guard.os, "write", lambda fd, data: write(fd, b"x" + data[1:])):
            self._reject("publication-mismatch")

    def test_lock_loss(self):
        store = guard._store

        def drop_lock(folder, name, data):
            result = store(folder, name, data)
            if name == NAMES[-1]:
                fcntl.flock(folder, fcntl.LOCK_UN)
            return result

        with patch.object(guard, "_store", drop_lock):
            self._reject("publication-lock-lost")

    def test_final_sync_failed(self):
        sync = os.fsync

        def failure(fd):
            if self.marker.exists():
                raise OSError(errno.ENOSPC, SENTINEL)
            sync(fd)

        with patch.object(guard.os, "fsync", failure):
            self._reject("publication-io-failure")
