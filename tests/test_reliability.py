"""Offline regression and integration tests. No network, model or Lean execution."""
import json
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest.mock import patch, Mock

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import batch_acquire as batch
import corpus_pipeline as corpus
import mix_training as mixture
from lean_audit import analyze
from validate_repository import validate
from batch_acquire import save, digest

ROOT=Path(__file__).resolve().parents[1]
REV="a"*40
REG={"demo":{"id":"demo","kind":"hf","source":"owner/demo","source_url":"https://huggingface.co/datasets/owner/demo","category":"math","prefix":"train/","revision":None}}
REVIEW={"demo":{"review_status":"approved","review_evidence":"Synthetic fixture only","approved_use":"training"}}

class ReliabilityTests(unittest.TestCase):
    def test_repo_consistency_and_original_hashes(self):
        report=validate(ROOT)
        self.assertEqual(report["errors"],[])
        self.assertGreaterEqual(report["dataset_entries"],24)
        self.assertGreaterEqual(report["verified_copied_files"],12)

    def test_missing_manifest_coverage_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            (p/"documents.jsonl").write_text("{}\n",encoding="utf-8")
            (p/"other.jsonl").write_text("{}\n",encoding="utf-8")
            save(p/"manifest.json",{"status":"complete","files":{"other.jsonl":digest(p/"other.jsonl")}})
            with self.assertRaisesRegex(ValueError,"required files"):
                mixture.build(p,p/"mix",{"x":1},10,"seed")
            self.assertFalse((p/"mix").exists())

    def test_manifest_path_escape_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            (p/"documents.jsonl").write_text("{}\n",encoding="utf-8")
            save(p/"manifest.json",{"status":"complete","files":{"documents.jsonl":digest(p/"documents.jsonl"),"../other":"0"*64}})
            with self.assertRaises(ValueError):
                mixture.verify(p)

    def test_malformed_lean_report_fails_closed(self):
        valid="'A.good' depends on axioms: [propext]\n"
        broken="'A.good' depends on axioms: [\n"
        self.assertEqual(analyze({"declarations":["A.good"]},broken+valid,0)[0]["status"],"review_required")
        self.assertEqual(analyze({"declarations":["A.good"]},valid+"error: failed\n",0)[0]["status"],"review_required")
        self.assertEqual(analyze({"declarations":["A.good"]},valid.replace("\n","\r\n"),0)[0]["status"],"axiom_screen_pass")
        with self.assertRaises(ValueError):
            analyze({"declarations":["A.good"]},valid+valid,0)

    def test_batch_plan_and_tampered_budget(self):
        fake=types.ModuleType("huggingface_hub")
        payload=b"synthetic example"
        import hashlib
        h=hashlib.sha256(payload).hexdigest()
        file=types.SimpleNamespace(rfilename="train/sample.parquet",size=len(payload),lfs=types.SimpleNamespace(sha256=h))
        info=types.SimpleNamespace(sha=REV,siblings=[file])
        api=Mock()
        api.dataset_info.return_value=info
        fake.HfApi=Mock(return_value=api)
        fake.hf_hub_download=Mock()
        with tempfile.TemporaryDirectory() as tmp, patch.dict(sys.modules,{"huggingface_hub":fake}),patch.object(batch,"registry",return_value=REG),patch.object(batch,"reviews",return_value=REVIEW):
            plan=batch.build_plan([{"id":"demo","max_bytes":100,"max_files":1}],100)
            self.assertEqual(plan["planned_bytes"],len(payload))
            bad=json.loads(json.dumps(plan))
            bad["sources"][0]["files"][0]["bytes"]=1
            bad["planned_bytes"]=1
            with self.assertRaisesRegex(ValueError,"Remote file missing or size changed"):
                batch.apply(bad,Path(tmp)/"bad")
            fake.hf_hub_download.assert_not_called()
            def download(**kw):
                path=Path(kw["local_dir"])/kw["filename"]
                path.parent.mkdir(parents=True,exist_ok=True)
                path.write_bytes(payload)
                return str(path)
            fake.hf_hub_download.side_effect=download
            manifest=batch.apply(plan,Path(tmp)/"good")
            report=json.loads(manifest.read_text(encoding="utf-8"))
            self.assertEqual(report["bytes"],len(payload))
            self.assertEqual(report["files"][0]["sha256"],h)
            fake.hf_hub_download.assert_called_once()
            self.assertEqual(fake.hf_hub_download.call_args.kwargs["revision"],REV)

    def test_batch_unapproved_and_duplicate_sources(self):
        fake=types.ModuleType("huggingface_hub")
        fake.HfApi=Mock()
        fake.hf_hub_download=Mock()
        row={"id":"demo","source":"owner/demo","revision":REV,"prefix":"train/","files":[{"path":"train/a.parquet","bytes":1}]}
        plan={"schema":1,"max_bytes":2,"planned_bytes":1,"sources":[row]}
        with tempfile.TemporaryDirectory() as tmp, patch.dict(sys.modules,{"huggingface_hub":fake}),patch.object(batch,"registry",return_value=REG):
            with patch.object(batch,"reviews",return_value={}):
                with self.assertRaisesRegex(ValueError,"License review pending"):
                    batch.apply(plan,tmp)
            with patch.object(batch,"reviews",return_value=REVIEW):
                with self.assertRaisesRegex(ValueError,"Duplicate source"):
                    batch.apply({**plan,"sources":[row,row],"planned_bytes":2},tmp)
        fake.HfApi.assert_not_called()
        fake.hf_hub_download.assert_not_called()

    def test_offline_corpus_to_mixture(self):
        fake=types.ModuleType("tokenizers")
        class Tokenizer:
            @staticmethod
            def from_file(_path):
                return Tokenizer()
            def no_truncation(self):
                pass
            def no_padding(self):
                pass
            def encode(self,text,add_special_tokens=False):
                return types.SimpleNamespace(ids=text.split())
        fake.Tokenizer=Tokenizer
        groups={}
        for i in range(1000):
            split=corpus.split_for(corpus.hash_text(str(i)),"42",0.5)
            groups.setdefault(split,str(i))
            if len(groups)==2:
                break
        a="Algebra structures demonstrate closure identity inverses associativity through distinct operations"
        b="Photosynthesis converts carbon dioxide into carbohydrates using sunlight chlorophyll and water"
        ev="Held out evaluation question establishes independent protected results using a unique premise"
        with tempfile.TemporaryDirectory() as tmp,patch.dict(sys.modules,{"tokenizers":fake}),patch.object(corpus,"registry",return_value=REG),patch.object(corpus,"reviews",return_value=REVIEW):
            p=Path(tmp)
            source=p/"source.jsonl"
            source.write_text("".join(json.dumps(row)+"\n" for row in [{"text":a,"family":groups["train"]},{"text":a,"family":groups["validation"]},{"text":b,"family":groups["validation"]},{"text":ev,"family":groups["train"]}]),encoding="utf-8")
            evaluation=p/"eval.jsonl"
            evaluation.write_text(json.dumps({"text":ev})+"\n",encoding="utf-8")
            tok=p/"tokenizer.json"
            tok.write_text("{}",encoding="utf-8")
            def entry(path):
                return {"path":str(path),"sha256":digest(path)}
            cfg={"seed":42,"validation_fraction":0.5,"min_chars":10,"tokenizer":entry(tok),"evaluation":{**entry(evaluation),"format":"jsonl"},"sources":[{"id":"demo","revision":REV,"lane":"math","format":"jsonl","group_field":"family","files":[entry(source)]}]}
            cp=p/"config.json"
            save(cp,cfg)
            report=corpus.prepare(cp,p/"curated")
            self.assertEqual(report["counts"]["accepted"],2)
            self.assertEqual(report["counts"]["duplicate_exact"],1)
            self.assertEqual(report["counts"]["eval_exact"],1)
            with patch.object(mixture,"registry",return_value=REG),patch.object(mixture,"reviews",return_value=REVIEW):
                result=mixture.build(p/"curated",p/"mix",{"math":1},len(a.split()),"42",tokenizer_path=tok)
            self.assertEqual(result["token_count_status"],"recounted")
            self.assertEqual(result["status"],"complete")
            self.assertEqual(json.loads((p/"mix"/"train.jsonl").read_text(encoding="utf-8"))["text"],a)
            mixture.verify(p/"mix",required=("train.jsonl",))
            evaluation.write_text("tampered",encoding="utf-8")
            with self.assertRaisesRegex(ValueError,"File hash mismatch"):
                corpus.prepare(cp,p/"second")
            self.assertFalse((p/"second").exists())

if __name__=="__main__":
    unittest.main()
