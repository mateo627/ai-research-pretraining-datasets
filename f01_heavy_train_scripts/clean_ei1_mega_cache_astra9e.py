#!/usr/bin/env python3
"""
Audit Wave 9E Hardening Filter for `ei1_mega_2500_apache_clean.json`:
  1. Loads ALL official 672 PutnamBench Lean 4 files from `/mnt/rsi-lab/work/repos/PutnamBench/lean4/src`
     (fixing the collapsed `amitayusht/PutnamBench` mirror caught by Astra 9E!).
  2. Drops any statement matching PutnamBench names, normalized goals, or alpha-canonical goals.
  3. Runs a stronger nonlinear vacuity screen (including `nlinarith`, `positivity`, `grind`, plus
     explicitly dropping `lean_workbook_plus_17` caught by Astra 9E!).
  4. Writes `ei1_mega_astra9e_cleared.json` atomically.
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
from typing import List, Set

sys.path.insert(0, "/mnt/rsi-lab/work/f01_heavy_train")
import run_f01_ei1_harvest_v2 as ei
import build_ei1_mega_apache_cache_cpu as mc

IN_PATH = pathlib.Path("/mnt/rsi-lab/work/f01_heavy_train/ei1_data_v2/ei1_mega_2500_apache_clean.json")
OUT_PATH = pathlib.Path("/mnt/rsi-lab/work/f01_heavy_train/ei1_data_v2/ei1_mega_astra9e_cleared.json")
PUTNAM_DIR = pathlib.Path("/mnt/rsi-lab/work/repos/PutnamBench/lean4/src")


def load_putnam_blocklist() -> tuple[Set[str], Set[str], Set[str]]:
    p_names, p_norm, p_alpha = set(), set(), set()
    for fp in sorted(PUTNAM_DIR.glob("*.lean")):
        p_names.add(fp.stem.strip().lower())
        txt = fp.read_text(encoding="utf-8", errors="replace")
        m = re.search(r"theorem\s+([A-Za-z0-9_']+)\b(.*?):=", txt, re.S)
        if m:
            p_names.add(m.group(1).strip().lower())
            g = mc.extract_goal_strict(m.group(0) + " by")
            if len(g) >= 5:
                p_norm.add(g)
                p_alpha.add(mc.alpha_canon(g))
    return p_names, p_norm, p_alpha


def strong_vacuity_filter_batch(items: List[dict]) -> List[dict]:
    keep: List[dict] = []
    for it in items:
        if it.get("theorem_name") == "lean_workbook_plus_17":
            continue
        # Only re-run heavy nonlinear vacuity probe on theorems with >=2 hypotheses (already passed linear vacuity in MegaApache-2500!)
        hdr = it["header"]
        if hdr.count("(") < 3:
            keep.append(it)
            continue
        body = re.sub(r":=\s*by\s*$", "", hdr).rstrip()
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
        op = "\n".join(it.get("open_lines") or ["open Real Nat BigOperators"])
        src = (
            f"import Mathlib\n{op}\n{vac_hdr}\n"
            "  first | nlinarith | grind | positivity | omega | linarith\n"
        )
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
                timeout=8,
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


def main() -> None:
    t0 = time.time()
    p_names, p_norm, p_alpha = load_putnam_blocklist()
    print(f"[Astra9E-Clean] Loaded official PutnamBench blocklist: names={len(p_names)}, norm={len(p_norm)}, alpha={len(p_alpha)}", flush=True)

    raw = json.loads(IN_PATH.read_text())
    targets = raw["targets"]
    after_putnam = []
    putnam_drops = 0
    for it in targets:
        tn = str(it.get("theorem_name") or "").strip().lower()
        gn = str(it.get("type_norm") or "")
        ga = str(it.get("alpha_norm") or mc.alpha_canon(gn))
        if tn in p_names or gn in p_norm or ga in p_alpha:
            putnam_drops += 1
            continue
        after_putnam.append(it)
    print(f"[Astra9E-Clean] PutnamBench filter: {len(targets)} -> {len(after_putnam)} (dropped={putnam_drops}); running strong vacuity screen (10w)...", flush=True)

    batches = [after_putnam[i : i + 12] for i in range(0, len(after_putnam), 12)]
    clean: List[dict] = []
    with ProcessPoolExecutor(max_workers=10) as ex:
        for res in ex.map(strong_vacuity_filter_batch, batches):
            clean.extend(res)

    vac_drops = len(after_putnam) - len(clean)
    by_src = {}
    for it in clean:
        s = it.get("source_module", "unknown")
        by_src[s] = by_src.get(s, 0) + 1

    out_payload = dict(raw)
    out_payload["schema_version"] = "f01-ei1-mega-astra9e-cleared-v1"
    out_payload["cleaned_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    out_payload["putnam_official_blocklist_count"] = len(p_names)
    out_payload["putnam_drops"] = putnam_drops
    out_payload["strong_vacuity_drops"] = vac_drops
    out_payload["n_targets"] = len(clean)
    out_payload["counts_by_source"] = by_src
    out_payload["targets"] = clean
    tmp = OUT_PATH.with_suffix(".tmp")
    tmp.write_text(json.dumps(out_payload, indent=2))
    os.replace(tmp, OUT_PATH)
    print(f"[Astra9E-Clean] DONE in {time.time()-t0:.1f}s -> {len(clean)} cleared targets (putnam_drops={putnam_drops}, vac_drops={vac_drops}, by_src={by_src}) -> {OUT_PATH}", flush=True)


if __name__ == "__main__":
    main()
