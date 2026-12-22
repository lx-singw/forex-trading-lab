"""Simultaneous S08 pressure after signal selection. No chart inference in this test."""

from dataclasses import replace
from datetime import date
import unittest
from unittest.mock import patch

from forex_demo_lab.program23 import Clock, InputError, Quote, Watermark, panel
from forex_demo_lab.program23.civil import Session
from forex_demo_lab.program23.evidence import encode
from forex_demo_lab.program23.funding import Book
from forex_demo_lab.program23.prices import policy_spec
from forex_demo_lab.program23.raid_peer import Peer
from forex_demo_lab.program23.simulation import Partition, Signal, Simulator

from . import g3_common
from .g3_ledger import audit


AT = 6 * 86400000 + 13 * 3600000
END = AT + 10000
LIMITS = {"CL-A", "CL-B", "CL-C", "JEA-A", "JEA-B", "TM-B", "TM-C", "TM-D",
          "TM-B50", "ICT-A", "ICT-B", "ICT-C", "ICT-F", "ICT-H", "ICT-A0",
          "ICT-B50-ICT", "ICT-C+1h"}


def tape(spread):
    events = [Clock(seq=1, order=1, receipt_ms=AT)]
    for i, (ms, bid, width) in enumerate(((2000, 111400, 10), (2001, 111400, spread),
                                         (3000, 111330, 10), (4000, 110000, 40),
                                         (5000, 113000, 10)), 1):
        events.append(Quote(seq=i, order=i + 1, source_ms=AT + ms, receipt_ms=AT + ms,
                            bid=bid, ask=bid + width))
    events.append(Watermark(order=7, seq=6, receipt_ms=END, until_ms=END))
    return tuple(events)


def engine(p, cost):
    if p == "CASH":
        return Book(cost, funded_ms=AT)
    return Simulator(p, cost, sessions=(Session(date(1970, 1, 7), AT, END),),
                     known_ms=AT - 1, frames=("M5",),
                     partition=Partition(END - 2000, END - 1000, END))


def deliver(sim, p, e, starved):
    if p == "CASH":
        return sim.post(e)
    hourly = p in panel.REFERENCES
    s = Signal(1, "buy", 200 if hourly else 111180, 0 if hourly else 112500,
               END - 2000, limit=111340 if p in LIMITS else None)
    # Same origin in every policy. Offer it again while holding and after the loss.
    return sim.push(e, signals=(s,) if e.order in (1, 4, 6) else (),
                    free=0 if starved == p and e.order == 3 else None)


def batch(cost, *, serial=False, starved=None, spread=10):
    source = tape(spread)
    engines = {p: engine(p, cost) for p in panel.CORE}
    rows = {p: [] for p in engines}
    if serial:
        for p, sim in engines.items():
            rows[p].extend(deliver(sim, p, e, starved) for e in source)
    else:
        for e in source:
            order = reversed(panel.CORE) if e.order % 2 else panel.CORE
            for p in order:
                sim = engines[p]
                rows[p].append(deliver(sim, p, e, starved))
                if e.order == 4 and deliver(sim, p, e, starved) is not None:
                    raise AssertionError("duplicate financial effect")
    for p, sim in engines.items():
        if p != "CASH":
            sim.require_complete()
        if p != starved:
            audit(p, cost, rows[p], funded_ms=AT, events=source)
    return rows


class IsolationTests(unittest.TestCase):
    def test_same_origin_serial_interleaved_and_local_margin_veto(self):
        self.assertEqual({p for p in panel.CORE if p != "CASH"
                          and policy_spec(p).entry == "limit"}, LIMITS)
        for cost in panel.PROFILES:
            alone = batch(cost, serial=True)
            mixed = batch(cost)
            changed = batch(cost, starved="CL-A")
            for p in panel.CORE:
                with self.subTest(p=p, cost=cost):
                    self.assertEqual(encode(alone[p]), encode(mixed[p]))
                    if p != "CL-A":
                        self.assertEqual(encode(mixed[p]), encode(changed[p]))
                    if p == "CASH":
                        self.assertTrue(all(r.state.cash == 10000 for r in mixed[p]))
                        continue
                    claim, tied, timely, fill, loss, retry, close = mixed[p]
                    self.assertEqual((claim.selected, tied.actions), (1, ("wait",)))
                    self.assertEqual(bool(timely.update.state.reserved), p in LIMITS)
                    self.assertTrue(fill.update.state.held and fill.update.state.stop)
                    self.assertTrue(loss.update.state.paused and loss.update.state.cash < 9900)
                    self.assertFalse(retry.update.state.occupied or retry.selected)
                    self.assertEqual(close.update.state.pauses, 1)
                    self.assertEqual(sum(bool(r.update.entered) for r in mixed[p]), 1)
            rejected = changed["CL-A"]
            self.assertTrue(rejected[2].update.rejection)
            self.assertEqual(rejected[-1].update.state.cash, 10000)
            self.assertFalse(rejected[-1].update.state.paused)

    def test_spread_rejection_for_all_41_and_no_retry(self):
        for cost in panel.PROFILES:
            for p, rows in batch(cost, spread=16).items():
                if p != "CASH":
                    self.assertIn("spread", rows[2].vetoes)
                    self.assertFalse(any(r.update.entered for r in rows))
                    self.assertEqual(rows[-1].update.state.cash, 10000)

    def test_unknown_account_missing_evidence_and_failed_lane(self):
        path = g3_common.fixture()
        for p in ("T12_D", "ICT-B50", "TM-B50-ICT", "TORI", None):
            with self.assertRaisesRegex(InputError, "unknown-core-account"):
                panel.view(path, p)
        for bad in ("live", "validation", None):
            with self.assertRaises(InputError):
                panel.integrate(path, bad)
        for bad in (path.tape[:-1], path.tape[1:], path.tape[:1] + path.tape):
            with self.assertRaises(InputError):
                replace(path, tape=bad)
        for peer in (Peer(), replace(path.peer, reliable=False),
                     replace(path.peer, ties=((path.tape[-1].key, path.peer.tape[-1].key),))):
            with self.assertRaises(InputError):
                replace(path, peer=peer)
        with patch.object(panel, "_run", side_effect=InputError("unsettled-core")) as run:
            with self.assertRaisesRegex(InputError, "unsettled-core"):
                panel.integrate(path, "base")
            self.assertEqual(run.call_count, 1)

    def test_failure_quarantines_only_the_bad_engine(self):
        a, b = engine("JEA-A", "base"), engine("ICT-A", "base")
        source = tape(10)
        for e in source[:4]:
            deliver(a, "JEA-A", e, None)
            deliver(b, "ICT-A", e, None)
        with self.assertRaisesRegex(InputError, "conflicting-delivery"):
            deliver(a, "JEA-A", replace(source[3], bid=111329), None)
        self.assertTrue(a.halted and a.state.held)
        self.assertFalse(b.halted)
        for e in source[4:]:
            deliver(b, "ICT-A", e, None)
        b.require_complete()
        self.assertTrue(b.state.paused and not b.state.occupied)
