#!/usr/bin/env python3
"""
Decoupled B200 GPU Candidate Dumper for F02-REC ("Loop Qwen") on Lean 4.34.1 all327 / selected96.

STATUS: PROVISIONAL DEV-PANEL DISCOVERY (NOT an official §6 confirmation score).
Loads an audited F02-REC checkpoint saved by `save_f02_checkpoint()`, runs `generate_f02` at
declared depth `R` (e.g., R=1, R=2, R=4) across the clean preflighted unseen OAI panel, and
writes atomic JSONL + `.done.json` in the exact format consumed by `verify_f01_lean_candidates_cpu.py`.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import pathlib
import re
import sys
import time
from typing import List

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

WORKTREE_ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(WORKTREE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKTREE_ROOT))

from f02_recurrent import load_f02_checkpoint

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
    return (
        f"-- Lean 4.34.1 Theorem Proving | Module: {target['source_module']}\n"
        f"import Mathlib\n\n"
        f"theorem {target['theorem_name']} : {target['target_type_str']} := by\n"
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
    return "\n".join(ln if ln[0].isspace() else "  " + ln for ln in body.splitlines() if ln.strip())


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", required=True)
    ap.add_argument("--parent-dir", required=True)
    ap.add_argument("--f02-ckpt-dir", required=True)
    ap.add_argument("--R", type=int, required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--panel", choices=["selected96", "all327"], default="all327")
    ap.add_argument("--k-samples", type=int, default=16)
    ap.add_argument("--batch-size", type=int, default=64)
    ap.add_argument("--max-new-tokens", type=int, default=256)
    ap.add_argument("--seed", type=int, default=2026)
    args = ap.parse_args()

    out_dir = pathlib.Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_jsonl = out_dir / f"{args.label}_{args.panel}_k{args.k_samples}_candidates.jsonl"
    done_json = out_dir / f"{args.label}_{args.panel}_k{args.k_samples}_candidates.done.json"
    if done_json.exists() and out_jsonl.exists():
        print(f"[SKIP] [{args.label}] Already dumped", flush=True)
        return

    preflight = json.loads(pathlib.Path(PREFLIGHT_MANIFEST_PATH).read_text())
    preflight_sha = sha256_file(pathlib.Path(PREFLIGHT_MANIFEST_PATH))
    allow = set(json.loads(pathlib.Path(ALLOWLIST_PATH).read_text())["clean_oai_modules"])
    clean_targets = preflight["clean_targets"]
    if args.panel == "selected96":
        by_id = {t["target_id"]: t for t in clean_targets}
        targets = [by_id[tid] for tid in preflight["selected_96_target_ids"]]
    else:
        targets = clean_targets
    for t in targets:
        assert t["source_module"] not in allow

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

    prompts = [build_prompt(t) for t in targets]
    all_cands: List[List[str]] = [[] for _ in range(len(targets))]

    # 1. Greedy (T=0)
    for st in range(0, len(prompts), args.batch_size):
        bp = prompts[st : st + args.batch_size]
        enc = tok(bp, return_tensors="pt", padding=True, truncation=True, max_length=1536).to(device)
        in_len = enc["input_ids"].shape[1]
        with torch.no_grad():
            res = wrapper.generate_f02(
                enc["input_ids"], attention_mask=enc["attention_mask"], R=args.R,
                max_new_tokens=args.max_new_tokens, do_sample=False,
                eos_token_id=tok.eos_token_id, pad_token_id=tok.pad_token_id, use_cache=True,
            )
            gen = res["sequences"]
        for i in range(len(bp)):
            all_cands[st + i].append(clean_generated_proof(tok.decode(gen[i, in_len:], skip_special_tokens=False)))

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
            enc = tok(bp, return_tensors="pt", padding=True, truncation=True, max_length=1536).to(device)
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
                all_cands[flat_idx[st + i]].append(clean_generated_proof(tok.decode(gen[i, in_len:], skip_special_tokens=False)))

    gen_sec = time.time() - t0
    tmp_j = out_dir / f".{out_jsonl.name}.tmp"
    with open(tmp_j, "w", encoding="utf-8") as f:
        for i, t in enumerate(targets):
            f.write(
                json.dumps(
                    {
                        "target_id": t["target_id"],
                        "component_id": t["component_id"],
                        "challenge_id": t["challenge_id"],
                        "source_module": t["source_module"],
                        "theorem_name": t["theorem_name"],
                        "target_type_str": t["target_type_str"],
                        "canonical_type_sha256": t["canonical_type_sha256"],
                        "candidates": all_cands[i],
                    }
                )
                + "\n"
            )
    os.replace(tmp_j, out_jsonl)
    j_sha = sha256_file(out_jsonl)

    meta = {
        "schema_version": "f02-provisional-decoupled-lean-candidates-v1",
        "status_label": "PROVISIONAL_DEV_DISCOVERY_NOT_OFFICIAL_SEC6",
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "label": args.label,
        "model_dir": args.f02_ckpt_dir,
        "parent_dir": args.parent_dir,
        "R": args.R,
        "panel": args.panel,
        "n_targets": len(targets),
        "k_samples": args.k_samples,
        "gen_sec": round(gen_sec, 2),
        "preflight_manifest_sha256": preflight_sha,
        "candidates_jsonl": str(out_jsonl),
        "candidates_jsonl_sha256": j_sha,
    }
    tmp_d = out_dir / f".{done_json.name}.tmp"
    with open(tmp_d, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
    os.replace(tmp_d, done_json)
    print(f"[F02 GPU DUMP DONE] [{args.label}] R={args.R} {len(targets)*args.k_samples} cands in {gen_sec:.1f}s -> {out_jsonl.name}", flush=True)


if __name__ == "__main__":
    main()
