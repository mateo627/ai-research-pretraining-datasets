#!/usr/bin/env python3
"""Plan and download a bounded set of exact Hugging Face dataset files.
Python 3.10+. Plan is read-only; apply requires documented training permission.
"""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
from datetime import datetime, timezone
from recur_policy import require_training_source

ROOT = Path(__file__).resolve().parents[1]
def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))
def save(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as f:
        json.dump(value, f, indent=2, ensure_ascii=False)
        f.write("\n")
def digest(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for b in iter(lambda: f.read(1048576), b""):
            h.update(b)
    return h.hexdigest()
def safe(name):
    p = PurePosixPath(name)
    if not p.parts or p.is_absolute() or "\\" in name or ".." in p.parts or ":" in name:
        raise ValueError(f"Unsafe path: {name}")
    return Path(*p.parts)
def approved(reviews, dataset_id):
    row = reviews.get(dataset_id, {})
    return row.get("review_status") == "approved" and bool(row.get("review_evidence")) and row.get("approved_use") in ("training", "training_and_redistribution")
def registry():
    return {r["id"]: r for r in load(ROOT/"DATASET_REGISTRY.json")["datasets"]}
def reviews():
    return {r["id"]: r for r in load(ROOT/"LICENSE_REGISTRY.json")["licenses"]}
DATA_SUFFIXES = (".parquet",".jsonl",".jsonl.gz",".jsonl.zst",".arrow",".txt",".csv",".json",".tar",".tar.gz")
def build_plan(selection, max_bytes):
    from huggingface_hub import HfApi
    if max_bytes <= 0:
        raise ValueError("Positive global byte budget required")
    api = HfApi()
    reg = registry()
    rows, skipped = [], []
    remaining = max_bytes
    seen = set()
    for s in selection:
        dataset_id = s["id"]
        d = reg[dataset_id]
        if dataset_id in seen:
            raise ValueError(f"Duplicate selection: {dataset_id}")
        seen.add(dataset_id)
        if d["kind"] != "hf":
            skipped.append({"id":dataset_id,"reason":"manual source acquisition required","source":d["source_url"]})
            continue
        prefix = s.get("prefix") or d.get("prefix")
        if not prefix:
            skipped.append({"id":dataset_id,"reason":"explicit file prefix required","source":d["source_url"]})
            continue
        safe(prefix)
        limit = min(int(s.get("max_bytes",100_000_000)),remaining)
        max_files = int(s.get("max_files",1))
        if max_files <= 0 or int(s.get("max_bytes",100_000_000)) <= 0:
            raise ValueError("Positive per-source limits required")
        info = api.dataset_info(d["source"],revision=s.get("revision") or d.get("revision"),files_metadata=True)
        if not info.sha:
            raise RuntimeError("Source did not resolve to a commit")
        chosen = []
        total = 0
        for file in sorted(info.siblings or [],key=lambda f:f.rfilename):
            name = file.rfilename
            if not name.startswith(prefix) or not name.endswith(DATA_SUFFIXES):
                continue
            safe(name)
            if name.rsplit("/",1)[-1].lower() in {"license.txt","readme.json","dataset_info.json","dataset_infos.json","config.json","metadata.json"}:
                continue
            if file.size is None or file.size <= 0:
                continue
            if len(chosen) >= max_files:
                break
            if total + file.size > limit:
                continue
            lfs = getattr(file,"lfs",None)
            sha = getattr(lfs,"sha256",None) if lfs else None
            chosen.append({"path":name,"bytes":file.size,"upstream_sha256":sha})
            total += file.size
        if not chosen:
            skipped.append({"id":dataset_id,"reason":"no matching known-size file fits budget","source":d["source_url"]})
            continue
        rows.append({"id":dataset_id,"source":d["source"],"revision":info.sha,"prefix":prefix,"files":chosen})
        remaining -= total
    return {"schema":1,"max_bytes":max_bytes,"planned_bytes":max_bytes-remaining,"sources":rows,"skipped":skipped,"selection_order":"lexicographic whole files; not random"}
def apply(plan, output):
    from huggingface_hub import HfApi, hf_hub_download
    import re
    reg = registry()
    revs = reviews()
    if plan.get("schema") != 1 or not isinstance(plan.get("sources"),list) or not plan["sources"]:
        raise ValueError("Invalid or empty acquisition plan")
    if type(plan.get("max_bytes")) is not int or type(plan.get("planned_bytes")) is not int or not 0 < plan["planned_bytes"] <= plan["max_bytes"]:
        raise ValueError("Invalid acquisition budget")
    total = 0
    destinations = set()
    source_ids = set()
    for d in plan["sources"]:
        if d["id"] in source_ids or not isinstance(d.get("files"),list) or not d["files"]:
            raise ValueError("Duplicate source or empty file selection")
        source_ids.add(d["id"])
        original = reg[d["id"]]
        if original["kind"] != "hf" or d["source"] != original["source"] or not re.fullmatch(r"[0-9a-f]{40}",d["revision"]):
            raise ValueError("Unexpected source or unpinned revision")
        require_training_source(d["id"], original)
        if not approved(revs,d["id"]):
            raise ValueError(f"License review pending: {d['id']}")
        for f in d["files"]:
            safe(f["path"])
            if not d.get("prefix") or not isinstance(d["prefix"], str) or not f["path"].startswith(d["prefix"]) or type(f["bytes"]) is not int or f["bytes"] <= 0:
                raise ValueError("Invalid planned file")
            key = (d["id"],d["revision"],f["path"])
            if key in destinations:
                raise ValueError("Duplicate planned destination")
            destinations.add(key)
            total += f["bytes"]
    if total != plan["planned_bytes"] or total > plan["max_bytes"] or total <= 0:
        raise ValueError("Plan byte budget mismatch")
    # Recheck actual remote metadata before any payload transfer: a modified
    # plan must not bypass the declared byte cap with false file sizes.
    api = HfApi()
    for d in plan["sources"]:
        remote = api.dataset_info(d["source"],revision=d["revision"],files_metadata=True)
        if remote.sha != d["revision"]:
            raise ValueError("Remote revision mismatch")
        remote_files = {f.rfilename:f for f in remote.siblings or []}
        for f in d["files"]:
            actual = remote_files.get(f["path"])
            if actual is None or actual.size != f["bytes"]:
                raise ValueError("Remote file missing or size changed: "+f["path"])
            lfs = getattr(actual,"lfs",None)
            upstream = getattr(lfs,"sha256",None) if lfs else None
            if upstream and upstream != f.get("upstream_sha256"):
                raise ValueError("Remote digest mismatch: "+f["path"])
    output = Path(output).resolve()
    records = []
    for d in plan["sources"]:
        folder = output / d["id"] / d["revision"]
        if not folder.resolve().is_relative_to(output):
            raise ValueError("Dataset folder escapes output root")
        folder.mkdir(parents=True,exist_ok=True)
        for f in d["files"]:
            dest = folder / safe(f["path"])
            if not dest.resolve().is_relative_to(folder.resolve()):
                raise ValueError("Path escape")
            # Do not silently trust existing local data. Check exact bytes if a
            # publisher SHA exists; otherwise require a new output location.
            if dest.exists():
                if not f.get("upstream_sha256") or digest(dest) != f["upstream_sha256"]:
                    raise ValueError(f"Existing file not independently verified: {dest}")
            else:
                path = Path(hf_hub_download(repo_id=d["source"],repo_type="dataset",filename=f["path"],revision=d["revision"],local_dir=folder))
                if path.resolve() != dest.resolve():
                    raise ValueError("Unexpected downloaded path")
            if dest.stat().st_size != f["bytes"]:
                raise ValueError("Downloaded size mismatch")
            sha = digest(dest)
            if f.get("upstream_sha256") and sha != f["upstream_sha256"]:
                raise ValueError("Publisher SHA-256 mismatch")
            records.append({"id":d["id"],"source":d["source"],"revision":d["revision"],"source_path":f["path"],"path":str(dest),"bytes":f["bytes"],"sha256":sha,"publisher_sha256":f.get("upstream_sha256")})
    now = datetime.now(timezone.utc)
    report = output / ("acquisition-"+now.strftime("%Y%m%dT%H%M%S%fZ")+".json")
    save(report,{"schema":1,"status":"complete","time":now.isoformat(),"files":records,"bytes":total})
    return report
def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd",required=True)
    a = sub.add_parser("plan")
    a.add_argument("selection",type=Path)
    a.add_argument("--max-bytes",type=int,default=5_000_000_000)
    a.add_argument("--out",type=Path,required=True)
    a = sub.add_parser("apply")
    a.add_argument("plan",type=Path)
    a.add_argument("--output",type=Path,default=ROOT/"data")
    args = p.parse_args()
    if args.cmd == "plan":
        plan = build_plan(load(args.selection)["sources"],args.max_bytes)
        save(args.out,plan)
        print(json.dumps({"planned_bytes":plan["planned_bytes"],"sources":len(plan["sources"]),"skipped":plan["skipped"]},indent=2))
    else:
        print(apply(load(args.plan),args.output))
if __name__ == "__main__":
    main()
