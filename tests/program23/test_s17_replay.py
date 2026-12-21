"""Reopen both Turtle Soup policies twice during the same unfinished M5 raid."""

from dataclasses import replace
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from forex_demo_lab.program23.events import Quote
from forex_demo_lab.program23.evidence import digest
from forex_demo_lab.program23.journal import RecoveryError
from forex_demo_lab.program23.turtle import Candidate
from forex_demo_lab.program23.turtle_replay import REVISION, replay

from .turtle_tapes import BASE, CONTACT, RETURN, fixture, midnight


def uninterrupted(study, tape, policy, profile):
    """Build the reference chain directly, independently of SQLite and journal replay."""
    plan = study, policy, profile
    run = Candidate(*plan)
    start = ("start", REVISION, plan, len(tape), digest(tape), run.fingerprint())
    tips, rows = [digest((0, "", start))], []
    for index, event in enumerate(tape, 1):
        row = run.push(event)
        rows.append(row)
        state = None
        if row and (row.events or row.update.carry or row.execution.fills
                    or row.execution.prior != row.execution.active):
            state = run.fingerprint()
        tips.append(digest((index, tips[-1], ("delivery", event, row, state, ""))))
    final = run.finish()
    seal = digest((len(tape) + 1, tips[-1], ("seal", final, run.fingerprint())))
    return tuple(rows), final, tips, seal


class RecoveryTests(unittest.TestCase):
    def folder(self):
        return Path(self.enterContext(TemporaryDirectory(dir="/tmp")))

    def check_path(self, policy, profile, second, **changes):
        study, original = fixture(**changes)
        # At both crashes, the final accepted quote is redelivered after reopen.
        tape, stops = [], []
        zero = midnight()
        for event in original:
            tape.append(event)
            if type(event) is Quote and event.source_ms - zero in (CONTACT, second):
                stops.append(len(tape))
                tape.append(event)
        self.assertEqual(len(stops), 2)
        args = study, tuple(tape), policy, profile
        rows, final, tips, seal = uninterrupted(*args)
        folder = self.folder()
        prefixes = []
        prior = None
        for count in stops:
            snap = replay(*args, folder=folder, stop=count, expected_tip=prior)
            self.assertFalse(snap.sealed or snap.failure)
            self.assertEqual(snap.tip, tips[count])
            self.assertTrue(snap.rows == rows[:count])
            self.assertEqual(snap.state, rows[count - 1].update.state)
            prior = snap.tip
            prefixes.append(snap)
        resumed = replay(*args, folder=folder, expected_tip=prior)
        self.assertTrue(resumed.sealed and not resumed.failure)
        self.assertTrue(resumed.rows == rows)
        self.assertEqual((resumed.state, resumed.tip), (final, seal))
        for count in stops:
            self.assertIsNone(resumed.rows[count])
        with self.assertRaisesRegex(RecoveryError, "unexpected-head"):
            replay(*args, folder=folder, expected_tip=prior)
        signals = [r.update.step.event.source_ms - zero for r in rows if r and r.execution.signals]
        self.assertEqual(signals, [CONTACT if policy == "ICT-G" else RETURN])
        entries = [r for r in rows if r and r.update.entered]
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0].update.step.event.source_ms, zero + signals[0] + 3000)
        self.assertEqual(entries[0].update.protected, BASE + 1149)
        self.assertEqual([f.kind for r in rows if r for f in r.execution.fills], ["entry", "target"])
        return *prefixes, resumed

    def test_g_waiting_at_contact_and_protected_during_raid(self):
        first, second, end = self.check_path("ICT-G", "base", CONTACT + 3000)
        self.assertIsNotNone(first.state.waiting)
        self.assertEqual(first.state.held, 0)
        self.assertEqual(first.rows[-1].execution.active.ready_ms, midnight() + CONTACT + 2000)
        self.assertEqual(second.state.held, 40)
        self.assertEqual(second.rows[-1].execution.actions, ("entry", "protect"))
        self.assertEqual(end.state.cash, Fraction("10316.40"))

    def test_return_free_at_contact_then_waiting_after_recovery(self):
        first, second, end = self.check_path("ICT-G-return", "adverse", RETURN,
                                             overrides=((CONTACT + 1000, 1201, 10),))
        self.assertFalse(first.state.occupied)
        self.assertTrue(first.rows[-1].events)
        self.assertIsNotNone(second.state.waiting)
        self.assertEqual(second.rows[-1].execution.active.ready_ms, midnight() + RETURN + 2000)
        self.assertEqual(end.state.cash, Fraction("10163.90"))

    def test_source_clock_policy_cost_and_identity_bound_to_journal(self):
        study, (q, other, *_) = fixture()
        tape = q, replace(q, ask=q.ask + 1)
        folder = self.folder()
        args = study, tape, "ICT-G", "base"
        prefix = replay(*args, folder=folder, stop=1)
        for changed in ((study, tape, "ICT-G-return", "base"),
                        (study, tape, "ICT-G", "adverse"),
                        (study, (q, other), "ICT-G", "base"),
                        (replace(study, known_ms=study.known_ms - 1), tape, "ICT-G", "base")):
            with self.assertRaisesRegex(RecoveryError, "control-replay-mismatch"):
                replay(*changed, folder=folder, expected_tip=prefix.tip)
        with self.assertRaisesRegex(RecoveryError, "invalid-turtle-replay"):
            replay(study, tape, "ICT-B", "base", folder=folder, expected_tip=prefix.tip)
        failed = replay(*args, folder=folder, expected_tip=prefix.tip)
        self.assertEqual(failed.failure, "conflicting-identity")
        self.assertFalse(failed.sealed)
        self.assertEqual(failed.rows, prefix.rows)
        self.assertEqual(replay(*args, folder=folder, expected_tip=failed.tip), failed)
