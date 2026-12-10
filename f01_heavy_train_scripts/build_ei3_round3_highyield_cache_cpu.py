#!/usr/bin/env python3
"""
Round-3 Ultra-High-Yield Apache-2.0 Lean 4.34.1 Theorem Cache Builder (6 CPUs, zero GPU).
Strictly disjoint from BOTH Round 1 (`ei1_mega_astra9e_cleared.json`) AND Round 2
(`ei2_round2_1500_apache_clean.json`) AND ALL eval benchmarks:
  - Official 672 PutnamBench (`/mnt/rsi-lab/work/repos/PutnamBench/lean4/src`)
  - All 488 miniF2F (`valid` + `test` + local `"prefix"`)
  - Local 364 ProofNet-Verified (`"prefix"`)
  - Local `all327` & `p2_v3_exclusive_dev_roster`
Calibrated to 1.5B highest-yield pools from EI1-MEGA empirical breakdown:
  - 700 fresh `LeanWorkbook.Proved` (empirical EI1 yield ~28.4%)
  - 500 fresh `FineLeanCorpus` ONLY difficulty 0 or 1 (empirical EI1 d1 yield ~23.2%, dropping d2 1.3%)
Strictly verbatim Lean 4.34.1 (zero regex shims), nonlinear vacuity screened.
"""

from __future__ import annotations

import json
import os
import pathlib
import re
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from typing import Dict, List, Set, Tuple

from datasets import load_dataset

sys.path.insert(0, "/mnt/rsi-lab/work/f01_heavy_train")
import run_f01_ei1_harvest_v2 as ei
import build_ei1_mega_apache_cache_cpu as mc
import clean_ei1_mega_cache_astra9e as a9e

R1_PATH = pathlib.Path("/mnt/rsi-lab/work/f01_heavy_train/ei1_data_v2/ei1_mega_astra9e_cleared.json")
R2_PATH = pathlib.Path("/mnt/rsi-lab/work/f01_heavy_train/ei1_data_v2/ei2_round2_1500_apache_clean.json")
OUT_PATH = pathlib.Path("/mnt/rsi-lab/work/f01_heavy_train/ei1_data_v2/ei3_round3_1200_highyield_apache_clean.json")


def save_atomic(all_targets: List[dict], counts: Dict[str, int], vac_rm: int) -> None:
    tmp = OUT_PATH.with_suffix(".tmp")
    payload = {
        "schema_version": "f01-ei3-round3-highyield-apache-verbatim-v1",
        "updated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "pinned_lean_sha256": ei.PINNED_LEAN_SHA,
        "pinned_olean_sha256": ei.PINNED_OLEAN_SHA,
        "licenses_admitted": ["Apache-2.0"],
        "regex_shims_applied": False,
        "disjoint_from_round1_and_round2": True,
        "n_targets": len(all_targets),
        "counts_by_source": counts,
        "vacuous_removed_total": vac_rm,
        "targets": all_targets,
    }
    tmp.write_text(json.dumps(payload, indent=2))
    os.replace(tmp, OUT_PATH)


def preflight_and_strong_vac(pool: List[dict], want: int, workers: int = 6) -> Tuple[List[dict], int]:
    batches = [pool[i : i + 12] for i in range(0, len(pool), 12)]
    ok: List[dict] = []
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for res in ex.map(mc.pf_batch, batches):
            ok.extend(res)
            if len(ok) >= int(want * 1.06):
                break
    ok = ok[: int(want * 1.06)]
    if not ok:
        return [], 0
    v_batches = [ok[i : i + 10] for i in range(0, len(ok), 10)]
    clean: List[dict] = []
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for res in ex.map(a9e.strong_vacuity_filter_batch, v_batches):
            clean.extend(res)
    return clean[:want], len(ok) - len(clean)


def main() -> None:
    assert ei.sha256_file(ei.LEAN_BIN) == ei.PINNED_LEAN_SHA
    assert ei.sha256_file(ei.MATHLIB_TUPLE_OLEAN) == ei.PINNED_OLEAN_SHA

    forb_norm, forb_alpha, forb_names = mc.load_complete_blocklist()
    p_names, p_norm, p_alpha = a9e.load_putnam_blocklist()
    forb_names |= p_names
    forb_norm |= p_norm
    forb_alpha |= p_alpha

    # Exclude ALL Round 1 and Round 2 targets!
    for pth in (R1_PATH, R2_PATH):
        data = json.loads(pth.read_text())
        for t in data["targets"]:
            forb_norm.add(t["type_norm"])
            forb_alpha.add(t.get("alpha_norm") or mc.alpha_canon(t["type_norm"]))

    print(
        f"[EI3-R3] Blocklist (eval + Putnam-672 + R1 + R2): norm={len(forb_norm)}, alpha={len(forb_alpha)}, names={len(forb_names)}",
        flush=True,
    )

    all_targets: List[dict] = []
    seen_norm: Set[str] = set()
    seen_alpha: Set[str] = set()
    counts: Dict[str, int] = {}
    vac_total = 0

    def admit(item: dict | None) -> bool:
        if not item:
            return False
        tn = item["theorem_name"].strip().lower()
        if tn in forb_names or tn == "lean_workbook_plus_17":
            return False
        if item["type_norm"] in forb_norm or item["alpha_norm"] in forb_alpha:
            return False
        if item["type_norm"] in seen_norm or item["alpha_norm"] in seen_alpha:
            return False
        seen_norm.add(item["type_norm"])
        seen_alpha.add(item["alpha_norm"])
        return True

    # 1. Fresh Lean-Workbook proved (skip first 14,000 stream rows): target 700
    t0 = time.time()
    wb_pool = []
    ds_wb = load_dataset("internlm/Lean-Workbook", split="train", streaming=True)
    for idx, row in enumerate(ds_wb):
        if idx < 14000:
            continue
        if str(row.get("status") or "").strip().lower() != "proved":
            continue
        fs = (row.get("formal_statement") or "").strip()
        hdr_code = re.sub(r":=\s*by\s+sorry\s*$", ":= by", fs, flags=re.S)
        item = mc.parse_verbatim_header(hdr_code, "LeanWorkbook.Proved.R3", "Apache-2.0", f"wbp3_{idx}")
        if admit(item):
            wb_pool.append(item)
        if len(wb_pool) >= 1150:
            break
    ok_wb, vac_wb = preflight_and_strong_vac(wb_pool, want=700, workers=6)
    all_targets.extend(ok_wb)
    counts["LeanWorkbook.Proved.R3"] = len(ok_wb)
    vac_total += vac_wb
    save_atomic(all_targets, counts, vac_total)
    print(f"[EI3-R3] +LeanWorkbook R3: {len(ok_wb)} (vac_rm={vac_wb}) in {time.time()-t0:.1f}s -> total={len(all_targets)}", flush=True)

    # 2. Fresh FineLeanCorpus ONLY difficulty 0 or 1 (skip first 60,000 rows): target 500
    t1 = time.time()
    fl_pool = []
    BAD_FL = ("omni", "multi-source", "deepscaler", "dapo", "onlinemath")
    ds_fl = load_dataset("m-a-p/FineLeanCorpus", split="train", streaming=True)
    for idx, row in enumerate(ds_fl):
        if idx < 60000:
            continue
        if idx >= 180000 or len(fl_pool) >= 850:
            break
        src_s = str(row.get("source") or "").lower()
        if any(b in src_s for b in BAD_FL):
            continue
        try:
            diff_i = int(row.get("difficulty"))
        except Exception:
            continue
        if diff_i not in (0, 1):
            continue
        item = mc.parse_verbatim_header(row.get("lean_code") or "", f"FineLeanCorpus.R3.d{diff_i}", "Apache-2.0", f"fl3_{row.get('id', idx)}")
        if admit(item):
            item["difficulty"] = diff_i
            fl_pool.append(item)
    ok_fl, vac_fl = preflight_and_strong_vac(fl_pool, want=500, workers=6)
    all_targets.extend(ok_fl)
    counts["FineLeanCorpus.R3.d0_1"] = len(ok_fl)
    vac_total += vac_fl
    save_atomic(all_targets, counts, vac_total)
    print(f"[EI3-R3] +FineLeanCorpus R3 (d0/d1 only): {len(ok_fl)} (vac_rm={vac_fl}) in {time.time()-t1:.1f}s -> GRAND TOTAL={len(all_targets)}!", flush=True)


if __name__ == "__main__":
    main()
