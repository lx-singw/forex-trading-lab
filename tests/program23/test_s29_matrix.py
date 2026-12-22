"""S04 CL/V03 and JEA/V06 as projections of two invented S28 reports."""

from collections import Counter
from dataclasses import replace
from fractions import Fraction as F
from itertools import combinations, product
from unittest import TestCase

from forex_demo_lab.program23 import matrix, study
from forex_demo_lab.program23.events import InputError
from forex_demo_lab.program23.outcomes import Opportunity, example
from forex_demo_lab.program23.panel import CORE, PROFILES, REFERENCES
from forex_demo_lab.program23.reporting import _value


DEV, VAL = "development", "validation"
PANELS = tuple(product((DEV, VAL), ("base", "adverse")))
CL = ("CL-A", "CL-B", "CL-C")
JEA = ("JEA-A", "JEA-B", "JEA-C", "JEA-D")
CONTROLS = ("CASH", "C00", "C01", "C02", "C03", "C04", "C05", "C06", "C07", "C08",
            "UNANIMOUS", "AGREE2")


def _fixture(partition):
    days = (10959, 10960) if partition == DEV else (10966, 10967)
    ledgers = []
    for p, cost in product(CORE, PROFILES):
        fault = partition == DEV and cost == "adverse"
        if fault and p == "C03":
            continue
        daily = {"CL-A": (-3, 0), "JEA-A": (1, 2), "JEA-B": (1, -1), "C03": (0, 6)}
        row = example(p, partition, cost, days, daily.get(p, (0, 0)))
        if p == "CL-B":
            skipped = Opportunity("sample", "shared", days[0], True, False, False, False,
                                  "spread", F(0))
            row = replace(row, skips=(skipped,))
        if fault and p == "CL-C":
            row = replace(row, outage_days=(days[1],))
        ledgers.append(row)
    return study.build(study.Calendar(partition, days), tuple(reversed(ledgers)))


def _panel(rows, partition, profile):
    return [r for r in rows if (r.partition, r.profile) == (partition, profile)]


class MatrixTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dev = _fixture(DEV)
        cls.val = _fixture(VAL)
        cls.data = matrix.inventory(cls.dev, cls.val)

    def test_program(self):
        program = self.data.combined
        self.assertEqual((len(program.core), len(program.extensions)), (42, 10))
        self.assertEqual(sum(c.policy in program.core for c in program.cells), 168)
        self.assertEqual(len(program.cells), 208)
        self.assertEqual({(c.partition, c.profile, c.policy) for c in program.cells},
                         set(product((DEV, VAL), PROFILES, study.ALL)))
        self.assertEqual(sum(c.status == "withheld" for c in program.cells), 40)
        self.assertEqual(len(program.pairs), 3036)
        for key in PANELS:
            rows = _panel(program.pairs, *key)
            self.assertEqual(Counter(p.group for p in rows),
                             dict(internal=253, control=276, extension=230))
            self.assertEqual(len({frozenset((p.left, p.right)) for p in rows}), 759)
        self.assertEqual(len(_value(self.data)["combined"]["pairs"]), 3036)

    def test_cl_v03_inventory(self):
        cl = self.data.cl
        self.assertEqual(cl.core, CL + CONTROLS)
        self.assertEqual((len(cl.cells), len(cl.pairs)), (100, 276))
        core = [(c.partition, c.profile, c.policy) for c in cl.cells if c.policy in cl.core]
        self.assertEqual(len(core), 60)
        self.assertCountEqual(core, product((DEV, VAL), PROFILES, CL + CONTROLS))
        for key in PANELS:
            rows = _panel(cl.pairs, *key)
            self.assertEqual(Counter(p.group for p in rows),
                             dict(internal=3, control=36, extension=30))

    def test_cl_v03_common_bindings(self):
        all_rows = self.data.combined.cells
        for report in (self.dev, self.val):
            receipts = {(panel.profile, c.policy): c.ledger_digest
                        for panel in report.panels for c in panel.cells}
            for row in self.data.cl.cells:
                if row.partition == report.calendar.partition:
                    self.assertEqual(row.days, report.calendar.days)
                    self.assertEqual(row.input_digest, report.input_digest)
                    self.assertEqual(row.ledger_digest, receipts[row.profile, row.policy])
                    self.assertIn(row, all_rows)
        self.assertNotEqual(self.dev.input_digest, self.val.input_digest)
        bad = replace(self.dev, input_digest=self.val.input_digest)
        with self.assertRaisesRegex(InputError, "matrix-input-digest"):
            matrix.inventory(bad, self.val)
        base, adverse = self.dev.panels
        a, *others = base.cells
        changed = replace(a, outcome=replace(a.outcome, days=self.val.calendar.days))
        swapped = replace(base, cells=(changed, *others))
        with self.assertRaisesRegex(InputError, "matrix-cell-alignment"):
            matrix.inventory(replace(self.dev, panels=(swapped, adverse)), self.val)

    def test_cl_v03_statuses(self):
        rows = {c.policy: c for c in _panel(self.data.cl.cells, DEV, "adverse")}
        self.assertEqual((rows["CL-C"].status, rows["CL-C"].reason, rows["CL-C"].net),
                         ("invalid", "unobserved-prices", None))
        self.assertEqual((rows["C03"].status, rows["C03"].reason, rows["C03"].trades),
                         ("unavailable", "missing-adapter", None))
        self.assertEqual((rows["CL-B"].trades, rows["CL-B"].vetoes, rows["CL-B"].net),
                         (0, (("spread", 1),), 0))
        self.assertEqual((rows["C00"].status, rows["C00"].net, rows["C00"].vetoes),
                         ("complete-without-trades", 0, ()))
        self.assertEqual((rows["CL-A"].status, rows["CL-A"].net),
                         ("complete-with-trades", -3))
        self.assertTrue(all(r.net is None and r.mean is None for r in self.data.cl.pairs
                            if r.status != "complete"))

    def test_jea_v06_inventory(self):
        jea = self.data.jea
        self.assertEqual(jea.core, JEA + CONTROLS)
        rows = [(c.partition, c.profile, c.policy) for c in jea.cells if c.policy in jea.core]
        self.assertEqual(len(rows), 64)
        self.assertCountEqual(rows, product((DEV, VAL), PROFILES, JEA + CONTROLS))

    def test_jea_v06_cash(self):
        self.assertEqual(CONTROLS, REFERENCES)
        cash = [c for c in self.data.jea.cells if c.policy == "CASH"]
        self.assertEqual([(c.partition, c.profile) for c in cash], list(PANELS))
        self.assertEqual(len({c.ledger_digest for c in cash}), 4)
        self.assertTrue(all((c.trades, c.net) == (0, 0) for c in cash))
        self.assertEqual(cash, [c for c in self.data.cl.cells if c.policy == "CASH"])

    def test_jea_v06_missing(self):
        # A valid base and both validation rows cannot supply the missing adverse C03.
        c03 = [c for c in self.data.jea.cells if c.policy == "C03"]
        self.assertEqual([c.net for c in c03], [6, None, 6, 6])
        missing = [p for p in _panel(self.data.jea.pairs, DEV, "adverse") if p.right == "C03"]
        self.assertEqual([p.left for p in missing], list(JEA))
        self.assertTrue(all((p.status, p.net, p.mean) == ("unavailable", None, None)
                            for p in missing))
        self.assertEqual(sum(p.status == "unavailable" for p in self.data.jea.pairs), 4)

    def test_jea_v06_extensions(self):
        jea = self.data.jea
        self.assertEqual((len(jea.cells), len(jea.pairs)), (116, 424))
        self.assertEqual(jea.extensions, CL + study.WITHHELD)
        self.assertTrue(all(row in self.data.combined.cells for row in jea.cells))
        self.assertEqual(sum(r.status == "withheld" for r in jea.cells), 40)
        self.assertEqual(sum(r.status == "withheld" for r in jea.pairs), 160)
        # JEA-A minus CL-A, reversing the combined descriptive sign exactly once.
        def pick(view, left, right):
            return next(p for p in _panel(view.pairs, VAL, "base")
                        if p.left == left and p.right == right)
        a = pick(jea, "JEA-A", "CL-A")
        b = pick(self.data.combined, "CL-A", "JEA-A")
        self.assertEqual((a.group, a.net, a.mean), ("extension", 6, 3))
        self.assertEqual((b.group, b.net, b.mean), ("internal", -6, -3))

    def test_jea_v06_pairs(self):
        for key in PANELS:
            rows = _panel(self.data.jea.pairs, *key)
            for group, expected in (("control", product(JEA, CONTROLS)),
                                    ("internal", combinations(JEA, 2)),
                                    ("extension", product(JEA, CL + study.WITHHELD))):
                self.assertCountEqual([(r.left, r.right) for r in rows if r.group == group], expected)
            self.assertEqual(Counter(p.group for p in rows),
                             dict(internal=6, control=48, extension=52))

    def test_faults(self):
        base, adverse = self.dev.panels
        first, *others = base.pairs
        forged = replace(first, contrast=replace(first.contrast, net=F(999)))
        corrupt = (
            replace(base, cells=base.cells[:-1]),
            replace(base, cells=(base.cells[1], *base.cells[1:])),
            replace(base, pairs=tuple(others)),
            replace(base, pairs=(replace(first, group="incumbent"), *others)),
            replace(base, pairs=(forged, *others)),
            replace(base, pairs=base.pairs[::-1]),
            replace(base, cells=(*base.cells[:-1], replace(base.cells[-1], status="unavailable"))),
        )
        for panel in corrupt:
            with self.assertRaises(InputError):
                matrix.inventory(replace(self.dev, panels=(panel, adverse)), self.val)
        with self.assertRaises(InputError):
            matrix.inventory(self.val, self.dev)
        with self.assertRaises(InputError):
            matrix.inventory(replace(self.dev, panels=(adverse, base)), self.val)
        overlap = study.build(study.Calendar(DEV, self.val.calendar.days), ())
        with self.assertRaisesRegex(InputError, "matrix-overlap"):
            matrix.inventory(overlap, self.val)
