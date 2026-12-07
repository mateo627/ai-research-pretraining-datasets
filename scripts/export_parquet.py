#!/usr/bin/env python3
"""Export a verified V3 corpus to separate, lossless local Parquet files."""
import argparse
from collections import Counter
from contextlib import ExitStack
import hashlib
import json
from pathlib import Path
from batch_acquire import digest, save
from mix_training import verify
from refine_corpus import read_rows, validate_row

SPLITS=("train","validation")
COLUMNS=("id","dataset_id","lane","split","tokens","text","metadata_json")
def canonical(row):
    return json.dumps(row,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode("utf-8")
def packed(row):
    original={k:v for k,v in row.items() if k!="quality_v3"}
    validate_row(original)
    q=row.get("quality_v3")
    if not isinstance(q,dict) or not q.get("version"):
        raise ValueError("Missing V3 quality metadata")
    meta={k:v for k,v in row.items() if k!="text"}
    return {**{k:row[k] for k in COLUMNS[:-1]},"metadata_json":canonical(meta).decode("utf-8")}
def unpacked(row):
    meta=json.loads(row["metadata_json"])
    if not isinstance(meta,dict) or "text" in meta:
        raise ValueError("Invalid stored document metadata")
    for k in COLUMNS[:-2]:
        if row[k]!=meta.get(k):
            raise ValueError("Parquet projection mismatch: "+k)
    record={**meta,"text":row["text"]}
    packed(record)  # Recheck content/provenance hashes and required metadata.
    return record
def update_digest(h,row):
    h.update(canonical(row)+b"\n")

def export(source,output,batch_rows=256,batch_bytes=16_000_000,compression="zstd"):
    import pyarrow as pa
    import pyarrow.parquet as pq
    if not 1<=batch_rows<=4096 or not 1_000_000<=batch_bytes<=256_000_000:
        raise ValueError("Invalid batch limits")
    source=Path(source).resolve()
    output=Path(output).resolve()
    parent=verify(source,required=("documents.jsonl","rejections.jsonl","analytics.json"))
    if parent.get("stage")!="v3-refinement":
        raise ValueError("Expected a completed V3 refinement")
    parent_sha=digest(source/"manifest.json")
    output.mkdir(parents=True,exist_ok=False)
    schema=pa.schema([pa.field("id",pa.string(),nullable=False),pa.field("dataset_id",pa.string(),nullable=False),
                      pa.field("lane",pa.string(),nullable=False),pa.field("split",pa.string(),nullable=False),
                      pa.field("tokens",pa.int64(),nullable=False),pa.field("text",pa.string(),nullable=False),
                      pa.field("metadata_json",pa.string(),nullable=False)])
    counts={s:Counter() for s in SPLITS}
    expected={s:hashlib.sha256() for s in SPLITS}
    buffers={s:[] for s in SPLITS}
    sizes=Counter()
    with ExitStack() as stack:
        writers={s:stack.enter_context(pq.ParquetWriter(output/(s+".parquet"),schema,compression=compression)) for s in SPLITS}
        def flush(split):
            if buffers[split]:
                table=pa.Table.from_pylist(buffers[split],schema=schema)
                writers[split].write_table(table,row_group_size=len(buffers[split]))
                buffers[split].clear()
                sizes[split]=0
        for r in read_rows(source/"documents.jsonl"):
            record=packed(r)
            split=r["split"]
            size=sum(len(v.encode("utf-8")) if isinstance(v,str) else 8 for v in record.values())
            if size>batch_bytes:
                raise ValueError("Single document exceeds payload batch limit")
            if len(buffers[split])>=batch_rows or sizes[split]+size>batch_bytes:
                flush(split)
            buffers[split].append(record)
            sizes[split]+=size
            counts[split]["documents"]+=1
            counts[split]["tokens"]+=r["tokens"]
            update_digest(expected[split],r)
        for s in SPLITS:
            flush(s)
    for s in SPLITS:
        if not counts[s]["documents"] or counts[s]["tokens"]!=parent["counts"][s+"_tokens"]:
            raise ValueError("Export count mismatch: "+s)
    if sum(c["documents"] for c in counts.values())!=parent["counts"]["accepted"]:
        raise ValueError("Export document total mismatch")
    if digest(source/"manifest.json")!=parent_sha:
        raise ValueError("Input manifest changed")
    verify(source,required=("documents.jsonl","rejections.jsonl","analytics.json"))
    # Independently read the stored Parquet payload back in smaller batches.
    # Preserve split-local order and verify every reconstructed canonical row.
    for s in SPLITS:
        h=hashlib.sha256()
        observed=Counter()
        file=pq.ParquetFile(output/(s+".parquet"))
        if not file.schema_arrow.equals(schema,check_metadata=False):
            raise ValueError("Parquet schema mismatch")
        for rb in file.iter_batches(batch_size=min(batch_rows,64)):
            for stored in rb.to_pylist():
                r=unpacked(stored)
                if r["split"]!=s:
                    raise ValueError("Split leakage in Parquet")
                observed["documents"]+=1
                observed["tokens"]+=r["tokens"]
                update_digest(h,r)
        if observed!=counts[s] or h.hexdigest()!=expected[s].hexdigest():
            raise ValueError("Parquet round-trip mismatch: "+s)
    report={"schema":1,"stage":"v3-parquet-export","status":"complete","parent_manifest_sha256":parent_sha,
            "tokenizer_sha256":parent["tokenizer_sha256"],"evaluation_sha256":parent["evaluation_sha256"],
            "compression":compression,"batch_rows":batch_rows,"batch_payload_bytes_per_split":batch_bytes,
            "roundtrip_verified":True,"splits":{s:{**dict(counts[s]),"canonical_rows_sha256":expected[s].hexdigest()} for s in SPLITS},
            "files":{s+".parquet":digest(output/(s+".parquet")) for s in SPLITS},
            "warnings":["Batch payload limits are not hard limits on total process RSS or compression overhead.",
                        "Parquet export does not independently validate tokenization, licensing, theorem semantics or absence of contamination."]}
    save(output/"manifest.json",report)
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--batch-rows",type=int,default=256)
    p.add_argument("--batch-bytes",type=int,default=16_000_000)
    p.add_argument("--compression",choices=("zstd","snappy","none"),default="zstd")
    a=p.parse_args()
    print(json.dumps(export(a.source,a.out,a.batch_rows,a.batch_bytes,"NONE" if a.compression=="none" else a.compression),indent=2))
if __name__=="__main__":
    main()
