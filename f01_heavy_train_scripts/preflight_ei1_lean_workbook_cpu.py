#!/usr/bin/env python3
"""
Fast CPU-only Lean 4.34.1 preflighter for standalone `internlm/Lean-Workbook` theorems.
Decontaminates strictly against:
  - p2_v3_exclusive_dev_roster.json
  - f02_dev_preflight_manifest.json
  - Wave 1.5 miniF2F-v2s & ProofNet-Verified test sets
Writes `preflighted_targets_cache.json` directly consumable by `run_f01_ei1_harvest_v2.py`.
"""

from __future__ import annotations

import json
import os
import pathlib
import random
import re
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor
from typing import Dict, List, Set

from datasets import load_dataset

sys.path.insert(0, "/mnt/rsi-lab/work/f01_heavy_train")
import run_f01_ei1_harvest_v2 as ei


def extract_goal_norm(stmt: str) -> str:
    m = re.search(r":\s*(.+?)\s*:=\s*by\b", stmt, re.S)
    if not m:
        return ei.norm_ws(stmt)
    return ei.norm_ws(m.group(1))


def load_forbidden_goals(w15_dir: pathlib.Path | None = None, require_eval_files: bool = False) -> Set[str]:
    forb: Set[str] = set()
    for p in (ei.P2_ROSTER_PATH, ei.DEV_PREFLIGHT_PATH):
        if p.exists():
            d = json.loads(p.read_text(encoding="utf-8"))
            for t in d.get("targets", []) + d.get("clean_targets", []):
                if t.get("target_type_str"):
                    forb.add(ei.norm_ws(t["target_type_str"]))
    # Also forbid ALL miniF2F-v2s and ProofNet-Verified eval statements (Wave 1.5 JSONLs use `prefix`!).
    w15 = w15_dir if w15_dir is not None else pathlib.Path("/mnt/rsi-lab/checkpoints/f01_qwen25_15b_lean4_heavy/external_eval_w15")
    for fn in ("Base_minif2f_v2s_test.jsonl", "Base_proofnet_verified.jsonl"):
        fp = w15 / fn
        if not fp.exists():
            if require_eval_files:
                raise FileNotFoundError(f"Required decontamination eval file missing: {fp}")
            continue
        loaded_from_file = 0
        for ln in fp.read_text(encoding="utf-8").splitlines():
            if not ln.strip():
                continue
            r = json.loads(ln)
            for k in ("prefix", "formal_statement", "statement", "header", "prompt"):
                if r.get(k):
                    forb.add(extract_goal_norm(str(r[k])))
                    loaded_from_file += 1
                    break
        if loaded_from_file == 0:
            raise RuntimeError(f"Decontamination parser loaded 0 goals from {fp} (schema mismatch)")
    return forb


def preflight_batch_wb(items: List[dict]) -> List[dict]:
    if not items:
        return []
    blocks = []
    for i, it in enumerate(items):
        hdr = re.sub(r"^(theorem|lemma)\s+[A-Za-z0-9_']+", f"theorem wb_pf_{i}", it["header"], count=1)
        blocks.append(f"section\nopen Real Nat BigOperators\n{hdr}\n  sorry\nend\n")
    src = "import Mathlib\nset_option autoImplicit false\n" + "\n".join(blocks)
    with tempfile.NamedTemporaryFile("w", suffix=".lean", dir="/tmp", delete=False) as tf:
        tf.write(src)
        tf_path = tf.name
    try:
        proc = subprocess.run(
            [str(ei.LEAN_BIN), tf_path],
            cwd=str(ei.OAI_CACHE_ROOT),
            env=ei.get_offline_lean_env(),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=35,
        )
        if proc.returncode == 0:
            return items
        if len(items) == 1:
            return []
        mid = len(items) // 2
        return preflight_batch_wb(items[:mid]) + preflight_batch_wb(items[mid:])
    except Exception:
        if len(items) == 1:
            return []
        mid = len(items) // 2
        return preflight_batch_wb(items[:mid]) + preflight_batch_wb(items[mid:])
    finally:
        try:
            os.unlink(tf_path)
        except OSError:
            pass


def main() -> None:
    t0 = time.time()
    assert ei.sha256_file(ei.LEAN_BIN) == ei.PINNED_LEAN_SHA
    assert ei.sha256_file(ei.MATHLIB_TUPLE_OLEAN) == ei.PINNED_OLEAN_SHA

    forb = load_forbidden_goals(require_eval_files=True)
    print(f"[WB-Preflight] Loaded {len(forb)} forbidden dev/miniF2F/ProofNet goals.", flush=True)

    ds = load_dataset("internlm/Lean-Workbook", split="train", streaming=True)
    pool: List[dict] = []
    seen: Set[str] = set()
    for idx, row in enumerate(ds):
        # Strictly require proved status (Audit Wave 9c: excludes 59/317 disproved rows).
        if str(row.get("status") or "").strip().lower() != "proved":
            continue
        fs = (row.get("formal_statement") or "").strip()
        if not fs or "theorem " not in fs or ":= by" not in re.sub(r"\s+", " ", fs):
            continue
        if len(fs) > 420:
            continue
        # Strip trailing sorry cleanly so header ends at `:= by`
        hdr = re.sub(r":=\s*by\s+sorry\s*$", ":= by", fs, flags=re.S).strip()
        if not hdr.endswith(":= by"):
            continue
        if "sorry" in hdr or "admit" in hdr:
            continue
        gnorm = extract_goal_norm(hdr)
        if gnorm in forb or gnorm in seen:
            continue
        seen.add(gnorm)
        m = re.match(r"^(?:theorem|lemma)\s+([A-Za-z0-9_']+)", hdr)
        tname = m.group(1) if m else f"wb_{idx}"
        pool.append(
            {
                "source_module": "LeanWorkbook.Train",
                "theorem_name": tname,
                "header": hdr,
                "open_lines": ["open Real Nat BigOperators"],
                "type_norm": gnorm,
            }
        )
        if len(pool) >= 700:
            break

    rng = random.Random(2026)
    rng.shuffle(pool)
    print(f"[WB-Preflight] Extracted {len(pool)} decontaminated standalone theorems in {time.time()-t0:.1f}s; preflighting in Lean 4.34.1 (10w)...", flush=True)

    batches = [pool[i : i + 10] for i in range(0, len(pool), 10)]
    ok: List[dict] = []
    t_pf = time.time()
    with ProcessPoolExecutor(max_workers=10) as ex:
        for res in ex.map(preflight_batch_wb, batches):
            ok.extend(res)
            if len(ok) >= 320:
                break
    targets = ok[:320]
    out_path = pathlib.Path("/mnt/rsi-lab/work/f01_heavy_train/ei1_data_v2/preflighted_targets_cache.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(
        json.dumps(
            {
                "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "source": "internlm/Lean-Workbook (decontaminated vs dev/confirm/miniF2F/ProofNet)",
                "n_targets": len(targets),
                "targets": targets,
            },
            indent=2,
        )
    )
    print(f"[WB-Preflight] DONE! {len(targets)} guaranteed-elaborable standalone Lean 4.34.1 theorems cached in {time.time()-t_pf:.1f}s -> {out_path}", flush=True)


if __name__ == "__main__":
    main()
