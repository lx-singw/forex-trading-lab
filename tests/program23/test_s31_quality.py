"""Quality counterexamples use only short invented sessions and clock bounds."""

from dataclasses import replace
from pathlib import Path
import runpy
from unittest import TestCase

from forex_demo_lab.program23.bars import Bar
from forex_demo_lab.program23.events import InputError
from forex_demo_lab.program23.peer import diagnose_peer, peer_at


S31 = Path(__file__).resolve().parents[2] / "docs/strategy-program/s31"
Q = runpy.run_path(str(S31 / "quality.py"))
M5 = Q["M5"]


class QualityTests(TestCase):
    def setUp(self):
        self.tape = Q["example"]()

    def reject(self, index, code, **fields):
        with self.assertRaisesRegex(InputError, "^" + code + "$"):
            changed = replace(self.tape[index], **fields)
            Q["reconcile"](self.tape[:index] + (changed,) + self.tape[index+1:])

    def test_quiet_slot_needs_finality_and_totals(self):
        self.assertEqual(Q["reconcile"](self.tape), ((2, 0, 2), 0, 899900, 300100, 1, 900000))
        with self.assertRaisesRegex(InputError, "unproven-quiet"):
            Q["reconcile"](self.tape[:-1])
        self.reject(5, "finality", until_ms=3*M5-1)
        self.reject(5, "finality", receipt_ms=3*M5+11)

    def test_duplicate_and_conflict(self):
        self.reject(1, "conflicting-identity", ask=100099)
        for changed in (self.tape[1:], (self.tape[0], *self.tape)):
            with self.assertRaisesRegex(InputError, "control-totals"):
                Q["reconcile"](changed)

    def test_sequence_and_control_are_independent(self):
        with self.assertRaisesRegex(InputError, "missing-sequence"):
            Q["reconcile"](self.tape[:4] + self.tape[5:])
        # Renumber to hide the missing terminal quote. Counts must still catch it.
        proof = replace(self.tape[-1], seq=4, order=4)
        with self.assertRaisesRegex(InputError, "control-totals"):
            Q["reconcile"](self.tape[:4] + (proof,))
        self.reject(2, "control-totals", source_ms=299901)

    def test_revision_reconnect_and_correction(self):
        self.reject(2, "stream-mismatch", revision=2)
        self.reject(2, "stream-mismatch", segment=2)
        self.reject(2, "correction-unsupported", correction=True)
        self.reject(2, "unproven-coverage", complete=False)

    def test_order_and_uncertain_boundary(self):
        self.reject(2, "delivery-order", order=4)
        self.reject(3, "slot-uncertain", source_error_ms=1)
        self.reject(3, "unsupported-source-receipt-order", receipt_error_ms=3)
        self.reject(2, "transport", receipt_ms=299906)

    def test_missing_or_stale_side(self):
        self.reject(0, "missing-initial-side", ask_updated=False)
        self.reject(2, "unflagged-change", bid_updated=False)
        self.reject(2, "side-unavailable", ask_updated=False, ask=self.tape[0].ask)
        self.reject(4, "side-unavailable", tradeable=False)
        self.reject(4, "crossed-quote", ask=100000)

    def test_opening_and_both_mark_deadlines(self):
        self.reject(3, "opening", receipt_ms=600005)
        for index in (2, 4):
            self.reject(index, "mark", source_ms=self.tape[index].source_ms-1)


def history(symbol):
    # Equal publication clocks. For this witness peer proof precedes primary proof.
    return tuple(Bar(symbol=symbol, frame="M5", slot=i, start_ms=i*M5, end_ms=(i+1)*M5,
                     open=10, high=12, low=9, close=11, published_ms=(i+1)*M5+10,
                     order=i*2+(1 if symbol == "GBPUSD" else 2),
                     definition_digest="invented") for i in range(3))


class JointClockTests(TestCase):
    def setUp(self):
        self.a = history("EURUSD")
        self.h = history("GBPUSD")

    def test_equal_clock_needs_proven_order(self):
        timely = peer_at(self.a, self.h, ordered=True)
        self.assertEqual(timely.aligned, self.h)
        tied = peer_at(self.a, self.h, ordered=False)
        self.assertEqual((tied.aligned, diagnose_peer(tied, self.h)), ((), "unknown"))
        later = (*self.h[:-1], replace(self.h[-1], order=7))
        frozen = peer_at(self.a, later, ordered=True)
        self.assertEqual((frozen.aligned, diagnose_peer(frozen, later)), ((), "late"))

    def test_one_ms_late_never_uses_processing_delay(self):
        later = (*self.h[:-1], replace(self.h[-1], published_ms=3*M5+11))
        frozen = peer_at(self.a, later, ordered=False)
        self.assertEqual(diagnose_peer(frozen, later), "late")
        self.assertEqual(frozen.aligned, ())
        self.assertEqual(diagnose_peer(frozen, self.h), "unknown")

    def test_all_three_scheduled_bars_required(self):
        for i in range(3):
            partial = self.h[:i] + self.h[i+1:]
            frozen = peer_at(self.a, partial, ordered=True)
            self.assertEqual(frozen.aligned, ())
            self.assertEqual(diagnose_peer(frozen, partial), "unknown")
            self.assertEqual(diagnose_peer(frozen, self.h), "unknown")

    def test_drift_shift_and_wrong_revision(self):
        self.assertEqual(peer_at(self.a, self.h, ordered=True, reliable=False).status, "unknown")
        for middle in (replace(self.h[1], start_ms=M5-1),
                       replace(self.h[1], definition_digest="other")):
            changed = self.h[0], middle, self.h[2]
            self.assertEqual(peer_at(self.a, changed, ordered=True).status, "unknown")

    def test_disjoint_bounds_and_overlap(self):
        peer = (*self.h[:-1], replace(self.h[-1], published_ms=3*M5+9))
        self.assertEqual(peer_at(self.a, peer, ordered=False).status, "timely")
        primary = (*self.a[:-1], replace(self.a[-1], published_from_ms=3*M5+8))
        self.assertEqual(peer_at(primary, peer, ordered=False).status, "unknown")
