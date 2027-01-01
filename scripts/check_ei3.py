"""Recount EI3's frozen comparisons from public per-track totals, offline."""

import csv
import hashlib
import io
import json
import math
import random
import sys
from collections import defaultdict
from pathlib import Path

from ei3_tables import render

ROOT = Path(__file__).resolve().parents[1] / "docs" / "ei3"
DIGESTS = {
    "choices": "7207ae4fee467cc94545637957eb0476c697603902fb0c92251bbd42ba50ba2e",
    "search": "b83c1dd57cd37fb2c6550eeba6f0486f99e877e86f38f9d346240d13a7bd7b68",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(name):
    data = (ROOT / f"{name}.csv").read_text(encoding="ascii")
    require(hashlib.sha256(data.encode()).hexdigest() == DIGESTS[name],
            f"{name}.csv differs from the published aggregate")
    if name == "choices":
        page = (ROOT / "index.html").read_text(encoding="utf-8")
        block = '<script type="text/plain" id="counts">\n' + data + '</script>'
        require(page.count(block) == 1, "Offline report and choices.csv differ")
    return csv.DictReader(io.StringIO(data))


def interval(pairs):
    """Paired change in percentage points, resampling entire tracks."""
    rng = random.Random(60000)
    draws = []
    for _ in range(10_000):
        change = cases = 0
        for _ in pairs:
            delta, n = pairs[rng.randrange(len(pairs))]
            change += delta
            cases += n
        draws.append(100 * change / cases)
    draws.sort()
    return [draws[249], draws[9749]]


def compare(rows, split):
    by_track = defaultdict(lambda: [0, 0])
    counts = dict.fromkeys(("kept", "gained", "lost", "missed", "changed_wrong"), 0)
    for row in rows:
        if split != "all" and row["split"] != split:
            continue
        for key in counts:
            counts[key] += int(row[key])
        track = by_track[row["track"]]
        track[0] += int(row["gained"]) - int(row["lost"])
        track[1] += sum(int(row[k]) for k in ("kept", "gained", "lost", "missed"))
    pairs = [by_track[k] for k in sorted(by_track)]
    n = sum(size for _, size in pairs)
    require(len(pairs) == 54 and n == {"confirm": 6273, "repeat": 6155, "all": 12428}[split],
            f"Incomplete panel for {split}")
    wins = sum(d > 0 for d, _ in pairs)
    losses = sum(d < 0 for d, _ in pairs)
    result = dict(counts, n=n, before=counts["kept"] + counts["lost"],
                  after=counts["kept"] + counts["gained"], net=counts["gained"] - counts["lost"],
                  better=wins, worse=losses, tied=len(pairs) - wins - losses)
    if split == "all":
        decisive = wins + losses
        tail = sum(math.comb(decisive, i) for i in range(min(wins, losses) + 1))
        result.update(ci95_pp=interval(pairs), sign_p=min(1, 2 * tail / 2**decisive))
    return result


def recount():
    contrasts = defaultdict(list)
    prior = {}
    for r in read("choices"):
        contrasts[r["control"] + "_vs_" + r["candidate"]].append(r)
        if r["control"] == "prior":
            prior[r["track"], r["split"]] = int(r["kept"]) + int(r["lost"])
    require(len(contrasts) == 6 and len(prior) == 108, "Expected six complete contrasts")
    choices = {key: {s: compare(rows, s) for s in ("all", "confirm", "repeat")}
               for key, rows in contrasts.items()}

    # The search file sums the same questions over 16 shuffled menus.
    search = defaultdict(lambda: defaultdict(int))
    for r in read("search"):
        require(int(r["prior"]) == 16 * prior[r["track"], r["split"]], "Different baseline")
        for key in ("prior", "shown", "hidden", "random", "exhaustive"):
            search[r["step"]][key] += int(r[key])
    means = {step: {key: val / 16 for key, val in scores.items()}
             for step, scores in search.items()}
    return {"choices": choices, "mean_correct_by_step": means}, render(contrasts, choices)


def main():
    if sys.argv[1:] not in ([], ["--json"], ["--write-tables"]):
        raise SystemExit("Usage: python scripts/check_ei3.py [--json | --write-tables]")
    report, tables = recount()
    path = ROOT / "TRACKS.md"
    if sys.argv[1:] == ["--write-tables"]:
        path.write_text(tables, encoding="utf-8", newline="\n")
        return
    require(path.read_text(encoding="utf-8") == tables,
            "TRACKS.md differs from published counts. Run python scripts/check_ei3.py --write-tables")
    if sys.argv[1:]:
        print(json.dumps(report, indent=2))
        return
    print("EI3 | 12,428 answers across 54 tracks | changes in correct answers")
    print(f"{'Comparison':24}  Before   After    Net   Confirm   Repeat   95% interval (pp)")
    for name, splits in report["choices"].items():
        x = splits["all"]
        lo, hi = x["ci95_pp"]
        print(f"{name:24} {x['before']:7} {x['after']:7} {x['net']:+6} "
              f"{splits['confirm']['net']:+9} {splits['repeat']['net']:+8}   [{lo:+.3f}, {hi:+.3f}]")
    print("\nMean correct after three proposals (16 orders per track)")
    for key, count in report["mean_correct_by_step"]["3"].items():
        print(f"{key:12} {count:.4f}")


if __name__ == "__main__":
    main()
