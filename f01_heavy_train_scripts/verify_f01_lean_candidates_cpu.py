#!/usr/bin/env python3
"""
Decoupled CPU-Only Brute-Force Lean 4.34.1 Verifier for F01-QWEN15B-LEAN4-HEAVY.

Runs completely off-GPU (`CUDA_VISIBLE_DEVICES=""`) on 24 CPUs in parallel while
the B200 is busy dumping other models, running external benchmarks, or training F02-REC!

Security & Audit Guarantees:
  - Authenticates pinned Lean 4.34.1 binary SHA-256 (`e8baaa71...`) and Mathlib
    `Basic.olean` SHA-256 (`3401cd02...`) + preflight manifest SHA-256.
  - Verifies every candidate JSONL SHA-256 against its `.done.json` receipt.
  - Double-fresh Lean 4.34.1 replay on every accepted proof + strict
    `{propext, Classical.choice, Quot.sound}` axiom check + zero forbidden tokens.
  - Reports BOTH `all327` full panel AND exact `selected96` slice metrics, separating
    `greedy_hit@1`, `sampled_hit@(k-1)`, and `observed_mixed_hit@k`.
  - Supports `--watch-dir` mode to pick up `.done.json` files continuously as the
    B200 dumps them, exiting once `--expected-count` models are verified (or single pass).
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
from typing import Dict, List, Optional, Set, Tuple

os.environ["CUDA_VISIBLE_DEVICES"] = ""

PREFLIGHT_MANIFEST_PATH = "/mnt/rsi-lab/work/f02_rec_artifacts/f02_dev_preflight_manifest.json"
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


def verify_single_proof_fresh(
    target_type_str: str,
    proof_body: str,
    timeout_sec: int = 30,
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


def _verify_target_record(args: Tuple[dict, int]) -> dict:
    rec, timeout_sec = args
    candidates: List[str] = rec["candidates"]
    greedy_solved = False
    sampled_solved = False
    winner: Optional[dict] = None
    tried = 0
    seen_failed: Set[str] = set()

    # Check candidate 0 (greedy)
    if candidates and candidates[0].strip():
        tried += 1
        ok1, _, ax1 = verify_single_proof_fresh(rec["target_type_str"], candidates[0], timeout_sec=timeout_sec)
        if ok1:
            ok2, _, ax2 = verify_single_proof_fresh(rec["target_type_str"], candidates[0], timeout_sec=timeout_sec)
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

    # Check sampled candidates 1..k-1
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
        ok1, _, ax1 = verify_single_proof_fresh(rec["target_type_str"], body, timeout_sec=timeout_sec)
        if ok1:
            ok2, _, ax2 = verify_single_proof_fresh(rec["target_type_str"], body, timeout_sec=timeout_sec)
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

    out = {
        "target_id": rec["target_id"],
        "component_id": rec["component_id"],
        "challenge_id": rec["challenge_id"],
        "source_module": rec["source_module"],
        "theorem_name": rec["theorem_name"],
        "target_type_str": rec["target_type_str"],
        "canonical_type_sha256": rec["canonical_type_sha256"],
        "greedy_solved": greedy_solved,
        "sampled_solved": sampled_solved,
        "solved": bool(greedy_solved or sampled_solved),
        "candidates_tried": tried,
    }
    if winner is not None:
        out.update(winner)
    return out


def summarize_slice(results: List[dict], k_samples: int) -> dict:
    n = len(results)
    g = [r for r in results if r["greedy_solved"]]
    s = [r for r in results if r["sampled_solved"]]
    m = [r for r in results if r["solved"]]
    comps = sorted({r["component_id"] for r in m})
    return {
        "targets_evaluated": n,
        "k_samples": k_samples,
        "greedy_hit_at_1_count": len(g),
        "greedy_hit_at_1_pct": round(100.0 * len(g) / max(n, 1), 2),
        "sampled_hit_count": len(s),
        "sampled_hit_pct": round(100.0 * len(s) / max(n, 1), 2),
        "observed_mixed_hit_count": len(m),
        "observed_mixed_hit_pct": round(100.0 * len(m) / max(n, 1), 2),
        "solved_components_count": len(comps),
        "solved_components": comps,
    }


def verify_done_file(
    done_path: pathlib.Path,
    selected_96_ids: Set[str],
    n_workers: int,
    timeout_sec: int,
    lean_sha: str,
    olean_sha: str,
    preflight_sha: str,
) -> pathlib.Path:
    meta = json.loads(done_path.read_text())
    label = meta["label"]
    panel = meta["panel"]
    k_samples = int(meta["k_samples"])
    out_json = done_path.parent / f"{label}_{panel}_k{k_samples}_verified.json"
    cand_path = pathlib.Path(meta["candidates_jsonl"])
    if meta["preflight_manifest_sha256"] != preflight_sha:
        raise ValueError(f"Preflight manifest mismatch on {done_path}")
    if sha256_file(cand_path) != meta["candidates_jsonl_sha256"]:
        raise ValueError(f"SHA mismatch on {cand_path}")
    if out_json.exists():
        prior = json.loads(out_json.read_text(encoding="utf-8"))
        if (prior.get("dump_meta") != meta or prior.get("preflight_manifest_sha256") != preflight_sha
                or prior.get("pinned_lean_bin_sha256") != lean_sha
                or prior.get("pinned_mathlib_olean_sha256") != olean_sha):
            raise FileExistsError(f"Stale verification {out_json}. Use a fresh label or output directory.")
        return out_json

    records = [json.loads(line) for line in cand_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    print(
        f"\n=== [CPU VERIFY] [{label}] {len(records)} targets x k={k_samples} on {n_workers} CPUs ===",
        flush=True,
    )
    t0 = time.time()
    jobs = [(r, timeout_sec) for r in records]
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        results = list(ex.map(_verify_target_record, jobs))
    ver_sec = time.time() - t0

    full_sum = summarize_slice(results, k_samples)
    sel96_res = [r for r in results if r["target_id"] in selected_96_ids]
    sel96_sum = summarize_slice(sel96_res, k_samples) if sel96_res else None
    solved_records = [r for r in results if r["solved"]]

    print(
        f"  [{label}] FULL ({full_sum['targets_evaluated']}): "
        f"greedy@1={full_sum['greedy_hit_at_1_count']} | sampled@{k_samples-1}={full_sum['sampled_hit_count']} | "
        f"mixed@{k_samples}={full_sum['observed_mixed_hit_count']} ({full_sum['observed_mixed_hit_pct']}%) "
        f"across {full_sum['solved_components_count']} comps | verify={ver_sec:.1f}s",
        flush=True,
    )
    if sel96_sum:
        print(
            f"  [{label}] SELECTED96 ({sel96_sum['targets_evaluated']}): "
            f"greedy@1={sel96_sum['greedy_hit_at_1_count']} | sampled@{k_samples-1}={sel96_sum['sampled_hit_count']} | "
            f"mixed@{k_samples}={sel96_sum['observed_mixed_hit_count']} ({sel96_sum['observed_mixed_hit_pct']}%) "
            f"across {sel96_sum['solved_components_count']} comps",
            flush=True,
        )
    for r in solved_records[:25]:
        print(
            f"    + {r['challenge_id']}::{r['theorem_name']} (mode={r['winning_mode']}#{r['winning_candidate_idx']}, ax={r['axioms']})",
            flush=True,
        )

    report = {
        "schema_version": "f01-decoupled-lean-verified-v1",
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "pinned_lean_bin_sha256": lean_sha,
        "pinned_mathlib_olean_sha256": olean_sha,
        "preflight_manifest_sha256": preflight_sha,
        "dump_meta": meta,
        "verify_sec": round(ver_sec, 2),
        "full_panel": full_sum,
        "selected96_slice": sel96_sum,
        "solved_records": solved_records,
    }
    tmp_out = done_path.parent / f".{out_json.name}.tmp"
    with open(tmp_out, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    os.replace(tmp_out, out_json)
    return out_json


def rebuild_summary(watch_dir: pathlib.Path, verified_files: Set[pathlib.Path]) -> None:
    summary = {
        "schema_version": "f01-decoupled-lean-summary-v1",
        "updated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "models": {},
    }
    for vf in sorted(verified_files):
        d = json.loads(vf.read_text())
        lbl = d["dump_meta"]["label"]
        summary["models"][lbl] = {
            "model_dir": d["dump_meta"]["model_dir"],
            "sampling_policy": d["dump_meta"].get("sampling_policy"),
            "model_safetensors_sha256": d["dump_meta"].get("model_safetensors_sha256"),
            "gen_sec": d["dump_meta"]["gen_sec"],
            "verify_sec": d["verify_sec"],
            "full_panel": d["full_panel"],
            "selected96_slice": d["selected96_slice"],
            "verified_json": str(vf),
        }
    out_sum = watch_dir / "f01_decoupled_summary.json"
    tmp_sum = watch_dir / ".f01_decoupled_summary.json.tmp"
    with open(tmp_sum, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    os.replace(tmp_sum, out_sum)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--watch-dir", required=True)
    ap.add_argument("--expected-count", type=int, default=0, help="If >0, poll until this many models are verified")
    ap.add_argument("--lean-workers", type=int, default=24)
    ap.add_argument("--timeout-sec", type=int, default=30)
    ap.add_argument("--poll-sec", type=int, default=5)
    ap.add_argument("--max-wait-sec", type=int, default=7200)
    args = ap.parse_args()

    lean_sha = sha256_file(LEAN_BIN)
    olean_sha = sha256_file(MATHLIB_TUPLE_OLEAN)
    assert lean_sha == PINNED_LEAN_SHA, f"Lean binary SHA mismatch: {lean_sha}"
    assert olean_sha == PINNED_OLEAN_SHA, f"Mathlib Basic.olean SHA mismatch: {olean_sha}"

    preflight = json.loads(pathlib.Path(PREFLIGHT_MANIFEST_PATH).read_text())
    preflight_sha = sha256_file(pathlib.Path(PREFLIGHT_MANIFEST_PATH))
    selected_96_ids = set(preflight["selected_96_target_ids"])

    watch_dir = pathlib.Path(args.watch_dir)
    watch_dir.mkdir(parents=True, exist_ok=True)

    print(
        f"=== DECOUPLED CPU LEAN 4.34.1 VERIFIER (workers={args.lean_workers}, expected={args.expected_count}) ===\n"
        f"Pinned Lean SHA: {lean_sha}\n"
        f"Pinned Basic.olean SHA: {olean_sha}",
        flush=True,
    )

    t_start = time.time()
    previous = None
    while True:
        verified = {
            verify_done_file(
                df,
                selected_96_ids=selected_96_ids,
                n_workers=args.lean_workers,
                timeout_sec=args.timeout_sec,
                lean_sha=lean_sha,
                olean_sha=olean_sha,
                preflight_sha=preflight_sha,
            )
            for df in sorted(watch_dir.glob("*_candidates.done.json"))
        }
        if verified != previous:
            rebuild_summary(watch_dir, verified)
            previous = verified

        n_verified = len(verified)
        if args.expected_count <= 0:
            break
        if n_verified >= args.expected_count:
            print(f"\n=== ALL {n_verified}/{args.expected_count} MODELS VERIFIED ON CPU ===", flush=True)
            break
        if time.time() - t_start > args.max_wait_sec:
            print(f"[STOP] Max wait exceeded ({n_verified}/{args.expected_count} verified)", flush=True)
            break
        time.sleep(args.poll_sec)


if __name__ == "__main__":
    main()
