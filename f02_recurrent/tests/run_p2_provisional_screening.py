#!/usr/bin/env python3
"""
F02-REC Stage P2 — Provisional Depth, Gold-Proof BPB, Synthetic Depth-Diagnostic & B200 Cost Screening.

STATUS: PROVISIONAL DIAGNOSTIC ONLY (explicitly NOT an official §6 Lean 4.34.1 score;
§6 adjudicator hardening remains a separate governance gate).

Runs on the REAL authenticated F01-SFT-5.5h parent checkpoint
(/mnt/rsi-lab/checkpoints/f01_qwen25_15b_lean4_heavy/sft_5p5h_final,
model.safetensors SHA-256 = 8194c6541ff1a161a661b1e776e0a152d07caeb23ae2f4a1c8dc476f70828930)
on B200 to measure, BEFORE any P3 recurrent training:

  1. Exact B200 Latency, Throughput, Peak VRAM & Analytical FLOPs across R=1, 2, 4
     (28 / 32 / 40 executed layers; 1.00x / 1.12x / 1.36x linear FLOPs incl. tied LM head)
     at matched prompt/decode lengths (prefill=256, decode=128).
  2. Held-out Lean 4.34.1 Gold-Proof Bits-Per-Byte (BPB) & NLL on masked proof tokens
     (`sft_val_tokens.bin` / `sft_val_mask.bin`) across zero-training arms
     (`plain_block`, `local_ungated`, `infiloop_scalar` with default init) at R=1, 2, 4,
     plus block-placement sweep (`[8,12)`, `[12,16)`, `[16,20)`) at R=1, 2.
  3. Fresh Procedural Depth Diagnostics (zero contamination, Astra Wave 1 audit picks):
       - Procedural p-hop key-value pointer chasing (p=2, 4, 6; N=120 fresh items)
       - Length-held-out multi-digit integer addition (5-digit & 7-digit; N=120 fresh items)
     across R=1, 2, 4 (equal-candidate comparison + recorded GPU wall time).

Writes durable evidence JSON to:
  /mnt/rsi-lab/work/f02_rec_artifacts/p2_provisional_screening_report.json
"""

from __future__ import annotations

import hashlib
import json
import math
import random
import re
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
import torch
import torch.nn.functional as F
from transformers import AutoModelForCausalLM, AutoTokenizer

WORKTREE_ROOT = Path(__file__).resolve().parents[2]
if str(WORKTREE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKTREE_ROOT))

from f02_recurrent import F02RecurrentConfig, F02RecurrentQwen2ForCausalLM

PARENT_DIR = Path("/mnt/rsi-lab/checkpoints/f01_qwen25_15b_lean4_heavy/sft_5p5h_final")
EXPECTED_PARENT_SAFETENSORS_SHA = "8194c6541ff1a161a661b1e776e0a152d07caeb23ae2f4a1c8dc476f70828930"
VAL_TOKENS_PATH = Path("/mnt/rsi-lab/work/f01_heavy_train/data/sft_val_tokens.bin")
VAL_MASK_PATH = Path("/mnt/rsi-lab/work/f01_heavy_train/data/sft_val_mask.bin")
REPORT_PATH = Path("/mnt/rsi-lab/work/f02_rec_artifacts/p2_provisional_screening_report.json")


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while True:
            b = f.read(1 << 20)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def load_sft_val_chunks(seq_len: int = 2048, max_chunks: int = 64) -> Tuple[np.ndarray, np.ndarray]:
    toks = np.memmap(VAL_TOKENS_PATH, dtype=np.uint32, mode="r")
    mask = np.memmap(VAL_MASK_PATH, dtype=np.uint8, mode="r")
    n_full = min(max_chunks, len(toks) // seq_len)
    t_arr = np.array(toks[: n_full * seq_len], dtype=np.int64).reshape(n_full, seq_len)
    m_arr = np.array(mask[: n_full * seq_len], dtype=np.uint8).reshape(n_full, seq_len)
    return t_arr, m_arr


def compute_masked_bpb(
    wrapper: F02RecurrentQwen2ForCausalLM,
    tok: AutoTokenizer,
    t_arr: np.ndarray,
    m_arr: np.ndarray,
    R: int,
    batch_size: int = 8,
    device: torch.device = torch.device("cuda:0"),
) -> Dict[str, float]:
    # Precompute exact UTF-8 byte lengths of masked target tokens once per call
    total_nll_nats = 0.0
    total_tokens = 0
    total_bytes = 0
    t0 = time.time()

    with torch.no_grad():
        for st in range(0, len(t_arr), batch_size):
            x = torch.from_numpy(t_arr[st : st + batch_size]).to(device)
            m = torch.from_numpy(m_arr[st : st + batch_size]).to(device)
            logits = wrapper(input_ids=x, use_cache=False, R=R).logits
            shift_logits = logits[:, :-1, :].float()
            shift_labels = x[:, 1:]
            shift_mask = m[:, 1:].bool()

            loss_per_tok = F.cross_entropy(
                shift_logits.reshape(-1, shift_logits.size(-1)),
                shift_labels.reshape(-1),
                reduction="none",
            ).reshape_as(shift_labels)

            masked_loss = loss_per_tok[shift_mask]
            total_nll_nats += float(masked_loss.sum().item())
            total_tokens += int(shift_mask.sum().item())

            # Exact byte count of masked tokens
            sel_ids = shift_labels[shift_mask].detach().cpu().tolist()
            if sel_ids:
                txt = tok.decode(sel_ids, skip_special_tokens=False)
                total_bytes += len(txt.encode("utf-8"))

    elapsed = time.time() - t0
    nll = total_nll_nats / max(total_tokens, 1)
    bpb = (total_nll_nats / math.log(2.0)) / max(total_bytes, 1)
    return {
        "nll_nats": round(nll, 5),
        "ppl": round(math.exp(min(nll, 20.0)), 4),
        "bpb": round(bpb, 5),
        "masked_tokens": total_tokens,
        "masked_bytes": total_bytes,
        "eval_sec": round(elapsed, 2),
    }


def profile_b200_inference(
    wrapper: F02RecurrentQwen2ForCausalLM,
    R: int,
    prefill_len: int = 256,
    decode_steps: int = 128,
    batch_size: int = 8,
    device: torch.device = torch.device("cuda:0"),
) -> Dict[str, Any]:
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats(device)
    x_prefill = torch.randint(10, 5000, (batch_size, prefill_len), device=device, dtype=torch.long)

    # Warmup
    with torch.no_grad():
        _ = wrapper.generate_f02(x_prefill[:1, :32], R=R, max_new_tokens=4, do_sample=False, use_cache=True)
    torch.cuda.synchronize(device)
    torch.cuda.reset_peak_memory_stats(device)

    t0 = time.time()
    with torch.no_grad():
        out = wrapper.generate_f02(
            x_prefill,
            R=R,
            max_new_tokens=decode_steps,
            do_sample=False,
            use_cache=True,
        )
    torch.cuda.synchronize(device)
    elapsed = time.time() - t0
    peak_gb = torch.cuda.max_memory_allocated(device) / (1024**3)
    gen_toks = batch_size * decode_steps
    executed_layers = 24 + 4 * R
    # Exact analytical linear FLOP ratio including tied 233M LM-head (from Astra Wave 1 audit / spec §2)
    # 28 layers -> 1.00x; each +4 core layers adds ~12% of total per-token linear FLOPs
    analytic_flop_ratio = round((24 + 4 * R + 4.35) / (28 + 4.35), 3)

    return {
        "R": R,
        "executed_layers": executed_layers,
        "kv_cache_slots": wrapper.make_schedule(R).total_slots,
        "analytic_linear_flop_ratio": analytic_flop_ratio,
        "batch_size": batch_size,
        "prefill_len": prefill_len,
        "decode_steps": decode_steps,
        "wall_sec": round(elapsed, 3),
        "decode_tok_per_sec": round(gen_toks / max(elapsed, 1e-6), 1),
        "ms_per_step_batch": round(1000.0 * elapsed / decode_steps, 2),
        "peak_vram_gb": round(peak_gb, 3),
        "output_shape": list(out["sequences"].shape),
    }


def make_phop_dataset(seed: int = 20261209, n_per_hop: int = 40) -> List[dict]:
    rng = random.Random(seed)
    items = []
    for hops in (2, 4, 6):
        for idx in range(n_per_hop):
            nodes = [f"K{rng.randint(10, 99)}" for _ in range(hops + 4)]
            # ensure distinct keys
            nodes = list(dict.fromkeys(nodes))
            while len(nodes) < hops + 4:
                k = f"K{rng.randint(10, 99)}"
                if k not in nodes:
                    nodes.append(k)
            chain = nodes[: hops + 1]
            edges = [(chain[i], chain[i + 1]) for i in range(hops)]
            # Add distractor edges
            for d in nodes[hops + 1 :]:
                edges.append((d, rng.choice(nodes)))
            rng.shuffle(edges)
            mapping_str = ", ".join(f"{a} -> {b}" for a, b in edges)
            prompt = (
                f"Follow the pointer table for exactly {hops} hops.\n"
                f"Table: {mapping_str}\n"
                f"Start at {chain[0]}. After {hops} hops, the final key is "
            )
            items.append({"id": f"phop_{hops}_{idx}", "hops": hops, "prompt": prompt, "answer": chain[-1]})
    return items


def make_addition_dataset(seed: int = 20261210, n_per_digits: int = 60) -> List[dict]:
    rng = random.Random(seed)
    items = []
    for digits in (5, 7):
        lo = 10 ** (digits - 1)
        hi = 10**digits - 1
        for idx in range(n_per_digits):
            a = rng.randint(lo, hi)
            b = rng.randint(lo, hi)
            prompt = f"Compute the exact integer sum.\n{a} + {b} = "
            items.append({"id": f"add_{digits}d_{idx}", "digits": digits, "prompt": prompt, "answer": str(a + b)})
    return items


def eval_synthetic_depth(
    wrapper: F02RecurrentQwen2ForCausalLM,
    tok: AutoTokenizer,
    items: List[dict],
    R: int,
    max_new_tokens: int,
    extract_re: str,
    batch_size: int = 32,
    device: torch.device = torch.device("cuda:0"),
) -> Dict[str, Any]:
    t0 = time.time()
    correct = 0
    by_group: Dict[str, List[int]] = {}
    pat = re.compile(extract_re)

    for st in range(0, len(items), batch_size):
        batch = items[st : st + batch_size]
        prompts = [b["prompt"] for b in batch]
        enc = tok(prompts, return_tensors="pt", padding=True, truncation=True, max_length=512).to(device)
        in_len = enc["input_ids"].shape[1]
        with torch.no_grad():
            if R == 1:
                gen = wrapper.generate(
                    **enc,
                    R=1,
                    max_new_tokens=max_new_tokens,
                    do_sample=False,
                    pad_token_id=tok.pad_token_id,
                    eos_token_id=tok.eos_token_id,
                )
            else:
                out = wrapper.generate_f02(
                    enc["input_ids"],
                    attention_mask=enc["attention_mask"],
                    R=R,
                    max_new_tokens=max_new_tokens,
                    do_sample=False,
                    use_cache=True,
                )
                gen = out["sequences"]
        for i, item in enumerate(batch):
            pred_txt = tok.decode(gen[i, in_len:], skip_special_tokens=True).strip()
            m = pat.search(pred_txt)
            pred = m.group(0) if m else ""
            ok = int(pred == item["answer"])
            correct += ok
            grp = str(item.get("hops", item.get("digits", "all")))
            by_group.setdefault(grp, []).append(ok)

    elapsed = time.time() - t0
    return {
        "n": len(items),
        "correct": correct,
        "acc_pct": round(100.0 * correct / max(len(items), 1), 2),
        "by_group_pct": {g: round(100.0 * sum(v) / len(v), 2) for g, v in sorted(by_group.items())},
        "eval_sec": round(elapsed, 2),
    }


def main() -> None:
    t0 = time.time()
    assert torch.cuda.is_available(), "P2 screening requires CUDA GPU!"
    device = torch.device("cuda:0")

    obs_sha = sha256_file(PARENT_DIR / "model.safetensors")
    assert obs_sha == EXPECTED_PARENT_SAFETENSORS_SHA, f"Parent SHA mismatch: {obs_sha}"

    tok = AutoTokenizer.from_pretrained(str(PARENT_DIR), use_fast=True)
    tok.padding_side = "left"
    if tok.pad_token_id is None:
        tok.pad_token_id = tok.eos_token_id

    base = AutoModelForCausalLM.from_pretrained(
        str(PARENT_DIR),
        dtype=torch.bfloat16,
        attn_implementation="sdpa",
    ).to(device)
    base.eval()
    for p in base.parameters():
        p.requires_grad_(False)

    t_arr, m_arr = load_sft_val_chunks(seq_len=2048, max_chunks=64)
    phop_items = make_phop_dataset(seed=20261209, n_per_hop=40)
    add_items = make_addition_dataset(seed=20261210, n_per_digits=60)

    print(
        f"=== F02-REC P2 PROVISIONAL DIAGNOSTIC SCREENING on {torch.cuda.get_device_name(0)} ===\n"
        f"Parent F01-SFT-5.5h SHA: {obs_sha}\n"
        f"Val proof chunks: {t_arr.shape}, p-hop items: {len(phop_items)}, addition items: {len(add_items)}",
        flush=True,
    )

    # 1. B200 Cost & Latency Curve (plain_block [12,16), R=1,2,4)
    w_prof = F02RecurrentQwen2ForCausalLM(
        base, F02RecurrentConfig(arm="plain_block", core_start=12, core_end=16, enabled_depths=(1, 2, 4))
    ).to(device)
    w_prof.eval()
    b200_profile = {}
    for r in (1, 2, 4):
        b200_profile[f"R{r}"] = profile_b200_inference(w_prof, R=r)
        print(f"  [Profile R={r}] {b200_profile[f'R{r}']}", flush=True)

    # 2. Held-out Gold-Proof BPB across arms & block placements (zero-training baseline!)
    bpb_grid: Dict[str, Any] = {}
    configs_to_screen = [
        ("plain_block_12_16", "plain_block", 12, 16, (1, 2, 4)),
        ("local_ungated_12_16", "local_ungated", 12, 16, (1, 2, 4)),
        ("infiloop_scalar_12_16", "infiloop_scalar", 12, 16, (1, 2, 4)),
        ("plain_block_8_12", "plain_block", 8, 12, (1, 2)),
        ("plain_block_16_20", "plain_block", 16, 20, (1, 2)),
    ]
    for name, arm, cs, ce, depths in configs_to_screen:
        w = F02RecurrentQwen2ForCausalLM(
            base, F02RecurrentConfig(arm=arm, core_start=cs, core_end=ce, enabled_depths=depths)
        ).to(device)
        w.eval()
        bpb_grid[name] = {}
        for r in depths:
            res = compute_masked_bpb(w, tok, t_arr, m_arr, R=r, batch_size=8, device=device)
            bpb_grid[name][f"R{r}"] = res
            print(f"  [BPB {name} R={r}] nll={res['nll_nats']:.5f} ppl={res['ppl']:.4f} bpb={res['bpb']:.5f}", flush=True)

    # 3. Synthetic Depth Diagnostics (p-hop & addition) on plain_block & infiloop_scalar at R=1,2,4
    synth_grid: Dict[str, Any] = {}
    for arm in ("plain_block", "infiloop_scalar"):
        w = F02RecurrentQwen2ForCausalLM(
            base, F02RecurrentConfig(arm=arm, core_start=12, core_end=16, enabled_depths=(1, 2, 4))
        ).to(device)
        w.eval()
        synth_grid[arm] = {}
        for r in (1, 2, 4):
            r_phop = eval_synthetic_depth(w, tok, phop_items, R=r, max_new_tokens=12, extract_re=r"K\d{2}", batch_size=32, device=device)
            r_add = eval_synthetic_depth(w, tok, add_items, R=r, max_new_tokens=16, extract_re=r"\d{5,9}", batch_size=32, device=device)
            synth_grid[arm][f"R{r}"] = {"phop": r_phop, "addition": r_add}
            print(
                f"  [Synth {arm} R={r}] p-hop={r_phop['acc_pct']}% {r_phop['by_group_pct']} | "
                f"add={r_add['acc_pct']}% {r_add['by_group_pct']}",
                flush=True,
            )

    report = {
        "schema_version": "f02-rec-p2-provisional-screening-v1",
        "status_label": "PROVISIONAL_DIAGNOSTIC_NOT_OFFICIAL_SEC6_SCORE",
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "elapsed_sec": round(time.time() - t0, 2),
        "gpu_name": torch.cuda.get_device_name(0),
        "parent_dir": str(PARENT_DIR),
        "parent_model_safetensors_sha256": obs_sha,
        "b200_inference_profile": b200_profile,
        "gold_proof_bpb_screening": bpb_grid,
        "synthetic_depth_diagnostics": synth_grid,
    }
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(f"\n=== F02-REC P2 PROVISIONAL SCREENING COMPLETE ({report['elapsed_sec']}s) -> {REPORT_PATH} ===", flush=True)


if __name__ == "__main__":
    main()
