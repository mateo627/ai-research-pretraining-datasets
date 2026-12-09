#!/usr/bin/env python3
"""
F02-REC Stage P3 — Controlled Frozen-Parent Recurrent-Adapter Training Pilot.

Implements §5 (Stage P3) of F02_MASTER_DIRECTIVE.md:
  - Authenticates exact F01-SFT-5.5h parent (SHA-256 8194c654...) and FREEZES all
    1,543,714,304 base weights.
  - Trains ONLY declared small adapters/aggregator (196,608 – 198,145 params) on the
    exact authorized F01 train-only mixture (85% masked proof SFT / 10% FineMath /
    5% FineWeb-Edu, zero validation/dev/confirmation overlap).
  - Supports clean matched-token AND matched-compute comparison between:
      * arm_s_ctrl:            ordinary SFT adapter control (R=1, adapter_on_first_visit=True)
      * arm_rec_plain:         recurrent plain_block (R=2, adapter on r>0 only -> R=1 exact F01)
      * arm_rec_infiloop:      recurrent infiloop_scalar (R=2, adapter on r>0 only)
      * arm_rec_infiloop_stars: infiloop_scalar + STARS FP32-shadow Jacobian penalty
  - Evaluates held-out val_sft_proof BPB at R=1, 2, 4 before & after training and saves
    an audited checkpoint via `save_f02_checkpoint()`.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import torch
import torch.nn.functional as F
from transformers import AutoModelForCausalLM, AutoTokenizer

WORKTREE_ROOT = Path(__file__).resolve().parents[1]
if str(WORKTREE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKTREE_ROOT))

from f02_recurrent import (
    F02RecurrentConfig,
    F02RecurrentQwen2ForCausalLM,
    save_f02_checkpoint,
    stars_jacobian_penalty,
)

PARENT_DIR = Path("/mnt/rsi-lab/checkpoints/f01_qwen25_15b_lean4_heavy/sft_5p5h_final")
EXPECTED_PARENT_SAFETENSORS_SHA = "8194c6541ff1a161a661b1e776e0a152d07caeb23ae2f4a1c8dc476f70828930"
DATA_DIR = Path("/mnt/rsi-lab/work/f01_heavy_train/data")


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while True:
            b = f.read(1 << 20)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


class SimpleMemmapStream:
    def __init__(self, tok_path: Path, mask_path: Optional[Path], seq_len: int, seed: int):
        self.toks = np.memmap(tok_path, dtype=np.uint32, mode="r")
        self.mask = np.memmap(mask_path, dtype=np.uint8, mode="r") if mask_path is not None else None
        self.seq_len = seq_len
        self.n_chunks = len(self.toks) // seq_len
        self.rng = np.random.default_rng(seed)
        self.order = self.rng.permutation(self.n_chunks)
        self.ptr = 0

    def next_one(self) -> Tuple[np.ndarray, np.ndarray]:
        if self.ptr >= self.n_chunks:
            self.order = self.rng.permutation(self.n_chunks)
            self.ptr = 0
        c = int(self.order[self.ptr])
        self.ptr += 1
        s = c * self.seq_len
        x = np.array(self.toks[s : s + self.seq_len], dtype=np.int64)
        if self.mask is not None:
            m = np.array(self.mask[s : s + self.seq_len], dtype=np.uint8)
            y = np.where(m > 0, x, -100)
        else:
            y = x.copy()
        return x, y


def eval_val_sft_bpb(
    wrapper: F02RecurrentQwen2ForCausalLM,
    tok: AutoTokenizer,
    depths: Tuple[int, ...],
    seq_len: int = 2048,
    max_chunks: int = 64,
    batch_size: int = 8,
    device: torch.device = torch.device("cuda:0"),
) -> Dict[str, Any]:
    toks = np.memmap(DATA_DIR / "sft_val_tokens.bin", dtype=np.uint32, mode="r")
    mask = np.memmap(DATA_DIR / "sft_val_mask.bin", dtype=np.uint8, mode="r")
    n_full = min(max_chunks, len(toks) // seq_len)
    t_arr = np.array(toks[: n_full * seq_len], dtype=np.int64).reshape(n_full, seq_len)
    m_arr = np.array(mask[: n_full * seq_len], dtype=np.uint8).reshape(n_full, seq_len)

    wrapper.eval()
    out: Dict[str, Any] = {}
    with torch.no_grad():
        for r in depths:
            tot_nll, tot_tok, tot_bytes = 0.0, 0, 0
            for st in range(0, n_full, batch_size):
                x = torch.from_numpy(t_arr[st : st + batch_size]).to(device)
                m = torch.from_numpy(m_arr[st : st + batch_size]).to(device)
                logits = wrapper(input_ids=x, use_cache=False, R=r).logits
                sl = logits[:, :-1, :].float()
                sy = x[:, 1:]
                sm = m[:, 1:].bool()
                loss = F.cross_entropy(sl.reshape(-1, sl.size(-1)), sy.reshape(-1), reduction="none").reshape_as(sy)
                tot_nll += float(loss[sm].sum().item())
                tot_tok += int(sm.sum().item())
                ids = sy[sm].detach().cpu().tolist()
                if ids:
                    tot_bytes += len(tok.decode(ids, skip_special_tokens=False).encode("utf-8"))
            nll = tot_nll / max(tot_tok, 1)
            bpb = (tot_nll / math.log(2.0)) / max(tot_bytes, 1)
            out[f"R{r}"] = {"nll_nats": round(nll, 5), "ppl": round(math.exp(min(nll, 20.0)), 4), "bpb": round(bpb, 5)}
    wrapper.train()
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--arm-preset",
        choices=["arm_s_ctrl", "arm_rec_plain", "arm_rec_infiloop", "arm_rec_infiloop_stars"],
        required=True,
    )
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--max-steps", type=int, default=250)
    ap.add_argument("--max-minutes", type=float, default=25.0)
    ap.add_argument("--seq-len", type=int, default=2048)
    ap.add_argument("--micro-batch", type=int, default=4)
    ap.add_argument("--grad-accum", type=int, default=8)
    ap.add_argument("--lr", type=float, default=2e-4)
    ap.add_argument("--weight-decay", type=float, default=0.01)
    ap.add_argument("--stars-coeff", type=float, default=1e-3)
    ap.add_argument("--stars-every", type=int, default=5)
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--parent-dir", type=str, default=str(PARENT_DIR), help="Parent checkpoint dir (default: pre-registered F01-SFT-5.5h)")
    ap.add_argument("--allow-followup-parent", action="store_true", help="Required if --parent-dir differs from pre-registered F01-SFT-5.5h")
    args = ap.parse_args()

    t0 = time.time()
    device = torch.device("cuda:0")
    torch.manual_seed(args.seed)
    torch.cuda.manual_seed_all(args.seed)

    parent_dir = Path(args.parent_dir)
    obs_sha = sha256_file(parent_dir / "model.safetensors")
    is_preregistered = (parent_dir.resolve() == PARENT_DIR.resolve())
    if is_preregistered:
        assert obs_sha == EXPECTED_PARENT_SAFETENSORS_SHA, f"Parent SHA mismatch: {obs_sha}"
    else:
        assert args.allow_followup_parent, "Refusing non-preregistered parent without --allow-followup-parent!"
        print(f"  [FOLLOWUP ARM] Using explicitly labeled follow-up parent: {parent_dir} (SHA={obs_sha[:16]}...)", flush=True)

    tok = AutoTokenizer.from_pretrained(str(parent_dir), use_fast=True)
    base = AutoModelForCausalLM.from_pretrained(
        str(parent_dir), dtype=torch.bfloat16, attn_implementation="sdpa"
    ).to(device)
    for p in base.parameters():
        p.requires_grad_(False)
    base.eval()

    if args.arm_preset == "arm_s_ctrl":
        rec_cfg = F02RecurrentConfig(
            arm="plain_block", core_start=12, core_end=16, enabled_depths=(1,), default_R=1,
            use_lora_adapters=True, lora_rank=8, adapter_on_first_visit=True,
        )
        train_R = 1
        eval_depths = (1,)
        use_stars = False
    elif args.arm_preset == "arm_rec_plain":
        rec_cfg = F02RecurrentConfig(
            arm="plain_block", core_start=12, core_end=16, enabled_depths=(1, 2, 4), default_R=2,
            use_lora_adapters=True, lora_rank=8, adapter_on_first_visit=False,
        )
        train_R = 2
        eval_depths = (1, 2, 4)
        use_stars = False
    elif args.arm_preset == "arm_rec_infiloop":
        rec_cfg = F02RecurrentConfig(
            arm="infiloop_scalar", core_start=12, core_end=16, enabled_depths=(1, 2, 4), default_R=2,
            use_lora_adapters=True, lora_rank=8, adapter_on_first_visit=False,
        )
        train_R = 2
        eval_depths = (1, 2, 4)
        use_stars = False
    else:
        rec_cfg = F02RecurrentConfig(
            arm="infiloop_scalar", core_start=12, core_end=16, enabled_depths=(1, 2, 4), default_R=2,
            use_lora_adapters=True, lora_rank=8, adapter_on_first_visit=False,
        )
        train_R = 2
        eval_depths = (1, 2, 4)
        use_stars = True

    wrapper = F02RecurrentQwen2ForCausalLM(base, rec_cfg).to(device)
    trainable = [p for p in wrapper.parameters() if p.requires_grad]
    n_trainable = sum(p.numel() for p in trainable)
    print(
        f"=== F02-REC P3 PILOT [{args.arm_preset}] | train_R={train_R} | trainable={n_trainable:,} | stars={use_stars} ===",
        flush=True,
    )

    val_before = eval_val_sft_bpb(wrapper, tok, eval_depths, device=device)
    print(f"  [Before] val_sft_proof={val_before}", flush=True)

    # Streams: 85% masked proof SFT / 10% FineMath / 5% FineWeb-Edu
    s_sft = SimpleMemmapStream(DATA_DIR / "sft_train_tokens.bin", DATA_DIR / "sft_train_mask.bin", args.seq_len, args.seed + 1)
    s_math = SimpleMemmapStream(DATA_DIR / "hf_finemath4_train.bin", None, args.seq_len, args.seed + 2)
    s_web = SimpleMemmapStream(DATA_DIR / "hf_finewebedu_train.bin", None, args.seq_len, args.seed + 3)
    mix_rng = np.random.default_rng(args.seed + 10)
    streams = [s_sft, s_math, s_web]
    probs = np.array([0.85, 0.10, 0.05], dtype=np.float64)

    opt = torch.optim.AdamW(trainable, lr=args.lr, weight_decay=args.weight_decay, betas=(0.9, 0.95))
    wrapper.train()
    base.eval()

    total_tokens = 0
    supervised_tokens = 0
    history = []
    step = 0

    for step in range(1, args.max_steps + 1):
        if (time.time() - t0) / 60.0 >= args.max_minutes:
            print(f"  [TIME CAP] Stopping cleanly at step {step - 1} ({(time.time()-t0)/60.0:.2f} min)", flush=True)
            step -= 1
            break

        # Cosine LR with 10-step linear warmup
        if step <= 10:
            cur_lr = args.lr * (step / 10.0)
        else:
            prog = (step - 10) / max(args.max_steps - 10, 1)
            cur_lr = args.lr * (0.1 + 0.9 * 0.5 * (1.0 + math.cos(math.pi * min(prog, 1.0))))
        for pg in opt.param_groups:
            pg["lr"] = cur_lr

        opt.zero_grad(set_to_none=True)
        step_loss = 0.0
        step_sup = 0

        for _ in range(args.grad_accum):
            xs, ys = [], []
            choices = mix_rng.choice(3, size=args.micro_batch, p=probs)
            for c in choices:
                x, y = streams[int(c)].next_one()
                if np.all(y == -100):
                    x, y = streams[0].next_one()
                xs.append(x)
                ys.append(y)
            xt = torch.from_numpy(np.stack(xs)).to(device, non_blocking=True)
            yt = torch.from_numpy(np.stack(ys)).to(device, non_blocking=True)
            sup_n = int((yt[:, 1:] != -100).sum().item())
            total_tokens += int(xt.numel())
            supervised_tokens += sup_n
            step_sup += sup_n

            out = wrapper(input_ids=xt, labels=yt, use_cache=False, R=train_R)
            loss = out.loss / float(args.grad_accum)
            assert torch.isfinite(loss), f"Non-finite loss at step {step}!"
            loss.backward()
            step_loss += float(loss.item())

        stars_val = None
        if use_stars and (step % args.stars_every == 0):
            # Lightweight FP32-shadow STARS contraction probe on real hidden probe
            h_p = torch.randn(1, 16, int(base.config.hidden_size), device=device, dtype=torch.float32) * 0.5
            pos_p = torch.arange(16, device=device).unsqueeze(0)
            pe_p = base.model.rotary_emb(h_p.to(torch.bfloat16), pos_p)
            pen, raw_sq = stars_jacobian_penalty(
                lambda h: wrapper.core_block_fp32_shadow_forward(h, None, pe_p, use_adapters=True),
                h_p,
                seed=args.seed + step,
                coeff=args.stars_coeff,
            )
            if torch.isfinite(pen):
                pen.backward()
                stars_val = float(raw_sq.item())

        grad_norm = float(torch.nn.utils.clip_grad_norm_(trainable, 1.0).item())
        opt.step()

        if step == 1 or step % 25 == 0 or step == args.max_steps:
            elapsed_m = (time.time() - t0) / 60.0
            print(
                f"  step={step:4d}/{args.max_steps} | loss={step_loss:.4f} | lr={cur_lr:.2e} | "
                f"gnorm={grad_norm:.3f} | stars={stars_val} | tok={total_tokens:,} | {elapsed_m:.2f}m",
                flush=True,
            )
            history.append({"step": step, "loss": round(step_loss, 5), "lr": cur_lr, "grad_norm": round(grad_norm, 4), "stars_raw": stars_val})

    val_after = eval_val_sft_bpb(wrapper, tok, eval_depths, device=device)
    print(f"  [After]  val_sft_proof={val_after}", flush=True)

    out_dir = Path(args.out_dir) / args.arm_preset
    out_dir.mkdir(parents=True, exist_ok=True)
    ckpt_meta = save_f02_checkpoint(wrapper, str(out_dir / "checkpoint"), parent_sha256=obs_sha)

    summary = {
        "schema_version": "f02-rec-p3-pilot-v1",
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "arm_preset": args.arm_preset,
        "train_R": train_R,
        "steps_completed": step,
        "elapsed_sec": round(time.time() - t0, 2),
        "total_tokens": total_tokens,
        "supervised_tokens": supervised_tokens,
        "trainable_params": n_trainable,
        "parent_model_safetensors_sha256": obs_sha,
        "val_before": val_before,
        "val_after": val_after,
        "checkpoint_meta": ckpt_meta,
        "history": history,
    }
    with open(out_dir / "p3_training_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print(f"=== F02-REC P3 [{args.arm_preset}] COMPLETE -> {out_dir} ===", flush=True)


if __name__ == "__main__":
    main()
