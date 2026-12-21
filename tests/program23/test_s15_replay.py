"""S15 recovery across the gap proof and two independent retracement books."""

from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from forex_demo_lab.program23.evidence import digest
from forex_demo_lab.program23.five_minute import Candidate
from forex_demo_lab.program23.five_replay import REVISION, replay
from forex_demo_lab.program23.journal import RecoveryError

from . import mayne_tapes, ote_tapes


def uninterrupted(panel, tape, policy):
    """Construct the expected S09 chain directly, with no journal or recovery."""
    plan = panel, policy, "base"
    run = Candidate(*plan)
    rows = []
    start = ("start", REVISION, plan, len(tape), digest(tape), run.fingerprint())
    tip = digest((0, "", start))
    for i, event in enumerate(tape, 1):
        row = run.push(event)
        rows.append(row)
        state = None
        if row and (row.events or row.update.carry or row.execution.fills
                    or row.execution.prior != row.execution.active):
            state = run.fingerprint()
        tip = digest((i, tip, ("delivery", event, row, state, "")))
    final = run.finish()
    seal = digest((len(tape) + 1, tip, ("seal", final, run.fingerprint())))
    return tuple(rows), final, seal


class RecoveryTests(unittest.TestCase):
    def folder(self):
        return Path(self.enterContext(TemporaryDirectory(dir="/tmp")))

    def check_path(self, panel, tape, policy, stamp):
        index = next(i for i, e in enumerate(tape, 1) if e.receipt_ms == stamp)
        tape = tape[:index] + (tape[index - 1],) + tape[index:]
        rows, final, seal = uninterrupted(panel, tape, policy)
        folder = self.folder()
        args = panel, tape, policy, "base"
        prefix = replay(*args, folder=folder, stop=index)
        self.assertFalse(prefix.sealed or prefix.failure)
        self.assertTrue(prefix.rows == rows[:index])
        self.assertEqual(prefix.state, rows[index - 1].update.state)
        resumed = replay(*args, folder=folder, expected_tip=prefix.tip)
        self.assertTrue(resumed.sealed and not resumed.failure)
        self.assertIsNone(resumed.rows[index])
        self.assertTrue(resumed.rows == rows)
        self.assertEqual(resumed.state, final)
        self.assertEqual(resumed.tip, seal)
        with self.assertRaisesRegex(RecoveryError, "unexpected-head"):
            replay(*args, folder=folder, expected_tip=prefix.tip)
        fills = [f.kind for r in resumed.rows if r for f in r.execution.fills]
        self.assertEqual(fills, ["entry", "target"])
        return prefix

    def test_tm_d_m_published_before_gap_confirmation(self):
        prefix = self.check_path(*mayne_tapes.fixture(), "TM-D", mayne_tapes.N + 100)
        self.assertTrue(prefix.rows[-1].events)
        self.assertEqual((prefix.state.reserved, prefix.state.held), (0, 0))

    def test_ote_reserved_and_midpoint_filled_on_same_tick(self):
        panel, tape = ote_tapes.fixture()
        stamp = ote_tapes.midnight() + ote_tapes.at(8, 54)
        ote = self.check_path(panel, tape, "ICT-B", stamp)
        midpoint = self.check_path(panel, tape, "ICT-B50-ICT", stamp)
        self.assertNotEqual(ote.tip, midpoint.tip)
        self.assertGreater(ote.state.reserved, 0)
        self.assertEqual(ote.state.held, 0)
        self.assertEqual(midpoint.state.reserved, 0)
        self.assertGreater(midpoint.state.held, 0)

    def test_changed_plan_or_tape_rejected_conflict_remains_terminal(self):
        panel, (q, next_quote, *_) = ote_tapes.fixture()
        tape = q, replace(q, ask=q.ask + 1)
        folder = self.folder()
        args = panel, tape, "ICT-B", "base"
        prefix = replay(*args, folder=folder, stop=1)
        for changed, policy, profile in (
                (tape, "ICT-B50-ICT", "base"), (tape, "ICT-B", "adverse"),
                ((q, next_quote), "ICT-B", "base")):
            with self.assertRaisesRegex(RecoveryError, "control-replay-mismatch"):
                replay(panel, changed, policy, profile, folder=folder, expected_tip=prefix.tip)
        with self.assertRaisesRegex(RecoveryError, "invalid-five-replay"):
            replay(panel, tape, "TM-D", "base", folder=folder, expected_tip=prefix.tip)
        failed = replay(*args, folder=folder, expected_tip=prefix.tip)
        self.assertEqual(failed.failure, "conflicting-identity")
        self.assertFalse(failed.sealed)
        self.assertEqual(failed.rows, prefix.rows)
        reopened = replay(*args, folder=folder, expected_tip=failed.tip)
        self.assertEqual(reopened, failed)
