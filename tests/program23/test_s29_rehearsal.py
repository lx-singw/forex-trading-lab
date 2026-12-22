"""Fixed input, clock, profile, exposure and admission checks for S29."""

from collections import Counter
from dataclasses import replace
from fractions import Fraction as F
from unittest import TestCase
from unittest.mock import patch

from forex_demo_lab.program23 import batch, outcomes, panel, rehearsal as r, shards
from forex_demo_lab.program23.events import InputError
from forex_demo_lab.program23.evidence import digest, encode
from forex_demo_lab.program23.grids import build_grids
from forex_demo_lab.program23.sequence import MAX_EVENTS

from . import g3_common


class RehearsalTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dev, cls.val = (r.source(r.permit(label, "serial")) for label in r.PARTITIONS)

    def test_closed_sources(self):
        self.assertEqual(self.dev, g3_common.fixture())
        self.assertLess(self.dev.clock.partition.end_ms, self.val.clock.sessions[0].start_ms)
        for path, scope, expected, count in zip(
                (self.dev, self.val), r.SCOPES, ((10991,), (11025, 11026)), (31, 304), strict=True):
            self.assertEqual(scope.days, expected)
            self.assertEqual(len(path.tape), scope.deliveries)
            self.assertEqual(digest(path), scope.master)
            self.assertLessEqual(scope.deliveries, MAX_EVENTS)
            self.assertTrue(all(e.symbol == "EURUSD" for e in path.tape))
            self.assertTrue(all(e.symbol == "GBPUSD" for e in path.peer.tape))
            funded = tuple(e for e in path.tape if e.receipt_ms >= scope.funded_ms)
            self.assertEqual(len(funded), count)
            self.assertEqual((funded[0].receipt_ms, funded[-2].receipt_ms, funded[-1].receipt_ms),
                             (scope.funded_ms, scope.end_ms - 1000, scope.end_ms))

    def test_manifest_before_construction(self):
        m = r.permit("development", "serial")
        with patch.object(r, "artificial") as create:
            for key in ("historical", "sealed-validation", "report-only", None, False,
                        "/tmp/invented", "development/../validation"):
                with self.assertRaises(InputError):
                    r.permit(key, "serial")
                with self.assertRaises(InputError):
                    r.permit("development", key)
            for bad in (None, {}, replace(m, version="new"), replace(m, prior="0" * 64),
                        replace(m, keys=m.keys[1:]), replace(m, keys=m.keys[::-1]),
                        replace(m, mode="development-performance"),
                        replace(m, output="../outside"), replace(m, purpose="holdout-preview"),
                        replace(m, scope=replace(m.scope, first_ms=m.scope.first_ms - 1)),
                        replace(m, scope=replace(m.scope, end_ms=r.SCOPES[1].end_ms)),
                        replace(m, scope=replace(m.scope, funded_ms=m.scope.funded_ms + 1)),
                        replace(m, scope=replace(m.scope, master=r.SCOPES[1].master))):
                with self.assertRaises(InputError):
                    r.source(bad)
            create.assert_not_called()

    def test_changed_input_fails_closed(self):
        for other in (self.dev, replace(self.val, tape=(
                replace(self.val.tape[0], bid=self.val.tape[0].bid - 1), *self.val.tape[1:]))):
            with patch.object(r, "artificial", return_value=other):
                with self.assertRaisesRegex(InputError, "changed-synthetic-path"):
                    r.source(r.permit("validation", "odd"))

    def test_two_orderings(self):
        self.assertEqual(len(panel.CORE), 42)
        self.assertEqual(len(set(r.KEYS)), 84)
        for label in r.PARTITIONS:
            single, even, odd = [r.permit(label, k) for k in r.LAYOUTS]
            self.assertEqual(single.keys, r.KEYS)
            self.assertEqual(even.keys, r.KEYS[::2][::-1])
            self.assertEqual(odd.keys, r.KEYS[1::2][::-1])
            self.assertEqual(Counter(even.keys + odd.keys), Counter(r.KEYS))
            self.assertEqual(len({digest(k) for k in (single, even, odd)}), 3)
            self.assertEqual(len({k.scope for k in (single, even, odd)}), 1)

    def test_validation_prefix(self):
        # Nine sessions minus 23 funded hours leave only 193 H1 bars. Both
        # non-reference consumers also require at least 201 before funding.
        path = self.val
        self.assertEqual(len(path.tape), 4082)
        self.assertEqual(sum(not d.regular for d in path.clock.sessions), 1)
        for p in ("CL-C", "JEA-C", "C00", "AGREE2"):
            old, new = panel.view(path, p), r.lane(path, p)
            for v, count in ((old, 193), (new, 209)):
                c = v.clock
                grid, _ = build_grids(c.sessions, ("H1",), c.known_ms, ())
                self.assertEqual(sum(not b.exclusion and b.end_ms <= c.funded_ms for b in grid),
                                 count)
            self.assertEqual(new.tape[-1].receipt_ms, old.tape[-1].receipt_ms)
            self.assertEqual(tuple(replace(q, seq=q.seq + new.offset, order=q.order + new.offset)
                                   for q in new.tape), path.tape[new.offset:])
        self.assertTrue(r.lane(path, "ICT-H").peer.tape)
        self.assertFalse(r.lane(path, "ICT-A").peer.tape)

    def test_overnight_receipt(self):
        scope = r.SCOPES[1]
        item, rows = shards.execute(scope, r.lane(self.val, "C00"), "base")
        result = batch._result(item)
        batch._postings(self.val, result, item["events"])
        ledger = shards._ledger_value(item["ledger"])
        self.assertEqual(encode(ledger), shards.canonical(item["ledger"]))
        self.assertEqual(result.entries, (3782,))
        self.assertEqual(result.state.carry, F("0.66"))
        self.assertEqual(result.days, ((11025, F("9995.38")), (11026, F("9988.12"))))
        self.assertEqual((len(rows), len(ledger.parents)), (2834, 1))
        o = batch._interval(scope, outcomes.summarize(ledger, scope.days), result.state)
        self.assertEqual(o.daily, (F("-4.62"), F("-7.26")))
        self.assertEqual(o.end_ms - o.start_ms, 23 * 3600000)
        self.assertEqual(o.held_ms, 23 * 3600000 - 3101)
        self.assertEqual(o.longest_drawdown_ms, result.state.longest_drawdown_ms)
        with self.assertRaisesRegex(InputError, "changed-result"):
            batch._result(dict(item, trace="0" * 64))
        with self.assertRaises(InputError):
            batch._postings(self.val, result, item["events"] * 2)
        change = [dict(a, carry="0") for a in item["events"]]
        with self.assertRaisesRegex(InputError, "bad-audit-posting"):
            batch._postings(self.val, result, change)
        with self.assertRaisesRegex(InputError, "wrong-closing-balance"):
            batch._postings(self.val, result, [])
