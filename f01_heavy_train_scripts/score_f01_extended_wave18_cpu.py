#!/usr/bin/env python3
"""
Decoupled CPU-Only Deterministic Scorer — Wave 1.8 (BBH Dyck, CRUXEval-I, DS-1000 + MCQ/BBH logprobs).
"""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor
from typing import Any, Dict, Tuple

os.environ["CUDA_VISIBLE_DEVICES"] = ""


def score_dyck(jp: pathlib.Path) -> Dict[str, Any]:
    rows = [json.loads(ln) for ln in jp.read_text(encoding="utf-8").splitlines() if ln.strip()]
    ok = 0
    for r in rows:
        pred = (r["prediction"].splitlines()[0] if r["prediction"].strip() else "").strip()
        if " ".join(pred.split()) == " ".join(r["gold"].split()):
            ok += 1
    return {"n": len(rows), "correct": ok, "acc_pct": round(100.0 * ok / max(len(rows), 1), 2)}


def _run_cruxi_one(args: Tuple[dict, int]) -> bool:
    r, timeout = args
    line0 = r["prediction"].splitlines()[0] if r["prediction"].strip() else ""
    if ") ==" in line0:
        arg_str = line0.split(") ==", 1)[0].strip()
    elif ")" in line0:
        arg_str = line0.split(")", 1)[0].strip()
    else:
        return False
    script = f"{r['code']}\nassert f({arg_str}) == {r['gold_output']}\n"
    with tempfile.NamedTemporaryFile("w", suffix=".py", dir="/tmp", delete=False) as tf:
        tf.write(script)
        p = tf.name
    try:
        pr = subprocess.run(
            [sys.executable, "-I", p],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout,
            env={"PATH": "/usr/bin:/bin", "PYTHONDONTWRITEBYTECODE": "1"},
        )
        return pr.returncode == 0
    except Exception:
        return False
    finally:
        try:
            os.unlink(p)
        except OSError:
            pass


def score_cruxi(jp: pathlib.Path, workers: int) -> Dict[str, Any]:
    rows = [json.loads(ln) for ln in jp.read_text(encoding="utf-8").splitlines() if ln.strip()]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        oks = list(ex.map(_run_cruxi_one, [(r, 3) for r in rows]))
    passed = sum(int(x) for x in oks)
    return {"n": len(rows), "passed": passed, "acc_pct": round(100.0 * passed / max(len(rows), 1), 2)}


def _run_ds1000_one(args: Tuple[dict, int]) -> bool:
    r, timeout = args
    code = r["prediction"].split("</code>")[0].split("```")[0].split("# SOLUTION END")[0]
    ctx = r["code_context"]
    if "[insert]" in ctx:
        full = ctx.replace("[insert]", code)
    else:
        full = f"{ctx}\n{code}\n"
    with tempfile.NamedTemporaryFile("w", suffix=".py", dir="/tmp", delete=False) as tf:
        tf.write(full)
        p = tf.name
    try:
        safe_env = {
            "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
            "HOME": tempfile.gettempdir(),
            "PYTHONNOUSERSITE": "1",
        }
        pr = subprocess.run(
            [sys.executable, "-I", p],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=timeout,
            env=safe_env,
        )
        return pr.returncode == 0
    except Exception:
        return False
    finally:
        try:
            os.unlink(p)
        except OSError:
            pass


def score_ds1000(jp: pathlib.Path, workers: int) -> Dict[str, Any]:
    rows = [json.loads(ln) for ln in jp.read_text(encoding="utf-8").splitlines() if ln.strip()]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        oks = list(ex.map(_run_ds1000_one, [(r, 6) for r in rows]))
    passed = sum(int(x) for x in oks)
    return {"n": len(rows), "passed": passed, "acc_pct": round(100.0 * passed / max(len(rows), 1), 2)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dump-dir", required=True)
    ap.add_argument("--workers", type=int, default=16)
    args = ap.parse_args()
    dump_dir = pathlib.Path(args.dump_dir)
    sc = {
        "schema_version": "f01-wave18-extended-scorecard-v1",
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "models": {},
    }
    for mf in sorted(dump_dir.glob("*_wave18_dump.json")):
        d = json.loads(mf.read_text())
        lbl = d["label"]
        dumps = d["dumps"]
        res = {
            "mcq_logprob": d["mcq_logprob_scores"],
            "bbh_dyck": score_dyck(pathlib.Path(dumps["bbh_dyck"]["jsonl_path"])),
            "cruxeval_i": score_cruxi(pathlib.Path(dumps["cruxeval_i"]["jsonl_path"]), args.workers),
            "ds1000_300": score_ds1000(pathlib.Path(dumps["ds1000_300"]["jsonl_path"]), args.workers),
        }
        sc["models"][lbl] = res
        print(f"[{lbl}] {json.dumps(res)}", flush=True)

    out_path = dump_dir / "f01_wave18_extended_scorecard.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(sc, f, indent=2)
    print(f"\n=== WAVE 1.8 EXTENDED SCORECARD -> {out_path} ===", flush=True)


if __name__ == "__main__":
    main()
