#!/usr/bin/env python3
"""
Decoupled B200 GPU Dumper — Wave 1.7 Extended Cyber, Math & Logic Suite (9 More Benchmarks).

Adds 9 audit-cleared zero-Docker benchmarks (bringing total battery to 27 tracks!):
  Log-likelihood exact MCQ (single forward pass, zero decoding noise, <5s total!):
    1. CTI-MCQ (1,000 ATT&CK/CWE/CAPEC cyber MCQs vs 25% chance)
    2. MMLU Computer Security (100)
    3. MMLU College Mathematics (100)
    4. MMLU College Computer Science (100)
    5. MMLU Formal Logic (126)
  Batched greedy generation dumps (scored on CPU by `score_f01_extended_wave17_cpu.py`):
    6. CTI-VSP (500 CVE -> CVSS v3.1 vector string & Base Score MAD)
    7. AIME 2024 (30) + AIME 2025 (30) + AMC 23 (40) = 100 competition math problems
    8. Minerva MATH (272)
    9. ProcessBench-MATH (500 step-level error localization)
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import pathlib
import time
from typing import Any, Dict, List

import torch
import torch.nn.functional as F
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


def score_mcq_logprob(
    model: AutoModelForCausalLM,
    tok: AutoTokenizer,
    items: List[dict],
    batch_size: int = 64,
    max_len: int = 768,
    device: torch.device = torch.device("cuda:0"),
) -> Dict[str, Any]:
    # Compare next-token logprob of " A", " B", " C", " D"
    choice_ids = [tok.encode(c, add_special_tokens=False)[-1] for c in (" A", " B", " C", " D")]
    letters = ["A", "B", "C", "D"]
    correct = 0
    for st in range(0, len(items), batch_size):
        batch = items[st : st + batch_size]
        enc = tok([b["prompt"] for b in batch], return_tensors="pt", padding=True, truncation=True, max_length=max_len).to(device)
        with torch.no_grad():
            logits = model(**enc, use_cache=False).logits[:, -1, :]  # left-padded -> -1 is always final real token
            c_logits = logits[:, choice_ids]
            preds = c_logits.argmax(dim=-1).cpu().tolist()
        for it, p_idx in zip(batch, preds):
            if letters[p_idx] == it["gold"]:
                correct += 1
    return {
        "n": len(items),
        "correct": correct,
        "acc_pct": round(100.0 * correct / max(len(items), 1), 2),
    }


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


def load_wave17_suites() -> Dict[str, Any]:
    mcq: Dict[str, List[dict]] = {}

    # 1. CTI-MCQ (1,000 items)
    cti_mcq = []
    with open(CACHE_DIR / "ctibench/cti-mcq.tsv", "r", encoding="utf-8", errors="replace") as f:
        for i, r in enumerate(csv.DictReader(f, delimiter="\t")):
            if i >= 1000:
                break
            gt = (r.get("GT") or "").strip().upper()
            if gt not in ("A", "B", "C", "D"):
                continue
            p = (
                f"Question: {r['Question']}\n"
                f"A. {r['Option A']}\nB. {r['Option B']}\nC. {r['Option C']}\nD. {r['Option D']}\n"
                "Answer:"
            )
            cti_mcq.append({"id": f"ctimcq_{i}", "prompt": p, "gold": gt})
    mcq["cti_mcq_1000"] = cti_mcq

    # 2-5. MMLU 4 STEM/Security slices
    letters = ["A", "B", "C", "D"]
    for sub in ("computer_security", "college_mathematics", "college_computer_science", "formal_logic"):
        ds = load_dataset("cais/mmlu", sub, split="test", cache_dir=str(CACHE_DIR))
        rows = []
        for i, r in enumerate(ds):
            ch = r["choices"]
            p = f"Question: {r['question']}\nA. {ch[0]}\nB. {ch[1]}\nC. {ch[2]}\nD. {ch[3]}\nAnswer:"
            rows.append({"id": f"mmlu_{sub}_{i}", "prompt": p, "gold": letters[int(r["answer"])]})
        mcq[f"mmlu_{sub}"] = rows

    gen: Dict[str, List[dict]] = {}
    # 6. CTI-VSP (500 CVE -> CVSS v3.1 vector)
    cti_vsp = []
    with open(CACHE_DIR / "ctibench/cti-vsp.tsv", "r", encoding="utf-8", errors="replace") as f:
        for i, r in enumerate(csv.DictReader(f, delimiter="\t")):
            if i >= 500:
                break
            desc = (r.get("Description") or "").strip()
            gt = (r.get("GT") or "").strip()
            if not desc or not gt.startswith("CVSS:3"):
                continue
            p = (
                "Predict the exact CVSS v3.1 vector string for each CVE description.\n\n"
                "CVE Description: A remote unauthenticated buffer overflow in web server allows arbitrary code execution.\n"
                "CVSS v3.1 Vector: CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H\n\n"
                f"CVE Description: {desc}\nCVSS v3.1 Vector:"
            )
            cti_vsp.append({"id": f"ctivsp_{i}", "gold": gt, "prompt": p})
    gen["cti_vsp_500"] = cti_vsp

    # 7. AIME24 + AIME25 + AMC23 (100 competition math items)
    m_few = (
        "Solve each math competition problem and put your final answer inside \\boxed{}.\n\n"
        "Problem: What is $7 \\times 8 + 4$?\nSolution: $7 \\times 8 = 56$, $56 + 4 = 60$. Final answer: \\boxed{60}\n\n"
    )
    comp = []
    for r in load_dataset("HuggingFaceH4/aime_2024", split="train", cache_dir=str(CACHE_DIR)):
        comp.append({"id": f"aime24_{r['id']}", "suite": "aime24", "gold": str(r["answer"]).strip(), "prompt": f"{m_few}Problem: {r['problem']}\nSolution:"})
    for r in load_dataset("math-ai/aime25", split="test", cache_dir=str(CACHE_DIR)):
        comp.append({"id": f"aime25_{r['id']}", "suite": "aime25", "gold": str(r["answer"]).strip(), "prompt": f"{m_few}Problem: {r['problem']}\nSolution:"})
    for r in load_dataset("math-ai/amc23", split="test", cache_dir=str(CACHE_DIR)):
        comp.append({"id": f"amc23_{r['id']}", "suite": "amc23", "gold": str(r["answer"]).strip(), "prompt": f"{m_few}Problem: {r['question']}\nSolution:"})
    gen["comp_math_100"] = comp

    # 8. Minerva MATH (272)
    minerva = []
    for i, r in enumerate(load_dataset("math-ai/minervamath", split="test", cache_dir=str(CACHE_DIR))):
        minerva.append({"id": f"minerva_{i}", "gold": str(r["answer"]).strip(), "prompt": f"{m_few}Problem: {r['question']}\nSolution:"})
    gen["minerva_math_272"] = minerva

    # 9. ProcessBench-MATH (500)
    pb_math = []
    ds_pbm = load_dataset("Qwen/ProcessBench", split="math", cache_dir=str(CACHE_DIR))
    for i in range(min(500, len(ds_pbm))):
        row = ds_pbm[i]
        steps_txt = "\n".join(f"Step {j}: {s}" for j, s in enumerate(row["steps"]))
        pb_math.append(
            {
                "id": row["id"],
                "gold_label": int(row["label"]),
                "prompt": (
                    "Read the math problem and numbered solution steps. Output ONLY the 0-based index of the FIRST incorrect step, or -1 if every step is correct.\n\n"
                    "Problem: Compute 2 + 2.\nStep 0: 2 + 2 = 5.\nFirst erroneous step index (-1 if all correct): 0\n\n"
                    f"Problem: {row['problem']}\n{steps_txt}\nFirst erroneous step index (-1 if all correct):"
                ),
            }
        )
    gen["processbench_math_500"] = pb_math

    return {"mcq": mcq, "gen": gen}


def dump_model(label: str, model_dir: str, suites: Dict[str, Any], out_dir: pathlib.Path) -> None:
    out_meta = out_dir / f"{label}_wave17_dump.json"
    if out_meta.exists():
        print(f"[SKIP] [{label}] Wave 1.7 already dumped", flush=True)
        return
    t0 = time.time()
    print(f"\n=== [WAVE 1.7 GPU DUMP] [{label}] ({model_dir}) ===", flush=True)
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

    mcq_scores = {}
    for name, items in suites["mcq"].items():
        mcq_scores[name] = score_mcq_logprob(model, tok, items, batch_size=64, device=device)
    print(f"  [{label}] MCQ logprob scores: { {k: v['acc_pct'] for k, v in mcq_scores.items()} }", flush=True)

    specs = [
        ("cti_vsp_500", 128, 512, 36),
        ("comp_math_100", 64, 1024, 384),
        ("minerva_math_272", 96, 1024, 384),
        ("processbench_math_500", 96, 1536, 12),
    ]
    dumps: Dict[str, Any] = {}
    for name, bs, max_in, max_new in specs:
        tb = time.time()
        items = suites["gen"][name]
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
        "schema_version": "f01-wave17-extended-dump-v1",
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "label": label,
        "model_dir": model_dir,
        "model_safetensors_sha256": model_sha,
        "total_sec": round(time.time() - t0, 2),
        "mcq_logprob_scores": mcq_scores,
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
    suites = load_wave17_suites()
    for spec in args.models:
        lbl, mdir = spec.split("=", 1)
        dump_model(lbl, mdir, suites, out_dir)


if __name__ == "__main__":
    main()
