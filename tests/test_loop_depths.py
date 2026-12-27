"""Check the arithmetic, the paired IDs and both kinds of recorded proof."""

import json
from pathlib import Path
import subprocess
import sys
import unittest

from scripts import compare_loop_depths as case


class LoopDepthTests(unittest.TestCase):
    def test_same_problems_and_attempt_budgets(self):
        result, _ = case.compare()
        self.assertEqual(result["runs"], {
            "r2": dict(first=36, added_by_samples=15, total=51),
            "r4": dict(first=37, added_by_samples=10, total=47),
        })
        self.assertEqual(result["lost"], [
            "amc12a_2008_p2", "mathd_algebra_101", "mathd_algebra_35", "mathd_algebra_37",
            "mathd_numbertheory_149", "mathd_numbertheory_211",
        ])
        self.assertEqual(result["gained"], ["algebra_sqineq_36azm9asqle36zsq", "mathd_algebra_123"])
        self.assertEqual((result["shared"], result["neither"]), (45, 191))
        self.assertEqual(result["transitions"], {
            "first": dict(first=33, sample_only=1, miss=2),
            "sample_only": dict(first=4, sample_only=7, miss=4),
            "miss": dict(first=0, sample_only=2, miss=191),
        })
        self.assertEqual(sum(sum(row.values()) for row in result["transitions"].values()), 244)

    def test_missing_proof_is_null(self):
        _, wins = case.compare()
        lost = case.example("mathd_algebra_35", wins)
        self.assertIsNone(lost["r4"])
        self.assertEqual(lost["r2"]["index"], 2)
        self.assertIn("rw [h₀, h₁]", lost["r2"]["proof"])
        gained = case.example("mathd_algebra_123", wins)
        self.assertIsNone(gained["r2"])
        self.assertEqual(gained["r4"]["index"], 1)
        self.assertIn("omega", gained["r4"]["proof"])
        with self.assertRaisesRegex(ValueError, "No recorded winner"):
            case.example("unknown_id", wins)

    def test_cli_shared_problem(self):
        script = Path(case.__file__).resolve()
        out = subprocess.check_output(
            [sys.executable, "-B", "-S", str(script), "--json", "--example", "induction_sum_odd"]
        )
        item = json.loads(out)["example"]
        self.assertEqual((item["r2"]["index"], item["r4"]["index"]), (1, 0))
        self.assertNotEqual(item["r2"]["proof"], item["r4"]["proof"])
        self.assertTrue(item["viewer"].endswith("&id=induction_sum_odd"))
