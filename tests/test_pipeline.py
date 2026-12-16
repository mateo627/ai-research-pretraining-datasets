import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from batch_acquire import safe, approved, save, digest
from corpus_pipeline import normalized, shingles, simhash, Dedup, EvaluationIndex, quality, formal_allowed, hash_text, split_for
from mix_training import allocations, build, verify
from lean_audit import analyze

class PipelineTests(unittest.TestCase):
    def test_path_and_approval(self):
        for p in ("../x","/absolute","C:/a","a\\b"):
            with self.assertRaises(ValueError):
                safe(p)
        self.assertFalse(approved({"a":{"review_status":"approved"}},"a"))
        self.assertTrue(approved({"a":{"review_status":"approved","review_evidence":"review","approved_use":"training"}},"a"))
    def test_dedup_and_leakage(self):
        t="a formal theorem establishes the relation between natural numbers and finite sets"
        self.assertEqual(normalized("a  b\nc"),"a b c")
        idx=EvaluationIndex([t])
        self.assertEqual(idx.match(t,shingles(t)),"eval_exact")
        augmented="intro words "+t+" concluding words"
        self.assertEqual(idx.match(augmented,shingles(augmented)),"eval_shingle_containment")
        with self.assertRaises(ValueError):
            EvaluationIndex([])
        with tempfile.TemporaryDirectory() as tmp:
            db=Dedup(Path(tmp)/"seen.db")
            sig=simhash(shingles(t))
            db.add("key",sig)
            self.assertEqual(db.check("key",sig),"duplicate_exact")
            self.assertEqual(db.check("different",sig^7),"duplicate_simhash")
            db.close()
    def test_quality_and_formal_gate(self):
        self.assertEqual(quality("abc",min_chars=5),"length")
        self.assertEqual(quality("x@example.org",min_chars=1),"email_candidate")
        t="example Lean source"
        key=hash_text(t)
        record={"kernel_checked":True,"semantic_review":"approved","dependency_review":"approved","evaluation_review":"approved","axioms":["propext"],"reviewer":"reviewer","audit_log_sha256":"a"*64}
        self.assertTrue(formal_allowed(t,{key:record}))
        self.assertFalse(formal_allowed(t,{key:{**record,"axioms":["sorryAx"]}}))
        self.assertFalse(formal_allowed(t,{}))
        self.assertEqual(split_for("same",42,0.05),split_for("same",42,0.05))
    def test_lean_transcript(self):
        spec={"declarations":["A.good","A.bad","A.absent"]}
        log="'A.good' depends on axioms: [propext, Classical.choice]\n'A.bad' depends on axioms: [sorryAx]\n"
        r=analyze(spec,log,0)
        self.assertEqual([x["status"] for x in r],["axiom_screen_pass","review_required","review_required"])
        self.assertEqual(analyze({"declarations":["A"]},"'A' does not depend on any axioms\n",1)[0]["status"],"review_required")
    def test_allocations_and_mixture(self):
        self.assertEqual(allocations({"x":0.5,"y":0.5},3),{"x":2,"y":1})
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"corpus"
            root.mkdir()
            docs=[{"id":"a","split":"train","lane":"x","tokens":2,"text":"a"},{"id":"b","split":"validation","lane":"x","tokens":2,"text":"b"},{"id":"c","split":"train","lane":"y","tokens":1,"text":"c"}]
            for row in docs:
                row["dataset_id"]="demo"
            p=root/"documents.jsonl"
            p.write_text("".join(json.dumps(r)+"\n" for r in docs),encoding="utf-8")
            save(root/"manifest.json",{"status":"complete","tokenizer_sha256":"test","files":{"documents.jsonl":digest(p)}})
            dest=Path(tmp)/"mix"
            with patch("mix_training.registry",return_value={"demo":{"id":"demo","source":"fixture/demo","source_url":"https://github.com/fixture/demo"}}),patch("mix_training.reviews",return_value={"demo":{"review_status":"approved","review_evidence":"Synthetic fixture only","approved_use":"training"}}):
                result=build(root,dest,{"x":0.5,"y":0.5},4,"seed")
            self.assertEqual(result["status"],"underfilled")
            ids={json.loads(x)["id"] for x in (dest/"train.jsonl").read_text().splitlines()}
            self.assertEqual(ids,{"a","c"})
            verify(root)
            p.write_text("tampered",encoding="utf-8")
            with self.assertRaises(ValueError):
                verify(root)
if __name__=="__main__":
    unittest.main()
