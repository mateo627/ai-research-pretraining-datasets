#!/usr/bin/env python3
"""
F01-QWEN15B-LEAN4-HEAVY — Full 28-Layer Blackwell B200 Trainer (CPT + Proof-Generation SFT).

Optimized for NVIDIA B200 SM100 (183 GiB HBM3e):
  - BF16 full-parameter training across all 28 layers + embeddings + tied lm_head (1.54B params)
  - torch.nn.attention.sdpa_kernel([SDPBackend.CUDNN_ATTENTION]) (1,292 TFLOPS SM100)
  - torch.compile on the 28-layer Qwen2Model backbone
  - Chunked LM-head + FP32 CrossEntropy to minimize HBM logits overhead at V=151,936
  - Fused AdamW (betas=(0.9, 0.95), decoupled weight decay excluding 1D norms/biases)
  - Wall-clock-synchronized cosine LR schedule so LR completes clean decay exactly at deadline
  - Multi-domain held-out validation tracking (Lean OAI, Lean Mathlib, FineMath-4+, InfiWebMath-4+, FineWeb-Edu, Proof-SFT)
"""

import argparse
import hashlib
import json
import math
import os
import sys
import time
from typing import Dict, List, Optional, Tuple

import numpy as np
import torch
import torch.nn.functional as F
from torch.nn.attention import SDPBackend, sdpa_kernel
from transformers import AutoModelForCausalLM, AutoTokenizer

DATA_DIR = "/mnt/rsi-lab/work/f01_heavy_train/data"
BASE_MODEL_DIR = "/mnt/rsi-lab/models/Qwen2.5-1.5B"
CKPT_ROOT = "/mnt/rsi-lab/checkpoints/f01_qwen25_15b_lean4_heavy"


class MemmapStream:
    """Sequential, epoch-tracking memmap sampler over uint32 tokens (+ optional uint8 loss mask)."""

    def __init__(self, name: str, tok_path: str, mask_path: Optional[str], seq_len: int, seed: int = 42):
        self.name = name
        self.seq_len = seq_len
        self.tokens = np.memmap(tok_path, dtype=np.uint32, mode="r")
        self.mask = np.memmap(mask_path, dtype=np.uint8, mode="r") if mask_path else None
        self.n_tokens = len(self.tokens)
        assert self.n_tokens > seq_len + 2, f"Stream {name} too small: {self.n_tokens}"
        if self.mask is not None:
            assert len(self.mask) == self.n_tokens, f"Mask length mismatch in {name}"
        self.n_blocks = (self.n_tokens - 1) // seq_len
        self.rng = np.random.default_rng(seed)
        self.epoch = 0
        self.order = self.rng.permutation(self.n_blocks)
        self.ptr = 0
        self.tokens_consumed = 0

    def sample_one(self) -> Tuple[np.ndarray, np.ndarray]:
        """Returns (input_ids[S], labels[S]) as int64 arrays."""
        if self.ptr >= self.n_blocks:
            self.epoch += 1
            self.order = self.rng.permutation(self.n_blocks)
            self.ptr = 0
        blk = int(self.order[self.ptr])
        self.ptr += 1
        # Small random offset within [0, seq_len//2) on epochs >= 1 so block boundaries shift
        offset = int(self.rng.integers(0, self.seq_len // 2)) if self.epoch > 0 else 0
        start = blk * self.seq_len + offset
        if start + self.seq_len + 1 > self.n_tokens:
            start = max(0, self.n_tokens - self.seq_len - 1)
        x = np.asarray(self.tokens[start : start + self.seq_len], dtype=np.int64)
        y = np.asarray(self.tokens[start + 1 : start + self.seq_len + 1], dtype=np.int64)
        if self.mask is not None:
            m = np.asarray(self.mask[start + 1 : start + self.seq_len + 1], dtype=np.uint8)
            # Ensure at least some supervised tokens exist; otherwise keep y masked cleanly
            y = np.where(m == 1, y, -100)
        self.tokens_consumed += self.seq_len
        return x, y

    def epochs_seen(self) -> float:
        return self.tokens_consumed / float(self.n_tokens)

    def state_dict(self) -> dict:
        return {
            "name": self.name,
            "epoch": self.epoch,
            "order": self.order,
            "ptr": self.ptr,
            "tokens_consumed": self.tokens_consumed,
            "rng_state": self.rng.bit_generator.state,
        }

    def load_state_dict(self, st: dict):
        self.epoch = int(st["epoch"])
        self.order = st["order"]
        self.ptr = int(st["ptr"])
        self.tokens_consumed = int(st["tokens_consumed"])
        self.rng.bit_generator.state = st["rng_state"]


class MixtureBatcher:
    """Multi-stream mixture batcher returning pinned CPU tensors ready for async H2D copy."""

    def __init__(self, streams: List[MemmapStream], weights: List[float], batch_size: int, seed: int = 1234):
        assert len(streams) == len(weights)
        w = np.asarray(weights, dtype=np.float64)
        self.probs = w / w.sum()
        self.streams = streams
        self.batch_size = batch_size
        self.rng = np.random.default_rng(seed)

    def next_batch(self) -> Tuple[torch.Tensor, torch.Tensor]:
        xs = np.empty((self.batch_size, self.streams[0].seq_len), dtype=np.int64)
        ys = np.empty((self.batch_size, self.streams[0].seq_len), dtype=np.int64)
        choices = self.rng.choice(len(self.streams), size=self.batch_size, p=self.probs)
        for i, s_idx in enumerate(choices):
            x, y = self.streams[int(s_idx)].sample_one()
            # Guard against all -100 rows in masked SFT
            if np.all(y == -100):
                for _ in range(8):
                    x, y = self.streams[int(s_idx)].sample_one()
                    if not np.all(y == -100):
                        break
            xs[i] = x
            ys[i] = y
        return torch.from_numpy(xs), torch.from_numpy(ys)

    def stats(self) -> Dict[str, dict]:
        return {
            s.name: {
                "tokens_consumed": s.tokens_consumed,
                "epochs_seen": round(s.epochs_seen(), 4),
            }
            for s in self.streams
        }

    def state_dict(self) -> dict:
        return {
            "rng_state": self.rng.bit_generator.state,
            "streams": {s.name: s.state_dict() for s in self.streams},
        }

    def load_state_dict(self, st: dict):
        self.rng.bit_generator.state = st["rng_state"]
        smap = st.get("streams", {})
        for s in self.streams:
            if s.name in smap:
                s.load_state_dict(smap[s.name])


@torch.compile
def _compiled_ce_chunk(h_c: torch.Tensor, y_c: torch.Tensor, lm_weight: torch.Tensor) -> torch.Tensor:
    logits_c = F.linear(h_c, lm_weight)
    return F.cross_entropy(logits_c, y_c, ignore_index=-100, reduction="sum")


def chunked_lm_loss(
    hidden: torch.Tensor,
    labels: torch.Tensor,
    lm_weight: torch.Tensor,
    chunk_tokens: int = 8192,
    use_compiled_ce: bool = True,
) -> Tuple[torch.Tensor, int]:
    """
    Compute exact cross-entropy loss over [B, S, H] without materializing the full
    [B*S, 151936] FP32 logits tensor in HBM. Inductor fuses online FP32 softmax
    directly over BF16 logits.
    Returns (mean_loss_over_valid_tokens, n_valid_tokens).
    """
    h_flat = hidden.reshape(-1, hidden.size(-1))
    y_flat = labels.reshape(-1)
    n_tok = h_flat.size(0)
    valid_total = int((y_flat != -100).sum().item())
    if valid_total == 0:
        return hidden.sum() * 0.0, 0

    loss_sum = torch.zeros((), device=hidden.device, dtype=torch.float32)
    for start in range(0, n_tok, chunk_tokens):
        end = min(start + chunk_tokens, n_tok)
        y_c = y_flat[start:end]
        if (y_c != -100).any():
            if use_compiled_ce:
                loss_sum = loss_sum + _compiled_ce_chunk(h_flat[start:end], y_c, lm_weight).float()
            else:
                logits_c = F.linear(h_flat[start:end], lm_weight)
                loss_sum = loss_sum + F.cross_entropy(
                    logits_c.float(), y_c, ignore_index=-100, reduction="sum"
                )
    return loss_sum / float(valid_total), valid_total


@torch.no_grad()
def evaluate_stream(
    backbone,
    lm_weight: torch.Tensor,
    tok_path: str,
    mask_path: Optional[str],
    seq_len: int,
    batch_size: int,
    max_batches: int,
    device: torch.device,
) -> Tuple[float, float]:
    tokens = np.memmap(tok_path, dtype=np.uint32, mode="r")
    mask = np.memmap(mask_path, dtype=np.uint8, mode="r") if mask_path else None
    n_blocks = min((len(tokens) - 1) // seq_len, batch_size * max_batches)
    n_batches = n_blocks // batch_size
    if n_batches == 0:
        return float("nan"), float("nan")

    loss_sum = 0.0
    valid_sum = 0
    for b in range(n_batches):
        xs = np.empty((batch_size, seq_len), dtype=np.int64)
        ys = np.empty((batch_size, seq_len), dtype=np.int64)
        for i in range(batch_size):
            st = (b * batch_size + i) * seq_len
            xs[i] = tokens[st : st + seq_len]
            y = np.asarray(tokens[st + 1 : st + seq_len + 1], dtype=np.int64)
            if mask is not None:
                m = np.asarray(mask[st + 1 : st + seq_len + 1], dtype=np.uint8)
                y = np.where(m == 1, y, -100)
            ys[i] = y
        x_t = torch.from_numpy(xs).to(device, non_blocking=True)
        y_t = torch.from_numpy(ys).to(device, non_blocking=True)
        with sdpa_kernel([SDPBackend.CUDNN_ATTENTION]):
            out = backbone(input_ids=x_t, use_cache=False)
            hidden = out.last_hidden_state
        loss_b, n_val = chunked_lm_loss(hidden, y_t, lm_weight, chunk_tokens=8192)
        if n_val > 0:
            loss_sum += float(loss_b.item()) * n_val
            valid_sum += n_val

    if valid_sum == 0:
        return float("nan"), float("nan")
    mean_loss = loss_sum / valid_sum
    ppl = math.exp(min(mean_loss, 20.0))
    return mean_loss, ppl


def get_lr(step: int, warmup_steps: int, progress: float, peak_lr: float, min_lr: float) -> float:
    if step < warmup_steps:
        return peak_lr * float(step + 1) / float(max(1, warmup_steps))
    p = min(1.0, max(0.0, progress))
    cosine = 0.5 * (1.0 + math.cos(math.pi * p))
    return min_lr + (peak_lr - min_lr) * cosine


def save_hf_checkpoint(model, tokenizer, out_dir: str, meta: dict):
    os.makedirs(out_dir, exist_ok=True)
    # Unwrap compiled backbone if needed
    orig_model = model
    model.save_pretrained(out_dir, safe_serialization=True)
    tokenizer.save_pretrained(out_dir)
    with open(os.path.join(out_dir, "f01_checkpoint_meta.json"), "w") as f:
        json.dump(meta, f, indent=2)


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(1 << 20)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", choices=["cpt", "sft", "bench"], required=True)
    ap.add_argument("--init-model", default=BASE_MODEL_DIR)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--duration-hours", type=float, default=6.0)
    ap.add_argument("--seq-len", type=int, default=4096)
    ap.add_argument("--micro-batch", type=int, default=8)
    ap.add_argument("--grad-accum", type=int, default=8)
    ap.add_argument("--peak-lr", type=float, default=3e-5)
    ap.add_argument("--min-lr", type=float, default=3e-6)
    ap.add_argument("--warmup-steps", type=int, default=200)
    ap.add_argument("--weight-decay", type=float, default=0.1)
    ap.add_argument("--grad-clip", type=float, default=1.0)
    ap.add_argument("--eval-interval-min", type=float, default=20.0)
    ap.add_argument("--save-interval-min", type=float, default=60.0)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--save-tag", default="", help="Prefix for checkpoints/summaries (defaults to --phase)")
    ap.add_argument("--max-steps", type=int, default=0, help="Optional exact optimizer step cap (overrides duration if >0)")
    ap.add_argument("--resume-state", default="", help="Path to optimizer_and_stream_state.pt for seamless AdamW+RNG continuation")
    ap.add_argument("--save-optimizer-state", action="store_true", default=True)
    ap.add_argument("--no-save-optimizer-state", dest="save_optimizer_state", action="store_false")
    ap.add_argument("--sft-tokens-path", default="", help="Optional override for SFT tokens .bin (e.g., EI1)")
    ap.add_argument("--sft-mask-path", default="", help="Optional override for SFT mask .bin (e.g., EI1)")
    ap.add_argument("--compile", action="store_true", default=True)
    ap.add_argument("--no-compile", dest="compile", action="store_false")
    args = ap.parse_args()

    save_tag = args.save_tag.strip() or args.phase

    torch.backends.cuda.matmul.allow_tf32 = True
    torch.backends.cudnn.allow_tf32 = True
    torch.manual_seed(args.seed)
    np.random.seed(args.seed)
    device = torch.device("cuda:0")

    os.makedirs(args.out_dir, exist_ok=True)
    metrics_path = os.path.join(args.out_dir, f"{save_tag}_metrics.jsonl")

    print(
        f"=== [F01-HEAVY] phase={args.phase} | init={args.init_model} | "
        f"dur={args.duration_hours:.2f}h | B={args.micro_batch}x{args.grad_accum}xS={args.seq_len} "
        f"({args.micro_batch * args.grad_accum * args.seq_len:,} tok/step) | "
        f"LR={args.peak_lr}->{args.min_lr} | compile={args.compile} ===",
        flush=True,
    )

    tokenizer = AutoTokenizer.from_pretrained(args.init_model, use_fast=True)
    model = AutoModelForCausalLM.from_pretrained(
        args.init_model,
        torch_dtype=torch.bfloat16,
        attn_implementation="sdpa",
    ).to(device)
    model.config.use_cache = False
    model.train()

    n_params = sum(p.numel() for p in model.parameters())
    n_trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    print(f"Loaded Qwen2.5-1.5B: total_params={n_params:,}, trainable={n_trainable:,} (100% full 28-layer)", flush=True)

    # Compile only the 28-layer transformer backbone so save_pretrained stays clean on `model`
    backbone = torch.compile(model.model) if args.compile else model.model

    # Decoupled weight decay (exclude 1D norms/biases)
    decay_params = []
    nodecay_params = []
    for name, p in model.named_parameters():
        if not p.requires_grad:
            continue
        if p.ndim >= 2:
            decay_params.append(p)
        else:
            nodecay_params.append(p)
    optimizer = torch.optim.AdamW(
        [
            {"params": decay_params, "weight_decay": args.weight_decay},
            {"params": nodecay_params, "weight_decay": 0.0},
        ],
        lr=args.peak_lr,
        betas=(0.9, 0.95),
        eps=1e-8,
        fused=True,
    )

    # Setup training & validation streams
    val_specs: List[Tuple[str, str, Optional[str], int]] = [
        ("val_lean_oai", os.path.join(DATA_DIR, "cpt_val_oai.bin"), None, 8),
        ("val_lean_mathlib", os.path.join(DATA_DIR, "cpt_val_mathlib.bin"), None, 6),
        ("val_finemath4", os.path.join(DATA_DIR, "hf_finemath4_val.bin"), None, 8),
        ("val_infiwebmath4", os.path.join(DATA_DIR, "hf_infiwebmath4_val.bin"), None, 6),
        ("val_finewebedu", os.path.join(DATA_DIR, "hf_finewebedu_val.bin"), None, 6),
        ("val_sft_proof", os.path.join(DATA_DIR, "sft_val_tokens.bin"), os.path.join(DATA_DIR, "sft_val_mask.bin"), 8),
    ]

    if args.phase in ("cpt", "bench"):
        streams = [
            MemmapStream("lean4_verified", os.path.join(DATA_DIR, "cpt_train.bin"), None, args.seq_len, seed=args.seed + 1),
            MemmapStream("finemath4", os.path.join(DATA_DIR, "hf_finemath4_train.bin"), None, args.seq_len, seed=args.seed + 2),
            MemmapStream("infiwebmath4", os.path.join(DATA_DIR, "hf_infiwebmath4_train.bin"), None, args.seq_len, seed=args.seed + 3),
            MemmapStream("finewebedu", os.path.join(DATA_DIR, "hf_finewebedu_train.bin"), None, args.seq_len, seed=args.seed + 4),
        ]
        weights = [0.40, 0.30, 0.18, 0.12]
    else:  # sft
        sft_tok_p = args.sft_tokens_path or os.path.join(DATA_DIR, "sft_train_tokens.bin")
        sft_msk_p = args.sft_mask_path or os.path.join(DATA_DIR, "sft_train_mask.bin")
        streams = [
            MemmapStream(
                "lean4_proof_sft",
                sft_tok_p,
                sft_msk_p,
                args.seq_len,
                seed=args.seed + 11,
            ),
            MemmapStream("finemath4_replay", os.path.join(DATA_DIR, "hf_finemath4_train.bin"), None, args.seq_len, seed=args.seed + 12),
            MemmapStream("finewebedu_replay", os.path.join(DATA_DIR, "hf_finewebedu_train.bin"), None, args.seq_len, seed=args.seed + 13),
        ]
        weights = [0.85, 0.10, 0.05]

    batcher = MixtureBatcher(streams, weights, batch_size=args.micro_batch, seed=args.seed + 100)

    resumed_step_offset = 0
    resumed_tokens_offset = 0
    if args.resume_state:
        print(f"=== RESUMING OPTIMIZER + STREAM + RNG STATE FROM {args.resume_state} ===", flush=True)
        st = torch.load(args.resume_state, map_location="cpu", weights_only=False)
        optimizer.load_state_dict(st["optimizer"])
        # Only restore batcher streams if primary stream path matches (for EI1 new stream, keep replay stream states!)
        if st.get("sft_tokens_path", "") == (args.sft_tokens_path or os.path.join(DATA_DIR, "sft_train_tokens.bin")):
            batcher.load_state_dict(st["batcher"])
            print("  Restored FULL batcher + stream pointers + RNG state (exact continuation).", flush=True)
        else:
            # Restore replay streams only so replay never repeats, while new EI1 stream starts fresh
            smap = st["batcher"].get("streams", {})
            for s in batcher.streams:
                if s.name != "lean4_proof_sft" and s.name in smap:
                    s.load_state_dict(smap[s.name])
            print("  Restored AdamW moments + replay stream pointers (new primary SFT/EI1 stream).", flush=True)
        if "torch_rng_state" in st:
            torch.set_rng_state(st["torch_rng_state"])
        resumed_step_offset = int(st.get("step", 0))
        resumed_tokens_offset = int(st.get("tokens_total", 0))
        print(f"  Resumed cleanly from step_offset={resumed_step_offset}, tokens_offset={resumed_tokens_offset:,}", flush=True)

    def run_all_evals(step_idx: int, elapsed_s: float) -> Dict[str, dict]:
        model.eval()
        res = {}
        for vname, vp, vm, mb in val_specs:
            if not os.path.exists(vp):
                continue
            vl, vppl = evaluate_stream(backbone, model.lm_head.weight, vp, vm, args.seq_len, args.micro_batch, mb, device)
            res[vname] = {"loss": round(vl, 5), "ppl": round(vppl, 3)}
        model.train()
        summary_str = " | ".join(f"{k}={v['loss']:.4f}(ppl={v['ppl']:.2f})" for k, v in res.items())
        print(f"  [EVAL step={step_idx} t={elapsed_s/60:.1f}m] {summary_str}", flush=True)
        return res

    # Benchmark mode: 3 warmup steps + 6 timed steps to lock peak throughput
    if args.phase == "bench":
        print("=== RUNNING THROUGHPUT BENCHMARK ===", flush=True)
        torch.cuda.reset_peak_memory_stats()
        for it in range(9):
            if it == 3:
                torch.cuda.synchronize()
                t_b0 = time.time()
            optimizer.zero_grad(set_to_none=True)
            for _ in range(args.grad_accum):
                xb, yb = batcher.next_batch()
                xb = xb.to(device, non_blocking=True)
                yb = yb.to(device, non_blocking=True)
                with sdpa_kernel([SDPBackend.CUDNN_ATTENTION]):
                    hidden = backbone(input_ids=xb, use_cache=False).last_hidden_state
                loss, _ = chunked_lm_loss(hidden, yb, model.lm_head.weight, chunk_tokens=8192)
                (loss / args.grad_accum).backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), args.grad_clip)
            optimizer.step()
            if it == 2:
                torch.cuda.synchronize()
                print(f"  Warmup+compile done (loss={loss.item():.4f})", flush=True)
        torch.cuda.synchronize()
        dt = time.time() - t_b0
        tok_total = 6 * args.micro_batch * args.grad_accum * args.seq_len
        peak_gb = torch.cuda.max_memory_allocated() / (1024**3)
        print(
            f"BENCH_RESULT: B={args.micro_batch} GA={args.grad_accum} S={args.seq_len} | "
            f"tok/s={tok_total/dt:,.1f} | tok/hr={tok_total/dt*3600/1e6:.1f}M | "
            f"step_s={dt/6:.3f}s | peak_mem={peak_gb:.2f} GiB",
            flush=True,
        )
        return

    # Initial compile warmup on 1 dummy eval pass + Step 0 baseline eval
    print("=== RUNNING STEP-0 BASELINE VALIDATION (also compiles backbone) ===", flush=True)
    t_init = time.time()
    step0_eval = run_all_evals(0, 0.0)
    print(f"Step-0 eval + compile finished in {time.time()-t_init:.1f}s", flush=True)

    duration_sec = args.duration_hours * 3600.0
    eval_interval_sec = args.eval_interval_min * 60.0
    save_interval_sec = args.save_interval_min * 60.0

    t_train_start = time.time()
    last_eval_t = t_train_start
    last_save_t = t_train_start
    last_log_t = t_train_start
    last_log_tokens = 0

    step = 0
    tokens_total = 0
    best_val_key = "val_sft_proof" if args.phase == "sft" else "val_lean_oai"
    best_val_loss = step0_eval.get(best_val_key, {}).get("loss", float("inf"))
    eval_history = [{"step": 0, "elapsed_s": 0.0, "tokens_total": 0, "evals": step0_eval}]

    with open(metrics_path, "a") as mf:
        mf.write(json.dumps({"event": "eval", "step": 0, "elapsed_s": 0.0, "tokens_total": 0, "evals": step0_eval}) + "\n")
        mf.flush()

        local_step = 0
        while True:
            elapsed = time.time() - t_train_start
            if args.max_steps > 0:
                if local_step >= args.max_steps:
                    break
                progress = local_step / float(args.max_steps)
            else:
                if elapsed >= duration_sec:
                    break
                progress = elapsed / duration_sec

            lr = get_lr(local_step, args.warmup_steps, progress, args.peak_lr, args.min_lr)
            for pg in optimizer.param_groups:
                pg["lr"] = lr

            optimizer.zero_grad(set_to_none=True)
            loss_accum = 0.0
            valid_accum = 0
            for _ in range(args.grad_accum):
                xb, yb = batcher.next_batch()
                xb = xb.to(device, non_blocking=True)
                yb = yb.to(device, non_blocking=True)
                with sdpa_kernel([SDPBackend.CUDNN_ATTENTION]):
                    hidden = backbone(input_ids=xb, use_cache=False).last_hidden_state
                loss_micro, n_val = chunked_lm_loss(hidden, yb, model.lm_head.weight, chunk_tokens=8192)
                (loss_micro / args.grad_accum).backward()
                loss_accum += float(loss_micro.item())
                valid_accum += n_val

            grad_norm = float(torch.nn.utils.clip_grad_norm_(model.parameters(), args.grad_clip).item())
            optimizer.step()

            step += 1
            local_step += 1
            step_tokens = args.micro_batch * args.grad_accum * args.seq_len
            tokens_total += step_tokens
            now = time.time()
            elapsed = now - t_train_start

            if step <= 5 or step % 10 == 0:
                dt_log = max(1e-6, now - last_log_t)
                tok_s = (tokens_total - last_log_tokens) / dt_log
                avg_tok_s = tokens_total / max(1e-6, elapsed)
                mean_loss = loss_accum / args.grad_accum
                peak_gb = torch.cuda.max_memory_allocated() / (1024**3)
                prog_frac = min(1.0, local_step / args.max_steps) if args.max_steps > 0 else min(1.0, elapsed / max(1e-6, duration_sec))
                rec = {
                    "event": "step",
                    "step": step,
                    "elapsed_s": round(elapsed, 2),
                    "progress_pct": round(100.0 * prog_frac, 2),
                    "tokens_total": tokens_total,
                    "inst_tok_s": round(tok_s, 1),
                    "avg_tok_s": round(avg_tok_s, 1),
                    "lr": lr,
                    "train_loss": round(mean_loss, 5),
                    "grad_norm": round(grad_norm, 4),
                    "valid_tokens_step": valid_accum,
                    "peak_mem_gib": round(peak_gb, 2),
                    "streams": batcher.stats(),
                }
                mf.write(json.dumps(rec) + "\n")
                mf.flush()
                ep_str = " ".join(f"{k}:{v['epochs_seen']:.2f}ep" for k, v in rec["streams"].items())
                print(
                    f"[step={step:5d} {rec['progress_pct']:5.1f}% t={elapsed/60:5.1f}m] "
                    f"loss={mean_loss:.4f} gnorm={grad_norm:.2f} lr={lr:.2e} "
                    f"tok={tokens_total/1e6:7.1f}M rate={tok_s/1e3:5.1f}k/s(avg={avg_tok_s/1e3:5.1f}k/s) | {ep_str}",
                    flush=True,
                )
                last_log_t = now
                last_log_tokens = tokens_total

            if (now - last_eval_t) >= eval_interval_sec:
                ev = run_all_evals(step, elapsed)
                eval_history.append({"step": step, "elapsed_s": round(elapsed, 2), "tokens_total": tokens_total, "evals": ev})
                mf.write(json.dumps({"event": "eval", "step": step, "elapsed_s": round(elapsed, 2), "tokens_total": tokens_total, "evals": ev}) + "\n")
                mf.flush()
                cur_val = ev.get(best_val_key, {}).get("loss", float("inf"))
                if cur_val < best_val_loss:
                    best_val_loss = cur_val
                    best_dir = os.path.join(args.out_dir, f"{save_tag}_best")
                    save_hf_checkpoint(
                        model,
                        tokenizer,
                        best_dir,
                        {"phase": args.phase, "save_tag": save_tag, "step": step, "elapsed_s": round(elapsed, 2), "tokens_total": tokens_total, "evals": ev},
                    )
                    print(f"  [BEST CKPT SAVED] {best_val_key}={best_val_loss:.4f} -> {best_dir}", flush=True)
                last_eval_t = time.time()

            if (now - last_save_t) >= save_interval_sec:
                roll_dir = os.path.join(args.out_dir, f"{save_tag}_latest")
                save_hf_checkpoint(
                    model,
                    tokenizer,
                    roll_dir,
                    {"phase": args.phase, "save_tag": save_tag, "step": step, "elapsed_s": round(elapsed, 2), "tokens_total": tokens_total, "streams": batcher.stats()},
                )
                print(f"  [ROLLING CKPT SAVED] step={step} tok={tokens_total/1e6:.1f}M -> {roll_dir}", flush=True)
                last_save_t = time.time()

        # Final evaluation & final checkpoint save
        final_elapsed = time.time() - t_train_start
        final_eval = run_all_evals(step, final_elapsed)
        eval_history.append({"step": step, "elapsed_s": round(final_elapsed, 2), "tokens_total": tokens_total, "evals": final_eval})
        mf.write(json.dumps({"event": "eval_final", "step": step, "elapsed_s": round(final_elapsed, 2), "tokens_total": tokens_total, "evals": final_eval}) + "\n")
        mf.flush()
        final_val = final_eval.get(best_val_key, {}).get("loss", float("inf"))
        if final_val < best_val_loss:
            best_val_loss = final_val
            best_dir = os.path.join(args.out_dir, f"{save_tag}_best")
            save_hf_checkpoint(
                model,
                tokenizer,
                best_dir,
                {"phase": args.phase, "save_tag": save_tag, "step": step, "elapsed_s": round(final_elapsed, 2), "tokens_total": tokens_total, "evals": final_eval},
            )
            print(f"  [BEST CKPT SAVED (FINAL)] {best_val_key}={best_val_loss:.4f} -> {best_dir}", flush=True)

    final_dir = os.path.join(args.out_dir, f"{save_tag}_final")
    final_meta = {
        "schema_version": "f01-qwen15b-lean4-heavy-summary-v1",
        "phase": args.phase,
        "save_tag": save_tag,
        "finished_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "init_model": args.init_model,
        "resumed_from_state": args.resume_state or None,
        "resumed_step_offset": resumed_step_offset,
        "resumed_tokens_offset": resumed_tokens_offset,
        "steps": step,
        "elapsed_sec": round(final_elapsed, 2),
        "tokens_total": tokens_total,
        "avg_tokens_per_sec": round(tokens_total / max(1e-6, final_elapsed), 2),
        "peak_mem_gib": round(torch.cuda.max_memory_allocated() / (1024**3), 2),
        "hyperparams": vars(args),
        "streams": batcher.stats(),
        "step0_eval": step0_eval,
        "final_eval": final_eval,
        "best_val_key": best_val_key,
        "best_val_loss": best_val_loss,
        "eval_history": eval_history,
    }
    save_hf_checkpoint(model, tokenizer, final_dir, final_meta)

    if args.save_optimizer_state and args.phase == "sft":
        opt_state_path = os.path.join(final_dir, "optimizer_and_stream_state.pt")
        torch.save(
            {
                "optimizer": optimizer.state_dict(),
                "batcher": batcher.state_dict(),
                "step": resumed_step_offset + step,
                "tokens_total": resumed_tokens_offset + tokens_total,
                "torch_rng_state": torch.get_rng_state(),
                "sft_tokens_path": args.sft_tokens_path or os.path.join(DATA_DIR, "sft_train_tokens.bin"),
            },
            opt_state_path,
        )
        print(f"  [OPTIMIZER+STREAM STATE SAVED] -> {opt_state_path}", flush=True)

    # Record weight SHA-256s
    weight_hashes = {}
    for fn in sorted(os.listdir(final_dir)):
        if fn.endswith(".safetensors") or fn == "config.json":
            weight_hashes[fn] = sha256_file(os.path.join(final_dir, fn))
    final_meta["final_weight_sha256"] = weight_hashes
    summary_path = os.path.join(args.out_dir, f"{save_tag}_training_summary.json")
    with open(summary_path, "w") as f:
        json.dump(final_meta, f, indent=2)

    print(
        f"=== [{args.phase.upper()} COMPLETE] steps={step}, tokens={tokens_total:,} ({tokens_total/1e9:.3f}B), "
        f"avg_rate={tokens_total/max(1e-6, final_elapsed):,.0f} tok/s, elapsed={final_elapsed/3600:.2f}h -> {final_dir} ===",
        flush=True,
    )


if __name__ == "__main__":
    main()
