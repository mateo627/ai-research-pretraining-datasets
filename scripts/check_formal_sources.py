#!/usr/bin/env python3
"""Verify the formal-source inventory. Network access is opt-in and read-only."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
PRIMARY = {"openai/math", "anthropics/formal-math", "anthropics/fermats-last-theorem",
           "google-deepmind/formal-papers", "google-deepmind/formal-conjectures"}


def read(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def validate():
    records = read("configs/formal_sources.json")["repositories"]
    roots = {r["source"]: r for r in read("UPSTREAM_REPOSITORIES.json")["repositories"]}
    catalog = read("DATASET_REGISTRY.json")["datasets"]
    pins = {r["source"]: r["revision"] for r in records}
    if len(pins) != len(records) or not PRIMARY.issubset(pins):
        raise ValueError("Duplicate or missing upstream")
    for item in records:
        name = item["source"]
        if name not in PRIMARY and not re.fullmatch(r"google-deepmind/formal-papers-(?:pre)?[0-9]{4}s?", name):
            raise ValueError(f"Unexpected repository {name}")
        if name in PRIMARY:
            entry = roots[name]
            if entry["revision"] != pins[name] or entry["url"] != "https://github.com/" + name:
                raise ValueError(f"Registry drift for {name}")
        for field, size in (("revision", 40), ("tree", 40), ("refs_sha256", 64)):
            if not re.fullmatch("[0-9a-f]{" + str(size) + "}", item[field]):
                raise ValueError(f"Invalid {field} for {name}")
        if item["branches"] < 1 or item["tags"] < 0 or item["reachable_commits"] < 1:
            raise ValueError(f"Invalid reference counts for {name}")
    source = "google-deepmind/formal-papers"
    main, = (r for r in catalog if r["source"] == source)
    if main["revision"] != pins[source]:
        raise ValueError("Formal Papers dataset revision differs from its upstream")
    return records


def advertised(text):
    """Decode public refs without double counting annotated tags."""
    refs = {}
    branch = None
    for line in text.splitlines():
        oid, ref = line.split("\t")
        if oid.startswith("ref: ") and ref == "HEAD":
            branch = oid.removeprefix("ref: refs/heads/")
        elif not ref.endswith("^{}"):
            if ref in refs or not re.fullmatch(r"[a-f0-9]{40}", oid):
                raise ValueError("Duplicate ref or invalid object ID")
            refs[ref] = oid
    if not branch or "HEAD" not in refs or refs.get("refs/heads/" + branch) != refs["HEAD"]:
        raise ValueError("HEAD does not match its advertised branch")
    payload = "".join(f"{name} {refs[name]}\n" for name in sorted(refs))
    return dict(revision=refs["HEAD"], branch=branch,
                branches=sum(k.startswith("refs/heads/") for k in refs),
                tags=sum(k.startswith("refs/tags/") for k in refs),
                refs_sha256=hashlib.sha256(payload.encode()).hexdigest())


def compare(record):
    name = record["source"]
    try:
        output = subprocess.check_output(
            ["git", "ls-remote", "--symref", "https://github.com/" + name + ".git",
             "HEAD", "refs/heads/*", "refs/tags/*"],
            env=dict(os.environ, GIT_TERMINAL_PROMPT="0"), timeout=120, encoding="utf-8",
            stderr=subprocess.PIPE)
        current = advertised(output)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        return {"source": name, "status": "unavailable", "reason": type(exc).__name__}
    changes = {k: dict(pinned=record[k], current=v) for k, v in current.items() if v != record[k]}
    return {"source": name, "status": "changed" if changes else "current", "changes": changes}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Query public GitHub refs without fetching code")
    args = parser.parse_args()
    sources = validate()
    print(f"Checked {len(sources)} pinned repositories offline.")
    if args.live:
        with ThreadPoolExecutor(max_workers=4) as pool:
            results = list(pool.map(compare, sources))
        differences = [r for r in results if r["status"] != "current"]
        print(json.dumps({"current": len(sources) - len(differences), "exceptions": differences}, indent=2))
        if differences:
            raise SystemExit(1)


if __name__ == "__main__":
    main()
