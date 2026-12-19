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
        current = read(RELEASE.parent / "2026-12-19" / "snapshot.json")
        self.assertEqual(audit["commit"], "a7990fd952c136995473b4196aeb42fbe4eed81b")
        self.assertEqual(current["previous"], audit["commit"])
        self.assertEqual(pin["revision"], current["revision"])
        self.assertEqual(audit["initial_commit"], "e7cc25ef7907e85531f9d50f775cf9f341359c46")
        self.assertEqual(len(certs), 42)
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

    def test_external_proofs_correspond_to_nine_original_holes(self):
        audit, certs = checks.validate()
        bridged = {t["name"]: t for f in audit["files"] for t in f["theorems"]
                   if t["result"] == "external"}
        self.assertEqual(set(bridged), set(checks.BRIDGES))
        self.assertTrue(all("sorryAx" in t["source_axioms"] for t in bridged.values()))
        self.assertEqual(len(bridged), 9)
        checked = {c["name"]: c for c in certs}
        self.assertTrue({t["proof_name"] for t in bridged.values()} <= checked.keys())
        self.assertEqual([c["universes"] for c in certs[19:23]], [0, 0, 1, 1])
        self.assertEqual(bridged["Erdos80.erdos_80.parts.i"]["module"], "Pal80Solution")
        self.assertNotIn("CasasAlvero.casas_alvero_conjecture", checked)
        self.assertNotIn("Erdos80.erdos_80.parts.ii", checked)

    def test_comparisons_cover_every_statement_and_selected_definitions(self):
        terms = read(RELEASE / "terms.json")
        self.assertEqual(sum(r["theorem"] for r in terms), 42)
        self.assertEqual(sum(not r["theorem"] for r in terms), 26)
        self.assertIn("Erdos80.bookNumber_eq_zero_iff", {r["name"] for r in terms})
        self.assertTrue(all(r["source_sha256"] == r["checked_sha256"] for r in terms))

    def change_evidence(self, path, content, key):
        path.write_bytes(content)
        manifest = path.parent / "audit.json"
        audit = read(manifest)
        audit[key] = hashlib.sha256(content).hexdigest()
        manifest.write_text(json.dumps(audit), encoding="utf-8")

    def test_changed_definition_body_fails_even_with_updated_file_hash(self):
        root = self.copy_release()
        terms = read(root / "terms.json")
        row = next(r for r in terms if not r["theorem"])
        row["checked_sha256"] = "0" * 64
        self.change_evidence(root / "terms.json", json.dumps(terms).encode(), "terms_sha256")
        with self.assertRaisesRegex(ValueError, "Different elaborated expressions"):
            checks.validate(root)

    def test_mislabelled_catalog_fails_even_with_updated_file_hash(self):
        root = self.copy_release()
        path = root / "statements.csv"
        changed = path.read_bytes().replace(b"\r\n", b"\n").replace(b"evaluation_only", b"train", 1)
        self.change_evidence(path, changed, "statements_sha256")
        with self.assertRaisesRegex(ValueError, "Catalog and proof inventory disagree"):
            checks.validate(root)

    def test_new_lemmas_have_their_own_reference_types(self):
        root = self.copy_release()
        certs = read(root / "certificates.json")
        certs[24]["test"] = certs[23]["test"]
        self.change_evidence(root / "certificates.json", json.dumps(certs).encode(),
                             "certificates_sha256")
        with self.assertRaisesRegex(ValueError, "Proof and original terms do not match"):
            checks.validate(root)

    def test_wrong_proof_namespace_is_detected(self):
        root = self.copy_release()
        audit = read(root / "audit.json")
        row = next(r for f in audit["files"] for r in f["theorems"] if r["result"] == "external")
        row["proof_name"] = "Other." + row["proof_name"]
        (root / "audit.json").write_text(json.dumps(audit), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Invalid proof link"):
            checks.validate(root)

    def test_changed_third_party_proof_revision_is_detected(self):
        root = self.copy_release()
        audit = read(root / "audit.json")
        row = next(r for r in audit["modules"] if r["module"] == "PalGaschutz")
        row["revision"] = "f" * 40
        (root / "audit.json").write_text(json.dumps(audit), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Wrong proof revision"):
            checks.validate(root)

    def test_missing_external_license_is_detected(self):
        root = self.copy_release()
        (root / "Erdos1085" / "LICENSE").write_text("", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Changed license"):
            checks.validate(root)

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
