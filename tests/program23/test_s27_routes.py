"""G3 independent dispatch witnesses for orders dormant on the common tape."""

import unittest

from forex_demo_lab.program23 import InputError
from forex_demo_lab.program23.evidence import digest
from forex_demo_lab.program23.panel import CANDIDATES, MATCHES, PROFILES, View, _run, account
from forex_demo_lab.program23.raid_peer import Peer

from . import g3_tapes, peer_tapes, raid_tapes
from .g3_ledger import audit


class RouteTests(unittest.TestCase):
    def test_every_chart_route(self):
        # Interleave instances in opposing orders on every observation. Do not
        # equate fills across profiles, even when the same raw signal recurs.
        self.assertEqual(g3_tapes.POLICIES, CANDIDATES + MATCHES)
        counts = {cost: 0 for cost in PROFILES}
        for p in g3_tapes.POLICIES:
            with self.subTest(policy=p):
                c, tape = g3_tapes.fixture(p)
                peer = peer_tapes.fixture(c) if p == "ICT-H" else Peer()
                engines = {cost: account(p, cost, c, peer) for cost in PROFILES}
                rows = {cost: [] for cost in PROFILES}
                for cost, cell in engines.items():
                    expected = g3_tapes.candidate(p, c, cost)
                    self.assertIs(type(cell), type(expected))
                    self.assertEqual(cell.fingerprint(), expected.fingerprint())
                for i, e in enumerate(tape):
                    order = reversed(PROFILES) if i % 2 else PROFILES
                    for cost in order:
                        rows[cost].append(engines[cost].push(e))
                for cost, cell in engines.items():
                    state = cell.finish()
                    self.assertGreater(state.fees, 0)
                    self.assertFalse(state.occupied or state.incidents)
                    entries = sum(bool(r.update.entered) for r in rows[cost] if r)
                    self.assertEqual(entries, 2 if p in ("ICT-C", "ICT-C+1h") else 1)
                    counts[cost] += entries
                    audit(p, cost, rows[cost], events=tape, funded_ms=c.sessions[0].start_ms)
        self.assertEqual(counts, {"base": 32, "adverse": 32})

    def test_peer_disagreement_is_observable_but_uncertainty_is_not(self):
        c, tape = raid_tapes.fixture()
        for mode in ("timely", "contradictory", "late", "tie", "overlap", "missing", "absent"):
            with self.subTest(mode=mode):
                peer = peer_tapes.fixture(c, mode)
                v = View("ICT-H", c, tape, 0, peer)
                if mode in ("tie", "overlap", "missing", "absent"):
                    with self.assertRaisesRegex(InputError, "unresolved-peer-proof"):
                        _run(v, "base", digest(v))
                else:
                    result, _ = _run(v, "base", digest(v))
                    self.assertEqual(bool(result.entries), mode == "timely")
                if peer.tape:
                    with self.assertRaisesRegex(InputError, "misdirected-peer"):
                        account("ICT-A", "base", c, peer)
