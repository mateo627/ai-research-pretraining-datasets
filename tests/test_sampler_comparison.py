"""Check the all327 comparison, including the two losses hidden by the net score."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scripts import compare_sampler_runs as audit


ROOT = Path(audit.__file__).resolve().parents[1]


class SamplerComparisonTests(unittest.TestCase):
    def test_outcome_partition(self):
        counts, rows = audit.compare()
        self.assertEqual(counts, {
            "A": 4, "B": 7, "A only": 2, "Both": 2, "B only": 5, "Neither": 318,
            "A first": 0, "B first": 1,
        })
        self.assertEqual(327, len(rows) + counts["Neither"])
        self.assertEqual(9, len({row["target_id"] for row in rows}))
        self.assertEqual({"ratio_le_exp", "orliczDensity_nonneg"},
                         {r["problem"] for r in rows if r["A"] and r["B"]})
        self.assertEqual({"norm_positivePart", "complex_linear_axis_smooth"},
                         {r["problem"] for r in rows if r["A"] and not r["B"]})
        self.assertEqual(11, sum(bool(row[x]) for row in rows for x in ("A", "B")))

    def test_first_try_and_distinct_targets_with_one_component(self):
        _, rows = audit.compare()
        winners = [(r["problem"], run) for r in rows for run in "AB"
                   if r[run] and r[run]["mode"] == "greedy"]
        self.assertEqual(winners, [("orliczDensity_nonneg", "B")])
        by_name = {row["problem"]: row for row in rows}
        self.assertEqual("sampled", by_name["orliczDensity_nonneg"]["A"]["mode"])
        self.assertTrue(by_name["atom_phase_norm"]["B"])
        self.assertTrue(by_name["phase_norm"]["B"])

    def test_cli_offline_from_other_directory(self):
        with TemporaryDirectory() as tmp:
            raw = subprocess.check_output([sys.executable, audit.__file__, "--json"], cwd=tmp)
        counts, rows = audit.compare()
        self.assertEqual(json.loads(raw), {"counts": counts, "records": rows})

    def test_windows_checkout_and_unexpected_changes(self):
        name, digest = audit.SOURCES[0]
        raw = (ROOT / name).read_bytes().replace(b"\r\n", b"\n")
        with TemporaryDirectory() as tmp:
            test = Path(tmp) / "a.json"
            test.write_bytes(raw.replace(b"\n", b"\r\n"))
            self.assertEqual(len(audit.read_run(test, digest)[1]), 4)
            test.write_bytes(raw + b" ")
            with self.assertRaisesRegex(ValueError, "Unexpected snapshot"):
                audit.read_run(test, digest)

    def test_reject_inconsistent_records_even_when_repinned(self):
        mutations = [
            ("Duplicate", lambda d: d["solved_records"].append(d["solved_records"][0])),
            ("Proof body", lambda d: d["solved_records"][0].update(proof_body="  trivial")),
            ("axiom", lambda d: d["solved_records"][0]["axioms"].append("sorryAx")),
            ("budget", lambda d: d["dump_meta"].update(k_samples=10)),
            ("count", lambda d: d["full_panel"].update(observed_mixed_hit_count=5)),
            ("Parent path", lambda d: d["dump_meta"].update(parent_dir="/other")),
            ("pinned_lean", lambda d: d.update(pinned_lean_bin_sha256="other")),
        ]
        with TemporaryDirectory() as tmp:
            test = Path(tmp) / "b.json"
            for message, mutate in mutations:
                with self.subTest(message=message):
                    data = json.loads((ROOT / audit.SOURCES[1][0]).read_bytes())
                    mutate(data)
                    raw = json.dumps(data).encode()
                    test.write_bytes(raw)
                    sources = (audit.SOURCES[0], (test, hashlib.sha256(raw).hexdigest()))
                    with patch.object(audit, "SOURCES", sources):
                        with self.assertRaisesRegex(ValueError, message):
                            audit.compare()
