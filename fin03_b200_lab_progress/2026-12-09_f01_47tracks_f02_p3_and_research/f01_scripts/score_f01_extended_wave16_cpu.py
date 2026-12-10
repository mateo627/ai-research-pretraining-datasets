#!/usr/bin/env python3
"""
Decoupled CPU-Only Deterministic Scorer — Wave 1.6 Extended Zero-Docker Suite.

Scores all 5 Wave 1.6 dumps strictly on CPU (`CUDA_VISIBLE_DEVICES=""`):
  1. MBPP+ (subprocess Python execution of test_list assertions)
  2. BigO(Bench) Static Time-Complexity Prediction (normalized Big-O exact match)
  3. GSM8K (exact numeric match after #### or final number)
  4. HumanEval-Decompile O0 (native g++ 15.2 compile + execute assert harness)
  5. LiveCodeBench v6 test6 (subprocess stdin/stdout public test cases)
"""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor
from typing import Any, Dict, List, Tuple

os.environ["CUDA_VISIBLE_DEVICES"] = ""


def _run_mbpp_one(args: Tuple[dict, int]) -> bool:
    r, timeout = args
    code = r["prediction"].split("```")[0]
    imps = "\n".join(r.get("test_imports") or [])
    tests = "\n".join(r.get("test_list") or [])
    script = f"{imps}\n{code}\n{tests}\n"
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


def score_mbpp_plus(jp: pathlib.Path, workers: int) -> Dict[str, Any]:
    rows = [json.loads(ln) for ln in jp.read_text(encoding="utf-8").splitlines() if ln.strip()]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        oks = list(ex.map(_run_mbpp_one, [(r, 5) for r in rows]))
    passed = sum(int(x) for x in oks)
    return {"n": len(rows), "passed": passed, "pass_at_1_pct": round(100.0 * passed / max(len(rows), 1), 2)}


def _norm_bigo(s: str) -> str:
    s = s.strip().splitlines()[0] if s.strip() else ""
    s = s.replace(" ", "").replace("^", "**")
    m = re.search(r"O\([^)]+\)(?:log\([^)]+\))?", s, re.IGNORECASE)
    return m.group(0).replace("o(", "O(") if m else s


def score_bigobench(jp: pathlib.Path) -> Dict[str, Any]:
    rows = [json.loads(ln) for ln in jp.read_text(encoding="utf-8").splitlines() if ln.strip()]
    ok = sum(int(_norm_bigo(r["prediction"]).lower() == _norm_bigo(r["gold"]).lower()) for r in rows)
    return {"n": len(rows), "correct": ok, "acc_pct": round(100.0 * ok / max(len(rows), 1), 2)}


def score_gsm8k(jp: pathlib.Path) -> Dict[str, Any]:
    rows = [json.loads(ln) for ln in jp.read_text(encoding="utf-8").splitlines() if ln.strip()]
    ok = 0
    for r in rows:
        txt = r["prediction"].split("\nQuestion:")[0]
        if "####" in txt:
            cand = txt.split("####")[-1].strip().splitlines()[0].strip()
        else:
            nums = re.findall(r"-?\d+(?:,\d+)*(?:\.\d+)?", txt)
            cand = nums[-1] if nums else ""
        cand = cand.replace(",", "").replace("$", "").rstrip(".")
        if cand == r["gold"]:
            ok += 1
        else:
            try:
                if abs(float(cand) - float(r["gold"])) < 1e-6:
                    ok += 1
            except Exception:
                pass
    return {"n": len(rows), "correct": ok, "acc_pct": round(100.0 * ok / max(len(rows), 1), 2)}


def _run_decompile_one(args: Tuple[dict, int]) -> Tuple[bool, bool]:
    r, timeout = args
    code = r["prediction"].split("```")[0]
    src = f"{r['func_dep']}\n\n{code}\n\n{r['test']}\n"
    with tempfile.TemporaryDirectory(prefix="decomp_", dir="/tmp") as td:
        cpp_path = os.path.join(td, "prog.cpp")
        bin_path = os.path.join(td, "prog")
        with open(cpp_path, "w", encoding="utf-8") as f:
            f.write(src)
        try:
            cp = subprocess.run(
                ["g++", "-std=gnu++17", "-O0", cpp_path, "-o", bin_path, "-lm"],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=10,
            )
            if cp.returncode != 0:
                return False, False
            rp = subprocess.run([bin_path], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)
            return True, (rp.returncode == 0)
        except Exception:
            return False, False


def score_decompile(jp: pathlib.Path, workers: int) -> Dict[str, Any]:
    rows = [json.loads(ln) for ln in jp.read_text(encoding="utf-8").splitlines() if ln.strip()]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        res = list(ex.map(_run_decompile_one, [(r, 4) for r in rows]))
    compiled = sum(int(c) for c, _ in res)
    passed = sum(int(p) for _, p in res)
    return {
        "n": len(rows),
        "compiled": compiled,
        "compile_pct": round(100.0 * compiled / max(len(rows), 1), 2),
        "passed": passed,
        "re_exec_pct": round(100.0 * passed / max(len(rows), 1), 2),
    }


def _run_lcb_one(args: Tuple[dict, int]) -> bool:
    r, timeout = args
    code = r["prediction"].split("```")[0]
    if not code.strip():
        return False
    try:
        tcs = json.loads(r["public_test_cases"]) if isinstance(r["public_test_cases"], str) else r["public_test_cases"]
    except Exception:
        return False
    if not tcs:
        return False
    # Only score stdin/stdout tasks cleanly here
    stdin_tcs = [tc for tc in tcs if tc.get("testtype") == "stdin"]
    if not stdin_tcs:
        return False
    with tempfile.NamedTemporaryFile("w", suffix=".py", dir="/tmp", delete=False) as tf:
        tf.write(code)
        p = tf.name
    try:
        for tc in stdin_tcs[:5]:
            pr = subprocess.run(
                [sys.executable, "-I", p],
                input=tc["input"],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=timeout,
                env={"PATH": "/usr/bin:/bin", "PYTHONDONTWRITEBYTECODE": "1"},
            )
            if pr.returncode != 0:
                return False
            if pr.stdout.strip() != tc["output"].strip():
                return False
        return True
    except Exception:
        return False
    finally:
        try:
            os.unlink(p)
        except OSError:
            pass


def score_lcb(jp: pathlib.Path, workers: int) -> Dict[str, Any]:
    rows = [json.loads(ln) for ln in jp.read_text(encoding="utf-8").splitlines() if ln.strip()]
    # Count how many are stdin-scorable
    scorable = []
    for r in rows:
        try:
            tcs = json.loads(r["public_test_cases"])
            if any(tc.get("testtype") == "stdin" for tc in tcs):
                scorable.append(r)
        except Exception:
            pass
    with ProcessPoolExecutor(max_workers=workers) as ex:
        oks = list(ex.map(_run_lcb_one, [(r, 4) for r in scorable]))
    passed = sum(int(x) for x in oks)
    return {
        "n_total": len(rows),
        "n_stdin_scored": len(scorable),
        "passed": passed,
        "pass_at_1_pct": round(100.0 * passed / max(len(scorable), 1), 2),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dump-dir", required=True)
    ap.add_argument("--workers", type=int, default=16)
    args = ap.parse_args()

    dump_dir = pathlib.Path(args.dump_dir)
    scorecard = {
        "schema_version": "f01-wave16-extended-scorecard-v1",
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "models": {},
    }
    for mf in sorted(dump_dir.glob("*_wave16_dump.json")):
        d = json.loads(mf.read_text())
        lbl = d["label"]
        dumps = d["dumps"]
        res = {
            "mbpp_plus": score_mbpp_plus(pathlib.Path(dumps["mbpp_plus"]["jsonl_path"]), args.workers),
            "bigobench_static": score_bigobench(pathlib.Path(dumps["bigobench_static"]["jsonl_path"])),
            "gsm8k_500": score_gsm8k(pathlib.Path(dumps["gsm8k_500"]["jsonl_path"])),
            "humaneval_decompile_o0": score_decompile(pathlib.Path(dumps["humaneval_decompile_o0"]["jsonl_path"]), args.workers),
            "livecodebench_test6": score_lcb(pathlib.Path(dumps["livecodebench_test6"]["jsonl_path"]), args.workers),
        }
        scorecard["models"][lbl] = res
        print(f"[{lbl}] {json.dumps(res)}", flush=True)

    out_path = dump_dir / "f01_wave16_extended_scorecard.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(scorecard, f, indent=2)
    print(f"\n=== WAVE 1.6 EXTENDED SCORECARD -> {out_path} ===", flush=True)


if __name__ == "__main__":
    main()
