"""S30. Exercise failure paths without reading an earlier publication."""

import json
from pathlib import Path
import runpy
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parents[2] / "docs/strategy-program/s30"
sys.path.insert(0, str(HERE))
try:
    import review
finally:
    sys.path.pop(0)


class AuditTests(unittest.TestCase):
    def test_changed_daily_path_same_final_balance(self):
        account = dict(marks=[[11025, "9997"], [11026, "9993"]], state=dict(max_drawdown="7/10000"))
        outcome = dict(days=[11025, 11026], daily=["-3", "-4"], max_drawdown="7/10000")
        review.daily_path(account, outcome)
        with self.assertRaisesRegex(ValueError, "daily-transfer"):
            review.daily_path(account, dict(outcome, daily=["-4", "-3"]))
        with self.assertRaisesRegex(ValueError, "risk-transfer"):
            review.daily_path(account, dict(outcome, max_drawdown="0"))

    def test_rejected_incomplete_changed_and_linked_publication(self):
        folder = Path(self.enterContext(TemporaryDirectory(dir="/tmp")))
        index = HERE.parent / "s29/expected.sha256"
        names = [line.split("  ")[1] for line in index.read_text().splitlines()]
        names.append("resources.json")
        with self.assertRaisesRegex(ValueError, "invalid-publication"):
            review.canonical(folder)
        files = {n: (n + "\n").encode() for n in names}
        marker = "".join(f"{review.hash_bytes(files[n])}  {n}\n" for n in sorted(names))
        for n, b in files.items():
            p = folder / n
            p.write_bytes(b)
            p.chmod(0o600)
        p = folder / "COMPLETE.sha256"
        p.write_text(marker)
        p.chmod(0o600)
        with self.assertRaisesRegex(ValueError, "changed-export"):
            review.canonical(folder)  # recomputing the marker cannot change the frozen index
        (folder / "daily.csv").write_bytes(b"truncated")
        with self.assertRaisesRegex(ValueError, "incomplete"):
            review.canonical(folder)
        p.unlink()
        p.symlink_to(folder / "index.html")
        with self.assertRaisesRegex(ValueError, "invalid-file"):
            review.canonical(folder)
        with self.assertRaisesRegex(ValueError, "same-root"):
            review.paired(folder, folder)

    def test_reject_reversed_order_and_repeated_control(self):
        candidates, withheld = review.registry()
        self.assertEqual((len(candidates), len(withheld)), (42, 10))
        self.assertEqual(candidates[3:7], ["JEA-A", "JEA-B", "JEA-C", "JEA-D"])
        source = review.rows(HERE.parent / "s27/accounts.csv")
        extras = review.rows(HERE.parent / "s26/coverage.csv")
        source[24] = source[23]
        with patch.object(review, "rows", side_effect=[source, extras]):
            with self.assertRaisesRegex(ValueError, "scope"):
                review.registry()
        left = self.enterContext(TemporaryDirectory(dir="/tmp"))
        right = self.enterContext(TemporaryDirectory(dir="/tmp"))
        with patch.object(review, "assess", return_value={}), patch.object(
                review, "canonical", side_effect=[({"rows": b"A,B"},), ({"rows": b"B,A"},)]):
            with self.assertRaisesRegex(ValueError, "changed-bytes"):
                review.paired(Path(left), Path(right))

    def test_interrupted_replay_has_no_result_channel(self):
        # The real sealed S29 process is far longer than one second. subprocess.run
        # terminates and waits for this child on timeout, before capture can succeed.
        capture = runpy.run_path(str(HERE.parent / "s29/dispatch.py"))["capture"]
        with patch.dict(capture.__globals__, {"LIMIT_NS": 10**9}):
            with self.assertRaisesRegex(ValueError, "worker-interrupted"):
                capture(("validation", "odd"))

    def test_tagged_numerical_version(self):
        source = "1" * 64
        fields = dict(p="1/2", adjusted="1", mean="-1", low=None, high=None, threshold="1/1140")
        r = dict(results=[fields], block=20)
        previous = review.run_hash(source, r)
        self.assertEqual(previous, review.run_hash(source, json.loads(json.dumps(r))))
        self.assertNotEqual(previous, review.run_hash("2" * 64, r))
        self.assertNotEqual(previous, review.run_hash(source, dict(r, block=5)))
        fields["p"] = "1/3"
        self.assertNotEqual(previous, review.run_hash(source, r))
