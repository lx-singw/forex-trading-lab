"""S04 inventory and study design checks. No results or simulations."""

from collections import Counter, defaultdict
from itertools import product
import re
import unittest

from .catalogue import SOURCES, frozen, inventory, read_plans, sources, validate
from .harness import Divergence
from .ledgers import LEDGERS
from .timing import SCENARIOS

# Additional unit examples outside the two delivery-tape registries. These
# concern parts of a case only and never replace the native acceptance checks.
EXAMPLES = {
    "test_sizing_boundaries": ("CL/E06", "ICT/H08", "TM/X14"),
    "test_pause_examples": ("CL/E08", "JEA/X12"),
    "test_weekend_reference": ("IE/X11", "ICT/X19"),
    "test_native_and_common_denominators": ("CL/V03", "JEA/V06", "JEA/V07",
                                             "IE/V08", "TM/V09", "ICT/V10"),
    "test_unavailable_question_keeps_its_slot": ("ICT/V10",),
}


class CatalogueTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.originals = sources()
        cls.plans = read_plans()

    def test_bijection(self):
        targets = validate(self.plans, self.originals)
        self.assertEqual(len(targets), 1062)
        self.assertEqual(Counter(p["check"] for p in self.plans), {"test": 339, "audit": 17})
        groups = Counter(p["case"].split("/")[0] for p in self.plans)
        self.assertEqual(groups, {"CL": 44, "JEA": 60, "IE": 64, "TM": 80, "ICT": 108})
        self.assertEqual(self.originals["CL/E01"].kind, "execution")
        self.assertEqual(self.originals["TM/E01"].kind, "entry")
        self.assertEqual(self.originals["ICT/E01"].owner, "ICT-E")

    def test_shared_checks(self):
        shared = defaultdict(set)
        for p in self.plans:
            if p["kind"] != "entry":
                shared[p["topic"]].add(p["case"].split("/")[0])
        self.assertEqual(len(shared), 43)
        self.assertEqual(sum(len(groups) > 1 for groups in shared.values()), 38)
        self.assertEqual(shared["daily-pause"], set(SOURCES))
        index = {p["case"]: p for p in self.plans}
        self.assertEqual(index["CL/S04"]["scope"], "CL/*")
        self.assertIn("inject", index["ICT/H08"]["variants"])
        self.assertIn("reachable", index["ICT/H08"]["variants"])

    def test_no_orphan_witnesses(self):
        from .test_witnesses import AccountingTests

        priorities = set(re.findall(r"^\| (P\d\d) \|",
                                    frozen("docs/strategy-program/s02/PRIORITY.md").decode(), re.M))
        self.assertFalse(SCENARIOS.keys() & LEDGERS.keys())
        joined = set()
        for name, trace in (SCENARIOS | LEDGERS).items():
            self.assertTrue(trace.cases, name)
            self.assertLessEqual(set(trace.cases), self.originals.keys(), name)
            joined.update(trace.cases)
            if name in LEDGERS:
                self.assertTrue(all(k.startswith(trace.order.policy.split("-")[0] + "/")
                                    for k in trace.cases), name)
            else:
                self.assertLessEqual(set(trace.priority), priorities, name)
        self.assertEqual(len(joined), 55)
        for method, keys in EXAMPLES.items():
            self.assertTrue(any(hasattr(group, method) for group in
                                (StudyDesignTests, AccountingTests)), method)
            self.assertLessEqual(set(keys), self.originals.keys())

    def test_corrupted_maps(self):
        a, *tail = self.plans
        for bad, reason in (
                (tail, "missing cases"), ([*tail, tail[-1]], "duplicate case"),
                ([dict(a, case="CL/A00"), *tail], "orphan"),
                ([dict(a, sha256="0" * 64), *tail], "changed source"),
                ([dict(a, sprint="S05"), *tail], "sprint mismatch"),
                ([dict(a, scope="CL-C"), *tail], "policy"),
                ([dict(a, topic="f8"), *tail], "family"),
                ([dict(a, check="skip"), *tail], "unassigned"),
                ([dict(a, variants="only one"), *tail], "variant count"),
                ([dict(a, variants="same|same"), *tail], "duplicate or empty"),
                ([dict(a, variants="buy|"), *tail], "duplicate or empty")):
            with self.subTest(fault=reason), self.assertRaisesRegex(Divergence, reason):
                validate(bad, self.originals)


class StudyDesignTests(unittest.TestCase):
    # Original standalone plans, not authorized attempts. CL/V03, JEA/V06-V07,
    # IE/V08, TM/V09 and ICT/V10. Retain cash separately in each panel.
    DESIGNS = {"CL": (60, 6), "JEA": (64, 9), "IE": (64, 9),
               "TM": (76, 12), "ICT": (96, 21)}

    @staticmethod
    def cells(policies):
        return set(product(policies, ("base", "adverse"), ("development", "validation")))

    def test_native_and_common_denominators(self):
        controls = inventory("controls")
        core = {c["id"] for c in controls if c["kind"] == "core"}
        optional = {c["id"] for c in controls if c["kind"] == "optional"}
        candidates = {p["id"] for p in inventory("participants")}
        planned = {q["id"] for q in inventory("questions")}
        union = set()
        for group, (cell_count, slots) in self.DESIGNS.items():
            members = {i for i in candidates if i.startswith(group + "-")}
            matched = {c["id"] for c in controls if c["parent"] in members}
            policies = members | matched | core
            cells = self.cells(policies)
            questions = {q for q in planned if q.split(">")[0] in members}
            self.assertEqual(len(cells), cell_count)
            self.assertEqual(sum(i == "CASH" for i, _, _ in cells), 4)
            self.assertEqual(len(questions), slots)
            self.assertTrue(all(q.split(">")[1] in policies for q in questions))
            union.update(policies)
        self.assertEqual((len(union), len(self.cells(union))), (42, 168))
        self.assertEqual((len(union | optional), len(self.cells(union | optional))), (52, 208))
        self.assertEqual(len(planned), 57)
        # The older ICT expansion counted only its own four matches.
        old = candidates | core | {c["id"] for c in controls
                                   if c["kind"] == "matched" and c["id"].startswith("ICT-")}
        self.assertEqual((len(self.cells(old)), len(self.cells(old | optional))), (156, 196))

    def test_unavailable_question_keeps_its_slot(self):
        planned = {q["id"] for q in inventory("questions")}
        panel = {q: "invented" for q in planned}
        panel["ICT-H>ICT-A"] = "untestable"
        self.assertSetEqual(planned, set(panel))
        self.assertEqual(sum(q.startswith("ICT-") for q in panel), 21)
        del panel["ICT-H>ICT-A"]
        with self.assertRaisesRegex(AssertionError, "ICT-H>ICT-A"):
            self.assertSetEqual(planned, set(panel))
