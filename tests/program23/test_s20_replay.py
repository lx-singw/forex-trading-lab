"""S20. Interruption on an unfinished chart, a GBP decision and a live claim."""

from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from forex_demo_lab.program23.journal import RecoveryError
from forex_demo_lab.program23.raid_replay import replay
from forex_demo_lab.program23.raid_review import run

from .peer_tapes import fixture as pound
from .raid_tapes import BASE, END, FILL, M, N, fixture, midnight


class RestartTests(unittest.TestCase):
    def folder(self):
        return Path(self.enterContext(TemporaryDirectory(dir="/tmp")))

    def interrupted(self, policy, profile, offsets, mode="timely", **options):
        study, tape = fixture(**options)
        peer = pound(study, mode, short=options.get("short", False))
        folder = self.folder()
        inputs, stops = [], []
        for e in tape:
            inputs.append(e)
            if e.receipt_ms - midnight() in offsets:
                stops.append(len(inputs))
                inputs.append(e)
        self.assertEqual(len(stops), len(offsets))
        args = study, tuple(inputs), policy, profile
        reference = run(*args, peer=peer)
        prefixes = []
        tip = None
        for n in stops:
            part = replay(*args, peer=peer, folder=folder, stop=n, expected_tip=tip)
            self.assertFalse(part.failure or part.sealed)
            self.assertTrue(part.rows == reference.rows[:n])
            self.assertEqual(part.state, reference.rows[n - 1].update.state)
            prefixes.append(part)
            tip = part.tip
        sealed = replay(*args, peer=peer, folder=folder, expected_tip=tip)
        self.assertTrue(sealed.rows == reference.rows)
        self.assertTrue(sealed.sealed and not sealed.failure)
        self.assertEqual(sealed.state, reference.state)
        self.assertTrue(all(sealed.rows[n] is None for n in stops))
        self.assertEqual(sum(len(r.execution.signals) for r in sealed.rows if r),
                         int(bool(reference.outcomes[-1].signal)))
        with self.assertRaisesRegex(RecoveryError, "unexpected-head"):
            replay(*args, peer=peer, folder=folder, expected_tip=tip)
        return prefixes, sealed

    def test_a_raid_then_protected_purchase(self):
        (s, fill), final = self.interrupted("ICT-A", "base", (M + 1000, FILL))
        self.assertEqual(s.rows[-1].events[-1].stage, "raid")
        self.assertFalse(s.state.occupied)
        self.assertEqual((fill.state.held, fill.state.stop), (14, BASE + 1179))
        self.assertEqual([f.kind for r in final.rows if r for f in r.execution.fills],
                         ["entry", "target"])

    def test_only_a0_proceeds_after_weak_m(self):
        (shift,), final = self.interrupted("ICT-A0", "base", (N + 1000,),
                                           overrides=((M, 1311, 10),))
        self.assertEqual(shift.rows[-1].events[-1].strength.reason, "weak-body")
        self.assertEqual(sum(r.update.entered for r in final.rows if r), 14)

    def test_timely_peer_filter_and_reservation_are_not_renewed(self):
        (decision, pending), final = self.interrupted(
            "ICT-H", "adverse", (END + 1000, END + 4000), short=True)
        self.assertEqual(decision.rows[-1].peer.status, "admit")
        self.assertIsNotNone(decision.state.waiting)
        self.assertTrue(pending.state.reserved)
        self.assertEqual(decision.rows[-1].execution.active.signal,
                         pending.rows[-1].execution.active.signal)
        self.assertEqual([f.price - BASE for r in final.rows if r for f in r.execution.fills],
                         [1660, 1010])
        self.assertFalse(final.audited)

    def test_late_proof_can_only_explain_the_original_miss(self):
        (decision,), final = self.interrupted("ICT-H", "base", (END + 1000,), mode="late")
        self.assertEqual(decision.rows[-1].peer.status, "unknown")
        self.assertFalse(decision.state.occupied)
        (_, verdict), = final.audited
        self.assertEqual(verdict.status, "late")
        self.assertEqual(final.state.cash, 10000)
        self.assertFalse(any(r.execution.fills for r in final.rows if r))

    def test_binding_includes_peer_source_profile_policy_and_conflicting_identity(self):
        study, tape = fixture()
        peer = pound(study)
        folder = self.folder()
        conflict = tape[0], replace(tape[0], ask=tape[0].ask + 1)
        args = study, conflict
        part = replay(*args, "ICT-H", "base", peer=peer, folder=folder, stop=1)
        for policy, profile, evidence in (("ICT-A", "base", peer), ("ICT-H", "adverse", peer),
                                          ("ICT-H", "base", pound(study, "late")),
                                          ("ICT-H", "base", replace(peer, reliable=False))):
            with self.assertRaisesRegex(RecoveryError, "control-replay-mismatch"):
                replay(*args, policy, profile, peer=evidence, folder=folder, expected_tip=part.tip)
        result = replay(*args, "ICT-H", "base", peer=peer, folder=folder, expected_tip=part.tip)
        self.assertEqual(result.failure, "conflicting-identity")
        self.assertFalse(result.sealed)
