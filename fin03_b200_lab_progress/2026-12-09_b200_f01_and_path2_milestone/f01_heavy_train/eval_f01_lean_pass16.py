#!/usr/bin/env python3
"""
Live Lean 4.34.1 pass@k Proof-Generation Evaluation for F01-QWEN15B-LEAN4-HEAVY.

Compares Base Qwen2.5-1.5B vs F01-CPT vs F01-SFT on strictly unseen p2_dev
non-baseline lemmas (0 overlap with any training module verified programmatically).

Every passing proof candidate is kernel-verified in fresh Lean 4.34.1 processes
(pinned Mathlib Basic.olean), requiring:
  1. Zero sorry / admit / native_decide / sorryAx / axiom declarations
  2. Exact theorem type match against the pinned canonical target
  3. Axioms strictly subset of {propext, Classical.choice, Quot.sound}
  4. Independent double-fresh replay in a second isolated Lean 4.34.1 process
"""

import argparse
import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor
from typing import Dict, List, Optional, Tuple

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

ROSTER_PATH = "/mnt/rsi-lab/work/path2_pilot/pilot_v3/p2_v3_exclusive_dev_roster.json"
V3_SUMMARY_PATH = "/mnt/rsi-lab/work/path2_pilot/pilot_v3/pilot_v3_summary.json"
ALLOWLIST_PATH = "/mnt/rsi-lab/work/f01_heavy_train/data/clean_oai_modules_allowlist.json"
OAI_CACHE_ROOT = pathlib.Path("/opt/research_cache/oai_kernel_v4341")
MATHLIB_TUPLE_OLEAN = OAI_CACHE_ROOT / ".lake/packages/mathlib/.lake/build/lib/lean/Mathlib/Data/Fin/Tuple/Basic.olean"
PINNED_OLEAN_SHA = "3401cd026447514de8b674e9fde2d1f5d88e50a78ea7a763f398ad923f4bfbb2"

FORBIDDEN_RE = re.compile(
    r"\b(?:sorry|admit|native_decide|sorryAx|axiom|unsafe|implemented_by|extern|opaque|csimp|local\s+instance)\b"
)
ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}

# Hard-exclude all 17 Astra-verified repeated propositions (+ 1 borderline) that also
# appear in clean train-split OAI modules so pass@k evaluation is 100% theorem-disjoint
# as well as module-disjoint (see astra_p2v3_and_f01_decontam_audit.md).
ASTRA_EXCLUDED_PROPOSITIONS = {
    ("AtomicGaussian", "real_mul_bounds"),
    ("BalancedRyser", "choose_le_exp_mul_div_pow"),
    ("BalancedRyser", "neg_two_mul_le_log_one_sub"),
    ("Brenier", "midpoint_derivative_ge_geometric_mean"),
    ("CubicTorus", "smoothTransition_deriv_zero_gt"),
    ("CubicTorus", "smoothTransition_deriv_zero_neg"),
    ("FalconerAllDimensions", "sqrt_dimension_le"),
    ("HeilbronnTriangle", "sample_half_le_nat_floor"),
    ("PowerFreeValues", "leadingCoeff_nonneg_of_eventually_nat_eval_nonneg"),
    ("PowerFreeValues", "succ_le_geometric"),
    ("SKFullSupport", "abs_sub_upper"),
    ("SKFullSupport", "tanh_nonneg_of_nonneg"),
    ("SLELowerPositivity", "gaussian_square_integral"),
    ("SLELowerPositivity", "gaussian_square_memLp"),
    ("SLELowerPositivity", "measurable_real_gradient"),
    ("TorsionFreeZeroDivisors", "disk_mem"),
    ("TorsionFreeZeroDivisors", "finRotate_same"),
    ("DimensionTenPair", "sqrtTwo_ne"),
}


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
    """Truncate at next top-level declaration or EOF marker while preserving indented tactic block."""
    # Stop at <|endoftext|> if present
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
    # Ensure every non-empty line is indented by at least 2 spaces inside `:= by`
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
    """
    Verify one proof body in a completely fresh Lean 4.34.1 process using pinned Mathlib.
    Returns (passed, reason, axioms_list).
    """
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
            ["lake", "env", "lean", tf_path],
            cwd=str(OAI_CACHE_ROOT),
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

        # Parse `#print axioms f01_eval_target`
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
    Try up to k unique candidates for one target; on first verified hit, immediately
    run a second independent fresh-process replay (double-fresh verification).
    """
    target, candidates, timeout_sec = args
    seen = set()
    tried = 0
    for idx, body in enumerate(candidates):
        if not body.strip() or body in seen:
            continue
        seen.add(body)
        tried += 1
        ok1, r1, ax1 = verify_single_proof_fresh(target["target_type_str"], body, timeout_sec=timeout_sec)
        if ok1:
            ok2, r2, ax2 = verify_single_proof_fresh(target["target_type_str"], body, timeout_sec=timeout_sec)
            if ok2 and set(ax1) == set(ax2):
                return {
                    "target_id": target["target_id"],
                    "component_id": target["component_id"],
                    "challenge_id": target["challenge_id"],
                    "source_module": target["source_module"],
                    "theorem_name": target["theorem_name"],
                    "target_type_str": target["target_type_str"],
                    "canonical_type_sha256": target["canonical_type_sha256"],
                    "solved": True,
                    "winning_candidate_idx": idx,
                    "candidates_tried": tried,
                    "axioms": sorted(ax1),
                    "double_fresh_replay_passed": True,
                    "proof_body": body,
                    "proof_sha256": hashlib.sha256(body.encode("utf-8")).hexdigest(),
                }
    return {
        "target_id": target["target_id"],
        "component_id": target["component_id"],
        "challenge_id": target["challenge_id"],
        "source_module": target["source_module"],
        "theorem_name": target["theorem_name"],
        "solved": False,
        "candidates_tried": tried,
    }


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
    print(f"\n=== EVALUATING [{label}] ({model_dir}) on {len(targets)} unseen lemmas (pass@{k_samples}) ===", flush=True)
    device = torch.device("cuda:0")
    tok = AutoTokenizer.from_pretrained(model_dir, use_fast=True)
    tok.padding_side = "left"
    if tok.pad_token_id is None:
        tok.pad_token_id = tok.eos_token_id

    model = AutoModelForCausalLM.from_pretrained(
        model_dir,
        torch_dtype=torch.bfloat16,
        attn_implementation="sdpa",
    ).to(device)
    model.eval()

    # Build expanded prompt list (k_samples per target: 1 greedy + k-1 sampled)
    all_candidates: List[List[str]] = [[] for _ in range(len(targets))]

    # 1. Greedy candidate (temp=0)
    prompts = [build_prompt(t) for t in targets]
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

    # 2. Sampled candidates (k_samples - 1)
    n_samp = max(0, k_samples - 1)
    if n_samp > 0:
        torch.manual_seed(2026)
        flat_idx = []
        flat_prompts = []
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
    print(f"  [{label}] Generated {len(targets)*k_samples} candidates in {gen_sec:.1f}s; verifying in Lean 4.34.1 ({n_lean_workers} workers)...", flush=True)

    t_v0 = time.time()
    jobs = [(targets[i], all_candidates[i], timeout_sec) for i in range(len(targets))]
    results = []
    with ProcessPoolExecutor(max_workers=n_lean_workers) as ex:
        for res in ex.map(_verify_target_candidates, jobs):
            results.append(res)
    ver_sec = time.time() - t_v0

    solved = [r for r in results if r["solved"]]
    solved_comps = sorted({r["component_id"] for r in solved})
    print(
        f"  [{label}] PASS@{k_samples}: {len(solved)}/{len(targets)} ({100.0*len(solved)/max(1,len(targets)):.1f}%) "
        f"across {len(solved_comps)} unseen components | gen={gen_sec:.1f}s, lean_verify={ver_sec:.1f}s",
        flush=True,
    )
    for r in solved[:15]:
        print(f"    + {r['challenge_id']}::{r['theorem_name']} (cand#{r['winning_candidate_idx']}, ax={r['axioms']})", flush=True)

    return {
        "label": label,
        "model_dir": model_dir,
        "k_samples": k_samples,
        "targets_evaluated": len(targets),
        "solved_count": len(solved),
        "solve_rate_pct": round(100.0 * len(solved) / max(1, len(targets)), 2),
        "solved_components_count": len(solved_comps),
        "solved_components": solved_comps,
        "gen_sec": round(gen_sec, 2),
        "verify_sec": round(ver_sec, 2),
        "solved_records": solved,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", required=True, help="label=path pairs")
    ap.add_argument("--out-json", required=True)
    ap.add_argument("--max-targets", type=int, default=96)
    ap.add_argument("--k-samples", type=int, default=16)
    ap.add_argument("--batch-size", type=int, default=64)
    ap.add_argument("--max-new-tokens", type=int, default=256)
    ap.add_argument("--lean-workers", type=int, default=24)
    ap.add_argument("--timeout-sec", type=int, default=35)
    args = ap.parse_args()

    # Authenticate pinned Mathlib Basic.olean before running any verification
    olean_sha = sha256_file(MATHLIB_TUPLE_OLEAN)
    assert olean_sha == PINNED_OLEAN_SHA, f"Mathlib Basic.olean SHA mismatch: {olean_sha}"

    roster = json.load(open(ROSTER_PATH))["targets"]
    allow = set(json.load(open(ALLOWLIST_PATH))["clean_oai_modules"])

    # Filter strictly to non-baseline targets from pilot_v3_summary if present
    v3_sum = json.load(open(V3_SUMMARY_PATH)) if os.path.exists(V3_SUMMARY_PATH) else None
    excluded_baseline_ids = set()
    if v3_sum and "no_premises_solved_target_ids" in v3_sum:
        excluded_baseline_ids = set(v3_sum["no_premises_solved_target_ids"])
    elif v3_sum and "baseline" in v3_sum and "solved_target_ids" in v3_sum["baseline"]:
        excluded_baseline_ids = set(v3_sum["baseline"]["solved_target_ids"])

    # Verify ZERO overlap between eval targets and training clean_oai_modules,
    # and hard-exclude all 18 Astra-identified proposition-level duplicates.
    eligible = []
    excluded_astra_count = 0
    for t in roster:
        assert t["source_module"] not in allow, f"CONTAMINATION: eval module {t['source_module']} in training!"
        if (t["challenge_id"], t["theorem_name"]) in ASTRA_EXCLUDED_PROPOSITIONS:
            excluded_astra_count += 1
            continue
        if t["target_id"] not in excluded_baseline_ids:
            eligible.append(t)
    print(f"Hard-excluded {excluded_astra_count} Astra-identified proposition-level duplicates from eval pool.", flush=True)

    # Deterministic stratified selection across all unseen components up to max_targets
    by_comp: Dict[str, List[dict]] = {}
    for t in eligible:
        by_comp.setdefault(t["component_id"], []).append(t)
    selected: List[dict] = []
    comp_keys = sorted(by_comp.keys())
    round_idx = 0
    while len(selected) < min(args.max_targets, len(eligible)):
        added = False
        for ck in comp_keys:
            if round_idx < len(by_comp[ck]):
                selected.append(by_comp[ck][round_idx])
                added = True
                if len(selected) >= args.max_targets:
                    break
        if not added:
            break
        round_idx += 1

    print(
        f"=== F01 LEAN 4.34.1 PASS@{args.k_samples} BENCHMARK ===\n"
        f"Pinned Basic.olean verified: {olean_sha}\n"
        f"Zero training-module overlap verified: 0/{len(selected)}\n"
        f"Selected {len(selected)} unseen lemmas across {len({t['component_id'] for t in selected})} components",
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
        "schema_version": "f01-qwen15b-lean4-passk-eval-v1",
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "pinned_mathlib_olean_sha256": olean_sha,
        "train_overlap_count": 0,
        "targets_count": len(selected),
        "distinct_components": len({t["component_id"] for t in selected}),
        "k_samples": args.k_samples,
        "models": all_res,
    }
    with open(args.out_json, "w") as f:
        json.dump(report, f, indent=2)
    print(f"\n=== EVAL SAVED -> {args.out_json} ===", flush=True)


if __name__ == "__main__":
    main()
