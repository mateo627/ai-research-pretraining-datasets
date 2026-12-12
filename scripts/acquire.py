#!/usr/bin/env python3
"""Resolve source revisions and acquire explicitly selected, license-reviewed files.
Python 3.10+. Install requirements.txt. No download without --apply.
"""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import subprocess
import sys
from datetime import datetime, timezone
from recur_policy import require_training_source

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "DATASET_REGISTRY.json"
LICENSES = ROOT / "LICENSE_REGISTRY.json"

def write_new(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)
        f.write("\n")

def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def safe_path(name):
    p = PurePosixPath(name)
    if p.is_absolute() or ".." in p.parts or "\\" in name or ":" in name or not p.parts:
        raise ValueError(f"Unsafe source path: {name}")
    return Path(*p.parts)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("id", nargs="?")
    p.add_argument("--list", action="store_true")
    p.add_argument("--revision", help="Commit hash or ref to resolve; defaults to source default")
    p.add_argument("--prefix", help="Explicit source path prefix; registry prefix otherwise")
    p.add_argument("--max-bytes", type=int, default=100_000_000)
    p.add_argument("--max-files", type=int, default=1)
    p.add_argument("--output", type=Path, default=ROOT / "data")
    p.add_argument("--apply", action="store_true")
    p.add_argument("--allow-nondata", action="store_true", help="Allow explicitly selected non-data files; review source first")
    args = p.parse_args()
    items = json.loads(REGISTRY.read_text(encoding="utf-8"))["datasets"]
    if args.list:
        for d in items:
            print(d["id"], d["kind"], d["source"])
        return 0
    d = next((x for x in items if x["id"] == args.id), None)
    if not d:
        p.error("Choose a dataset ID from --list")
    if args.apply:
        require_training_source(d["id"], d)
    if args.max_bytes <= 0 or args.max_files <= 0:
        p.error("Limits must be positive")
    if d["kind"] != "hf":
        print(f"Manual acquisition required: {d['source_url']}")
        if d["kind"] == "github":
            r = subprocess.run(["git","ls-remote",d["source_url"]+".git",args.revision or "HEAD"], capture_output=True, text=True)
            if r.returncode:
                print(r.stderr, file=sys.stderr)
                return 2
            print(r.stdout.strip())
            print("Pin the reported commit, review terms, then clone and check out locally. Repository cloning is not performed by this script.")
        return 2 if args.apply else 0
    from huggingface_hub import HfApi, hf_hub_download
    api = HfApi()
    info = api.dataset_info(d["source"], revision=args.revision or d["revision"], files_metadata=True)
    rev = info.sha
    if not rev:
        raise RuntimeError("Unable to resolve immutable revision")
    prefix = args.prefix if args.prefix is not None else d["prefix"]
    if args.apply and not prefix:
        p.error("Specify --prefix for actual acquisition to avoid ambiguous subset selection")
    suffixes = (".parquet", ".jsonl", ".jsonl.gz", ".jsonl.zst", ".arrow", ".txt", ".csv", ".json", ".tar", ".tar.gz", ".zst")
    candidates = []
    for s in sorted(info.siblings or [], key=lambda x: x.rfilename):
        name = s.rfilename
        if prefix and not name.startswith(prefix):
            continue
        safe_path(name)
        if not args.allow_nondata and (not name.endswith(suffixes) or name.rsplit("/",1)[-1].lower() in ("readme.json","dataset_info.json","dataset_infos.json","metadata.json","config.json","license.txt")):
            continue
        if s.size is None or s.size <= 0:
            continue
        lfs = getattr(s, "lfs", None)
        upstream_sha = (lfs.get("sha256") if isinstance(lfs, dict) else getattr(lfs, "sha256", None)) if lfs is not None else None
        candidates.append({"path":name,"bytes":s.size,**({"upstream_sha256":upstream_sha} if upstream_sha else {})})
    selected = []
    total = 0
    for f in candidates:
        if len(selected) >= args.max_files:
            break
        if total + f["bytes"] <= args.max_bytes:
            selected.append(f)
            total += f["bytes"]
    plan = {"dataset":d["id"],"source":d["source"],"revision":rev,"prefix":prefix,"candidate_count":len(candidates),"selected":selected,"total_bytes":total}
    print(json.dumps(plan, indent=2))
    if not args.apply:
        print("Dry run; no dataset files downloaded.")
        return 0
    review = next((r for r in json.loads(LICENSES.read_text(encoding="utf-8"))["licenses"] if r["id"] == d["id"]), {})
    if review.get("review_status") != "approved" or not review.get("review_evidence") or review.get("approved_use") not in ("training","training_and_redistribution"):
        p.error("Document approved training use and review evidence in LICENSE_REGISTRY.json first")
    if not selected:
        p.error("No known-size files fit the chosen prefix and budget")
    target = args.output.resolve() / d["id"] / rev
    target.mkdir(parents=True, exist_ok=True)
    records = []
    for entry in selected:
        rel = safe_path(entry["path"])
        destination = target / rel
        if not destination.resolve().is_relative_to(target.resolve()):
            raise RuntimeError("Destination escapes dataset directory")
        if destination.exists():
            if destination.stat().st_size != entry["bytes"]:
                raise RuntimeError(f"Existing file size mismatch: {destination}")
            # Verify remote digest if provided; otherwise require a fresh acquisition.
            raise RuntimeError(f"Existing file; choose a new output or verify separately: {destination}")
        path = Path(hf_hub_download(repo_id=d["source"], repo_type="dataset", filename=entry["path"], revision=rev, local_dir=target))
        if path.resolve() != destination.resolve() or path.stat().st_size != entry["bytes"]:
            raise RuntimeError(f"Downloaded file path/size mismatch: {path}")
        actual_sha = sha256(path)
        if entry.get("upstream_sha256") and actual_sha != entry["upstream_sha256"]:
            path.unlink(missing_ok=True)
            raise RuntimeError(f"Downloaded file SHA-256 mismatch: {path}")
        records.append({**entry,"sha256":actual_sha})
    manifest = {**plan, "downloaded_at_utc":datetime.now(timezone.utc).isoformat(), "files":records, "license_review":review}
    write_new(target / ("acquisition-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ") + ".json"), manifest)
    print(f"Acquired {len(records)} files; SHA-256 manifest written under {target}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
