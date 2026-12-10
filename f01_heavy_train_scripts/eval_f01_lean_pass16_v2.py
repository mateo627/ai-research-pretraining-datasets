#!/usr/bin/env python3
"""
F01-QWEN15B-LEAN4-HEAVY v2 Live Lean 4.34.1 Evaluation (Audit-Hardened).

Fixes ALL issues identified in Astra P0/P1 audits of the archived v1 script:
  1. Loads ONLY from the Lean-4.34.1-preflighted clean manifest
     (/mnt/rsi-lab/work/f02_rec_artifacts/f02_dev_preflight_manifest.json):
     327 clean elaborable unseen non-baseline targets across 24 unseen components
     (0 baseline solves, 0 18 Astra-excluded propositions, 0 header elaboration failures).
  2. Uses the pinned offline Lean 4.34.1 binary directly with pinned LEAN_PATH
     and authenticates Mathlib Basic.olean SHA-256 + Lean binary SHA-256.
  3. Verifies every passing proof in TWO independent fresh Lean 4.34.1 processes
     checking zero forbidden tokens, exact canonical theorem elaboration, and
     axioms strictly subset of {propext, Classical.choice, Quot.sound}.
  4. Reports greedy_hit@1, sampled_hit@(k-1), and observed_mixed_hit@k SEPARATELY
     (never conflating greedy + sampled into an unbiased pass@k label).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import pathlib
import re
import subprocess
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor
from typing import Dict, List, Optional, Tuple

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

PREFLIGHT_MANIFEST_PATH = "/mnt/rsi-lab/work/f02_rec_artifacts/f02_dev_preflight_manifest.json"
ALLOWLIST_PATH = "/mnt/rsi-lab/work/f01_heavy_train/data/clean_oai_modules_allowlist.json"
OAI_CACHE_ROOT = pathlib.Path("/opt/research_cache/oai_kernel_v4341")
LEAN_BIN = pathlib.Path("/mnt/rsi-lab/toolchains/elan/toolchains/leanprover--lean4---v4.34.1/bin/lean")
PINNED_LEAN_SHA = "e8baaa71855a616dc351028f3ad2200051b0671f423a1696a100e809302d5550"
MATHLIB_TUPLE_OLEAN = OAI_CACHE_ROOT / ".lake/packages/mathlib/.lake/build/lib/lean/Mathlib/Data/Fin/Tuple/Basic.olean"
PINNED_OLEAN_SHA = "3401cd026447514de8b674e9fde2d1f5d88e50a78ea7a763f398ad923f4bfbb2"

FORBIDDEN_RE = re.compile(
    r"\b(?:sorry|admit|native_decide|sorryAx|axiom|unsafe|implemented_by|extern|opaque|csimp|local\s+instance)\b"
)
ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(1 << 20)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def build_offline_lean_env() -> Dict[str, str]:
    pkgs = OAI_CACHE_ROOT / ".lake/packages"
    paths = [
        str(OAI_CACHE_ROOT / ".lake/build/lib/lean"),
        str(LEAN_BIN.parent.parent / "lib/lean"),
    ]
    if pkgs.exists():
        for p in sorted(pkgs.iterdir()):
            lb = p / ".lake/build/lib/lean"
            if lb.is_dir():
                paths.append(str(lb))
    env = dict(os.environ)
    env["LEAN_PATH"] = ":".join(paths)
    env["ELAN_HOME"] = "/mnt/rsi-lab/toolchains/elan"
    return env


_LEAN_ENV: Optional[Dict[str, str]] = None


def get_lean_env() -> Dict[str, str]:
    global _LEAN_ENV
    if _LEAN_ENV is None:
        _LEAN_ENV = build_offline_lean_env()
    return _LEAN_ENV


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


def verify_single_proof_fresh(
    target_type_str: str,
    proof_body: str,
    timeout_sec: int = 35,
) -> Tuple[bool, str, List[str]]:
    if not proof_body.strip():
        return False, "EMPTY_PROOF", []
    if FORBIDDEN_RE.search(proof_body):
        return False, "FORBIDDEN_TOKEN", []

    lean_src = (
        "import Mathlib\n"
        "set_option maxHeartbeats 100000\n"
        "set_option autoImplicit false\n"
        f"theorem f01_eval_target : {target_type_str} := by\n"
        f"{proof_body}\n"
        "#print axioms f01_eval_target\n"
    )

    with tempfile.NamedTemporaryFile("w", suffix=".lean", dir="/tmp", delete=False) as tf:
        tf.write(lean_src)
        tf_path = tf.name

    try:
        proc = subprocess.run(
            [str(LEAN_BIN), tf_path],
            cwd=str(OAI_CACHE_ROOT),
            env=get_lean_env(),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=timeout_sec,
        )
        out = proc.stdout + "\n" + proc.stderr
        if proc.returncode != 0:
            return False, f"LEAN_RC_{proc.returncode}", []
        if "sorryAx" in out or "declaration uses 'sorry'" in out:
            return False, "SORRY_USED", []

        axioms: List[str] = []
        m = re.search(r"f01_eval_target'? depends on axioms: \[([^\]]*)\]", out)
        if m:
            raw_ax = m.group(1).strip()
            if raw_ax:
                axioms = [a.strip() for a in raw_ax.split(",") if a.strip()]
        elif "does not depend on any axioms" in out:
            axioms = []
        else:
            return False, "AXIOM_PARSE_FAIL", []

        bad = [a for a in axioms if a not in ALLOWED_AXIOMS]
        if bad:
            return False, f"FORBIDDEN_AXIOMS:{bad}", axioms

        return True, "VERIFIED_CLEAN", axioms
    except subprocess.TimeoutExpired:
        return False, "TIMEOUT", []
    except Exception as e:
        return False, f"ERR:{e}", []
    finally:
        try:
            os.unlink(tf_path)
        except OSError:
            pass


def _verify_target_candidates(args: Tuple[dict, List[str], int]) -> dict:
    """
    Verify candidate 0 (greedy) and candidates 1..k-1 (sampled) cleanly,
    recording BOTH greedy_solved AND sampled_solved AND observed_mixed_solved separately.
    """
    target, candidates, timeout_sec = args
    greedy_solved = False
    sampled_solved = False
    winner: Optional[dict] = None
    tried = 0
    seen_failed = set()

    # Check candidate 0 (greedy) first
    if candidates and candidates[0].strip():
        tried += 1
        ok1, _, ax1 = verify_single_proof_fresh(target["target_type_str"], candidates[0], timeout_sec=timeout_sec)
        if ok1:
            ok2, _, ax2 = verify_single_proof_fresh(target["target_type_str"], candidates[0], timeout_sec=timeout_sec)
            if ok2 and set(ax1) == set(ax2):
                greedy_solved = True
                winner = {
                    "winning_candidate_idx": 0,
                    "winning_mode": "greedy",
                    "axioms": sorted(ax1),
                    "double_fresh_replay_passed": True,
                    "proof_body": candidates[0],
                    "proof_sha256": hashlib.sha256(candidates[0].encode("utf-8")).hexdigest(),
                }
        else:
            seen_failed.add(candidates[0])

    # Check sampled candidates (1..k-1) until first sampled hit (so sampled_solved is also exact!)
    for idx in range(1, len(candidates)):
        body = candidates[idx]
        if not body.strip():
            continue
        if greedy_solved and body == candidates[0]:
            sampled_solved = True
            break
        if body in seen_failed:
            continue
        tried += 1
        ok1, _, ax1 = verify_single_proof_fresh(target["target_type_str"], body, timeout_sec=timeout_sec)
        if ok1:
            ok2, _, ax2 = verify_single_proof_fresh(target["target_type_str"], body, timeout_sec=timeout_sec)
            if ok2 and set(ax1) == set(ax2):
                sampled_solved = True
                if winner is None:
                    winner = {
                        "winning_candidate_idx": idx,
                        "winning_mode": "sampled",
                        "axioms": sorted(ax1),
                        "double_fresh_replay_passed": True,
                        "proof_body": body,
                        "proof_sha256": hashlib.sha256(body.encode("utf-8")).hexdigest(),
                    }
                break
        else:
            seen_failed.add(body)

    base_rec = {
        "target_id": target["target_id"],
        "component_id": target["component_id"],
        "challenge_id": target["challenge_id"],
        "source_module": target["source_module"],
        "theorem_name": target["theorem_name"],
        "target_type_str": target["target_type_str"],
        "canonical_type_sha256": target["canonical_type_sha256"],
        "greedy_solved": greedy_solved,
        "sampled_solved": sampled_solved,
        "solved": bool(greedy_solved or sampled_solved),
        "candidates_tried": tried,
    }
    if winner is not None:
        base_rec.update(winner)
    return base_rec


def evaluate_model(
    label: str,
    model_dir: str,
    targets: List[dict],
    k_samples: int,
    batch_size: int,
    max_new_tokens: int,
    n_lean_workers: int,
    timeout_sec: int,
) -> dict:
    t0 = time.time()
    print(f"\n=== EVALUATING [{label}] ({model_dir}) on {len(targets)} preflight-clean lemmas (1 greedy + {k_samples-1} sampled) ===", flush=True)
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

    # 2. Sampled candidates (k-1, T=0.7, top_p=0.95, seed=2026)
    n_samp = max(0, k_samples - 1)
    if n_samp > 0:
        torch.manual_seed(2026)
        torch.cuda.manual_seed_all(2026)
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
    print(f"  [{label}] Generated {len(targets)*k_samples} candidates in {gen_sec:.1f}s; verifying offline Lean 4.34.1 ({n_lean_workers}w)...", flush=True)

    t_v0 = time.time()
    jobs = [(targets[i], all_candidates[i], timeout_sec) for i in range(len(targets))]
    with ProcessPoolExecutor(max_workers=n_lean_workers) as ex:
        results = list(ex.map(_verify_target_candidates, jobs))
    ver_sec = time.time() - t_v0

    greedy_hits = [r for r in results if r["greedy_solved"]]
    sampled_hits = [r for r in results if r["sampled_solved"]]
    mixed_hits = [r for r in results if r["solved"]]
    solved_comps = sorted({r["component_id"] for r in mixed_hits})

    print(
        f"  [{label}] greedy_hit@1={len(greedy_hits)}/{len(targets)} ({100.0*len(greedy_hits)/len(targets):.1f}%) | "
        f"sampled_hit@{n_samp}={len(sampled_hits)}/{len(targets)} ({100.0*len(sampled_hits)/len(targets):.1f}%) | "
        f"observed_mixed_hit@{k_samples}={len(mixed_hits)}/{len(targets)} ({100.0*len(mixed_hits)/len(targets):.1f}%) "
        f"across {len(solved_comps)} comps | gen={gen_sec:.1f}s, lean={ver_sec:.1f}s",
        flush=True,
    )
    for r in mixed_hits[:20]:
        print(f"    + {r['challenge_id']}::{r['theorem_name']} (mode={r['winning_mode']}#{r['winning_candidate_idx']}, ax={r['axioms']})", flush=True)

    return {
        "label": label,
        "model_dir": model_dir,
        "k_samples": k_samples,
        "targets_evaluated": len(targets),
        "greedy_hit_at_1_count": len(greedy_hits),
        "greedy_hit_at_1_pct": round(100.0 * len(greedy_hits) / len(targets), 2),
        "sampled_hit_count": len(sampled_hits),
        "sampled_hit_pct": round(100.0 * len(sampled_hits) / len(targets), 2),
        "observed_mixed_hit_count": len(mixed_hits),
        "observed_mixed_hit_pct": round(100.0 * len(mixed_hits) / len(targets), 2),
        "solved_components_count": len(solved_comps),
        "solved_components": solved_comps,
        "gen_sec": round(gen_sec, 2),
        "verify_sec": round(ver_sec, 2),
        "solved_records": mixed_hits,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", required=True, help="label=path pairs")
    ap.add_argument("--out-json", required=True)
    ap.add_argument("--panel", choices=["selected96", "all327"], default="selected96")
    ap.add_argument("--k-samples", type=int, default=16)
    ap.add_argument("--batch-size", type=int, default=64)
    ap.add_argument("--max-new-tokens", type=int, default=256)
    ap.add_argument("--lean-workers", type=int, default=24)
    ap.add_argument("--timeout-sec", type=int, default=35)
    args = ap.parse_args()

    # Authenticate pinned Lean binary & Mathlib Basic.olean
    lean_sha = sha256_file(LEAN_BIN)
    olean_sha = sha256_file(MATHLIB_TUPLE_OLEAN)
    assert lean_sha == PINNED_LEAN_SHA, f"Lean binary SHA mismatch: {lean_sha}"
    assert olean_sha == PINNED_OLEAN_SHA, f"Mathlib Basic.olean SHA mismatch: {olean_sha}"

    preflight = json.loads(pathlib.Path(PREFLIGHT_MANIFEST_PATH).read_text())
    preflight_sha = sha256_file(pathlib.Path(PREFLIGHT_MANIFEST_PATH))
    allow = set(json.loads(pathlib.Path(ALLOWLIST_PATH).read_text())["clean_oai_modules"])

    clean_targets = preflight["clean_targets"]
    if args.panel == "selected96":
        sel_ids = set(preflight["selected_96_target_ids"])
        # Preserve exact deterministic panel order from manifest
        by_id = {t["target_id"]: t for t in clean_targets}
        selected = [by_id[tid] for tid in preflight["selected_96_target_ids"]]
    else:
        selected = clean_targets

    for t in selected:
        assert t["source_module"] not in allow, f"CONTAMINATION: {t['source_module']} in training!"

    print(
        f"=== F01 LEAN 4.34.1 AUDIT-HARDENED EVAL v2 ({args.panel}, k={args.k_samples}) ===\n"
        f"Pinned Lean 4.34.1 SHA: {lean_sha}\n"
        f"Pinned Basic.olean SHA: {olean_sha}\n"
        f"Preflight manifest SHA: {preflight_sha}\n"
        f"Panel targets: {len(selected)} clean unseen non-baseline lemmas across {len({t['component_id'] for t in selected})} comps (0 overlap)",
        flush=True,
    )

    all_res = {}
    for spec in args.models:
        label, mdir = spec.split("=", 1)
        all_res[label] = evaluate_model(
            label=label,
            model_dir=mdir,
            targets=selected,
            k_samples=args.k_samples,
            batch_size=args.batch_size,
            max_new_tokens=args.max_new_tokens,
            n_lean_workers=args.lean_workers,
            timeout_sec=args.timeout_sec,
        )

    os.makedirs(os.path.dirname(args.out_json), exist_ok=True)
    report = {
        "schema_version": "f01-qwen15b-lean4-passk-eval-v2-preflighted",
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "pinned_lean_bin_sha256": lean_sha,
        "pinned_mathlib_olean_sha256": olean_sha,
        "preflight_manifest_path": PREFLIGHT_MANIFEST_PATH,
        "preflight_manifest_sha256": preflight_sha,
        "panel": args.panel,
        "train_overlap_count": 0,
        "targets_count": len(selected),
        "distinct_components": len({t["component_id"] for t in selected}),
        "k_samples": args.k_samples,
        "models": all_res,
    }
    pathlib.Path(args.out_json).write_text(json.dumps(report, indent=2) + "\n")
    print(f"\n=== EVAL SAVED -> {args.out_json} ===", flush=True)


if __name__ == "__main__":
    main()
