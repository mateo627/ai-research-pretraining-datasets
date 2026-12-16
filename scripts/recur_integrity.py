"""Offline metadata checks, private inventory and artifact binding. No Lean execution."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
from recur_policy import load_policy

ROOT=Path(__file__).resolve().parents[1]
HEX64=re.compile(r"[0-9a-f]{64}")
PART=re.compile(r"^(.*)\.(\d{3,})$")

def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))

def sha256(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""):
            h.update(block)
    return h.hexdigest()

def bound_file(root,name,expected):
    if not isinstance(name,str) or not isinstance(expected,str) or not HEX64.fullmatch(expected):
        raise ValueError("Missing artifact path or SHA-256")
    rel=PurePosixPath(name)
    if not rel.parts or rel.is_absolute() or ".." in rel.parts or "\\" in name or ":" in name:
        raise ValueError("Unsafe artifact path")
    root=Path(root).resolve()
    p=root
    for part in rel.parts:
        p=p/part
        if p.is_symlink():
            raise ValueError("Symlink artifact refused")
    if not p.is_file() or not p.resolve().is_relative_to(root) or sha256(p)!=expected:
        raise ValueError("Missing or mismatched artifact: "+name)
    return p.resolve()

def load_clearance(path,revision):
    """Validate actual file hashes, not the truth of the logs or proof semantics."""
    path=Path(path).resolve()
    obj=read(path)
    if obj.get("schema_version")!=2 or not isinstance(obj.get("documents"),list) or not obj["documents"]:
        raise ValueError("Formal clearance schema v2 required")
    result={}
    for row in obj["documents"]:
        key=row.get("content_sha256")
        if not isinstance(key,str) or not HEX64.fullmatch(key) or key in result:
            raise ValueError("Duplicate or invalid clearance content hash")
        if row.get("source_revision")!=revision:
            raise ValueError("Clearance revision mismatch")
        for k in ("lean_toolchain","kernel_checker_id","independent_checker_id"):
            if not isinstance(row.get(k),str) or not row[k].strip():
                raise ValueError("Missing clearance field: "+k)
        if row["kernel_checker_id"].strip().casefold()==row["independent_checker_id"].strip().casefold():
            raise ValueError("Distinct checker identities required")
        artifacts={s:bound_file(path.parent,row.get(s+"_path"),row.get(s+"_sha256"))
                   for s in ("statement","proof","dependency_lock","audit_log","independent_log")}
        if artifacts["audit_log"]==artifacts["independent_log"]:
            raise ValueError("Distinct checker logs required")
        result[key]=row
    return result

def validate_metadata(root=ROOT):
    root=Path(root)
    policy=load_policy(root)
    m=read(root/"RECUR_LIBRARY_MANIFEST.json")
    if m.get("schema_version")!=1 or m.get("status")!="metadata_only_non_atomic_observation":
        raise ValueError("Invalid library snapshot")
    rows=m["categories"]
    seen=set()
    for row in rows:
        k=row["id"]
        if not isinstance(k,str) or not re.fullmatch(r"\d{2}",k) or k in seen:
            raise ValueError("Duplicate or invalid category")
        seen.add(k)
        for field in ("file_entries","observed_bytes"):
            if type(row[field]) is not int or row[field]<0:
                raise ValueError("Invalid category count")
        if row["admission"]!=("no_train" if k in policy["no_train_categories"] else "quarantine"):
            raise ValueError("Category admission mismatch")
    if not set(policy["no_train_categories"])<=seen:
        raise ValueError("Reserved category missing")
    totals={"file_entries":sum(x["file_entries"] for x in rows),
            "observed_bytes":sum(x["observed_bytes"] for x in rows),
            "top_level_categories":len(rows)}
    if m["totals"]!=totals:
        raise ValueError("Library totals do not reconcile")
    c=read(root/"RESEARCH_CLAIMS.json")
    if c.get("schema_version")!=1 or c.get("status")!="historical_claim_index":
        raise ValueError("Invalid claims index")
    ids=set()
    for row in c["claims"]:
        if not row["id"] or row["id"] in ids or row["status"]!="reported" or not row.get("limitations") or not row.get("evidence"):
            raise ValueError("Invalid claim")
        ids.add(row["id"])
        for name in row["evidence"]:
            rel=PurePosixPath(name)
            path=root/name
            if rel.is_absolute() or ".." in rel.parts or "\\" in name or ":" in name or not path.is_file() or not path.resolve().is_relative_to(root.resolve()):
                raise ValueError("Missing or unsafe claim evidence")
    return {**totals,"historical_claims":len(ids),"status":"metadata_consistent_only"}

def inventory(root,hash_files=False):
    root=Path(root).resolve()
    if not root.is_dir():
        raise ValueError("Not a library directory")
    rows,parts=[],defaultdict(list)
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise ValueError("Symlink in library")
        if not path.is_file():
            continue
        name=path.relative_to(root).as_posix()
        category=name.split("/",1)[0].split(" ",1)[0]
        rows.append({"path":name,"bytes":path.stat().st_size,
                     "sha256":sha256(path) if hash_files else None,
                     "admission":"no_train" if category in ("17","99") else "quarantine"})
        m=PART.fullmatch(name)
        if m:
            parts[m.group(1)].append(int(m.group(2)))
    groups=[]
    for name,nums in sorted(parts.items()):
        nums=sorted(nums)
        gaps=[]
        previous=0
        for n in nums:
            if n>previous+1:
                gaps.append([previous+1,n-1])
            previous=max(previous,n)
        groups.append({"archive":name,"observed_parts":nums,"missing_ranges":gaps,
                       "status":"observed_gap" if gaps or nums[0]!=1 or len(set(nums))!=len(nums)
                                else "contiguous_observed_prefix_not_complete"})
    return {"schema_version":1,"status":"local_inventory_not_admission",
            "file_entries":len(rows),"observed_bytes":sum(x["bytes"] for x in rows),
            "files":rows,"split_archives":groups,
            "warning":"Keep detailed paths private. A contiguous prefix cannot prove that the final part exists."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="command",required=True)
    sub.add_parser("validate")
    s=sub.add_parser("inventory")
    s.add_argument("root",type=Path)
    s.add_argument("--out",type=Path,required=True)
    s.add_argument("--hash-files",action="store_true")
    a=p.parse_args()
    if a.command=="validate":
        print(json.dumps(validate_metadata(),indent=2))
        return
    if a.out.resolve().is_relative_to(a.root.resolve()):
        raise ValueError("Place inventory output outside scanned root")
    report=inventory(a.root,a.hash_files)
    with a.out.open("x",encoding="utf-8") as out:
        json.dump(report,out,indent=2,ensure_ascii=False)
        out.write("\n")

if __name__=="__main__":
    main()
