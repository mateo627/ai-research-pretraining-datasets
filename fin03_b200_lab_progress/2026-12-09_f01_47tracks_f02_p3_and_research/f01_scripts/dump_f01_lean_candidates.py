#!/usr/bin/env python3
"""
Decoupled B200 GPU Candidate Generator for F01-QWEN15B-LEAN4-HEAVY.

Runs the B200 at ~100% utilization with ZERO CPU Lean verification blocking:
  - Loads ONLY the Lean-4.34.1-preflighted clean manifest
    (/mnt/rsi-lab/work/f02_rec_artifacts/f02_dev_preflight_manifest.json:
     327 clean unseen non-baseline targets across 24 unseen components).
  - Verifies zero overlap with clean_oai_modules_allowlist.json.
  - For each model, generates 1 greedy (T=0) + (k-1) sampled (T=0.7, top_p=0.95, seed=2026)
    candidates per target using large BF16 batches (default bs=128 on B200).
  - Atomically writes `<out_dir>/<label>_<panel>_k<k>_candidates.jsonl` AND
    `<out_dir>/<label>_<panel>_k<k>_candidates.done.json` (with SHA-256) so an
    async CPU verifier process can immediately begin Lean 4.34.1 verification
    while the B200 moves on to the next model / benchmark!
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import pathlib
import re
import time
from typing import List

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

PREFLIGHT_MANIFEST_PATH = "/mnt/rsi-lab/work/f02_rec_artifacts/f02_dev_preflight_manifest.json"
ALLOWLIST_PATH = "/mnt/rsi-lab/work/f01_heavy_train/data/clean_oai_modules_allowlist.json"


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(1 << 20)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def build_prompt(target: dict) -> str:
    mod = target["source_module"]
    thm = target["theorem_name"]
    ty = target["target_type_str"]
    return (
        f"-- Lean 4.34.1 Theorem Proving | Module: {mod}\n"
        f"import Mathlib\n\n"
        f"theorem {thm} : {ty} := by\n"
    )


def clean_generated_proof(raw_text: str) -> str:
    if "<|endoftext|>" in raw_text:
        raw_text = raw_text.split("<|endoftext|>", 1)[0]
    lines = raw_text.splitlines()
    kept = []
    top_re = re.compile(
        r"^(?:@\[|theorem|lemma|def|abbrev|structure|class|inductive|instance|example|axiom|namespace|end\b|section|import\b|#)"
    )
    for ln in lines:
        if kept and ln and not ln[0].isspace() and top_re.match(ln):
            break
        kept.append(ln)
    body = "\n".join(kept).rstrip()
    indented = []
    for ln in body.splitlines():
        if not ln.strip():
            continue
        if ln[0].isspace():
            indented.append(ln)
        else:
            indented.append("  " + ln)
    return "\n".join(indented)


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

    if done_json.exists() and out_jsonl.exists():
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

    # Record model.safetensors SHA-256 if present
    ms_path = pathlib.Path(model_dir) / "model.safetensors"
    model_sha = sha256_file(ms_path) if ms_path.exists() else None

    all_candidates: List[List[str]] = [[] for _ in range(len(targets))]
    prompts = [build_prompt(t) for t in targets]

    # 1. Greedy candidate (T=0)
    for st in range(0, len(prompts), batch_size):
        batch_p = prompts[st : st + batch_size]
        enc = tok(batch_p, return_tensors="pt", padding=True, truncation=True, max_length=1536).to(device)
        in_len = enc["input_ids"].shape[1]
        with torch.no_grad():
            gen = model.generate(
                **enc,
                max_new_tokens=max_new_tokens,
                do_sample=False,
                pad_token_id=tok.pad_token_id,
                eos_token_id=tok.eos_token_id,
            )
        for i in range(len(batch_p)):
            txt = tok.decode(gen[i, in_len:], skip_special_tokens=False)
            all_candidates[st + i].append(clean_generated_proof(txt))

    # 2. Sampled candidates (k-1, T=0.7, top_p=0.95)
    n_samp = max(0, k_samples - 1)
    if n_samp > 0:
        torch.manual_seed(seed)
        torch.cuda.manual_seed_all(seed)
        flat_idx, flat_prompts = [], []
        for idx, p in enumerate(prompts):
            for _ in range(n_samp):
                flat_idx.append(idx)
                flat_prompts.append(p)
        for st in range(0, len(flat_prompts), batch_size):
            batch_p = flat_prompts[st : st + batch_size]
            enc = tok(batch_p, return_tensors="pt", padding=True, truncation=True, max_length=1536).to(device)
            in_len = enc["input_ids"].shape[1]
            with torch.no_grad():
                gen = model.generate(
                    **enc,
                    max_new_tokens=max_new_tokens,
                    do_sample=True,
                    temperature=0.7,
                    top_p=0.95,
                    pad_token_id=tok.pad_token_id,
                    eos_token_id=tok.eos_token_id,
                )
            for i in range(len(batch_p)):
                txt = tok.decode(gen[i, in_len:], skip_special_tokens=False)
                all_candidates[flat_idx[st + i]].append(clean_generated_proof(txt))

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
    jsonl_sha = sha256_file(out_jsonl)

    meta = {
        "schema_version": "f01-decoupled-lean-candidates-v1",
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "label": label,
        "model_dir": model_dir,
        "model_safetensors_sha256": model_sha,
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
    ap.add_argument("--batch-size", type=int, default=128)
    ap.add_argument("--max-new-tokens", type=int, default=256)
    ap.add_argument("--seed", type=int, default=2026)
    args = ap.parse_args()

    out_dir = pathlib.Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    preflight = json.loads(pathlib.Path(PREFLIGHT_MANIFEST_PATH).read_text())
    preflight_sha = sha256_file(pathlib.Path(PREFLIGHT_MANIFEST_PATH))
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
