#!/usr/bin/env python3
"""
Fast Decoupled B200 GPU Dumper for F02-REC ("Loop Qwen") on miniF2F-v2s (244 x k=4).
Uses the exact same prompt & cleaning format as `dump_f01_extended_wave15_gpu.py` so it
can be verified identically by Lean 4.34.1 double-fresh + 3-axiom allowlist.
"""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import sys
import time
from typing import List

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

WORKTREE_ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(WORKTREE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKTREE_ROOT))

sys.path.insert(0, "/mnt/rsi-lab/work/f01_heavy_train")
import dump_f01_extended_wave15_gpu as w15
from f02_recurrent import load_f02_checkpoint


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", required=True)
    ap.add_argument("--parent-dir", required=True)
    ap.add_argument("--f02-ckpt-dir", required=True)
    ap.add_argument("--R", type=int, required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--k-samples", type=int, default=4)
    ap.add_argument("--batch-size", type=int, default=128)
    ap.add_argument("--max-new-tokens", type=int, default=224)
    ap.add_argument("--seed", type=int, default=2026)
    args = ap.parse_args()

    out_dir = pathlib.Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    jsonl_path = out_dir / f"{args.label}_minif2f_v2s_test.jsonl"
    if jsonl_path.exists():
        print(f"[SKIP] {jsonl_path} already exists", flush=True)
        return

    items = w15.load_minif2f_v2s_test()
    prompts = [it["prompt"] for it in items]
    t0 = time.time()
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

    all_cands: List[List[str]] = [[] for _ in range(len(items))]

    # 1. Greedy
    for st in range(0, len(prompts), args.batch_size):
        bp = prompts[st : st + args.batch_size]
        enc = tok(bp, return_tensors="pt", padding=True, truncation=True, max_length=1024).to(device)
        in_len = enc["input_ids"].shape[1]
        with torch.no_grad():
            res = wrapper.generate_f02(
                enc["input_ids"], attention_mask=enc["attention_mask"], R=args.R,
                max_new_tokens=args.max_new_tokens, do_sample=False,
                eos_token_id=tok.eos_token_id, pad_token_id=tok.pad_token_id, use_cache=True,
            )
            gen = res["sequences"]
        for i in range(len(bp)):
            all_cands[st + i].append(w15.clean_lean_proof(tok.decode(gen[i, in_len:], skip_special_tokens=False)))

    # 2. Sampled (k-1)
    n_samp = max(0, args.k_samples - 1)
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
                    enc["input_ids"], attention_mask=enc["attention_mask"], R=args.R,
                    max_new_tokens=args.max_new_tokens, do_sample=True, temperature=0.7, top_p=0.95,
                    eos_token_id=tok.eos_token_id, pad_token_id=tok.pad_token_id,
                    seed=args.seed + b_idx, use_cache=True,
                )
                gen = res["sequences"]
            for i in range(len(bp)):
                all_cands[flat_idx[st + i]].append(w15.clean_lean_proof(tok.decode(gen[i, in_len:], skip_special_tokens=False)))

    tmp = out_dir / f".{jsonl_path.name}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        for it, cs in zip(items, all_cands):
            f.write(json.dumps({"id": it["id"], "prefix": it["prefix"], "candidates": cs}) + "\n")
    os.replace(tmp, jsonl_path)
    print(f"[F02 MINIF2F DUMP DONE] [{args.label}] R={args.R} {len(items)}x{args.k_samples} in {time.time()-t0:.1f}s -> {jsonl_path}", flush=True)


if __name__ == "__main__":
    main()
