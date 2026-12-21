"""Durable control equivalence against one uninterrupted synthetic path."""

from dataclasses import replace
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from forex_demo_lab.program23 import control_replay, journal
from forex_demo_lab.program23.control_replay import replay
from forex_demo_lab.program23.controls import Controls
from forex_demo_lab.program23.journal import RecoveryError

from .control_tapes import OPEN, fixture


class ReplayTests(unittest.TestCase):
    def folder(self):
        return Path(self.enterContext(TemporaryDirectory(dir="/tmp")))

    def test_every_cell_across_restart_boundaries(self):
        for policy in ("CASH", "C00"):
            for profile in ("base", "adverse"):
                with self.subTest(policy=policy, profile=profile):
                    plan, tape = fixture(policy=policy, profile=profile)
                    direct = Controls(plan)
                    expected = tuple(direct.push(event) for event in tape)
                    final = direct.finish()
                    folder = self.folder()
                    prior = None
                    for stop in (109, 231, 232, None):
                        path = replay(plan, tape, folder=folder, stop=stop,
                                      resume=prior is not None, expected_tip=prior)
                        self.assertEqual(path.cursor, stop or len(tape))
                        self.assertEqual(path.rows, expected[:stop])
                        self.assertEqual(path.failure, "")
                        self.assertEqual(path.sealed, stop is None)
                        self.assertEqual(path.final, None if stop else final)
                        if policy == "C00" and stop == 231:
                            self.assertEqual(path.rows[-1].execution.active.ready_ms, OPEN + 2100)
                            self.assertEqual(path.rows[-1].update.state.waiting, 201)
                        if policy == "C00" and stop == 232:
                            self.assertGreater(path.rows[-1].update.state.held, 0)
                            self.assertIsNotNone(path.rows[-1].update.state.stop)
                        prior = path.digest
                    self.assertEqual(replay(plan, tape, folder=folder, resume=True), path)
                    if policy == "C00" and profile == "base":
                        self.assertEqual(replay(plan, tape, folder=self.folder()), path)

    def test_redelivery_around_activation_and_exit(self):
        plan, tape = fixture()
        extended = tape[:230] + tuple(q for q in tape[230:] for _ in range(2))
        folder = self.folder()
        prefix = replay(plan, extended, folder=folder, stop=233)
        self.assertGreater(prefix.rows[-1].update.state.held, 0)
        path = replay(plan, extended, folder=folder, resume=True, expected_tip=prefix.digest)
        self.assertTrue(path.sealed)
        self.assertEqual(path.rows[231::2], (None,) * 4)
        clean = Controls(plan)
        self.assertEqual(path.rows[:230] + path.rows[230::2],
                         tuple(clean.push(q) for q in tape))
        self.assertEqual(path.final, clean.finish())

    def test_changed_source_plan_revision_or_evidence(self):
        plan, tape = fixture()
        folder = self.folder()
        prefix = replay(plan, tape, folder=folder, stop=3)

        def refuse(plan=plan, tape=tape, tip=prefix.digest):
            with self.assertRaises(RecoveryError):
                replay(plan, tape, folder=folder, resume=True, stop=3, expected_tip=tip)

        with patch.object(Controls, "push", side_effect=AssertionError("source admitted")):
            refuse(plan=replace(plan, policy="CASH"))
            refuse(plan=replace(plan, profile="adverse"))
            refuse(tape=tape[:-1])
            refuse(tape=(*tape[:-2], replace(tape[-2], bid=tape[-2].bid - 1), tape[-1]))
            refuse(tip="0" * 64)
            with patch.object(control_replay, "REVISION", ("unreviewed",)):
                refuse()
        self.assertEqual(replay(plan, tape, folder=folder, resume=True, stop=3), prefix)
        db = sqlite3.connect(folder / journal.NAME)
        try:
            with db:
                db.execute("UPDATE records SET evidence=x'00' WHERE ordinal=2")
        finally:
            db.close()
        refuse()

    def test_conflict_and_missing_proof_survive_reopen(self):
        plan, tape = fixture()
        bad = replace(tape[0], ask=tape[0].ask + 1)
        for events, failure in (((tape[0], bad, tape[1]), "conflicting-identity"),
                                (tape[:1], "incomplete-chart")):
            folder = self.folder()
            path = replay(plan, events, folder=folder)
            self.assertEqual((path.cursor, path.failure, path.sealed), (1, failure, False))
            self.assertEqual(replay(plan, events, folder=folder, resume=True), path)

    def test_failed_settlement_keeps_protected_liability(self):
        plan, tape = fixture(duration=1, tail=((2101, 111068, 10),))
        folder = self.folder()
        path = replay(plan, tape, folder=folder)
        self.assertIsNone(path.final)
        self.assertEqual(path.failure, "unresolved-settlement")
        state = path.rows[-1].update.state
        self.assertEqual((state.held, state.stop, state.equity), (22, 110980, None))
        self.assertEqual(path, replay(plan, tape, folder=folder, resume=True))
