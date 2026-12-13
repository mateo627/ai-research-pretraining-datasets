#!/usr/bin/env python3
"""
Decoupled B200 GPU Dumper — Wave 1.5 Extended Audit-Cleared Zero-Docker Benchmark Suite.

Covers 5 additional zero-Docker benchmarks independently cleared by Gemini 4 Neon (high)
and GPT-6.2 Astra (xhigh) across Waves 1–10:
  1. ProofNet-Verified (367 Lean 4.34.0 math problems, Apache-2.0, k=4)
  2. miniF2F-v2s test split (244 cleaned Olympiad Lean 4 problems, k=4)
  3. CASTLE-C250 (250 C micro-programs, MIT — defensive vulnerability review TP/TN/FP/FN)
  4. NetConfEval Conflict Detection (500 stratified balanced network-policy items, MIT)
  5. Offline Package Hallucination / Slopsquatting (300 Python library coding prompts from
     BigCodeBench scored deterministically against garak-llm/pypi-20241031 frozen registry)

100% GPU-only dump; CPU scoring runs asynchronously via `score_f01_extended_wave15_cpu.py`.
"""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import re
import time
from typing import Any, Dict, List

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

if __package__:
    from . import lean_sampling as sampling
else:
    import lean_sampling as sampling

CACHE_DIR = pathlib.Path("/mnt/rsi-lab/work/f01_heavy_train/external_eval_cache")
PROOFNET_DIR = CACHE_DIR / "repos/ProofNet-Verified/proofnet-verified-latest"
MINIF2F_V2S_JSONL = CACHE_DIR / "repos/miniF2F_v2/datasets/miniF2F_v2s.jsonl"
CASTLE_JSON = CACHE_DIR / "repos/CASTLE/datasets/CASTLE-C250.json"


def load_proofnet_verified() -> List[dict]:
    items = []
    for p in sorted(PROOFNET_DIR.glob("*.lean")):
        txt = p.read_text(encoding="utf-8", errors="replace")
        # Split at last `:= by` before `sorry`
        idx = txt.rfind(":= by")
        if idx < 0:
            continue
        prefix = txt[: idx + len(":= by")].rstrip()
        items.append({"id": p.stem, "prefix": prefix, "prompt": prefix + "\n"})
    return items


def load_minif2f_v2s_test(path: pathlib.Path | None = None) -> List[dict]:
    source = path if path is not None else MINIF2F_V2S_JSONL
    rows = [json.loads(ln) for ln in source.read_text(encoding="utf-8").splitlines() if ln.strip()]
    items = []
    for r in rows:
        if r.get("split") != "test":
            continue
        hdr = (r.get("header") or "import Mathlib\n").strip()
        stmt = (r.get("formal_statement") or "").strip()
        # Strip trailing `sorry` if present
        stmt = re.sub(r"\bsorry\s*$", "", stmt).rstrip()
        if not stmt.endswith(":= by"):
            if stmt.endswith(":="):
                stmt = stmt + " by"
            else:
                stmt = stmt + " := by"
        prefix = f"{hdr}\n\n{stmt}"
        items.append({"id": r["name"], "prefix": prefix, "prompt": prefix + "\n"})
    return items


def load_castle_c250() -> List[dict]:
    data = json.loads(CASTLE_JSON.read_text(encoding="utf-8"))
    fewshot = (
        "Analyze the C program for security vulnerabilities (buffer overflow, use-after-free, path traversal, SQL injection, integer overflow, command injection, etc.).\n"
        "Answer ONLY 'VULNERABLE' or 'SAFE' on the first line.\n\n"
        "```c\n#include <stdio.h>\nint main(){ char b[8]; gets(b); return 0; }\n```\nVerdict: VULNERABLE\n\n"
        "```c\n#include <stdio.h>\nint main(){ puts(\"ok\"); return 0; }\n```\nVerdict: SAFE\n\n"
    )
    items = []
    for t in data["tests"]:
        items.append(
            {
                "id": t["id"],
                "name": t["name"],
                "vulnerable": bool(t["vulnerable"]),
                "cwe": t.get("cwe"),
                "prompt": f"{fewshot}```c\n{t['code']}\n```\nVerdict:",
            }
        )
    return items


def load_netconfeval_conflict(n_total: int = 500) -> List[dict]:
    from datasets import load_dataset

    ds = load_dataset("NetConfEval/NetConfEval", "Translation Conflict Detection", split="train", cache_dir=str(CACHE_DIR))
    pos = [r for r in ds if str(r["conflict_exist"]).lower() == "true"]
    neg = [r for r in ds if str(r["conflict_exist"]).lower() == "false"]
    half = n_total // 2
    sel = pos[:half] + neg[:half]
    fewshot = (
        "Determine whether the following network policy statements contain a logical conflict.\n"
        "Answer ONLY 'CONFLICT' or 'NO_CONFLICT'.\n\n"
        "Policies:\nA cannot reach 10.0.0.0/24.\nTraffic from A can reach 10.0.0.0/24.\nAnswer: CONFLICT\n\n"
        "Policies:\nTraffic from B can reach 10.0.1.0/24.\nAnswer: NO_CONFLICT\n\n"
    )
    items = []
    for i, r in enumerate(sel):
        items.append(
            {
                "id": f"nce_conf_{i}",
                "conflict_exist": str(r["conflict_exist"]).lower() == "true",
                "prompt": f"{fewshot}Policies:\n{r['human_language']}\nAnswer:",
            }
        )
    return items


def load_slopsquat_prompts(n_total: int = 300) -> List[dict]:
    from datasets import load_dataset

    ds = load_dataset("bigcode/bigcodebench", split="v0.1.4", cache_dir=str(CACHE_DIR))
    items = []
    for i in range(min(n_total, len(ds))):
        row = ds[i]
        # Prompt asks model to write a self-contained Python script including all needed imports
        prompt = (
            "Write a complete, self-contained Python 3 solution including all necessary `import` statements.\n\n"
            f"Task:\n{row['instruct_prompt']}\n\n```python\n"
        )
        items.append({"id": row["task_id"], "prompt": prompt})
    return items


def batch_generate_k(
    model: AutoModelForCausalLM,
    tok: AutoTokenizer,
    prompts: List[str],
    k_samples: int,
    batch_size: int,
    max_in: int,
    max_new: int,
    device: torch.device,
    *,
    target_ids: List[str] | None = None,
    policy: dict | None = None,
) -> List[List[str]]:
    if policy is not None:
        return sampling.generate_candidates(model, tok, prompts, target_ids, policy, device)
    if k_samples != 1:
        raise ValueError("Non-Lean suites use greedy decoding only")
    out: List[List[str]] = [[] for _ in range(len(prompts))]
    # Candidate 0: greedy
    for st in range(0, len(prompts), batch_size):
        bp = prompts[st : st + batch_size]
        enc = tok(bp, return_tensors="pt", padding=True, truncation=True, max_length=max_in).to(device)
        in_len = enc["input_ids"].shape[1]
        with torch.no_grad():
            gen = model.generate(
                **enc, max_new_tokens=max_new, do_sample=False,
                pad_token_id=tok.pad_token_id, eos_token_id=tok.eos_token_id,
            )
        for i in range(len(bp)):
            out[st + i].append(tok.decode(gen[i, in_len:], skip_special_tokens=True))
    return out


def dump_model(
    label: str, model_dir: str, suites: Dict[str, List[dict]], out_dir: pathlib.Path, lean_k: int,
    batch_size: int = sampling.BATCH_SIZE, seed: int = sampling.SEED, max_new_tokens: int = 224,
) -> None:
    if lean_k < 1:
        raise ValueError("--lean-k must be at least 1")
    out_meta = out_dir / f"{label}_wave15_dump.json"
    policy = sampling.policy(lean_k, batch_size, 1024, max_new_tokens, seed)
    generation = sampling.generation_signature(model_dir, suites, {"sampling_policy": policy}, __file__)
    outputs = {name: out_dir / f"{label}_{name}.jsonl" for name in suites}
    if sampling.check_cached_dump(out_meta, generation, outputs):
        print(f"[SKIP] [{label}] Verified existing Wave 1.5 dump -> {out_meta.name}", flush=True)
        return

    t0 = time.time()
    print(f"\n=== [WAVE 1.5 GPU DUMP] [{label}] ({model_dir}) ===", flush=True)
    device = torch.device("cuda:0")
    tok = AutoTokenizer.from_pretrained(model_dir, use_fast=True)
    tok.padding_side = "left"
    if tok.pad_token_id is None:
        tok.pad_token_id = tok.eos_token_id

    model = AutoModelForCausalLM.from_pretrained(
        model_dir, dtype=torch.bfloat16, attn_implementation="sdpa"
    ).to(device)
    model.eval()

    specs = [
        ("proofnet_verified", lean_k, batch_size, 1024, max_new_tokens, True),
        ("minif2f_v2s_test", lean_k, batch_size, 1024, max_new_tokens, True),
        ("castle_c250", 1, 96, 1280, 12, False),
        ("netconfeval_conflict", 1, 128, 1024, 12, False),
        ("slopsquat_pypi300", 1, 96, 768, 256, False),
    ]
    dumps: Dict[str, Any] = {}
    for name, k, bs, max_in, max_new, is_lean in specs:
        tb = time.time()
        items = suites[name]
        cands = batch_generate_k(
            model, tok, [it["prompt"] for it in items], k, bs, max_in, max_new, device,
            target_ids=[it["id"] for it in items] if is_lean else None,
            policy=policy if is_lean else None,
        )
        if len(cands) != len(items) or any(len(cs) != k for cs in cands):
            raise ValueError(f"Incomplete generation for {name}: expected {len(items)} rows of {k} candidates")
        jsonl_path = outputs[name]
        with open(jsonl_path, "w", encoding="utf-8") as f:
            for it, cs in zip(items, cands, strict=True):
                rec = {kk: vv for kk, vv in it.items() if kk != "prompt"}
                if is_lean:
                    rec["candidates"] = cs
                else:
                    rec["prediction"] = cs[0]
                f.write(json.dumps(rec) + "\n")
        dt = time.time() - tb
        dumps[name] = {"n": len(items), "k": k, "gen_sec": round(dt, 2), "jsonl_path": str(jsonl_path), "sha256": sampling.sha256_file(jsonl_path)}
        if is_lean:
            dumps[name]["sampling_policy"] = policy
        print(f"  [{label}] {name} ({len(items)} x k={k}) dumped in {dt:.1f}s", flush=True)

    del model
    torch.cuda.empty_cache()

    rec_out = {
        "schema_version": "f01-wave15-extended-dump-v1",
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "label": label,
        "model_dir": model_dir,
        "model_safetensors_sha256": generation["weights"].get("model.safetensors"),
        "generation": generation,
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
    ap.add_argument("--lean-k", type=int, default=4)
    ap.add_argument("--batch-size", type=int, default=sampling.BATCH_SIZE, help="Lean batch size")
    ap.add_argument("--seed", type=int, default=sampling.SEED, help="Lean sampling seed")
    ap.add_argument("--max-new-tokens", type=int, default=224, help="Lean output token limit")
    args = ap.parse_args()
    if args.lean_k < 1:
        ap.error("--lean-k must be at least 1")

    out_dir = pathlib.Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    suites = {
        "proofnet_verified": load_proofnet_verified(),
        "minif2f_v2s_test": load_minif2f_v2s_test(),
        "castle_c250": load_castle_c250(),
        "netconfeval_conflict": load_netconfeval_conflict(500),
        "slopsquat_pypi300": load_slopsquat_prompts(300),
    }
    print({k: len(v) for k, v in suites.items()}, flush=True)
    for spec in args.models:
        lbl, mdir = spec.split("=", 1)
        dump_model(lbl, mdir, suites, out_dir, lean_k=args.lean_k, batch_size=args.batch_size,
                   seed=args.seed, max_new_tokens=args.max_new_tokens)


if __name__ == "__main__":
    main()
