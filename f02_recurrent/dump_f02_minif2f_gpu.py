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

f01_dir = WORKTREE_ROOT / "f01_heavy_train_scripts"
sys.path.insert(0, str(f01_dir) if f01_dir.is_dir() else "/mnt/rsi-lab/work/f01_heavy_train")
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
    if args.k_samples < 1:
        ap.error("--k-samples must be at least 1")

    out_dir = pathlib.Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    jsonl_path = out_dir / f"{args.label}_minif2f_v2s_test.jsonl"
    meta_path = jsonl_path.with_suffix(".meta.json")
    items = w15.load_minif2f_v2s_test()
    checkpoint = pathlib.Path(args.f02_ckpt_dir)
    generation = w15.generation_signature(args.parent_dir, items, {
        "R": args.R, "seed": args.seed, "k": args.k_samples, "batch_size": args.batch_size,
        "max_new_tokens": args.max_new_tokens,
        "generator_sha256": w15.sha256_file(pathlib.Path(__file__)),
        "architecture_sha256": w15.sha256_file(pathlib.Path(__file__).with_name("architecture.py")),
        "wrapper_meta_sha256": w15.sha256_file(checkpoint / "f02_wrapper_meta.json"),
        "wrapper_state_sha256": w15.sha256_file(checkpoint / "f02_wrapper_state.pt"),
    })
    if w15.check_cached_dump(meta_path, generation, {"minif2f_v2s_test": jsonl_path}):
        print(f"[SKIP] Verified existing dump {jsonl_path}", flush=True)
        return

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
        for it, cs in zip(items, all_cands, strict=True):
            f.write(json.dumps({"id": it["id"], "prefix": it["prefix"], "candidates": cs}) + "\n")
    os.replace(tmp, jsonl_path)
    dump = {"n": len(items), "k": args.k_samples, "jsonl_path": str(jsonl_path), "sha256": w15.sha256_file(jsonl_path)}
    meta = {"generation": generation, "dumps": {"minif2f_v2s_test": dump}}
    tmp_meta = meta_path.with_suffix(".json.tmp")
    tmp_meta.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    os.replace(tmp_meta, meta_path)
    print(f"[F02 MINIF2F DUMP DONE] [{args.label}] R={args.R} {len(items)}x{args.k_samples} in {time.time()-t0:.1f}s -> {jsonl_path}", flush=True)


if __name__ == "__main__":
    main()
