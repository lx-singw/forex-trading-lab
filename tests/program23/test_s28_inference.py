"""Independent witnesses for exact S28 resampling, missing slots and Holm."""

from collections import Counter
from csv import DictReader
from fractions import Fraction as F
from hashlib import sha256
from itertools import islice
from pathlib import Path
import unittest

from forex_demo_lab.program23 import InputError, inference as ref


def registry():
    questions = Path(__file__).resolve().parents[2] / "docs/strategy-program/s01/questions.csv"
    with questions.open(encoding="utf-8", newline="") as file:
        return {row["id"]: None for row in DictReader(file)}


def witness(block):
    """Separate four-date implementation using split words and date counts."""
    state = 191736102045510426680552993915670791773
    increment = 73243756881998895577771214811386004613

    def uniform(n):
        nonlocal state
        while True:
            state = (state * 47026247687942121848144207491837523525 + increment) % 2**128
            hi, lo = divmod(state, 2**64)
            rot = hi // 2**58
            upper, lower = divmod(hi ^ lo, 2**rot)
            word = lower * 2**(64 - rot) + upper
            group, slot = divmod(word, n)
            if group < 2**64 // n:
                return slot

    histogram = Counter()
    stamp = sha256()
    for _ in range(50000):
        sequence = [uniform(4)]
        for _ in range(3):
            sequence.append((sequence[-1] + 1) % 4 if uniform(block) else uniform(4))
        for i in sequence:
            stamp.update(i.to_bytes(4, "little"))
        histogram[tuple(sequence.count(i) for i in range(4))] += 1
    return stamp.hexdigest(), histogram


def distribution(column, histogram):
    """Compare centered means directly and invert the empirical CDF."""
    mean = sum(column, F()) / 4
    frequencies = Counter()
    for counts, n in histogram.items():
        value = sum((c * v for c, v in zip(counts, column, strict=True)), F()) / 4
        frequencies[value] += n
    hits = sum(n for value, n in frequencies.items() if value - mean >= mean)

    def point(probability):
        mass = F(0)
        for value in sorted(frequencies):
            mass += F(frequencies[value], 50000)
            if mass >= probability:
                return value
        raise AssertionError("missing probability mass")

    return mean, hits, F(hits + 1, 50001), point(F(1, 40)), point(F(39, 40))


class InferenceTests(unittest.TestCase):
    def test_pcg64_states_and_raw_words(self):
        cases = (
            (0, 35399562948360463058890781895381311971, 87136372517582989555478159403783844777,
             (11749869230777074271, 4976686463289251617, 755828109848996024)),
            (42, 274674114334540486603088602300644985544, 332724090758049132448979897138935081983,
             (14276969152011380360, 8095878257575067585, 15838336090824644132)),
            (20261221, 191736102045510426680552993915670791773, 73243756881998895577771214811386004613,
             (15490591621757619443, 3106278899235618634, 14280691882723296224)),
        )
        for seed, state, inc, raw in cases:
            self.assertEqual(ref._seed(seed), (state, inc))
            self.assertEqual(tuple(islice(ref._words(seed), 3)), raw)

    def test_uniform_rejection_and_circular_restart(self):
        words = iter((2**64 - 1, 2**64 - 2, 3))
        self.assertEqual(ref._uniform(words, 3, 2**64 - 1), 2)
        self.assertEqual(next(words), 3)
        self.assertEqual(list(islice(ref._indices(4, 20), 3)),
                         [[3, 0, 1, 2], [1, 2, 3, 0], [3, 0, 1, 3]])

    def test_holm_ties_boundary_and_stop(self):
        values = registry()
        values["CL-A>CASH"] = values["CL-A>C00"] = F(1, 1140)
        between = (F(1, 1100) + F(1, 1080)) / 2
        values["CL-B>CASH"] = values["CL-B>C00"] = between
        decisions = ref.holm(values)
        self.assertEqual(decisions, ref.holm(dict(reversed(values.items()))))
        a, b, c, d = sorted(decisions, key=lambda r: r.rank)[:4]
        self.assertEqual((a.id, b.id, c.id, d.id),
                         ("CL-A>C00", "CL-A>CASH", "CL-B>C00", "CL-B>CASH"))
        self.assertEqual(a.p, a.threshold)
        self.assertEqual([a.adjusted, b.adjusted], [F(1, 20)] * 2)
        self.assertGreater(c.p, c.threshold)
        self.assertLess(d.p, d.threshold)
        self.assertEqual((c.adjusted, d.adjusted), (55 * between,) * 2)
        self.assertEqual([r.reject for r in (a, b, c, d)], [True, True, False, False])
        self.assertEqual(sum(r.reject for r in decisions), 2)
        self.assertEqual(len(decisions), 57)

    def test_malformed_vectors_and_family_size(self):
        values = registry()
        values.pop("ICT-H>ICT-A")
        with self.assertRaises(InputError):
            ref.holm(values)
        with self.assertRaises(InputError):
            ref.family(values, length=2)
        for bad in (-1, F(1001, 1000), True, 0.5, "0"):
            with self.assertRaises(InputError):
                ref.holm({**values, "ICT-H>ICT-A": bad})
        for bad in ((1,), (1, 2, 3), (1, None), [1, 2], (False, 0), (0.1, 2)):
            with self.assertRaises(InputError):
                ref.family({**values, "ICT-H>ICT-A": bad}, length=2)
        for n in (None, True, 0, -1, 2**32):
            with self.assertRaises(InputError):
                ref.family(registry(), length=n)

    def test_jea_v07_joint_dates_and_zero_variance(self):
        # Common day order, with a sparse return, reversal, shift and identical pair.
        data = {"CASH": (0,) * 4, "C00": (0, 0, 0, 4), "JEA-A": (0, 0, 0, 4),
                "JEA-B": (4, 0, 0, 0), "JEA-C": (0, 0, 4, 0), "JEA-D": (3, 2, 1, 4),
                "CL-A": (2,) * 4, "CL-B": (0, 0, 0, F(4, 3)), "CL-C": (0, 0, 0, -4)}
        columns = registry()
        for key in columns:
            a, b = key.split(">")
            if a in data and b in data:
                columns[key] = tuple(x - y for x, y in zip(data[a], data[b], strict=True))
        runs = ref.family(columns, length=4)
        self.assertEqual(tuple(run.block for run in runs), (20, 5, 60))
        for run in runs:
            stamp, histogram = witness(run.block)
            self.assertEqual(run.index_digest, stamp)
            self.assertEqual((run.seed, run.length, run.draws, run.generator),
                             (20261221, 4, 50000, "P23-PCG64-XSL-RR-v1"))
            results = {r.id: r for r in run.results}
            self.assertEqual(list(results), sorted(columns))
            self.assertEqual(sum(k.startswith("JEA-") for k in results), 9)
            for k, vector in columns.items():
                r = results[k]
                if vector and len(set(vector)) > 1:
                    self.assertEqual(r.status, "tested")
                    self.assertEqual((r.mean, r.exceedances, r.p, r.low, r.high),
                                     distribution(vector, histogram))
                else:
                    self.assertEqual(r.status, "zero-variance" if vector else "missing")
                    self.assertEqual(r.mean, vector[0] if vector else None)
                    self.assertEqual((r.p, r.adjusted, r.reject), (1, 1, False))
                    self.assertEqual((r.low, r.high, r.exceedances), (None,) * 3)
        primary = {r.id: r for r in runs[0].results}
        self.assertEqual(primary["JEA-A>CASH"].exceedances, 1514)
        self.assertEqual(primary["JEA-B>CASH"].exceedances, 1520)
        self.assertEqual(primary["JEA-C>CASH"].exceedances, 1500)
        self.assertEqual(primary["JEA-D>CASH"].mean, F(5, 2))
        self.assertEqual(primary["CL-B>CASH"].mean, F(1, 3))
        self.assertEqual(primary["CL-C>CASH"].mean, -1)
        self.assertEqual(primary["JEA-A>C00"].status, "zero-variance")
        self.assertEqual(primary["CL-A>CASH"].status, "zero-variance")

    def test_ict_v10_favorable_remainder_keeps_missing_primary(self):
        # A correction-only stress. These columns are not a simulated account panel.
        values = {k: (2, 1) for k in registry()}
        values["ICT-H>ICT-A"] = None
        runs = ref.family(values, length=2)
        self.assertEqual(runs, ref.family(dict(reversed(values.items())), length=2))
        for run in runs:
            self.assertEqual(len(run.results), 57)
            self.assertEqual(sum(r.id.startswith("ICT-") for r in run.results), 21)
            self.assertEqual(sum(r.reject for r in run.results), 56)
            missing, = (r for r in run.results if not r.reject)
            self.assertEqual((missing.id, missing.status, missing.rank, missing.p),
                             ("ICT-H>ICT-A", "missing", 57, 1))
            self.assertEqual({r.adjusted for r in run.results if r.reject}, {F(57, 50001)})

    def test_two_date_tail_equality_and_single_outlier(self):
        values = registry()
        values["CL-A>CASH"] = (0, 1)
        values["CL-B>CASH"] = (0, -1)
        values["CL-C>CASH"] = (2, 1)
        for run, n in zip(ref.family(values, length=2), (678, 2608, 250), strict=True):
            a, b, c = (r for r in run.results if r.status == "tested")
            # Only indices (1, 1) reach the centered threshold and then by equality.
            self.assertEqual((a.exceedances, a.p), (n, F(n + 1, 50001)))
            self.assertEqual((a.low, a.high), (0, 1) if run.block == 5 else (F(1, 2),) * 2)
            self.assertEqual((b.exceedances, b.p, b.status), (50000, 1, "tested"))
            self.assertEqual((c.exceedances, c.p), (0, F(1, 50001)))
            self.assertEqual((a.reject, b.reject, c.reject), (False, False, True))

    def test_single_date_untestable(self):
        for run in ref.family({k: (0,) for k in registry()}, length=1):
            self.assertEqual(len(run.results), 57)
            for r in run.results:
                self.assertEqual((r.status, r.mean, r.p, r.adjusted, r.reject),
                                 ("zero-variance", 0, 1, 1, False))
                self.assertIsNone(r.low)
                self.assertIsNone(r.high)
