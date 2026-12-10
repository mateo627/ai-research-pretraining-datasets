#!/usr/bin/env python3
"""
Astra-Hardened Multi-Source Lean 4.34.1 Mega-Cache Builder v2 (CPU-only, zero GPU).

Applies EVERY critical fix from Wave 11 (Astra xhigh + Opus 5.5 xhigh):
  1. `internlm/Lean-Workbook`: STRICTLY `status == 'proved'` (eliminates the 59/317 `disproved` false theorems!).
  2. `STP_Lean_0320`: EXCLUDED (Astra caught 95/244 miniF2F-v2s test headers via valid/test swap!).
  3. Full blocklist: ALL 488 miniF2F (valid+test) + ProofNet-Verified + PutnamBench (when reachable) +
     all327 + p2_v3_exclusive_dev (both theorem names AND normalized + alpha-canonical goal strings!).
  4. `robertboy18/Nemotron-Math-Proofs-Lean-v4.34.1`: strictly `{Classical.choice, Quot.sound, propext}`,
     capped stream (no 300K HTTP hang!).
  5. `m-a-p/FineLeanCorpus`: strictly `difficulty in {1, 2}` (highest 1.5B yield!), dropping Omni-MATH / Multi-Source.
  6. `Goedel-LM/RL_dataset_V2`: short standalone prompts, locally Lean 4.34.1 preflighted + vacuity-screened.
  7. Atomic save after EVERY source to `preflighted_mega_cache_v2_astra_clean.json`.
"""

from __future__ import annotations

import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor
from typing import Dict, List, Set, Tuple

from datasets import load_dataset

sys.path.insert(0, "/mnt/rsi-lab/work/f01_heavy_train")
import run_f01_ei1_harvest_v2 as ei
import preflight_ei1_lean_workbook_cpu as wb

OUT_PATH = pathlib.Path("/mnt/rsi-lab/work/f01_heavy_train/ei1_data_v2/preflighted_mega_cache_v2_astra_clean.json")


def alpha_canon(s: str) -> str:
    """Alpha-invariant skeleton: normalizes whitespace & maps single-letter bound variables to _v."""
    s = re.sub(r"\s+", " ", s.strip())
    s = re.sub(r"\b[a-z]\b", "_v", s)
    return s


def load_strict_blocklists() -> Tuple[Set[str], Set[str], Set[str]]:
    """Returns (forbidden_norm_goals, forbidden_alpha_goals, forbidden_names).
    NOTE: Superseded for Apache-2.0/MIT-only RSI harvesting by `build_ei1_mega_apache_cache_cpu.py`.
    Fails closed if local Wave 1.5 miniF2F/ProofNet eval files are absent or parse 0 goals.
    """
    forb_norm = set(wb.load_forbidden_goals(require_eval_files=True))
    if not forb_norm:
        raise RuntimeError("Strict decontamination blocklist is empty; refusing to build cache")
    forb_alpha = {alpha_canon(g) for g in forb_norm}
    forb_names: Set[str] = set()

    # Add ALL 488 miniF2F (both valid AND test!) from Tonic/MiniF2F (or HF miniF2F) + PutnamBench!
    for repo, splits in [
        ("Tonic/MiniF2F", ["train", "validation", "test"]),
        ("cat-searcher/minif2f-lean4", ["validation", "test"]),
    ]:
        for sp in splits:
            try:
                ds = load_dataset(repo, split=sp, streaming=True)
                for r in ds:
                    nm = r.get("name") or r.get("id") or ""
                    if nm:
                        forb_names.add(str(nm).strip().lower())
                    for k in ("formal_statement", "statement", "lean4_statement"):
                        if r.get(k):
                            g = wb.extract_goal_norm(str(r[k]))
                            forb_norm.add(g)
                            forb_alpha.add(alpha_canon(g))
            except Exception:
                pass
    # Also add PutnamBench problem names/statements if cached/reachable
    try:
        ds_p = load_dataset("amitayusht/PutnamBench", split="train", streaming=True)
        for r in ds_p:
            nm = r.get("name") or r.get("problem_name") or ""
            if nm:
                forb_names.add(str(nm).strip().lower())
            for k in ("lean4_statement", "formal_statement", "statement"):
                if r.get(k):
                    g = wb.extract_goal_norm(str(r[k]))
                    forb_norm.add(g)
                    forb_alpha.add(alpha_canon(g))
    except Exception:
        pass
    return forb_norm, forb_alpha, forb_names


def apply_lean4341_shims(hdr: str) -> str:
    """Safe, meaning-preserving Lean 4.34.1 statement shims (Opus 5.5 S1-S3)."""
    hdr = re.sub(r"∑\s+([A-Za-z0-9_']+?)\s+in\s+", r"∑ \1 ∈ ", hdr)
    hdr = re.sub(r"∏\s+([A-Za-z0-9_']+?)\s+in\s+", r"∏ \1 ∈ ", hdr)
    hdr = hdr.replace("Nat.factors ", "Nat.primeFactorsList ")
    return hdr


def clean_standalone_header(raw_code: str, source_tag: str, fallback_name: str) -> dict | None:
    txt = raw_code.strip()
    if not txt or len(txt) > 1100:
        return None
    if re.search(r"^\s*(def|structure|inductive|class|abbrev|instance|axiom|opaque)\b", txt, re.M):
        return None
    m = re.search(r"((?:theorem|lemma)\s+[A-Za-z0-9_']+\b.*?:\s*.*?:=\s*by)\b", txt, re.S)
    if not m:
        return None
    hdr = apply_lean4341_shims(m.group(1).strip())
    if len(hdr) > 380 or "sorry" in hdr or "admit" in hdr or "native_decide" in hdr:
        return None
    prefix = txt[: m.start()]
    opens = [
        ln.strip()
        for ln in prefix.splitlines()
        if ln.strip().startswith("open ") and "OAI" not in ln and len(ln.strip()) < 100
    ]
    if not opens:
        opens = ["open BigOperators Real Nat Topology Rat"]
    tname_m = re.match(r"^(?:theorem|lemma)\s+([A-Za-z0-9_']+)", hdr)
    tname = tname_m.group(1) if tname_m else fallback_name
    gnorm = wb.extract_goal_norm(hdr)
    return {
        "source_module": source_tag,
        "theorem_name": tname,
        "header": hdr,
        "open_lines": opens,
        "type_norm": gnorm,
        "alpha_norm": alpha_canon(gnorm),
    }


def pf_batch(items: List[dict]) -> List[dict]:
    if not items:
        return []
    blocks = []
    for i, it in enumerate(items):
        op = "\n".join(it["open_lines"])
        hdr = re.sub(r"^(?:theorem|lemma)\s+[A-Za-z0-9_']+", f"theorem mc2_pf_{i}", it["header"], count=1)
        blocks.append(f"section\n{op}\n{hdr}\n  sorry\nend\n")
    src = "import Mathlib\nset_option autoImplicit false\n" + "\n".join(blocks)
    with tempfile.NamedTemporaryFile("w", suffix=".lean", dir="/tmp", delete=False) as tf:
        tf.write(src)
        tf_path = tf.name
    try:
        p = subprocess.run(
            [str(ei.LEAN_BIN), tf_path],
            cwd=str(ei.OAI_CACHE_ROOT),
            env=ei.get_offline_lean_env(),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=35,
        )
        if p.returncode == 0:
            return items
        if len(items) == 1:
            return []
        mid = len(items) // 2
        return pf_batch(items[:mid]) + pf_batch(items[mid:])
    except Exception:
        if len(items) == 1:
            return []
        mid = len(items) // 2
        return pf_batch(items[:mid]) + pf_batch(items[mid:])
    finally:
        try:
            os.unlink(tf_path)
        except OSError:
            pass


def is_vacuous_batch(items: List[dict]) -> List[dict]:
    keep: List[dict] = []
    for it in items:
        body = re.sub(r":=\s*by\s*$", "", it["header"]).rstrip()
        depth, colon_idx = 0, -1
        for idx, ch in enumerate(body):
            if ch in "([{":
                depth += 1
            elif ch in ")]}":
                depth -= 1
            elif ch == ":" and depth == 0:
                colon_idx = idx
        if colon_idx < 0:
            keep.append(it)
            continue
        vac_hdr = body[:colon_idx] + " : False := by"
        op = "\n".join(it["open_lines"])
        src = f"import Mathlib\n{op}\n{vac_hdr}\n  first | omega | linarith | nlinarith | norm_num | simp\n"
        with tempfile.NamedTemporaryFile("w", suffix=".lean", dir="/tmp", delete=False) as tf:
            tf.write(src)
            tf_path = tf.name
        try:
            p = subprocess.run(
                [str(ei.LEAN_BIN), tf_path],
                cwd=str(ei.OAI_CACHE_ROOT),
                env=ei.get_offline_lean_env(),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                timeout=12,
            )
            if p.returncode != 0:
                keep.append(it)
        except Exception:
            keep.append(it)
        finally:
            try:
                os.unlink(tf_path)
            except OSError:
                pass
    return keep


def preflight_and_filter(pool: List[dict], want: int, workers: int = 8) -> Tuple[List[dict], int]:
    batches = [pool[i : i + 10] for i in range(0, len(pool), 10)]
    ok: List[dict] = []
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for res in ex.map(pf_batch, batches):
            ok.extend(res)
            if len(ok) >= int(want * 1.05):
                break
    ok = ok[: int(want * 1.05)]
    if not ok:
        return [], 0
    v_batches = [ok[i : i + 8] for i in range(0, len(ok), 8)]
    clean: List[dict] = []
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for res in ex.map(is_vacuous_batch, v_batches):
            clean.extend(res)
    return clean[:want], len(ok) - len(clean)


def save_atomic(all_targets: List[dict], counts: Dict[str, int], vac_removed: int, block_stats: dict) -> None:
    tmp = OUT_PATH.with_suffix(".tmp")
    payload = {
        "schema_version": "f01-mega-lean4341-cache-v2-astra-hardened",
        "updated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "pinned_lean_sha256": ei.PINNED_LEAN_SHA,
        "pinned_olean_sha256": ei.PINNED_OLEAN_SHA,
        "blocklist_stats": block_stats,
        "n_targets": len(all_targets),
        "counts_by_source": counts,
        "vacuous_removed_total": vac_removed,
        "targets": all_targets,
    }
    tmp.write_text(json.dumps(payload, indent=2))
    os.replace(tmp, OUT_PATH)


def main() -> None:
    assert ei.sha256_file(ei.LEAN_BIN) == ei.PINNED_LEAN_SHA
    assert ei.sha256_file(ei.MATHLIB_TUPLE_OLEAN) == ei.PINNED_OLEAN_SHA

    forb_norm, forb_alpha, forb_names = load_strict_blocklists()
    block_stats = {"norm_goals": len(forb_norm), "alpha_goals": len(forb_alpha), "names": len(forb_names)}
    print(f"[MegaCache-v2] Strict Astra blocklist loaded: {block_stats}", flush=True)

    all_targets: List[dict] = []
    seen_norm: Set[str] = set()
    seen_alpha: Set[str] = set()
    counts: Dict[str, int] = {}
    vac_total = 0

    def admit_candidate(item: dict | None) -> bool:
        if not item:
            return False
        tn = item["theorem_name"].strip().lower()
        if tn in forb_names:
            return False
        if item["type_norm"] in forb_norm or item["alpha_norm"] in forb_alpha:
            return False
        if item["type_norm"] in seen_norm or item["alpha_norm"] in seen_alpha:
            return False
        seen_norm.add(item["type_norm"])
        seen_alpha.add(item["alpha_norm"])
        return True

    # 1. internlm/Lean-Workbook STRICTLY status == 'proved' (ZERO disproved rows!)
    t0 = time.time()
    wb_pool = []
    ds_wb = load_dataset("internlm/Lean-Workbook", split="train", streaming=True)
    for idx, row in enumerate(ds_wb):
        if str(row.get("status") or "").strip().lower() != "proved":
            continue
        fs = (row.get("formal_statement") or "").strip()
        hdr_code = re.sub(r":=\s*by\s+sorry\s*$", ":= by", fs, flags=re.S)
        item = clean_standalone_header(hdr_code, "LeanWorkbook.Proved", f"wbp_{idx}")
        if admit_candidate(item):
            wb_pool.append(item)
        if len(wb_pool) >= 550:
            break
    ok_wb, vac_wb = preflight_and_filter(wb_pool, want=350, workers=8)
    all_targets.extend(ok_wb)
    counts["LeanWorkbook.Proved"] = len(ok_wb)
    vac_total += vac_wb
    save_atomic(all_targets, counts, vac_total, block_stats)
    print(f"[MegaCache-v2] +LeanWorkbook (status==proved ONLY): {len(ok_wb)} (vac_rm={vac_wb}) in {time.time()-t0:.1f}s -> total={len(all_targets)}", flush=True)

    # 2. Nemotron-Math-Proofs-Lean-v4.34.1 (capped 4,000-row scan -> instant stream, native Lean 4.34.1!)
    t1 = time.time()
    nem_pool = []
    ds_n = load_dataset("robertboy18/Nemotron-Math-Proofs-Lean-v4.34.1", split="train", streaming=True)
    for idx, row in enumerate(ds_n):
        if idx >= 5000 or len(nem_pool) >= 750:
            break
        src_kind = str(row.get("source") or "unknown")
        axs = set(row.get("axioms") or [])
        if not axs.issubset({"Classical.choice", "Quot.sound", "propext"}):
            continue
        item = clean_standalone_header(
            row.get("lean") or "",
            f"NemotronLean4341.{src_kind}",
            str(row.get("name") or f"nem_{idx}"),
        )
        if admit_candidate(item):
            nem_pool.append(item)
    ok_nem, vac_nem = preflight_and_filter(nem_pool, want=550, workers=8)
    all_targets.extend(ok_nem)
    counts["NemotronLean4341.Verified"] = len(ok_nem)
    vac_total += vac_nem
    save_atomic(all_targets, counts, vac_total, block_stats)
    print(f"[MegaCache-v2] +Nemotron-4.34.1: {len(ok_nem)} (vac_rm={vac_nem}) in {time.time()-t1:.1f}s -> total={len(all_targets)}", flush=True)

    # 3. m-a-p/FineLeanCorpus (difficulty 1..2 ONLY — highest 1.5B yield!)
    t2 = time.time()
    fl_pool = []
    ds_fl = load_dataset("m-a-p/FineLeanCorpus", split="train", streaming=True)
    for idx, row in enumerate(ds_fl):
        if idx >= 12000 or len(fl_pool) >= 650:
            break
        src_s = str(row.get("source") or "")
        if "Omni" in src_s or "Multi-Source" in src_s:
            continue
        try:
            diff_i = int(row.get("difficulty"))
        except Exception:
            continue
        if diff_i not in (1, 2):
            continue
        item = clean_standalone_header(
            row.get("lean_code") or "",
            f"FineLeanCorpus.d{diff_i}",
            f"fl_{row.get('id', idx)}",
        )
        if admit_candidate(item):
            item["difficulty"] = diff_i
            fl_pool.append(item)
    ok_fl, vac_fl = preflight_and_filter(fl_pool, want=400, workers=8)
    all_targets.extend(ok_fl)
    counts["FineLeanCorpus.d1_2"] = len(ok_fl)
    vac_total += vac_fl
    save_atomic(all_targets, counts, vac_total, block_stats)
    print(f"[MegaCache-v2] +FineLeanCorpus d1..2: {len(ok_fl)} (vac_rm={vac_fl}) in {time.time()-t2:.1f}s -> total={len(all_targets)}", flush=True)

    # 4. Goedel-LM/RL_dataset_V2 (250 short standalone prompts, capped stream)
    t3 = time.time()
    gd_pool = []
    ds_gd = load_dataset("Goedel-LM/RL_dataset_V2", split="train", streaming=True)
    for idx, row in enumerate(ds_gd):
        if idx >= 4000 or len(gd_pool) >= 450:
            break
        msgs = row.get("messages") or []
        if not msgs:
            continue
        content = str(msgs[0].get("content") or "")
        m_blk = re.search(r"```lean4?\s*(.*?)```", content, re.S)
        code = m_blk.group(1) if m_blk else content
        item = clean_standalone_header(code, "GoedelRLv2", f"gd_{idx}")
        if admit_candidate(item):
            gd_pool.append(item)
    ok_gd, vac_gd = preflight_and_filter(gd_pool, want=250, workers=8)
    all_targets.extend(ok_gd)
    counts["GoedelRLv2"] = len(ok_gd)
    vac_total += vac_gd
    save_atomic(all_targets, counts, vac_total, block_stats)
    print(f"[MegaCache-v2] +Goedel-RL-V2: {len(ok_gd)} (vac_rm={vac_gd}) in {time.time()-t3:.1f}s -> GRAND TOTAL={len(all_targets)}!", flush=True)


if __name__ == "__main__":
    main()
