#!/usr/bin/env python3
"""
Decoupled B200 GPU Dumper — Wave 1.8 General Reasoning, Symbolic BBH, CRUXEval-I & DS-1000 (9 More Tracks).

Brings our locally cached, zero-Docker brute-force suite to 36 distinct evaluation tracks!
  Exact single-forward-pass logprob (zero decoding noise, ~12s total/model!):
    1. MMLU-Pro STEM/CS/Math/Law (1,000 10-option items, 10% chance floor)
    2. ARC-Challenge (1,172 science reasoning items)
    3. BoolQ (1,000 reading comprehension anti-forgetting items)
    4. BBH Boolean Expressions (250 True/False formal logic)
    5. BBH Tracking Shuffled Objects 5 (250 5-option multi-hop state tracking)
    6. BBH Logical Deduction 5 (250 5-option formal constraint satisfaction)
  Batched greedy generation dumps (scored on CPU by `score_f01_extended_wave18_cpu.py`):
    7. BBH Dyck Languages (250 formal stack/parenthesis closure — great for F02-REC depth!)
    8. CRUXEval-I (800 backward input-prediction tasks)
    9. DS-1000 (300 numerical Python data-science tasks)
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


def score_choice_logprob(
    model: AutoModelForCausalLM,
    tok: AutoTokenizer,
    items: List[dict],
    choices: List[str],
    batch_size: int = 64,
    max_len: int = 768,
    device: torch.device = torch.device("cuda:0"),
) -> Dict[str, Any]:
    choice_ids = [tok.encode(" " + c, add_special_tokens=False)[-1] for c in choices]
    correct = 0
    for st in range(0, len(items), batch_size):
        batch = items[st : st + batch_size]
        enc = tok([b["prompt"] for b in batch], return_tensors="pt", padding=True, truncation=True, max_length=max_len).to(device)
        with torch.no_grad():
            logits = model(**enc, use_cache=False).logits[:, -1, :]
            c_logits = logits[:, choice_ids]
            preds = c_logits.argmax(dim=-1).cpu().tolist()
        for it, p_idx in zip(batch, preds):
            if choices[p_idx] == it["gold"]:
                correct += 1
    return {"n": len(items), "correct": correct, "acc_pct": round(100.0 * correct / max(len(items), 1), 2)}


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


def load_wave18_suites() -> Dict[str, Any]:
    mcq: Dict[str, Any] = {}

    # 1. MMLU-Pro (1,000 items across math/computer science/physics/engineering/philosophy)
    ds_mp = load_dataset("TIGER-Lab/MMLU-Pro", split="test", cache_dir=str(CACHE_DIR))
    letters10 = list("ABCDEFGHIJ")
    mp_rows = []
    target_cats = {"math", "computer science", "physics", "engineering", "chemistry", "philosophy", "economics"}
    for r in ds_mp:
        if r.get("category") in target_cats and len(r["options"]) == 10:
            opts = "\n".join(f"{letters10[i]}. {opt}" for i, opt in enumerate(r["options"]))
            p = f"Question: {r['question']}\n{opts}\nAnswer:"
            mp_rows.append({"id": str(r["question_id"]), "prompt": p, "gold": r["answer"]})
            if len(mp_rows) >= 1000:
                break
    mcq["mmlu_pro_stem1000"] = (mp_rows, letters10)

    # 2. ARC-Challenge (1,172)
    ds_arc = load_dataset("allenai/ai2_arc", "ARC-Challenge", split="test", cache_dir=str(CACHE_DIR))
    arc_rows = []
    num2let = {"1": "A", "2": "B", "3": "C", "4": "D"}
    for r in ds_arc:
        lbls = r["choices"]["label"]
        txts = r["choices"]["text"]
        if len(txts) != 4:
            continue
        gold = num2let.get(r["answerKey"], r["answerKey"])
        if gold not in ("A", "B", "C", "D"):
            continue
        opts = "\n".join(f"{'ABCD'[i]}. {txts[i]}" for i in range(4))
        arc_rows.append({"id": r["id"], "prompt": f"Question: {r['question']}\n{opts}\nAnswer:", "gold": gold})
    mcq["arc_challenge"] = (arc_rows, list("ABCD"))

    # 3. BoolQ (1,000)
    ds_bq = load_dataset("google/boolq", split="validation", cache_dir=str(CACHE_DIR))
    bq_rows = [
        {
            "id": f"boolq_{i}",
            "prompt": f"Passage: {r['passage'][:1200]}\nQuestion: {r['question']}?\nAnswer (Yes or No):",
            "gold": "Yes" if r["answer"] else "No",
        }
        for i, r in enumerate(ds_bq.select(range(1000)))
    ]
    mcq["boolq_1000"] = (bq_rows, ["Yes", "No"])

    # 4. BBH Boolean Expressions (250)
    ds_bb = load_dataset("lukaemon/bbh", "boolean_expressions", split="test", cache_dir=str(CACHE_DIR))
    bb_rows = [
        {
            "id": f"bbh_bool_{i}",
            "prompt": f"Evaluate the boolean expression.\nExpression: {r['input']}\nAnswer (True or False):",
            "gold": r["target"].strip(),
        }
        for i, r in enumerate(ds_bb)
    ]
    mcq["bbh_boolean"] = (bb_rows, ["True", "False"])

    # 5 & 6. BBH Tracking Shuffled Objects (5) & Logical Deduction (5)
    for tag, cfg in [("bbh_track5", "tracking_shuffled_objects_five_objects"), ("bbh_deduct5", "logical_deduction_five_objects")]:
        ds_b = load_dataset("lukaemon/bbh", cfg, split="test", cache_dir=str(CACHE_DIR))
        rows = []
        for i, r in enumerate(ds_b):
            g = r["target"].strip().strip("()")
            if g in ("A", "B", "C", "D", "E"):
                rows.append({"id": f"{tag}_{i}", "prompt": f"{r['input']}\nAnswer letter (A-E):", "gold": g})
        mcq[tag] = (rows, list("ABCDE"))

    gen: Dict[str, List[dict]] = {}
    # 7. BBH Dyck Languages (250)
    ds_dyck = load_dataset("lukaemon/bbh", "dyck_languages", split="test", cache_dir=str(CACHE_DIR))
    dyck_few = (
        "Complete the rest of the sequence, making sure that the parentheses are closed properly.\n"
        "Input: [ { ( )\nOutput: } ]\n\n"
        "Input: < ( [ ] )\nOutput: >\n\n"
    )
    gen["bbh_dyck"] = [
        {"id": f"dyck_{i}", "gold": r["target"].strip(), "prompt": f"{dyck_few}{r['input']}\nOutput:"}
        for i, r in enumerate(ds_dyck)
    ]

    # 8. CRUXEval-I (800 backward input prediction)
    ds_crux = load_dataset("cruxeval-org/cruxeval", split="test", cache_dir=str(CACHE_DIR))
    cruxi_few = (
        "Find an input argument `x` such that `f(x)` returns the given output.\n\n"
        "```python\ndef f(x):\n    return x + 1\n# Expected output: 3\n# Input:\nassert f(2) == 3\n```\n\n"
    )
    gen["cruxeval_i"] = [
        {
            "id": r["id"],
            "code": r["code"],
            "gold_output": r["output"],
            "gold_input": r["input"],
            "prompt": f"{cruxi_few}```python\n{r['code']}\n# Expected output: {r['output']}\n# Input:\nassert f(",
        }
        for r in ds_crux
    ]

    # 9. DS-1000 (300 stratified numerical Python tasks)
    ds_1k = load_dataset("xlangai/DS-1000", split="test", cache_dir=str(CACHE_DIR))
    gen["ds1000_300"] = [
        {
            "id": f"ds1000_{i}",
            "library": r["metadata"].get("library", ""),
            "code_context": r["code_context"],
            "prompt": r["prompt"],
        }
        for i, r in enumerate(ds_1k.select(range(0, 900, 3)))
    ]
    return {"mcq": mcq, "gen": gen}


def dump_model(label: str, model_dir: str, suites: Dict[str, Any], out_dir: pathlib.Path) -> None:
    out_meta = out_dir / f"{label}_wave18_dump.json"
    if out_meta.exists():
        print(f"[SKIP] [{label}] Wave 1.8 already dumped", flush=True)
        return
    t0 = time.time()
    print(f"\n=== [WAVE 1.8 GPU DUMP] [{label}] ({model_dir}) ===", flush=True)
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
    for name, (items, choices) in suites["mcq"].items():
        mcq_scores[name] = score_choice_logprob(model, tok, items, choices, batch_size=64, device=device)
    print(f"  [{label}] MCQ/BBH logprob scores: { {k: v['acc_pct'] for k, v in mcq_scores.items()} }", flush=True)

    specs = [
        ("bbh_dyck", 128, 512, 24),
        ("cruxeval_i", 128, 768, 48),
        ("ds1000_300", 64, 1024, 192),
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
        "schema_version": "f01-wave18-extended-dump-v1",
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
    suites = load_wave18_suites()
    for spec in args.models:
        lbl, mdir = spec.split("=", 1)
        dump_model(lbl, mdir, suites, out_dir)


if __name__ == "__main__":
    main()
