#!/usr/bin/env python3
"""
Decoupled B200 GPU Dumper — Wave 1.6 Extended Zero-Docker Benchmark Suite (5 More Suites).

Adds 5 more audit-cleared zero-Docker benchmarks (bringing total battery to 16 suites!):
  1. MBPP+ (378 Python tasks with EvalPlus augmented tests)
  2. BigO(Bench) Static Time-Complexity Prediction (640 algorithms -> Big-O class, Astra Wave 7 pick)
  3. GSM8K (500 test math word problems — anti-forgetting anchor)
  4. HumanEval-Decompile O0 (164 executable x86_64 assembly -> C/C++ tasks, Neon Wave 6 pick)
  5. LiveCodeBench v6 (175 post-Feb-2025 contamination-free competitive programming tasks)

100% GPU-only dump; deterministic CPU scoring runs via `score_f01_extended_wave16_cpu.py`.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import pathlib
import time
from typing import Any, Dict, List

import torch
from datasets import load_dataset
from transformers import AutoModelForCausalLM, AutoTokenizer

CACHE_DIR = pathlib.Path("/mnt/rsi-lab/work/f01_heavy_train/external_eval_cache")


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(1 << 20)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def load_mbpp_plus() -> List[dict]:
    ds = load_dataset("evalplus/mbppplus", split="test", cache_dir=str(CACHE_DIR))
    items = []
    for r in ds:
        # Include first test assertion in prompt so function name/signature is unambiguous (standard MBPP protocol)
        first_test = r["test_list"][0] if r["test_list"] else ""
        prompt = (
            "Write a Python function to solve the following task.\n"
            f"Task: {r['prompt']}\n"
            f"Example test: {first_test}\n\n"
            "```python\n"
        )
        items.append(
            {
                "id": str(r["task_id"]),
                "test_imports": r["test_imports"],
                "test_list": r["test_list"],
                "prompt": prompt,
            }
        )
    return items


def load_bigobench_static() -> List[dict]:
    ds = load_dataset("facebook/BigOBench", split="train", cache_dir=str(CACHE_DIR))
    classes = sorted(set(str(x) for x in ds["time_complexity_inferred"]))
    cls_str = ", ".join(classes)
    fewshot = (
        f"Classify the worst-case time complexity of the Python program into ONE exact class from: {cls_str}.\n"
        "Output ONLY the Big-O class on the first line.\n\n"
        "```python\nn = int(input())\nprint(n * 2)\n```\nTime complexity: O(1)\n\n"
        "```python\nn = int(input())\na = sorted(map(int, input().split()))\nprint(a[0])\n```\nTime complexity: O(nlogn)\n\n"
    )
    items = []
    for i, r in enumerate(ds):
        items.append(
            {
                "id": f"bigo_{i}_{r['problem_id']}",
                "gold": str(r["time_complexity_inferred"]).strip(),
                "prompt": f"{fewshot}```python\n{r['solution_code'][:1600]}\n```\nTime complexity:",
            }
        )
    return items


def load_gsm8k(n_total: int = 500) -> List[dict]:
    ds = load_dataset("openai/gsm8k", "main", split="test", cache_dir=str(CACHE_DIR))
    fewshot = (
        "Solve each grade-school math problem step by step and end with `#### <number>`.\n\n"
        "Question: Tom has 5 books and buys 3 more. How many books does Tom have?\n"
        "Answer: Tom starts with 5 books and buys 3 more, so 5 + 3 = 8.\n#### 8\n\n"
    )
    items = []
    for i in range(min(n_total, len(ds))):
        r = ds[i]
        gold = r["answer"].split("####")[-1].strip().replace(",", "")
        items.append(
            {
                "id": f"gsm8k_{i}",
                "gold": gold,
                "prompt": f"{fewshot}Question: {r['question']}\nAnswer:",
            }
        )
    return items


def load_humaneval_decompile_o0(n_total: int = 164) -> List[dict]:
    ds = load_dataset("LLM4Binary/decompile-eval", split="train", cache_dir=str(CACHE_DIR))
    items = []
    seen_funcs = set()
    for r in ds:
        if r["opt"] != "O0":
            continue
        if not r["test"] or not r["test"].strip():
            continue
        # Keep first 164 distinct executable HumanEval-style functions
        key = (r["func_name"], r["test"][:80])
        if key in seen_funcs:
            continue
        seen_funcs.add(key)
        asm_txt = (r["asm"] or "")[:2400]
        prompt = (
            "Decompile the following x86_64 assembly function back into equivalent C/C++ source code.\n"
            f"Required headers/dependencies:\n{r['func_dep']}\n\n"
            f"Assembly ({r['func_name']}):\n```asm\n{asm_txt}\n```\n\n"
            f"C/C++ implementation of `{r['func_name']}`:\n```cpp\n"
        )
        items.append(
            {
                "id": f"decomp_{len(items)}_{r['func_name']}",
                "func_name": r["func_name"],
                "func_dep": r["func_dep"],
                "test": r["test"],
                "language": r["language"],
                "prompt": prompt,
            }
        )
        if len(items) >= n_total:
            break
    return items


def load_livecodebench_test6() -> List[dict]:
    p = next(CACHE_DIR.glob("datasets--livecodebench--code_generation_lite/snapshots/*/test6.jsonl"))
    rows = [json.loads(ln) for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()]
    items = []
    for r in rows:
        q = (r.get("question_content") or "")[:2000]
        starter = (r.get("starter_code") or "").strip()
        prompt = (
            "Write a complete Python 3 solution for the following competitive programming problem.\n\n"
            f"Problem ({r.get('question_title', '')}):\n{q}\n\n"
            + (f"Starter code:\n```python\n{starter}\n```\n\n" if starter else "Read from standard input and print to standard output.\n\n")
            + "Solution:\n```python\n"
        )
        items.append(
            {
                "id": r.get("question_id", ""),
                "contest_date": r.get("contest_date", ""),
                "difficulty": r.get("difficulty", ""),
                "public_test_cases": r.get("public_test_cases", ""),
                "starter_code": starter,
                "prompt": prompt,
            }
        )
    return items


def batch_greedy(
    model: AutoModelForCausalLM,
    tok: AutoTokenizer,
    prompts: List[str],
    bs: int,
    max_in: int,
    max_new: int,
    device: torch.device,
) -> List[str]:
    out: List[str] = []
    for st in range(0, len(prompts), bs):
        bp = prompts[st : st + bs]
        enc = tok(bp, return_tensors="pt", padding=True, truncation=True, max_length=max_in).to(device)
        in_len = enc["input_ids"].shape[1]
        with torch.no_grad():
            gen = model.generate(
                **enc, max_new_tokens=max_new, do_sample=False,
                pad_token_id=tok.pad_token_id, eos_token_id=tok.eos_token_id,
            )
        for i in range(len(bp)):
            out.append(tok.decode(gen[i, in_len:], skip_special_tokens=True))
    return out


def dump_model(label: str, model_dir: str, suites: Dict[str, List[dict]], out_dir: pathlib.Path) -> None:
    out_meta = out_dir / f"{label}_wave16_dump.json"
    if out_meta.exists():
        print(f"[SKIP] [{label}] Wave 1.6 already dumped", flush=True)
        return
    t0 = time.time()
    print(f"\n=== [WAVE 1.6 GPU DUMP] [{label}] ({model_dir}) ===", flush=True)
    device = torch.device("cuda:0")
    tok = AutoTokenizer.from_pretrained(model_dir, use_fast=True)
    tok.padding_side = "left"
    if tok.pad_token_id is None:
        tok.pad_token_id = tok.eos_token_id

    model = AutoModelForCausalLM.from_pretrained(
        model_dir, dtype=torch.bfloat16, attn_implementation="sdpa"
    ).to(device)
    model.eval()

    ms_path = pathlib.Path(model_dir) / "model.safetensors"
    model_sha = sha256_file(ms_path) if ms_path.exists() else None

    specs = [
        ("mbpp_plus", 96, 512, 224),
        ("bigobench_static", 128, 1024, 16),
        ("gsm8k_500", 128, 512, 256),
        ("humaneval_decompile_o0", 64, 1536, 256),
        ("livecodebench_test6", 64, 1280, 320),
    ]
    dumps: Dict[str, Any] = {}
    for name, bs, max_in, max_new in specs:
        tb = time.time()
        items = suites[name]
        preds = batch_greedy(model, tok, [it["prompt"] for it in items], bs, max_in, max_new, device)
        jp = out_dir / f"{label}_{name}.jsonl"
        with open(jp, "w", encoding="utf-8") as f:
            for it, pr in zip(items, preds):
                rec = {k: v for k, v in it.items() if k != "prompt"}
                rec["prediction"] = pr
                f.write(json.dumps(rec) + "\n")
        dt = time.time() - tb
        dumps[name] = {"n": len(items), "gen_sec": round(dt, 2), "jsonl_path": str(jp), "sha256": sha256_file(jp)}
        print(f"  [{label}] {name} ({len(items)}) dumped in {dt:.1f}s", flush=True)

    del model
    torch.cuda.empty_cache()

    rec_out = {
        "schema_version": "f01-wave16-extended-dump-v1",
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "label": label,
        "model_dir": model_dir,
        "model_safetensors_sha256": model_sha,
        "total_sec": round(time.time() - t0, 2),
        "dumps": dumps,
    }
    tmp = out_dir / f".{out_meta.name}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(rec_out, f, indent=2)
    os.replace(tmp, out_meta)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", required=True)
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()

    out_dir = pathlib.Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    suites = {
        "mbpp_plus": load_mbpp_plus(),
        "bigobench_static": load_bigobench_static(),
        "gsm8k_500": load_gsm8k(500),
        "humaneval_decompile_o0": load_humaneval_decompile_o0(164),
        "livecodebench_test6": load_livecodebench_test6(),
    }
    print({k: len(v) for k, v in suites.items()}, flush=True)
    for spec in args.models:
        lbl, mdir = spec.split("=", 1)
        dump_model(lbl, mdir, suites, out_dir)


if __name__ == "__main__":
    main()
