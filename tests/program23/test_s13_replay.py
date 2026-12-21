"""S13. Match uninterrupted receipts and durable seals after real reopens."""

from dataclasses import replace
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from forex_demo_lab.program23.jea_b import Confirmed
from forex_demo_lab.program23.jea_d import Swing
from forex_demo_lab.program23.jea_replay import replay
from forex_demo_lab.program23.journal import RecoveryError

from .confirm_tapes import M15, T, fixture as confirmation
from .weekly_tapes import BASE, C, HOUR, REOPEN, fixture as weekly


class RecoveryTests(unittest.TestCase):
    def folder(self):
        return Path(self.enterContext(TemporaryDirectory(dir="/tmp")))

    def check_path(self, factory, policy, engine, stops, seal):
        panel, tape = factory()
        direct = engine(panel, "base")
        rows = tuple(direct.push(event) for event in tape)
        final = direct.finish()
        folder, tip = self.folder(), None
        args = panel, tape, policy, "base"
        for stamp in stops:
            index = next(i for i, e in enumerate(tape, 1) if e.receipt_ms == stamp)
            prefix = replay(*args, folder=folder, stop=index, expected_tip=tip)
            self.assertFalse(prefix.sealed or prefix.failure)
            self.assertTrue(prefix.rows == rows[:index])
            self.assertEqual(prefix.state, rows[index - 1].update.state)
            tip = prefix.tip
        result = replay(*args, folder=folder, expected_tip=tip)
        self.assertTrue(result.sealed and not result.failure)
        self.assertTrue(result.rows == rows)
        self.assertEqual(result.state, final)
        # Captured from a separate uninterrupted durable run.
        self.assertEqual(result.tip, seal)
        with self.assertRaisesRegex(RecoveryError, "unexpected-head"):
            replay(*args, folder=folder, expected_tip=tip)
        return rows

    def test_b_restart_with_child_limit_reserved(self):
        stamp = T + 4 * M15 + 2101
        rows = self.check_path(confirmation, "JEA-B", Confirmed, (stamp,),
                               "8bbd556a79a8d4b9c82f34dc077174c1108f37e878b8fcd1d26ef6dc412fdf78")
        at = next(r for r in rows if r.update.step.event.receipt_ms == stamp)
        self.assertEqual((at.update.state.reserved, at.update.state.held), (31, 0))
        self.assertEqual([(r.update.entered, r.update.protected) for r in rows if r.update.entered],
                         [(31, BASE + 1029)])
        self.assertEqual([f.kind for r in rows for f in r.execution.fills], ["entry", "target"])

    def test_d_restart_before_retest_and_with_weekend_exposure(self):
        rows = self.check_path(lambda: weekly(outcome="weekend"), "JEA-D", Swing,
                               (C + 1000, REOPEN - 48 * HOUR),
                               "aa74458facda17ec74f4656e2279ce83132be99d280213e21d8939f435a3c1ee")
        turn = next(r for r in rows if r.update.step.event.receipt_ms == C + 1000)
        self.assertEqual([e.stage for e in turn.events], ["turn"])
        self.assertFalse(turn.update.state.occupied)
        reopening = next(r for r in rows if r.update.step.event.receipt_ms == REOPEN)
        held = reopening.execution.before
        self.assertEqual((held.held, held.stop, held.carry), (10, BASE + 1049, Fraction(6, 5)))
        self.assertEqual([f.kind for r in rows for f in r.execution.fills], ["entry", "stop"])
        self.assertEqual(reopening.update.state.carry, Fraction(3, 2))

    def test_reject_changed_future_or_cost_and_preserve_terminal_fault(self):
        panel, (first, second, *_) = confirmation()
        folder = self.folder()
        conflict = replace(first, ask=first.ask + 1)
        tape = first, first, conflict
        prefix = replay(panel, tape, "JEA-B", "adverse", folder=folder, stop=2)
        self.assertIsNone(prefix.rows[-1])  # Exact duplicate.
        for candidate, profile in (((first, first, second), "adverse"), (tape, "base")):
            with self.assertRaisesRegex(RecoveryError, "control-replay-mismatch"):
                replay(panel, candidate, "JEA-B", profile, folder=folder, expected_tip=prefix.tip)
        failed = replay(panel, tape, "JEA-B", "adverse", folder=folder, expected_tip=prefix.tip)
        self.assertEqual(failed.failure, "conflicting-identity")
        self.assertFalse(failed.sealed)
        self.assertEqual(failed.rows, prefix.rows)
        recovered = replay(panel, tape, "JEA-B", "adverse", folder=folder, expected_tip=failed.tip)
        self.assertEqual(recovered, failed)
