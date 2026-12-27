#!/usr/bin/env python3
"""Check the nine published miniF2F-v2s runs offline, using only the standard library."""

import argparse
import json
from html.parser import HTMLParser
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
REPORT = Path("f02_rec_artifacts_reports/results.html")
SOURCE = "fb738dbf563dfcae39d462d2e0812717d3a11dc7"
URL = "https://github.com/mateo627/ai-research-pretraining-datasets/blob/" + SOURCE + "/"
N = 244
BASE = "checkpoints_metadata/external_eval_"
F01 = "f01_wave15_extended_scorecard.json"
F02 = BASE + "loop_ei3_minif2f/loop_ei3_minif2f_scorecard.json"
AXIOMS = {"Classical.choice", "Quot.sound", "propext"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


class Report(HTMLParser):
    """Read the displayed table and the independent data used for interactive comparisons."""

    def __init__(self):
        super().__init__()
        self.rows = []
        self.links = []
        self.payloads = []
        self.in_data = self.in_body = self.in_cell = False

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        if tag == "script" and attr.get("id") == "data":
            require(attr.get("type") == "application/json", "Unexpected data type")
            self.in_data = True
            self.payloads.append("")
        elif tag == "tbody":
            self.in_body = True
        elif self.in_body and tag == "tr":
            self.rows.append([])
        elif self.in_body and tag in ("th", "td"):
            self.in_cell = True
            self.rows[-1].append("")
        elif self.in_cell and tag == "a":
            self.links.append(attr["href"])

    def handle_data(self, data):
        if self.in_data:
            self.payloads[-1] += data
        if self.in_cell:
            self.rows[-1][-1] += data

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_data = False
        elif tag == "tbody":
            self.in_body = False
        elif tag in ("th", "td"):
            self.in_cell = False


def inputs(root):
    """Five original JSON files contain the nine evaluation records."""
    def read(path):
        return json.loads((root / path).read_bytes())

    path = BASE + "w15/" + F01
    models = read(path)["models"]
    for key, title, name in (
        ("base", "Qwen2.5-1.5B", "Base"),
        ("cpt", "F01 · Pretraining", "F01_CPT_6h"),
        ("sft", "F01 · Fine-tuning", "F01_SFT_5p5h"),
        ("ctrl", "F01 · Replay control", "F01_SFT_CTRL"),
    ):
        yield key, title, path, models[name]["minif2f_v2s_test"]
    for i in (1, 2, 3):
        path = BASE + f"w15_ei{i}_mega/" + F01
        model = read(path)["models"][f"F01_EI{i}_MEGA"]
        yield f"ei{i}", f"F01 · Iteration {i}", path, model["minif2f_v2s_test"]
    loops = read(F02)
    for depth in (2, 4):
        yield f"r{depth}", f"F02 · {depth} loops", F02, loops[f"Loop_EI3_R{depth}"]


def winners(key, record):
    require(record["n"] == N, f"{key} denominator")
    wins = {}
    for row in record["solved_records"]:
        task = row["id"]
        label = f"{key} / {task}"
        require(task and task not in wins, f"{label} duplicate or missing ID")
        first, sampled = row["greedy_solved"], row["sampled_solved"]
        require(type(first) is bool and type(sampled) is bool, f"{label} hit flags")
        require(row["solved"] and (first or sampled), f"{label} unsolved winner")
        winner = row["winner"]
        idx = winner["idx"]
        require(type(idx) is int and 0 <= idx <= 3 and (idx == 0) == first, f"{label} attempt")
        require(winner["mode"] == ("greedy" if first else "sampled"), f"{label} mode")
        require(winner["proof_body"].strip(), f"{label} missing proof")
        require(set(winner["axioms"]) <= AXIOMS, f"{label} unexpected recorded axiom")
        wins[task] = dict(g=first, sample=sampled, index=idx,
                          axioms=winner["axioms"], proof=winner["proof_body"])
    require(sorted(wins) == sorted(record["solved_ids"]), f"{key} solved IDs")
    require(len(wins) == record["observed_mixed_hit"] <= N, f"{key} mixed total")
    require(sum(v["g"] for v in wins.values()) == record["greedy_hit_at_1"], f"{key} first total")
    require(sum(v["sample"] for v in wins.values()) == record["sampled_hit"], f"{key} sampled total")
    require(round(100 * len(wins) / N, 2) == record["observed_mixed_pct"], f"{key} percentage")
    return wins


def check(root=ROOT, report=None):
    source = (report or root / REPORT).read_text(encoding="utf-8")
    page = Report()
    page.feed(source)
    page.close()
    require(len(page.payloads) == 1, "Expected exactly one comparison payload")
    payload = json.loads(page.payloads[0])
    runs, rows, links, totals = {}, [], [], []
    seen = set()
    for key, title, path, record in inputs(root):
        wins = winners(key, record)
        first = sum(v["g"] for v in wins.values())
        total = len(wins)
        seen.update(wins)
        links.append(URL + path)
        rows.append([title, str(first), str(total), f"{100 * total / N:.2f}%"])
        runs[key] = dict(key=key, title=title, source=URL + path, wins=wins,
                         family="F02" if key in ("r2", "r4") else "F01")
        require(payload["runs"].get(key) == runs[key], f"{key} proof viewer differs from scorecard")
        totals.append(dict(run=key, first=first, up_to_four=total))
    require(len(rows) == 9 and len(set(links)) == 5, "Missing scorecards")
    require(page.rows == rows, "Displayed table differs from scorecards")
    require(page.links == links, "Displayed source links differ from pinned scorecards")
    require(payload == dict(n=N, ids=sorted(seen), runs=runs), "Unexpected comparison data")
    by_id = {k: set(v["wins"]) for k, v in runs.items()}
    two, four = by_id["r2"], by_id["r4"]
    union = len(two | four | by_id["ei3"])
    meta = json.loads((root / F02).read_bytes())["union_summary"]
    require(union == meta["union_R1_R2_R4"], "F02 union total")
    return dict(problems=N, runs=totals, winning_records=sum(len(v) for v in by_id.values()),
                distinct_solved=len(seen), across_depths=union,
                lost_at_four=len(two - four), gained_at_four=len(four - two))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, help="Local HTML copy to check instead of the bundled one")
    parser.add_argument("--json", action="store_true", help="Print machine-readable totals")
    args = parser.parse_args()
    try:
        result = check(report=args.report)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError) as exc:
        print(f"Comparison failed: {exc}", file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print("Run      First try   Up to four")
        for row in result["runs"]:
            print(f"{row['run']:<9}{row['first']:>9}{row['up_to_four']:>13}")
        print(f"All nine runs match the report. Each covers {result['problems']} problems.")
        print(f"{result['winning_records']} winning records cover {result['distinct_solved']} distinct problems.")
        print("This checks recorded results only. It does not execute Lean or run inference.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
