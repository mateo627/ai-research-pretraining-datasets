#!/usr/bin/env python3
"""Local, deterministic corpus screening and split construction. Python 3.10+."""
import argparse
from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import unicodedata
from batch_acquire import load, save, digest, reviews, registry, approved
from recur_policy import require_training_source
from recur_integrity import load_clearance

WORD = re.compile(r"\w+|[^\w\s]", re.UNICODE)
EMAIL = re.compile(r"\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b")
AXIOMS = {"propext","Classical.choice","Quot.sound"}
def hash_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()
def normalized(text):
    return " ".join(unicodedata.normalize("NFC",text).split())
def shingles(text,n=5):
    tokens = WORD.findall(normalized(text))
    return {hashlib.blake2b("\x1f".join(tokens[i:i+n]).encode(),digest_size=8).digest() for i in range(len(tokens)-n+1)}
def simhash(features):
    if not features:
        return None
    votes = [0]*64
    for h in features:
        x = int.from_bytes(h,"big")
        for i in range(64):
            votes[i] += 1 if x & (1<<i) else -1
    return sum(1<<i for i,v in enumerate(votes) if v>0)
def bands(sig):
    return [f"{i}:{(sig>>(16*i))&65535:04x}" for i in range(4)]
def quality(text,min_chars=80,max_chars=250000,scan_email=True):
    if not isinstance(text,str):
        return "non_string"
    if len(text)<min_chars or len(text)>max_chars:
        return "length"
    if "\ufffd" in text or any(ord(c)<32 and c not in "\t\n\r" for c in text):
        return "encoding_or_control"
    if scan_email and EMAIL.search(text):
        return "email_candidate"
    lines = [x.strip() for x in text.splitlines() if x.strip()]
    if len(lines)>=12 and max(Counter(lines).values())/len(lines)>0.5:
        return "repeated_lines"
    if not normalized(text):
        return "empty"
    return None
class EvaluationIndex:
    def __init__(self, texts, max_shingles=5_000_000):
        self.exact=set()
        self.short=[]
        self.sizes={}
        self.postings=defaultdict(list)
        count=0
        for i,text in enumerate(texts):
            t=normalized(text)
            if not t:
                raise ValueError("Blank evaluation document")
            self.exact.add(hash_text(t))
            features=shingles(t)
            if not features:
                self.short.append(t)
                continue
            self.sizes[i]=len(features)
            count+=len(features)
            if count>max_shingles:
                raise ValueError("Evaluation index exceeded configured limit")
            for h in features:
                self.postings[h].append(i)
        if not self.exact:
            raise ValueError("Non-empty frozen evaluation set required")
    def match(self,text,features,threshold=0.8):
        t=normalized(text)
        if hash_text(t) in self.exact:
            return "eval_exact"
        if any(s in t for s in self.short):
            return "eval_short_containment"
        counts=Counter(i for h in features for i in self.postings.get(h,()))
        if any(n/self.sizes[i]>=threshold for i,n in counts.items()):
            return "eval_shingle_containment"
        return None
class Dedup:
    def __init__(self,path):
        self.db=sqlite3.connect(path)
        self.db.executescript("CREATE TABLE seen (digest TEXT PRIMARY KEY, sig TEXT); CREATE TABLE band (key TEXT, digest TEXT, PRIMARY KEY(key,digest));")
    def check(self,key,sig):
        if self.db.execute("SELECT 1 FROM seen WHERE digest=?",(key,)).fetchone():
            return "duplicate_exact"
        if sig is None:
            return None
        b=bands(sig)
        query="SELECT DISTINCT seen.sig FROM band JOIN seen USING(digest) WHERE band.key IN (?,?,?,?)"
        for (other,) in self.db.execute(query,b):
            if (sig^int(other,16)).bit_count()<=3:
                return "duplicate_simhash"
        return None
    def add(self,key,sig):
        self.db.execute("INSERT INTO seen VALUES (?,?)",(key,format(sig,"016x") if sig is not None else None))
        if sig is not None:
            self.db.executemany("INSERT INTO band VALUES (?,?)",[(b,key) for b in bands(sig)])
    def close(self):
        self.db.commit()
        self.db.close()
def rows(path,fmt,text_field="text",group_field=None):
    if fmt=="text":
        yield 1,path.read_text(encoding="utf-8"),None
        return
    if fmt in ("jsonl","jsonl.gz"):
        opener=gzip.open if fmt=="jsonl.gz" else open
        with opener(path,"rt",encoding="utf-8") as f:
            for i,line in enumerate(f,1):
                if line.strip():
                    row=json.loads(line)
                    if not isinstance(row,dict):
                        raise ValueError(f"Expected object at {path}:{i}")
                    yield i,row.get(text_field),row.get(group_field) if group_field else None
        return
    if fmt=="parquet":
        import pyarrow.parquet as pq
        columns=list(dict.fromkeys([text_field]+([group_field] if group_field else [])))
        i=0
        for batch in pq.ParquetFile(path).iter_batches(batch_size=512,columns=columns):
            for row in batch.to_pylist():
                i+=1
                yield i,row.get(text_field),row.get(group_field) if group_field else None
        return
    raise ValueError("Unsupported format: "+fmt)
def check_file(entry):
    path=Path(entry["path"]).resolve()
    if digest(path)!=entry["sha256"]:
        raise ValueError(f"File hash mismatch: {path}")
    return path
def split_for(group,seed,validation_fraction):
    v=int(hash_text(str(seed)+"\0"+group)[:16],16)/2**64
    return "validation" if v<validation_fraction else "train"
def formal_allowed(text,clearance):
    row=clearance.get(hash_text(text),{})
    return (row.get("kernel_checked") is True and row.get("semantic_review")=="approved"
            and row.get("dependency_review")=="approved" and row.get("evaluation_review")=="approved"
            and isinstance(row.get("axioms"),list) and all(isinstance(x,str) for x in row["axioms"])
            and set(row["axioms"])<=AXIOMS and bool(row.get("reviewer")) and bool(re.fullmatch(r"[0-9a-f]{64}",str(row.get("audit_log_sha256","")))))
def emit(handle,row):
    handle.write(json.dumps(row,ensure_ascii=False,sort_keys=True)+"\n")
def prepare(config_path,output):
    from tokenizers import Tokenizer
    cfg=load(config_path)
    output=Path(output)
    fraction=float(cfg.get("validation_fraction",0.05))
    threshold=float(cfg.get("eval_containment",0.8))
    if not 0<fraction<1 or not 0<threshold<=1:
        raise ValueError("Invalid split or containment threshold")
    seed=str(cfg.get("seed",42))
    tokenizer_path=check_file(cfg["tokenizer"])
    tokenizer=Tokenizer.from_file(str(tokenizer_path))
    evaluation=cfg["evaluation"]
    ep=check_file(evaluation)
    index=EvaluationIndex((text for _,text,_ in rows(ep,evaluation.get("format","jsonl"),evaluation.get("text_field","text"))))
    revs=reviews()
    reg=registry()
    sources=cfg["sources"]
    if not sources:
        raise ValueError("No selected sources")
    prepared=[]
    for s in sources:
        d=reg[s["id"]]
        require_training_source(s["id"], d)
        if not approved(revs,s["id"]):
            raise ValueError("License review pending: "+s["id"])
        if not re.fullmatch(r"[0-9a-f]{40}",s["revision"]):
            raise ValueError("Source revision must be immutable commit hash")
        is_formal=d["category"]=="formal" or s["lane"]=="kernel_verified_math" or s.get("format")=="text" and any(str(f["path"]).endswith(".lean") for f in s["files"])
        clearance={}
        if is_formal:
            c=check_file(s["formal_clearance"])
            clearance=load_clearance(c,s["revision"])
        prepared.append((s,[(f,check_file(f)) for f in s["files"]],is_formal,clearance))
    output.mkdir(parents=True,exist_ok=False)
    db=Dedup(output/"dedup.sqlite")
    counters=Counter()
    by_lane=defaultdict(Counter)
    with (output/"documents.jsonl").open("x",encoding="utf-8",newline="\n") as out,(output/"rejections.jsonl").open("x",encoding="utf-8",newline="\n") as rejects:
        for s,files,is_formal,clearance in prepared:
            for f,path in files:
                for row_num,text,group in rows(path,s["format"],s.get("text_field","text"),s.get("group_field")):
                    prov={"dataset_id":s["id"],"revision":s["revision"],"file_sha256":f["sha256"],"row":row_num}
                    counters["seen"]+=1
                    reason=quality(text,int(cfg.get("min_chars",80)),int(cfg.get("max_chars",250000)),bool(cfg.get("scan_email",True)))
                    if reason is None and is_formal and not formal_allowed(text,clearance):
                        reason="formal_clearance_missing"
                    key=hash_text(normalized(text)) if isinstance(text,str) else None
                    if reason is None:
                        features=shingles(text)
                        reason=index.match(text,features,threshold)
                    if reason is None:
                        sig=simhash(features)
                        reason=db.check(key,sig)
                    if reason:
                        counters[reason]+=1
                        emit(rejects,{**prov,"normalized_sha256":key,"reason":reason})
                        continue
                    # Tokenizer is local, pinned and never loads remote code.
                    # Disable model-specific truncation/padding for real counts.
                    tokenizer.no_truncation()
                    tokenizer.no_padding()
                    tokens=len(tokenizer.encode(text,add_special_tokens=False).ids)
                    if tokens<=0:
                        counters["zero_tokens"]+=1
                        emit(rejects,{**prov,"normalized_sha256":key,"reason":"zero_tokens"})
                        continue
                    if group is not None and not isinstance(group,(str,int)):
                        raise ValueError("Group must be scalar")
                    group_key=hash_text(str(group)) if group is not None else key
                    split=split_for(group_key,seed,fraction)
                    db.add(key,sig)
                    if counters["accepted"]%1000==0:
                        db.db.commit()
                    emit(out,{**prov,"id":key,"content_sha256":hash_text(text),"group":group_key,"lane":s["lane"],"split":split,"tokens":tokens,"text":text})
                    counters["accepted"]+=1
                    counters[split+"_tokens"]+=tokens
                    by_lane[s["lane"]][split+"_tokens"]+=tokens
                    by_lane[s["lane"]][split+"_documents"]+=1
    db.close()
    if not counters["train_tokens"] or not counters["validation_tokens"]:
        raise ValueError("Empty train or validation split: incomplete output, no completion manifest")
    report={"schema":1,"status":"complete","config_sha256":digest(config_path),"evaluation_sha256":evaluation["sha256"],"tokenizer_sha256":cfg["tokenizer"]["sha256"],"seed":seed,"counts":dict(counters),"lanes":{k:dict(v) for k,v in by_lane.items()},"files":{n:digest(output/n) for n in ("documents.jsonl","rejections.jsonl")},"warnings":["Heuristic screening only; not semantic proof of quality, PII removal, or absence of contamination.","Lexical evaluation containment and SimHash have false negatives; use independent theorem-family review.","Token counts exclude special tokens, separators and packing."]}
    save(output/"manifest.json",report)
    return report
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("config",type=Path)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    print(json.dumps(prepare(a.config,a.out),indent=2))
if __name__=="__main__":
    main()
