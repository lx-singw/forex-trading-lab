"""S20. Change GBPUSD evidence while holding the EURUSD opportunity fixed."""

from dataclasses import replace
import unittest

from forex_demo_lab.program23.events import Quote, Watermark
from forex_demo_lab.program23.raid_review import run

from .peer_tapes import PEER_BASE, fixture as peer_feed
from .raid_tapes import BASE, END, M, M5, N, S, fixture, midnight, two_days


def proof(feed):
    return next(e for e in feed.tape
                if type(e) is Watermark and e.until_ms == midnight() + END)


class PeerTests(unittest.TestCase):
    def same_order(self, short):
        study, tape = fixture(short=short)
        feed = peer_feed(study, short=short)
        a = run(study, tape, "ICT-A", "base").outcomes[-1]
        book = run(study, tape, "ICT-H", "base", peer=feed)
        h = book.outcomes[-1]
        self.assertTrue(book.comparable)
        self.assertEqual((h.peer.status, h.peer.phase), ("admit", "m"))
        self.assertEqual((h.peer.reference - PEER_BASE, h.peer.later - PEER_BASE),
                         (5700, 5710) if short else (5300, 5290))
        self.assertEqual(h.path.n.published_ms, midnight() + END + 1000)
        self.assertEqual(h.peer.cutoff_ms, h.path.n.published_ms)
        self.assertEqual(h.peer.proof_ms, h.path.n.published_ms - 100)
        self.assertEqual(h.peer.proof_key, proof(feed).key)
        for eur, gbp in zip(h.path.window, h.peer.bars, strict=True):
            self.assertEqual((eur.start_ms, eur.end_ms), (gbp.start_ms, gbp.end_ms))
            self.assertEqual((eur.symbol, gbp.symbol), ("EURUSD", "GBPUSD"))
        later = h.peer.bars[1]
        extreme = later.high_key if short else later.low_key
        recorded = next(q for q in feed.tape if q.key == extreme)
        self.assertEqual((recorded.bid, recorded.source_ms),
                         (h.peer.later, midnight() + M + 60000))
        self.assertEqual(a.path.window, h.path.window)
        self.assertEqual(a.signal, h.signal)
        self.assertEqual(h.signal.expires_ms, midnight() + END + 4 * M5)
        self.assertEqual(a.ready_ms, h.ready_ms)
        self.assertEqual(h.ready_ms, midnight() + END + 3000)
        self.assertEqual((h.signal.limit - BASE, h.terms.plan.stop - BASE, h.terms.target - BASE),
                         (1660, 1831, 1010) if short else (1340, 1179, 2000))
        self.assertEqual((a.entry, a.exit, a.terms, a.size, a.fills, a.net),
                         (h.entry, h.exit, h.terms, h.size, h.fills, h.net))
        self.assertEqual(h.entry.symbol, "EURUSD")
        self.assertEqual([f.kind for f in h.fills], ["entry", "target"])

    def test_h01_extended_peer_low_retains_the_original_purchase_and_deadline(self):
        self.same_order(False)

    def test_h02_extended_peer_high_retains_the_mirrored_sale_and_deadline(self):
        self.same_order(True)

    def test_h03_peer_equality_declines_but_one_bid_point_is_an_extension(self):
        study, tape = fixture()
        for mode, status, delta in (("equal", "negative", 0), ("point", "admit", -1)):
            book = run(study, tape, "ICT-H", "base", peer=peer_feed(study, mode))
            item = book.outcomes[-1]
            self.assertTrue(book.comparable)
            self.assertEqual(item.peer.status, status)
            self.assertEqual(item.peer.later - item.peer.reference, delta)
            self.assertEqual(bool(item.signal), delta < 0)
            self.assertEqual(bool(item.fills), delta < 0)

    def test_h04_eur_extension_or_missing_gap_prevents_h_even_with_peer_evidence(self):
        for offset, bid, mode in ((M + 30000, 1179, "timely"),
                                  (M + 30000, 1179, "negative"),
                                  (N + 60000, 1300, "timely")):
            study, tape = fixture(overrides=((offset, bid, 10),))
            item = run(study, tape, "ICT-H", "base", peer=peer_feed(study, mode)).outcomes[-1]
            self.assertIsNone(item.path.proposal("ICT-A"))
            self.assertIsNone(item.peer)
            self.assertIsNone(item.signal)
            self.assertFalse(item.fills)

    def test_h05_only_after_s_and_through_n_counts(self):
        study, tape = fixture()
        # The new low at N.end is already observed when N is published.
        # Only the print one millisecond before that boundary belongs to N.
        for mode, reference, later, status in (("s-only", 5290, 5310, "negative"),
                                                ("after-n", 5300, 5310, "negative"),
                                                ("n", 5300, 5290, "admit")):
            feed = peer_feed(study, mode)
            item = run(study, tape, "ICT-H", "base", peer=feed).outcomes[-1]
            self.assertEqual(item.peer.status, status)
            self.assertEqual((item.peer.reference, item.peer.later),
                             (PEER_BASE + reference, PEER_BASE + later))
            self.assertEqual(bool(item.signal), mode == "n")
            if mode == "n":
                self.assertEqual(item.peer.phase, "n")

    def test_h06_only_finality_moves_by_a_hundred_milliseconds_past_a(self):
        study, tape = fixture()
        early, late = (peer_feed(study, mode) for mode in ("timely", "late"))
        mark = proof(early)
        expected = replace(mark, receipt_ms=mark.receipt_ms + 200)
        self.assertTrue(late.tape == tuple(expected if e == mark else e for e in early.tape))
        a = run(study, tape, "ICT-A", "base").outcomes[-1]
        book = run(study, tape, "ICT-H", "base", peer=late)
        h = book.outcomes[-1]
        self.assertEqual(h.path.window, a.path.window)
        self.assertEqual(proof(late).receipt_ms, a.path.n.published_ms + 100)
        self.assertLess(proof(late).receipt_ms, a.ready_ms)
        self.assertEqual(a.ready_ms, midnight() + END + 3000)
        self.assertTrue(book.comparable)
        self.assertEqual(h.peer.status, "late")
        self.assertEqual(h.peer.proof_ms, proof(late).receipt_ms)
        self.assertFalse(h.peer.bars)
        self.assertIsNone(h.peer.later)
        self.assertFalse(h.signal or h.fills)
        frozen = book.rows[h.path.n.order - 1].peer
        self.assertEqual(frozen.status, "unknown")
        self.assertIsNone(frozen.proof_ms)

    def test_h07_absence_gaps_unproven_ties_and_stale_inputs_withhold_comparison(self):
        study, tape = fixture()
        for mode in ("absent", "missing", "tie", "overlap", "stale"):
            with self.subTest(mode=mode):
                book = run(study, tape, "ICT-H", "base", peer=peer_feed(study, mode))
                item = book.outcomes[-1]
                self.assertIsNotNone(item.path.proposal("ICT-A"))
                self.assertEqual(item.peer.status, "unknown")
                self.assertFalse(item.peer.bars)
                self.assertIsNone(item.peer.later)
                self.assertFalse(book.comparable)
                self.assertFalse(item.signal or item.fills)

    def test_later_outage_cannot_erase_an_earlier_late_proof(self):
        study, tape = two_days()
        feed = peer_feed(study, modes=("late", "missing"))
        book = run(study, tape, "ICT-H", "base", peer=feed)
        tuesday, wednesday = book.outcomes[-2:]
        self.assertEqual(tuesday.reason, "peer-late")
        self.assertEqual(tuesday.peer.proof_ms, tuesday.path.n.published_ms + 100)
        self.assertEqual(wednesday.reason, "peer-unknown")
        self.assertFalse(book.comparable)
        self.assertFalse(tuesday.signal or wednesday.signal)

    def test_contradictory_peer_direction_cannot_be_counted_as_an_extension(self):
        for short in (False, True):
            study, tape = fixture(short=short)
            feed = peer_feed(study, "contradictory", short=short)
            bids = [e.bid - PEER_BASE for e in feed.tape if type(e) is Quote
                    and midnight() + S <= e.source_ms < midnight() + END]
            self.assertEqual((min(bids), max(bids)), (5590, 5700) if short else (5300, 5410))
            book = run(study, tape, "ICT-H", "base", peer=feed)
            item = book.outcomes[-1]
            self.assertIsNotNone(item.path.proposal("ICT-A"))
            self.assertTrue(book.comparable)
            self.assertEqual(item.peer.status, "negative")
            self.assertEqual(item.peer.later - PEER_BASE, 5690 if short else 5310)
            self.assertFalse(item.signal or item.fills)

    def test_before_m_requires_the_intervening_bar_in_both_windows(self):
        study, tape = fixture(shift=M + M5)
        feed = peer_feed(study, "before-m", shift=2)
        item = run(study, tape, "ICT-H", "base", peer=feed).outcomes[-1]
        self.assertEqual(len(item.path.window), 4)
        self.assertEqual((item.peer.status, item.peer.phase), ("admit", "before-m"))
        self.assertEqual(item.peer.later, PEER_BASE + 5290)
        self.assertIsNotNone(item.entry)

    def test_last_provable_millisecond_and_first_late_millisecond(self):
        study, tape = fixture()
        feed = peer_feed(study, "tie")
        simultaneous = proof(feed)
        for delta, expected in ((-1, "admit"), (1, "late")):
            changed = replace(simultaneous, receipt_ms=simultaneous.receipt_ms + delta)
            peer = replace(feed, tape=tuple(changed if e == simultaneous else e for e in feed.tape))
            item = run(study, tape, "ICT-H", "base", peer=peer).outcomes[-1]
            self.assertEqual(item.peer.status, expected)
            self.assertEqual(bool(item.entry), delta < 0)
