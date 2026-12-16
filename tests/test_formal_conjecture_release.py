"""Regression tests for the checked statement inventory. No downloads or Lean install."""
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
RELEASE = ROOT / "benchmarks" / "formal-conjectures" / "2026-12-16"
SPEC = importlib.util.spec_from_file_location("fc_checks", RELEASE / "verify.py")
checks = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(checks)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


class FormalConjectureReleaseTests(unittest.TestCase):
    def test_release_matches_source_commit(self):
        audit, certs = checks.validate()
        pins = read(ROOT / "configs" / "formal_sources.json")["repositories"]
        pin, = [p for p in pins if p["source"] == audit["source"]]
        self.assertEqual(pin["revision"], audit["commit"])
        self.assertEqual(len(certs), 19)
        names = {t["name"] for f in audit["files"] for t in f["theorems"]
                 if t["result"] == "local"}
        self.assertEqual(names, {
            "Erdos635.erdos_635.parts.ii",
            "Erdos635.erdos_635.variants.t_eq_one",
            "Erdos635.erdos_635.variants.logarithmic_lower_bound",
        })
        self.assertNotIn("Erdos635.erdos_635.parts.i", {c["name"] for c in certs})

    def copy_release(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        return Path(shutil.copytree(RELEASE, Path(tmp.name) / "release"))

    def test_edit_to_lean_file_is_detected(self):
        root = self.copy_release()
        path = root / "Fc635.lean"
        with path.open("a", encoding="utf-8") as stream:
            stream.write("\n-- local edit\n")
        with self.assertRaisesRegex(ValueError, "Source changed"):
            checks.validate(root)

    def test_extra_axiom_fails_even_with_new_file_hash(self):
        root = self.copy_release()
        certs = read(root / "certificates.json")
        certs[0]["axioms"].append("sorryAx")
        data = json.dumps(certs).encode()
        (root / "certificates.json").write_bytes(data)
        audit = read(root / "audit.json")
        audit["certificates_sha256"] = hashlib.sha256(data).hexdigest()
        (root / "audit.json").write_text(json.dumps(audit), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Unexpected proof axiom"):
            checks.validate(root)

    def test_reject_duplicate_declaration_and_training_reclassification(self):
        root = self.copy_release()
        manifest = root / "audit.json"
        audit = read(manifest)
        audit["files"][0]["theorems"].append(audit["files"][0]["theorems"][0])
        manifest.write_text(json.dumps(audit), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Duplicate declaration"):
            checks.validate(root)
        audit["scope"] = "train"
        manifest.write_text(json.dumps(audit), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "evaluation"):
            checks.validate(root)
