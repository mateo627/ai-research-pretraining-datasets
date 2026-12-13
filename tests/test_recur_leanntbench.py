"""Synthetic results only. No benchmark material is needed in CI."""
import tempfile
import unittest
from pathlib import Path

from scripts import recur_leanntbench as nt


class WholeProblemTransfer(unittest.TestCase):
    roster = {
        "x": {"targets": ["a", "b"], "difficulty": "easy"},
        "y": {"targets": ["a"], "difficulty": "hard"},
    }

    def test_partial_proofs_are_misses_and_regressions_are_visible(self):
        before = nt.solved(self.roster, {"x": {"verified_targets": ["b", "a"]},
                                         "y": {"verified_targets": []}})
        after = nt.solved(self.roster, {"x": {"verified_targets": ["a"]},
                                        "y": {"verified_targets": ["a"]}})
        result = nt.summarize(self.roster, (before, after))
        self.assertEqual(result["all"], {"problems": 2, "obligations": 3, "before": 1,
                                         "after": 1, "gained": ["y"], "lost": ["x"], "retained": 0})
        self.assertEqual(result["easy"]["after"], 0)
        self.assertEqual(result["hard"]["after"], 1)
        self.assertNotIn("after", nt.summarize(self.roster)["all"])

    def test_wrong_release_and_incomplete_exports_are_rejected(self):
        with tempfile.TemporaryDirectory() as root:
            file = Path(root) / "unrelated"
            file.write_bytes(b"{}")
            with self.assertRaisesRegex(ValueError, "paper-v1.0"):
                nt.load_roster(file)
        with self.assertRaisesRegex(ValueError, "duplicate"):
            nt.index(b'{"id":"x"}\n{"id":"x"}')
        with self.assertRaisesRegex(ValueError, "Missing"):
            nt.solved(self.roster, {"x": {"verified_targets": []}})
        for value in (["invalid"], ["a", "a"], "a"):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "target list"):
                nt.solved(self.roster, {"x": {"verified_targets": value}, "y": {"verified_targets": []}})
