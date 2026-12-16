#!/usr/bin/env python3
"""Offline repository consistency and provenance validation. No remote calls."""
import argparse
from collections import Counter
from decimal import Decimal, InvalidOperation
import hashlib
import json
from pathlib import Path
import re
from recur_integrity import validate_metadata

ROOT=Path(__file__).resolve().parents[1]
HEX40=re.compile(r"[0-9a-f]{40}")
ID=re.compile(r"[a-z0-9][a-z0-9-]*")
def read(path):
    return json.loads(path.read_text(encoding="utf-8"))
def unique(rows,key):
    counts=Counter(row[key] for row in rows)
    duplicates=sorted(k for k,v in counts.items() if v>1)
    if duplicates:
        raise ValueError(f"Duplicate {key}: {duplicates}")
    return set(counts)
def blob_sha(path):
    data=path.read_bytes()
    return hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
def validate(root):
    root=Path(root).resolve()
    errors=[]
    try:
        validate_metadata(root)
    except (OSError,ValueError,TypeError,KeyError) as exc:
        errors.append("RECUR metadata: "+str(exc))
    try:
        datasets=read(root/"DATASET_REGISTRY.json")["datasets"]
        licenses=read(root/"LICENSE_REGISTRY.json")["licenses"]
        upstream=read(root/"UPSTREAM_REPOSITORIES.json")["repositories"]
        ids=unique(datasets,"id")
        if not ids or not all(ID.fullmatch(k) for k in ids):
            raise ValueError("Empty registry or malformed dataset ID")
        if ids!=unique(licenses,"id"):
            raise ValueError("Dataset/license registry mismatch")
        unique(upstream,"source")
        for row in datasets:
            if row.get("kind") not in {"hf","github","collection"} or not str(row.get("source_url","")).startswith("https://"):
                raise ValueError("Invalid dataset source: "+row["id"])
            rev=row.get("revision")
            if rev is not None and not HEX40.fullmatch(rev):
                raise ValueError("Unpinned revision: "+row["id"])
        datasets_by_id={row["id"]:row for row in datasets}
        for row in licenses:
            ds=datasets_by_id[row["id"]]
            if row.get("source_url")!=ds.get("source_url") or row.get("license_hint")!=ds.get("license_hint"):
                raise ValueError("Dataset/license metadata drift: "+row["id"])
            if ds.get("license_review")!=row.get("review_status"):
                raise ValueError("Dataset/license review status drift: "+row["id"])
            if row.get("review_status")=="approved":
                if not row.get("review_evidence"):
                    raise ValueError("Approved license lacks evidence: "+row["id"])
                if row.get("approved_use") not in {"training","training_and_redistribution"}:
                    raise ValueError("Approved license lacks valid approved_use: "+row["id"])
        all_sources=read(root/"configs/acquisition.all.example.json")["sources"]
        if unique(all_sources,"id")!=ids:
            raise ValueError("All-source inventory differs from dataset registry")
        for path in [root/"configs/acquisition.example.json",root/"configs/corpus.example.json"]:
            if not unique(read(path)["sources"],"id")<=ids:
                raise ValueError("Unknown dataset in "+path.name)
        lean_cfg=read(root/"configs/lean-audit.example.json")
        for key in ("imports","declarations"):
            vals=lean_cfg.get(key)
            if not isinstance(vals,list) or not vals or not all(isinstance(v,str) and v.strip() for v in vals):
                raise ValueError("Invalid lean-audit.example.json field: "+key)
        gh_wf=root/".github/workflows/reliability.yml"
        ci_wf=root/"ci/reliability.yml"
        if gh_wf.is_file()!=ci_wf.is_file():
            raise ValueError("Missing mirrored CI workflow file (.github/workflows/reliability.yml vs ci/reliability.yml)")
        if gh_wf.is_file() and ci_wf.is_file() and gh_wf.read_bytes()!=ci_wf.read_bytes():
            raise ValueError("CI workflow drift between .github/workflows/reliability.yml and ci/reliability.yml")
        mixtures=read(root/"TRAINING_MIXTURES.json")["mixtures"]
        unique(mixtures,"id")
        for row in mixtures:
            weights=[Decimal(str(v)) for v in row["weights"].values()]
            if not weights or any(not v.is_finite() or v<0 for v in weights) or sum(weights)!=1:
                raise ValueError("Invalid mixture weights: "+row["id"])
    except (OSError,ValueError,TypeError,KeyError,InvalidOperation) as exc:
        errors.append(str(exc))
        datasets=[]; upstream=[]
    copies=0
    manifests=list((root/"corpora/quarantine").glob("*/COPY_MANIFEST.json"))
    if not manifests:
        errors.append("No upstream copy manifests found")
    declared=set()
    for manifest in manifests:
        try:
            obj=read(manifest)
            if not HEX40.fullmatch(obj["revision"]):
                raise ValueError("Unpinned source revision")
            for row in obj["files"]:
                rel=Path(row["path"])
                path=root/rel
                if rel.is_absolute() or ".." in rel.parts or "\\" in row["path"] or not path.resolve().is_relative_to(manifest.parent.resolve()) or path.is_symlink():
                    raise ValueError("Unsafe copy path: "+row["path"])
                if row["path"] in declared:
                    raise ValueError("Duplicate copied path")
                declared.add(row["path"])
                if row["revision"]!=obj["revision"] or row["source"]!=obj["source"]:
                    raise ValueError("Inconsistent source provenance")
                if blob_sha(path)!=row["sha"]:
                    raise ValueError("Original Git blob hash mismatch: "+row["path"])
                copies+=1
        except (OSError,ValueError,TypeError,KeyError) as exc:
            errors.append(f"{manifest.name}: {exc}")
    qroot=root/"corpora/quarantine"
    if qroot.is_dir():
        allowed_meta={qroot/"README.md",*manifests}
        for fp in sorted(qroot.rglob("*")):
            if fp.is_file() and fp not in allowed_meta:
                rel_posix=fp.relative_to(root).as_posix()
                if rel_posix not in declared:
                    errors.append(f"Undeclared file in corpora/quarantine: {rel_posix}")
    return {"status":"pass" if not errors else "fail","dataset_entries":len(datasets),"upstream_repositories":len(upstream),"verified_copied_files":copies,"errors":errors}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,default=ROOT)
    args=p.parse_args()
    report=validate(args.root)
    print(json.dumps(report,indent=2))
    if report["errors"]:
        raise SystemExit(1)
if __name__=="__main__":
    main()
