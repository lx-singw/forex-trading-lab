"""Durable synthetic recovery through a vote, a stop change and a failed exit."""

from contextlib import closing
from dataclasses import replace
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from forex_demo_lab.program23 import challenger_replay, journal
from forex_demo_lab.program23.challenger import Challenger
from forex_demo_lab.program23.challenger_replay import replay
from forex_demo_lab.program23.journal import RecoveryError

from .challenger_tapes import FIRST, LEVEL, OPEN, amendment, fixture


class ReplayTests(unittest.TestCase):
    def folder(self):
        return Path(self.enterContext(TemporaryDirectory(dir="/tmp")))

    def test_resume_with_two_voters_after_claim_before_activation(self):
        plan, tape = fixture("AGREE2", "adverse", side=-1, pattern="two")
        folder = self.folder()
        cursor = next(i for i, q in enumerate(tape) if q.receipt_ms == OPEN + 2100)
        prefix = replay(plan, tape, folder=folder, stop=cursor)
        self.assertFalse(prefix.sealed)
        opening, claim = prefix.rows[-2:]
        self.assertEqual(tuple(m.side for m in opening.opening.members), (0, -1, -1))
        self.assertEqual(claim.decisions[-1].reading, opening.opening)
        self.assertEqual(claim.update.state.waiting, 201)
        self.assertEqual(claim.execution.active.ready_ms, OPEN + 2100)
        resumed = replay(plan, tape, folder=folder, resume=True, expected_tip=prefix.digest)
        self.assertTrue(resumed.sealed)
        self.assertEqual(resumed.rows[cursor].update.entered, 0)
        self.assertGreater(resumed.rows[cursor + 1].update.entered, 0)
        self.assertEqual(resumed, replay(plan, tape, folder=self.folder()))

    def test_amend_once_through_restart_and_redelivery(self):
        plan, tape = amendment("C08")
        index = next(i for i, q in enumerate(tape) if q.receipt_ms == OPEN + 4000)
        events = tape[:index + 1] + tape[index:]
        folder = self.folder()
        prefix = replay(plan, events, folder=folder, stop=index + 1)
        row = prefix.rows[-1]
        self.assertEqual(row.native_move.new_stop, 111089)
        self.assertEqual(row.common_move.new_stop, row.native_move.new_stop)
        self.assertEqual(row.update.state.stop, row.common_move.new_stop)
        resumed = replay(plan, events, folder=folder, resume=True, expected_tip=prefix.digest)
        self.assertTrue(resumed.sealed)
        self.assertIsNone(resumed.rows[index + 1])
        self.assertEqual(resumed.rows[index + 2].execution.actions, ("stop",))
        clean = Challenger(plan)
        self.assertEqual(resumed.rows[:index + 1] + resumed.rows[index + 2:],
                         tuple(clean.push(event) for event in tape))
        self.assertEqual(resumed.final, clean.finish())
        self.assertEqual(replay(plan, events, folder=folder, resume=True), resumed)

    def test_reject_changed_vote_terms_tape_revision_tip_or_evidence(self):
        plan, tape = fixture("UNANIMOUS")
        folder = self.folder()
        prefix = replay(plan, tape, folder=folder, stop=3)

        def refuse(plan=plan, tape=tape, tip=prefix.digest):
            with self.assertRaises(RecoveryError):
                replay(plan, tape, folder=folder, resume=True, expected_tip=tip, stop=3)

        with patch.object(Challenger, "push", side_effect=AssertionError("source admitted")):
            refuse(plan=replace(plan, policy="AGREE2"))
            refuse(plan=replace(plan, profile="adverse"))
            refuse(tape=(*tape[:3], replace(tape[3], bid=tape[3].bid - 1), *tape[4:]))
            refuse(tip="0" * 64)
            with patch.object(challenger_replay, "REVISION", ("unreviewed",)):
                refuse()
        self.assertEqual(replay(plan, tape, folder=folder, resume=True, stop=3), prefix)
        with closing(sqlite3.connect(folder / journal.NAME)) as db, db:
            db.execute("UPDATE records SET evidence=x'00' WHERE ordinal=2")
        refuse()

    def test_unsettled_amended_liability_survives_reopen(self):
        plan, tape = fixture("C07", duration=1, tail=((2101, FIRST, 10), (4000, LEVEL + 139, 10)))
        folder = self.folder()
        path = replay(plan, tape, folder=folder)
        self.assertFalse(path.sealed)
        self.assertEqual(path.failure, "unresolved-settlement")
        state = path.rows[-1].update.state
        self.assertEqual((state.held, state.stop, state.equity), (22, 111089, None))
        self.assertEqual(replay(plan, tape, folder=folder, resume=True), path)
