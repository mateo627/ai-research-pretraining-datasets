#!/usr/bin/env python3
"""
F01-EI1-MEGA — Decoupled Multi-Checkpoint Ensemble On-Policy Lean 4.34.1 Proof Harvester.

Two decoupled modes so the B200 GPU NEVER waits on CPU Lean verification:
  1. `--mode generate` (pure B200 GPU, bs=128):
       Reads our audit-cleared Apache-2.0/MIT verbatim cache (`ei1_mega_2500_apache_clean.json`),
       generates `k_per_model` candidates from EACH checkpoint in `--models` (e.g., `F01-SFT-CTRL` k=8
       + `F01-SFT-5.5h` k=8 => 16 diverse on-policy proofs/theorem, 40,000 total across 2,500 theorems!),
       and writes atomic `mega_candidates.jsonl`.
  2. `--mode verify-and-pack` (pure 24-CPU Lean 4.34.1):
       Verifies every unique non-empty candidate per theorem in fresh Lean 4.34.1 processes
       (pinned binary `e8baaa71...` + Basic.olean `3401cd02...`), requires double-fresh replay
       + strict `{Classical.choice, Quot.sound, propext}` axiom allowlist, selects the SHORTEST
       verified proofs (up to 2 distinct proofs per solved theorem to reward concise tactics and
       suppress over-scaffolding!), and packs `ei1_mega_train_tokens.bin` + `ei1_mega_train_mask.bin`
       (25% verified on-policy EI1-MEGA proofs + 75% original F01 research SFT replay).
       Fails closed if `verified_proofs_count == 0`.
"""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import random
import re
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from typing import Dict, List, Tuple

import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

sys.path.insert(0, "/mnt/rsi-lab/work/f01_heavy_train")
import run_f01_ei1_harvest_v2 as ei


def build_prompt(t: dict) -> str:
    opens = ("\n".join(t["open_lines"]) + "\n") if t.get("open_lines") else ""
    return (
        f"-- Lean 4.34.1 Theorem Proving | Module: {t['source_module']}\n"
        f"import Mathlib\n{opens}\n"
        f"{t['header']}\n"
    )


def verify_one_target_shortest(args: Tuple[dict, List[str], int]) -> Tuple[dict, List[Tuple[str, List[str]]]]:
    item, candidates, timeout_sec = args
    # Deduplicate and sort SHORTEST non-empty first so concise verified proofs win immediately!
    uniq: List[str] = []
    seen = set()
    for c in candidates:
        s = c.strip()
        if not s or s in seen:
            continue
        seen.add(s)
        uniq.append(c)
    uniq.sort(key=lambda x: len(x))

    verified: List[Tuple[str, List[str]]] = []
    for body in uniq:
        ok1, ax1 = ei._verify_single_fresh(item, body, timeout_sec)
        if ok1:
            ok2, ax2 = ei._verify_single_fresh(item, body, timeout_sec)
            if ok2 and ax1 == ax2:
                verified.append((body, ax1))
                if len(verified) >= 2:
                    break
    return item, verified


def run_generate(args: argparse.Namespace) -> None:
    t0 = time.time()
    cache = json.loads(pathlib.Path(args.cache_json).read_text())
    targets = cache["targets"][: args.max_targets] if args.max_targets > 0 else cache["targets"]
    print(f"[EI1-MEGA GEN] Loaded {len(targets)} audit-cleared targets from {args.cache_json} (counts={cache.get('counts_by_source')})", flush=True)

    prompts = [build_prompt(t) for t in targets]
    all_cands: List[List[str]] = [[] for _ in range(len(targets))]
    device = torch.device("cuda:0")

    for m_idx, spec in enumerate(args.models):
        label, mdir = spec.split("=", 1)
        tm0 = time.time()
        print(f"[EI1-MEGA GEN] Model {m_idx+1}/{len(args.models)}: {label} ({mdir}) | k={args.k_per_model} (1g + {args.k_per_model-1}s)", flush=True)
        tok = AutoTokenizer.from_pretrained(mdir, use_fast=True)
        tok.padding_side = "left"
        if tok.pad_token_id is None:
            tok.pad_token_id = tok.eos_token_id
        model = AutoModelForCausalLM.from_pretrained(mdir, dtype=torch.bfloat16, attn_implementation="sdpa").to(device)
        model.eval()

        # 1 greedy
        for st in range(0, len(prompts), args.batch_size):
            bp = prompts[st : st + args.batch_size]
            enc = tok(bp, return_tensors="pt", padding=True, truncation=True, max_length=1024).to(device)
            in_len = enc["input_ids"].shape[1]
            with torch.no_grad():
                gen = model.generate(
                    **enc, max_new_tokens=args.max_new_tokens, do_sample=False,
                    pad_token_id=tok.pad_token_id, eos_token_id=tok.eos_token_id,
                )
            for i in range(len(bp)):
                all_cands[st + i].append(ei.clean_generated_proof(tok.decode(gen[i, in_len:], skip_special_tokens=False)))

        # k_per_model - 1 sampled
        n_samp = max(0, args.k_per_model - 1)
        if n_samp > 0:
            torch.manual_seed(args.seed + 100 * m_idx)
            torch.cuda.manual_seed_all(args.seed + 100 * m_idx)
            flat_idx, flat_p = [], []
            for idx, p in enumerate(prompts):
                for _ in range(n_samp):
                    flat_idx.append(idx)
                    flat_p.append(p)
            for st in range(0, len(flat_p), args.batch_size):
                bp = flat_p[st : st + args.batch_size]
                enc = tok(bp, return_tensors="pt", padding=True, truncation=True, max_length=1024).to(device)
                in_len = enc["input_ids"].shape[1]
                with torch.no_grad():
                    gen = model.generate(
                        **enc, max_new_tokens=args.max_new_tokens, do_sample=True,
                        temperature=0.75, top_p=0.95,
                        pad_token_id=tok.pad_token_id, eos_token_id=tok.eos_token_id,
                    )
                for i in range(len(bp)):
                    all_cands[flat_idx[st + i]].append(ei.clean_generated_proof(tok.decode(gen[i, in_len:], skip_special_tokens=False)))
        print(f"[EI1-MEGA GEN] [{label}] finished {len(targets)*args.k_per_model} cands in {time.time()-tm0:.1f}s", flush=True)
        del model
        torch.cuda.empty_cache()

    out_dir = pathlib.Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_j = out_dir / "mega_candidates.jsonl"
    tmp_j = out_dir / ".mega_candidates.jsonl.tmp"
    with open(tmp_j, "w", encoding="utf-8") as f:
        for t, cands in zip(targets, all_cands):
            f.write(json.dumps({"target": t, "candidates": cands}) + "\n")
    os.replace(tmp_j, out_j)
    print(f"[EI1-MEGA GEN] DONE! {len(targets)} targets x {len(args.models)*args.k_per_model} cands = {sum(len(c) for c in all_cands)} total in {time.time()-t0:.1f}s -> {out_j}", flush=True)


def run_verify_and_pack(args: argparse.Namespace) -> None:
    lean_sha = ei.sha256_file(ei.LEAN_BIN)
    olean_sha = ei.sha256_file(ei.MATHLIB_TUPLE_OLEAN)
    assert lean_sha == ei.PINNED_LEAN_SHA, f"Lean SHA mismatch: {lean_sha}"
    assert olean_sha == ei.PINNED_OLEAN_SHA, f"Olean SHA mismatch: {olean_sha}"

    out_dir = pathlib.Path(args.out_dir)
    cand_j = out_dir / "mega_candidates.jsonl"
    raw_rows = [json.loads(ln) for ln in cand_j.read_text().splitlines() if ln.strip()]
    excl_set = set()
    if args.exclude_indices:
        excl_set = {int(x.strip()) for x in args.exclude_indices.split(",") if x.strip()}
    rows = [r for idx, r in enumerate(raw_rows) if idx not in excl_set]
    print(f"[EI1-MEGA VERIFY] Loaded {len(raw_rows)} raw targets -> excluded {len(raw_rows)-len(rows)} Astra-9F flagged rows -> verifying {len(rows)} targets ({sum(len(r['candidates']) for r in rows)} cands) on {args.lean_workers} CPUs (shortest-first, double-fresh + 3-axiom)...", flush=True)

    t0 = time.time()
    tasks = [(r["target"], r["candidates"], args.timeout_sec) for r in rows]
    verified_records: List[dict] = []
    solved_thms = 0
    solved_by_src: Dict[str, int] = {}

    with ProcessPoolExecutor(max_workers=args.lean_workers) as ex:
        for i, (item, ver_list) in enumerate(ex.map(verify_one_target_shortest, tasks, chunksize=2), 1):
            if ver_list:
                solved_thms += 1
                src_m = item.get("source_module", "unknown")
                solved_by_src[src_m] = solved_by_src.get(src_m, 0) + 1
                for body, ax in ver_list:
                    verified_records.append(
                        {
                            "source_module": src_m,
                            "license": item.get("license", "Apache-2.0"),
                            "theorem_name": item["theorem_name"],
                            "header": item["header"],
                            "open_lines": item.get("open_lines", []),
                            "proof_body": body,
                            "axioms": ax,
                        }
                    )
            if i % 200 == 0 or i == len(rows):
                print(f"  [EI1-MEGA VERIFY] {i}/{len(rows)} checked | solved_thms={solved_thms} ({100.0*solved_thms/i:.1f}%) | verified_proofs={len(verified_records)} | {time.time()-t0:.1f}s", flush=True)

    ver_sec = time.time() - t0
    print(f"[EI1-MEGA VERIFY] COMPLETE in {ver_sec:.1f}s: solved_thms={solved_thms}/{len(rows)} ({100.0*solved_thms/max(len(rows),1):.2f}%), verified_proofs={len(verified_records)}, by_source={solved_by_src}", flush=True)
    if len(verified_records) == 0:
        raise RuntimeError("FAIL-CLOSED: verified_proofs_count == 0!")

    # Pack 25% verified on-policy EI1-MEGA proofs + 75% original F01 research SFT replay (128M packed tokens!)
    tok = AutoTokenizer.from_pretrained(args.tokenizer_dir, use_fast=True)
    eos_id = tok.eos_token_id
    ei_toks_chunks, ei_mask_chunks = [], []
    for rec in verified_records:
        p_txt = build_prompt(rec)
        p_ids = tok.encode(p_txt, add_special_tokens=False)
        a_ids = tok.encode(rec["proof_body"] + "\n", add_special_tokens=False) + [eos_id]
        ei_toks_chunks.append(np.array(p_ids + a_ids, dtype=np.uint32))
        ei_mask_chunks.append(np.array([0] * len(p_ids) + [1] * len(a_ids), dtype=np.uint8))

    unique_ei_tokens = int(sum(len(c) for c in ei_toks_chunks))
    target_total = 128_000_000
    ei_budget = int(0.25 * target_total)  # 25% on-policy verified EI1-MEGA + 75% original F01 research SFT
    sft_toks_orig = np.memmap(ei.DATA_DIR / "sft_train_tokens.bin", dtype=np.uint32, mode="r")
    sft_mask_orig = np.memmap(ei.DATA_DIR / "sft_train_mask.bin", dtype=np.uint8, mode="r")

    rng = random.Random(args.seed + 7)
    out_t = np.empty(target_total, dtype=np.uint32)
    out_m = np.empty(target_total, dtype=np.uint8)
    pos, ei_written, sft_cursor, block_idx = 0, 0, 0, 0
    while pos < target_total:
        rem = min(4096, target_total - pos)
        if block_idx % 4 == 0 and ei_written < ei_budget:
            buf_t, buf_m, blen = [], [], 0
            while blen < rem:
                j = rng.randrange(len(ei_toks_chunks))
                buf_t.append(ei_toks_chunks[j])
                buf_m.append(ei_mask_chunks[j])
                blen += len(ei_toks_chunks[j])
            out_t[pos : pos + rem] = np.concatenate(buf_t)[:rem]
            out_m[pos : pos + rem] = np.concatenate(buf_m)[:rem]
            ei_written += rem
        else:
            if sft_cursor + rem > len(sft_toks_orig):
                sft_cursor = 0
            out_t[pos : pos + rem] = sft_toks_orig[sft_cursor : sft_cursor + rem]
            out_m[pos : pos + rem] = sft_mask_orig[sft_cursor : sft_cursor + rem]
            sft_cursor += rem
        pos += rem
        block_idx += 1

    tok_bin = out_dir / "ei1_mega_train_tokens.bin"
    msk_bin = out_dir / "ei1_mega_train_mask.bin"
    out_t.tofile(tok_bin)
    out_m.tofile(msk_bin)

    summary = {
        "schema_version": "f01-ei1-mega-ensemble-harvest-v1",
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "pinned_lean_bin_sha256": lean_sha,
        "pinned_mathlib_olean_sha256": olean_sha,
        "targets_evaluated": len(rows),
        "excluded_astra9f_indices": sorted(excl_set),
        "theorems_solved": solved_thms,
        "solve_rate_pct": round(100.0 * solved_thms / max(len(rows), 1), 2),
        "verified_proofs_count": len(verified_records),
        "solved_by_source": solved_by_src,
        "unique_ei_tokens": unique_ei_tokens,
        "ei_mix_ratio": 0.25,
        "packed_mix_tokens": target_total,
        "verify_sec": round(ver_sec, 2),
        "tokens_bin": str(tok_bin),
        "mask_bin": str(msk_bin),
        "verified_records": verified_records,
    }
    (out_dir / "ei1_mega_harvest_summary.json").write_text(json.dumps(summary, indent=2))
    print(f"[EI1-MEGA VERIFY] Packed 25/75 EI1-MEGA stream -> {tok_bin} ({len(verified_records)} proofs, {unique_ei_tokens:,} unique tokens)", flush=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["generate", "verify-and-pack"], required=True)
    ap.add_argument("--cache-json", default="/mnt/rsi-lab/work/f01_heavy_train/ei1_data_v2/ei1_mega_2500_apache_clean.json")
    ap.add_argument("--models", nargs="+", default=[])
    ap.add_argument("--tokenizer-dir", default="/mnt/rsi-lab/checkpoints/f01_qwen25_15b_lean4_heavy/sft_5p5h_final")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--max-targets", type=int, default=0)
    ap.add_argument("--k-per-model", type=int, default=8)
    ap.add_argument("--batch-size", type=int, default=128)
    ap.add_argument("--max-new-tokens", type=int, default=224)
    ap.add_argument("--lean-workers", type=int, default=24)
    ap.add_argument("--timeout-sec", type=int, default=20)
    ap.add_argument("--exclude-indices", default="", help="Comma-separated 0-based indices to hard-drop before verification/packing")
    ap.add_argument("--seed", type=int, default=2026)
    args = ap.parse_args()
    if args.mode == "generate":
        run_generate(args)
    else:
        run_verify_and_pack(args)


if __name__ == "__main__":
    main()
