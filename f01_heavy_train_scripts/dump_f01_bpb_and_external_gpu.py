#!/usr/bin/env python3
"""
Decoupled B200 GPU Dumper for F01 6-Arm Continuous BPB + 5 Zero-Docker External Benchmarks.

Runs the B200 at ~100% utilization with ZERO CPU execution blocking:
  1. Continuous Held-Out Bits-Per-Byte (BPB) & NLL on ALL 4 validation streams:
       - val_sft_proof  (sft_val_tokens.bin / sft_val_mask.bin, masked proof tokens)
       - val_lean_oai   (cpt_val_oai.bin)
       - val_finemath4  (hf_finemath4_val.bin, first 512K tokens)
       - val_finewebedu (hf_finewebedu_val.bin, first 512K tokens)
  2. Batched Greedy Generation Dumps (JSONL) on 5 Audit-Cleared Zero-Docker Benchmarks:
       - CRUXEval-O (800 Python output-prediction tasks)          [Astra Wave 3 F01 pick]
       - HumanEval+ (164 Python code-gen tasks w/ EvalPlus tests) [Astra Wave 1 F01 pick]
       - MATH-500   (500 competition math problems)               [Anti-forgetting / transfer]
       - CTI-RCM    (999 CVE -> CWE root-cause mapping tasks)     [Astra Wave 4a cyber pick]
       - ProcessBench-GSM8K (400 step-level error-loc tasks)      [Astra Wave 4b verifier pick]

All datasets are loaded from the pre-cached local directory:
  /mnt/rsi-lab/work/f01_heavy_train/external_eval_cache
Outputs are saved per-model in `--out-dir` for immediate async CPU scoring by
`score_f01_external_cpu.py`.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import pathlib
import time
from typing import Any, Dict, List, Optional

import numpy as np
import torch
import torch.nn.functional as F
from datasets import load_dataset
from transformers import AutoModelForCausalLM, AutoTokenizer

DATA_DIR = pathlib.Path("/mnt/rsi-lab/work/f01_heavy_train/data")
CACHE_DIR = "/mnt/rsi-lab/work/f01_heavy_train/external_eval_cache"
CTI_RCM_TSV = pathlib.Path(CACHE_DIR) / "ctibench/cti-rcm.tsv"


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(1 << 20)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def compute_stream_bpb(
    model: AutoModelForCausalLM,
    tok: AutoTokenizer,
    tokens_path: pathlib.Path,
    mask_path: Optional[pathlib.Path],
    seq_len: int = 2048,
    max_chunks: int = 128,
    batch_size: int = 16,
    device: torch.device = torch.device("cuda:0"),
) -> Dict[str, Any]:
    toks = np.memmap(tokens_path, dtype=np.uint32, mode="r")
    n_full = min(max_chunks, len(toks) // seq_len)
    t_arr = np.array(toks[: n_full * seq_len], dtype=np.int64).reshape(n_full, seq_len)
    if mask_path is not None:
        mask = np.memmap(mask_path, dtype=np.uint8, mode="r")
        m_arr = np.array(mask[: n_full * seq_len], dtype=np.uint8).reshape(n_full, seq_len)
    else:
        m_arr = np.ones_like(t_arr, dtype=np.uint8)

    total_nll = 0.0
    total_toks = 0
    total_bytes = 0

    with torch.no_grad():
        for st in range(0, n_full, batch_size):
            x = torch.from_numpy(t_arr[st : st + batch_size]).to(device)
            m = torch.from_numpy(m_arr[st : st + batch_size]).to(device)
            logits = model(input_ids=x, use_cache=False).logits
            shift_logits = logits[:, :-1, :].float()
            shift_labels = x[:, 1:]
            shift_mask = m[:, 1:].bool()

            loss_per_tok = F.cross_entropy(
                shift_logits.reshape(-1, shift_logits.size(-1)),
                shift_labels.reshape(-1),
                reduction="none",
            ).reshape_as(shift_labels)

            sel_loss = loss_per_tok[shift_mask]
            total_nll += float(sel_loss.sum().item())
            total_toks += int(shift_mask.sum().item())

            sel_ids = shift_labels[shift_mask].detach().cpu().tolist()
            if sel_ids:
                total_bytes += len(tok.decode(sel_ids, skip_special_tokens=False).encode("utf-8"))

    nll = total_nll / max(total_toks, 1)
    bpb = (total_nll / math.log(2.0)) / max(total_bytes, 1)
    return {
        "nll_nats": round(nll, 5),
        "ppl": round(math.exp(min(nll, 20.0)), 4),
        "bpb": round(bpb, 5),
        "eval_tokens": total_toks,
        "eval_bytes": total_bytes,
    }


def batch_greedy_generate(
    model: AutoModelForCausalLM,
    tok: AutoTokenizer,
    prompts: List[str],
    batch_size: int,
    max_input_len: int,
    max_new_tokens: int,
    device: torch.device,
) -> List[str]:
    outputs: List[str] = []
    for st in range(0, len(prompts), batch_size):
        batch_p = prompts[st : st + batch_size]
        enc = tok(batch_p, return_tensors="pt", padding=True, truncation=True, max_length=max_input_len).to(device)
        in_len = enc["input_ids"].shape[1]
        with torch.no_grad():
            gen = model.generate(
                **enc,
                max_new_tokens=max_new_tokens,
                do_sample=False,
                pad_token_id=tok.pad_token_id,
                eos_token_id=tok.eos_token_id,
            )
        for i in range(len(batch_p)):
            outputs.append(tok.decode(gen[i, in_len:], skip_special_tokens=True))
    return outputs


def load_all_external_tasks() -> Dict[str, List[dict]]:
    tasks: Dict[str, List[dict]] = {}

    # 1. CRUXEval-O (2-shot prompt so base/CPT/SFT models all format cleanly!)
    ds_crux = load_dataset("cruxeval-org/cruxeval", split="test", cache_dir=CACHE_DIR)
    crux_fewshot = (
        "Predict the exact Python return value of the function call.\n\n"
        "```python\ndef f(x):\n    return x + 1\nassert f(2) == 3\n```\n\n"
        "```python\ndef f(s):\n    return s.upper()\nassert f('ab') == 'AB'\n```\n\n"
    )
    tasks["cruxeval_o"] = [
        {
            "id": row["id"],
            "code": row["code"],
            "input": row["input"],
            "gold": row["output"],
            "prompt": f"{crux_fewshot}```python\n{row['code']}\nassert f({row['input']}) == ",
        }
        for row in ds_crux
    ]

    # 2. HumanEval+ (direct Python function completion!)
    ds_he = load_dataset("evalplus/humanevalplus", split="test", cache_dir=CACHE_DIR)
    tasks["humaneval_plus"] = [
        {
            "id": row["task_id"],
            "prompt": row["prompt"],
            "entry_point": row["entry_point"],
            "test": row["test"],
        }
        for row in ds_he
    ]

    # 3. MATH-500 (2-shot boxed final answer format)
    ds_m500 = load_dataset("HuggingFaceH4/MATH-500", split="test", cache_dir=CACHE_DIR)
    m500_fewshot = (
        "Solve each math problem step by step and put your final answer inside \\boxed{}.\n\n"
        "Problem: What is $3 + 4 \\times 2$?\nSolution: By order of operations, $4 \\times 2 = 8$, and $3 + 8 = 11$. Final answer: \\boxed{11}\n\n"
    )
    tasks["math500"] = [
        {
            "id": row["unique_id"],
            "subject": row["subject"],
            "level": row["level"],
            "gold": row["answer"],
            "prompt": f"{m500_fewshot}Problem: {row['problem']}\nSolution:",
        }
        for row in ds_m500
    ]

    # 4. CTI-RCM (2-shot CVE -> CWE exact ID mapping)
    cti_rows = []
    with open(CTI_RCM_TSV, "r", encoding="utf-8", errors="replace") as f:
        reader = csv.DictReader(f, delimiter="\t")
        for idx, row in enumerate(reader):
            desc = (row.get("Description") or "").strip()
            gt = (row.get("GT") or "").strip()
            if not desc or not gt:
                continue
            cti_rows.append(
                {
                    "id": f"cti_rcm_{idx}",
                    "url": (row.get("URL") or "").strip(),
                    "gold": gt,
                    "prompt": (
                        "Map each CVE vulnerability description to its exact CWE identifier (e.g., CWE-79, CWE-89, CWE-119, CWE-416, CWE-787).\n\n"
                        "CVE Description: A heap-based buffer overflow in libfoo allows remote attackers to execute arbitrary code via a crafted packet.\nCWE ID: CWE-787\n\n"
                        "CVE Description: Improper neutralization of input during web page generation in FooCMS allows reflected cross-site scripting.\nCWE ID: CWE-79\n\n"
                        f"CVE Description: {desc}\nCWE ID:"
                    ),
                }
            )
    tasks["cti_rcm"] = cti_rows

    # 5. ProcessBench-GSM8K (1-shot step-level first-error index or -1)
    ds_pb = load_dataset("Qwen/ProcessBench", split="gsm8k", cache_dir=CACHE_DIR)
    pb_rows = []
    for row in ds_pb:
        steps_txt = "\n".join(f"Step {i}: {s}" for i, s in enumerate(row["steps"]))
        pb_rows.append(
            {
                "id": row["id"],
                "gold_label": int(row["label"]),
                "final_answer_correct": bool(row["final_answer_correct"]),
                "prompt": (
                    "Read the math problem and numbered solution steps. Output ONLY the 0-based index of the FIRST incorrect step, or -1 if every step is correct.\n\n"
                    "Problem: Sam has 3 apples and buys 2 more. How many apples does Sam have?\n"
                    "Step 0: Sam starts with 3 apples.\n"
                    "Step 1: Buying 2 more gives 3 + 2 = 6 apples.\n"
                    "First erroneous step index (-1 if all correct): 1\n\n"
                    f"Problem: {row['problem']}\n{steps_txt}\n"
                    "First erroneous step index (-1 if all correct):"
                ),
            }
        )
    tasks["processbench_gsm8k"] = pb_rows
    return tasks


def dump_model(
    label: str,
    model_dir: str,
    tasks: Dict[str, List[dict]],
    out_dir: pathlib.Path,
    run_external_gen: bool,
) -> None:
    t0 = time.time()
    out_file = out_dir / f"{label}_bpb_and_external_dump.json"
    if out_file.exists():
        print(f"[SKIP] [{label}] Already dumped -> {out_file.name}", flush=True)
        return

    print(f"\n=== [EXTERNAL + BPB GPU DUMP] [{label}] ({model_dir}) | gen={run_external_gen} ===", flush=True)
    device = torch.device("cuda:0")
    tok = AutoTokenizer.from_pretrained(model_dir, use_fast=True)
    tok.padding_side = "left"
    if tok.pad_token_id is None:
        tok.pad_token_id = tok.eos_token_id

    model = AutoModelForCausalLM.from_pretrained(
        model_dir,
        dtype=torch.bfloat16,
        attn_implementation="sdpa",
    ).to(device)
    model.eval()

    ms_path = pathlib.Path(model_dir) / "model.safetensors"
    model_sha = sha256_file(ms_path) if ms_path.exists() else None

    # 1. Exact continuous BPB on all 4 validation streams
    t_bpb = time.time()
    bpb_results = {
        "val_sft_proof": compute_stream_bpb(
            model, tok, DATA_DIR / "sft_val_tokens.bin", DATA_DIR / "sft_val_mask.bin", seq_len=2048, max_chunks=256, batch_size=16, device=device
        ),
        "val_lean_oai": compute_stream_bpb(
            model, tok, DATA_DIR / "cpt_val_oai.bin", None, seq_len=2048, max_chunks=256, batch_size=16, device=device
        ),
        "val_finemath4": compute_stream_bpb(
            model, tok, DATA_DIR / "hf_finemath4_val.bin", None, seq_len=2048, max_chunks=256, batch_size=16, device=device
        ),
        "val_finewebedu": compute_stream_bpb(
            model, tok, DATA_DIR / "hf_finewebedu_val.bin", None, seq_len=2048, max_chunks=256, batch_size=16, device=device
        ),
    }
    bpb_sec = time.time() - t_bpb
    print(
        f"  [{label}] BPB ({bpb_sec:.1f}s): sft_proof={bpb_results['val_sft_proof']['bpb']:.4f} (nll={bpb_results['val_sft_proof']['nll_nats']:.4f}) | "
        f"lean_oai={bpb_results['val_lean_oai']['bpb']:.4f} | finemath4={bpb_results['val_finemath4']['bpb']:.4f} | "
        f"finewebedu={bpb_results['val_finewebedu']['bpb']:.4f}",
        flush=True,
    )

    gen_dumps: Dict[str, Any] = {}
    if run_external_gen:
        specs = [
            ("cruxeval_o", 128, 768, 48),
            ("humaneval_plus", 64, 768, 256),
            ("math500", 96, 1024, 384),
            ("cti_rcm", 128, 512, 16),
            ("processbench_gsm8k", 96, 1280, 12),
        ]
        for bench_name, bs, max_in, max_new in specs:
            tb = time.time()
            items = tasks[bench_name]
            prompts = [it["prompt"] for it in items]
            preds = batch_greedy_generate(model, tok, prompts, bs, max_in, max_new, device)
            elapsed_b = time.time() - tb
            jsonl_path = out_dir / f"{label}_{bench_name}_preds.jsonl"
            with open(jsonl_path, "w", encoding="utf-8") as f:
                for it, pr in zip(items, preds):
                    rec = {k: v for k, v in it.items() if k != "prompt"}
                    rec["prediction"] = pr
                    f.write(json.dumps(rec) + "\n")
            gen_dumps[bench_name] = {
                "n": len(items),
                "gen_sec": round(elapsed_b, 2),
                "jsonl_path": str(jsonl_path),
                "jsonl_sha256": sha256_file(jsonl_path),
            }
            print(f"  [{label}] {bench_name}: {len(items)} items dumped in {elapsed_b:.1f}s", flush=True)

    del model
    torch.cuda.empty_cache()

    rec_out = {
        "schema_version": "f01-bpb-and-external-dump-v1",
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "label": label,
        "model_dir": model_dir,
        "model_safetensors_sha256": model_sha,
        "bpb_sec": round(bpb_sec, 2),
        "total_sec": round(time.time() - t0, 2),
        "bpb": bpb_results,
        "external_dumps": gen_dumps,
    }
    tmp = out_dir / f".{out_file.name}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(rec_out, f, indent=2)
    os.replace(tmp, out_file)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", required=True, help="label=path pairs")
    ap.add_argument("--external-models", nargs="*", default=None, help="Subset of labels for external gen (default: all)")
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()

    out_dir = pathlib.Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    tasks = load_all_external_tasks()
    ext_set = set(args.external_models) if args.external_models else None

    for spec in args.models:
        label, mdir = spec.split("=", 1)
        run_ext = True if ext_set is None else (label in ext_set)
        dump_model(label, mdir, tasks, out_dir, run_external_gen=run_ext)


if __name__ == "__main__":
    main()
