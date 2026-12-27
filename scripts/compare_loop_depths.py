#!/usr/bin/env python3
"""Explain what changed between two and four loops on the same 244 problems."""

import argparse
import hashlib
import json
from pathlib import Path
import sys

if __package__:
    from . import check_lean_results as audit
else:
    import check_lean_results as audit


ROOT = Path(__file__).resolve().parents[1]
DIGEST = "6549af8312636882963b214564a1527c10f24e2286957d00f873c608dc773233"
LINK = "https://mateocaff.com/notes/results.html#from=r2&to=r4&mode=mixed&scope=any&id="


def compare(root=ROOT):
    """Read only the pinned two-depth scorecard. Only use IDs recorded by at least one run."""
    raw = (root / audit.F02).read_bytes()
    audit.require(hashlib.sha256(raw).hexdigest() == DIGEST, "Different scorecard revision")
    source = json.loads(raw)
    wins = {
        f"r{n}": audit.winners(f"r{n}", source[f"Loop_EI3_R{n}"])
        for n in (2, 4)
    }
    ids = set(wins["r2"]) | set(wins["r4"])
    a, b = set(wins["r2"]), set(wins["r4"])
    audit.require(len(ids) <= audit.N, "More distinct IDs than test problems")
    summary = {}
    for key, rows in wins.items():
        first = sum(row["g"] for row in rows.values())
        summary[key] = dict(first=first, added_by_samples=len(rows) - first, total=len(rows))

    # Each problem contributes once, even if multiple attempts succeeded.
    def outcome(key, task):
        record = wins[key].get(task)
        if record is None:
            return "miss"
        return "first" if record["g"] else "sample_only"

    states = ("first", "sample_only", "miss")
    matrix = {row: {col: 0 for col in states} for row in states}
    for task in ids:
        matrix[outcome("r2", task)][outcome("r4", task)] += 1
    # The scorecard does not name the problems missed by both runs.
    matrix["miss"]["miss"] = audit.N - len(ids)
    return dict(
        source=audit.URL + audit.F02, sha256=DIGEST, problems=audit.N, runs=summary,
        lost=sorted(a - b), gained=sorted(b - a), shared=len(a & b),
        neither=audit.N - len(ids), transitions=matrix,
    ), wins


def example(task, wins):
    audit.require(any(task in run for run in wins.values()), f"No recorded winner for {task}")
    return dict(id=task, viewer=LINK + task, r2=wins["r2"].get(task), r4=wins["r4"].get(task))


def describe(report):
    for n, run in zip((2, 4), ("r2", "r4")):
        s = report["runs"][run]
        print(f"{n} loops: {s['first']} first + {s['added_by_samples']} extra = "
              f"{s['total']}/{report['problems']}")
    for key in ("lost", "gained"):
        print(f"{key.title()} at four loops ({len(report[key])}): " + ", ".join(report[key]))
    print(f"Both: {report['shared']}    Neither: {report['neither']}")
    if "example" in report:
        item = report["example"]
        print(item["id"])
        for n in (2, 4):
            row = item[f"r{n}"]
            if row is None:
                print(f"{n} loops: no recorded win. Rejected attempts are unavailable.")
                continue
            label = "first attempt" if row["g"] else f"sample {row['index']}"
            print(f"{n} loops: {label}")
            print(row["proof"])
            print("Recorded axioms: " + (", ".join(row["axioms"]) or "none"))
        print(item["viewer"])
    print("Recorded results only. This command does not run a model or Lean.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--example", metavar="ID", help="Compare the saved tactics for one problem")
    parser.add_argument("--json", action="store_true", help="Include the transition counts as JSON")
    args = parser.parse_args()
    try:
        report, wins = compare()
        if args.example is not None:
            report["example"] = example(args.example, wins)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"Comparison failed: {exc}", file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8")
        describe(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
