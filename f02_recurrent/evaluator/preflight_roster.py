#!/usr/bin/env python3
"""
F02-REC §6.1 / §6.3 Offline CPU Preflight for the 360 Provisional Dev Targets.

Runs Lean 4.34.1 type-only elaboration in batches (<=4 workers, offline LEAN_PATH,
`set_option autoImplicit false`, zero GPU) over all 360 provisional completed-miss
dev targets (post 1-to-1 baseline join and 18-ID minimum exclusion set), separating:
  - ELABORABLE_CLEAN targets (valid under `import Mathlib` with `autoImplicit false`,
    inhabiting `Prop`, zero MVars)
  - PREFLIGHT_ELAB_FAILED targets (quarantined cleanly BEFORE any model scoring, e.g.
    missing scoped notation like `𝓝`!)

Writes deterministic manifest with sorted round-robin 96-target panel + SHA-256s to:
  /mnt/rsi-lab/work/f02_rec_artifacts/f02_dev_preflight_manifest.json
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any, Dict, List, Tuple

os.environ["CUDA_VISIBLE_DEVICES"] = ""

WORKTREE_ROOT = Path(__file__).resolve().parents[2]
if str(WORKTREE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKTREE_ROOT))

from f02_recurrent.evaluator.manifest import (
    PINNED_LEAN_BIN,
    PINNED_OAI_CACHE,
    authenticate_and_join_dev_roster,
    build_offline_lean_path,
    select_sorted_round_robin,
    sha256_id_list,
)

OUT_PATH = Path("/mnt/rsi-lab/work/f02_rec_artifacts/f02_dev_preflight_manifest.json")


def _preflight_chunk(args: Tuple[List[dict], str]) -> List[Dict[str, Any]]:
    """Type-check a batch of targets in one offline Lean 4.34.1 process using Lean MetaM elaboration."""
    chunk, lean_path = args
    lines = [
        "import Mathlib",
        "import Lean",
        "set_option autoImplicit false",
        "set_option maxHeartbeats 100000",
        "open Lean Elab Command Term in",
        "#eval show CommandElabM Unit from do",
    ]
    for idx, t in enumerate(chunk):
        ty_json = json.dumps(t["target_type_str"], ensure_ascii=False)
        tid_json = json.dumps(t["target_id"], ensure_ascii=False)
        lines.append(f"  do")
        lines.append(f"    let src := \"def _pf_{idx} : Prop := (\" ++ {ty_json} ++ \")\"")
        lines.append(f"    let env ← getEnv")
        lines.append(f"    match Parser.runParserCategory env `command src \"preflight\" with")
        lines.append(f"    | .error err => IO.println (\"PF_RES:\" ++ {tid_json} ++ \"|PARSE_FAIL|\" ++ (err.replace \"\\n\" \" \"))")
        lines.append(f"    | .ok stx =>")
        lines.append(f"      let savedEnv ← getEnv")
        lines.append(f"      let savedMsgs ← modifyGet fun s => (s.messages, {{ s with messages := {{}} }})")
        lines.append(f"      try")
        lines.append(f"        elabCommand stx")
        lines.append(f"        let msgs := (← get).messages")
        lines.append(f"        if msgs.hasErrors then")
        lines.append(f"          IO.println (\"PF_RES:\" ++ {tid_json} ++ \"|ELAB_FAIL|has_errors\")")
        lines.append(f"        else")
        lines.append(f"          let env2 ← getEnv")
        lines.append(f"          match env2.find? `_pf_{idx} with")
        lines.append(f"          | some (.defnInfo di) =>")
        lines.append(f"            if di.value.hasMVar then")
        lines.append(f"              IO.println (\"PF_RES:\" ++ {tid_json} ++ \"|ELAB_FAIL|has_mvar\")")
        lines.append(f"            else")
        lines.append(f"              IO.println (\"PF_RES:\" ++ {tid_json} ++ \"|OK|\" ++ toString (toString di.value).length)")
        lines.append(f"          | _ => IO.println (\"PF_RES:\" ++ {tid_json} ++ \"|ELAB_FAIL|missing_defn\")")
        lines.append(f"      catch e =>")
        lines.append(f"        let msg ← e.toMessageData.toString")
        lines.append(f"        IO.println (\"PF_RES:\" ++ {tid_json} ++ \"|ELAB_FAIL|\" ++ (msg.replace \"\\n\" \" \").take 120)")
        lines.append(f"      setEnv savedEnv")
        lines.append(f"      modify fun s => {{ s with messages := savedMsgs }}")

    src = "\n".join(lines) + "\n"
    res_map: Dict[str, Tuple[str, str]] = {}
    with tempfile.TemporaryDirectory(prefix="f02_preflight_") as td:
        fp = os.path.join(td, "pf.lean")
        with open(fp, "w", encoding="utf-8") as f:
            f.write(src)
        env = {"PATH": "/usr/bin:/bin", "LEAN_PATH": lean_path, "HOME": td, "TMPDIR": td, "LC_ALL": "C.UTF-8"}
        p = subprocess.run([PINNED_LEAN_BIN, fp], env=env, cwd=td, capture_output=True, text=True, timeout=180)
        for ln in p.stdout.splitlines():
            if ln.startswith("PF_RES:"):
                parts = ln[len("PF_RES:"):].split("|", 2)
                if len(parts) == 3:
                    res_map[parts[0]] = (parts[1], parts[2])

    out = []
    for t in chunk:
        st, det = res_map.get(t["target_id"], ("INFRA_MISSING", "no_output"))
        out.append({"target": t, "preflight_status": st, "detail": det})
    return out


def main():
    t0 = time.time()
    verified_hashes, join_res = authenticate_and_join_dev_roster()
    lean_path = build_offline_lean_path(PINNED_OAI_CACHE)
    prov = join_res.provisional_eligible_targets
    print(f"[PREFLIGHT] Checking {len(prov)} provisional dev targets across 4 offline Lean 4.34.1 workers...", flush=True)

    # Split into 12 chunks of ~30 targets across 4 workers
    chunk_sz = 30
    chunks = [(prov[i : i + chunk_sz], lean_path) for i in range(0, len(prov), chunk_sz)]
    all_rows: List[Dict[str, Any]] = []
    with ProcessPoolExecutor(max_workers=4) as ex:
        for res in ex.map(_preflight_chunk, chunks):
            all_rows.extend(res)

    clean_targets = [r["target"] for r in all_rows if r["preflight_status"] == "OK"]
    failed_rows = [
        {"target_id": r["target"]["target_id"], "status": r["preflight_status"], "detail": r["detail"]}
        for r in all_rows if r["preflight_status"] != "OK"
    ]
    clean_targets.sort(key=lambda x: (x["component_id"], x["target_id"]))
    sel96 = select_sorted_round_robin(clean_targets, 96)

    manifest = {
        "schema_version": "f02-dev-preflight-manifest-v1",
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "elapsed_sec": round(time.time() - t0, 2),
        "verified_input_hashes": verified_hashes,
        "reconciliation": {
            **join_res.reconciliation,
            "preflight_elaborable_clean_count": len(clean_targets),
            "preflight_elaborable_components_count": len({t["component_id"] for t in clean_targets}),
            "preflight_quarantined_elab_failures": len(failed_rows),
        },
        "clean_target_ids_sha256": sha256_id_list([t["target_id"] for t in clean_targets]),
        "selected_96_target_ids_sha256": sha256_id_list([t["target_id"] for t in sel96]),
        "selected_96_target_ids": [t["target_id"] for t in sel96],
        "clean_targets": clean_targets,
        "quarantined_failures": failed_rows,
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_PATH, "w") as f:
        json.dump(manifest, f, indent=2)

    print(
        f"[PREFLIGHT DONE in {manifest['elapsed_sec']}s] "
        f"clean={len(clean_targets)} ({manifest['reconciliation']['preflight_elaborable_components_count']} comps), "
        f"quarantined_elab_fail={len(failed_rows)}, "
        f"sel96_sha256={manifest['selected_96_target_ids_sha256']}",
        flush=True,
    )


if __name__ == "__main__":
    main()
