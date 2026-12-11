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

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

WORKTREE_ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(WORKTREE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKTREE_ROOT))

f01_dir = WORKTREE_ROOT / "f01_heavy_train_scripts"
sys.path.insert(0, str(f01_dir) if f01_dir.is_dir() else "/mnt/rsi-lab/work/f01_heavy_train")
import dump_f01_extended_wave15_gpu as w15
import lean_sampling as sampling
from f02_recurrent import load_f02_checkpoint


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", required=True)
    ap.add_argument("--parent-dir", required=True)
    ap.add_argument("--f02-ckpt-dir", required=True)
    ap.add_argument("--R", type=int, required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--k-samples", type=int, default=4)
    ap.add_argument("--batch-size", type=int, default=sampling.BATCH_SIZE)
    ap.add_argument("--max-new-tokens", type=int, default=224)
    ap.add_argument("--seed", type=int, default=sampling.SEED)
    args = ap.parse_args()
    if args.k_samples < 1:
        ap.error("--k-samples must be at least 1")

    out_dir = pathlib.Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    jsonl_path = out_dir / f"{args.label}_minif2f_v2s_test.jsonl"
    meta_path = jsonl_path.with_suffix(".meta.json")
    items = w15.load_minif2f_v2s_test()
    checkpoint = pathlib.Path(args.f02_ckpt_dir)
    policy = sampling.policy(args.k_samples, args.batch_size, 1024, args.max_new_tokens, args.seed)
    generation = sampling.generation_signature(args.parent_dir, items, {
        "sampling_policy": policy, **sampling.wrapper_settings(checkpoint, args.R, __file__),
    }, __file__)
    if sampling.check_cached_dump(meta_path, generation, {"minif2f_v2s_test": jsonl_path}):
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

    all_cands = sampling.generate_candidates(
        wrapper, tok, prompts, [it["id"] for it in items], policy, device, depth=args.R,
    )

    tmp = out_dir / f".{jsonl_path.name}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        for it, cs in zip(items, all_cands, strict=True):
            f.write(json.dumps({"id": it["id"], "prefix": it["prefix"], "candidates": cs}) + "\n")
    os.replace(tmp, jsonl_path)
    dump = {"n": len(items), "k": args.k_samples, "jsonl_path": str(jsonl_path), "sha256": sampling.sha256_file(jsonl_path),
            "sampling_policy": policy}
    meta = {"generation": generation, "dumps": {"minif2f_v2s_test": dump}}
    tmp_meta = meta_path.with_suffix(".json.tmp")
    tmp_meta.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    os.replace(tmp_meta, meta_path)
    print(f"[F02 MINIF2F DUMP DONE] [{args.label}] R={args.R} {len(items)}x{args.k_samples} in {time.time()-t0:.1f}s -> {jsonl_path}", flush=True)


if __name__ == "__main__":
    main()
