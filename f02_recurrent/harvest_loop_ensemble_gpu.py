#!/usr/bin/env python3
"""
Loop-in-the-Loop RSI Harvester (B200 GPU):
Generates a multi-depth on-policy candidate pool (e.g., R=1 + R=2 + R=4) from an F02-REC
Loop Transformer mounted on an F01 parent checkpoint, writing atomic `mega_candidates.jsonl`
directly compatible with `harvest_f01_ei1_mega_ensemble.py --mode verify-and-pack`.

Also stores `candidate_depths` alongside `candidates` so we can measure the exact fraction
of Lean-verified proofs discovered by recurrent deeper thinking (R=2 / R=4) vs R=1!
"""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import sys
import time
from typing import List, Tuple

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

WORKTREE_ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(WORKTREE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKTREE_ROOT))

sys.path.insert(0, "/mnt/rsi-lab/work/f01_heavy_train")
import run_f01_ei1_harvest_v2 as ei
from f02_recurrent import load_f02_checkpoint


def build_prompt(t: dict) -> str:
    opens = ("\n".join(t["open_lines"]) + "\n") if t.get("open_lines") else ""
    return (
        f"-- Lean 4.34.1 Theorem Proving | Module: {t['source_module']}\n"
        f"import Mathlib\n{opens}\n"
        f"{t['header']}\n"
    )


def parse_depth_spec(spec: str) -> List[Tuple[int, int]]:
    # e.g. "1:6,2:6,4:4" -> [(1, 6), (2, 6), (4, 4)]
    out: List[Tuple[int, int]] = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        r_s, k_s = part.split(":", 1)
        r_i, k_i = int(r_s.strip()), int(k_s.strip())
        assert r_i >= 1 and k_i >= 1
        out.append((r_i, k_i))
    assert out, "Empty --depth-spec"
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache-json", required=True)
    ap.add_argument("--parent-dir", required=True)
    ap.add_argument("--f02-ckpt-dir", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--depth-spec", default="1:6,2:6,4:4", help="Comma-separated R:k pairs (default: 1:6,2:6,4:4 = 16/target)")
    ap.add_argument("--batch-size", type=int, default=64)
    ap.add_argument("--max-new-tokens", type=int, default=224)
    ap.add_argument("--seed", type=int, default=2028)
    ap.add_argument("--max-targets", type=int, default=0)
    args = ap.parse_args()

    t0 = time.time()
    depth_plan = parse_depth_spec(args.depth_spec)
    cache = json.loads(pathlib.Path(args.cache_json).read_text())
    targets = cache["targets"][: args.max_targets] if args.max_targets > 0 else cache["targets"]
    print(
        f"[LOOP-RSI GEN] Loaded {len(targets)} targets from {args.cache_json} | depth_plan={depth_plan} | f02={args.f02_ckpt_dir}",
        flush=True,
    )

    device = torch.device("cuda:0")
    tok = AutoTokenizer.from_pretrained(args.parent_dir, use_fast=True)
    tok.padding_side = "left"
    if tok.pad_token_id is None:
        tok.pad_token_id = tok.eos_token_id

    base = AutoModelForCausalLM.from_pretrained(args.parent_dir, dtype=torch.bfloat16, attn_implementation="sdpa").to(device)
    for p in base.parameters():
        p.requires_grad_(False)
    base.eval()
    ckpt_meta = json.loads((pathlib.Path(args.f02_ckpt_dir) / "f02_wrapper_meta.json").read_text())
    wrapper = load_f02_checkpoint(base, args.f02_ckpt_dir, expected_parent_sha256=ckpt_meta["parent_fingerprint_sha256"]).to(device)
    wrapper.eval()

    prompts = [build_prompt(t) for t in targets]
    all_cands: List[List[str]] = [[] for _ in range(len(targets))]
    all_depths: List[List[int]] = [[] for _ in range(len(targets))]

    for d_idx, (R, k_r) in enumerate(depth_plan):
        td0 = time.time()
        print(f"[LOOP-RSI GEN] Depth R={R}: generating k={k_r} (1 greedy + {k_r-1} sampled) across {len(targets)} targets...", flush=True)
        # 1 greedy
        for st in range(0, len(prompts), args.batch_size):
            bp = prompts[st : st + args.batch_size]
            enc = tok(bp, return_tensors="pt", padding=True, truncation=True, max_length=1024).to(device)
            in_len = enc["input_ids"].shape[1]
            with torch.no_grad():
                res = wrapper.generate_f02(
                    enc["input_ids"],
                    attention_mask=enc["attention_mask"],
                    R=R,
                    max_new_tokens=args.max_new_tokens,
                    do_sample=False,
                    eos_token_id=tok.eos_token_id,
                    pad_token_id=tok.pad_token_id,
                    use_cache=True,
                )
                gen = res["sequences"]
            for i in range(len(bp)):
                all_cands[st + i].append(ei.clean_generated_proof(tok.decode(gen[i, in_len:], skip_special_tokens=False)))
                all_depths[st + i].append(R)

        # k_r - 1 sampled
        n_samp = max(0, k_r - 1)
        if n_samp > 0:
            flat_idx, flat_p = [], []
            for idx, p in enumerate(prompts):
                for _ in range(n_samp):
                    flat_idx.append(idx)
                    flat_p.append(p)
            for b_idx, st in enumerate(range(0, len(flat_p), args.batch_size)):
                bp = flat_p[st : st + args.batch_size]
                enc = tok(bp, return_tensors="pt", padding=True, truncation=True, max_length=1024).to(device)
                in_len = enc["input_ids"].shape[1]
                with torch.no_grad():
                    res = wrapper.generate_f02(
                        enc["input_ids"],
                        attention_mask=enc["attention_mask"],
                        R=R,
                        max_new_tokens=args.max_new_tokens,
                        do_sample=True,
                        temperature=0.75,
                        top_p=0.95,
                        eos_token_id=tok.eos_token_id,
                        pad_token_id=tok.pad_token_id,
                        seed=args.seed + 1000 * d_idx + b_idx,
                        use_cache=True,
                    )
                    gen = res["sequences"]
                for i in range(len(bp)):
                    all_cands[flat_idx[st + i]].append(ei.clean_generated_proof(tok.decode(gen[i, in_len:], skip_special_tokens=False)))
                    all_depths[flat_idx[st + i]].append(R)
        print(f"[LOOP-RSI GEN] Depth R={R} finished {len(targets)*k_r} cands in {time.time()-td0:.1f}s", flush=True)

    out_dir = pathlib.Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_j = out_dir / "mega_candidates.jsonl"
    tmp_j = out_dir / ".mega_candidates.jsonl.tmp"
    with open(tmp_j, "w", encoding="utf-8") as f:
        for t, cands, depths in zip(targets, all_cands, all_depths):
            f.write(json.dumps({"target": t, "candidates": cands, "candidate_depths": depths}) + "\n")
    os.replace(tmp_j, out_j)
    print(
        f"[LOOP-RSI GEN] DONE! {len(targets)} targets x {sum(k for _, k in depth_plan)} cands = {sum(len(c) for c in all_cands)} total in {time.time()-t0:.1f}s -> {out_j}",
        flush=True,
    )


if __name__ == "__main__":
    main()
