"""S02 ICT/H08 capacity injection. Isolated admission only, never a scored account."""

from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from forex_demo_lab.program23.checkpoint import Checkpoint, Delivery, Plan
from forex_demo_lab.program23.civil import Session
from forex_demo_lab.program23.cutoffs import Partition
from forex_demo_lab.program23.events import Watermark
from forex_demo_lab.program23.intents import Signal
from forex_demo_lab.program23.raid_review import run

from . import peer_tapes
from .raid_tapes import BASE, DAY, END, FILL, M, M5, N, at, fixture, midnight


def admission(policy, tape, instruction):
    """Keep the actual M and N, activation and fills. Only A gets the older claim."""
    start, end = midnight() + M, midnight() + at(9)
    plan = Plan(policy, "base", sessions=(Session(DAY, start, end),), frames=("M5",),
                known_ms=start - 1, partition=Partition(end - 1, end - 1, end))
    old = Signal(1, "buy", BASE + 1200, BASE + 1700, midnight() + END,
                 limit=BASE + 1350, frame="M5")
    offers = {midnight() + END: (instruction,)}
    if policy == "ICT-A":
        offers[midnight() + N] = (old,)
        # Deliberately resubmit the consumed origin at a new publication
        # while flat, with time and price both still valid for activation.
        offers[midnight() + END + M5] = (instruction,)
    selected = [e for e in tape if start <= e.receipt_ms < end
                and not (type(e) is Watermark and e.until_ms <= start)]
    selected.append(Watermark(seq=1, order=1, receipt_ms=end, until_ms=end))
    deliveries = tuple(Delivery(replace(e, seq=n, order=n),
                                signals=offers.get(e.until_ms, ()) if type(e) is Watermark else ())
                       for n, e in enumerate(selected, 1))
    return plan, deliveries


class CapacityTests(unittest.TestCase):
    def test_h08_capacity_restart_preserves_an_occupied_veto_and_a_free_peer_order(self):
        # Complete a genuine paired chart first. A prior protected position
        # on this date is impossible on the normal one-attempt daily path.
        changes = ((END + 5000, 1700, 10), (END + 60000, 1400, 10), (FILL, 1400, 10),
                   (END + M5 + 4000, 1400, 10), (END + M5 + 60000, 1330, 10),
                   (END + M5 + 120000, 2000, 10))
        study, tape = fixture(overrides=changes)
        peer = peer_tapes.fixture(study)
        a, h = (run(study, tape, policy, "base", peer=peer).outcomes[-1]
                for policy in ("ICT-A", "ICT-H"))
        self.assertTrue(h.peer.admitted)
        self.assertEqual((a.signal, a.published_ms), (h.signal, h.published_ms))
        self.assertEqual(a.published_ms, midnight() + END + 1000)
        self.assertNotEqual(a.signal.origin, 1)

        # The two temporary S09 stores have no path into the comparison books.
        pa, da = admission("ICT-A", tape, a.signal)
        ph, dh = admission("ICT-H", tape, h.signal)
        self.assertEqual([x.event for x in da], [x.event for x in dh])
        cut = next(i for i, d in enumerate(da, 1) if d.event.receipt_ms == a.published_ms)
        self.assertEqual(da[cut - 1], dh[cut - 1])
        folder = Path(self.enterContext(TemporaryDirectory(dir="/tmp")))
        with Checkpoint.create(folder, pa, da) as busy:
            busy.advance(cut)
            veto = busy.results[-1]
            self.assertEqual(veto.blocked, (a.signal.origin,))
            self.assertIsNone(veto.selected)
            self.assertTrue(veto.before.held)
            self.assertEqual(veto.before.stop, BASE + 1199)
            self.assertEqual(veto.active.signal.origin, 1)
            self.assertEqual(veto.before.commitment, busy.state.commitment)
            self.assertEqual(veto.prior, busy.active)
            self.assertFalse(veto.fills)
            tip, protected = busy.digest, busy.state

        with Checkpoint.resume(folder, pa, da, expected_tip=tip) as busy:
            self.assertEqual((busy.results[-1], busy.state), (veto, protected))
            busy.advance(len(da) - cut)
            busy.seal()
            retry, = (r for r in busy.results[cut:] if r.signals)
            self.assertFalse(retry.before.occupied or retry.active or retry.vetoes)
            self.assertIsNone(retry.selected)
            self.assertEqual(retry.blocked, (a.signal.origin,))
            self.assertEqual([r.selected for r in busy.results if r.selected], [1])
            self.assertEqual([(f.kind, f.price - BASE) for r in busy.results for f in r.fills],
                             [("entry", 1350), ("target", 1700)])

        free = Path(self.enterContext(TemporaryDirectory(dir="/tmp")))
        with Checkpoint.create(free, ph, dh) as eligible:
            eligible.advance(len(dh))
            eligible.seal()
            rows = eligible.results
            self.assertEqual(rows[cut - 1].selected, h.signal.origin)
            self.assertEqual(rows[cut - 1].active.ready_ms, h.ready_ms)
            self.assertFalse(any(r.blocked for r in rows))
            reserve, = (r for r in rows if "reserve" in r.actions)
            entry, = (r for r in rows if r.update.entered)
            self.assertEqual(reserve.update.step.event.receipt_ms, h.activation.receipt_ms)
            self.assertEqual(entry.update.step.event.receipt_ms, h.entry.receipt_ms)
            self.assertEqual(entry.update.protected, BASE + 1179)
            self.assertEqual(tuple(f for r in rows for f in r.fills), h.fills)
            self.assertEqual([f.kind for f in h.fills], ["entry", "target"])
            self.assertFalse(eligible.state.occupied)
