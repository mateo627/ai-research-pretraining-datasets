#!/usr/bin/env python3
"""
Decoupled B200 GPU Candidate Generator for F01-QWEN15B-LEAN4-HEAVY.

Runs the B200 at ~100% utilization with ZERO CPU Lean verification blocking:
  - Loads ONLY the Lean-4.34.1-preflighted clean manifest
    (/mnt/rsi-lab/work/f02_rec_artifacts/f02_dev_preflight_manifest.json:
     327 clean unseen non-baseline targets across 24 unseen components).
  - Verifies zero overlap with clean_oai_modules_allowlist.json.
  - For each model, generates 1 greedy (T=0) + (k-1) sampled (T=0.7, top_p=0.95, seed=2026)
    candidates per target using large BF16 batches (default bs=64 on B200).
  - Atomically writes `<out_dir>/<label>_<panel>_k<k>_candidates.jsonl` AND
    `<out_dir>/<label>_<panel>_k<k>_candidates.done.json` (with SHA-256) so an
    async CPU verifier process can immediately begin Lean 4.34.1 verification
    while the B200 moves on to the next model / benchmark!
"""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import time
from typing import List

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

if __package__:
    from . import lean_sampling as sampling
else:
    import lean_sampling as sampling

PREFLIGHT_MANIFEST_PATH = "/mnt/rsi-lab/work/f02_rec_artifacts/f02_dev_preflight_manifest.json"
ALLOWLIST_PATH = "/mnt/rsi-lab/work/f01_heavy_train/data/clean_oai_modules_allowlist.json"


def dump_model_candidates(
    label: str,
    model_dir: str,
    targets: List[dict],
    panel: str,
    out_dir: pathlib.Path,
    k_samples: int,
    batch_size: int,
    max_new_tokens: int,
    seed: int,
    preflight_sha: str,
) -> pathlib.Path:
    t0 = time.time()
    out_jsonl = out_dir / f"{label}_{panel}_k{k_samples}_candidates.jsonl"
    done_json = out_dir / f"{label}_{panel}_k{k_samples}_candidates.done.json"

    policy = sampling.policy(k_samples, batch_size, 1536, max_new_tokens, seed)
    generation = sampling.generation_signature(
        model_dir, targets, {"sampling_policy": policy, "preflight_sha256": preflight_sha}, __file__
    )
    if sampling.check_panel_cache(done_json, out_jsonl, generation):
        print(f"[SKIP] [{label}] Already dumped -> {out_jsonl}", flush=True)
        return done_json

    print(
        f"\n=== [GPU DUMP] [{label}] ({model_dir}) | {len(targets)} targets x k={k_samples} "
        f"(bs={batch_size}, max_new={max_new_tokens}) ===",
        flush=True,
    )
    device = torch.device("cuda:0")
    tok = AutoTokenizer.from_pretrained(model_dir, use_fast=True)
    tok.padding_side = "left"
    if tok.pad_token_id is None:
        tok.pad_token_id = tok.eos_token_id

    model = AutoModelForCausalLM.from_pretrained(
        model_dir,
        dtype=torch.bfloat16,
        attn_implementation="sdpa",
    ).to(device)
    model.eval()

    all_candidates = sampling.generate_panel(model, tok, targets, policy, device)

    gen_sec = time.time() - t0
    del model
    torch.cuda.empty_cache()

    tmp_jsonl = out_dir / f".{out_jsonl.name}.tmp"
    with open(tmp_jsonl, "w", encoding="utf-8") as f:
        for i, t in enumerate(targets):
            rec = {
                "target_id": t["target_id"],
                "component_id": t["component_id"],
                "challenge_id": t["challenge_id"],
                "source_module": t["source_module"],
                "theorem_name": t["theorem_name"],
                "target_type_str": t["target_type_str"],
                "canonical_type_sha256": t["canonical_type_sha256"],
                "candidates": all_candidates[i],
            }
            f.write(json.dumps(rec) + "\n")
    os.replace(tmp_jsonl, out_jsonl)
    jsonl_sha = sampling.sha256_file(out_jsonl)

    meta = {
        "schema_version": "f01-decoupled-lean-candidates-v1",
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "label": label,
        "model_dir": model_dir,
        "model_safetensors_sha256": generation["weights"].get("model.safetensors"),
        "sampling_policy": policy,
        "generation": generation,
        "panel": panel,
        "n_targets": len(targets),
        "k_samples": k_samples,
        "batch_size": batch_size,
        "max_new_tokens": max_new_tokens,
        "seed": seed,
        "gen_sec": round(gen_sec, 2),
        "preflight_manifest_sha256": preflight_sha,
        "candidates_jsonl": str(out_jsonl),
        "candidates_jsonl_sha256": jsonl_sha,
    }
    tmp_done = out_dir / f".{done_json.name}.tmp"
    with open(tmp_done, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
    os.replace(tmp_done, done_json)

    print(
        f"  [GPU DUMP DONE] [{label}] {len(targets)*k_samples} candidates in {gen_sec:.1f}s "
        f"({len(targets)*k_samples/max(gen_sec,1e-6):.1f} cand/s) -> {out_jsonl.name}",
        flush=True,
    )
    return done_json


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", required=True, help="label=path pairs")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--panel", choices=["selected96", "all327"], default="all327")
    ap.add_argument("--k-samples", type=int, default=16)
    ap.add_argument("--batch-size", type=int, default=sampling.BATCH_SIZE)
    ap.add_argument("--max-new-tokens", type=int, default=256)
    ap.add_argument("--seed", type=int, default=sampling.SEED)
    args = ap.parse_args()

    out_dir = pathlib.Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    preflight = json.loads(pathlib.Path(PREFLIGHT_MANIFEST_PATH).read_text())
    preflight_sha = sampling.sha256_file(pathlib.Path(PREFLIGHT_MANIFEST_PATH))
    allow = set(json.loads(pathlib.Path(ALLOWLIST_PATH).read_text())["clean_oai_modules"])

    clean_targets = preflight["clean_targets"]
    if args.panel == "selected96":
        by_id = {t["target_id"]: t for t in clean_targets}
        selected = [by_id[tid] for tid in preflight["selected_96_target_ids"]]
    else:
        selected = clean_targets

    for t in selected:
        assert t["source_module"] not in allow, f"CONTAMINATION: {t['source_module']} in training!"

    t_all = time.time()
    print(
        f"=== DECOUPLED B200 LEAN CANDIDATE DUMPER ({args.panel}: {len(selected)} targets x k={args.k_samples}) ===",
        flush=True,
    )
    for spec in args.models:
        label, mdir = spec.split("=", 1)
        dump_model_candidates(
            label=label,
            model_dir=mdir,
            targets=selected,
            panel=args.panel,
            out_dir=out_dir,
            k_samples=args.k_samples,
            batch_size=args.batch_size,
            max_new_tokens=args.max_new_tokens,
            seed=args.seed,
            preflight_sha=preflight_sha,
        )
    print(f"\n=== ALL {len(args.models)} GPU DUMPS COMPLETE in {time.time()-t_all:.1f}s ===", flush=True)


if __name__ == "__main__":
    main()
