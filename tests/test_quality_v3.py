"""V3 offline regressions and optional real PyArrow integration."""
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from batch_acquire import digest, save
from corpus_pipeline import normalized, hash_text, shingles
from minhash_index import Index, CandidateOverflow, signature, band_keys, jaccard, pack, unpack
from quality_features import features
from refine_corpus import refine, read_rows
from mix_training import build, verify
from export_parquet import export

SHA="b"*64
PHRASE="theorem proof equation matrix algebra polynomial integral derivative lemma "
def record(text,split,group,row):
    return {"text":text,"id":hash_text(normalized(text)),"content_sha256":hash_text(text),
            "dataset_id":"demo","revision":"a"*40,"file_sha256":SHA,"row":row,
            "group":hash_text(group),"lane":"math","split":split,"tokens":len(text.split())}
def fixture(root,cross_group=False):
    root.mkdir()
    rows=[record(PHRASE*4,"train","heldout" if cross_group else "train-dup",1),
          record("Photosynthesis converts carbon dioxide into carbohydrates with light and water.","train","train-good",2),
          record(PHRASE*2,"validation","heldout",3),
          record(PHRASE*3,"validation","other-heldout",4)]
    (root/"documents.jsonl").write_text("".join(json.dumps(r)+"\n" for r in rows),encoding="utf-8")
    (root/"rejections.jsonl").write_text("",encoding="utf-8")
    counts={"accepted":len(rows),**{s+"_tokens":sum(r["tokens"] for r in rows if r["split"]==s) for s in ("train","validation")}}
    save(root/"manifest.json",{"schema":1,"status":"complete","counts":counts,"tokenizer_sha256":SHA,"evaluation_sha256":"c"*64,
                              "files":{n:digest(root/n) for n in ("documents.jsonl","rejections.jsonl")}})
    return rows

class V3Tests(unittest.TestCase):
    def test_signature_and_overlap(self):
        a,b=shingles(PHRASE*2),shingles(PHRASE*4)
        self.assertEqual(a,b)
        self.assertEqual(signature(a),signature(b))
        self.assertEqual(len(signature(a)),64)
        self.assertEqual(len(band_keys(signature(a))),16)
        self.assertEqual(unpack(pack(a)),a)
        self.assertEqual(jaccard(a,b),1)
        self.assertIsNone(signature(set()))
        self.assertEqual(band_keys(None),())

    def test_candidate_confirmation_priority_and_cap(self):
        a=shingles(PHRASE*2)
        other=shingles("sunflower orange garden forest ecology climate weather tree")
        sig=signature(a)
        with tempfile.TemporaryDirectory() as tmp:
            idx=Index(Path(tmp)/"index.sqlite")
            try:
                idx.add("false","train",other,sig)
                self.assertIsNone(idx.match(a,sig,0.85,100)[0])
                idx.add("train","train",a,sig)
                idx.add("valid","validation",a,sig)
                result,checked=idx.match(a,sig,0.85,100)
                self.assertEqual(checked,3)
                self.assertEqual(result["matched_id"],"valid")
                self.assertEqual(result["jaccard"],1)
                with self.assertRaises(CandidateOverflow):
                    idx.match(a,sig,0.85,1)
            finally:
                idx.close()

    def test_quality_bounds(self):
        a=features("Theorem: let x be prime. Proof: therefore the polynomial has a root.",15)
        b=features("def fib(n):\n    return n\nalgorithm recursion compiler",10)
        self.assertGreater(a["math_relevance"],0)
        self.assertGreater(b["code_relevance"],0)
        self.assertTrue(0<=a["heuristic_score"]<=100)
        self.assertTrue(0<=b["heuristic_score"]<=100)
        self.assertNotIn("kernel_checked",a)
        with self.assertRaises(ValueError):
            features("example",0)

    def test_preservation_determinism_and_mixture(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            original=fixture(p/"curated")
            a=refine(p/"curated",p/"a")
            b=refine(p/"curated",p/"b")
            self.assertEqual(a,b)
            self.assertEqual(a["counts"]["near_duplicate_validation"],1)
            self.assertEqual(a["counts"]["accepted"],3)
            val=[r for r in read_rows(p/"a"/"documents.jsonl") if r["split"]=="validation"]
            self.assertEqual([{k:v for k,v in r.items() if k!="quality_v3"} for r in val],original[2:])
            rejected=list(read_rows(p/"a"/"rejections.jsonl"))
            self.assertEqual(rejected[0]["id"],original[0]["id"])
            self.assertEqual(rejected[0]["matched_split"],"validation")
            report=json.loads((p/"a"/"analytics.json").read_text(encoding="utf-8"))
            self.assertEqual(report["split_totals"]["validation"]["documents"],2)
            verify(p/"a",required=("documents.jsonl","rejections.jsonl","analytics.json"))
            with patch("mix_training.registry",return_value={"demo":{"id":"demo","source":"fixture/demo","source_url":"https://github.com/fixture/demo"}}),patch("mix_training.reviews",return_value={"demo":{"review_status":"approved","review_evidence":"Synthetic fixture only","approved_use":"training"}}):
                mixed=build(p/"a",p/"mixture",{"math":1},original[1]["tokens"],"42")
            self.assertEqual(mixed["status"],"complete")
            self.assertEqual(list(read_rows(p/"mixture"/"train.jsonl"))[0]["id"],original[1]["id"])

    def test_group_leakage_blocks_completion(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            fixture(p/"curated",cross_group=True)
            with self.assertRaisesRegex(ValueError,"group crosses"):
                refine(p/"curated",p/"out")
            self.assertFalse((p/"out"/"manifest.json").exists())

    def test_parent_count_and_resource_gates(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            fixture(p/"curated")
            with self.assertRaisesRegex(ValueError,"Cannot preserve validation"):
                refine(p/"curated",p/"limited",max_shingles=1)
            self.assertFalse((p/"limited"/"manifest.json").exists())
            m=p/"curated"/"manifest.json"
            data=json.loads(m.read_text(encoding="utf-8"))
            data["counts"]["accepted"]+=1
            m.write_text(json.dumps(data),encoding="utf-8")
            with self.assertRaisesRegex(ValueError,"Parent manifest count mismatch"):
                refine(p/"curated",p/"bad-count")
            self.assertFalse((p/"bad-count"/"manifest.json").exists())

    def test_candidate_overflow_quarantines_train(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            fixture(p/"curated")
            result=refine(p/"curated",p/"out",max_candidates=1)
            self.assertEqual(result["counts"]["candidate_limit"],1)
            self.assertEqual(result["counts"]["accepted"],3)
            self.assertEqual(list(read_rows(p/"out"/"rejections.jsonl"))[0]["reason"],"candidate_limit")

    @unittest.skipUnless(importlib.util.find_spec("pyarrow"),"Optional PyArrow dependency not installed")
    def test_real_parquet_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            fixture(p/"curated")
            refine(p/"curated",p/"refined")
            result=export(p/"refined",p/"parquet",batch_rows=1)
            self.assertTrue(result["roundtrip_verified"])
            self.assertEqual(result["splits"]["train"]["documents"],1)
            self.assertEqual(result["splits"]["validation"]["documents"],2)
            for name,sha in result["files"].items():
                self.assertEqual(digest(p/"parquet"/name),sha)

if __name__=="__main__":
    unittest.main()
