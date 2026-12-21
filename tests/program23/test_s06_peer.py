"""Causal peer timing only. ICT admission, instructions and funding remain later work."""

from dataclasses import FrozenInstanceError, replace
import unittest

from forex_demo_lab.program23.bars import Bar
from forex_demo_lab.program23.events import InputError
from forex_demo_lab.program23.peer import diagnose_peer, peer_at

from .timing import SCENARIOS


M5 = 300_000


def candle(symbol, slot, order, low):
    # The relative S04 clock sets t=0 one second after the end of N.
    start = slot * M5
    return Bar(symbol=symbol, frame="M5", start_ms=start, end_ms=start + M5, slot=slot,
               open=low + 20, high=low + 30, low=low, close=low + 10,
               published_ms=start + M5 + 1000, order=order)


EUR = tuple(candle("EURUSD", i, order, low)
            for i, (order, low) in enumerate(((1, 1180), (3, 1210), (6, 1340))))
GBP = tuple(candle("GBPUSD", i, order, low)
            for i, (order, low) in enumerate(((2, 5300), (4, 5305), (5, 5290))))
AT = 3 * M5 + 1000


class PeerTimingTests(unittest.TestCase):
    def test_s04_equal_receipt_with_proven_delivery_order(self):
        trace = SCENARIOS["peer-ordered-equality"]
        gbp, eur = trace.tape
        self.assertEqual(gbp.receipt_ms, eur.receipt_ms)
        self.assertLess(gbp.seq, eur.seq)
        decision = peer_at(EUR, GBP, ordered=True)
        self.assertEqual((decision.cutoff_ms, decision.cutoff_order), (AT, 6))
        self.assertEqual(decision.status, "timely")
        self.assertEqual(decision.aligned, GBP)
        # The same millisecond with the two publications reversed is a miss.
        delayed = (*GBP[:2], replace(GBP[2], order=7))
        missed = peer_at(EUR, delayed, ordered=True)
        self.assertEqual(missed.status, "unknown")
        self.assertEqual(missed.aligned, ())
        self.assertEqual(diagnose_peer(missed, delayed), "late")

    def test_s04_peer_100ms_late_never_enters_decision(self):
        eu, gb = SCENARIOS["peer-late"].tape
        delay = gb.receipt_ms - eu.receipt_ms
        self.assertEqual(delay, 100)
        prefix = peer_at(EUR, GBP[:2], ordered=True)
        self.assertEqual(prefix.status, "unknown")
        self.assertEqual(diagnose_peer(prefix, GBP[:2]), "unknown")
        for low in (5290, 5300, 5305):
            suffix = replace(candle("GBPUSD", 2, 7, low), published_ms=AT + delay)
            full = (*GBP[:2], suffix)
            self.assertEqual(peer_at(EUR, full, ordered=True), prefix)
            self.assertEqual(diagnose_peer(prefix, full), "late")
            self.assertEqual(diagnose_peer(prefix, full, reliable=False), "unknown")
            self.assertEqual(prefix.aligned, ())
        with self.assertRaises(FrozenInstanceError):
            prefix.ordered = False

    def test_unknown_tie_unqualified_and_inconsistent_order(self):
        for decision in (peer_at(EUR, GBP, ordered=False),
                         peer_at(EUR, GBP, ordered=True, reliable=False),
                         peer_at(EUR, (*GBP[:2], replace(GBP[-1], definition_digest="other")),
                                 ordered=True),
                         peer_at(EUR, (*GBP[:2], replace(GBP[-1], order=6)), ordered=True),
                         peer_at(EUR, (*GBP[:2], replace(GBP[-1], published_ms=AT + 10)),
                                 ordered=True)):
            self.assertEqual((decision.status, decision.aligned), ("unknown", ()))
            self.assertEqual(diagnose_peer(decision, GBP), "unknown")

    def test_uncertain_publication_bounds_with_no_shared_order(self):
        primary = (*EUR[:2], replace(EUR[-1], published_from_ms=AT - 10))
        for offset, expected in ((-11, "timely"), (-10, "unknown"), (1, "late")):
            proof = replace(GBP[-1], published_ms=AT + offset)
            full = (*GBP[:2], proof)
            decision = peer_at(primary, full, ordered=False)
            self.assertEqual(diagnose_peer(decision, full), expected)
        # Nominal upper endpoint looks late, but the bound overlaps the cutoff.
        overlap = (*GBP[:2], replace(GBP[-1], published_ms=AT + 5, published_from_ms=AT - 5))
        decision = peer_at(primary, overlap, ordered=False)
        self.assertEqual(diagnose_peer(decision, overlap), "unknown")
        # Even a claimed order cannot make overlapping S05 envelopes valid.
        for order in (5, 7):
            full = (*GBP[:2], replace(overlap[-1], order=order))
            decision = peer_at(primary, full, ordered=True)
            self.assertEqual(diagnose_peer(decision, full), "unknown")

    def test_missing_misaligned_and_duplicate_intervals_are_not_repaired(self):
        moved = replace(GBP[1], start_ms=M5 - 1000, end_ms=2 * M5 - 1000)
        for peer in ((), GBP[1:], (GBP[0], GBP[2]), (GBP[0], moved, GBP[2]),
                     (GBP[0], GBP[0], *GBP[1:]), (GBP[0], EUR[1], GBP[2])):
            with self.subTest(bars=len(peer)):
                observed = peer_at(EUR, peer, ordered=True)
                self.assertEqual((observed.status, observed.aligned), ("unknown", ()))
                self.assertEqual(diagnose_peer(observed, peer), "unknown")

    def test_utc_alignment_ignores_local_slot_numbers_and_outside_bars(self):
        shifted = tuple(replace(bar, slot=bar.slot + 50) for bar in GBP)
        result = peer_at(EUR, shifted, ordered=True)
        self.assertEqual(result.aligned, shifted)
        for later_low in (5200, 5300, 5500):
            outside = candle("GBPUSD", 3, 7, later_low)
            self.assertEqual(peer_at(EUR, (*shifted, outside), ordered=True), result)

    def test_later_audit_rejects_rewritten_prefix_and_backdated_fill_in(self):
        frozen = peer_at(EUR, GBP[:2], ordered=True)
        different = (replace(GBP[0], low=5299), GBP[1], replace(GBP[2], order=7))
        self.assertEqual(diagnose_peer(frozen, different), "unknown")
        self.assertEqual(diagnose_peer(frozen, GBP), "unknown")
        self.assertEqual(frozen.aligned, ())

    def test_invalid_primary_window_or_missing_proof_of_order(self):
        for primary in ((), (EUR[0],), (EUR[0], EUR[2]), GBP, tuple(reversed(EUR))):
            with self.assertRaises(InputError):
                peer_at(primary, GBP, ordered=True)
        with self.assertRaises(InputError):
            peer_at(EUR, GBP, ordered=1)
