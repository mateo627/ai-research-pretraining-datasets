"""Offline regression tests for RECUR admission and artifact binding."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from recur_policy import require_training_source
from recur_integrity import inventory, load_clearance, sha256, validate_metadata
from mix_training import build
from batch_acquire import save, digest

class RecurIntegrityTests(unittest.TestCase):
    def test_public_metadata(self):
        report=validate_metadata()
        self.assertEqual(report["top_level_categories"],20)
        self.assertEqual(report["historical_claims"],6)

    def test_policy_alias_and_default_quarantine(self):
        d={"id":"alias","source":"other/name","source_url":"https://github.com/Google-DeepMind/Formal-Papers.git"}
        with self.assertRaisesRegex(ValueError,"NO_TRAIN"):
            require_training_source("alias",d)
        with self.assertRaises(ValueError):
            require_training_source("unknown",None)
        d["source_url"]="https://github.com/other/name"
        require_training_source("alias",d)
        with self.assertRaisesRegex(ValueError,"quarantined"):
            require_training_source("alias",{**d,"admission":"quarantine"})

    def test_parts_and_no_train(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            folder=root/"17 - heldout"
            folder.mkdir()
            for n in ("001","003"):
                (folder/("archive.zip."+n)).write_bytes(n.encode())
            r=inventory(root,True)
            self.assertEqual(r["file_entries"],2)
            self.assertEqual(r["split_archives"][0]["missing_ranges"],[[2,2]])
            self.assertTrue(all(x["admission"]=="no_train" and len(x["sha256"])==64 for x in r["files"]))

    def test_artifacts_and_tampering(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            rev="a"*40
            row={"content_sha256":"b"*64,"source_revision":rev,"lean_toolchain":"fixture","kernel_checker_id":"kernel","independent_checker_id":"independent"}
            for stem in ("statement","proof","dependency_lock","audit_log","independent_log"):
                q=p/(stem+".txt")
                q.write_text(stem,encoding="utf-8")
                row[stem+"_path"]=q.name
                row[stem+"_sha256"]=sha256(q)
            c=p/"clearance.json"
            c.write_text(json.dumps({"schema_version":2,"documents":[row]}),encoding="utf-8")
            self.assertEqual(load_clearance(c,rev)["b"*64],row)
            with self.assertRaisesRegex(ValueError,"revision mismatch"):
                load_clearance(c,"c"*40)
            (p/"audit_log.txt").write_text("tampered",encoding="utf-8")
            with self.assertRaisesRegex(ValueError,"mismatched artifact"):
                load_clearance(c,rev)

    def test_mixture_denies_reserved_even_with_license(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            source=p/"documents.jsonl"
            source.write_text(json.dumps({"id":"x","dataset_id":"alias","split":"train","lane":"math","tokens":1,"text":"x"})+"\n",encoding="utf-8")
            save(p/"manifest.json",{"status":"complete","tokenizer_sha256":"test","files":{"documents.jsonl":digest(source)}})
            with patch("mix_training.registry",return_value={"alias":{"id":"alias","source":"google-deepmind/formal-papers","source_url":"https://github.com/google-deepmind/formal-papers"}}),patch("mix_training.reviews",return_value={"alias":{"review_status":"approved","review_evidence":"fixture","approved_use":"training"}}):
                with self.assertRaisesRegex(ValueError,"NO_TRAIN"):
                    build(p,p/"mix",{"math":1},1,"42")
            self.assertFalse((p/"mix"/"manifest.json").exists())

if __name__=="__main__":
    unittest.main()
