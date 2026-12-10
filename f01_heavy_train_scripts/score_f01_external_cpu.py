#!/usr/bin/env python3
"""
Decoupled CPU-Only Deterministic Scorer for F01 External Zero-Docker Benchmarks + Continuous BPB.

Scores all JSONL dumps written by `dump_f01_bpb_and_external_gpu.py` strictly on CPU:
  1. CRUXEval-O: exact Python literal/value equivalence (ast.literal_eval + string fallback)
  2. HumanEval+: isolated subprocess execution with strict per-task timeout against
     EvalPlus test harness (`check(entry_point)`)
  3. MATH-500: boxed final-answer extraction + canonical LaTeX/sympy equivalence
  4. CTI-RCM: exact CWE-ID regex extraction vs gold CWE (plus majority-class baseline 229/1000)
  5. ProcessBench-GSM8K: exact first-error-index F1 (harmonic mean of error-acc & correct-acc)

Writes unified scorecard JSON: `<dump_dir>/f01_external_and_bpb_scorecard.json`
"""

from __future__ import annotations

import argparse
import ast
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor
from typing import Any, Dict, List, Optional, Tuple

os.environ["CUDA_VISIBLE_DEVICES"] = ""


def score_cruxeval_o(jsonl_path: pathlib.Path) -> Dict[str, Any]:
    rows = [json.loads(ln) for ln in jsonl_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    correct = 0
    for r in rows:
        gold = r["gold"].strip()
        pred_raw = r["prediction"].splitlines()[0].strip() if r["prediction"].strip() else ""
        # Strip trailing markdown fence or comment
        pred_raw = pred_raw.split("```")[0].strip()
        ok = False
        if pred_raw == gold:
            ok = True
        else:
            try:
                if ast.literal_eval(pred_raw) == ast.literal_eval(gold):
                    ok = True
            except Exception:
                pass
        correct += int(ok)
    return {
        "n": len(rows),
        "correct": correct,
        "acc_pct": round(100.0 * correct / max(len(rows), 1), 2),
    }


def _extract_python_completion(prompt: str, pred: str) -> str:
    # Stop at next top-level def/class/if __name__/markdown fence
    lines = pred.splitlines()
    kept = []
    for ln in lines:
        if ln.startswith("```"):
            break
        if kept and ln and not ln[0].isspace() and re.match(r"^(?:def |class |if __name__|assert |#|import |from )", ln):
            break
        kept.append(ln)
    return prompt + "\n".join(kept) + "\n"


def _run_humaneval_task(args: Tuple[dict, int]) -> Tuple[str, bool, str]:
    rec, timeout_sec = args
    # Reconstruct prompt from cached dataset? Prompt wasn't stored in jsonl; pass full code via cache lookup!
    code = rec["full_code"]
    test_code = rec["test"]
    ep = rec["entry_point"]
    script = f"{code}\n{test_code}\n\ncheck({ep})\n"
    with tempfile.NamedTemporaryFile("w", suffix=".py", dir="/tmp", delete=False) as tf:
        tf.write(script)
        tf_path = tf.name
    try:
        proc = subprocess.run(
            [sys.executable, "-I", tf_path],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=timeout_sec,
            env={"PATH": "/usr/bin:/bin", "PYTHONDONTWRITEBYTECODE": "1"},
        )
        if proc.returncode == 0:
            return rec["id"], True, "PASS"
        return rec["id"], False, f"FAIL_RC_{proc.returncode}"
    except subprocess.TimeoutExpired:
        return rec["id"], False, "TIMEOUT"
    except Exception as e:
        return rec["id"], False, f"ERR:{e}"
    finally:
        try:
            os.unlink(tf_path)
        except OSError:
            pass


def score_humaneval_plus(jsonl_path: pathlib.Path, n_workers: int = 16, timeout_sec: int = 6) -> Dict[str, Any]:
    from datasets import load_dataset
    ds_he = load_dataset("evalplus/humanevalplus", split="test", cache_dir="/mnt/rsi-lab/work/f01_heavy_train/external_eval_cache")
    prompt_by_id = {row["task_id"]: row["prompt"] for row in ds_he}

    rows = [json.loads(ln) for ln in jsonl_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    jobs = []
    for r in rows:
        r2 = dict(r)
        r2["full_code"] = _extract_python_completion(prompt_by_id[r["id"]], r["prediction"])
        jobs.append((r2, timeout_sec))

    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        res = list(ex.map(_run_humaneval_task, jobs))
    passed = sum(1 for _, ok, _ in res if ok)
    timeouts = sum(1 for _, _, st in res if st == "TIMEOUT")
    return {
        "n": len(rows),
        "passed": passed,
        "pass_at_1_pct": round(100.0 * passed / max(len(rows), 1), 2),
        "timeouts": timeouts,
    }


def _extract_last_boxed(text: str) -> Optional[str]:
    idx = text.rfind("\\boxed{")
    if idx < 0:
        return None
    i = idx + len("\\boxed{")
    depth = 1
    out = []
    while i < len(text) and depth > 0:
        ch = text[i]
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                break
        out.append(ch)
        i += 1
    return "".join(out).strip()


def _norm_math_ans(s: str) -> str:
    s = s.strip()
    s = s.replace("$", "").replace("\\left", "").replace("\\right", "").replace("\\,", "").replace(" ", "")
    s = s.replace("\\dfrac", "\\frac").replace("\\tfrac", "\\frac")
    s = s.rstrip(".")
    return s


def _math_equiv(pred: str, gold: str) -> bool:
    np_ = _norm_math_ans(pred)
    ng_ = _norm_math_ans(gold)
    if np_ == ng_:
        return True
    try:
        import sympy as sp
        # Fast simple numeric/rational check
        def to_expr(z: str):
            z = re.sub(r"\\frac\{([^{}]+)\}\{([^{}]+)\}", r"((\1)/(\2))", z)
            z = z.replace("^", "**")
            return sp.sympify(z)
        e1 = to_expr(np_)
        e2 = to_expr(ng_)
        if sp.simplify(e1 - e2) == 0:
            return True
    except Exception:
        pass
    return False


def score_math500(jsonl_path: pathlib.Path) -> Dict[str, Any]:
    rows = [json.loads(ln) for ln in jsonl_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    correct = 0
    boxed_found = 0
    for r in rows:
        # Stop at next "Problem:" in few-shot continuation
        pred_txt = r["prediction"].split("\nProblem:")[0]
        ans = _extract_last_boxed(pred_txt)
        if ans is not None:
            boxed_found += 1
            if _math_equiv(ans, r["gold"]):
                correct += 1
    return {
        "n": len(rows),
        "correct": correct,
        "boxed_extracted": boxed_found,
        "acc_pct": round(100.0 * correct / max(len(rows), 1), 2),
    }


def score_cti_rcm(jsonl_path: pathlib.Path) -> Dict[str, Any]:
    rows = [json.loads(ln) for ln in jsonl_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    correct = 0
    extracted = 0
    cwe_re = re.compile(r"CWE-\d+", re.IGNORECASE)
    for r in rows:
        first_chunk = r["prediction"].split("\nCVE Description:")[0]
        m = cwe_re.search(first_chunk)
        if m:
            extracted += 1
            if m.group(0).upper() == r["gold"].strip().upper():
                correct += 1
    return {
        "n": len(rows),
        "correct": correct,
        "cwe_extracted": extracted,
        "acc_pct": round(100.0 * correct / max(len(rows), 1), 2),
        "majority_baseline_ref": "229/1000 (22.9%)",
    }


def score_processbench_gsm8k(jsonl_path: pathlib.Path) -> Dict[str, Any]:
    rows = [json.loads(ln) for ln in jsonl_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    err_total, err_ok = 0, 0
    cor_total, cor_ok = 0, 0
    int_re = re.compile(r"-1|\b\d+\b")
    for r in rows:
        gold = int(r["gold_label"])
        first_line = r["prediction"].splitlines()[0].strip() if r["prediction"].strip() else ""
        m = int_re.search(first_line)
        pred = int(m.group(0)) if m else -999
        if gold == -1:
            cor_total += 1
            if pred == -1:
                cor_ok += 1
        else:
            err_total += 1
            if pred == gold:
                err_ok += 1
    acc_err = err_ok / max(err_total, 1)
    acc_cor = cor_ok / max(cor_total, 1)
    f1 = (2.0 * acc_err * acc_cor / (acc_err + acc_cor)) if (acc_err + acc_cor) > 0 else 0.0
    return {
        "n": len(rows),
        "error_acc_pct": round(100.0 * acc_err, 2),
        "correct_abstain_acc_pct": round(100.0 * acc_cor, 2),
        "processbench_f1_pct": round(100.0 * f1, 2),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dump-dir", required=True)
    ap.add_argument("--workers", type=int, default=16)
    args = ap.parse_args()

    dump_dir = pathlib.Path(args.dump_dir)
    dump_files = sorted(dump_dir.glob("*_bpb_and_external_dump.json"))

    scorecard = {
        "schema_version": "f01-external-and-bpb-scorecard-v1",
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "models": {},
    }

    for df in dump_files:
        d = json.loads(df.read_text())
        lbl = d["label"]
        entry = {
            "model_dir": d["model_dir"],
            "model_safetensors_sha256": d.get("model_safetensors_sha256"),
            "bpb": d["bpb"],
            "external_scores": {},
        }
        ext = d.get("external_dumps", {})
        if "cruxeval_o" in ext:
            entry["external_scores"]["cruxeval_o"] = score_cruxeval_o(pathlib.Path(ext["cruxeval_o"]["jsonl_path"]))
        if "humaneval_plus" in ext:
            entry["external_scores"]["humaneval_plus"] = score_humaneval_plus(
                pathlib.Path(ext["humaneval_plus"]["jsonl_path"]), n_workers=args.workers
            )
        if "math500" in ext:
            entry["external_scores"]["math500"] = score_math500(pathlib.Path(ext["math500"]["jsonl_path"]))
        if "cti_rcm" in ext:
            entry["external_scores"]["cti_rcm"] = score_cti_rcm(pathlib.Path(ext["cti_rcm"]["jsonl_path"]))
        if "processbench_gsm8k" in ext:
            entry["external_scores"]["processbench_gsm8k"] = score_processbench_gsm8k(
                pathlib.Path(ext["processbench_gsm8k"]["jsonl_path"])
            )
        scorecard["models"][lbl] = entry
        print(
            f"[{lbl}] sft_bpb={entry['bpb']['val_sft_proof']['bpb']:.4f} | "
            f"ext={json.dumps(entry['external_scores'])}",
            flush=True,
        )

    out_path = dump_dir / "f01_external_and_bpb_scorecard.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(scorecard, f, indent=2)
    print(f"\n=== EXTERNAL + BPB SCORECARD WRITTEN -> {out_path} ===", flush=True)


if __name__ == "__main__":
    main()
