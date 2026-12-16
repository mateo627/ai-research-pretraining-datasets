#!/usr/bin/env python3
"""Build a deterministic whole-document, no-replacement training mixture."""
import argparse
from collections import Counter
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import sqlite3
from batch_acquire import load, save, digest, registry, reviews, approved
from recur_policy import require_training_source, load_policy

def allocations(weights,budget):
    vals={k:Decimal(str(v)) for k,v in weights.items()}
    if budget<=0 or not vals or any(not v.is_finite() or v<0 for v in vals.values()) or sum(vals.values())!=1:
        raise ValueError("Positive budget and nonnegative weights summing to one required")
    raw={k:v*budget for k,v in vals.items()}
    result={k:int(v) for k,v in raw.items()}
    remainder=budget-sum(result.values())
    for k in sorted(raw,key=lambda k:(-(raw[k]-result[k]),k))[:remainder]:
        result[k]+=1
    return result
def verify(folder, required=()):
    folder=Path(folder).resolve()
    manifest=load(folder/"manifest.json")
    files=manifest.get("files")
    if manifest.get("status")!="complete" or not isinstance(files,dict) or not files:
        raise ValueError("Incomplete run")
    if not set(required)<=set(files):
        raise ValueError("Manifest does not cover all required files")
    has_jsonl=any(name in files for name in ("documents.jsonl","train.jsonl"))
    has_parquet=manifest.get("stage")=="v3-parquet-export" and {"train.parquet","validation.parquet"}<=set(files)
    if not (has_jsonl or has_parquet):
        raise ValueError("Manifest does not cover a corpus, parquet export, or training mixture")
    for name,sha in files.items():
        path=folder/name
        if (Path(name).name!=name or name in (".","..") or "\\" in name
            or not path.is_file() or path.is_symlink()
            or not path.resolve().is_relative_to(folder)
            or digest(path)!=sha):
            raise ValueError("Manifest hash mismatch or invalid path: "+name)
    return manifest
def build(corpus,output,weights,budget,seed,*,tokenizer_path=None):
    corpus,output=Path(corpus),Path(output)
    m=verify(corpus,required=("documents.jsonl",))
    parent_sha=digest(corpus/"manifest.json")
    reg,revs,policy=registry(),reviews(),load_policy()
    tokenizer=None
    if tokenizer_path is not None:
        from tokenizers import Tokenizer
        if digest(tokenizer_path)!=m["tokenizer_sha256"]:
            raise ValueError("Tokenizer hash mismatch")
        tokenizer=Tokenizer.from_file(str(tokenizer_path))
        tokenizer.no_truncation()
        tokenizer.no_padding()
    targets=allocations(weights,budget)
    output.mkdir(parents=True,exist_ok=False)
    db=sqlite3.connect(output/"selection.sqlite")
    try:
        db.execute("CREATE TABLE docs (id TEXT PRIMARY KEY,lane TEXT,rank TEXT,tokens INTEGER,record TEXT)")
        with (corpus/"documents.jsonl").open(encoding="utf-8") as f:
            for line in f:
                row=json.loads(line)
                if row["split"]!="train" or row["lane"] not in targets:
                    continue
                dataset_id=row.get("dataset_id")
                require_training_source(dataset_id,reg.get(dataset_id),policy)
                if not approved(revs,dataset_id):
                    raise ValueError("License review pending: "+dataset_id)
                if type(row["tokens"]) is not int or row["tokens"]<=0:
                    raise ValueError("Invalid token count")
                if tokenizer is not None and len(tokenizer.encode(row["text"],add_special_tokens=False).ids)!=row["tokens"]:
                    raise ValueError("Independent token recount mismatch")
                rank=hashlib.sha256((str(seed)+"\0"+row["id"]).encode()).hexdigest()
                db.execute("INSERT INTO docs VALUES (?,?,?,?,?)",(row["id"],row["lane"],rank,row["tokens"],line))
        db.execute("CREATE INDEX rank_lane ON docs(lane,rank,id)")
        db.execute("CREATE TABLE selected(id TEXT PRIMARY KEY,rank TEXT,record TEXT)")
        totals=Counter()
        counts=Counter()
        for lane,target in sorted(targets.items()):
            for ident,rank,tokens,record in db.execute("SELECT id,rank,tokens,record FROM docs WHERE lane=? ORDER BY rank,id",(lane,)):
                if tokens<=target-totals[lane]:
                    db.execute("INSERT INTO selected VALUES (?,?,?)",(ident,rank,record))
                    totals[lane]+=tokens
                    counts[lane]+=1
                if totals[lane]==target:
                    break
        db.commit()
        with (output/"train.jsonl").open("x",encoding="utf-8",newline="\n") as f:
            for (line,) in db.execute("SELECT record FROM selected ORDER BY rank,id"):
                f.write(line.rstrip("\n")+"\n")
    finally:
        db.close()
    if digest(corpus/"manifest.json")!=parent_sha:
        raise ValueError("Corpus manifest changed during mixture construction")
    verify(corpus,required=("documents.jsonl",))
    if tokenizer_path is not None and digest(tokenizer_path)!=m["tokenizer_sha256"]:
        raise ValueError("Tokenizer changed during mixture construction")
    deficits={k:v-totals[k] for k,v in targets.items()}
    report={"schema":1,"status":"complete" if not any(deficits.values()) else "underfilled","corpus_manifest_sha256":parent_sha,"token_count_status":"recounted" if tokenizer is not None else "inherited_not_recomputed","tokenizer_sha256":m["tokenizer_sha256"],"seed":str(seed),"budget":budget,"targets":targets,"actual_tokens":{k:totals[k] for k in targets},"documents":{k:counts[k] for k in targets},"deficits":deficits,"files":{"train.jsonl":digest(output/"train.jsonl")},"note":"Whole documents only, no repeats, no cross-lane substitution, no validation data, no special tokens. An underfilled mix is not an exact-budget run."}
    save(output/"manifest.json",report)
    return report
def main():
    p=argparse.ArgumentParser(description=__doc__)
    s=p.add_subparsers(dest="cmd",required=True)
    a=s.add_parser("build")
    a.add_argument("corpus",type=Path)
    a.add_argument("--out",type=Path,required=True)
    a.add_argument("--mixtures",type=Path,default=Path(__file__).resolve().parents[1]/"TRAINING_MIXTURES.json")
    a.add_argument("--mixture",required=True)
    a.add_argument("--tokens",type=int,required=True)
    a.add_argument("--seed",default="42")
    a.add_argument("--tokenizer",type=Path,help="Pinned local tokenizer for optional independent token recount")
    a=s.add_parser("verify")
    a.add_argument("folder",type=Path)
    args=p.parse_args()
    if args.cmd=="verify":
        print(json.dumps(verify(args.folder),indent=2))
    else:
        row=next(x for x in load(args.mixtures)["mixtures"] if x["id"]==args.mixture)
        report=build(args.corpus,args.out,row["weights"],args.tokens,args.seed,tokenizer_path=args.tokenizer)
        print(json.dumps(report,indent=2))
        if report["status"]!="complete":
            raise SystemExit(2)
if __name__=="__main__":
    main()
