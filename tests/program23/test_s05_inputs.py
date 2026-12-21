"""S05 fixtures for source evidence, bounded clocks and supplied schedule cutoffs."""

from dataclasses import replace
import unittest

from forex_demo_lab.program23 import (
    Clock, EventKey, InputError, Quote, Sequencer, Watermark, event_digest, input_digest,
)


FIRST = Quote(seq=1, order=1, source_ms=100, receipt_ms=105, bid=1000, ask=1010)
NEXT = replace(FIRST, seq=2, order=2, source_ms=110, receipt_ms=115)


class InputTests(unittest.TestCase):
    def test_invalid_fields_and_unproven_states(self):
        for field, values in {
            "seq": (0, -1, True, 1.0), "order": (False, 0, "1"),
            "bid": (0, -1, 1011, 2.0, True), "ask": (None, 999, float("nan")),
            "symbol": ("EURUSD.other", "eurusd", "USDJPY", b"EURUSD"),
            "source_ms": (106, 1 << 64), "source_error_ms": (-1, 6, None),
            "receipt_error_ms": (False, 6), "revision": (0, "1"), "segment": (True, -1),
            "complete": (False, 1), "correction": (True, 0), "tradeable": (None, 1),
            "bid_updated": (1, "yes"), "ask_updated": (0, "no"),
        }.items():
            for value in values:
                with self.subTest(field=field, value=value), self.assertRaises(InputError):
                    replace(FIRST, **{field: value})
        with self.assertRaises(InputError):
            replace(FIRST, receipt_ms=(1 << 63) - 1, receipt_error_ms=1)
        with self.assertRaises(InputError):
            replace(FIRST, bid_updated=False, ask_updated=False)

    def test_invalid_cursor_options(self):
        for options in (
                {"symbols": []}, {"symbols": ()}, {"symbols": ("EURUSD", "EURUSD")},
                {"symbols": ("GBPUSD", "EURUSD.sim")}, {"revision": True}, {"segment": -1},
                {"deadlines_ms": [10]}, {"deadlines_ms": (20, 10)}, {"deadlines_ms": (10, 10)},
                {"deadlines_ms": (True,)}, {"max_events": 0}, {"max_events": 4097}):
            with self.subTest(options=options), self.assertRaises(InputError):
                Sequencer(**options)

    def test_missing_or_inconsistent_side(self):
        with self.assertRaisesRegex(InputError, "missing-initial-side"):
            Sequencer().push(replace(FIRST, ask_updated=False))
        for invalid in (replace(NEXT, bid_updated=False, bid=998),
                        replace(NEXT, ask_updated=False, ask=1011)):
            cursor = Sequencer()
            cursor.push(FIRST)
            with self.assertRaisesRegex(InputError, "unflagged-change"):
                cursor.push(invalid)
            self.assertTrue(cursor.halted)
            self.assertEqual(cursor.count, 1)

    def test_snapshots_do_not_alias_inputs_or_prior_exposed_objects(self):
        cursor = Sequencer()
        given = replace(FIRST)
        admitted = cursor.push(given)
        self.assertIsNot(given, admitted.event)
        object.__setattr__(given, "bid", 999)
        self.assertEqual(admitted.event.bid, 1000)
        object.__setattr__(admitted.event, "bid", 998)
        self.assertIsNone(cursor.push(FIRST))
        self.assertEqual(cursor.push(replace(NEXT, bid_updated=False, ask=1011)).event.bid, 1000)

    def test_corruption_before_delivery_never_advances(self):
        broken = replace(FIRST)
        object.__setattr__(broken, "bid", True)
        for bad in (broken, None, "data/something.csv", {}, replace(FIRST, revision=2),
                    replace(FIRST, segment=2)):
            cursor = Sequencer()
            start = cursor.prefix_digest
            with self.assertRaises(InputError):
                cursor.push(bad)
            self.assertEqual((cursor.halted, cursor.count, cursor.prefix_digest), (True, 0, start))

    def test_identity_and_content_have_distinct_jobs(self):
        expected = EventKey("EURUSD", 1, 1)
        self.assertEqual(FIRST.key, expected)
        for change in ({"bid": 999}, {"ask": 1012}, {"source_ms": 99}, {"receipt_ms": 106},
                       {"source_error_ms": 1}, {"receipt_error_ms": 1}, {"order": 2},
                       {"tradeable": False}, {"bid_updated": False}, {"segment": 2}):
            other = replace(FIRST, **change)
            self.assertEqual(other.key, expected)
            self.assertNotEqual(event_digest(FIRST), event_digest(other))
        for change in ({"symbol": "GBPUSD"}, {"revision": 2}, {"seq": 2}):
            self.assertNotEqual(replace(FIRST, **change).key, expected)
        self.assertNotEqual(input_digest((FIRST,)), input_digest((FIRST, FIRST)))
        self.assertNotEqual(input_digest((FIRST, NEXT)), input_digest((NEXT, FIRST)))
        with self.assertRaises(InputError):
            input_digest([FIRST])

    def test_resource_bound_still_accepts_known_redelivery(self):
        cursor = Sequencer(max_events=1)
        step = cursor.push(FIRST)
        self.assertIsNone(cursor.push(FIRST))
        with self.assertRaisesRegex(InputError, "event-budget"):
            cursor.push(NEXT)
        self.assertEqual(cursor.prefix_digest, step.prefix_digest)
        self.assertTrue(cursor.halted)


class ScheduleTests(unittest.TestCase):
    def test_clock_and_cutoffs_are_separate_from_price_and_finality(self):
        cursor = Sequencer(deadlines_ms=(100, 105, 106, 110, 115))
        first = cursor.push(FIRST)
        self.assertEqual(first.due_ms, (100, 105))
        tick = Clock(seq=1, order=2, receipt_ms=110)
        second = cursor.push(tick)
        self.assertEqual(second.due_ms, (106, 110))
        self.assertIsNone(second.final_before_ms)
        self.assertIsNone(cursor.push(tick))
        third = cursor.push(replace(NEXT, order=3))
        self.assertEqual(third.due_ms, (115,))
        self.assertIsNone(third.final_before_ms)

    def test_endpoint_tie_is_due_but_partial_overlap_is_unknown(self):
        message = replace(FIRST, receipt_error_ms=2)  # credible receipt [103,107]
        step = Sequencer(deadlines_ms=(103, 108)).push(message)
        self.assertEqual(step.due_ms, (103,))
        for cutoff in (104, 107):
            cursor = Sequencer(deadlines_ms=(103, cutoff))
            with self.assertRaisesRegex(InputError, "ambiguous-deadline"):
                cursor.push(message)
            self.assertEqual((cursor.halted, cursor.count), (True, 0))

    def test_uncertain_order_and_premature_finality(self):
        cursor = Sequencer()
        cursor.push(replace(FIRST, receipt_error_ms=2))
        with self.assertRaisesRegex(InputError, "receipt-inversion"):
            cursor.push(replace(NEXT, source_ms=101, receipt_ms=108, receipt_error_ms=2))
        cursor = Sequencer()
        cursor.push(replace(FIRST, source_error_ms=2))
        with self.assertRaisesRegex(InputError, "source-inversion"):
            cursor.push(replace(NEXT, source_ms=103, source_error_ms=2))
        with self.assertRaisesRegex(InputError, "premature-watermark"):
            Watermark(seq=1, order=1, until_ms=100, receipt_ms=101, receipt_error_ms=2)

    def test_future_deadlines_cannot_change_prior_steps(self):
        a = Sequencer(deadlines_ms=(110,))
        b = Sequencer(deadlines_ms=(120,))
        self.assertEqual(a.push(FIRST), b.push(FIRST))
        self.assertNotEqual(a.push(NEXT).prefix_digest, b.push(NEXT).prefix_digest)
