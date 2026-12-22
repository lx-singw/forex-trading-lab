"""Rehearsal-only channels, negative shards and diagnostic separation."""

from dataclasses import replace
from fractions import Fraction as F
from importlib.util import module_from_spec, spec_from_file_location
from json import loads
from pathlib import Path
import subprocess
from unittest import TestCase
from unittest.mock import patch

from forex_demo_lab.program23 import batch, outcomes, rehearsal as r, shards
from forex_demo_lab.program23.events import InputError
from forex_demo_lab.program23.evidence import encode


HERE = Path(__file__).resolve().parents[2] / "docs/strategy-program/s29"


def helper(name):
    spec = spec_from_file_location("s29_" + name, HERE / (name + ".py"))
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


dispatcher = helper("dispatch")
export = helper("export")


class DispatchTests(TestCase):
    def test_ledger_types(self):
        data = outcomes.example("CL-B", "validation", "adverse", (11025, 11026), (F(7, 9), -4))
        encoded = loads(encode(data))
        self.assertEqual(data, shards._ledger_value(encoded))
        for bad in (0.25, {}, ["other", {}], ["ratio", False, 1], ["ratio", 1, 0],
                    ["tuple", {}], [encoded[0], {}], [encoded[0], dict(encoded[1], secret=1)]):
            with self.assertRaises(InputError):
                shards._ledger_value(bad)

    def test_wrong_scope(self):
        scope = r.SCOPES[0]
        with patch.object(shards, "merge") as merge:
            for bad in (replace(scope, funded_ms=scope.funded_ms - 1000),
                        replace(scope, end_ms=scope.end_ms + 1), r.PARTITIONS[1], object()):
                with self.assertRaisesRegex(InputError, "unregistered-envelope"):
                    batch.reconcile(bad, ())
            merge.assert_not_called()

    def test_incomplete_shards(self):
        with patch.object(r, "source", return_value=None), patch.object(r, "lane") as lane:
            req = r.permit("development", "even")
            cells = [dict(policy=p, cost=c) for p, c in req.keys]
            for wrong in (cells[1:], cells[::-1], cells + cells[:1]):
                with self.assertRaisesRegex(InputError, "shard-order"):
                    shards.pack(req, wrong)
            shard = shards.pack(req, cells)
            for group in ((), (shard,), (shard,) * 3,
                          (dict(shard, digest="0" * 64), shard),
                          (dict(shard, count=True), shard),
                          (dict(shard, cells=cells[1:]), shard)):
                with self.assertRaises(InputError):
                    shards.merge("development", group)
            with self.assertRaisesRegex(InputError, "foreign-shard"):
                shards.merge("validation", (shard, shard))
            with self.assertRaisesRegex(InputError, "wrong-lane"):
                shards.merge("development", (shard, shard))
            lane.assert_not_called()
        with self.assertRaisesRegex(InputError, "missing-workers"):
            batch.close(dict.fromkeys(batch.JOBS[1:]))

    def test_worker_equivalence(self):
        self.assertEqual(dispatcher.JOBS, batch.JOBS)
        channels = {job: object() for job in batch.JOBS}
        # Exact account evidence precedes every comparison. Recombining only
        # the same terminal money with changed execution receipts must fail.
        for field in ("trace", "events", "state", "ledger"):
            a = ({field: "before"},)
            b = ({field: "after"},)
            with patch.object(batch, "reconcile", side_effect=[(a, None, ()), (b, None, ())]):
                with self.assertRaisesRegex(InputError, "worker-trace-disagreement"):
                    batch.close(channels)
        with patch.object(batch, "reconcile", return_value=((), None, ())), \
                patch.object(batch.reporting, "machine", side_effect=[b"one", b"two"]):
            with self.assertRaisesRegex(InputError, "report-disagreement"):
                batch.close(channels)

    def test_broken_pipe_and_interruption(self):
        with patch.object(dispatcher.subprocess, "run") as run:
            for job in (("validation", "dynamic"), ("development", "even", "extra"), "preview"):
                with self.assertRaisesRegex(ValueError, "unknown-worker"):
                    dispatcher.capture(job)
            run.assert_not_called()
            job = dispatcher.JOBS[0]
            for status, data, err in ((-15, b"{", b""), (0, b"{}", b"forbidden"),
                                      (0, b"", b""), (0, b'{"partial":', b""), (0, b"[]", b"")):
                run.return_value = subprocess.CompletedProcess((), status, data, err)
                with self.assertRaises(ValueError) as caught:
                    dispatcher.capture(job)
                self.assertNotIn("forbidden", str(caught.exception))
            run.side_effect = subprocess.TimeoutExpired("worker", 1)
            with self.assertRaisesRegex(ValueError, "worker-interrupted"):
                dispatcher.capture(job)
            args = run.call_args.kwargs
            self.assertEqual((args["env"], args["stdin"], args["close_fds"]),
                             ({}, subprocess.DEVNULL, True))
        with patch.object(dispatcher, "capture", side_effect=ValueError("worker-interrupted")):
            with self.assertRaisesRegex(ValueError, "worker-interrupted"):
                dispatcher.collect()

    def test_output_boundary(self):
        files = dict.fromkeys((*export.COMMON, *export.PARTS), b"evidence")
        expected = export.proof(files)
        self.assertEqual(expected, export.proof(dict(reversed(files.items()))))
        self.assertNotEqual(expected, export.proof(dict(files, **{"cells.csv": b"other"})))
        with self.assertRaises(InputError):
            export.proof(dict(files, extra=b"excess"))
        with self.assertRaisesRegex(InputError, "missing-worker"):
            export.assemble({}, 1, {})
        with self.assertRaisesRegex(InputError, "wall-budget"):
            export._resources({}, export.WALL_LIMIT_NS, 1, files, {})
        with self.assertRaises(InputError):
            export._csv("name amount", (("=bad", 1),))
        self.assertEqual(export._csv("name amount", (("C00", F(-11, 4)),)), b"name,amount\nC00,-11/4\n")

    def test_resource_record(self):
        req = r.permit("development", "even")
        job = req.scope.partition, req.layout
        ticks = [[p, c, 8, 3] for p, c in req.keys]
        rec = dict(timings=ticks, elapsed_ns=350, cpu_ns=130, wall_ns=360, peak_kib=128,
                   bytes=600, envelope=dict(cells=[dict(deliveries=5) for _ in req.keys]))
        summary = export._worker_stats(job, rec)
        self.assertEqual(summary["primary_deliveries"], 210)
        self.assertNotIn("envelope", summary)
        for bad in (dict(rec, timings=ticks[1:]), dict(rec, timings=ticks[::-1]),
                    dict(rec, bytes=0), dict(rec, cpu_ns=1), dict(rec, peak_kib=800000),
                    dict(rec, wall_ns=349), dict(rec, extra="unexpected")):
            with self.assertRaises(InputError):
                export._worker_stats(job, bad)
