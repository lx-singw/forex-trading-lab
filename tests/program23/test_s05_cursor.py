"""Check the invented event cursor against the independent S04 timing tapes."""

from dataclasses import replace
import unittest

from forex_demo_lab.program23 import InputError, Quote, Sequencer

from .harness import compare
from .timing import SCENARIOS


def quote(event, order, **bounds):
    """Translate only the input side of a single-instrument S04 witness."""
    return Quote(seq=event.seq, order=order, source_ms=event.source_ms,
                 receipt_ms=event.receipt_ms, bid=event.bid, ask=event.ask, **bounds)


FIRST = quote(SCENARIOS["ordered-redelivery"].tape[0], 1)
SECOND = replace(FIRST, seq=2, order=2, source_ms=10, receipt_ms=12)
THIRD = replace(SECOND, seq=3, order=3, source_ms=20, receipt_ms=22)


class CursorWitnesses(unittest.TestCase):
    def test_s04_delivery_traces(self):
        # JEA/X03 and ICT/X16. First delivery fixes local order. A gap in
        # source sequence must still be visible with consecutive local orders.
        for name in ("ordered-redelivery", "conflicting-identity",
                     "missing-sequence", "receipt-inversion"):
            with self.subTest(tape=name):
                trace = SCENARIOS[name]
                cursor = Sequencer()
                orders = {}
                observed = []
                for event in trace.tape:
                    order = orders.setdefault(event.seq, len(orders) + 1)
                    try:
                        step = cursor.push(quote(event, order))
                    except InputError as fault:
                        self.assertTrue(cursor.halted)
                        reason = fault.code
                        if reason == "missing-sequence":
                            reason = f"missing-{cursor.count + 1}"
                        observed.append((f"halt-{reason}",))
                    else:
                        observed.append(("ignore-redelivery" if step is None
                                         else f"admit-{step.order}",))
                compare(name, trace.expected, observed)

    def test_identical_prices_and_millisecond_do_not_collapse_distinct_updates(self):
        cursor = Sequencer()
        second = replace(FIRST, seq=2, order=2)
        a = cursor.push(FIRST)
        b = cursor.push(second)
        self.assertEqual((a.order, b.order), (1, 2))
        self.assertNotEqual(a.event.key, b.event.key)
        self.assertNotEqual(a.prefix_digest, b.prefix_digest)
        self.assertEqual(cursor.count, 2)
        self.assertEqual(cursor.prefix_digest, b.prefix_digest)

    def test_redelivery_across_chunk_boundaries_is_inert(self):
        # After a later receipt an old exact replay must not roll the clock
        # back, produce another step, consume a cursor position or rehash.
        tape = (FIRST, SECOND, THIRD)
        reference = Sequencer()
        baseline = [reference.push(event) for event in tape]
        for split in (1, 2, 3):
            with self.subTest(split=split):
                cursor = Sequencer()
                actual = [cursor.push(event) for event in tape[:split]]
                for old in tape[:split]:
                    self.assertIsNone(cursor.push(replace(old)))
                    self.assertEqual(cursor.count, split)
                    self.assertEqual(cursor.prefix_digest, actual[-1].prefix_digest)
                actual.extend(cursor.push(event) for event in tape[split:])
                self.assertEqual(actual, baseline)
                self.assertFalse(cursor.halted)

    def test_prefix_is_independent_of_future_prices(self):
        def play(last):
            cursor = Sequencer()
            return tuple(cursor.push(event) for event in (FIRST, SECOND, last))

        original = play(THIRD)
        changed = play(replace(THIRD, bid=THIRD.bid - 1))
        self.assertEqual(original[:2], changed[:2])
        self.assertEqual(original[2].event.key, changed[2].event.key)
        self.assertNotEqual(original[2].prefix_digest, changed[2].prefix_digest)
        with self.assertRaises(AttributeError):
            original[0].order = 99
        with self.assertRaises(AttributeError):
            original[0].event.bid = 99

    def test_invalid_update_halts_without_advancing_any_accepted_prefix(self):
        for bad, reason in (
            (replace(FIRST, bid=FIRST.bid - 1), "conflicting-identity"),
            (replace(SECOND, receipt_ms=13), "conflicting-identity"),
            (replace(SECOND, tradeable=False), "conflicting-identity"),
            (replace(THIRD, seq=4), "missing-sequence"),
            (replace(THIRD, source_ms=9), "source-inversion"),
            (replace(THIRD, source_ms=11, receipt_ms=11), "receipt-inversion"),
        ):
            with self.subTest(reason=reason, seq=bad.seq):
                cursor = Sequencer()
                cursor.push(FIRST)
                accepted = cursor.push(SECOND)
                for event, code in ((bad, reason), (THIRD, "halted"), (FIRST, "halted")):
                    with self.assertRaises(InputError) as caught:
                        cursor.push(event)
                    self.assertEqual(caught.exception.code, code)
                    self.assertTrue(cursor.halted)
                    self.assertEqual(cursor.count, 2)
                    self.assertEqual(cursor.prefix_digest, accepted.prefix_digest)

    def test_strict_readiness_requires_both_clocks(self):
        # P08. Only test quote eligibility, with no strategy or order actions.
        finality, *events = SCENARIOS["strict-readiness"].tape
        cutoff = finality.receipt_ms + 2000
        eligibility = [quote(event, event.seq).ready_after(cutoff) for event in events]
        self.assertEqual(eligibility, [False, False, False, True, True, True])
        blocked = replace(quote(events[3], events[3].seq), tradeable=False)
        self.assertFalse(blocked.ready_after(cutoff))

    def test_uncertainty_straddling_readiness_is_unresolved(self):
        trace = SCENARIOS["ambiguous-clock"]
        finality, event = trace.tape
        candidate = quote(event, event.seq, source_error_ms=2)
        cutoff = finality.receipt_ms + 2000
        with self.assertRaises(InputError) as caught:
            candidate.ready_after(cutoff)
        compare("ambiguous-clock", trace.expected[1:], [(f"halt-{caught.exception.code}",)])
        self.assertFalse(candidate.ready_after(2003))
        self.assertTrue(candidate.ready_after(1998))
