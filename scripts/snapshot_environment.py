#!/usr/bin/env python3
"""Capture exact installed package versions in a dedicated reviewed environment.
This is a platform-specific version snapshot, not a cross-platform hash lock.
"""
import argparse
import importlib.metadata as md
import json
from pathlib import Path
import platform
import re
import subprocess
import sys
from batch_acquire import save,digest

def snapshot(output):
    if sys.prefix==sys.base_prefix:
        raise ValueError("Create and activate a dedicated virtual environment first")
    subprocess.run([sys.executable,"-m","pip","check"],check=True)
    versions={}
    for dist in md.distributions():
        name=dist.metadata.get("Name")
        version=dist.version
        if not name or not re.fullmatch(r"[A-Za-z0-9_.-]+",name) or not re.fullmatch(r"[A-Za-z0-9.!+_-]+",version):
            raise ValueError("Unrepresentable package metadata")
        key=re.sub(r"[-_.]+","-",name).lower()
        if key in versions:
            raise ValueError("Duplicate installed distribution: "+key)
        if dist.read_text("direct_url.json"):
            raise ValueError("Direct URL/editable package cannot be reproducibly pinned: "+key)
        versions[key]=version
    for name in ("huggingface-hub","pyarrow","tokenizers"):
        if name not in versions:
            raise ValueError("Missing pipeline dependency: "+name)
    output=Path(output)
    output.mkdir(parents=True,exist_ok=False)
    lock=output/"requirements.snapshot.txt"
    with lock.open("x",encoding="utf-8",newline="\n") as f:
        for name,version in sorted(versions.items()):
            f.write(f"{name}=={version}\n")
    save(output/"environment.json",{"status":"version_snapshot_not_hash_locked","python":platform.python_version(),"platform":platform.platform(),"architecture":platform.machine(),"packages":len(versions),"requirements_sha256":digest(lock)})
    return output
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,required=True)
    print(snapshot(p.parse_args().out))
if __name__=="__main__":
    main()
