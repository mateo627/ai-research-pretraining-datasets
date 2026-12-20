"""Regression tests for the December 20 Google Formal Conjectures update."""
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
RELEASE = ROOT / "benchmarks" / "formal-conjectures" / "2026-12-20"
SPEC = importlib.util.spec_from_file_location("fc_update", RELEASE / "verify.py")
checks = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(checks)


class FormalConjectureUpdateTests(unittest.TestCase):
    def test_source_history_and_declarations(self):
        metadata, changes, modules, declarations = checks.validate()
        self.assertEqual(metadata["previous"], checks.PREVIOUS)
        self.assertEqual(metadata["revision"], checks.CURRENT)
        self.assertEqual((len(changes), len(modules), len(declarations)), (270, 558, 1337))
        status = {r["name"]: r["status"] for r in declarations}
        self.assertEqual(status["Erdos635.erdos_635.variants.t_eq_one"], "standard")
        self.assertEqual(status["Erdos635.erdos_635.parts.i"], "admitted")
        self.assertEqual(status["Erdos508.HadwigerNelsonAtLeastThree"], "standard")
        self.assertEqual(status["Erdos508.HadwigerNelsonAtLeast4"], "admitted")
        self.assertEqual(status["Erdos508.HadwigerNelsonProblem"], "admitted")
        self.assertEqual(status["Erdos829.sumRep_cubes_taxicab"], "extra")
        self.assertTrue(all(row["role"] == "evaluation_only" for row in declarations))

    def test_solved_tag_does_not_certify_a_proof(self):
        _, _, _, rows = checks.validate()
        target, = [r for r in rows if r["name"] == "Erdos338.erdos_338.variants.bounded_by_order"]
        self.assertEqual(target["category"], "research solved")
        self.assertEqual(target["status"], "admitted")
        self.assertIn("sorryAx", target["axioms"].split())

    def test_archived_release(self):
        old = RELEASE.parent / "2026-12-19"
        spec = importlib.util.spec_from_file_location("fc_previous", old / "verify.py")
        previous = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(previous)
        metadata, paths, modules, targets = previous.validate(check_inventory=False)
        self.assertEqual(metadata["previous"], checks.PREVIOUS)
        self.assertEqual(metadata["revision"], "3398ce7d03baf15a42d6c7b022ba0d7d003138d5")
        self.assertEqual((len(paths), len(modules), len(targets)), (197, 481, 822))

    def alter(self, name, old, new):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(shutil.copytree(RELEASE, Path(tmp.name) / "release"))
        path = root / name
        content = path.read_bytes()
        self.assertIn(old, content)
        changed = content.replace(old, new, 1)
        self.assertNotEqual(content, changed)
        path.write_bytes(changed)
        metadata = checks.read(root / "snapshot.json")
        metadata["sha256"][name] = hashlib.sha256(changed).hexdigest()
        (root / "snapshot.json").write_text(json.dumps(metadata), encoding="utf-8")
        return root

    def test_relabeling_admission_fails_even_after_rehashing(self):
        root = self.alter("targets.tsv", b"\tadmitted\t", b"\tstandard\t")
        with self.assertRaisesRegex(ValueError, "axiom label"):
            checks.validate(root, check_inventory=False)

    def test_training_leakage_rejected(self):
        root = self.alter("targets.tsv", b"evaluation_only", b"train")
        with self.assertRaisesRegex(ValueError, "data split"):
            checks.validate(root, check_inventory=False)

    def test_removing_a_port_rejected(self):
        root = self.alter("compatibility.patch", b"+++ b/", b"+++ different/")
        with self.assertRaisesRegex(ValueError, "Port set"):
            checks.validate(root, check_inventory=False)

    def test_duplicate_declaration_rejected(self):
        rows = checks.rows(RELEASE / "targets.tsv")
        root = self.alter("targets.tsv", (rows[1]["name"] + "\t").encode(),
                          (rows[0]["name"] + "\t").encode())
        with self.assertRaisesRegex(ValueError, "Duplicate declaration"):
            checks.validate(root, check_inventory=False)

    def test_missing_probe_rejected(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(shutil.copytree(RELEASE, Path(tmp.name) / "release"))
        meta = checks.read(root / "snapshot.json")
        meta["batches"][-1].pop()
        (root / "snapshot.json").write_text(json.dumps(meta), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "inspection batches"):
            checks.validate(root, check_inventory=False)


if __name__ == "__main__":
    unittest.main()
