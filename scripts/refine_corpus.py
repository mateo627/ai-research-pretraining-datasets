#!/usr/bin/env python3
"""V3 second-stage corpus refinement and aggregate analytics (local, offline)."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
import tempfile
from batch_acquire import digest, save
from corpus_pipeline import hash_text, normalized, shingles
from mix_training import verify
from minhash_index import Index, CandidateOverflow, signature, PERMUTATIONS, BANDS, ROWS
from quality_features import features as score_features, bucket, VERSION

HEX64=re.compile(r"[0-9a-f]{64}")
HEX40=re.compile(r"[0-9a-f]{40}")
def valid_hex(value,pattern):
    return isinstance(value,str) and pattern.fullmatch(value) is not None

def read_rows(path):
    with Path(path).open("r",encoding="utf-8") as f:
        for line_no,line in enumerate(f,1):
            if not line.strip():
                raise ValueError(f"Blank JSONL record at {line_no}")
            r=json.loads(line)
            if not isinstance(r,dict):
                raise ValueError("Expected document object")
            yield r

def validate_row(r):
    if r.get("split") not in ("train","validation") or type(r.get("tokens")) is not int or r["tokens"]<=0:
        raise ValueError("Invalid split or tokens")
    text=r.get("text")
    if not isinstance(text,str) or not text.strip():
        raise ValueError("Invalid document text")
    if not valid_hex(r.get("id"),HEX64) or hash_text(normalized(text))!=r["id"]:
        raise ValueError("Normalized document ID mismatch")
    if not valid_hex(r.get("content_sha256"),HEX64) or hash_text(text)!=r["content_sha256"]:
        raise ValueError("Document content SHA-256 mismatch")
    for key in ("dataset_id","lane"):
        if not isinstance(r.get(key),str) or not r[key].strip():
            raise ValueError("Missing document metadata: "+key)
    for key,pattern in (("group",HEX64),("revision",HEX40),("file_sha256",HEX64)):
        if not valid_hex(r.get(key),pattern):
            raise ValueError("Invalid document provenance: "+key)
    if type(r.get("row")) is not int or r["row"]<1:
        raise ValueError("Invalid source row")
    if "quality_v3" in r:
        raise ValueError("Input already refined; use original curated corpus")

def emit(out,row):
    out.write(json.dumps(row,ensure_ascii=False,sort_keys=True,allow_nan=False)+"\n")

def token_bin(n):
    return "1-127" if n<128 else "128-511" if n<512 else "512-2047" if n<2048 else "2048-8191" if n<8192 else "8192+"

class Analytics:
    def __init__(self):
        self.splits=defaultdict(Counter)
        self.datasets=defaultdict(Counter)
        self.lanes=defaultdict(Counter)
        self.domains=defaultdict(Counter)
        self.scores=defaultdict(Counter)
        self.lengths=defaultdict(Counter)
        self.sums=defaultdict(Counter)
    def add(self,r,f):
        split=r["split"]
        for counter in (self.splits[split],self.datasets[(split,r["dataset_id"])],self.lanes[(split,r["lane"])],self.domains[(split,f["domain_hint"])],self.scores[(split,bucket(f["heuristic_score"]))],self.lengths[(split,token_bin(r["tokens"]))]):
            counter["documents"]+=1
            counter["tokens"]+=r["tokens"]
        sums=self.sums[split]
        for k in ("heuristic_score","window_lexical_diversity","repeat_line_fraction","chars_per_token","unique_words_per_token","math_relevance","code_relevance","science_relevance","formal_relevance"):
            sums[k]+=f[k]
    def report(self):
        def items(counter,name):
            return [{"split":split,name:key,**dict(values)} for (split,key),values in sorted(counter.items())]
        return {"scoring_version":VERSION,
                "split_totals":{k:dict(v) for k,v in sorted(self.splits.items())},
                "by_dataset":items(self.datasets,"dataset_id"),"by_lane":items(self.lanes,"lane"),
                "by_domain_hint":items(self.domains,"domain_hint"),"score_histogram":items(self.scores,"score_band"),
                "token_length_histogram":items(self.lengths,"length_band"),
                "document_weighted_means":{k:{metric:round(value/self.splits[k]["documents"],6) for metric,value in sorted(v.items())} for k,v in sorted(self.sums.items())},
                "warnings":["Scores and domains are uncalibrated text heuristics, not correctness, semantic density, or proof verification.",
                            "Token counts are inherited from the verified input manifest, not recomputed in V3."]}

def refine(corpus,output,threshold=0.85,max_candidates=1000,max_shingles=20000,max_chars=250000):
    if not 0<threshold<=1 or not 1<=max_candidates<=100000 or not 1<=max_shingles<=250000 or not 80<=max_chars<=1000000:
        raise ValueError("Invalid resource or similarity limits")
    corpus=Path(corpus).resolve()
    output=Path(output).resolve()
    parent=verify(corpus,required=("documents.jsonl","rejections.jsonl"))
    for name in ("tokenizer_sha256","evaluation_sha256"):
        if not valid_hex(parent.get(name),HEX64):
            raise ValueError("Missing or invalid parent "+name)
    if not isinstance(parent.get("counts"),dict):
        raise ValueError("Missing parent counts")
    parent_sha=digest(corpus/"manifest.json")
    source=corpus/"documents.jsonl"
    counts=Counter()
    input_totals=Counter()
    analytics=Analytics()
    output.mkdir(parents=True,exist_ok=False)
    with tempfile.TemporaryDirectory(prefix="lsh-",dir=output) as tmp:
        index=Index(Path(tmp)/"index.sqlite")
        try:
            with (output/"documents.jsonl").open("x",encoding="utf-8",newline="\n") as out,(output/"rejections.jsonl").open("x",encoding="utf-8",newline="\n") as reject:
                # Validation always wins. Preserve ALL parent validation records,
                # even if they duplicate each other. Only training rows are filtered.
                for split in ("validation","train"):
                    for r in read_rows(source):
                        if r.get("split")!=split:
                            if r.get("split") not in ("validation","train"):
                                raise ValueError("Unexpected split")
                            continue
                        validate_row(r)
                        index.register(r["id"],r["group"],split)
                        input_totals["accepted"]+=1
                        input_totals[split+"_tokens"]+=r["tokens"]
                        counts["seen"]+=1
                        reason=None
                        match=None
                        text=r["text"]
                        if len(text)>max_chars:
                            reason="document_char_limit"
                        else:
                            fs=shingles(text)
                            if len(fs)>max_shingles:
                                reason="shingle_limit"
                        if reason and split=="validation":
                            raise ValueError("Cannot preserve validation within limits: "+r["id"])
                        if reason is None:
                            sig=signature(fs)
                            if sig is None:
                                counts["unindexed_short_documents"]+=1
                            if split=="train":
                                try:
                                    match,examined=index.match(fs,sig,threshold,max_candidates)
                                    counts["candidate_pairs_checked"]+=examined
                                    if match:
                                        reason="near_duplicate_"+match["matched_split"]
                                except CandidateOverflow:
                                    reason="candidate_limit"
                        if reason:
                            counts[reason]+=1
                            counts["rejected"]+=1
                            emit(reject,{"id":r["id"],"content_sha256":r["content_sha256"],"dataset_id":r["dataset_id"],"revision":r["revision"],"file_sha256":r["file_sha256"],"row":r["row"],"tokens":r["tokens"],"split":split,"reason":reason,**(match or {})})
                            continue
                        f=score_features(text,r["tokens"])
                        index.add(r["id"],split,fs,sig)
                        emit(out,{**r,"quality_v3":f})
                        analytics.add(r,f)
                        counts["accepted"]+=1
                        counts[split+"_tokens"]+=r["tokens"]
                        if counts["seen"]%1000==0:
                            index.db.commit()
        finally:
            index.close()
    for key in ("accepted","train_tokens","validation_tokens"):
        if type(parent["counts"].get(key)) is not int or parent["counts"][key]!=input_totals[key]:
            raise ValueError("Parent manifest count mismatch: "+key)
    if counts["validation_tokens"]!=input_totals["validation_tokens"] or not counts["train_tokens"] or not counts["validation_tokens"]:
        raise ValueError("Validation preservation or nonempty split gate failed")
    if digest(corpus/"manifest.json")!=parent_sha:
        raise ValueError("Parent manifest changed during refinement")
    verify(corpus,required=("documents.jsonl","rejections.jsonl"))
    report=analytics.report()
    report["input_totals"]=dict(input_totals)
    report["refinement_counts"]=dict(counts)
    save(output/"analytics.json",report)
    manifest={"schema":1,"stage":"v3-refinement","status":"complete",
              "parent_manifest_sha256":parent_sha,"parent_documents_sha256":parent["files"]["documents.jsonl"],
              "parent_rejections_sha256":parent["files"]["rejections.jsonl"],
              "tokenizer_sha256":parent["tokenizer_sha256"],"evaluation_sha256":parent["evaluation_sha256"],
              "counts":dict(counts),"score_version":VERSION,"parameters":{"threshold":threshold,"max_candidates":max_candidates,"max_shingles":max_shingles,"max_chars":max_chars,"shingle_tokens":5,"permutations":PERMUTATIONS,"bands":BANDS,"rows_per_band":ROWS},
              "files":{name:digest(output/name) for name in ("documents.jsonl","rejections.jsonl","analytics.json")},
              "warnings":["Validation records are retained unchanged except added metadata; output is ordered validation first.",
                          "MinHash LSH is approximate and can miss near duplicates, especially short texts. Candidate matches require hashed-shingle Jaccard confirmation.",
                          "Quality scores are descriptive only; no document is admitted or rejected based on its score.",
                          "Rejections in this stage are incremental. Preserve the parent rejection manifest and upstream provenance."]}
    save(output/"manifest.json",manifest)
    return manifest

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("corpus",type=Path)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--threshold",type=float,default=0.85)
    p.add_argument("--max-candidates",type=int,default=1000)
    p.add_argument("--max-shingles",type=int,default=20000)
    p.add_argument("--max-chars",type=int,default=250000)
    a=p.parse_args()
    print(json.dumps(refine(a.corpus,a.out,a.threshold,a.max_candidates,a.max_shingles,a.max_chars),indent=2))
if __name__=="__main__":
    main()
