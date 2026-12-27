"""Regression checks for the F01/F02 evaluation bundle. No inference required."""

import importlib.util
from pathlib import Path
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("check_lean_results", ROOT / "scripts/check_lean_results.py")
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class LeanReportTests(unittest.TestCase):
    def test_nine_recorded_runs(self):
        result = audit.check()
        self.assertEqual(
            [(r["first"], r["up_to_four"]) for r in result["runs"]],
            [(1, 2), (9, 20), (12, 21), (12, 19), (27, 40), (32, 42), (35, 45), (36, 51), (37, 47)],
        )
        self.assertEqual(result["winning_records"], 287)
        self.assertEqual(result["distinct_solved"], 56)
        self.assertEqual(result["across_depths"], 55)
        self.assertEqual((result["lost_at_four"], result["gained_at_four"]), (6, 2))

    def test_visible_and_interactive_drift(self):
        source = (ROOT / audit.REPORT).read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "report.html"
            for before, after, cause in (
                ("<td>51</td>", "<td>50</td>", "Displayed table"),
                ('"n":244,', '"n":243,', "Unexpected comparison data"),
                ('"index":0,', '"index":1,', "proof viewer"),
            ):
                with self.subTest(change=before):
                    self.assertIn(before, source)
                    path.write_text(source.replace(before, after, 1), encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, cause):
                        audit.check(report=path)

    def test_duplicate_winner(self):
        key, _, _, rec = next(audit.inputs(ROOT))
        rec["solved_records"].append(rec["solved_records"][0])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            audit.winners(key, rec)

    def test_unexpected_recorded_axiom(self):
        key, _, _, rec = next(audit.inputs(ROOT))
        rec["solved_records"][0]["winner"]["axioms"].append("sorryAx")
        with self.assertRaisesRegex(ValueError, "unexpected recorded axiom"):
            audit.winners(key, rec)


if __name__ == "__main__":
    unittest.main()
