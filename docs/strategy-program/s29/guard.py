"""S29 worker seal and one-shot publication of a reviewed artificial batch."""

from contextlib import contextmanager
import fcntl
from hashlib import sha256
import os
from pathlib import Path
import re
import resource
import stat
import sys


_ROOT = Path(__file__).resolve().parents[3]
_TARGET = "p23-s29"
_MARKER = "COMPLETE.sha256"
_DIRECTORY = os.O_DIRECTORY | os.O_RDONLY | os.O_NOFOLLOW
_READY = object()
_armed = False
_violation = False


class Denied(PermissionError):
    """Fixed reason codes only. Do not include external names or contents."""


def _require(ok, reason="publication-denied"):
    if not ok:
        raise Denied(reason)


def _redact(*_):
    sys.stderr.write("S29 worker stopped\n")


def _audit(event, args):
    global _armed, _violation
    if not _armed and event == "s29.ready" and args == (_READY,):
        _armed = True
        return
    if event in ("sys.excepthook", "sys.unraisablehook"):
        return  # both handlers were replaced before installation
    _violation = True
    raise Denied("worker-access-denied")


def check():
    """A caught denial still invalidates the entire worker result."""
    _require(_armed and not _violation, "worker-not-clean")


def seal():
    """Irreversible. Only for an imported, single-use Linux replay subprocess."""
    global _violation
    if _armed:
        _violation = True
        raise Denied("worker-already-sealed")
    _require(sys.flags.isolated and sys.dont_write_bytecode and sys.platform == "linux"
             and sys.version_info[:3] == (3, 12, 3), "worker-runtime")
    from forex_demo_lab.program23 import civil

    # This is the last permitted read. Use only S06's three hash-checked TZif files.
    for zone in (civil.NY, civil.LONDON, civil.JOHANNESBURG):
        civil._load(zone)
    os.environ.clear()
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    # Leave no input stream and no spare descriptor, even for unaudited native opens.
    null = os.open(os.devnull, os.O_RDONLY | os.O_NOFOLLOW)
    if null != 0:
        os.dup2(null, 0)
        os.close(null)
    _, hard = resource.getrlimit(resource.RLIMIT_NOFILE)
    _require(3 <= hard <= 2**31 - 1, "worker-fd-limit")
    os.closerange(3, hard)
    resource.setrlimit(resource.RLIMIT_NOFILE, (3, 3))
    sys.excepthook = sys.unraisablehook = _redact
    sys.addaudithook(_audit)
    sys.audit("s29.ready", _READY)
    check()


def _manifest(files, names):
    _require(type(files) is dict and type(names) is tuple and len(names) == len(files) > 0)
    _require(all(type(n) is str and ".." not in n
                 and re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]*\.(json|html|txt|csv|sha256|jsonl)", n)
                 for n in names))
    _require(all(not re.fullmatch(r"CON|PRN|AUX|NUL|(?:COM|LPT)[1-9]", n.split(".")[0].upper())
                 for n in names))
    _require(len({name.lower() for name in (*names, _MARKER)}) == len(names) + 1)
    _require(all(type(n) is str and type(data) is bytes and data for n, data in files.items())
             and set(files) == set(names))
    return "".join(f"{sha256(files[n]).hexdigest()}  {n}\n" for n in sorted(names)).encode("ascii")


@contextmanager
def _directory(name, parent=None):
    fd = os.open(name, _DIRECTORY, dir_fd=parent)
    try:
        yield fd
    finally:
        os.close(fd)


def _owns(folder):
    """Check the lock from a separate open file description before reasserting it."""
    with _directory(".", folder) as probe:
        try:
            fcntl.flock(probe, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            fcntl.flock(folder, fcntl.LOCK_EX | fcntl.LOCK_NB)
        else:
            raise Denied("publication-lock-lost")


def _store(folder, name, data):
    fd = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                 0o600, dir_fd=folder)
    try:
        _require(os.write(fd, data) == len(data), "publication-short-write")
        os.fsync(fd)
        return os.fstat(fd)
    finally:
        os.close(fd)


def _verify(folder, name, data, identity):
    _require(os.path.samestat(identity, os.stat(name, dir_fd=folder, follow_symlinks=False)),
             "publication-binding")
    fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=folder)
    try:
        info = os.fstat(fd)
        _require(os.path.samestat(info, identity) and stat.S_ISREG(info.st_mode)
                 and info.st_uid == os.geteuid() and stat.S_IMODE(info.st_mode) == 0o600
                 and info.st_nlink == 1 and info.st_size == len(data), "publication-binding")
        offset = 0
        while offset < len(data):
            chunk = os.read(fd, min(1 << 20, len(data) - offset))
            _require(chunk and chunk == data[offset:offset + len(chunk)], "publication-mismatch")
            offset += len(chunk)
        _require(not os.read(fd, 1), "publication-mismatch")
    finally:
        os.close(fd)


def _publish(files, names, manifest):
    with _directory(_ROOT / "reports") as reports:
        owner = os.fstat(reports)
        _require(owner.st_uid == os.geteuid() and not owner.st_mode & 0o022)
        os.mkdir(_TARGET, 0o700, dir_fd=reports)
        os.fsync(reports)
        with _directory(_TARGET, reports) as folder:
            info = os.fstat(folder)
            _require(info.st_uid == os.geteuid() and stat.S_IMODE(info.st_mode) == 0o700)
            fcntl.flock(folder, fcntl.LOCK_EX | fcntl.LOCK_NB)
            identities = {name: _store(folder, name, files[name]) for name in names}
            pending = ".pending"
            proof = _store(folder, pending, manifest)
            os.fsync(folder)
            for name in names:
                _verify(folder, name, files[name], identities[name])
            _verify(folder, pending, manifest, proof)
            _require(set(os.listdir(folder)) == {*names, pending})
            _require(os.path.samestat(info, os.stat(_TARGET, dir_fd=reports, follow_symlinks=False))
                     and os.path.samestat(owner, os.stat(_ROOT / "reports", follow_symlinks=False)))
            _owns(folder)
            # Link rather than replace. An existing marker always stops publication.
            os.link(pending, _MARKER, src_dir_fd=folder, dst_dir_fd=folder, follow_symlinks=False)
            try:
                os.unlink(pending, dir_fd=folder)
                os.fsync(folder)
                _verify(folder, _MARKER, manifest, proof)
                _require(set(os.listdir(folder)) == {*names, _MARKER})
                _owns(folder)
            except BaseException:
                # Withdraw our own completion link on late sync or verification failure.
                if os.path.samestat(proof, os.stat(_MARKER, dir_fd=folder, follow_symlinks=False)):
                    os.unlink(_MARKER, dir_fd=folder)
                    os.fsync(folder)
                raise


def publish(files, names):
    """Trusted parent only. Require the exact registered file set and a fresh directory."""
    manifest = _manifest(files, names)
    try:
        _publish(files, names, manifest)
    except Denied:
        raise
    except OSError:
        raise Denied("publication-io-failure") from None
    return manifest
