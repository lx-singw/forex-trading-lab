"""Restart four Inter Equity policies at distinct chart or account transitions."""

from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from forex_demo_lab.program23.evidence import digest
from forex_demo_lab.program23.ie_replay import REVISION, replay
from forex_demo_lab.program23.inter_equity import Candidate
from forex_demo_lab.program23.journal import RecoveryError

from .ie_tapes import U, W, at, fixture


def uninterrupted(panel, tape, policy, profile):
    """Build the expected record chain from a direct run without reopening or SQLite."""
    plan = panel, policy, profile
    run = Candidate(*plan)
    rows = []
    start = ("start", REVISION, plan, len(tape), digest(tape), run.fingerprint())
    tip = digest((0, "", start))
    for i, event in enumerate(tape, 1):
        row = run.push(event)
        rows.append(row)
        state = None
        if row:
            live = [p for p in row.events if not (p.stage == "parent" and p.reason)]
            if (live or row.execution.prior != row.execution.active
                    or row.execution.fills or row.update.carry):
                state = run.fingerprint()
        tip = digest((i, tip, ("delivery", event, row, state, "")))
    final = run.finish()
    seal = digest((len(tape) + 1, tip, ("seal", final, run.fingerprint())))
    return tuple(rows), final, seal


class RecoveryTests(unittest.TestCase):
    def folder(self):
        return Path(self.enterContext(TemporaryDirectory(dir="/tmp")))

    def check_path(self, policy, stamp, profile="base"):
        panel, tape = fixture(compact=True)
        index = next(i for i, e in enumerate(tape, 1) if e.receipt_ms == stamp)
        tape = tape[:index] + (tape[index - 1],) + tape[index:]
        args = panel, tape, policy, profile
        rows, final, seal = uninterrupted(*args)
        folder = self.folder()
        prefix = replay(*args, folder=folder, stop=index)
        self.assertFalse(prefix.sealed or prefix.failure)
        self.assertTrue(prefix.rows == rows[:index])
        self.assertEqual(prefix.state, rows[index - 1].update.state)
        resumed = replay(*args, folder=folder, expected_tip=prefix.tip)
        self.assertTrue(resumed.sealed and not resumed.failure)
        self.assertIsNone(resumed.rows[index])
        self.assertTrue(resumed.rows == rows)
        self.assertEqual((resumed.state, resumed.tip), (final, seal))
        with self.assertRaisesRegex(RecoveryError, "unexpected-head"):
            replay(*args, folder=folder, expected_tip=prefix.tip)
        orders = [r.update.step.event.source_ms for r in resumed.rows if r and r.execution.signals]
        self.assertEqual(orders, [W if policy == "IE-C" else U])
        fills = [f.kind for r in resumed.rows if r for f in r.execution.fills]
        self.assertEqual(fills, ["entry", "target"])
        return prefix

    def test_simple_after_pullback_confirmation(self):
        prefix = self.check_path("IE-S", at(9, 30, 1))
        self.assertFalse(prefix.state.occupied)
        event, = prefix.rows[-1].events
        self.assertEqual(event.stage, "l")
        self.assertIsNone(event.turn.i)

    def test_a_processing_first_breach(self):
        prefix = self.check_path("IE-A", U)
        event, = prefix.rows[-1].events
        self.assertEqual(prefix.state.waiting, event.number)
        self.assertEqual(prefix.state.held, 0)

    def test_b_already_protected(self):
        prefix = self.check_path("IE-B", U + 3000, "adverse")
        self.assertEqual(prefix.state.held, 19)
        self.assertEqual(prefix.rows[-1].execution.actions, ("entry", "protect"))

    def test_c_waiting_for_contact_with_a_free_account(self):
        prefix = self.check_path("IE-C", U, "adverse")
        event, = prefix.rows[-1].events
        self.assertEqual(event.u.source_ms, U)
        self.assertIsNone(event.w)
        self.assertFalse(prefix.state.occupied)

    def test_changed_plan_or_tape_rejected_and_conflict_persists(self):
        panel, (q, other, *_) = fixture(compact=True)
        tape = q, replace(q, ask=q.ask + 1)
        folder = self.folder()
        args = panel, tape, "IE-A", "base"
        prefix = replay(*args, folder=folder, stop=1)
        for changed, policy, profile in (
                (tape, "IE-B", "base"), (tape, "IE-A", "adverse"),
                ((q, other), "IE-A", "base")):
            with self.assertRaisesRegex(RecoveryError, "control-replay-mismatch"):
                replay(panel, changed, policy, profile, folder=folder, expected_tip=prefix.tip)
        with self.assertRaisesRegex(RecoveryError, "invalid-ie-replay"):
            replay(panel, tape, "TM-D", "base", folder=folder, expected_tip=prefix.tip)
        failed = replay(*args, folder=folder, expected_tip=prefix.tip)
        self.assertEqual(failed.failure, "conflicting-identity")
        self.assertFalse(failed.sealed)
        self.assertEqual(failed.rows, prefix.rows)
        self.assertEqual(replay(*args, folder=folder, expected_tip=failed.tip), failed)
