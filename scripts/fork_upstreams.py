#!/usr/bin/env python3
"""Optional public upstream forks under the authenticated personal GitHub account.
Default: dry run. No repository creation beyond forks; no raw dataset download.
"""
import argparse
import datetime
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]

def gh(*args):
    return subprocess.run(["gh", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")

def lookup(name):
    p = gh("api", "repos/" + name)
    if p.returncode:
        return None, p.stderr.strip()
    return json.loads(p.stdout), ""

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--apply", action="store_true", help="Request public forks on GitHub")
    args = p.parse_args()
    registry = json.loads((ROOT / "UPSTREAM_REPOSITORIES.json").read_text(encoding="utf-8"))
    owner = registry["owner"]
    if not args.apply:
        for r in registry["repositories"]:
            print(f"Would request fork {r['source']} under {owner}")
        print("Dry run only. Public upstreams may create public forks. Use --apply after reviewing terms.")
        return 0
    who = gh("api","user","--jq",".login")
    if who.returncode or who.stdout.strip().lower() != owner.lower():
        p.error(f"Authenticate GitHub CLI as {owner} first")
    results = []
    for row in registry["repositories"]:
        source = row["source"]
        result = {"source":source, "status":"skipped"}
        upstream, err = lookup(source)
        if not upstream:
            result["error"] = err
        elif upstream.get("private") or not upstream.get("allow_forking",True):
            result["error"] = "Private or non-forkable upstream"
        else:
            canonical = upstream["full_name"]
            dest = owner + "/" + upstream["name"]
            result.update({"canonical":canonical,"destination":dest,"repository_license":(upstream.get("license") or {}).get("spdx_id")})
            rev = gh("api","repos/"+canonical+"/commits/"+upstream["default_branch"],"--jq",".sha")
            if not rev.returncode:
                result["upstream_revision_at_request"] = rev.stdout.strip()
            current, err = lookup(dest)
            if current:
                if current.get("fork") and (current.get("parent") or {}).get("full_name","").lower() == canonical.lower():
                    result["status"] = "existing_verified_fork"
                else:
                    result["error"] = "Destination exists; left untouched"
            elif "404" not in err and "Not Found" not in err:
                result["error"] = err
            else:
                req = gh("api","--method","POST","repos/"+canonical+"/forks")
                if req.returncode:
                    result["error"] = req.stderr.strip()
                else:
                    current, _ = lookup(dest)
                    if current and current.get("fork") and (current.get("parent") or {}).get("full_name","").lower() == canonical.lower():
                        result["status"] = "verified_fork"
                    else:
                        result["status"] = "requested_not_yet_verified"
        print(json.dumps(result, ensure_ascii=False), flush=True)
        results.append(result)
    folder = ROOT / "runs"
    folder.mkdir(exist_ok=True)
    path = folder / ("forks-"+datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")+".json")
    with path.open("x",encoding="utf-8") as f:
        json.dump(results,f,indent=2,ensure_ascii=False)
    print(f"Report: {path}")
    return 0 if all(r["status"] in ("verified_fork","existing_verified_fork") for r in results) else 2

if __name__ == "__main__":
    sys.exit(main())
