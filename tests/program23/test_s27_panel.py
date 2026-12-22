"""G3 common-tape integration. Inspect every original delivery before releasing a row."""

from dataclasses import replace
from fractions import Fraction as F
from time import monotonic
import unittest
from unittest.mock import patch

from forex_demo_lab.program23 import panel
from forex_demo_lab.program23.evidence import digest

from . import g3_common
from .g3_ledger import audit
from .test_s10_comparison import check_frozen as baseline
from .test_s25_native import check_frozen as challengers


MASTER = "c2ce995ef181e6f9c80c7dd922c73dd3e050b629ed386d756fb3abc4672de494"
TRADES = set(panel.REFERENCES) - {"CASH", "C03"}


class PanelTests(unittest.TestCase):
    def examine(self, profile, reverse):
        path = g3_common.fixture()
        self.assertEqual(digest(path), MASTER)
        original, paired = panel._run, panel.reference
        order, native = [], []
        start = monotonic()

        def checked_reference(p, cost, c, tape):
            report = paired(p, cost, c, tape)
            if p == "C00":
                baseline(report)
            elif p != "CASH":
                challengers(report)
            self.assertEqual((report.scheduled, report.observed), (2, 2))
            native.append(p)
            return report

        def checked(view, cost, master):
            p = view.policy
            self.assertEqual((cost, master), (profile, MASTER))
            self.assertEqual(view.clock.partition, path.clock.partition)
            self.assertEqual(view.clock.funded_ms, path.clock.funded_ms)
            self.assertEqual(bool(view.peer.tape), p == "ICT-H")
            result, rows = original(view, cost, master)
            n = audit(p, cost, rows, funded_ms=view.clock.sessions[0].start_ms, events=view.tape)
            self.assertEqual(n + view.offset, 3965)
            funded = tuple(replace(r.update.step.event, order=i, seq=i)
                           for i, r in enumerate(rows, 1 + view.offset) if r.funded)
            self.assertEqual(funded, path.tape[-31:])
            self.assertEqual(result.entries, (3938,) if p in TRADES else ())
            expected = F("10042.46" if cost == "base" else "10039.90") if p in TRADES else 10000
            self.assertEqual(result.days, ((10991, expected),))
            self.assertEqual((result.state.cash, result.state.equity), (expected, expected))
            order.append(p)
            return result, rows

        with patch.object(panel, "_run", checked), patch.object(panel, "reference", checked_reference):
            results = panel.integrate(path, profile, reverse=reverse)
        self.assertEqual(order, list(reversed(panel.CORE) if reverse else panel.CORE))
        self.assertCountEqual(native, panel.REFERENCES)
        self.assertEqual(tuple(r.policy for r in results), panel.CORE)
        self.assertEqual(len({id(r.state) for r in results}), 42)
        self.assertEqual(len({r.source for r in results}), 4)
        self.assertEqual(digest(path), MASTER)
        print("S27 panel", profile, sum(r.deliveries for r in results), digest(results),
              round(monotonic() - start, 2), "seconds", flush=True)

    def test_integrated(self):
        self.examine("base", False)

    def test_integrated_reverse_adverse(self):
        self.examine("adverse", True)
