#!/usr/bin/env python3
"""
F01-QWEN15B-LEAN4-HEAVY — Phase 0: 100% Decontaminated Lean 4.34.1 Corpus Builder.

Builds packed uint32 token datasets for:
  1. Full 28-Layer Causal LM Continual Pretraining (CPT):
     - cpt_train.bin, cpt_val_oai.bin, cpt_val_mathlib.bin
  2. Full 28-Layer Prompt-Masked Proof-Generation SFT (SFT):
     - sft_train_tokens.bin, sft_train_mask.bin (uint8, 1=supervised proof token)
     - sft_val_tokens.bin, sft_val_mask.bin

Decontamination Guarantee (Fail-Closed):
  - OpenAI-Math OAI modules are ONLY included if:
      (a) reachable in the static import closure of an ALLOWED train-split challenge
          (proposed_split == 'train', non-empty component_id, disjoint from Train-B,
           p2_dev_26, p2_confirm_27, EV3, development, public_test, sealed_test), AND
      (b) NOT reachable in the static import closure of ANY forbidden/held-out challenge,
          AND NOT in exclusive_dev_module_allowlist.json,
          AND NOT matching any CRLF-registered Train-B/EV3 file.
  - Mathlib 4 (v4.34.1 pinned library) is included as public standard library source.
  - Zero access to any protected DM-C04 / frozen-eval path.
"""

import hashlib
import json
import os
import re
import sys
import time
from collections import Counter, defaultdict, deque
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Dict, List, Set, Tuple

import numpy as np
from transformers import AutoTokenizer

REPO_ROOT = "/mnt/rsi-lab/work/repos/openai-math"
LEAN_ROOT = os.path.join(REPO_ROOT, "lean")
OAI_ROOT = os.path.join(LEAN_ROOT, "OAI")
CC_DIR = os.path.join(LEAN_ROOT, "ComparatorChallenges")
MATHLIB_ROOT = "/opt/research_cache/oai_kernel_v4341/.lake/packages/mathlib/Mathlib"
MODEL_DIR = "/mnt/rsi-lab/models/Qwen2.5-1.5B"

OWNER_PLAN_PATH = "/mnt/rsi-lab/work/ai-research-lab/state/full_corpus_v952/owner_plan.v6.json"
TRAIN_B_PATH = "/mnt/rsi-lab/work/ai-research-lab/state/g1_v952/g2_train_b_frozen_manifest.json"
P2_SPLIT_PATH = "/mnt/rsi-lab/work/path2_pilot/path2_component_split_manifest.json"
P2_V3_ALLOW_PATH = "/mnt/rsi-lab/work/path2_pilot/pilot_v3/exclusive_dev_module_allowlist.json"
CRLF_G2_DIR = "/mnt/rsi-lab/cache/openai-math-g2-crlf/lean"

OUT_DIR = "/mnt/rsi-lab/work/f01_heavy_train/data"
MANIFEST_PATH = "/mnt/rsi-lab/work/f01_heavy_train/dataset_manifest.json"

IMP_RE = re.compile(r"^\s*(?:public\s+)?import\s+([A-Za-z0-9_.'-]+)", re.M)
HEADER_LINE_RE = re.compile(r"^\s*(?:public\s+)?(?:import|open|set_option|universe|variable)\b")
DECL_START_RE = re.compile(
    r"^(?:@\[[^\]]*\]\s*)*(?:private\s+|protected\s+|noncomputable\s+)*(?:theorem|lemma)\s+([A-Za-z_][A-Za-z0-9_'.]*)\b",
    re.M,
)

# Worker globals for fast tokenization
_TOKENIZER = None
_EOS_ID = None


def _init_tok_worker(model_dir: str):
    global _TOKENIZER, _EOS_ID
    _TOKENIZER = AutoTokenizer.from_pretrained(model_dir, use_fast=True)
    _EOS_ID = _TOKENIZER.eos_token_id
    if _EOS_ID is None:
        _EOS_ID = 151643


def _scan_imports_batch(items: List[Tuple[str, str]]) -> List[Tuple[str, List[str]]]:
    out = []
    for mod, path in items:
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as f:
                txt = f.read()
            imps = [m for m in IMP_RE.findall(txt) if m.startswith("OAI.") or m.startswith("ComparatorChallenges.")]
            out.append((mod, imps))
        except Exception:
            out.append((mod, []))
    return out


def _sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(1 << 20)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def _extract_sft_pairs(mod_name: str, text: str, is_mathlib: bool) -> List[Tuple[str, str]]:
    """
    Extract clean (prompt, proof_completion) pairs from a Lean 4.34.1 file.
    Only keeps top-level theorem/lemma declarations with explicit `:= by\n` tactic proofs
    and excludes sorry / admit / native_decide / axiom shortcuts.
    """
    lines = text.splitlines(keepends=True)
    n = len(lines)
    if n == 0:
        return []

    # Collect file header imports & open statements (up to 40 lines)
    header_lines = []
    for ln in lines[:120]:
        s = ln.strip()
        if s.startswith("import ") or s.startswith("public import ") or s.startswith("open "):
            header_lines.append(ln)
            if len(header_lines) >= 35:
                break
    header_block = "".join(header_lines).strip()
    if is_mathlib:
        clean_header = "import Mathlib"
    elif header_block:
        clean_header = header_block
    else:
        clean_header = "import Mathlib"

    # Find top-level declaration boundaries (column 0 keywords)
    top_decl_pat = re.compile(
        r"^(?:@\[|private\s+|protected\s+|noncomputable\s+|local\s+|scoped\s+)?"
        r"(?:theorem|lemma|def|abbrev|structure|class|inductive|instance|example|axiom|section|end|namespace|#)\b"
    )
    thm_pat = re.compile(
        r"^(?:(?:private|protected|noncomputable)\s+)*(?:theorem|lemma)\s+([A-Za-z_][A-Za-z0-9_'.]*)\b"
    )

    # Track declaration spans
    decl_starts = []
    for i, ln in enumerate(lines):
        if ln and not ln[0].isspace() and top_decl_pat.match(ln):
            decl_starts.append(i)
    decl_starts.append(n)

    pairs: List[Tuple[str, str]] = []
    for idx in range(len(decl_starts) - 1):
        start_i = decl_starts[idx]
        end_i = decl_starts[idx + 1]
        # Skip attribute-only lines preceding theorem/lemma
        head_i = start_i
        while head_i < end_i and lines[head_i].lstrip().startswith("@["):
            head_i += 1
        if head_i >= end_i:
            continue
        m = thm_pat.match(lines[head_i])
        if not m:
            continue

        block = "".join(lines[start_i:end_i])
        # Find `:= by` marker
        by_match = re.search(r":=\s*by\b[^\n]*\n", block)
        if not by_match:
            continue

        stmt_part = block[: by_match.end()]
        proof_part = block[by_match.end() :].rstrip()

        # Trim trailing comments / blank / end namespace lines from proof_part
        p_lines = proof_part.splitlines()
        while p_lines and (
            p_lines[-1].strip() == ""
            or p_lines[-1].strip().startswith("--")
            or p_lines[-1].strip().startswith("/-")
            or p_lines[-1].strip().startswith("end ")
            or p_lines[-1].strip() == "end"
        ):
            p_lines.pop()
        if not p_lines:
            continue
        proof_clean = "\n".join(p_lines) + "\n"

        # Quality & soundness filters
        if len(proof_clean.strip()) < 8 or len(proof_clean) > 6000:
            continue
        if len(stmt_part) > 3500:
            continue
        if re.search(r"\b(?:sorry|admit|native_decide|sorryAx)\b", proof_clean):
            continue

        # Local context (preceding up to ~1200 chars, skipping imports)
        ctx_start = max(0, start_i - 25)
        ctx_lines = [ln for ln in lines[ctx_start:start_i] if not ln.lstrip().startswith("import ")]
        local_ctx = "".join(ctx_lines)[-1200:].strip()

        if local_ctx:
            prompt = (
                f"-- Lean 4.34.1 Theorem Proving | Module: {mod_name}\n"
                f"{clean_header}\n\n"
                f"{local_ctx}\n\n"
                f"{stmt_part}"
            )
        else:
            prompt = (
                f"-- Lean 4.34.1 Theorem Proving | Module: {mod_name}\n"
                f"{clean_header}\n\n"
                f"{stmt_part}"
            )

        pairs.append((prompt, proof_clean))

    return pairs


def _tokenize_files_batch(
    batch: List[Tuple[str, str, bool]]
) -> Tuple[List[int], List[Tuple[List[int], List[int]]], int, int]:
    """
    batch entries: (mod_name, file_path, is_mathlib)
    Returns:
      cpt_tokens: flat list of token ids with EOS delimiters
      sft_items: list of (prompt_ids, completion_ids_with_eos)
      n_files_ok: int
      n_bytes: int
    """
    global _TOKENIZER, _EOS_ID
    cpt_tokens: List[int] = []
    sft_items: List[Tuple[List[int], List[int]]] = []
    n_ok = 0
    n_bytes = 0

    for mod_name, fpath, is_mathlib in batch:
        try:
            with open(fpath, "r", encoding="utf-8", errors="replace") as f:
                txt = f.read()
        except Exception:
            continue
        if not txt.strip():
            continue
        n_ok += 1
        n_bytes += len(txt.encode("utf-8", errors="ignore"))

        doc = f"-- module: {mod_name}\n{txt}"
        ids = _TOKENIZER.encode(doc, add_special_tokens=False)
        cpt_tokens.extend(ids)
        cpt_tokens.append(_EOS_ID)

        pairs = _extract_sft_pairs(mod_name, txt, is_mathlib)
        for prompt, proof in pairs:
            p_ids = _TOKENIZER.encode(prompt, add_special_tokens=False)
            c_ids = _TOKENIZER.encode(proof, add_special_tokens=False)
            c_ids.append(_EOS_ID)
            if len(c_ids) < 3 or len(p_ids) + len(c_ids) > 4096:
                continue
            sft_items.append((p_ids, c_ids))

    return cpt_tokens, sft_items, n_ok, n_bytes


def main():
    t0 = time.time()
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(os.path.dirname(MANIFEST_PATH), exist_ok=True)

    print("=== [PHASE 0] F01-QWEN15B-LEAN4-HEAVY: DECONTAMINATED CORPUS BUILDER ===", flush=True)

    with open(OWNER_PLAN_PATH) as f:
        op = json.load(f)
    with open(TRAIN_B_PATH) as f:
        tb = json.load(f)
    with open(P2_SPLIT_PATH) as f:
        p2 = json.load(f)
    with open(P2_V3_ALLOW_PATH) as f:
        p2_v3 = json.load(f)

    # 1. Map families -> component_id
    fam_to_comp: Dict[str, str] = {}
    for comp in op["family_components"]:
        cid = comp["component_id"]
        for fid in comp.get("families", []):
            fam_to_comp[str(fid)] = cid

    def get_comp_ids(ch_entry: dict) -> Set[str]:
        return {fam_to_comp[str(fid)] for fid in ch_entry.get("family_ids", []) if str(fid) in fam_to_comp}

    tb_comps = set(tb["train_b_components"])
    tb_challs = set(tb["train_b_frozen_challenges"])
    p2_dev_comps = {c["component_id"] for c in p2["dev_pilot_challenges"]}
    p2_conf_comps = {c["component_id"] for c in p2["confirm_heldout_challenges"]}
    p2_dev_challs = {c["challenge_id"] for c in p2["dev_pilot_challenges"]}
    p2_conf_challs = {c["challenge_id"] for c in p2["confirm_heldout_challenges"]}
    p2_v3_dev_mods: Set[str] = set()
    for mlist in p2_v3["exclusive_modules_by_component"].values():
        p2_v3_dev_mods.update(mlist)

    # Also collect all 40 CRLF-registered Train-B + EV3 files as hard-forbidden modules
    crlf_registered_mods: Set[str] = set()
    if os.path.isdir(CRLF_G2_DIR):
        for dirpath, _, files in os.walk(CRLF_G2_DIR):
            for fn in files:
                if fn.endswith(".lean"):
                    full = os.path.join(dirpath, fn)
                    rel = os.path.relpath(full, CRLF_G2_DIR)
                    mod = rel[:-5].replace("/", ".")
                    crlf_registered_mods.add(mod)

    forbidden_comps = tb_comps | p2_dev_comps | p2_conf_comps
    forbidden_challs = tb_challs | p2_dev_challs | p2_conf_challs | {"ElementaryPositivity"}

    # 2. Index all OAI/*.lean and ComparatorChallenges/*.lean files
    mod_to_path: Dict[str, str] = {}
    for base in (OAI_ROOT, CC_DIR):
        for dirpath, _, files in os.walk(base):
            for fn in files:
                if fn.endswith(".lean"):
                    full = os.path.join(dirpath, fn)
                    rel = os.path.relpath(full, LEAN_ROOT)
                    mod = rel[:-5].replace("/", ".")
                    mod_to_path[mod] = full

    print(f"Indexed {len(mod_to_path):,} Lean modules under OAI + ComparatorChallenges ({time.time()-t0:.1f}s)", flush=True)

    # Parallel import scan across 28 workers
    items = list(mod_to_path.items())
    n_workers = min(28, os.cpu_count() or 8)
    chunk_sz = max(1, (len(items) + n_workers * 4 - 1) // (n_workers * 4))
    batches = [items[i : i + chunk_sz] for i in range(0, len(items), chunk_sz)]
    imports_map: Dict[str, List[str]] = {}
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        for res in ex.map(_scan_imports_batch, batches):
            for mod, imps in res:
                imports_map[mod] = imps

    print(f"Scanned static import graph for {len(imports_map):,} modules ({time.time()-t0:.1f}s)", flush=True)

    # 3. Partition challenges into ALLOWED_TRAIN vs FORBIDDEN
    op_by_id = {c["challenge_id"]: c for c in op["challenges"]}
    cc_jsons = sorted(fn for fn in os.listdir(CC_DIR) if fn.endswith(".json"))

    allowed_challs: List[str] = []
    forbidden_chall_list: List[str] = []
    forbidden_reasons = Counter()

    def compute_closure(roots: Set[str]) -> Set[str]:
        vis: Set[str] = set()
        q = deque(roots)
        while q:
            m = q.popleft()
            if m in vis:
                continue
            vis.add(m)
            for nxt in imports_map.get(m, ()):
                if nxt not in vis:
                    q.append(nxt)
        return {m for m in vis if m.startswith("OAI.") and m in mod_to_path}

    allowed_roots: Set[str] = set()
    forbidden_roots: Set[str] = set()
    allowed_comp_ids: Set[str] = set()
    challenge_to_comp: Dict[str, str] = {}

    for fn in cc_jsons:
        cid = fn[:-5]
        with open(os.path.join(CC_DIR, fn)) as f:
            cj = json.load(f)
        roots = set()
        for k in ("challenge_module", "solution_module", "problem_module", "module"):
            v = cj.get(k)
            if isinstance(v, str) and (v.startswith("OAI.") or v.startswith("ComparatorChallenges.")):
                roots.add(v)
        op_entry = op_by_id.get(cid)
        if op_entry is None:
            forbidden_chall_list.append(cid)
            forbidden_reasons["not_in_owner_plan"] += 1
            forbidden_roots.update(roots)
            continue

        sp = op_entry.get("proposed_split")
        cids = get_comp_ids(op_entry)
        if sp != "train":
            forbidden_chall_list.append(cid)
            forbidden_reasons[f"split_{sp}"] += 1
            forbidden_roots.update(roots)
        elif cid in forbidden_challs:
            forbidden_chall_list.append(cid)
            forbidden_reasons["explicit_forbidden_challenge"] += 1
            forbidden_roots.update(roots)
        elif not cids:
            forbidden_chall_list.append(cid)
            forbidden_reasons["empty_component_id"] += 1
            forbidden_roots.update(roots)
        elif not cids.isdisjoint(forbidden_comps):
            forbidden_chall_list.append(cid)
            if not cids.isdisjoint(tb_comps):
                forbidden_reasons["train_b_component"] += 1
            elif not cids.isdisjoint(p2_dev_comps):
                forbidden_reasons["p2_dev_26_component"] += 1
            elif not cids.isdisjoint(p2_conf_comps):
                forbidden_reasons["p2_confirm_27_component"] += 1
            else:
                forbidden_reasons["other_forbidden_component"] += 1
            forbidden_roots.update(roots)
        else:
            allowed_challs.append(cid)
            allowed_roots.update(roots)
            allowed_comp_ids.update(cids)
            challenge_to_comp[cid] = sorted(cids)[0]

    # Add crlf_registered_mods into forbidden_roots (covers all 27 Train-B + 15 EV3 files!)
    forbidden_roots.update(crlf_registered_mods)

    allowed_closure = compute_closure(allowed_roots)
    forbidden_closure = compute_closure(forbidden_roots)
    # Extra belt-and-suspenders: subtract exclusive_dev_module_allowlist and CRLF modules
    total_forbidden_mods = forbidden_closure | p2_v3_dev_mods | {m for m in crlf_registered_mods if m.startswith("OAI.")}

    clean_oai_mods = sorted(allowed_closure - total_forbidden_mods)

    # FAIL-CLOSED DECONTAMINATION ASSERTIONS
    assert len(clean_oai_mods) > 50000, f"Unexpectedly small clean OAI set: {len(clean_oai_mods)}"
    assert len(set(clean_oai_mods) & total_forbidden_mods) == 0, "CONTAMINATION: overlap with forbidden closure!"
    assert len(set(clean_oai_mods) & p2_v3_dev_mods) == 0, "CONTAMINATION: overlap with p2_v3 exclusive dev!"
    assert len(set(clean_oai_mods) & crlf_registered_mods) == 0, "CONTAMINATION: overlap with Train-B/EV3!"
    assert len(allowed_comp_ids & forbidden_comps) == 0, "CONTAMINATION: component overlap!"

    print(
        f"DECONTAMINATION VERIFIED (0 OVERLAP):\n"
        f"  Allowed train challenges: {len(allowed_challs)} ({len(allowed_comp_ids)} distinct components)\n"
        f"  Forbidden challenges:     {len(forbidden_chall_list)} ({dict(forbidden_reasons)})\n"
        f"  Allowed OAI closure:      {len(allowed_closure):,} modules\n"
        f"  Forbidden OAI closure:    {len(total_forbidden_mods):,} modules\n"
        f"  CLEAN OAI MODULES KEPT:   {len(clean_oai_mods):,} modules",
        flush=True,
    )

    # 4. Enumerate pinned Mathlib 4 (v4.34.1) modules
    mathlib_mods: List[Tuple[str, str]] = []
    for dirpath, _, files in os.walk(MATHLIB_ROOT):
        for fn in files:
            if fn.endswith(".lean"):
                full = os.path.join(dirpath, fn)
                rel = os.path.relpath(full, os.path.dirname(MATHLIB_ROOT))
                mod = rel[:-5].replace("/", ".")
                mathlib_mods.append((mod, full))
    mathlib_mods.sort()
    print(f"Pinned Mathlib 4 (v4.34.1) modules: {len(mathlib_mods):,}", flush=True)

    # 5. Deterministic 99% train / 1% val split by SHA-256 of top-3 module prefix (prevents near-dup leakage into val)
    def is_val_module(mod: str) -> bool:
        parts = mod.split(".")
        grp = ".".join(parts[:3]) if len(parts) >= 3 else mod
        hv = int(hashlib.sha256(grp.encode("utf-8")).hexdigest()[:8], 16)
        return (hv % 100) == 0

    oai_train_items: List[Tuple[str, str, bool]] = []
    oai_val_items: List[Tuple[str, str, bool]] = []
    for mod in clean_oai_mods:
        item = (mod, mod_to_path[mod], False)
        if is_val_module(mod):
            oai_val_items.append(item)
        else:
            oai_train_items.append(item)

    ml_train_items: List[Tuple[str, str, bool]] = []
    ml_val_items: List[Tuple[str, str, bool]] = []
    for mod, full in mathlib_mods:
        item = (mod, full, True)
        if is_val_module(mod):
            ml_val_items.append(item)
        else:
            ml_train_items.append(item)

    print(
        f"Split counts -> OAI train={len(oai_train_items):,}, OAI val={len(oai_val_items):,} | "
        f"Mathlib train={len(ml_train_items):,}, Mathlib val={len(ml_val_items):,}",
        flush=True,
    )

    # 6. Parallel tokenization & SFT pair extraction (28 workers)
    def process_split(name: str, item_list: List[Tuple[str, str, bool]]):
        t_s = time.time()
        rng = np.random.default_rng(42)
        perm = rng.permutation(len(item_list))
        shuffled = [item_list[i] for i in perm]
        b_sz = max(1, (len(shuffled) + n_workers * 8 - 1) // (n_workers * 8))
        chunks = [shuffled[i : i + b_sz] for i in range(0, len(shuffled), b_sz)]

        cpt_chunks: List[np.ndarray] = []
        sft_all: List[Tuple[List[int], List[int]]] = []
        total_ok = 0
        total_bytes = 0
        with ProcessPoolExecutor(max_workers=n_workers, initializer=_init_tok_worker, initargs=(MODEL_DIR,)) as ex:
            for c_toks, s_items, n_ok, n_b in ex.map(_tokenize_files_batch, chunks):
                if c_toks:
                    cpt_chunks.append(np.asarray(c_toks, dtype=np.uint32))
                sft_all.extend(s_items)
                total_ok += n_ok
                total_bytes += n_b
        cpt_arr = np.concatenate(cpt_chunks) if cpt_chunks else np.zeros((0,), dtype=np.uint32)
        print(
            f"  [{name}] files={total_ok:,}, bytes={total_bytes/1e6:.1f} MB, "
            f"cpt_tokens={len(cpt_arr):,}, sft_pairs={len(sft_all):,} ({time.time()-t_s:.1f}s)",
            flush=True,
        )
        return cpt_arr, sft_all, total_ok, total_bytes

    oai_tr_cpt, oai_tr_sft, oai_tr_f, oai_tr_b = process_split("OAI_TRAIN", oai_train_items)
    oai_va_cpt, oai_va_sft, oai_va_f, oai_va_b = process_split("OAI_VAL", oai_val_items)
    ml_tr_cpt, ml_tr_sft, ml_tr_f, ml_tr_b = process_split("MATHLIB_TRAIN", ml_train_items)
    ml_va_cpt, ml_va_sft, ml_va_f, ml_va_b = process_split("MATHLIB_VAL", ml_val_items)

    # 7. Write CPT binary shards (Mathlib upweighted 2x in CPT train so standard library is strongly represented)
    # Interleave Mathlib chunks across CPT train so every epoch sees uniform mixture
    n_blocks = 32
    oai_splits = np.array_split(oai_tr_cpt, n_blocks)
    ml_splits_1 = np.array_split(ml_tr_cpt, n_blocks)
    ml_splits_2 = np.array_split(ml_tr_cpt, n_blocks)
    interleaved = []
    for i in range(n_blocks):
        interleaved.append(oai_splits[i])
        interleaved.append(ml_splits_1[i])
        interleaved.append(ml_splits_2[(i + 16) % n_blocks])
    cpt_train_arr = np.concatenate(interleaved)

    cpt_train_path = os.path.join(OUT_DIR, "cpt_train.bin")
    cpt_val_oai_path = os.path.join(OUT_DIR, "cpt_val_oai.bin")
    cpt_val_ml_path = os.path.join(OUT_DIR, "cpt_val_mathlib.bin")
    cpt_train_arr.tofile(cpt_train_path)
    oai_va_cpt.tofile(cpt_val_oai_path)
    ml_va_cpt.tofile(cpt_val_ml_path)

    # 8. Pack SFT pairs into contiguous token + mask arrays (Mathlib SFT pairs upweighted 2x in train)
    def write_sft_packed(prefix: str, pairs_list: List[Tuple[List[int], List[int]]]):
        rng = np.random.default_rng(1337)
        order = rng.permutation(len(pairs_list))
        tok_parts = []
        msk_parts = []
        sup_tokens = 0
        tot_tokens = 0
        for idx in order:
            p_ids, c_ids = pairs_list[idx]
            toks = np.asarray(p_ids + c_ids, dtype=np.uint32)
            msk = np.zeros(len(toks), dtype=np.uint8)
            msk[len(p_ids) :] = 1
            tok_parts.append(toks)
            msk_parts.append(msk)
            sup_tokens += len(c_ids)
            tot_tokens += len(toks)
        tok_arr = np.concatenate(tok_parts) if tok_parts else np.zeros((0,), dtype=np.uint32)
        msk_arr = np.concatenate(msk_parts) if msk_parts else np.zeros((0,), dtype=np.uint8)
        tp = os.path.join(OUT_DIR, f"{prefix}_tokens.bin")
        mp = os.path.join(OUT_DIR, f"{prefix}_mask.bin")
        tok_arr.tofile(tp)
        msk_arr.tofile(mp)
        return tp, mp, len(pairs_list), tot_tokens, sup_tokens

    sft_train_pairs = oai_tr_sft + ml_tr_sft + ml_tr_sft
    sft_val_pairs = oai_va_sft + ml_va_sft
    sft_tr_tp, sft_tr_mp, sft_tr_n, sft_tr_tot, sft_tr_sup = write_sft_packed("sft_train", sft_train_pairs)
    sft_va_tp, sft_va_mp, sft_va_n, sft_va_tot, sft_va_sup = write_sft_packed("sft_val", sft_val_pairs)

    # Save exact list of allowed clean OAI modules for independent Astra audit
    clean_mod_list_path = os.path.join(OUT_DIR, "clean_oai_modules_allowlist.json")
    with open(clean_mod_list_path, "w") as f:
        json.dump(
            {
                "allowed_train_challenges": sorted(allowed_challs),
                "allowed_component_ids": sorted(allowed_comp_ids),
                "clean_oai_modules_count": len(clean_oai_mods),
                "clean_oai_modules": clean_oai_mods,
            },
            f,
            indent=2,
        )

    manifest = {
        "schema_version": "f01-qwen15b-lean4-heavy-dataset-v1",
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "elapsed_sec": round(time.time() - t0, 2),
        "tokenizer_dir": MODEL_DIR,
        "openai_math_commit": "231fff3d84657fd4e36282e32c099d048bbe6b68",
        "mathlib_source": MATHLIB_ROOT,
        "decontamination_verified": {
            "overlap_with_forbidden_closure": 0,
            "overlap_with_p2_v3_exclusive_dev": 0,
            "overlap_with_train_b_and_ev3_crlf": 0,
            "overlap_with_forbidden_components": 0,
            "dm_c04_frozen_accessed": False,
            "allowed_train_challenges_count": len(allowed_challs),
            "allowed_components_count": len(allowed_comp_ids),
            "forbidden_challenges_count": len(forbidden_chall_list),
            "forbidden_reasons": dict(forbidden_reasons),
            "clean_oai_modules_kept": len(clean_oai_mods),
            "forbidden_oai_modules_excluded": len(total_forbidden_mods),
        },
        "cpt": {
            "unique_oai_train_tokens": int(len(oai_tr_cpt)),
            "unique_mathlib_train_tokens": int(len(ml_tr_cpt)),
            "unique_total_train_tokens": int(len(oai_tr_cpt) + len(ml_tr_cpt)),
            "cpt_train_tokens_with_2x_mathlib": int(len(cpt_train_arr)),
            "cpt_val_oai_tokens": int(len(oai_va_cpt)),
            "cpt_val_mathlib_tokens": int(len(ml_va_cpt)),
            "files": {
                "cpt_train": {"path": cpt_train_path, "sha256": _sha256_file(cpt_train_path)},
                "cpt_val_oai": {"path": cpt_val_oai_path, "sha256": _sha256_file(cpt_val_oai_path)},
                "cpt_val_mathlib": {"path": cpt_val_ml_path, "sha256": _sha256_file(cpt_val_ml_path)},
            },
        },
        "sft": {
            "unique_oai_train_pairs": len(oai_tr_sft),
            "unique_mathlib_train_pairs": len(ml_tr_sft),
            "sft_train_pairs_with_2x_mathlib": sft_tr_n,
            "sft_train_total_tokens": sft_tr_tot,
            "sft_train_supervised_proof_tokens": sft_tr_sup,
            "sft_val_pairs": sft_va_n,
            "sft_val_total_tokens": sft_va_tot,
            "sft_val_supervised_proof_tokens": sft_va_sup,
            "files": {
                "sft_train_tokens": {"path": sft_tr_tp, "sha256": _sha256_file(sft_tr_tp)},
                "sft_train_mask": {"path": sft_tr_mp, "sha256": _sha256_file(sft_tr_mp)},
                "sft_val_tokens": {"path": sft_va_tp, "sha256": _sha256_file(sft_va_tp)},
                "sft_val_mask": {"path": sft_va_mp, "sha256": _sha256_file(sft_va_mp)},
            },
        },
        "clean_oai_allowlist_sha256": _sha256_file(clean_mod_list_path),
    }

    with open(MANIFEST_PATH, "w") as f:
        json.dump(manifest, f, indent=2)

    print("\n=== PHASE 0 COMPLETE ===", flush=True)
    print(json.dumps({k: v for k, v in manifest.items() if k != "files"}, indent=2), flush=True)


if __name__ == "__main__":
    main()
