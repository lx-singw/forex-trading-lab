"""S21. Resume at the raid, reservation or first half without repeating a fill."""

from dataclasses import replace
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from forex_demo_lab.program23.journal import RecoveryError
from forex_demo_lab.program23.turn_replay import replay
from forex_demo_lab.program23.turn_review import run

from . import cameron_tapes as c, raid_tapes as r


class RestartTests(unittest.TestCase):
    def folder(self):
        return Path(self.enterContext(TemporaryDirectory(dir="/tmp")))

    def interrupted(self, source, policy, profile, times):
        panel, tape = source
        inputs, stops = [], []
        for e in tape:
            inputs.append(e)
            if e.receipt_ms in times:
                stops.append(len(inputs))
                inputs.append(e)
        self.assertEqual(len(stops), len(times))
        folder = self.folder()
        args = panel, tuple(inputs), policy, profile
        reference = run(*args)
        prefixes, tip = [], None
        for n in stops:
            part = replay(*args, folder=folder, stop=n, expected_tip=tip)
            self.assertFalse(part.failure or part.sealed)
            self.assertTrue(part.rows == reference.rows[:n])
            self.assertEqual(part.state, reference.rows[n - 1].update.state)
            prefixes.append(part)
            tip = part.tip
        sealed = replay(*args, folder=folder, expected_tip=tip)
        self.assertTrue(sealed.rows == reference.rows)
        self.assertTrue(sealed.sealed and not sealed.failure)
        self.assertEqual(sealed.state, reference.state)
        self.assertTrue(all(sealed.rows[n] is None for n in stops))
        self.assertEqual(sum(len(row.execution.signals) for row in sealed.rows if row), 1)
        return prefixes, reference.outcomes[-1]

    def test_recovered_sale_covers_only_the_still_protected_half(self):
        source = c.fixture(short=True, overrides=((c.EXIT, 800, 20),))
        (partial,), o = self.interrupted(source, "CL-C", "base", (c.FIRST,))
        self.assertEqual((partial.state.held, partial.state.stop), (11, c.BASE + 1411))
        self.assertEqual((o.first.receipt_ms, o.exit.receipt_ms), (c.FIRST, c.EXIT))
        self.assertEqual([(f.kind, f.steps, f.price - c.BASE) for f in o.fills],
                         [("entry", 22, 1310), ("first", 11, 1108), ("stop", 11, 1622)])
        self.assertEqual(o.net, Fraction("-13.64"))

    def test_recovered_pivot_raid_and_reservation_make_one_purchase(self):
        source = r.fixture(overrides=((r.FILL, 1310, 10),))
        times = tuple(r.midnight() + t for t in (r.M + 1000, r.N + 4000))
        (raid, order), o = self.interrupted(source, "ICT-F", "adverse", times)
        self.assertEqual(raid.rows[-1].events[-1].stage, "raid")
        self.assertFalse(raid.state.occupied)
        self.assertEqual(order.state.reserved, 16)
        self.assertEqual(order.rows[-1].execution.active.signal.limit, o.path.block.high)
        self.assertEqual([f.kind for f in o.fills], ["entry", "target"])
        self.assertEqual(o.net, Fraction("107.20"))

    def test_changed_inputs_stale_head_and_conflicting_redelivery(self):
        panel, tape = r.fixture()
        folder = self.folder()
        conflict = tape[0], replace(tape[0], ask=tape[0].ask + 1)
        args = panel, conflict, "ICT-F", "base"
        part = replay(*args, folder=folder, stop=1)
        for other in ((panel, conflict, "ICT-F", "adverse"),
                      (panel, tape[:2], "ICT-F", "base"),
                      (replace(panel, known_ms=panel.known_ms - 1), *args[1:])):
            with self.assertRaisesRegex(RecoveryError, "control-replay-mismatch"):
                replay(*other, folder=folder, expected_tip=part.tip)
        result = replay(*args, folder=folder, expected_tip=part.tip)
        self.assertEqual(result.failure, "conflicting-identity")
        self.assertFalse(result.sealed)
        with self.assertRaisesRegex(RecoveryError, "unexpected-head"):
            replay(*args, folder=folder, expected_tip=part.tip)
