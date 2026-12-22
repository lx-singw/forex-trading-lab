"""Active synthetic accounts complement the two bounded S29 paths."""

import csv
from dataclasses import replace
from hashlib import sha256
import os
from pathlib import Path
import runpy
from tempfile import TemporaryDirectory
from unittest import TestCase

from forex_demo_lab.program23 import cl_replay, jea_replay, panel, rehearsal, settled
from forex_demo_lab.program23.events import InputError
from forex_demo_lab.program23.evidence import digest, encode
from forex_demo_lab.program23.jea_b import Confirmed
from forex_demo_lab.program23.journal import RecoveryError
from forex_demo_lab.program23.raid_peer import Peer

from . import cl_tapes as cl, confirm_tapes as jea


HERE = Path(__file__).resolve().parents[2] / "docs/strategy-program/s30"
check_split = runpy.run_path(str(HERE / "witness.py"))["split_trace"]


def projection(tape, receipts):
    for event, row in zip(tape, receipts, strict=True):
        u = row.update
        if u.step.event != event:
            raise ValueError("source substitution")
        s = u.state
        yield event.receipt_ms, (u.step.order, u.entered, u.protected, u.exited,
                                 s.held, s.reserved, s.stop, u.gross, u.fees,
                                 u.carry, s.cash, s.equity)


def crash(folder, args, cut):
    """Send the externally observed tip, then die inside the open journal."""
    read, write = os.pipe()
    pid = os.fork()
    if not pid:
        os.close(read)
        record = cl_replay._Path.record

        def interrupt(path, *a, **kw):
            record(path, *a, **kw)
            if len(path.rows) == cut:
                state = path.run.state
                if (state.held, state.stop) == (11, 110999):
                    if os.write(write, path.receipts[-1].encode("ascii")) == 64:
                        os._exit(83)
                os._exit(84)

        try:
            cl_replay._Path.record = interrupt
            cl_replay.replay(*args, folder=folder)
        finally:
            os._exit(85)
    os.close(write)
    with os.fdopen(read, "rb") as pipe:
        tip = pipe.read()
    _, status = os.waitpid(pid, 0)
    if os.waitstatus_to_exitcode(status) != 83 or len(tip) != 64:
        raise AssertionError("unobserved-interruption")
    return tip.decode("ascii")


class SplitTests(TestCase):
    @classmethod
    def setUpClass(cls):
        clock, tape = cl.fixture(outcome="stop")
        view = panel.View("CL-A", clock, tape, 0, Peer())
        cls.result, cls.direct = panel._run(view, "base", digest(tape))
        cls.tape = tape
        cut = next(i for i, e in enumerate(tape, 1) if e.receipt_ms == cl.C + 4000)
        # Duplicate the last quote on restart. It must not close the remainder.
        repeated = tape[:cut] + tape[cut - 1:cut] + tape[cut:]
        args = clock, repeated, "CL-A", "base"
        with TemporaryDirectory(dir="/tmp") as folder:
            root = Path(folder)
            tip = crash(root, args, cut)
            try:
                cl_replay.replay(*args, folder=root, expected_tip="0" * 64)
            except RecoveryError as fault:
                if "unexpected-head" not in str(fault):
                    raise
            else:
                raise AssertionError("accepted a foreign checkpoint")
            cls.recovered = cl_replay.replay(*args, folder=root, expected_tip=tip)
        cls.rebuilt = cls.recovered.rows[:cut] + cls.recovered.rows[cut + 1:]
        cls.cut = cut

    def test_cl_v07_repeated_inputs(self):
        self.assertTrue(self.recovered.sealed and not self.recovered.failure)
        self.assertIsNone(self.recovered.rows[self.cut])
        self.assertEqual(self.recovered.tip,
                         "338792ef71269e2dfbd188b599ebd4c0612ea934991875c07ea25b4eda9a019a")
        self.assertEqual(self.recovered.state, self.result.state)
        self.assertTrue(self.direct == self.rebuilt)
        for i, (a, b) in enumerate(zip(self.direct, self.rebuilt, strict=True), 1):
            self.assertTrue(encode(a) == encode(b), i)

    def test_cl_v07_normalized(self):
        # Derive separate posted marks and settlements after removing the duplicate.
        records = []
        for rows in (self.direct, self.rebuilt):
            days = [(b.day - 1, b.reference) for row in rows if row.funded
                    for b in row.update.boundaries if b.day > self.result.days[0][0]]
            if not days or days[-1][0] < self.result.days[-1][0]:
                days.append((self.result.days[-1][0], rows[-1].update.state.equity))
            result = replace(self.result, days=tuple(days), state=rows[-1].update.state)
            ledger = settled.convert("development", result, rows)
            self.assertEqual(len(ledger.parents), 1)
            self.assertEqual([x.kind for x in ledger.parents[0].exits], ["first", "stop"])
            records.append(sha256(encode(ledger)).hexdigest())
        self.assertEqual(records[0], records[1])

    def test_cl_v07_every_event(self):
        data = list(projection(self.tape, self.rebuilt))
        self.assertEqual(check_split(data, cl.C), 10_008_800)
        i = self.cut - 1
        t, fields = data[i]
        data[i] = t, (*fields[:6], None, *fields[7:])  # same cash, lost protection
        with self.assertRaisesRegex(ValueError, f"CL-A event {i + 1} "):
            check_split(data, cl.C)


class JeaTests(TestCase):
    def test_jea_v08_sealed_repeat(self):
        clock, tape = jea.fixture()
        with TemporaryDirectory(dir="/tmp") as folder:
            args = clock, tape, "JEA-B", "base"
            first = jea_replay.replay(*args, folder=Path(folder))
            self.assertTrue(first.sealed and not first.failure)
            self.assertEqual(first.tip,
                             "8bbd556a79a8d4b9c82f34dc077174c1108f37e878b8fcd1d26ef6dc412fdf78")
            second = jea_replay.replay(*args, folder=Path(folder), expected_tip=first.tip)
            self.assertTrue(first == second)
            self.assertEqual([f.kind for r in second.rows for f in r.execution.fills],
                             ["entry", "target"])

    def test_jea_v08_candidate_order(self):
        with (HERE.parent / "s27/accounts.csv").open(newline="") as f:
            registry = list(csv.DictReader(f))
        # S27's source table lists incumbents before matched variants.
        # S28/S29 dispatch the candidates, their matches and then the incumbents.
        order = [r["id"] for role in ("candidate", "matched", "incumbent")
                 for r in registry if r["role"] == role]
        for name in ("development", "validation"):
            actual = rehearsal.permit(name, "serial")
            self.assertEqual(actual.keys, tuple((p, c) for c in ("base", "adverse") for p in order))
            keys = list(actual.keys)
            i = order.index("JEA-A")
            keys[i:i + 4] = reversed(keys[i:i + 4])
            with self.assertRaisesRegex(InputError, "altered-mandate"):
                rehearsal.admit(replace(actual, keys=tuple(keys)))

    def test_jea_v08_future_feature(self):
        clock, tape = jea.fixture()
        index = next(i for i, q in enumerate(tape) if q.receipt_ms == jea.T + 10_000)
        q = tape[index]
        change = replace(q, bid=q.bid + 50, ask=q.ask + 50)
        altered = tape[:index] + (change,) + tape[index + 1:]
        self.assertNotEqual(digest(tape), digest(altered))
        prefixes, bars = [], []
        for events in tape, altered:
            account = Confirmed(clock, "base")
            rows = [account.push(e) for e in events]
            account.finish()
            prefixes.append([digest(x) for x in rows[:index]])
            self.assertFalse(any(b.frame == "M15" and b.end_ms == jea.T + jea.M15
                                 for r in rows[:index] for b in r.execution.publication.bars))
            published, = (b for r in rows[index:] for b in r.execution.publication.bars
                          if b.frame == "M15" and b.end_ms == jea.T + jea.M15)
            bars.append(published)
        self.assertGreater(len(prefixes[0]), 100)
        self.assertTrue(prefixes[0] == prefixes[1])
        self.assertEqual(bars[1].high - bars[0].high, 50)
        self.assertEqual(bars[0].published_ms, bars[1].published_ms)

    def test_jea_v08_single_receipt(self):
        clock, tape = jea.fixture()
        i = next(n for n, e in enumerate(tape) if e.receipt_ms == jea.T + 11000)
        changed = tape[:i] + (replace(tape[i], receipt_ms=tape[i].receipt_ms + 1),) + tape[i + 1:]
        self.assertEqual(sum(x != y for x, y in zip(tape, changed, strict=True)), 1)
        self.assertNotEqual(digest(tape), digest(changed))
        with TemporaryDirectory(dir="/tmp") as folder:
            path = Path(folder)
            ref = jea_replay.replay(clock, tape, "JEA-B", "base", folder=path, stop=2)
            with self.assertRaisesRegex(RecoveryError, "control-replay-mismatch"):
                jea_replay.replay(clock, changed, "JEA-B", "base", folder=path,
                                  expected_tip=ref.tip, stop=2)
