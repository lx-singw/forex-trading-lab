"""Independent paired replay receipt and complete prefix checks."""

from contextlib import redirect_stderr, redirect_stdout
from dataclasses import replace
from io import StringIO
from itertools import combinations
import json
import unittest
from unittest.mock import patch

from forex_demo_lab.program23 import (
    InputError, Quote, Receipt, RunMode, Sequencer, Watermark, input_digest, manifest, replay,
)
from forex_demo_lab.program23 import __main__ as command, runs


# Independently reconstructed for the P23-S05/v1 encoding. Do not regenerate
# from the runtime under test when a digest changes.
EXPECTED = Receipt(
    mode=RunMode.INVENTED, count=9, redeliveries=1, final_before_ms=3000,
    config_digest="8af9f025b9ef92a0eb7971733250744deef12d0760d9d741e635f085e11c14a6",
    input_digest="a02902523619965759340f692c4aefccd6bf4f09f1f60fbd70d36c7f89c6b933",
    prefix_digest="e1622baeea528d0024d32cb989c64aca69bd92aa2ec1aad8b6494cc285bf2331",
    run_digest="ebd83c9b5b846a274cd696d02dd0557c37b00de909b79c56d7d8ece7c5bbe7b3",
)


def play(*chunks):
    cursor = Sequencer(symbols=("EURUSD", "GBPUSD"), deadlines_ms=(1000, 3000))
    return tuple(step for chunk in chunks for event in chunk if (step := cursor.push(event)))


class DemonstrationTests(unittest.TestCase):
    def test_receipt_and_every_paired_step(self):
        self.assertEqual(replay(manifest()), EXPECTED)
        tape = runs._load()
        self.assertEqual(input_digest(tape), EXPECTED.input_digest)
        observed = play(tape)
        self.assertEqual(observed[-1].prefix_digest, EXPECTED.prefix_digest)
        self.assertEqual([step.order for step in observed], list(range(1, 10)))
        self.assertEqual([(s.order, s.due_ms) for s in observed if s.due_ms],
                         [(3, (1000,)), (8, (3000,))])
        self.assertEqual([s.final_before_ms for s in observed],
                         [None, None, None, None, None, 1000, 1000, 1000, 3000])
        for stop in range(len(tape) + 1):
            with self.subTest(split=stop):
                early = play(tape[:stop])
                self.assertEqual(early, observed[:len(early)])
                self.assertEqual(play(tape[:stop], tape[stop:]), observed)
                self.assertEqual(play(tape[:stop], tape), observed)

    def test_end_of_input_never_supplies_peer_proof(self):
        tape = runs._load()
        prefix = play(tape[:-1])
        self.assertEqual(prefix[-1].final_before_ms, 1000)
        self.assertEqual(dict(prefix[-1].watermarks), {"EURUSD": 1000, "GBPUSD": 3000})
        # Isolate the completion check even if a bad fixture were re-pinned.
        incomplete = tape[:-1] + (replace(tape[-1], until_ms=2999),)
        with (patch.object(runs, "_load", return_value=incomplete),
              patch.object(runs, "_INPUT", input_digest(incomplete)),
              self.assertRaisesRegex(InputError, "incomplete-replay")):
            replay(manifest())

    def test_equal_timestamp_delivery_order_can_change_what_is_known(self):
        peer = Watermark(seq=1, order=1, symbol="GBPUSD", until_ms=1000, receipt_ms=1002)
        primary = replace(peer, symbol="EURUSD", order=2)
        a = play((peer, primary))
        b = play((replace(primary, order=1), replace(peer, order=2)))
        self.assertEqual(a[1].watermarks, b[1].watermarks)
        self.assertNotEqual(a[1].prefix_digest, b[1].prefix_digest)
        self.assertIsNone(dict(b[0].watermarks)["GBPUSD"])
        self.assertEqual(a[1].final_before_ms, 1000)

    def test_all_six_delivery_interleavings_and_duplicate_subsets(self):
        # Both feeds send quote, proof, boundary quote. All six receipt times
        # tie. Preserve each stream's sequence across every possible merge.
        prefixes = set()
        for eur in combinations(range(1, 7), 3):
            counts = {"EURUSD": 0, "GBPUSD": 0}
            tape, expected = [], []
            for order in range(1, 7):
                symbol = "EURUSD" if order in eur else "GBPUSD"
                counts[symbol] += 1
                args = dict(symbol=symbol, order=order, seq=counts[symbol], receipt_ms=5)
                if counts[symbol] == 2:
                    tape.append(Watermark(**args, until_ms=1))
                else:
                    tape.append(Quote(**args, source_ms=int(counts[symbol] == 3), bid=10, ask=11))
                expected.append(1 if min(counts.values()) >= 2 else None)
            original = play(tape)
            self.assertEqual([s.final_before_ms for s in original], expected)
            prefixes.add(original[-1].prefix_digest)
            for mask in range(64):
                duplicates = [e for i, e in enumerate(tape) if mask & (1 << i)]
                self.assertEqual(play(tape, reversed(duplicates)), original)
        self.assertEqual(len(prefixes), 20)

    def test_command_emits_receipt_only(self):
        output = StringIO()
        with patch("sys.argv", ["program23", "invented"]), redirect_stdout(output):
            self.assertEqual(command.main(), 0)
        self.assertEqual(Receipt(**json.loads(output.getvalue())), EXPECTED)

    def test_command_rejects_paths_and_modes_without_echo(self):
        for args in ([], ["invented", "private.csv"], ["report-only"], ["--source", "private.csv"]):
            out, err = StringIO(), StringIO()
            with (patch("sys.argv", ["program23", *args]), redirect_stdout(out),
                  redirect_stderr(err), patch.object(runs, "_load") as loader):
                self.assertEqual(command.main(), 2)
                loader.assert_not_called()
            self.assertEqual(out.getvalue(), "")
            self.assertNotIn("private.csv", err.getvalue())
