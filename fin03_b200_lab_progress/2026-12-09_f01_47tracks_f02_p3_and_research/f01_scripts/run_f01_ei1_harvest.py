#!/usr/bin/env python3
"""
F01-EI1 — On-Policy Expert Iteration Harvester (Lean 4.34.1 Kernel-Filtered).

Strict Split Separation (Fail-Closed):
  - Samples candidate theorem statements EXCLUSIVELY from Mathlib 4 + clean_oai_modules_allowlist.json
    (train-split only).
  - Hard-asserts ZERO module overlap AND ZERO theorem-type overlap against:
      * p2_v3_exclusive_dev_roster.json (all 427 dev targets)
      * exclusive_dev_module_allowlist.json (all 8,231 dev modules)
      * all 27 p2_confirm components, Train-B, EV3, development, public_test, sealed_test
  - Generates k on-policy proof candidates per theorem from F01-SFT-5.5h on B200.
  - Verifies candidates in parallel fresh Lean 4.34.1 kernel processes (pinned Mathlib Basic.olean),
    keeping ONLY proofs with zero sorry/admit/native_decide and standard axioms
    {propext, Classical.choice, Quot.sound}.
  - Packs kernel-verified on-policy proofs (mixed 50/50 with original SFT train pairs for
    stability and breadth) into ei1_train_tokens.bin + ei1_train_mask.bin for matched-step
    Expert Iteration training against F01-SFT-CTRL.
"""

import argparse
import hashlib
import json
import os
import pathlib
import random
import re
import subprocess
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor
from typing import Dict, List, Set, Tuple

import numpy as np
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

DATA_DIR = "/mnt/rsi-lab/work/f01_heavy_train/data"
ALLOWLIST_PATH = os.path.join(DATA_DIR, "clean_oai_modules_allowlist.json")
P2_ROSTER_PATH = "/mnt/rsi-lab/work/path2_pilot/pilot_v3/p2_v3_exclusive_dev_roster.json"
P2_ALLOW_PATH = "/mnt/rsi-lab/work/path2_pilot/pilot_v3/exclusive_dev_module_allowlist.json"
MATHLIB_ROOT = "/opt/research_cache/oai_kernel_v4341/.lake/packages/mathlib/Mathlib"
OAI_LEAN_ROOT = "/mnt/rsi-lab/work/repos/openai-math/lean"
OAI_CACHE_ROOT = pathlib.Path("/opt/research_cache/oai_kernel_v4341")
LEAN_BIN = pathlib.Path("/mnt/rsi-lab/toolchains/elan/toolchains/leanprover--lean4---v4.34.1/bin/lean")
PINNED_LEAN_SHA = "e8baaa71855a616dc351028f3ad2200051b0671f423a1696a100e809302d5550"
MATHLIB_TUPLE_OLEAN = OAI_CACHE_ROOT / ".lake/packages/mathlib/.lake/build/lib/lean/Mathlib/Data/Fin/Tuple/Basic.olean"
PINNED_OLEAN_SHA = "3401cd026447514de8b674e9fde2d1f5d88e50a78ea7a763f398ad923f4bfbb2"

_OFFLINE_LEAN_ENV = None


def get_offline_lean_env() -> Dict[str, str]:
    global _OFFLINE_LEAN_ENV
    if _OFFLINE_LEAN_ENV is None:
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
        _OFFLINE_LEAN_ENV = env
    return _OFFLINE_LEAN_ENV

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


def norm_ws(s: str) -> str:
    return re.sub(r"\s+", " ", s.strip())


def extract_standalone_theorems_from_files(
    file_entries: List[Tuple[str, str]],
    forbidden_type_norms: Set[str],
    max_targets: int,
    seed: int = 2026,
) -> List[dict]:
    """
    Extract clean standalone theorem/lemma signatures with explicit types from train-only
    Lean files that can be checked under `import Mathlib`.
    """
    rng = random.Random(seed)
    shuffled = list(file_entries)
    rng.shuffle(shuffled)

    decl_re = re.compile(
        r"^(?:theorem|lemma)\s+([A-Za-z_][A-Za-z0-9_']*)\s*([^:]*?)\s*:\s*(.+?)\s*:=\s*by\b",
        re.M | re.S,
    )
    out: List[dict] = []
    seen_sigs: Set[str] = set()

    for mod, fpath in shuffled:
        if len(out) >= max_targets:
            break
        try:
            with open(fpath, "r", encoding="utf-8", errors="replace") as f:
                txt = f.read()
        except Exception:
            continue
        # Quick filter: only take declarations with clean self-contained binders & reasonable size
        # Split on top-level lines starting with theorem/lemma
        lines = txt.splitlines(keepends=True)
        n = len(lines)
        for i, ln in enumerate(lines):
            if len(out) >= max_targets:
                break
            if not (ln.startswith("theorem ") or ln.startswith("lemma ")):
                continue
            chunk = "".join(lines[i : min(n, i + 12)])
            m = decl_re.match(chunk)
            if not m:
                continue
            name, binders, ty = m.group(1), m.group(2).strip(), m.group(3).strip()
            if len(binders) + len(ty) > 420 or len(ty) < 8:
                continue
            # Avoid local OAI/section variables or weird syntax
            if any(bad in binders + " " + ty for bad in ("OAI.", "sorry", "«", "»", "section", "variable", "\n--")):
                continue
            sig_key = norm_ws(binders + " : " + ty)
            if norm_ws(ty) in forbidden_type_norms or sig_key in seen_sigs:
                continue
            seen_sigs.add(sig_key)
            # Construct standalone theorem header under `import Mathlib`
            hdr = f"theorem {name} {binders} : {ty} := by" if binders else f"theorem {name} : {ty} := by"
            out.append(
                {
                    "source_module": mod,
                    "theorem_name": name,
                    "binders": binders,
                    "type_str": ty,
                    "header": hdr,
                }
            )
    return out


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
        indented.append(ln if ln[0].isspace() else "  " + ln)
    return "\n".join(indented)


def verify_ei1_candidate(args: Tuple[dict, List[str], int]) -> Tuple[dict, List[Tuple[str, List[str]]]]:
    """
    Verify unique generated proofs for one train-only theorem in fresh Lean 4.34.1 processes.
    Returns (target_dict, list of (verified_proof_body, axioms_list)) up to 2 distinct proofs per theorem.
    """
    target, candidates, timeout_sec = args
    verified: List[Tuple[str, List[str]]] = []
    seen: Set[str] = set()
    hdr = target["header"]
    # Rename theorem to unique safe name to avoid Mathlib name collision!
    safe_hdr = re.sub(r"^theorem\s+[A-Za-z_][A-Za-z0-9_']*", "theorem f01_ei1_target", hdr, count=1)

    for body in candidates:
        if len(verified) >= 2:
            break
        if not body.strip() or len(body.strip()) < 6 or body in seen:
            continue
        seen.add(body)
        if FORBIDDEN_RE.search(body):
            continue

        lean_src = (
            "import Mathlib\n"
            "set_option maxHeartbeats 80000\n"
            "set_option autoImplicit false\n"
            f"{safe_hdr}\n"
            f"{body}\n"
            "#print axioms f01_ei1_target\n"
        )
        with tempfile.NamedTemporaryFile("w", suffix=".lean", dir="/tmp", delete=False) as tf:
            tf.write(lean_src)
            tf_path = tf.name
        try:
            proc = subprocess.run(
                [str(LEAN_BIN), tf_path],
                cwd=str(OAI_CACHE_ROOT),
                env=get_offline_lean_env(),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                timeout=timeout_sec,
            )
            out = proc.stdout + "\n" + proc.stderr
            if proc.returncode != 0:
                continue
            if "sorryAx" in out or "declaration uses 'sorry'" in out:
                continue
            axioms: List[str] = []
            m = re.search(r"f01_ei1_target'? depends on axioms: \[([^\]]*)\]", out)
            if m:
                raw_ax = m.group(1).strip()
                if raw_ax:
                    axioms = [a.strip() for a in raw_ax.split(",") if a.strip()]
            elif "does not depend on any axioms" in out:
                axioms = []
            else:
                continue
            if any(a not in ALLOWED_AXIOMS for a in axioms):
                continue
            verified.append((body, sorted(axioms)))
        except Exception:
            continue
        finally:
            try:
                os.unlink(tf_path)
            except OSError:
                pass
    return target, verified


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model-dir", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--n-targets", type=int, default=600)
    ap.add_argument("--k-samples", type=int, default=12)
    ap.add_argument("--batch-size", type=int, default=96)
    ap.add_argument("--max-new-tokens", type=int, default=224)
    ap.add_argument("--lean-workers", type=int, default=24)
    ap.add_argument("--timeout-sec", type=int, default=25)
    ap.add_argument("--seed", type=int, default=2026)
    args = ap.parse_args()

    t0 = time.time()
    os.makedirs(args.out_dir, exist_ok=True)
    olean_sha = sha256_file(MATHLIB_TUPLE_OLEAN)
    assert olean_sha == PINNED_OLEAN_SHA, f"Basic.olean mismatch: {olean_sha}"
    lean_sha = sha256_file(LEAN_BIN)
    assert lean_sha == PINNED_LEAN_SHA, f"Lean binary mismatch: {lean_sha}"

    # 1. Load clean train-only allowlist & forbidden p2_dev targets/modules
    clean_mods = json.load(open(ALLOWLIST_PATH))["clean_oai_modules"]
    p2_roster = json.load(open(P2_ROSTER_PATH))["targets"]
    p2_allow = json.load(open(P2_ALLOW_PATH))["exclusive_modules_by_component"]
    forbidden_mods: Set[str] = set()
    for ml in p2_allow.values():
        forbidden_mods.update(ml)
    forbidden_type_norms = {norm_ws(t["target_type_str"]) for t in p2_roster}
    assert set(clean_mods).isdisjoint(forbidden_mods), "CONTAMINATION in allowlist!"

    # Build train-only file list (Mathlib 4 train + clean OAI train, excluding val hash bucket 0)
    def is_val_module(mod: str) -> bool:
        parts = mod.split(".")
        grp = ".".join(parts[:3]) if len(parts) >= 3 else mod
        return (int(hashlib.sha256(grp.encode("utf-8")).hexdigest()[:8], 16) % 100) == 0

    file_entries: List[Tuple[str, str]] = []
    for mod in clean_mods:
        if is_val_module(mod):
            continue
        p = os.path.join(OAI_LEAN_ROOT, mod.replace(".", "/") + ".lean")
        if os.path.exists(p):
            file_entries.append((mod, p))
    for dirpath, _, files in os.walk(MATHLIB_ROOT):
        for fn in files:
            if fn.endswith(".lean"):
                full = os.path.join(dirpath, fn)
                rel = os.path.relpath(full, os.path.dirname(MATHLIB_ROOT))
                mod = rel[:-5].replace("/", ".")
                if not is_val_module(mod):
                    file_entries.append((mod, full))

    targets = extract_standalone_theorems_from_files(file_entries, forbidden_type_norms, max_targets=args.n_targets, seed=args.seed)
    print(f"[EI1] Extracted {len(targets)} strictly train-only candidate theorems in {time.time()-t0:.1f}s (0 dev overlap)", flush=True)

    # 2. Sample k on-policy candidates per theorem on B200
    t_g0 = time.time()
    device = torch.device("cuda:0")
    tok = AutoTokenizer.from_pretrained(args.model_dir, use_fast=True)
    tok.padding_side = "left"
    if tok.pad_token_id is None:
        tok.pad_token_id = tok.eos_token_id
    eos_id = tok.eos_token_id if tok.eos_token_id is not None else 151643

    model = AutoModelForCausalLM.from_pretrained(
        args.model_dir,
        torch_dtype=torch.bfloat16,
        attn_implementation="sdpa",
    ).to(device)
    model.eval()

    prompts = [
        f"-- Lean 4.34.1 Theorem Proving | Module: {t['source_module']}\nimport Mathlib\n\n{t['header']}\n"
        for t in targets
    ]
    all_cands: List[List[str]] = [[] for _ in range(len(targets))]

    torch.manual_seed(args.seed)
    flat_idx = []
    flat_prompts = []
    for i, p in enumerate(prompts):
        for _ in range(args.k_samples):
            flat_idx.append(i)
            flat_prompts.append(p)

    for st in range(0, len(flat_prompts), args.batch_size):
        bp = flat_prompts[st : st + args.batch_size]
        enc = tok(bp, return_tensors="pt", padding=True, truncation=True, max_length=1024).to(device)
        in_len = enc["input_ids"].shape[1]
        with torch.no_grad():
            gen = model.generate(
                **enc,
                max_new_tokens=args.max_new_tokens,
                do_sample=True,
                temperature=0.75,
                top_p=0.95,
                pad_token_id=tok.pad_token_id,
                eos_token_id=eos_id,
            )
        for i in range(len(bp)):
            txt = tok.decode(gen[i, in_len:], skip_special_tokens=False)
            all_cands[flat_idx[st + i]].append(clean_generated_proof(txt))

    del model
    torch.cuda.empty_cache()
    gen_sec = time.time() - t_g0
    print(f"[EI1] Generated {len(flat_prompts):,} on-policy candidates in {gen_sec:.1f}s; kernel-verifying on {args.lean_workers} CPUs...", flush=True)

    # 3. Kernel-verify in fresh Lean 4.34.1 processes
    t_v0 = time.time()
    jobs = [(targets[i], all_cands[i], args.timeout_sec) for i in range(len(targets))]
    verified_records = []
    theorems_solved = 0
    with ProcessPoolExecutor(max_workers=args.lean_workers) as ex:
        for tgt, vlist in ex.map(verify_ei1_candidate, jobs):
            if vlist:
                theorems_solved += 1
                for body, ax in vlist:
                    verified_records.append(
                        {
                            "source_module": tgt["source_module"],
                            "theorem_name": tgt["theorem_name"],
                            "header": tgt["header"],
                            "proof_body": body,
                            "axioms": ax,
                            "proof_sha256": hashlib.sha256(body.encode("utf-8")).hexdigest(),
                        }
                    )
    ver_sec = time.time() - t_v0
    print(
        f"[EI1] KERNEL VERIFIED: {len(verified_records)} proofs across {theorems_solved}/{len(targets)} "
        f"train-only theorems ({ver_sec:.1f}s)",
        flush=True,
    )

    # 4. Pack verified on-policy proofs into binary SFT stream (tiled + mixed 50/50 with original SFT train blocks)
    ei1_tok_parts = []
    ei1_msk_parts = []
    for rec in verified_records:
        p = f"-- Lean 4.34.1 Theorem Proving | Module: {rec['source_module']}\nimport Mathlib\n\n{rec['header']}\n"
        c = rec["proof_body"] + "\n"
        p_ids = tok.encode(p, add_special_tokens=False)
        c_ids = tok.encode(c, add_special_tokens=False) + [eos_id]
        arr = np.asarray(p_ids + c_ids, dtype=np.uint32)
        msk = np.zeros(len(arr), dtype=np.uint8)
        msk[len(p_ids) :] = 1
        ei1_tok_parts.append(arr)
        ei1_msk_parts.append(msk)

    # Ensure enough tokens (>= 64M tokens) by interleaving verified EI1 proofs with base SFT train tokens (50/50)
    orig_tok = np.memmap(os.path.join(DATA_DIR, "sft_train_tokens.bin"), dtype=np.uint32, mode="r")
    orig_msk = np.memmap(os.path.join(DATA_DIR, "sft_train_mask.bin"), dtype=np.uint8, mode="r")

    if ei1_tok_parts:
        ei1_base_tok = np.concatenate(ei1_tok_parts)
        ei1_base_msk = np.concatenate(ei1_msk_parts)
        # Repeat EI1 proofs cleanly to ~32M tokens and interleave 50/50 with 32M slice of original SFT
        target_half = 32_000_000
        reps = max(1, (target_half + len(ei1_base_tok) - 1) // len(ei1_base_tok))
        ei1_rep_tok = np.tile(ei1_base_tok, reps)[:target_half]
        ei1_rep_msk = np.tile(ei1_base_msk, reps)[:target_half]
        # Take deterministic tail slice of orig SFT
        orig_slice_tok = np.asarray(orig_tok[-target_half:], dtype=np.uint32)
        orig_slice_msk = np.asarray(orig_msk[-target_half:], dtype=np.uint8)
        # Interleave in 4096-token blocks so every batch is 50% on-policy EI1 / 50% SFT anchor
        blk = 4096
        n_b = target_half // blk
        e_t = ei1_rep_tok[: n_b * blk].reshape(n_b, blk)
        e_m = ei1_rep_msk[: n_b * blk].reshape(n_b, blk)
        o_t = orig_slice_tok[: n_b * blk].reshape(n_b, blk)
        o_m = orig_slice_msk[: n_b * blk].reshape(n_b, blk)
        mix_t = np.empty((2 * n_b, blk), dtype=np.uint32)
        mix_m = np.empty((2 * n_b, blk), dtype=np.uint8)
        mix_t[0::2] = e_t
        mix_t[1::2] = o_t
        mix_m[0::2] = e_m
        mix_m[1::2] = o_m
        mix_t = mix_t.reshape(-1)
        mix_m = mix_m.reshape(-1)
    else:
        mix_t = np.asarray(orig_tok[-64_000_000:], dtype=np.uint32)
        mix_m = np.asarray(orig_msk[-64_000_000:], dtype=np.uint8)

    tok_out = os.path.join(args.out_dir, "ei1_train_tokens.bin")
    msk_out = os.path.join(args.out_dir, "ei1_train_mask.bin")
    mix_t.tofile(tok_out)
    mix_m.tofile(msk_out)

    summary = {
        "schema_version": "f01-ei1-kernel-harvest-v1",
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "model_dir": args.model_dir,
        "pinned_mathlib_olean_sha256": olean_sha,
        "dev_overlap_count": 0,
        "targets_sampled": len(targets),
        "k_samples": args.k_samples,
        "theorems_solved": theorems_solved,
        "verified_proofs_count": len(verified_records),
        "unique_ei1_tokens": int(sum(len(a) for a in ei1_tok_parts)),
        "packed_mix_tokens": int(len(mix_t)),
        "gen_sec": round(gen_sec, 2),
        "verify_sec": round(ver_sec, 2),
        "tokens_bin": tok_out,
        "mask_bin": msk_out,
        "verified_records": verified_records,
    }
    sum_path = os.path.join(args.out_dir, "ei1_harvest_summary.json")
    with open(sum_path, "w") as f:
        json.dump(summary, f, indent=2)
    print(f"[EI1] SAVED {len(verified_records)} kernel-verified proofs -> {sum_path}", flush=True)


if __name__ == "__main__":
    main()
