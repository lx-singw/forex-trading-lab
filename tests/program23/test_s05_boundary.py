"""P23-S05 run admission tests using invented values and no external inputs."""

from dataclasses import FrozenInstanceError, fields, replace
import unittest
from unittest.mock import patch

from forex_demo_lab.program23 import InputError, RunMode, manifest, replay
from forex_demo_lab.program23 import runs


SENTINEL = "S05-PRIVATE-TEST-VALUE"


class UntrustedPath:
    """Input validation must never resolve, stringify or open a supplied path."""

    def __fspath__(self):
        raise AssertionError("unexpected path resolution")

    def __str__(self):
        raise AssertionError("unexpected path coercion")

    def open(self):
        raise AssertionError("unexpected payload access")


class RunBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.guards = [
            self.enterContext(patch(target, side_effect=AssertionError))
            for target in ("builtins.open", "io.open", "os.open", "os.system",
                           "subprocess.Popen", "socket.socket")
        ]
        self.request = manifest()

    def tearDown(self):
        for guard in self.guards:
            guard.assert_not_called()

    def reject(self, request):
        # A constructor may reject an invalid field even before replay can start.
        with patch("forex_demo_lab.program23.runs._load", side_effect=AssertionError) as load:
            with self.assertRaises(InputError) as caught:
                replay(request())
            load.assert_not_called()
        self.assertNotIn(SENTINEL, str(caught.exception))
        self.assertNotIn(SENTINEL, repr(caught.exception))

    def test_exact_invented_mode_only(self):
        self.assertEqual({m.value for m in RunMode}, {
            "invented", "metadata-review", "development-count", "development-performance",
            "sealed-validation", "report-only",
        })
        self.assertIs(self.request.mode, RunMode.INVENTED)
        for mode in RunMode:
            if mode is not RunMode.INVENTED:
                with self.subTest(mode=mode):
                    self.reject(lambda: replace(self.request, mode=mode))
        for mode in ("invented", "live", "preview", "", None, True):
            with self.subTest(untyped=mode):
                self.reject(lambda: replace(self.request, mode=mode))

    def test_no_path_or_source_aliases(self):
        source = self.request.source
        for value in (
            "./" + source, "../" + source, source + "\0", source + " ", source.swapcase(),
            "unused-2032.csv", "EURUSD-2025-2026.zip", "file:///invented/quotes.csv",
            r"C:\invented\quotes.csv", r"\\invalid\invented\quotes.csv",
            "https://invalid.example/preview?token=" + SENTINEL, UntrustedPath(),
        ):
            with self.subTest(value_type=type(value).__name__):
                self.reject(lambda: replace(self.request, source=value))

    def test_invalid_shape_never_reaches_payload(self):
        fields_only = {f.name: getattr(self.request, f.name) for f in fields(self.request)}
        missing_fields = object.__new__(type(self.request))
        for request in (None, UntrustedPath(), missing_fields, self.request.source, {}, fields_only,
                        dict(fields_only, preview=True), dict(fields_only, credential=SENTINEL),
                        dict(fields_only, order_hook=UntrustedPath())):
            with self.subTest(shape=type(request).__name__):
                self.reject(lambda: request)

    def test_revision_and_digest_binding(self):
        for revision in (0, -1, self.request.revision + 1, float(self.request.revision), True):
            with self.subTest(revision=revision):
                self.reject(lambda: replace(self.request, revision=revision))
        for field in ("input_digest", "config_digest"):
            digest = getattr(self.request, field)
            self.assertRegex(digest, r"^[0-9a-f]{64}\Z")
            changed = ("1" if digest[0] == "0" else "0") + digest[1:]
            for bad in (digest[:-1], digest + "\n", changed, digest.encode(), None, SENTINEL):
                with self.subTest(field=field, value_type=type(bad).__name__):
                    self.reject(lambda: replace(self.request, **{field: bad}))

    def test_frozen_request_and_receipt(self):
        with self.assertRaises(FrozenInstanceError):
            self.request.source = "other"
        receipt = replay(self.request)
        self.assertGreater(receipt.count, 0)
        self.assertEqual(receipt.input_digest, self.request.input_digest)
        self.assertRegex(receipt.prefix_digest, r"^[0-9a-f]{64}\Z")
        with self.assertRaises(FrozenInstanceError):
            receipt.count = 0
        self.assertEqual(receipt, replay(manifest()))

    def test_changed_schedule_fails_before_loading(self):
        with patch.object(runs, "_CUTOFFS", (1000, 3001)):
            self.reject(lambda: self.request)

    def test_tape_binding_precedes_sequencing(self):
        tape = runs._load()
        # Change one valid side while preserving shape, ordering and event key.
        altered = replace(tape[1], ask=tape[1].ask + 1)
        for label, changed in (
            ("altered", (tape[0], altered, *tape[2:])),
            ("reordered", (tape[1], tape[0], *tape[2:])),
            ("truncated", tape[:-1]),
            ("extended", tape + (tape[-1],)),
            ("mutable", list(tape)),
        ):
            with (self.subTest(fault=label),
                  patch.object(runs, "_load", return_value=changed),
                  patch.object(runs, "Sequencer", side_effect=AssertionError) as cursor):
                with self.assertRaisesRegex(InputError, "^tape-mismatch$"):
                    replay(self.request)
                cursor.assert_not_called()

    def test_admission_rechecks_frozen_fields(self):
        # Corrupt a private copy after construction to test admission separately.
        for field, value in (("mode", RunMode.SEALED_VALIDATION), ("source", UntrustedPath()),
                             ("revision", True), ("input_digest", SENTINEL)):
            with self.subTest(field=field):
                altered = replace(self.request)
                object.__setattr__(altered, field, value)
                self.reject(lambda: altered)

    def test_invented_run_needs_no_external_io(self):
        # Positive control for the loader blocked by every rejection test.
        with patch.object(runs, "_load", wraps=runs._load) as load:
            receipt = replay(manifest())
        self.assertGreater(receipt.count, 0)
        load.assert_called_once()
