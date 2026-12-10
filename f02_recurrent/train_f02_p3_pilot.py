#!/usr/bin/env python3
"""
F02-REC Stage P3 — Audit-Hardened Controlled Frozen-Parent Recurrent-Adapter Pilot Trainer (v2).

Fixes ALL blockers identified in GPT-6.2 Astra xhigh pre-launch audit (astra_p1_levelc_and_p2_audit.md):
  1. Checkpoint save & reload contract: calls `save_f02_checkpoint(wrapper, ...)` using the
     runtime `_parent_fingerprint(base)` (keeping disk `model.safetensors` SHA-256 as ancestry
     metadata), verifies `f02_wrapper_meta.json` reload roundtrip, and asserts frozen base
     fingerprint is byte-identical before & after training.
  2. Exact token-weighted CE objective: pre-draws all `grad_accum` microbatches per optimizer
     step, computes exact total post-shift supervised target count `N_sup`, and accumulates
     exact `sum_ce / N_sup` (zero microbatch reweighting distortion!). Checks finite grad norm
     before `opt.step()`.
  3. Causal real-state STARS probe: runs STARS FP32-shadow JVP on the ACTUAL detached prelude
     hidden state from the current batch with an explicit causal additive mask (zero future-token
     visibility, zero random Gaussian states!), failing closed on any non-finite penalty/grad.
  4. Complete matched-control suite & balanced R∈{2,4} depth schedule:
       * arm_s_ctrl:            ordinary SFT adapter control (R=1, adapter_on_first_visit=True)
       * arm_rec_plain:         plain block recurrence (R∈{2,4} balanced, adapter r>0 only)
       * arm_rec_infiloop:      I-only (InfiLoop scalar aggregator, R∈{2,4} balanced)
       * arm_rec_plain_stars:   J-only (plain block + causal STARS, R∈{2,4} balanced)
       * arm_rec_infiloop_stars: combined (only for explicit separately labeled runs)
  5. Unique run-ID output directory (never overwrites prior runs), per-stream realized token &
     supervised token counts, exact step/depth/JVP/compute accounting, and fixed-step termination
     (deterministic matched-token prefix; no wall-clock mid-update skew!).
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
    load_f02_checkpoint,
    save_f02_checkpoint,
    stars_jacobian_penalty,
)
from f02_recurrent.architecture import _parent_fingerprint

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
    def __init__(self, name: str, tok_path: Path, mask_path: Optional[Path], seq_len: int, seed: int):
        self.name = name
        self.toks = np.memmap(tok_path, dtype=np.uint32, mode="r")
        self.mask = np.memmap(mask_path, dtype=np.uint8, mode="r") if mask_path is not None else None
        if self.mask is not None:
            assert len(self.toks) == len(self.mask), f"Length mismatch on {name}"
        self.seq_len = seq_len
        self.n_chunks = len(self.toks) // seq_len
        self.rng = np.random.default_rng(seed)
        self.order = self.rng.permutation(self.n_chunks)
        self.ptr = 0
        self.windows_drawn = 0
        self.input_tokens = 0
        self.shifted_supervised_tokens = 0

    def next_one(self) -> Tuple[np.ndarray, np.ndarray, int]:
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
        sup_shifted = int((y[1:] != -100).sum())
        self.windows_drawn += 1
        self.input_tokens += self.seq_len
        self.shifted_supervised_tokens += sup_shifted
        return x, y, sup_shifted


def make_causal_additive_mask(seq_len: int, device: torch.device, dtype: torch.dtype) -> torch.Tensor:
    """[1, 1, S, S] additive causal mask (0 on/below diagonal, -inf above diagonal)."""
    m = torch.full((seq_len, seq_len), float("-inf"), device=device, dtype=dtype)
    m = torch.triu(m, diagonal=1)
    return m.unsqueeze(0).unsqueeze(0)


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
            out[f"R{r}"] = {"nll_nats": round(nll, 5), "ppl": round(math.exp(min(nll, 20.0)), 4), "bpb": round(bpb, 5), "masked_tokens": tot_tok}
    wrapper.train()
    return out


def compute_prelude_hidden(
    base: AutoModelForCausalLM,
    input_ids: torch.Tensor,
    core_start: int,
) -> Tuple[torch.Tensor, Tuple[torch.Tensor, torch.Tensor]]:
    """Run frozen prelude layers [0, core_start) under no_grad to obtain real core-entry hidden states."""
    with torch.no_grad():
        bsz, slen = input_ids.shape
        pos_ids = torch.arange(slen, device=input_ids.device).unsqueeze(0).expand(bsz, -1)
        h = base.model.embed_tokens(input_ids)
        pos_emb = base.model.rotary_emb(h, pos_ids)
        causal_mask = make_causal_additive_mask(slen, h.device, h.dtype)
        for li in range(core_start):
            layer_out = base.model.layers[li](
                h, attention_mask=causal_mask, position_ids=pos_ids, position_embeddings=pos_emb
            )
            h = layer_out[0] if isinstance(layer_out, tuple) else layer_out
    return h.detach(), pos_emb


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--arm-preset",
        choices=[
            "arm_s_ctrl",
            "arm_rec_plain",
            "arm_rec_infiloop",
            "arm_rec_plain_stars",
            "arm_rec_infiloop_stars",
            "arm_rec_infiloop_channel_stars",
        ],
        required=True,
    )
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--run-id", default=None, help="Unique run ID subdirectory (default: preset_timestamp)")
    ap.add_argument("--max-steps", type=int, default=120)
    ap.add_argument("--lora-rank", type=int, default=8)
    ap.add_argument("--seq-len", type=int, default=2048)
    ap.add_argument("--micro-batch", type=int, default=4)
    ap.add_argument("--grad-accum", type=int, default=8)
    ap.add_argument("--lr", type=float, default=1e-4, help="Constant LR per spec §7 (default 1e-4)")
    ap.add_argument("--weight-decay", type=float, default=0.0, help="Weight decay per spec §7 (default 0.0)")
    ap.add_argument("--depth-schedule", choices=["fixed2", "balanced24"], default="balanced24")
    ap.add_argument("--stars-coeff", type=float, default=0.01)
    ap.add_argument("--stars-probe-tokens", type=int, default=32)
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--parent-dir", type=str, default=str(PARENT_DIR))
    ap.add_argument("--allow-followup-parent", action="store_true")
    args = ap.parse_args()

    t0 = time.time()
    device = torch.device("cuda:0")
    torch.manual_seed(args.seed)
    torch.cuda.manual_seed_all(args.seed)

    parent_dir = Path(args.parent_dir)
    obs_disk_sha = sha256_file(parent_dir / "model.safetensors")
    is_prereg = parent_dir.resolve() == PARENT_DIR.resolve()
    if is_prereg:
        assert obs_disk_sha == EXPECTED_PARENT_SAFETENSORS_SHA, f"Parent SHA mismatch: {obs_disk_sha}"
    else:
        assert args.allow_followup_parent, "Refusing non-preregistered parent without --allow-followup-parent!"

    tok = AutoTokenizer.from_pretrained(str(parent_dir), use_fast=True)
    base = AutoModelForCausalLM.from_pretrained(
        str(parent_dir), dtype=torch.bfloat16, attn_implementation="sdpa"
    ).to(device)
    for p in base.parameters():
        p.requires_grad_(False)
    base.eval()
    base_fp_before = _parent_fingerprint(base)

    if args.arm_preset == "arm_s_ctrl":
        rec_cfg = F02RecurrentConfig(
            arm="plain_block", core_start=12, core_end=16, enabled_depths=(1,), default_R=1,
            use_lora_adapters=True, lora_rank=args.lora_rank, adapter_on_first_visit=True,
        )
        eval_depths = (1,)
        use_stars = False
        is_recurrent = False
    elif args.arm_preset == "arm_rec_plain":
        rec_cfg = F02RecurrentConfig(
            arm="plain_block", core_start=12, core_end=16, enabled_depths=(1, 2, 4), default_R=2,
            use_lora_adapters=True, lora_rank=args.lora_rank, adapter_on_first_visit=False,
        )
        eval_depths = (1, 2, 4)
        use_stars = False
        is_recurrent = True
    elif args.arm_preset == "arm_rec_infiloop":
        rec_cfg = F02RecurrentConfig(
            arm="infiloop_scalar", core_start=12, core_end=16, enabled_depths=(1, 2, 4), default_R=2,
            use_lora_adapters=True, lora_rank=args.lora_rank, adapter_on_first_visit=False,
        )
        eval_depths = (1, 2, 4)
        use_stars = False
        is_recurrent = True
    elif args.arm_preset == "arm_rec_plain_stars":
        rec_cfg = F02RecurrentConfig(
            arm="plain_block", core_start=12, core_end=16, enabled_depths=(1, 2, 4), default_R=2,
            use_lora_adapters=True, lora_rank=args.lora_rank, adapter_on_first_visit=False,
        )
        eval_depths = (1, 2, 4)
        use_stars = True
        is_recurrent = True
    elif args.arm_preset == "arm_rec_infiloop_channel_stars":
        rec_cfg = F02RecurrentConfig(
            arm="infiloop_channel", core_start=12, core_end=16, enabled_depths=(1, 2, 4), default_R=2,
            use_lora_adapters=True, lora_rank=args.lora_rank, adapter_on_first_visit=False,
        )
        eval_depths = (1, 2, 4)
        use_stars = True
        is_recurrent = True
    else:
        rec_cfg = F02RecurrentConfig(
            arm="infiloop_scalar", core_start=12, core_end=16, enabled_depths=(1, 2, 4), default_R=2,
            use_lora_adapters=True, lora_rank=args.lora_rank, adapter_on_first_visit=False,
        )
        eval_depths = (1, 2, 4)
        use_stars = True
        is_recurrent = True

    wrapper = F02RecurrentQwen2ForCausalLM(base, rec_cfg).to(device)
    trainable = [p for p in wrapper.parameters() if p.requires_grad]
    trainable_names = [n for n, p in wrapper.named_parameters() if p.requires_grad]
    n_trainable = sum(p.numel() for p in trainable)
    assert all(not n.startswith("base_model.") for n in trainable_names), "Base model parameter leaked into trainables!"

    print(
        f"=== F02-REC P3 v2 [{args.arm_preset}] | steps={args.max_steps} | depth={args.depth_schedule if is_recurrent else 'R=1'} "
        f"| trainable={n_trainable:,} | stars={use_stars} | lr={args.lr} wd={args.weight_decay} ===",
        flush=True,
    )

    val_before = eval_val_sft_bpb(wrapper, tok, eval_depths, device=device)
    print(f"  [Before] val_sft_proof={val_before}", flush=True)

    # Exact 85/10/5 F01 train-only streams
    s_sft = SimpleMemmapStream("lean4_proof_sft", DATA_DIR / "sft_train_tokens.bin", DATA_DIR / "sft_train_mask.bin", args.seq_len, args.seed + 1)
    s_math = SimpleMemmapStream("finemath4_replay", DATA_DIR / "hf_finemath4_train.bin", None, args.seq_len, args.seed + 2)
    s_web = SimpleMemmapStream("finewebedu_replay", DATA_DIR / "hf_finewebedu_train.bin", None, args.seq_len, args.seed + 3)
    mix_rng = np.random.default_rng(args.seed + 10)
    depth_rng = np.random.default_rng(args.seed + 99)
    streams = [s_sft, s_math, s_web]
    probs = np.array([0.85, 0.10, 0.05], dtype=np.float64)

    # Pre-build balanced paired R∈{2,4} depth schedule across all steps (per spec §7)
    step_depths: List[int] = []
    if not is_recurrent:
        step_depths = [1] * args.max_steps
    elif args.depth_schedule == "fixed2":
        step_depths = [2] * args.max_steps
    else:
        for _ in range((args.max_steps + 1) // 2):
            pair = [2, 4]
            if depth_rng.random() < 0.5:
                pair.reverse()
            step_depths.extend(pair)
        step_depths = step_depths[: args.max_steps]

    opt = torch.optim.AdamW(trainable, lr=args.lr, weight_decay=args.weight_decay, betas=(0.9, 0.95))
    wrapper.train()
    base.eval()

    total_tokens = 0
    total_sup_tokens = 0
    total_layer_tok_units = 0
    jvp_probes_run = 0
    history = []
    t_train0 = time.time()

    for step in range(1, args.max_steps + 1):
        step_R = step_depths[step - 1]
        opt.zero_grad(set_to_none=True)

        # Pre-draw ALL grad_accum microbatches to compute exact update-level supervised denominator N_sup!
        mb_list: List[Tuple[np.ndarray, np.ndarray]] = []
        step_sup_total = 0
        for _ in range(args.grad_accum):
            xs, ys = [], []
            choices = mix_rng.choice(3, size=args.micro_batch, p=probs)
            for c in choices:
                x, y, sup_n = streams[int(c)].next_one()
                if sup_n == 0:
                    for _retry in range(8):
                        x, y, sup_n = streams[0].next_one()
                        if sup_n > 0:
                            break
                xs.append(x)
                ys.append(y)
                step_sup_total += sup_n
            mb_list.append((np.stack(xs), np.stack(ys)))

        assert step_sup_total > 0, f"Zero post-shift supervised tokens at step {step}!"
        step_ce_sum = 0.0

        for x_np, y_np in mb_list:
            xt = torch.from_numpy(x_np).to(device, non_blocking=True)
            yt = torch.from_numpy(y_np).to(device, non_blocking=True)
            total_tokens += int(xt.numel())
            total_layer_tok_units += int(xt.numel()) * (24 + 4 * step_R)

            logits = wrapper(input_ids=xt, use_cache=False, R=step_R).logits
            shift_logits = logits[:, :-1, :].float()
            shift_labels = yt[:, 1:]
            ce_sum = F.cross_entropy(
                shift_logits.reshape(-1, shift_logits.size(-1)),
                shift_labels.reshape(-1),
                ignore_index=-100,
                reduction="sum",
            )
            mb_loss = ce_sum / float(step_sup_total)
            assert torch.isfinite(mb_loss), f"Non-finite CE loss at step {step}!"
            mb_loss.backward()
            step_ce_sum += float(ce_sum.item())

        total_sup_tokens += step_sup_total
        step_ce_mean = step_ce_sum / float(step_sup_total)

        stars_val = None
        if use_stars:
            # Causal FP32-shadow STARS probe on REAL detached prelude hidden states from microbatch 0!
            x_probe = torch.from_numpy(mb_list[0][0][:1, : args.stars_probe_tokens]).to(device)
            h_real, _ = compute_prelude_hidden(base, x_probe, rec_cfg.core_start)
            h_f32 = h_real.to(torch.float32)
            slen_p = h_f32.shape[1]
            pos_p = torch.arange(slen_p, device=device).unsqueeze(0)
            # Pure FP32 rotary embeddings & explicit causal mask (zero future-token visibility!)
            pe_raw = base.model.rotary_emb(h_real, pos_p)
            pe_f32 = (pe_raw[0].to(torch.float32), pe_raw[1].to(torch.float32))
            causal_f32 = make_causal_additive_mask(slen_p, device, torch.float32)

            pen, raw_sq = stars_jacobian_penalty(
                lambda h: wrapper.core_block_fp32_shadow_forward(h, causal_f32, pe_f32, use_adapters=True),
                h_f32,
                seed=args.seed + step,
                coeff=args.stars_coeff,
            )
            assert torch.isfinite(pen) and torch.isfinite(raw_sq), f"Non-finite STARS penalty at step {step}!"
            pen.backward()
            stars_val = float(raw_sq.item())
            jvp_probes_run += 1

        # Fail closed on any non-finite gradient before clipping/stepping!
        for p in trainable:
            if p.grad is not None and not torch.isfinite(p.grad).all():
                raise FloatingPointError(f"Non-finite gradient detected at step {step}!")
        grad_norm = float(torch.nn.utils.clip_grad_norm_(trainable, 1.0).item())
        assert math.isfinite(grad_norm), f"Non-finite grad_norm={grad_norm} at step {step}!"
        opt.step()

        if step == 1 or step % 20 == 0 or step == args.max_steps:
            elapsed_m = (time.time() - t_train0) / 60.0
            print(
                f"  step={step:4d}/{args.max_steps} R={step_R} | ce={step_ce_mean:.4f} | gnorm={grad_norm:.3f} "
                f"| stars={stars_val} | sup_tok={total_sup_tokens:,} | {elapsed_m:.2f}m",
                flush=True,
            )
            history.append(
                {
                    "step": step,
                    "R": step_R,
                    "ce_exact": round(step_ce_mean, 5),
                    "grad_norm": round(grad_norm, 4),
                    "stars_raw": round(stars_val, 5) if stars_val is not None else None,
                    "step_sup_tokens": step_sup_total,
                }
            )

    train_sec = time.time() - t_train0
    # Assert frozen base fingerprint bit-identical after training!
    base_fp_after = _parent_fingerprint(base)
    assert base_fp_after == base_fp_before, "CRITICAL: Frozen base weights mutated during P3 training!"

    val_after = eval_val_sft_bpb(wrapper, tok, eval_depths, device=device)
    print(f"  [After]  val_sft_proof={val_after}", flush=True)

    run_id = args.run_id or f"{args.arm_preset}_{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}"
    out_dir = Path(args.out_dir) / run_id
    out_dir.mkdir(parents=True, exist_ok=True)
    ckpt_dir = out_dir / "checkpoint"
    # Save via audited saver using runtime parent fingerprint (NOT safetensors disk SHA!)
    ckpt_meta = save_f02_checkpoint(wrapper, str(ckpt_dir))

    # Immediate reload smoke verification through load_f02_checkpoint!
    w_reload = load_f02_checkpoint(base, str(ckpt_dir), expected_parent_sha256=ckpt_meta["parent_fingerprint_sha256"]).to(device)
    w_reload.eval()
    wrapper.eval()
    x_chk = torch.tensor([[10, 20, 30, 40]], device=device, dtype=torch.long)
    chk_R = 1 if not is_recurrent else 2
    with torch.no_grad():
        assert torch.equal(
            wrapper(input_ids=x_chk, use_cache=False, R=chk_R).logits,
            w_reload(input_ids=x_chk, use_cache=False, R=chk_R).logits,
        ), "Save/reload roundtrip mismatch!"
    del w_reload

    summary = {
        "schema_version": "f02-rec-p3-pilot-v2-audit-hardened",
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "run_id": run_id,
        "arm_preset": args.arm_preset,
        "depth_schedule": args.depth_schedule if is_recurrent else "R=1",
        "step_depths_counts": {str(r): step_depths.count(r) for r in sorted(set(step_depths))},
        "steps_completed": args.max_steps,
        "train_sec": round(train_sec, 2),
        "total_elapsed_sec": round(time.time() - t0, 2),
        "total_tokens": total_tokens,
        "total_shifted_supervised_tokens": total_sup_tokens,
        "total_layer_token_units": total_layer_tok_units,
        "jvp_probes_run": jvp_probes_run,
        "trainable_params": n_trainable,
        "trainable_param_names": trainable_names,
        "is_preregistered_parent": is_prereg,
        "parent_dir": str(parent_dir),
        "parent_model_safetensors_sha256": obs_disk_sha,
        "parent_runtime_fingerprint_sha256": base_fp_before,
        "base_frozen_bit_identical_after_training": True,
        "reload_roundtrip_byte_identical": True,
        "realized_streams": {
            s.name: {
                "windows": s.windows_drawn,
                "input_tokens": s.input_tokens,
                "shifted_supervised_tokens": s.shifted_supervised_tokens,
            }
            for s in streams
        },
        "val_before": val_before,
        "val_after": val_after,
        "checkpoint_meta": ckpt_meta,
        "history": history,
    }
    with open(out_dir / "p3_training_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print(f"=== F02-REC P3 v2 [{run_id}] COMPLETE (reload verified!) -> {out_dir} ===", flush=True)


if __name__ == "__main__":
    main()
