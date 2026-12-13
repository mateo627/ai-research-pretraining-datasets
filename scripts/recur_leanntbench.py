"""Check the answer-free LeanNTBench roster and compare two complete verification exports."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

# MechMath/LeanNTBench, paper-v1.0, metadata/problems.jsonl, unmodified LF bytes.
REVISION = "f71bae912c22d1f1f5c0601b9daad8d8dba4daee"
METADATA_SHA = "fb42f8bb8cd3ad8cb4fefed471245064e3a8f8867ae4379706baef6b5e155554"


def index(data):
    rows = {}
    for line in data.splitlines():
        row = json.loads(line)
        key = row["id"]
        if not isinstance(key, str) or not key or key in rows:
            raise ValueError(f"Invalid or duplicate problem ID {key!r}")
        rows[key] = row
    return rows


def load_roster(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != METADATA_SHA:
        raise ValueError("Use unmodified metadata/problems.jsonl from paper-v1.0")
    roster = index(raw)
    if len(roster) != 474 or sum(len(r["targets"]) for r in roster.values()) != 707:
        raise ValueError("Incomplete LeanNTBench release")
    return roster


def solved(roster, results):
    """Consume one verifier verdict per problem, including explicit misses."""
    if roster.keys() != results.keys():
        raise ValueError("Missing or extra IDs in the verification export")
    wins = set()
    for key, meta in roster.items():
        verified = results[key]["verified_targets"]
        required = set(meta["targets"])
        if (not isinstance(verified, list) or not all(isinstance(x, str) for x in verified)
                or len(set(verified)) != len(verified) or not set(verified) <= required):
            raise ValueError(f"Invalid verified target list for {key}")
        if set(verified) == required:
            wins.add(key)
    return wins


def summarize(roster, pair=None):
    groups = {"all": set(roster)}
    for key, meta in roster.items():
        groups.setdefault(meta["difficulty"], set()).add(key)
    report = {}
    for label, keys in groups.items():
        row = {"problems": len(keys), "obligations": sum(len(roster[k]["targets"]) for k in keys)}
        if pair is not None:
            before, after = (keys & wins for wins in pair)
            row.update(before=len(before), after=len(after), gained=sorted(after - before),
                       lost=sorted(before - after), retained=len(before & after))
        report[label] = row
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("metadata", type=Path)
    parser.add_argument("--compare", nargs=2, type=Path, metavar=("BEFORE", "AFTER"))
    args = parser.parse_args()
    roster = load_roster(args.metadata)
    pair = [solved(roster, index(p.read_bytes())) for p in args.compare] if args.compare else None
    print(json.dumps({"revision": REVISION, "coverage": summarize(roster, pair)}, indent=2))


if __name__ == "__main__":
    main()
