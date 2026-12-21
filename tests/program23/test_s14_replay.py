"""S14. Reopen an actual S09 journal, redeliver the last quote and compare all rows."""

from dataclasses import replace
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from forex_demo_lab.program23.cl_replay import replay
from forex_demo_lab.program23.comlucro import Candidate
from forex_demo_lab.program23.journal import RecoveryError

from .cl_tapes import BASE, C, fixture


class RecoveryTests(unittest.TestCase):
    def folder(self):
        return Path(self.enterContext(TemporaryDirectory(dir="/tmp")))

    def check_path(self, panel, tape, policy, stamp, seal):
        index = next(i for i, e in enumerate(tape, 1) if e.receipt_ms == stamp)
        # Deliver an exact duplicate as the first message after the restart.
        tape = tape[:index] + (tape[index - 1],) + tape[index:]
        direct = Candidate(panel, policy, "base")
        rows = tuple(direct.push(e) for e in tape)
        final = direct.finish()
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
        # Expected hash from an independent uninterrupted durable run.
        self.assertEqual(resumed.tip, seal)
        with self.assertRaisesRegex(RecoveryError, "unexpected-head"):
            replay(*args, folder=folder, expected_tip=prefix.tip)
        fills = [(f.kind, f.steps, f.price - BASE)
                 for r in resumed.rows if r for f in r.execution.fills]
        return prefix.state, resumed.state, fills

    def test_a_restart_after_first_half_then_stop(self):
        initial, final, fills = self.check_path(
            *fixture("CL-A", outcome="stop"), "CL-A", C + 4000,
            "338792ef71269e2dfbd188b599ebd4c0612ea934991875c07ea25b4eda9a019a")
        self.assertEqual((initial.held, initial.stop), (11, BASE + 999))
        self.assertEqual(initial.unpaid_exit_fee, Fraction("0.385"))
        self.assertEqual(fills, [("entry", 22, 1095), ("first", 11, 1287), ("stop", 11, 997)])
        self.assertEqual((final.gross, final.fees, final.cash),
                         (Fraction("10.34"), Fraction("1.54"), Fraction("10008.80")))

    def test_b_restart_reserved_sale_then_equal_targets(self):
        initial, final, fills = self.check_path(
            *fixture("CL-B", short=True), "CL-B", C + 2101,
            "c2844d7c0be753020e1731c5951c338576108a4305b0125b2409b4ed2f41affc")
        self.assertEqual((initial.reserved, initial.held), (30, 0))
        self.assertEqual(initial.commitment.plan.stop, BASE + 1411)
        self.assertEqual(fills, [("entry", 30, 1341), ("first", 15, 1201), ("target", 15, 960)])
        self.assertEqual((final.gross, final.fees, final.cash),
                         (Fraction("78.15"), Fraction("2.10"), Fraction("10076.05")))

    def test_policy_cost_and_suffix_changes_withheld_and_fault_retained(self):
        panel, (q, next_quote, *_) = fixture()
        tape = q, replace(q, ask=q.ask + 1)
        folder = self.folder()
        prefix = replay(panel, tape, "CL-A", "base", folder=folder, stop=1)
        for changed, policy, profile in (
                (tape, "CL-B", "base"), (tape, "CL-A", "adverse"), ((q, next_quote), "CL-A", "base")):
            with self.assertRaisesRegex(RecoveryError, "control-replay-mismatch"):
                replay(panel, changed, policy, profile, folder=folder, expected_tip=prefix.tip)
        failed = replay(panel, tape, "CL-A", "base", folder=folder, expected_tip=prefix.tip)
        self.assertEqual(failed.failure, "conflicting-identity")
        self.assertFalse(failed.sealed)
        self.assertEqual(failed.rows, prefix.rows)
        reopened = replay(panel, tape, "CL-A", "base", folder=folder, expected_tip=failed.tip)
        self.assertEqual(reopened, failed)
