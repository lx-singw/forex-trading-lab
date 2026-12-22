"""S22. Restart before M or with an earlier B50 trade still occupying the slot."""

from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from forex_demo_lab.program23.breaker_replay import replay
from forex_demo_lab.program23.breaker_review import run
from forex_demo_lab.program23.journal import RecoveryError

from . import breaker_tapes as bt, depth_tapes as dt


class RestartTests(unittest.TestCase):
    def folder(self):
        return Path(self.enterContext(TemporaryDirectory(dir="/tmp")))

    def resume(self, source, policy, stamp):
        panel, tape = source
        index = next(i for i, e in enumerate(tape, 1) if e.receipt_ms == stamp)
        tape = tape[:index] + (tape[index - 1],) + tape[index:]
        args = panel, tape, policy, "base"
        reference = run(*args)
        folder = self.folder()
        prefix = replay(*args, folder=folder, stop=index)
        self.assertFalse(prefix.failure or prefix.sealed)
        self.assertTrue(prefix.rows == reference.rows[:index])
        self.assertEqual(prefix.state, reference.rows[index - 1].update.state)
        final = replay(*args, folder=folder, expected_tip=prefix.tip)
        self.assertTrue(final.sealed and not final.failure)
        self.assertIsNone(final.rows[index])
        self.assertTrue(final.rows == reference.rows)
        self.assertEqual(final.state, reference.state)
        return prefix, reference

    def test_restart_on_s_proof_preserves_the_original_prices_through_a_gap(self):
        part, book = self.resume(bt.fixture(outcome="gap"), "TM-B", bt.V + bt.M15 + 100)
        sweep, = part.rows[-1].events
        self.assertFalse(sweep.m or part.state.occupied)
        self.assertEqual((sweep.y, sweep.k, sweep.depth), (bt.BASE + 1290, bt.BASE + 1460, F(".71")))
        trade, = book.outcomes
        self.assertEqual(trade.chart.s, sweep.s)
        self.assertEqual(trade.entry, trade.exit)
        self.assertEqual([f.price - bt.BASE for f in trade.fills], [1460, 1198])
        self.assertEqual(trade.net, F("-34.97"))

    def test_broad_restart_on_triple_debit_keeps_protection_and_blocks_the_next_signal(self):
        part, book = self.resume(dt.fixture(), "TM-B50", bt.ROLLOVER)
        self.assertEqual((part.state.held, part.state.stop, part.state.carry),
                         (9, bt.BASE + 1212, F(".81")))
        old, later = book.outcomes
        self.assertEqual((old.carry, old.net), (F("1.08"), F("46.89")))
        self.assertEqual((later.reason, later.net), ("occupied", 0))
        self.assertEqual(book.state.cash, F("10046.89"))
        self.assertEqual(sum(r.update.entered for r in book.rows if r), 9)

    def test_tape_policy_profile_revision_and_stale_tips_fail_closed(self):
        panel, tape = bt.fixture()
        folder = self.folder()
        bad = tape[0], replace(tape[0], ask=tape[0].ask + 1)
        args = panel, bad, "TM-B", "base"
        first = replay(*args, folder=folder, stop=1)
        for other in ((panel, bad, "TM-B50", "base"), (panel, bad, "TM-B", "adverse"),
                      (panel, tape[:2], "TM-B", "base"),
                      (replace(panel, known_ms=panel.known_ms - 1), *args[1:])):
            with self.assertRaisesRegex(RecoveryError, "control-replay-mismatch"):
                replay(*other, folder=folder, expected_tip=first.tip)
        with self.assertRaisesRegex(RecoveryError, "invalid-breaker-replay"):
            replay(panel, bad, "ICT-B50-ICT", "base", folder=folder, expected_tip=first.tip)
        failed = replay(*args, folder=folder, expected_tip=first.tip)
        self.assertEqual(failed.failure, "conflicting-identity")
        self.assertFalse(failed.sealed)
        with self.assertRaisesRegex(RecoveryError, "unexpected-head"):
            replay(*args, folder=folder, expected_tip=first.tip)
