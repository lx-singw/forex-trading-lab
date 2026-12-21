"""Checkpoint bindings, byte-for-byte reconciliation, failed delivery and finality."""

from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from forex_demo_lab.program23 import Clock, Watermark, checkpoint, journal
from forex_demo_lab.program23.checkpoint import Checkpoint, Delivery, Plan, RecoveryError
from forex_demo_lab.program23.civil import Session

from .test_s08_settlement import BUY, DAY, PART, quote


def settled():
    plan = Plan("JEA-A", "base", sessions=(Session(DAY, 0, PART.end_ms),),
                frames=("M5", "M15"), known_ms=-1, partition=PART)
    tape = (
        Delivery(Clock(seq=1, order=1, receipt_ms=0), signals=(BUY,)),
        Delivery(quote(1, 2001, 111140)),
        Delivery(quote(2, 2002, 111070)),
        Delivery(quote(3, 301000, 111100)),
        Delivery(quote(4, 601000, 111150)),
        Delivery(quote(5, 850000, 111200)),
        Delivery(Watermark(seq=6, order=7, receipt_ms=PART.end_ms, until_ms=PART.end_ms)),
    )
    return plan, tape


def change(folder, sql, args=()):
    db = sqlite3.connect(folder / journal.NAME)
    try:
        with db:
            db.execute(sql, args)
    finally:
        db.close()


class IntegrityTests(unittest.TestCase):
    def folder(self):
        return Path(self.enterContext(TemporaryDirectory(dir="/tmp")))

    def refuse(self, folder, plan, tape, **kwargs):
        with self.assertRaises(RecoveryError):
            with Checkpoint.resume(folder, plan, tape, **kwargs):
                self.fail("untrusted handle returned")

    def test_seal_after_restarted_publication(self):
        plan, tape = settled()
        sim = plan.build()
        expected = tuple(item.apply(sim) for item in tape)
        sim.require_complete()
        tips = set()
        for cut in range(len(tape) + 1):
            args = (self.folder(), plan, tape)
            with Checkpoint.create(*args) as cp:
                if cut:
                    cp.advance(cut)
                self.assertFalse(cp.sealed)
                if cut < len(tape):
                    with self.assertRaisesRegex(RecoveryError, "undelivered"):
                        cp.seal()
                tip = cp.digest
            with Checkpoint.resume(*args, expected_tip=tip) as cp:
                self.assertEqual(cp.results, expected[:cut])
                cp.advance(99)
                self.assertEqual(cp.results, expected)
                self.assertEqual(cp.results[-1].actions, ("publish-M15",) + ("publish-M5",) * 3)
                self.assertEqual([b.count for b in cp.results[-1].publication.bars], [5, 2, 1, 2])
                self.assertEqual(cp.state.cash, F("10024.42"))
                cp.seal()
                tips.add(cp.digest)
            with Checkpoint.resume(*args) as cp:
                self.assertTrue(cp.sealed)
                cp.seal()
                self.assertIn(cp.digest, tips)
                self.assertEqual((cp.state, cp.results), (sim.state, expected))
        # Reproduced separately under four restart schedules in G1 review.
        self.assertEqual(tips, {"2c409979b8707498a0218e0a77257a82e6f0ddb8bdc20aecae9ddc26c87a0e37"})

    def test_plan_source_and_revision_bound_before_replay(self):
        plan, tape = settled()
        folder = self.folder()
        with Checkpoint.create(folder, plan, tape) as cp:
            cp.advance(3)
            tip = cp.digest
        old = (folder / journal.NAME).read_bytes()
        with patch.object(Delivery, "apply", side_effect=AssertionError("admitted changed input")):
            for other in (replace(plan, policy="JEA-B"), replace(plan, profile="adverse"),
                          replace(plan, max_gap_ms=1200), replace(plan, known_ms=-2),
                          replace(plan, partition=replace(PART, liquidate_ms=855000)),
                          replace(plan, frames=("M5",))):
                self.refuse(folder, other, tape)
            for other in (tape[:-1], tape[::-1], tape + tape[-1:],
                          (replace(tape[0], signals=(replace(BUY, origin=2),)),) + tape[1:],
                          (*tape[:2], replace(tape[2], free=5000), *tape[3:]),
                          (*tape[:-2], Delivery(quote(5, 850000, 111201)), tape[-1])):
                self.refuse(folder, plan, other)
            with patch.object(checkpoint, "REVISION", ("different-definition",)):
                self.refuse(folder, plan, tape)
            self.refuse(folder, plan, tape, expected_tip="0" * 64)
        self.assertEqual(old, (folder / journal.NAME).read_bytes())
        with Checkpoint.resume(folder, plan, tape, expected_tip=tip) as cp:
            self.assertEqual((cp.cursor, cp.state.held), (3, 22))

    def test_truncation_reordering_and_false_seal(self):
        plan, tape = settled()
        for sql in ("DELETE FROM records WHERE ordinal=2", "DELETE FROM records WHERE ordinal=8",
                    "UPDATE records SET ordinal=11 WHERE ordinal=4",
                    "UPDATE records SET evidence=(SELECT evidence FROM records WHERE ordinal=2) "
                    "WHERE ordinal=3", "UPDATE head SET digest='stale'", "DELETE FROM head",
                    "UPDATE head SET ordinal=9", "ALTER TABLE records ADD COLUMN extra",
                    "UPDATE records SET evidence=x'0101' WHERE ordinal=8"):
            folder = self.folder()
            with self.subTest(sql=sql):
                with Checkpoint.create(folder, plan, tape) as cp:
                    cp.advance(7)
                    cp.seal()
                change(folder, sql)
                damaged = (folder / journal.NAME).read_bytes()
                self.refuse(folder, plan, tape)
                self.assertEqual((folder / journal.NAME).read_bytes(), damaged)
        folder = self.folder()
        self.refuse(folder, plan, tape)
        with Checkpoint.create(folder, plan, tape) as cp:
            cp.advance(2)
            first = (folder / journal.NAME).read_bytes()
            cp.advance(1)
            last = cp.digest
        for damaged in (b"", first[:600], first[:-1], first + b"x", b"bad" + first[3:]):
            (folder / journal.NAME).write_bytes(damaged)
            self.refuse(folder, plan, tape)
        # A valid older snapshot needs an independent, later receipt.
        (folder / journal.NAME).write_bytes(first)
        self.refuse(folder, plan, tape, expected_tip=last)

    def test_concurrent_writer_and_changed_prefix_before_seal(self):
        plan, tape = settled()
        folder = self.folder()
        with Checkpoint.create(folder, plan, tape) as cp:
            self.refuse(folder, plan, tape)
            with self.assertRaises(RecoveryError), Checkpoint.create(folder, plan, tape):
                self.fail("recreated")
            cp.advance(7)
            change(folder, "DELETE FROM records WHERE ordinal=1")
            with self.assertRaises(RecoveryError):
                cp.seal()
            self.assertTrue(cp.halted)
            self.assertFalse(cp.sealed)
        self.refuse(folder, plan, tape)

    def test_changed_live_state_and_recovered_latch(self):
        from .test_s09_equivalence import ledger

        plan, tape = ledger("gap-pause")
        folder = self.folder()
        with Checkpoint.create(folder, plan, tape) as cp:
            cp.advance(3)
            self.assertTrue(cp.state.paused)
            cp._sim._book._state = replace(cp.state, paused=False)
            with self.assertRaises(RecoveryError):
                cp.advance(1)
            self.assertTrue(cp.halted)
        with Checkpoint.resume(folder, plan, tape) as cp:
            self.assertTrue(cp.state.paused)
            cp.advance(99)
            self.assertEqual(cp.results[-1].vetoes, ("paused",))
        path = folder / journal.NAME
        db = sqlite3.connect(path)
        try:
            raw, = db.execute("SELECT evidence FROM records WHERE ordinal=3").fetchone()
        finally:
            db.close()
        altered = raw.replace(b'"paused":true', b'"paused":false')
        self.assertNotEqual(raw, altered)
        change(folder, "UPDATE records SET evidence=? WHERE ordinal=3", (altered,))
        self.refuse(folder, plan, tape)

    def test_ambiguous_commit_failure_requires_reopen(self):
        for after in (False, True):
            def interrupt(db):
                if after:
                    db.commit()
                raise OSError("private test string")

            args = (self.folder(), *settled())
            with Checkpoint.create(*args) as cp:
                cp.advance(2)
                with patch.object(checkpoint, "_sync", interrupt):
                    with self.assertRaisesRegex(RecoveryError, "^commit-failed$"):
                        cp.advance(1)
                self.assertEqual((cp.cursor, cp.state.held), (2, 0))
                self.assertTrue(cp.halted)
                with self.assertRaises(RecoveryError):
                    cp.advance(1)
            with Checkpoint.resume(*args) as cp:
                self.assertEqual(cp.cursor, 2 + int(after))
                cp.advance(7)
                cp.seal()
                self.assertEqual((cp.state.fees, cp.state.cash), (F("1.54"), F("10024.42")))

    def test_database_full_rolls_back_without_losing_position(self):
        args = (self.folder(), *settled())
        with Checkpoint.create(*args) as cp:
            cp.advance(3)
            prior = cp.digest
            db = cp._writer.db
            pages, = db.execute("PRAGMA page_count").fetchone()
            db.execute(f"PRAGMA max_page_count={pages}")
            with self.assertRaisesRegex(RecoveryError, "commit-failed"):
                cp.advance(4)
            self.assertTrue(cp.halted)
            self.assertFalse(cp.sealed)
        with Checkpoint.resume(*args, expected_tip=prior) as cp:
            self.assertEqual((cp.cursor, cp.state.held, cp.state.stop), (3, 22, 110979))
            cp.advance(4)
            cp.seal()

    def test_private_scratch_and_no_order_capability(self):
        folder, plan, tape = self.folder(), *settled()
        link = self.folder() / "link"
        link.symlink_to(folder)
        for other in (link, folder / ".." / folder.name, folder.parent, Path("."), str(folder)):
            with self.assertRaises(RecoveryError), Checkpoint.create(other, plan, tape):
                self.fail("unexpected path")
        folder.chmod(0o755)
        with self.assertRaises(RecoveryError), Checkpoint.create(folder, plan, tape):
            self.fail("public directory")
        folder.chmod(0o700)
        for target in ("socket.socket", "subprocess.Popen", "os.system"):
            self.enterContext(patch(target, side_effect=AssertionError("unexpected access")))
        for name in ("send_order", "order_hook", "mode", "account"):
            with self.assertRaises(TypeError):
                replace(plan, **{name: None})
        with Checkpoint.create(folder, plan, tape) as cp:
            cp.advance(7)
            cp.seal()
        self.assertEqual((folder / journal.NAME).stat().st_mode & 0o077, 0)
        other = self.folder()
        (other / journal.NAME).symlink_to(folder / journal.NAME)
        self.refuse(other, plan, tape)
        with Checkpoint.resume(folder, plan, tape) as cp:
            self.assertTrue(cp.sealed)
