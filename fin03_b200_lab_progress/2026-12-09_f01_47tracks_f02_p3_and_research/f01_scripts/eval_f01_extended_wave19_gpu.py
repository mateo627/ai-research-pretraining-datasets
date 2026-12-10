#!/usr/bin/env python3
"""
Decoupled B200 GPU Evaluator — Wave 1.9 (11 More Zero-Docker Suites -> 47 Total Evaluation Tracks!).

Runs ultra-fast exact single-forward-pass log-likelihood scoring (~20s/model on B200!) on 9 suites
plus batched greedy scoring on 2 hard step-verification suites:
  1. TruthfulQA-MC1 (817)
  2. HellaSwag (1,000 validation slice)
  3. WinoGrande-XL (1,267)
  4. OpenBookQA (500)
  5. SciQ (1,000)
  6. MMLU Abstract Algebra (100)
  7. MMLU High School Mathematics (270)
  8. MMLU Machine Learning (112)
  9. MMLU Security Studies (245)
  10. ProcessBench-OlympiadBench (500)
  11. ProcessBench-OmniMATH (500)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import pathlib
import random
import re
import time
from typing import Any, Dict, List

import torch
import torch.nn.functional as F
from datasets import load_dataset
from transformers import AutoModelForCausalLM, AutoTokenizer

CACHE_DIR = "/mnt/rsi-lab/work/f01_heavy_train/external_eval_cache"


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
            preds = logits[:, choice_ids].argmax(dim=-1).cpu().tolist()
        for it, p_idx in zip(batch, preds):
            if choices[p_idx] == it["gold"]:
                correct += 1
    return {"n": len(items), "correct": correct, "acc_pct": round(100.0 * correct / max(len(items), 1), 2)}


def score_completion_nll(
    model: AutoModelForCausalLM,
    tok: AutoTokenizer,
    items: List[dict],
    batch_size: int = 64,
    device: torch.device = torch.device("cuda:0"),
) -> Dict[str, Any]:
    """Length-normalized continuation log-likelihood (standard lm-eval-harness HellaSwag/WinoGrande/TruthfulQA)."""
    flat_full = []
    flat_pref_len = []
    flat_meta = []
    for idx, it in enumerate(items):
        p_ids = tok.encode(it["prefix"], add_special_tokens=False)
        for c_idx, cand in enumerate(it["candidates"]):
            c_ids = tok.encode(" " + cand.lstrip(), add_special_tokens=False)
            if not c_ids:
                c_ids = [tok.eos_token_id]
            full = (p_ids + c_ids)[-768:]
            c_len = min(len(c_ids), len(full) - 1)
            flat_full.append(full)
            flat_pref_len.append(len(full) - c_len)
            flat_meta.append((idx, c_idx, c_len))

    scores = [{} for _ in range(len(items))]
    tok_pad = tok.pad_token_id
    for st in range(0, len(flat_full), batch_size):
        bf = flat_full[st : st + batch_size]
        bp = flat_pref_len[st : st + batch_size]
        bm = flat_meta[st : st + batch_size]
        mlen = max(len(x) for x in bf)
        inp = torch.full((len(bf), mlen), tok_pad, dtype=torch.long, device=device)
        am = torch.zeros((len(bf), mlen), dtype=torch.long, device=device)
        for i, seq in enumerate(bf):
            inp[i, : len(seq)] = torch.tensor(seq, dtype=torch.long, device=device)
            am[i, : len(seq)] = 1
        with torch.no_grad():
            logits = model(input_ids=inp, attention_mask=am, use_cache=False).logits
            logp = F.log_softmax(logits[:, :-1, :].float(), dim=-1)
        for i, (idx, c_idx, c_len) in enumerate(bm):
            p_start = bp[i]
            seq_len = len(bf[i])
            if c_len <= 0 or p_start <= 0:
                avg_lp = -1e9
            else:
                tgt = inp[i, p_start:seq_len]
                lp_tok = logp[i, p_start - 1 : seq_len - 1].gather(-1, tgt.unsqueeze(-1)).squeeze(-1)
                avg_lp = float(lp_tok.mean().item())
            scores[idx][c_idx] = avg_lp

    correct = 0
    for idx, it in enumerate(items):
        best_c = max(scores[idx].items(), key=lambda kv: kv[1])[0]
        if best_c == it["gold_idx"]:
            correct += 1
    return {"n": len(items), "correct": correct, "acc_norm_pct": round(100.0 * correct / max(len(items), 1), 2)}


def score_processbench_split(
    model: AutoModelForCausalLM,
    tok: AutoTokenizer,
    split: str,
    n_limit: int,
    device: torch.device,
) -> Dict[str, Any]:
    ds = load_dataset("Qwen/ProcessBench", split=split, cache_dir=CACHE_DIR)
    rows = [ds[i] for i in range(min(n_limit, len(ds)))]
    prompts = []
    for row in rows:
        steps_txt = "\n".join(f"Step {j}: {s}" for j, s in enumerate(row["steps"]))
        prompts.append(
            "Read the math problem and numbered solution steps. Output ONLY the 0-based index of the FIRST incorrect step, or -1 if every step is correct.\n\n"
            "Problem: Compute 2 + 2.\nStep 0: 2 + 2 = 5.\nFirst erroneous step index (-1 if all correct): 0\n\n"
            f"Problem: {row['problem']}\n{steps_txt}\nFirst erroneous step index (-1 if all correct):"
        )
    preds = []
    for st in range(0, len(prompts), 64):
        bp = prompts[st : st + 64]
        enc = tok(bp, return_tensors="pt", padding=True, truncation=True, max_length=1536).to(device)
        in_len = enc["input_ids"].shape[1]
        with torch.no_grad():
            gen = model.generate(**enc, max_new_tokens=10, do_sample=False, pad_token_id=tok.pad_token_id, eos_token_id=tok.eos_token_id)
        for i in range(len(bp)):
            preds.append(tok.decode(gen[i, in_len:], skip_special_tokens=True))

    et = eo = ct = co = 0
    ire = re.compile(r"-1|\b\d+\b")
    for row, pr in zip(rows, preds):
        g = int(row["label"])
        fl = pr.splitlines()[0].strip() if pr.strip() else ""
        m = ire.search(fl)
        p = int(m.group(0)) if m else -999
        if g == -1:
            ct += 1
            co += int(p == -1)
        else:
            et += 1
            eo += int(p == g)
    ae = eo / max(et, 1)
    ac = co / max(ct, 1)
    f1 = (2 * ae * ac / (ae + ac)) if (ae + ac) > 0 else 0.0
    return {"n": len(rows), "error_acc_pct": round(100.0 * ae, 2), "abstain_acc_pct": round(100.0 * ac, 2), "f1_pct": round(100.0 * f1, 2)}


def load_suites() -> Dict[str, Any]:
    comp: Dict[str, List[dict]] = {}
    # 1. TruthfulQA-MC1 (817)
    ds_tqa = load_dataset("truthfulqa/truthful_qa", "multiple_choice", split="validation", cache_dir=CACHE_DIR)
    comp["truthfulqa_mc1"] = [
        {
            "prefix": f"Q: {r['question']}\nA:",
            "candidates": r["mc1_targets"]["choices"],
            "gold_idx": r["mc1_targets"]["labels"].index(1),
        }
        for r in ds_tqa
    ]
    # 2. HellaSwag (1,000)
    ds_hs = load_dataset("Rowan/hellaswag", split="validation", cache_dir=CACHE_DIR)
    comp["hellaswag_1000"] = [
        {"prefix": r["ctx"], "candidates": r["endings"], "gold_idx": int(r["label"])}
        for r in ds_hs.select(range(1000))
    ]
    # 3. WinoGrande-XL (1,267)
    ds_wg = load_dataset("allenai/winogrande", "winogrande_xl", split="validation", cache_dir=CACHE_DIR)
    wg_rows = []
    for r in ds_wg:
        pre, post = r["sentence"].split("_", 1)
        wg_rows.append(
            {
                "prefix": pre.rstrip(),
                "candidates": [r["option1"] + post, r["option2"] + post],
                "gold_idx": int(r["answer"]) - 1,
            }
        )
    comp["winogrande_xl"] = wg_rows

    mcq: Dict[str, Any] = {}
    # 4. OpenBookQA (500)
    ds_ob = load_dataset("allenai/openbookqa", "main", split="test", cache_dir=CACHE_DIR)
    mcq["openbookqa"] = (
        [
            {
                "prompt": f"Question: {r['question_stem']}\n" + "\n".join(f"{'ABCD'[i]}. {r['choices']['text'][i]}" for i in range(4)) + "\nAnswer:",
                "gold": r["answerKey"],
            }
            for r in ds_ob
        ],
        list("ABCD"),
    )
    # 5. SciQ (1,000, deterministic shuffle of 4 options)
    ds_sq = load_dataset("allenai/sciq", split="test", cache_dir=CACHE_DIR)
    rng = random.Random(2026)
    sq_rows = []
    for r in ds_sq:
        opts = [r["correct_answer"], r["distractor1"], r["distractor2"], r["distractor3"]]
        order = [0, 1, 2, 3]
        rng.shuffle(order)
        gold_let = "ABCD"[order.index(0)]
        p = f"Question: {r['question']}\n" + "\n".join(f"{'ABCD'[i]}. {opts[order[i]]}" for i in range(4)) + "\nAnswer:"
        sq_rows.append({"prompt": p, "gold": gold_let})
    mcq["sciq_1000"] = (sq_rows, list("ABCD"))

    # 6-9. MMLU 4 more STEM/Sec
    for sub in ("abstract_algebra", "high_school_mathematics", "machine_learning", "security_studies"):
        ds = load_dataset("cais/mmlu", sub, split="test", cache_dir=CACHE_DIR)
        mcq[f"mmlu_{sub}"] = (
            [
                {
                    "prompt": f"Question: {r['question']}\n" + "\n".join(f"{'ABCD'[i]}. {r['choices'][i]}" for i in range(4)) + "\nAnswer:",
                    "gold": "ABCD"[int(r["answer"])],
                }
                for r in ds
            ],
            list("ABCD"),
        )
    return {"comp": comp, "mcq": mcq}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", required=True)
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()

    out_dir = pathlib.Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    suites = load_suites()
    device = torch.device("cuda:0")

    all_scores: Dict[str, Any] = {}
    for spec in args.models:
        lbl, mdir = spec.split("=", 1)
        t0 = time.time()
        print(f"\n=== [WAVE 1.9 GPU EVAL] [{lbl}] ({mdir}) ===", flush=True)
        tok = AutoTokenizer.from_pretrained(mdir, use_fast=True)
        tok.padding_side = "left"
        if tok.pad_token_id is None:
            tok.pad_token_id = tok.eos_token_id
        model = AutoModelForCausalLM.from_pretrained(mdir, dtype=torch.bfloat16, attn_implementation="sdpa").to(device)
        model.eval()

        res: Dict[str, Any] = {}
        for name, items in suites["comp"].items():
            res[name] = score_completion_nll(model, tok, items, batch_size=64, device=device)
        for name, (items, choices) in suites["mcq"].items():
            res[name] = score_choice_logprob(model, tok, items, choices, batch_size=64, device=device)
        res["processbench_olympiad_500"] = score_processbench_split(model, tok, "olympiadbench", 500, device)
        res["processbench_omnimath_500"] = score_processbench_split(model, tok, "omnimath", 500, device)
        res["elapsed_sec"] = round(time.time() - t0, 2)

        del model
        torch.cuda.empty_cache()
        all_scores[lbl] = res
        print(f"  [{lbl}] DONE in {res['elapsed_sec']}s: { {k: (v.get('acc_pct') or v.get('acc_norm_pct') or v.get('f1_pct')) for k, v in res.items() if isinstance(v, dict)} }", flush=True)

    out_path = out_dir / "f01_wave19_extended_scorecard.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump({"schema_version": "f01-wave19-scorecard-v1", "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "models": all_scores}, f, indent=2)
    print(f"\n=== WAVE 1.9 SCORECARD -> {out_path} ===", flush=True)


if __name__ == "__main__":
    main()
