"""Private, single-writer SQLite journal for the Linux invented-fixture harness."""

from contextlib import contextmanager
import fcntl
from hashlib import sha256
import os
from pathlib import Path, PosixPath
import sqlite3
from stat import S_ISDIR, S_ISREG, S_IMODE


NAME = "p23-s09.sqlite3"
_SCHEMA = (
    "CREATE TABLE records (ordinal INTEGER PRIMARY KEY, evidence BLOB NOT NULL)",
    "CREATE TABLE head (id INTEGER PRIMARY KEY CHECK(id=1), ordinal INTEGER NOT NULL, "
    "digest TEXT NOT NULL)",
)
MAX_RECORD = 8 * 1024 * 1024
MAX_FILE = 128 * 1024 * 1024


class RecoveryError(ValueError):
    """Stable failure reason. Never echo paths, SQL or unreviewed input."""


def require(ok, reason="inconsistent-journal"):
    if not ok:
        raise RecoveryError(reason)


def _private(path, directory=False):
    info = path.lstat()
    require(info.st_uid == os.geteuid() and not S_IMODE(info.st_mode) & 0o077,
            "nonprivate-store")
    if directory:
        require(S_ISDIR(info.st_mode), "invalid-directory")
    else:
        require(S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_size <= MAX_FILE,
                "invalid-store")
    return info


def _check(db, path):
    require(db.execute("PRAGMA integrity_check").fetchall() == [("ok",)])
    schema = db.execute("SELECT sql FROM sqlite_schema ORDER BY rowid").fetchall()
    require(schema == [(statement,) for statement in _SCHEMA], "incompatible-schema")
    require(db.execute("PRAGMA journal_mode").fetchone() == ("delete",))
    pages, = db.execute("PRAGMA page_count").fetchone()
    size, = db.execute("PRAGMA page_size").fetchone()
    require(_private(path).st_size == pages * size, "wrong-length")


class Writer:
    """The directory lock is advisory. Detect replacement or outside commits too."""

    def __init__(self, db, path):
        self.db = db
        self.path = path
        self.identity = _private(path)
        self.pid = os.getpid()
        self.version = db.execute("PRAGMA data_version").fetchone()

    def begin(self, *, verify=False):
        require(os.getpid() == self.pid and os.path.samestat(self.identity, _private(self.path)),
                "changed-store")
        if verify:
            self.db.execute("PRAGMA shrink_memory")
        self.db.execute("BEGIN IMMEDIATE")
        require(self.db.execute("PRAGMA data_version").fetchone() == self.version, "other-writer")
        if verify:
            _check(self.db, self.path)


@contextmanager
def store(folder: Path, *, create: bool):
    """Lock a dedicated private scratch directory for the handle's lifetime."""
    directory = db = None
    try:
        require(type(folder) is PosixPath and folder.is_relative_to("/tmp")
                and folder != Path("/tmp") and ".." not in folder.parts
                and folder.resolve(strict=True) == folder, "invalid-directory")
        info = _private(folder, directory=True)
        directory = os.open(folder, os.O_DIRECTORY | os.O_NOFOLLOW)
        require(os.path.samestat(info, os.fstat(directory)), "changed-directory")
        fcntl.flock(directory, fcntl.LOCK_EX | fcntl.LOCK_NB)
        files = set(os.listdir(directory))
        path = folder / NAME
        if create:
            require(not files, "store-not-empty")
            fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            os.close(fd)
            os.fsync(directory)
        else:
            # SQLite can roll back a hot delete-mode journal after a crash.
            require(NAME in files and files <= {NAME, NAME + "-journal"}, "missing-or-extra-file")
            for name in files:
                _private(folder / name)
        db = sqlite3.connect(path.as_uri() + "?mode=rw", uri=True, timeout=0, isolation_level=None)
        db.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, MAX_RECORD + 128)
        db.execute("PRAGMA trusted_schema=OFF")
        db.execute("PRAGMA temp_store=MEMORY")
        db.execute("PRAGMA synchronous=EXTRA")
        require(db.execute("PRAGMA synchronous").fetchone() == (3,), "unsafe-sync")
        page_size, = db.execute("PRAGMA page_size").fetchone()
        db.execute(f"PRAGMA max_page_count={MAX_FILE // page_size}")
        if create:
            db.execute("BEGIN IMMEDIATE")
            for statement in _SCHEMA:
                db.execute(statement)
        writer = Writer(db, path)
    except (OSError, sqlite3.Error, ValueError, RuntimeError) as exc:
        if db is not None:
            db.close()
        if directory is not None:
            os.close(directory)
        if isinstance(exc, RecoveryError):
            raise
        raise RecoveryError("store-unavailable") from None

    try:
        yield writer
    finally:
        db.close()
        os.close(directory)


def head(db):
    heads = db.execute("SELECT ordinal, digest FROM head").fetchall()
    require(len(heads) == 1)
    last, tip = heads[0]
    require(type(last) is int and last >= 0 and type(tip) is str)
    return last, tip


def read(db, last):
    """Yield exactly the contiguous committed prefix. Never infer a missing tail."""
    next_index = 0
    for index, evidence in db.execute("SELECT ordinal, evidence FROM records ORDER BY ordinal"):
        require(index == next_index and index <= last and type(evidence) is bytes)
        yield evidence
        next_index += 1
    require(next_index == last + 1)


def append(writer, ordinal, prior, evidence, tip, *, verify=None):
    require(len(evidence) <= MAX_RECORD, "record-budget")
    db = writer.db
    if ordinal:
        writer.begin(verify=verify is not None)
        if verify is not None:
            # Verify the whole stored prefix inside the transaction sealing it.
            require([sha256(r).hexdigest() for r in read(db, ordinal - 1)] == verify)
        row = db.execute("UPDATE head SET ordinal=?, digest=? WHERE id=1 AND ordinal=? AND digest=?",
                         (ordinal, tip, ordinal - 1, prior))
        require(row.rowcount == 1, "changed-head")
    else:
        db.execute("INSERT INTO head VALUES (1,0,?)", (tip,))
    db.execute("INSERT INTO records VALUES (?,?)", (ordinal, evidence))
