"""Reconstruct archived first-success prefixes, without assuming equal runtime."""
from pathlib import Path
from math import comb
import argparse
import json
import csv

SCORE = "checkpoints_metadata/external_eval_loop_ei3_minif2f/loop_ei3_minif2f_scorecard.json"
TRAIN = ("f02_rec_summaries/loop_ei3_r32/loop_ei3_infiloop_channel_stars_r32_1000s/"
         "p3_training_summary.json")


def exact(a, b):
    x, y = len(a-b), len(b-a)
    return min(1., 2*sum(comb(x+y, j) for j in range(min(x,y)+1))/2**(x+y))


def main(repo, out):
    scores = json.loads((repo/SCORE).read_bytes())
    train = json.loads((repo/TRAIN).read_bytes())
    solved = {}
    for r in (2,4):
        data = scores[f"Loop_EI3_R{r}"]
        rows = data["solved_records"]
        idx = {x["id"]: x["winner"]["idx"] for x in rows}
        if (len(idx) != len(rows) or len(rows) != data["observed_mixed_hit"]
                or set(idx) != set(data["solved_ids"]) or data["n"] != 244
                or any(i not in range(4) for i in idx.values())):
            raise ValueError("Unexpected scorecard")
        for k in range(5):
            solved[r,k] = {target for target, i in idx.items() if i < k}
        if len(solved[r,1]) != data["greedy_hit_at_1"]:
            raise ValueError("First winner must represent the greedy candidate")
    out.mkdir(parents=True, exist_ok=False)
    with (out/"prefixes.csv").open("w",newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["depth2_prefix","depth4_prefix","equal_length_layer_proxy","solves",
                    "r2_only","r4_only","both","paired_p_for_pure_prefixes"])
        for a in range(5):
            for b in range(5):
                x, y = solved[2,a], solved[4,b]
                w.writerow([a,b,32*a+40*b,len(x|y),len(x-y),len(y-x),len(x&y),
                            exact(x,y) if a and b else ""])
    meta = dict(statement_count=244, after_nll=train["val_after"],
                training_layer_tokens=train["total_layer_token_units"],
                training_tokens=train["total_tokens"], step_counts=train["step_depths_counts"],
                trainable=train["trainable_params"],
                warning="Archived first winners only. Equal-length proxy excludes actual tokens, batching, timing and Lean cost.")
    (out/"summary.json").write_text(json.dumps(meta,indent=2)+"\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("repository", type=Path)
    p.add_argument("out", type=Path)
    args=p.parse_args()
    main(args.repository,args.out)
