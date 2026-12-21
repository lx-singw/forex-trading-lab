"""S05 finality and cross-stream ordering on invented millisecond timelines."""

from dataclasses import replace
import unittest

from forex_demo_lab.program23 import InputError, Quote, Sequencer, Watermark


EUR, GBP = "EURUSD", "GBPUSD"


def quote(symbol, seq, order, source, receipt, *, error=0):
    return Quote(symbol=symbol, seq=seq, order=order, source_ms=source,
                 receipt_ms=receipt, source_error_ms=error, bid=100, ask=110)


def proof(symbol, seq, order, until, receipt):
    return Watermark(symbol=symbol, seq=seq, order=order, until_ms=until,
                     receipt_ms=receipt)


class WatermarkTests(unittest.TestCase):
    def assert_halts(self, cursor, event):
        before = cursor.count, cursor.prefix_digest, cursor.final_before_ms
        with self.assertRaises(InputError):
            cursor.push(event)
        self.assertTrue(cursor.halted)
        self.assertEqual((cursor.count, cursor.prefix_digest, cursor.final_before_ms), before)

    def test_joint_cutoff_waits_for_explicit_proof_on_each_stream(self):
        cursor = Sequencer(symbols=(EUR, GBP))
        self.assertIsNone(cursor.final_before_ms)
        tape = (
            quote(EUR, 1, 1, 900, 950),
            quote(GBP, 1, 2, 800, 950),
            proof(EUR, 2, 3, 1000, 1005),
            quote(EUR, 3, 4, 1000, 1005),
            proof(GBP, 2, 5, 950, 1010),
            proof(EUR, 4, 6, 1200, 1210),
            quote(GBP, 3, 7, 980, 1250),
            proof(GBP, 4, 8, 1300, 1310),
        )
        # The pound event at source 980 is valid even after EUR proves 1200.
        expected = (
            (None, None, None), (None, None, None),
            (1000, None, None), (1000, None, None),
            (1000, 950, 950), (1200, 950, 950),
            (1200, 950, 950), (1200, 1300, 1200),
        )
        history = tuple(cursor.push(event) for event in tape)
        # Inspect the old steps after all later events have arrived.
        for step, event, (eur, gbp, joint) in zip(history, tape, expected, strict=True):
            self.assertEqual((step.order, step.event), (event.order, event))
            self.assertEqual(step.watermarks, ((EUR, eur), (GBP, gbp)))
            self.assertEqual(step.final_before_ms, joint)
        self.assertNotEqual(tape[0].key, tape[1].key)
        self.assertEqual(cursor.final_before_ms, 1200)

    def test_one_feed_can_be_late_even_when_joint_cutoff_is_earlier(self):
        cursor = Sequencer(symbols=(EUR, GBP))
        cursor.push(proof(EUR, 1, 1, 1000, 1001))
        cursor.push(proof(GBP, 1, 2, 900, 1002))
        self.assertEqual(cursor.final_before_ms, 900)
        self.assert_halts(cursor, quote(EUR, 2, 3, 999, 1003))

    def test_half_open_cutoff_uses_whole_source_interval(self):
        for source, error in ((1000, 0), (1001, 1)):
            with self.subTest(source=source, error=error):
                cursor = Sequencer()
                cursor.push(proof(EUR, 1, 1, 1000, 1000))
                step = cursor.push(quote(EUR, 2, 2, source, 1010, error=error))
                self.assertEqual(step.final_before_ms, 1000)
        cursor = Sequencer()
        cursor.push(proof(EUR, 1, 1, 1000, 1000))
        self.assert_halts(cursor, quote(EUR, 2, 2, 1000, 1010, error=1))

    def test_repeated_proof_and_old_redelivery(self):
        cursor = Sequencer()
        old = proof(EUR, 1, 1, 500, 505)
        first = cursor.push(old)
        equal = cursor.push(proof(EUR, 2, 2, 500, 505))
        self.assertEqual(first.final_before_ms, equal.final_before_ms)
        self.assertNotEqual(first.prefix_digest, equal.prefix_digest)
        last = cursor.push(proof(EUR, 3, 3, 600, 605))
        self.assertIsNone(cursor.push(old))
        self.assertEqual(cursor.prefix_digest, last.prefix_digest)
        self.assertEqual((cursor.count, cursor.final_before_ms), (3, 600))
        self.assert_halts(cursor, replace(old, until_ms=499))

    def test_watermark_is_part_of_the_fingerprint(self):
        a = Sequencer().push(proof(EUR, 1, 1, 999, 1000))
        b = Sequencer().push(proof(EUR, 1, 1, 1000, 1000))
        self.assertEqual(a.event.key, b.event.key)
        self.assertNotEqual(a.prefix_digest, b.prefix_digest)

    def test_no_future_or_regressing_proof(self):
        with self.assertRaises(InputError):
            Sequencer().push(proof(EUR, 1, 1, 1001, 1000))
        cursor = Sequencer()
        cursor.push(proof(EUR, 1, 1, 1000, 1005))
        self.assert_halts(cursor, proof(EUR, 2, 2, 999, 1006))

    def test_global_order_and_feed_sequences_are_independent(self):
        for bad in (
            proof(GBP, 2, 2, 1000, 1001),  # pound sequence skipped its first event
            proof(GBP, 1, 3, 1000, 1001),  # gap in global receipt order
            proof(GBP, 1, 1, 1000, 1001),  # two streams claim the same local order
            proof(GBP, 1, 2, 900, 999),    # receipt time reversed across streams
            proof(EUR, 1, 2, 1000, 1001),  # quote and proof reuse a feed identity
        ):
            with self.subTest(bad=bad):
                cursor = Sequencer(symbols=(EUR, GBP))
                cursor.push(quote(EUR, 1, 1, 900, 1000))
                self.assert_halts(cursor, bad)

    def test_unregistered_peer_cannot_publish(self):
        self.assert_halts(Sequencer(), proof(GBP, 1, 1, 1000, 1001))
