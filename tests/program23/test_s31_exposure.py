"""S31. Closed civil bands and invented calendar evidence only."""

from datetime import datetime, timedelta
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch


ROOT = Path(__file__).absolute().parents[2]
spec = spec_from_file_location("s31_exposure", ROOT / "docs/strategy-program/s31/exposure.py")
e = module_from_spec(spec)
spec.loader.exec_module(e)


class ExposureTests(TestCase):
    def setUp(self):
        self.windows, self.groups = e._registers()
        self.dev = e._Partition((0, 1, 2), (True,) * 120, True, 0, 1, 2, 3, 4, 5)
        self.val = self.dev._replace(years=(3, 4))

    def test_summary(self):
        self.assertEqual(e.check(), {
            "assigned": 0, "bounded": 35, "unbounded": 23, "publications": 58,
            "windows": 34, "closed_uses": 136, "named": 54, "possible": 118,
            "by_symbol": {"EURUSD": {"named": 41, "possible": 59},
                          "GBPUSD": {"named": 13, "possible": 59}}, "scenarios": 21,
        })

    def test_register_integrity(self):
        for name, (size, digest) in e.PINS.items():
            for bad in ((size - 1, digest), (size, "0" * 64)):
                with patch.dict(e.PINS, {name: bad}), self.assertRaises(ValueError):
                    e.check()

    def test_every_inner_boundary(self):
        epsilon = timedelta(microseconds=1)
        for symbol in e.SYMBOLS:
            rows = [r for r in self.windows if r["instrument"] == symbol]
            for left, right in zip(rows, rows[1:]):
                edge = datetime.fromisoformat(right["start_label"])
                for use in e.USES:
                    args = self.windows, symbol, use
                    self.assertEqual(e._blocked(*args, edge - epsilon, edge, (0, 0)),
                                     (left["policy"],))
                    self.assertEqual(e._blocked(*args, edge, edge + epsilon, (0, 0)),
                                     (right["policy"],))
                    self.assertEqual(e._blocked(*args, edge - epsilon, edge + epsilon, (0, 0)),
                                     (left["policy"], right["policy"]))

    def test_unbounded_ends_and_whole_chunk(self):
        for symbol in e.SYMBOLS:
            blocked = e._blocked(self.windows, symbol, "warmup", datetime.min, datetime.max, (0, 0))
            self.assertEqual(blocked, (
                "UNASSIGNED", "UNASSIGNED", "FAILED_PROPOSAL", "DISPLAYED_LABELS",
                "FAILED_PROPOSAL", "DISPLAYED_LABELS", "FAILED_PROPOSAL", "LEGACY_BLOCK",
                "LEGACY_BLOCK", "DEVELOPMENT_ONLY", "OCTOBER_EXCLUDED", "DEVELOPMENT_ONLY",
                "CONSUMED", "UNASSIGNED", "QUARANTINE", "RESERVED", "UNASSIGNED",
            ))

    def test_bad_bounds_margins_and_clock(self):
        start, end = datetime(2026, 1, 1), datetime(2026, 10, 1)
        for symbol in e.SYMBOLS:
            for change in (dict(start=None), dict(end=None), dict(start=end), dict(end=start),
                           dict(offsets=None), dict(offsets=(0, None)), dict(offsets=(1, 0)),
                           dict(offsets=(False, 0)), dict(offsets=(-86400, 0)), dict(after=-1),
                           dict(before=-1), dict(use="preview"), dict(symbol=symbol + ".x")):
                args = dict(symbol=symbol, use="development", start=start, end=end, offsets=(0, 0))
                with self.subTest(change=change), self.assertRaises(ValueError):
                    e._blocked(self.windows, **(args | change))

    def test_gaps_overlaps_and_changed_permissions(self):
        for symbol in e.SYMBOLS:
            rows = [r for r in self.windows if r["instrument"] == symbol]
            for change in (dict(start_label=""), dict(start_label="2014-12-31"),
                           dict(start_label="2015-01-02"), *({u: "OPEN"} for u in e.USES)):
                with self.assertRaises(ValueError):
                    e._bands([rows[0], rows[1] | change, *rows[2:]], symbol)
            with self.assertRaises(ValueError):
                e._bands(rows[:-1], symbol)

    def test_publication_release_does_not_date_the_market(self):
        for p in self.groups:
            p["publication"] = "2025-01-01"
        for s in e.SYMBOLS:
            bands = e._bands(self.windows, s)
            result = e._overlays(bands, s, self.groups)
            self.assertEqual(result["possible"], 59)
            self.assertEqual((bands[-1][2]["named"], bands[-1][2]["possible"]), ("", ""))
            for key in ("named", "possible"):
                changed = [row | {key: ""} if row["instrument"] == s else row
                           for row in self.windows]
                with self.assertRaisesRegex(ValueError, key):
                    e._overlays(e._bands(changed, s), s, self.groups)

    def test_both_history_requirements(self):
        weeks = (True,) * 120
        for kind in ("development", "validation"):
            for prefix, longer, valid in (
                (weeks, True, True), (weeks[1:], True, False), (weeks, None, False),
                ((False,) + weeks[1:], True, False), (weeks + (False,), True, True),
                (weeks + (None,) + weeks[1:], True, False), ((None,) + weeks, True, True),
            ):
                pair = {"development": self.dev, "validation": self.val}
                pair[kind] = pair[kind]._replace(weeks=prefix, histories_complete=longer)
                self.assertEqual(e._calendar(**pair), [] if valid else [kind + " history"])

    def test_duration_gaps_and_reversal(self):
        for dev, val in (((1, 2), (3, 4, 5)), ((0, 1, 2, 3), (4,)), ((0, 2, 3), (4, 5)),
                         ((0, 1, 2), (3, 5)), ((3, 4, 5), (1, 2)), ((0, 1, 2), (2, 3))):
            self.assertTrue(e._calendar(self.dev._replace(years=dev), self.val._replace(years=val)))

    def test_both_terminal_cutoffs_and_unknowns(self):
        for kind in ("development", "validation"):
            for change in (dict(last_entry=1), dict(cutoff=6), dict(expiry=5),
                           dict(settlement=5), dict(finality=5), dict(read_end=4),
                           *({field: None} for field in e._Partition._fields[3:])):
                pair = {"development": self.dev, "validation": self.val}
                pair[kind] = pair[kind]._replace(**change)
                self.assertEqual(e._calendar(**pair), [kind + " terminal"])
