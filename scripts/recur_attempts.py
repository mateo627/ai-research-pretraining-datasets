"""Recover cumulative miniF2F-v2s coverage from ordered Wave 1.5 winners."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PANEL_SIZE = 244
SLOTS = 4
# Separate no-model Lean run recorded in docs/RECUR_RSI_FEEDBACK.md.
FIXED = {"amc12a_2009_p2", "mathd_algebra_190", "mathd_algebra_462"}
FIXED.update(f"mathd_numbertheory_{n}" for n in (
    30, 37, 45, 64, 81, 101, 102, 132, 149, 155, 169, 188,
    202, 211, 236, 252, 269, 403, 466, 629, 640, 690, 739, 961,
))


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def archived_cards():
    root = ROOT / "checkpoints_metadata"
    filename = "f01_wave15_extended_scorecard.json"
    early = read_json(root / "external_eval_w15" / filename)["models"]
    cards = {name: early[name]["minif2f_v2s_test"]
             for name in ("Base", "F01_CPT_6h", "F01_SFT_5p5h", "F01_SFT_CTRL")}
    for i in (1, 2, 3):
        wave = read_json(root / f"external_eval_w15_ei{i}_mega" / filename)
        cards[f"EI{i}"] = wave["models"][f"F01_EI{i}_MEGA"]["minif2f_v2s_test"]
    loop = read_json(root / "external_eval_loop_ei3_minif2f" / "loop_ei3_minif2f_scorecard.json")
    for depth in (2, 4):
        cards[f"R{depth}"] = loop[f"Loop_EI3_R{depth}"]
    return cards


def first_hits(card):
    """Return zero-based first accepting slots. Misses have no record in this format."""
    if card["n"] != PANEL_SIZE or card.get("sampling_policy", {}).get("k", SLOTS) != SLOTS:
        raise ValueError("Expected a 244-target, four-candidate scorecard")
    hits = {}
    greedy = sampled = 0
    for row in card["solved_records"]:
        key, winner = row["id"], row["winner"]
        if not isinstance(key, str) or not key.strip() or key in hits:
            raise ValueError(f"Missing or duplicate theorem ID {key!r}")
        idx = winner["idx"]
        g, s = row["greedy_solved"], row["sampled_solved"]
        if (type(idx) is not int or not 0 <= idx < SLOTS or row["solved"] is not True
                or type(g) is not bool or type(s) is not bool or not (g or s)
                or g != (idx == 0) or winner["mode"] != ("greedy" if g else "sampled")):
            raise ValueError(f"Inconsistent winner for {key}")
        hits[key] = idx
        greedy += g
        sampled += s
    if (set(hits) != set(card["solved_ids"]) or len(hits) != len(card["solved_ids"])
            or len(hits) > PANEL_SIZE or len(hits) != card["observed_mixed_hit"]
            or greedy != card["greedy_hit_at_1"] or sampled != card["sampled_hit"]):
        raise ValueError("Scorecard totals or IDs disagree with winner records")
    return hits


def coverage(hits):
    return {
        "cumulative": [sum(j <= i for j in hits.values()) for i in range(SLOTS)],
        "outside_fixed": [sum(j <= i and k not in FIXED for k, j in hits.items()) for i in range(SLOTS)],
        "first_solved_ids": [sorted(k for k, j in hits.items() if j == i) for i in range(SLOTS)],
    }


def summarize(cards, *, baseline):
    """Union equal-length prefixes of two runs, never count an ID twice."""
    wins = {name: first_hits(card) for name, card in cards.items()}
    a, b = wins["R2"], wins["R4"]
    union = dict(a)
    for key, slot in b.items():
        union[key] = min(slot, union.get(key, slot))
    result = {name: coverage(hits) for name, hits in wins.items()}
    result["R2+R4"] = coverage(union)
    for name, hits in wins.items():
        result[name]["gained_vs_baseline"] = sorted(hits.keys() - wins[baseline].keys())
        result[name]["lost_vs_baseline"] = sorted(wins[baseline].keys() - hits.keys())
        result[name]["both_modes"] = sum(r["greedy_solved"] and r["sampled_solved"]
                                         for r in cards[name]["solved_records"])
    return {"n": PANEL_SIZE, "baseline": baseline, "results": result}


def historical_report():
    cards = archived_cards()
    report = summarize(cards, baseline="EI3")
    flat = {key for name, card in cards.items() if name not in ("R2", "R4")
            for key in card["solved_ids"]}
    pooled = report["results"]["R2+R4"]["first_solved_ids"]
    report["outside_seven_flat_and_fixed_by_first_slot"] = [
        sorted(set(ids) - flat - FIXED) for ids in pooled
    ]
    return report


def table(report):
    lines = ["| Run | 1 | 2 | 3 | 4 |", "| --- | ---: | ---: | ---: | ---: |"]
    for name, row in report["results"].items():
        lines.append(f"| {name} | " + " | ".join(map(str, row["cumulative"])) + " |")
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="Include ID lists and sensitivity to the fixed tactic")
    args = parser.parse_args()
    report = historical_report()
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print("Archived wins out of 244. Each column is the attempt budget per run.")
        print(table(report))
        print("R2+R4 pools two runs. Historical sampling policies differed.")
