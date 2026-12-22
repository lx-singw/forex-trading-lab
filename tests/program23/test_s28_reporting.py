"""Machine and human evidence must account for every registered slot."""

from collections import Counter
from dataclasses import replace
from fractions import Fraction as F
from hashlib import sha256
from html.parser import HTMLParser
from json import loads
from unittest import TestCase

from forex_demo_lab.program23.events import InputError
from forex_demo_lab.program23.illustration import witnesses
from forex_demo_lab.program23.reporting import html, machine
from forex_demo_lab.program23.study import Calendar, build

from .test_s28_study import preview


JSON_HASH = "f34ef9bcfccb9e77f2ae2c1779a7482c44b69a44e54a9f4d5b3356d4c9e6e729"
HTML_HASH = "4664473a3a3013edc6a224ce25d95f53819ec503a35285f9a36b6c41b7827d01"


class Tables(HTMLParser):
    def __init__(self, page):
        super().__init__()
        self.tables = {}
        self.links = []
        self.ids = []
        self.feed(page)
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if tag == "table":
            self.table = self.tables[attrs["id"]] = []
        elif tag == "tr":
            self.table.append([])
        elif tag == "a":
            self.links.append(attrs["href"])

    def handle_data(self, data):
        if self.lasttag in ("th", "td") and data.strip():
            self.table[-1].append(data)


class ReportingTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = preview()
        cls.data = machine(cls.report)
        cls.page = html(cls.report)
        cls.document = Tables(cls.page.decode())

    def test_receipts(self):
        self.assertEqual(self.report.input_digest, "844911b4eb91b73b0aa75ae1e2087447bb06187923b5500bebf25e585202d5c1")
        self.assertEqual(sha256(self.data).hexdigest(), JSON_HASH)
        self.assertEqual(sha256(self.page).hexdigest(), HTML_HASH)
        self.assertIn(JSON_HASH.encode(), self.page)
        parsed = loads(self.data, parse_float=self.fail)
        self.assertEqual((parsed["scope"], parsed["historical_cells"], parsed["qualified"]),
                         ("INVENTED_ONLY", 0, False))
        self.assertEqual(len(set(parsed["run_digests"])), 3)
        study = parsed["report"]
        self.assertEqual(len(study["panels"]), 2)
        for run in study["runs"]:
            self.assertIn(run["index_digest"].encode(), self.page)
            self.assertEqual((run["seed"], run["draws"]), (20261221, 50000))
            self.assertEqual(sorted(r["rank"] for r in run["results"]), list(range(1, 58)))
        for panel in study["panels"]:
            for cell in panel["cells"]:
                o = cell["outcome"]
                if not cell["ledger_digest"]:
                    self.assertTrue(o is None or o["net"] is None and not o["daily"])
                    continue
                self.assertEqual(sum(map(F, o["daily"])), F(o["net"]))
                self.assertEqual(F(o["net"]), F(o["gross"]) - F(o["fees"]) - F(o["carry"]))
                if cell["policy"] == "CASH":
                    self.assertEqual((o["net"], o["max_drawdown"], o["profit_factor"], o["win_rate"]),
                                     ("0", "0", None, None))
        for q, raw in zip(self.report.questions, study["questions"], strict=True):
            self.assertEqual(q.id, raw["id"])
            result = next(r for r in study["runs"][0]["results"] if r["id"] == q.id)
            if result["mean"] is None:
                self.assertFalse(raw["by_year"] or raw["by_quarter"])
            else:
                for field in ("by_year", "by_quarter"):
                    self.assertEqual(sum(F(v) for _, v in raw[field]), 10 * F(result["mean"]))

    def test_html(self):
        doc = self.document
        self.assertEqual(len(doc.ids), len(set(doc.ids)))
        self.assertTrue(all(link == "evidence.json" or link.startswith("#") and link[1:] in doc.ids
                            for link in doc.links))
        self.assertNotIn(b"http", self.page)
        self.assertIn(b"Invented ledgers only", self.page)
        for name, count in dict(blocks=3, tests=57, cells=104, costs=42, screens=23,
                                pairs=2652, origins=28, **{"group-list": 26}).items():
            head, *rows = doc.tables[name]
            self.assertEqual(len(rows), count, name)
            self.assertEqual({len(row) for row in rows}, {len(head)}, name)
        self.assertEqual(doc.tables["blocks"][1:], [["20", "46", "1", "0"],
                                                    ["5", "46", "1", "0"],
                                                    ["60", "46", "11", "10"]])
        tests = {row[0]: row[1:] for row in doc.tables["tests"][1:]}
        self.assertEqual(tuple(tests), tuple(q.id for q in self.report.questions))
        self.assertEqual(Counter(row[-3] for row in tests.values()),
                         dict(untestable=11, retain=45, reject=1))
        self.assertEqual(tests["CL-A>CASH"][3:7], ["1", "—", "1", "1"])
        self.assertEqual(tests["ICT-C>ICT-C+1h"][3:7], ["—", "—", "1", "1"])
        self.assertEqual(tests["ICT-H>ICT-A"][-3:], ["retain", "retain", "reject"])
        self.assertIn("IE-S/invalid/unobserved-prices", tests["IE-A>IE-S"])
        pairs = doc.tables["pairs"][1:]
        self.assertEqual(sum("CASH" in row[:2] for row in pairs), 102)
        for row in pairs:
            if row[4] != "complete":
                self.assertEqual(set(row[5:]), {"—"})

    def test_cl_v06_permuted_accounts(self):
        calendar, ledgers = witnesses()
        other = build(calendar, ledgers[::-1])
        self.assertEqual(machine(other), self.data)
        self.assertEqual(html(other), self.page)

    def test_development_only(self):
        empty = build(Calendar("development", (10959,)), ())
        self.assertEqual(loads(machine(empty))["run_digests"], [])
        page = html(empty)
        self.assertNotIn(b"Holm stopped", page)
        self.assertIn(b"Development is descriptive only", page)
        self.assertNotIn(b"seed 20261221", page)

    def test_incomplete_or_unexpected_report(self):
        r = self.report
        primary = r.runs[0]
        for bad in (None, replace(r, version="unknown"), replace(r, rules="live"),
                    replace(r, questions=r.questions[:-1]), replace(r, panels=r.panels[:1]),
                    replace(r, screens=()), replace(r, sensitivity=()), replace(r, runs=r.runs[1:]),
                    replace(r, runs=(replace(primary, seed=0), *r.runs[1:])),
                    replace(r, runs=(replace(primary, results=primary.results[:-1]), *r.runs[1:]))):
            with self.assertRaises(InputError):
                html(bad)
        # Text reaches HTML only as escaped table data, never as executable markup.
        label = "<script>example()</script>"
        modified = replace(r.questions[0], reason=label)
        page = html(replace(r, questions=(modified, *r.questions[1:])))
        self.assertNotIn(label.encode(), page)
        self.assertIn(b"&lt;script&gt;example()&lt;/script&gt;", page)
