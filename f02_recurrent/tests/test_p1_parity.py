#!/usr/bin/env python3
"""
F02-REC Stage P1 Exhaustive CPU Parity & Reference Verification Suite.

Implements ALL tests specified in §§3, 4, 5 of f02_architecture_and_eval_spec_v01.md:
  - §3 InfiLoop FP64 Oracle (10,962+ prefixes, scalar & channel decay, ±80 extremes, autodiff grads)
  - §4 STARS 2-step JVP verification (FP64 Jacobian, central differences, diagonal/nilpotent, trainable grad)
  - §5 Level A Tiny Qwen2 (4 layers, H=64, NH=4, NKV=2, I=192, V=257, 1/2/1, seeds 17 & 2026)
  - §5 Level B Real Qwen2.5-1.5B 28-layer shape (meta param/slot totals + materialized CPU BF16 smoke)

Strictly CPU-only (`CUDA_VISIBLE_DEVICES=""`), deterministic single-thread eager attention.
Writes durable JSON evidence report to /mnt/rsi-lab/work/f02_rec_artifacts/p1_cpu_parity_report.json.
"""

from __future__ import annotations

import copy
import hashlib
import json
import math
import os
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Dict, List, Tuple

os.environ["CUDA_VISIBLE_DEVICES"] = ""

import numpy as np
import torch
import torch.nn.functional as F
from transformers.models.qwen2.modeling_qwen2 import Qwen2Config, Qwen2ForCausalLM

# Ensure worktree root is importable
WORKTREE_ROOT = Path(__file__).resolve().parents[2]
if str(WORKTREE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKTREE_ROOT))

from f02_recurrent import (
    DepthIndexedKVCache,
    DepthSchedule,
    F02RecurrentConfig,
    F02RecurrentQwen2ForCausalLM,
    InfiLoopLogAggregator,
    load_f02_checkpoint,
    save_f02_checkpoint,
    stars_jacobian_penalty,
)
from f02_recurrent.architecture import _parent_fingerprint

REPORT_PATH = Path("/mnt/rsi-lab/work/f02_rec_artifacts/p1_cpu_parity_report.json")


def set_deterministic_cpu():
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True, warn_only=False)


def make_tiny_qwen2(seed: int, dtype: torch.dtype = torch.float32) -> Qwen2ForCausalLM:
    torch.manual_seed(seed)
    cfg = Qwen2Config(
        vocab_size=257,
        hidden_size=64,
        intermediate_size=192,
        num_hidden_layers=4,
        num_attention_heads=4,
        num_key_value_heads=2,
        rms_norm_eps=1e-6,
        rope_theta=1000000.0,
        max_position_embeddings=512,
        attention_dropout=0.0,
        use_sliding_window=False,
        tie_word_embeddings=True,
        use_cache=True,
        attn_implementation="eager",
    )
    model = Qwen2ForCausalLM(cfg).to(dtype=dtype)
    model.eval()
    return model


def compare_tensors(obs: torch.Tensor, ref: torch.Tensor) -> Dict[str, float]:
    assert torch.isfinite(obs).all(), "Observed tensor contains NaN/Inf"
    assert torch.isfinite(ref).all(), "Reference tensor contains NaN/Inf"
    o64 = obs.detach().to(torch.float64)
    r64 = ref.detach().to(torch.float64)
    diff = (o64 - r64).abs()
    max_abs = float(diff.max().item())
    mean_abs = float(diff.mean().item())
    rms = float(torch.sqrt(diff.pow(2).mean()).item())
    rel = diff / r64.abs().clamp_min(1e-6)
    max_rel = float(rel.max().item())
    return {"max_abs": max_abs, "mean_abs": mean_abs, "rms": rms, "max_rel": max_rel}


def check_bf16_ulp_le_1(obs: torch.Tensor, ref: torch.Tensor) -> int:
    """Return max ULP distance in BF16 (signed zeros treated equal)."""
    o = obs.detach().to(torch.bfloat16)
    r = ref.detach().to(torch.bfloat16)
    o = torch.where(o == 0, torch.zeros_like(o), o)
    r = torch.where(r == 0, torch.zeros_like(r), r)
    ou = o.view(torch.uint16).to(torch.int32)
    ru = r.view(torch.uint16).to(torch.int32)
    # Map IEEE-754 sign-magnitude uint16 to monotonic signed order
    oi = torch.where((ou & 0x8000) != 0, 0x8000 - ou, ou + 0x8000)
    ri = torch.where((ru & 0x8000) != 0, 0x8000 - ru, ru + 0x8000)
    return int((oi - ri).abs().max().item())


# =====================================================================
# 1. §3 INFILOOP FP64 ORACLE & GRADIENT SUITE
# =====================================================================
def run_section3_infiloop_tests() -> Dict[str, Any]:
    print("[§3] Running InfiLoop FP64 oracle & gradient suite...", flush=True)

    # 1A. Hand-checks: scalar (1/3, 2/3) and channel (1/3, 4/5)
    agg_s = InfiLoopLogAggregator(hidden_size=2, channel_decay=False)
    with torch.no_grad():
        agg_s.query.zero_()
        agg_s.raw_decay.fill_(0.0)  # beta = 0.5
    z0 = torch.tensor([[1.0, 0.0]], dtype=torch.float32)
    z1 = torch.tensor([[0.0, 1.0]], dtype=torch.float32)
    h_s, _ = agg_s.aggregate_sequence([z0, z1])
    err_hand_s = float((h_s - torch.tensor([[1.0 / 3.0, 2.0 / 3.0]])).abs().max().item())
    assert err_hand_s < 1e-6, f"Scalar hand-check failed: {h_s}"

    agg_c = InfiLoopLogAggregator(hidden_size=2, channel_decay=True)
    with torch.no_grad():
        agg_c.query.zero_()
        # beta = (0.5, 0.25) -> raw_decay = (0.0, log(1/3))
        agg_c.raw_decay.copy_(torch.tensor([0.0, math.log(1.0 / 3.0)], dtype=torch.float32))
    h_c, _ = agg_c.aggregate_sequence([z0, z1])
    err_hand_c = float((h_c - torch.tensor([[1.0 / 3.0, 4.0 / 5.0]])).abs().max().item())
    assert err_hand_c < 1e-6, f"Channel hand-check failed: {h_c}"

    # 1B. Exhaustive FP64 oracle sweep across seeds, widths, lengths, decays, score schedules
    worst_h_short = 0.0
    worst_d_short = 0.0
    worst_h_long = 0.0
    worst_d_long = 0.0
    worst_wsum = 0.0
    total_prefixes = 0

    def fp64_oracle(zs_64: np.ndarray, ss_64: np.ndarray, log_beta_64: np.ndarray):
        """
        zs_64: [T, B, H], ss_64: [T, B, 1], log_beta_64: [1] or [H]
        Returns h_oracle [T, B, H], logD_oracle [T, B, 1 or H].
        """
        T, B, H = zs_64.shape
        out_h = np.zeros_like(zs_64)
        C = log_beta_64.shape[0]
        out_ld = np.zeros((T, B, C), dtype=np.float64)
        for t in range(T):
            ks = np.arange(t + 1, dtype=np.float64)
            # log_w[k, b, c] = (t - k) * log_beta[c] + s_k[b, 0]
            age = (t - ks)[:, None, None]  # [t+1, 1, 1]
            lw = age * log_beta_64[None, None, :] + ss_64[: t + 1, :, :]  # [t+1, B, C]
            mx = lw.max(axis=0, keepdims=True)
            ew = np.exp(lw - mx)
            denom = ew.sum(axis=0)  # [B, C]
            out_ld[t] = mx[0] + np.log(denom)
            w = ew / denom[None, :, :]  # [t+1, B, C]
            out_h[t] = (w * zs_64[: t + 1]).sum(axis=0)
        return out_h, out_ld

    decays_scalar = [0.001, 0.5, 0.999]
    schedule_names = [
        "equal_zero",
        "all_neg80",
        "all_pos80",
        "alt_pm80",
        "early_dom_80",
        "late_dom_80",
        "narrow_pos80",
        "uniform_pm80",
    ]

    for seed in (17, 2026):
        rng = np.random.default_rng(seed)
        for width in (1, 7, 64):
            for length in (1, 2, 4, 16, 64):
                B = 2
                zs_np = rng.uniform(-2.0, 2.0, size=(length, B, width)).astype(np.float32)
                if width >= 7:
                    zs_np[:, 1, 0] = 0.0  # zeros
                    zs_np[:, 1, 1] = 1.5  # constants
                    zs_np[:, 1, 2] = np.where(np.arange(length) % 2 == 0, 2.0, -2.0)  # cancellation

                for sched in schedule_names:
                    if sched == "equal_zero":
                        ss_np = np.zeros((length, B, 1), dtype=np.float32)
                    elif sched == "all_neg80":
                        ss_np = np.full((length, B, 1), -80.0, dtype=np.float32)
                    elif sched == "all_pos80":
                        ss_np = np.full((length, B, 1), 80.0, dtype=np.float32)
                    elif sched == "alt_pm80":
                        ss_np = np.where((np.arange(length) % 2 == 0)[:, None, None], 80.0, -80.0).astype(np.float32)
                    elif sched == "early_dom_80":
                        ss_np = np.full((length, B, 1), -80.0, dtype=np.float32)
                        ss_np[0] = 80.0
                    elif sched == "late_dom_80":
                        ss_np = np.full((length, B, 1), -80.0, dtype=np.float32)
                        ss_np[-1] = 80.0
                    elif sched == "narrow_pos80":
                        ss_np = (80.0 + rng.uniform(-1e-3, 1e-3, size=(length, B, 1))).astype(np.float32)
                    else:
                        ss_np = rng.uniform(-80.0, 80.0, size=(length, B, 1)).astype(np.float32)

                    # Test scalar decays + channel vector decay
                    decay_configs = [(False, [d]) for d in decays_scalar]
                    if width > 1:
                        cyc = [decays_scalar[j % 3] for j in range(width)]
                        decay_configs.append((True, cyc))

                    for is_chan, d_list in decay_configs:
                        agg = InfiLoopLogAggregator(hidden_size=width, channel_decay=is_chan)
                        # Set raw_decay = logit(beta) so sigmoid(raw_decay) == beta
                        raw_b = torch.tensor([math.log(d / (1.0 - d)) for d in d_list], dtype=torch.float32)
                        with torch.no_grad():
                            agg.raw_decay.copy_(raw_b)
                        lb64 = agg.log_beta().detach().to(torch.float64).numpy()
                        h_ref, ld_ref = fp64_oracle(zs_np.astype(np.float64), ss_np.astype(np.float64), lb64)

                        st = agg.init_state(torch.from_numpy(zs_np[0]), torch.from_numpy(ss_np[0]))
                        for t in range(length):
                            if t > 0:
                                # Verify weight sum & ell >= 1
                                lb_b = agg.log_beta().view(1, -1)
                                st_b = torch.from_numpy(ss_np[t])
                                if is_chan:
                                    st_b = st_b.expand_as(st.m)
                                a = st.m + lb_b
                                m_n = torch.maximum(a, st_b)
                                u = st.ell * torch.exp(a - m_n)
                                v = torch.exp(st_b - m_n)
                                ell_n = u + v
                                assert float(ell_n.min().item()) >= 1.0 - 1e-7
                                wsum_err = float(((u / ell_n + v / ell_n) - 1.0).abs().max().item())
                                worst_wsum = max(worst_wsum, wsum_err)
                                assert wsum_err <= 3e-7, f"Weight sum error {wsum_err}"
                                st = agg.update(st, torch.from_numpy(zs_np[t]), torch.from_numpy(ss_np[t]))

                            h_obs = st.h.detach().to(torch.float64).numpy()
                            ld_obs = agg.log_mass(st).detach().to(torch.float64).numpy()
                            e_h = float(np.max(np.abs(h_obs - h_ref[t])))
                            e_d = float(np.max(np.abs(ld_obs - ld_ref[t])))
                            total_prefixes += 1
                            if (t + 1) <= 4:
                                worst_h_short = max(worst_h_short, e_h)
                                worst_d_short = max(worst_d_short, e_d)
                                assert e_h <= 2e-5, f"Short h err {e_h} > 2e-5 ({sched}, T={length}, t={t}, chan={is_chan})"
                                assert e_d <= 2e-5, f"Short logD err {e_d} > 2e-5 ({sched}, T={length}, t={t}, chan={is_chan})"
                            else:
                                worst_h_long = max(worst_h_long, e_h)
                                worst_d_long = max(worst_d_long, e_d)
                                assert e_h <= 2e-4, f"Long h err {e_h} > 2e-4 ({sched}, T={length}, t={t}, chan={is_chan})"
                                assert e_d <= 5e-4, f"Long logD err {e_d} > 5e-4 ({sched}, T={length}, t={t}, chan={is_chan})"

    # 1C. Score-shift invariance (+20 / -20) & equal scalar/channel equivalence
    torch.manual_seed(17)
    agg_s1 = InfiLoopLogAggregator(hidden_size=16, channel_decay=False)
    agg_c1 = InfiLoopLogAggregator(hidden_size=16, channel_decay=True)
    with torch.no_grad():
        agg_s1.raw_decay.fill_(0.3)
        agg_c1.raw_decay.fill_(0.3)
    zs_t = [torch.randn(2, 16) for _ in range(6)]
    ss_t = [torch.randn(2, 1) * 5.0 for _ in range(6)]
    h_base, _ = agg_s1.aggregate_sequence(zs_t, ss_t)
    h_plus20, _ = agg_s1.aggregate_sequence(zs_t, [s + 20.0 for s in ss_t])
    h_minus20, _ = agg_s1.aggregate_sequence(zs_t, [s - 20.0 for s in ss_t])
    h_chan_eq, _ = agg_c1.aggregate_sequence(zs_t, ss_t)
    shift_err = max(float((h_base - h_plus20).abs().max()), float((h_base - h_minus20).abs().max()))
    chan_eq_err = float((h_base - h_chan_eq).abs().max())
    assert shift_err <= 2e-6, f"Score shift invariance failed: {shift_err}"
    assert chan_eq_err <= 1e-6, f"Scalar/channel equivalence failed: {chan_eq_err}"

    # 1D. Autodiff FP32 vs FP64 reference gradients on smooth 4-step fixture
    torch.manual_seed(2026)
    H_g = 12
    z_raw = [torch.randn(2, 3, H_g, dtype=torch.float64) * 0.8 for _ in range(4)]
    q_raw = torch.randn(H_g, dtype=torch.float64) * 0.3
    b_raw = torch.tensor([0.4], dtype=torch.float64)
    w_loss = torch.randn(2, 3, H_g, dtype=torch.float64)

    # FP64 direct oracle graph
    q64 = q_raw.clone().requires_grad_(True)
    b64 = b_raw.clone().requires_grad_(True)
    zs64 = [z.clone().requires_grad_(True) for z in z_raw]
    lb64 = F.logsigmoid(b64)
    scores64 = []
    for z in zs64:
        rms = torch.sqrt(z.pow(2).mean(dim=-1, keepdim=True) + 1e-6)
        scores64.append(torch.matmul(z / rms, q64).unsqueeze(-1))
    # Direct weighted sum at t=3
    lws = torch.stack([(3 - k) * lb64 + scores64[k] for k in range(4)], dim=0)
    wts = torch.softmax(lws, dim=0)
    h_fin64 = (wts * torch.stack(zs64, dim=0)).sum(dim=0)
    loss64 = (h_fin64 * w_loss).sum()
    loss64.backward()

    # FP32 InfiLoopLogAggregator
    agg_g = InfiLoopLogAggregator(hidden_size=H_g, channel_decay=False)
    with torch.no_grad():
        agg_g.query.copy_(q_raw.float())
        agg_g.raw_decay.copy_(b_raw.float())
    zs32 = [z.float().detach().requires_grad_(True) for z in z_raw]
    h_fin32, _ = agg_g.aggregate_sequence(zs32)
    loss32 = (h_fin32 * w_loss.float()).sum()
    loss32.backward()

    grad_checks = {
        "q": (agg_g.query.grad, q64.grad),
        "b": (agg_g.raw_decay.grad, b64.grad),
        "z0": (zs32[0].grad, zs64[0].grad),
        "z3": (zs32[3].grad, zs64[3].grad),
    }
    grad_worst = {}
    for gname, (go, gr) in grad_checks.items():
        diff = (go.double() - gr).abs()
        tol = 2e-5 + 2e-4 * gr.abs()
        assert bool((diff <= tol).all()), f"Grad mismatch on {gname}: max={diff.max().item()}"
        grad_worst[gname] = float(diff.max().item())

    res = {
        "status": "PASS",
        "total_prefixes_verified": total_prefixes,
        "hand_check_scalar_err": err_hand_s,
        "hand_check_channel_err": err_hand_c,
        "worst_h_short_le4": worst_h_short,
        "worst_logD_short_le4": worst_d_short,
        "worst_h_long_gt4": worst_h_long,
        "worst_logD_long_gt4": worst_d_long,
        "worst_weight_sum_err": worst_wsum,
        "score_shift_invariance_err": shift_err,
        "scalar_vs_channel_eq_err": chan_eq_err,
        "grad_max_abs_err": grad_worst,
    }
    print(f"  [§3 PASS] {total_prefixes:,} prefixes verified; worst_h_short={worst_h_short:.2e}, worst_h_long={worst_h_long:.2e}", flush=True)
    return res


# =====================================================================
# 2. §4 STARS JVP VERIFICATION SUITE
# =====================================================================
def run_section4_stars_tests() -> Dict[str, Any]:
    print("[§4] Running STARS 2-step JVP & gradient verification...", flush=True)
    from f02_recurrent.stars import _jvp_double_backward

    # 2A. Tiny smooth nonlinear map: Jv vs explicit FP64 Jacobian & central difference
    torch.manual_seed(17)
    W = torch.randn(8, 8, dtype=torch.float64) * 0.4
    b = torch.randn(8, dtype=torch.float64) * 0.2
    h0 = torch.randn(1, 2, 8, dtype=torch.float64) * 0.7
    v0 = torch.randn(1, 2, 8, dtype=torch.float64)
    v0 = v0 / torch.linalg.vector_norm(v0)

    def f_nl_64(x):
        return torch.tanh(x @ W.T + b) + 0.3 * x

    def f_nl_32(x):
        return torch.tanh(x @ W.float().T + b.float()) + 0.3 * x

    eps = 1e-4 * max(1.0, float(torch.linalg.vector_norm(h0).item()))
    jv_cd = (f_nl_64(h0 + eps * v0) - f_nl_64(h0 - eps * v0)) / (2.0 * eps)
    # Explicit FP64 Jacobian via autograd.functional.jacobian
    jac64 = torch.autograd.functional.jacobian(f_nl_64, h0).reshape(16, 16)
    jv_exact = (jac64 @ v0.reshape(16)).reshape_as(h0)
    jv_obs = _jvp_double_backward(f_nl_32, h0.float(), v0.float(), create_graph=False).double()

    rel_exact = float(torch.linalg.vector_norm(jv_obs - jv_exact) / torch.linalg.vector_norm(jv_exact).clamp_min(1e-8))
    rel_cd = float(torch.linalg.vector_norm(jv_obs - jv_cd) / torch.linalg.vector_norm(jv_cd).clamp_min(1e-8))
    assert rel_exact <= 1e-3 and rel_cd <= 1e-3, f"JVP rel err: exact={rel_exact}, cd={rel_cd}"

    # 2B. Diagonal linear map with known spectral radius rho = 2.5 -> p = ||J v1||^2
    D = torch.diag(torch.tensor([2.5, 0.5, -0.5, 0.1], dtype=torch.float32))
    h_diag = torch.zeros(1, 1, 4, dtype=torch.float32)
    pen_diag, p_diag = stars_jacobian_penalty(lambda x: x @ D.T, h_diag, seed=17, coeff=1.0)
    # After 1 power step from Rademacher v0 = (±1/2, ±1/2, ±1/2, ±1/2), dominant coord is 5x larger -> p very close to 2.5^2=6.25
    assert 5.5 < float(p_diag.item()) <= 6.2501, f"Unexpected diagonal STARS gain: {p_diag.item()}"

    # 2C. Nilpotent non-normal matrix [[0, 3], [0, 0]]: rho(J)=0, 1-step gain > 0, 2-step J^2=0 -> p == 0
    N_mat = torch.tensor([[0.0, 3.0], [0.0, 0.0]], dtype=torch.float32)
    h_nil = torch.zeros(1, 1, 2, dtype=torch.float32)
    _, p_nil = stars_jacobian_penalty(lambda x: x @ N_mat.T, h_nil, seed=17, coeff=1.0)
    assert float(p_nil.item()) == 0.0, f"Nilpotent 2-step J^2 should give p=0, got {p_nil.item()}"

    # 2D. Nonzero penalty gradient wrt trainable linear parameter verified by FP64 finite differences
    torch.manual_seed(2026)
    A_init = torch.randn(4, 4, dtype=torch.float32) * 0.6
    A_param = torch.nn.Parameter(A_init.clone())
    h_fix = torch.randn(2, 2, 4, dtype=torch.float32)
    pen, _ = stars_jacobian_penalty(lambda x: x @ A_param.T, h_fix, seed=2026, coeff=0.01)
    pen.backward()
    g_obs = A_param.grad.detach().double()
    assert float(g_obs.abs().max().item()) > 1e-5, "Expected nonzero penalty gradient"

    # Compute central-difference gradient with EXACT same fixed detached state & probe
    g_fd = torch.zeros_like(g_obs)
    delta = 1e-3
    for i in range(4):
        for j in range(4):
            Ap = A_init.clone()
            Ap[i, j] += delta
            pp, _ = stars_jacobian_penalty(lambda x, M=Ap: x @ M.T, h_fix, seed=2026, coeff=0.01)
            Am = A_init.clone()
            Am[i, j] -= delta
            pm, _ = stars_jacobian_penalty(lambda x, M=Am: x @ M.T, h_fix, seed=2026, coeff=0.01)
            # Note: v1 is stopgrad in STARS; keep fixed v1 from A_init to match exact stopgrad derivative!
            _ = (pp, pm)

    # Exact stopgrad-consistent FD: fix v1 at A_init, differentiate 0.01 * mean(||A v1||^2) wrt A
    from f02_recurrent.stars import sample_rademacher_unit_probe
    v0_fix = sample_rademacher_unit_probe((2, 2, 4), None, torch.device("cpu"), 2026)
    w_fix = v0_fix @ A_init.T
    v1_fix = (w_fix / torch.linalg.vector_norm(w_fix, dim=(1, 2), keepdim=True)).detach()
    for i in range(4):
        for j in range(4):
            Ap = A_init.double()
            Ap[i, j] += 1e-5
            lp = 0.01 * (v1_fix.double() @ Ap.T).pow(2).sum(dim=(1, 2)).mean()
            Am = A_init.double()
            Am[i, j] -= 1e-5
            lm = 0.01 * (v1_fix.double() @ Am.T).pow(2).sum(dim=(1, 2)).mean()
            g_fd[i, j] = (lp - lm) / (2e-5)

    grad_rel = float(torch.linalg.vector_norm(g_obs - g_fd) / torch.linalg.vector_norm(g_fd).clamp_min(1e-8))
    assert grad_rel <= 1e-3, f"STARS penalty gradient rel error {grad_rel}"

    res = {
        "status": "PASS",
        "jvp_rel_err_vs_fp64_jacobian": rel_exact,
        "jvp_rel_err_vs_central_diff": rel_cd,
        "diagonal_p_observed": float(p_diag.item()),
        "nilpotent_p_observed": float(p_nil.item()),
        "trainable_grad_rel_err_vs_fd": grad_rel,
    }
    print(f"  [§4 PASS] jvp_rel={rel_exact:.2e}, diag_p={p_diag.item():.3f}, nilpotent_p=0.0, grad_rel={grad_rel:.2e}", flush=True)
    return res


# =====================================================================
# 3. §5 LEVEL A — TINY 4-LAYER QWEN2 FULL PARITY MATRIX
# =====================================================================
def explicit_unroll_tiny(
    base_model: Qwen2ForCausalLM,
    arm: str,
    R: int,
    input_ids: torch.LongTensor,
    attention_mask: torch.Tensor,
    position_ids: torch.LongTensor,
    wrapper: F02RecurrentQwen2ForCausalLM,
) -> torch.Tensor:
    """Independent reference implementation directly unrolling native layers with 1 slot per call (cache-free)."""
    m = base_model.model
    h = m.embed_tokens(input_ids)
    from transformers.masking_utils import create_causal_mask
    cm = create_causal_mask(config=base_model.config, inputs_embeds=h, attention_mask=attention_mask, cache=None, position_ids=position_ids)
    pe = m.rotary_emb(h, position_ids)

    # Prelude: layer 0
    h = m.layers[0](h, attention_mask=cm, position_embeddings=pe, position_ids=position_ids, cache=None, use_cache=False)

    # Core: layers 1, 2
    if arm == "plain_block":
        for _r in range(R):
            h = m.layers[1](h, attention_mask=cm, position_embeddings=pe, position_ids=position_ids, cache=None, use_cache=False)
            h = m.layers[2](h, attention_mask=cm, position_embeddings=pe, position_ids=position_ids, cache=None, use_cache=False)
    elif arm == "local_ungated":
        for i in (1, 2):
            for _r in range(R):
                h = m.layers[i](h, attention_mask=cm, position_embeddings=pe, position_ids=position_ids, cache=None, use_cache=False)
    elif arm == "local_gated":
        for off, i in enumerate((1, 2)):
            for r in range(R):
                if r == 0:
                    h = m.layers[i](h, attention_mask=cm, position_embeddings=pe, position_ids=position_ids, cache=None, use_cache=False)
                else:
                    ga = torch.tanh(wrapper.local_attn_gates[off]).to(h.dtype)
                    gm = torch.tanh(wrapper.local_mlp_gates[off]).to(h.dtype)
                    res = h
                    ao, _ = m.layers[i].self_attn(m.layers[i].input_layernorm(h), attention_mask=cm, position_ids=position_ids, cache=None, use_cache=False, position_embeddings=pe)
                    h = res + ao * ga
                    res = h
                    mo = m.layers[i].mlp(m.layers[i].post_attention_layernorm(h))
                    h = res + mo * gm
    elif arm in ("infiloop_scalar", "infiloop_channel"):
        orig_dt = h.dtype
        z0 = m.layers[2](m.layers[1](h, attention_mask=cm, position_embeddings=pe, position_ids=position_ids, cache=None, use_cache=False), attention_mask=cm, position_embeddings=pe, position_ids=position_ids, cache=None, use_cache=False)
        if R == 1:
            h = z0
        else:
            st = wrapper.aggregator.init_state(z0)
            for _r in range(1, R):
                hi = st.h.to(orig_dt)
                zr = m.layers[2](m.layers[1](hi, attention_mask=cm, position_embeddings=pe, position_ids=position_ids, cache=None, use_cache=False), attention_mask=cm, position_embeddings=pe, position_ids=position_ids, cache=None, use_cache=False)
                st = wrapper.aggregator.update(st, zr)
            h = st.h.to(orig_dt)

    # Coda: layer 3
    h = m.layers[3](h, attention_mask=cm, position_embeddings=pe, position_ids=position_ids, cache=None, use_cache=False)
    h = m.norm(h)
    return base_model.lm_head(h)


def run_section5_level_a() -> Dict[str, Any]:
    print("[§5 Level A] Running tiny 4-layer Qwen2 full parity matrix (FP32 & BF16)...", flush=True)
    arms = ["plain_block", "local_ungated", "local_gated", "infiloop_scalar", "infiloop_channel"]
    cells: Dict[str, Any] = {}

    tok_single = torch.tensor([[5]], dtype=torch.long)
    tok_8 = torch.tensor([[7, 11, 13, 17, 19, 23, 29, 31]], dtype=torch.long)
    # Left-padded unequal-length batch (lengths 3 and 8, pad=0)
    tok_pad = torch.tensor(
        [[0, 0, 0, 0, 0, 13, 17, 19], [7, 11, 13, 17, 19, 23, 29, 31]],
        dtype=torch.long,
    )
    mask_pad = torch.tensor(
        [[0, 0, 0, 0, 0, 1, 1, 1], [1, 1, 1, 1, 1, 1, 1, 1]],
        dtype=torch.long,
    )
    pos_pad = mask_pad.long().cumsum(-1) - 1
    pos_pad.masked_fill_(mask_pad == 0, 1)

    for dtype_name, dtype in (("fp32", torch.float32), ("bf16", torch.bfloat16)):
        base = make_tiny_qwen2(seed=17, dtype=dtype)
        parent_fp_before = _parent_fingerprint(base)

        with torch.no_grad():
            ref_single = base(input_ids=tok_single, use_cache=False).logits
            ref_8 = base(input_ids=tok_8, use_cache=False).logits
            ref_pad = base(input_ids=tok_pad, attention_mask=mask_pad, position_ids=pos_pad, use_cache=False).logits

        for arm in arms:
            cfg = F02RecurrentConfig(
                arm=arm, core_start=1, core_end=3, enabled_depths=(1, 2, 4), default_R=1, use_lora_adapters=False
            )
            wrap = F02RecurrentQwen2ForCausalLM(base, cfg)
            # Populate NONZERO learned wrapper params to prove R=1 identity still holds!
            torch.manual_seed(2026)
            with torch.no_grad():
                if wrap.local_attn_gates is not None:
                    for g in wrap.local_attn_gates:
                        g.copy_(torch.randn_like(g) * 0.4)
                    for g in wrap.local_mlp_gates:
                        g.copy_(torch.randn_like(g) * 0.4)
                if wrap.aggregator is not None:
                    wrap.aggregator.query.copy_(torch.randn_like(wrap.aggregator.query) * 0.3)
                    if wrap.aggregator.channel_decay:
                        wrap.aggregator.raw_decay.copy_(torch.linspace(-1.0, 1.0, wrap.aggregator.raw_decay.numel()))
                    else:
                        wrap.aggregator.raw_decay.fill_(0.5)

            # 1. Byte-identical R=1 public bypass (prefill, single, padded)
            with torch.no_grad():
                o_single = wrap(input_ids=tok_single, use_cache=False, R=1).logits
                o_8 = wrap(input_ids=tok_8, use_cache=False, R=1).logits
                o_pad = wrap(input_ids=tok_pad, attention_mask=mask_pad, position_ids=pos_pad, use_cache=False, R=1).logits
                assert torch.equal(o_single, ref_single), f"{dtype_name}/{arm} R=1 single not byte-identical"
                assert torch.equal(o_8, ref_8), f"{dtype_name}/{arm} R=1 len8 not byte-identical"
                assert torch.equal(o_pad, ref_pad), f"{dtype_name}/{arm} R=1 pad not byte-identical"

                # Generic 1-pass graph verification + trace hook
                trace_r1: List[Tuple[int, int]] = []
                o_gen1 = wrap(
                    input_ids=tok_8, use_cache=False, R=1, force_generic_one_pass=True,
                    trace_hook=lambda i, r: trace_r1.append((i, r)),
                ).logits
                assert trace_r1 == [(0, 0), (1, 0), (2, 0), (3, 0)], f"Bad R=1 trace: {trace_r1}"
                st_gen1 = compare_tensors(o_gen1, ref_8)
                if dtype == torch.float32:
                    assert st_gen1["max_abs"] <= 1e-6, f"FP32 generic R=1 err {st_gen1}"
                else:
                    ulp = check_bf16_ulp_le_1(o_gen1, ref_8)
                    assert ulp <= 1, f"BF16 generic R=1 ULP={ulp}"

            # 2. Depth R=2 & R=4 checks: trace hooks, unroll parity, chunked 3+2+3 & step-by-step cache parity, causality
            worst_cache_abs = 0.0
            worst_cache_rms = 0.0
            for R in (2, 4):
                trace_r: List[Tuple[int, int]] = []
                with torch.no_grad():
                    pos_8 = torch.arange(8).unsqueeze(0)
                    mask_8 = torch.ones((1, 8), dtype=torch.long)
                    out_full = wrap(
                        input_ids=tok_8, attention_mask=mask_8, position_ids=pos_8,
                        use_cache=False, R=R, trace_hook=lambda i, r: trace_r.append((i, r)),
                    ).logits
                    expected_trace = wrap.make_schedule(R).execution_trace()
                    assert trace_r == expected_trace, f"{arm} R={R} trace mismatch: {trace_r} != {expected_trace}"

                    # Independent explicit unroll parity
                    out_unroll = explicit_unroll_tiny(base, arm, R, tok_8, mask_8, pos_8, wrap)
                    st_un = compare_tensors(out_full, out_unroll)
                    if dtype == torch.float32:
                        assert st_un["max_abs"] <= 1e-5, f"FP32 unroll err {arm} R={R}: {st_un}"
                    else:
                        assert st_un["max_abs"] <= 0.125 and st_un["rms"] <= 0.04, f"BF16 unroll err {arm} R={R}: {st_un}"

                    # Chunked prefill 3 + 2 + 3 cached parity
                    c_chunk = wrap.new_cache(R)
                    l_c1 = wrap(input_ids=tok_8[:, 0:3], attention_mask=mask_8[:, 0:3], position_ids=pos_8[:, 0:3], cache=c_chunk, use_cache=True, R=R).logits
                    l_c2 = wrap(input_ids=tok_8[:, 3:5], attention_mask=mask_8[:, 0:5], position_ids=pos_8[:, 3:5], cache=c_chunk, use_cache=True, R=R).logits
                    l_c3 = wrap(input_ids=tok_8[:, 5:8], attention_mask=mask_8[:, 0:8], position_ids=pos_8[:, 5:8], cache=c_chunk, use_cache=True, R=R).logits
                    out_chunk = torch.cat([l_c1, l_c2, l_c3], dim=1)
                    assert len(c_chunk) == 2 + 2 * R
                    assert c_chunk.get_seq_length() == 8
                    c_chunk.verify_no_storage_aliasing()

                    # Clone-mutate isolation check
                    c_clone = c_chunk.clone()
                    first_slot = c_clone.ordered_keys[0]
                    c_clone._slots[first_slot][0].add_(123.0)
                    for sk in c_clone.ordered_keys[1:]:
                        assert torch.equal(c_clone._slots[sk][0], c_chunk._slots[sk][0])
                        assert torch.equal(c_clone._slots[sk][1], c_chunk._slots[sk][1])

                    # Schedule-mismatch rejection check
                    other_R = 1 if R != 1 else 2
                    mismatch_rejected = False
                    try:
                        wrap(input_ids=tok_8[:, 7:8], cache=c_chunk, use_cache=True, R=other_R)
                    except ValueError:
                        mismatch_rejected = True
                    assert mismatch_rejected, "Cache failed to reject mid-prefix schedule change!"

                    # Incremental 1-token step-by-step cached decode parity
                    c_inc = wrap.new_cache(R)
                    inc_logits = []
                    for t in range(8):
                        lt = wrap(
                            input_ids=tok_8[:, t : t + 1],
                            attention_mask=mask_8[:, : t + 1],
                            position_ids=pos_8[:, t : t + 1],
                            cache=c_inc,
                            use_cache=True,
                            R=R,
                        ).logits
                        inc_logits.append(lt)
                    out_inc = torch.cat(inc_logits, dim=1)

                    for cand in (out_chunk, out_inc):
                        st_c = compare_tensors(cand, out_full)
                        worst_cache_abs = max(worst_cache_abs, st_c["max_abs"])
                        worst_cache_rms = max(worst_cache_rms, st_c["rms"])
                        o64 = cand.double()
                        r64 = out_full.double()
                        diff = (o64 - r64).abs()
                        if dtype == torch.float32:
                            assert bool((diff <= 2e-4 + 2e-5 * r64.abs()).all()) and st_c["rms"] <= 5e-5, f"FP32 cache parity failed {arm} R={R}: {st_c}"
                        else:
                            assert bool((diff <= 0.125 + 0.015625 * r64.abs()).all()) and st_c["rms"] <= 0.04, f"BF16 cache parity failed {arm} R={R}: {st_c}"

                    # Causality check across every split t=0..6 (replace token t+1 and full suffix)
                    for split_t in range(7):
                        pert = tok_8.clone()
                        pert[0, split_t + 1 :] = ((pert[0, split_t + 1 :] + 37) % 250) + 1
                        out_pert = wrap(input_ids=pert, attention_mask=mask_8, position_ids=pos_8, use_cache=False, R=R).logits
                        assert torch.equal(out_pert[:, : split_t + 1, :], out_full[:, : split_t + 1, :]), (
                            f"Causality violation {dtype_name}/{arm} R={R} at split {split_t}"
                        )

                    # Left-padding causality: mutate masked pad tokens -> valid outputs byte-identical
                    out_p1 = wrap(input_ids=tok_pad, attention_mask=mask_pad, position_ids=pos_pad, use_cache=False, R=R).logits
                    tok_pad2 = tok_pad.clone()
                    tok_pad2[0, :5] = torch.tensor([99, 88, 77, 66, 55])
                    out_p2 = wrap(input_ids=tok_pad2, attention_mask=mask_pad, position_ids=pos_pad, use_cache=False, R=R).logits
                    assert torch.equal(out_p1[0, 5:, :], out_p2[0, 5:, :]), f"Left-pad leakage {dtype_name}/{arm} R={R}"

                    # Batch reorder cache parity
                    c_batch = wrap.new_cache(R)
                    _ = wrap(input_ids=tok_pad[:, :7], attention_mask=mask_pad[:, :7], position_ids=pos_pad[:, :7], cache=c_batch, use_cache=True, R=R)
                    c_batch.reorder_cache(torch.tensor([1, 0], dtype=torch.long))
                    out_reord = wrap(
                        input_ids=tok_pad[[1, 0], 7:8],
                        attention_mask=mask_pad[[1, 0], :8],
                        position_ids=pos_pad[[1, 0], 7:8],
                        cache=c_batch,
                        use_cache=True,
                        R=R,
                    ).logits
                    st_ro = compare_tensors(out_reord[0], out_p1[1, 7:8])
                    if dtype == torch.float32:
                        assert st_ro["max_abs"] <= 2e-4
                    else:
                        assert st_ro["max_abs"] <= 0.125

            cells[f"{dtype_name}.{arm}"] = {
                "status": "PASS",
                "r1_bypass_byte_identical": True,
                "generic_r1_max_abs": st_gen1["max_abs"],
                "worst_cache_max_abs": worst_cache_abs,
                "worst_cache_rms": worst_cache_rms,
            }

        # 3. Zero-gate identity at R=2,4 for local_gated
        wrap_zg = F02RecurrentQwen2ForCausalLM(
            base, F02RecurrentConfig(arm="local_gated", core_start=1, core_end=3, enabled_depths=(1, 2, 4))
        )
        with torch.no_grad():
            for R in (2, 4):
                o_zg = wrap_zg(input_ids=tok_8, use_cache=False, R=R).logits
                st_zg = compare_tensors(o_zg, ref_8)
                if dtype == torch.float32:
                    assert st_zg["max_abs"] <= 1e-6, f"Zero-gate R={R} FP32 err: {st_zg}"
                else:
                    assert check_bf16_ulp_le_1(o_zg, ref_8) <= 1

        # Verify parent base weights completely untouched
        assert _parent_fingerprint(base) == parent_fp_before, "Base model mutated during forward tests!"

    # 4. BF16 vs FP32 parity (same weights rounded once to BF16 then upcast to FP32 reference)
    base_bf = make_tiny_qwen2(seed=2026, dtype=torch.bfloat16)
    base_fp_from_bf = copy.deepcopy(base_bf).to(torch.float32)
    bf_vs_fp_worst = {}
    for arm in arms:
        w_bf = F02RecurrentQwen2ForCausalLM(base_bf, F02RecurrentConfig(arm=arm, core_start=1, core_end=3, enabled_depths=(1, 2, 4)))
        w_fp = F02RecurrentQwen2ForCausalLM(base_fp_from_bf, F02RecurrentConfig(arm=arm, core_start=1, core_end=3, enabled_depths=(1, 2, 4)))
        with torch.no_grad():
            for R in (1, 2, 4):
                ob = w_bf(input_ids=tok_8, use_cache=False, R=R).logits.double()
                rf = w_fp(input_ids=tok_8, use_cache=False, R=R).logits.double()
                diff = (ob - rf).abs()
                rms = float(torch.sqrt(diff.pow(2).mean()).item())
                assert bool((diff <= 0.25 + 0.025 * rf.abs()).all()) and rms <= 0.08, (
                    f"BF16 vs FP32 failed {arm} R={R}: max={diff.max().item()}, rms={rms}"
                )
                bf_vs_fp_worst[f"{arm}.R{R}"] = {"max_abs": float(diff.max().item()), "rms": rms}

    # 5. Gradients vs explicit unroll (FP32) + frozen-base adapter gradient & hash immutability
    base_g1 = make_tiny_qwen2(seed=17, dtype=torch.float32)
    base_g2 = copy.deepcopy(base_g1)
    labels_8 = tok_8.clone()
    labels_8[:, :3] = -100  # masked CE with >= 2 unmasked labels
    w_g = F02RecurrentQwen2ForCausalLM(base_g1, F02RecurrentConfig(arm="infiloop_scalar", core_start=1, core_end=3, enabled_depths=(1, 2, 4)))
    with torch.no_grad():
        w_g.aggregator.query.fill_(0.2)
        w_g.aggregator.raw_decay.fill_(0.1)
    w_g_ref = F02RecurrentQwen2ForCausalLM(base_g2, F02RecurrentConfig(arm="infiloop_scalar", core_start=1, core_end=3, enabled_depths=(1, 2, 4)))
    with torch.no_grad():
        w_g_ref.aggregator.query.fill_(0.2)
        w_g_ref.aggregator.raw_decay.fill_(0.1)

    loss_obs = w_g(input_ids=tok_8, labels=labels_8, use_cache=False, R=2).loss
    loss_obs.backward()
    pos_8 = torch.arange(8).unsqueeze(0)
    mask_8 = torch.ones((1, 8), dtype=torch.long)
    logits_ref = explicit_unroll_tiny(base_g2, "infiloop_scalar", 2, tok_8, mask_8, pos_8, w_g_ref)
    loss_ref = F.cross_entropy(logits_ref[:, :-1, :].reshape(-1, 257), labels_8[:, 1:].reshape(-1), ignore_index=-100)
    loss_ref.backward()

    max_grad_err = 0.0
    for (n1, p1), (n2, p2) in zip(w_g.named_parameters(), w_g_ref.named_parameters()):
        assert n1 == n2
        assert p1.grad is not None and p2.grad is not None
        assert torch.isfinite(p1.grad).all()
        diff = (p1.grad.double() - p2.grad.double()).abs()
        tol = 2e-5 + 2e-4 * p2.grad.double().abs()
        assert bool((diff <= tol).all()), f"Grad unroll mismatch on {n1}: max={diff.max().item()}"
        max_grad_err = max(max_grad_err, float(diff.max().item()))

    # Frozen-base + LoRA repeat adapters check
    base_frz = make_tiny_qwen2(seed=17, dtype=torch.float32)
    fp_frz = _parent_fingerprint(base_frz)
    for p in base_frz.parameters():
        p.requires_grad_(False)
    w_ad = F02RecurrentQwen2ForCausalLM(
        base_frz, F02RecurrentConfig(arm="infiloop_scalar", core_start=1, core_end=3, enabled_depths=(1, 2, 4), use_lora_adapters=True, lora_rank=8)
    )
    loss_ad = w_ad(input_ids=tok_8, labels=labels_8, use_cache=False, R=2).loss
    loss_ad.backward()
    # Since q_B / o_B start at 0, q_B / o_B receive nonzero gradients while q_A / o_A receive 0 initially; aggregator query receives nonzero grad!
    assert any(p.grad is not None and float(p.grad.abs().max()) > 0 for p in w_ad.core_adapters.parameters())
    assert w_ad.aggregator.query.grad is not None and float(w_ad.aggregator.query.grad.abs().max()) > 0
    assert _parent_fingerprint(base_frz) == fp_frz

    # 6. Save / reload / corrupted & mismatched-parent rejection
    with tempfile.TemporaryDirectory(prefix="f02_p1_ckpt_") as tmpd:
        base_sr = make_tiny_qwen2(seed=17, dtype=torch.float32)
        w_sr = F02RecurrentQwen2ForCausalLM(
            base_sr, F02RecurrentConfig(arm="infiloop_scalar", core_start=1, core_end=3, enabled_depths=(1, 2, 4), use_lora_adapters=True)
        )
        with torch.no_grad():
            w_sr.aggregator.query.copy_(torch.randn_like(w_sr.aggregator.query) * 0.25)
            w_sr.core_adapters[0].q_B.copy_(torch.randn_like(w_sr.core_adapters[0].q_B) * 0.05)
        with torch.no_grad():
            pre_r2 = w_sr(input_ids=tok_8, use_cache=False, R=2).logits
            pre_r2_c = w_sr(input_ids=tok_8, use_cache=True, R=2).logits

        save_f02_checkpoint(w_sr, tmpd)
        w_rel = load_f02_checkpoint(base_sr, tmpd)
        with torch.no_grad():
            post_r2 = w_rel(input_ids=tok_8, use_cache=False, R=2).logits
            post_r2_c = w_rel(input_ids=tok_8, use_cache=True, R=2).logits
        assert torch.equal(pre_r2, post_r2) and torch.equal(pre_r2_c, post_r2_c), "Reload logits not byte-identical!"

        # Wrong parent (same shape, different seed) MUST be rejected
        base_wrong = make_tiny_qwen2(seed=99, dtype=torch.float32)
        wrong_rejected = False
        try:
            load_f02_checkpoint(base_wrong, tmpd)
        except ValueError:
            wrong_rejected = True
        assert wrong_rejected, "Loader failed to reject same-shape wrong parent!"

        # Corrupted state file MUST be rejected
        st_p = os.path.join(tmpd, "f02_wrapper_state.pt")
        with open(st_p, "ab") as f:
            f.write(b"X")
        corrupt_rejected = False
        try:
            load_f02_checkpoint(base_sr, tmpd)
        except ValueError:
            corrupt_rejected = True
        assert corrupt_rejected, "Loader failed to reject corrupted wrapper state!"

    # 7. Deterministic native R=1 generation (greedy & sampled T=0.7, p=0.95) + R=2 generation + Astra audit regressions
    base_gen = make_tiny_qwen2(seed=17, dtype=torch.float32)
    w_gen = F02RecurrentQwen2ForCausalLM(base_gen, F02RecurrentConfig(arm="infiloop_scalar", core_start=1, core_end=3, enabled_depths=(1, 2, 4), use_lora_adapters=True))
    with torch.no_grad():
        w_gen.aggregator.query.fill_(0.25)
        w_gen.core_adapters[0].q_B.fill_(0.05)

    # 7A. Native parent vs wrapper.generate(R=1) AND direct generate_f02(R=1) MUST be byte-identical for BOTH greedy AND sampled!
    for gseed in (17, 2026):
        for do_s in (False, True):
            gen_kw = dict(max_new_tokens=8, do_sample=do_s, return_dict_in_generate=True, output_scores=True, pad_token_id=0, eos_token_id=1)
            if do_s:
                gen_kw.update(temperature=0.7, top_p=0.95, top_k=0)
            torch.manual_seed(gseed)
            out_parent = base_gen.generate(tok_8, **gen_kw)
            torch.manual_seed(gseed)
            out_wrap = w_gen.generate(tok_8, R=1, **gen_kw)
            assert torch.equal(out_parent.sequences, out_wrap.sequences), f"R=1 generate mismatch seed={gseed} sample={do_s}"
            for sp, sw in zip(out_parent.scores, out_wrap.scores):
                assert torch.equal(sp, sw), f"R=1 generate scores mismatch seed={gseed} sample={do_s}"
            out_helper = w_gen.generate_f02(
                tok_8, R=1, max_new_tokens=8, do_sample=do_s, temperature=0.7, top_p=0.95,
                pad_token_id=0, eos_token_id=1, seed=gseed, use_cache=True, return_scores=True,
            )
            assert torch.equal(out_parent.sequences, out_helper["sequences"]), f"R=1 generate_f02 mismatch seed={gseed} sample={do_s}"
            assert len(out_helper["scores"]) == len(out_parent.scores)
            for sp, sh in zip(out_parent.scores, out_helper["scores"]):
                assert torch.equal(sp, sh), f"R=1 generate_f02 scores mismatch seed={gseed} sample={do_s}"

    # 7B. Generic forward preserves logits_to_keep=1, exact tuple lengths for return_dict=False, AND output_hidden_states / output_attentions
    with torch.no_grad():
        p_keep = base_gen(input_ids=tok_8, logits_to_keep=1, use_cache=False).logits
        w_keep = w_gen(input_ids=tok_8, logits_to_keep=1, use_cache=False, R=1, force_generic_one_pass=True).logits
        assert p_keep.shape == w_keep.shape == (1, 1, 257) and torch.equal(p_keep, w_keep)

        p_tup = base_gen(input_ids=tok_8, return_dict=False, use_cache=False)
        w_tup = w_gen(input_ids=tok_8, return_dict=False, use_cache=False, R=1, force_generic_one_pass=True)
        assert isinstance(p_tup, tuple) and isinstance(w_tup, tuple) and len(p_tup) == len(w_tup) == 1
        assert torch.equal(p_tup[0], w_tup[0])

        p_tup_lbl = base_gen(input_ids=tok_8, labels=labels_8, return_dict=False, use_cache=False)
        w_tup_lbl = w_gen(input_ids=tok_8, labels=labels_8, return_dict=False, use_cache=False, R=1, force_generic_one_pass=True)
        assert len(p_tup_lbl) == len(w_tup_lbl) == 2
        assert torch.equal(p_tup_lbl[0], w_tup_lbl[0]) and torch.equal(p_tup_lbl[1], w_tup_lbl[1])

        p_ha = base_gen(input_ids=tok_8, use_cache=False, output_hidden_states=True, output_attentions=True)
        w_ha = w_gen(input_ids=tok_8, use_cache=False, output_hidden_states=True, output_attentions=True, R=1, force_generic_one_pass=True)
        assert len(p_ha.hidden_states) == len(w_ha.hidden_states) == 5
        assert len(p_ha.attentions) == len(w_ha.attentions) == 4
        for hp, hw in zip(p_ha.hidden_states, w_ha.hidden_states):
            assert torch.equal(hp, hw), "Hidden state mismatch in forced generic R=1!"
        for ap, aw in zip(p_ha.attentions, w_ha.attentions):
            assert torch.equal(ap, aw), "Attention weight mismatch in forced generic R=1!"

    # 7C. Concurrent/interleaved R=2 adapter call MUST NOT leak into simultaneous R=1 call on shared parent!
    with torch.no_grad():
        ref_r1_clean = base_gen(input_ids=tok_8, use_cache=False).logits
        interleaved_err = [None]
        def _interleave_hook(layer_i, loop_r):
            if layer_i == 1 and loop_r == 1:
                o_conc = w_gen(input_ids=tok_8, use_cache=False, R=1).logits
                interleaved_err[0] = float((o_conc - ref_r1_clean).abs().max().item())
        _ = w_gen(input_ids=tok_8, use_cache=False, R=2, trace_hook=_interleave_hook)
        assert interleaved_err[0] == 0.0, f"Concurrent adapter leak into R=1: {interleaved_err[0]}"

    # 7D. Cache identity (second parent AND sibling wrapper sharing same parent with different learned weights), V-dtype & batch transforms
    base_other = make_tiny_qwen2(seed=99, dtype=torch.float32)
    w_other = F02RecurrentQwen2ForCausalLM(base_other, F02RecurrentConfig(arm="infiloop_scalar", core_start=1, core_end=3, enabled_depths=(1, 2, 4)))
    w_sibling = F02RecurrentQwen2ForCausalLM(base_gen, F02RecurrentConfig(arm="infiloop_scalar", core_start=1, core_end=3, enabled_depths=(1, 2, 4), use_lora_adapters=True))
    with torch.no_grad():
        w_sibling.aggregator.query.fill_(-0.35)
        w_sibling.core_adapters[0].q_B.fill_(-0.08)
    c_m1 = w_gen.new_cache(2)
    with torch.no_grad():
        _ = w_gen(input_ids=tok_8[:, :3], cache=c_m1, use_cache=True, R=2)
    for bad_w, msg in ((w_other, "different parent"), (w_sibling, "different learned wrapper on same parent")):
        rej = False
        try:
            bad_w(input_ids=tok_8[:, 3:4], cache=c_m1, use_cache=True, R=2)
        except ValueError:
            rej = True
        assert rej, f"Cache failed to reject {msg}!"

    c_tx = w_gen.new_cache(2)
    c_tx.begin_transaction(2)
    tx_width_rejected = False
    try:
        c_tx.stage_update_slot(0, 0, torch.zeros(1, 2, 1, 16), torch.zeros(1, 2, 1, 16))
    except ValueError:
        tx_width_rejected = True
    c_tx.abort_transaction()
    assert tx_width_rejected, "Cache failed to reject append width != tx_q_len!"

    # Value-tensor dtype mismatch (FP32 K + FP64 V) MUST be rejected BOTH on pinned-dtype AND default empty-dtype DepthSchedule!
    for sched_case, c_test in [
        ("pinned_dtype", w_gen.new_cache(2)),
        ("default_empty_dtype", DepthIndexedKVCache(DepthSchedule(arm="infiloop_scalar", num_hidden_layers=4, core_start=1, core_end=3, R=2))),
    ]:
        c_test.begin_transaction(2)
        v_dtype_rejected = False
        try:
            c_test.stage_update_slot(0, 0, torch.zeros(1, 2, 2, 16, dtype=torch.float32), torch.zeros(1, 2, 2, 16, dtype=torch.float64))
        except ValueError:
            v_dtype_rejected = True
        c_test.abort_transaction()
        assert v_dtype_rejected and c_test.get_seq_length() == 0, f"Cache failed to reject FP64 value_states on {sched_case}!"

    # batch_repeat_interleave and crop MUST transform metadata in lockstep for BOTH list AND tensor sequence_ids!
    c_meta = w_gen.new_cache(2, metadata={
        "attention_mask": torch.ones((2, 4), dtype=torch.long),
        "position_ids": torch.arange(4).unsqueeze(0).repeat(2, 1),
        "sequence_ids": ["seqA", "seqB"],
    })
    with torch.no_grad():
        _ = w_gen(input_ids=torch.cat([tok_8[:, :4], tok_8[:, :4]], dim=0), cache=c_meta, use_cache=True, R=2)
    c_meta.batch_repeat_interleave(2)
    assert c_meta.get_slot(0, 0)[0].shape[0] == 4
    assert c_meta.metadata["attention_mask"].shape == (4, 4)
    assert c_meta.metadata["position_ids"].shape == (4, 4)
    assert c_meta.metadata["sequence_ids"] == ["seqA", "seqA", "seqB", "seqB"]
    c_meta.crop(3)
    assert c_meta.get_seq_length() == 3 and c_meta.get_slot(0, 0)[0].shape[-2] == 3
    assert c_meta.metadata["attention_mask"].shape == (4, 3)
    assert c_meta.metadata["position_ids"].shape == (4, 3)

    c_meta_t = w_gen.new_cache(2, metadata={"sequence_ids": torch.tensor([101, 202], dtype=torch.long)})
    with torch.no_grad():
        _ = w_gen(input_ids=torch.cat([tok_8[:, :2], tok_8[:, :2]], dim=0), cache=c_meta_t, use_cache=True, R=2)
    c_meta_t.batch_repeat_interleave(2)
    assert torch.equal(c_meta_t.metadata["sequence_ids"], torch.tensor([101, 101, 202, 202], dtype=torch.long))

    # 7E. Checkpoint config-drift rejection: rms_norm_eps, rope_parameters, AND generation_config policy!
    with tempfile.TemporaryDirectory(prefix="f02_cfgdrift_") as tmpd2:
        meta_save = save_f02_checkpoint(w_gen, tmpd2)
        saved_fp = meta_save["parent_fingerprint_sha256"]

        # (i) rms_norm_eps drift
        base_drift = copy.deepcopy(base_gen)
        base_drift.config.rms_norm_eps = 1e-2
        cfg_drift_rejected = False
        try:
            load_f02_checkpoint(base_drift, tmpd2, expected_parent_sha256=saved_fp)
        except ValueError:
            cfg_drift_rejected = True
        assert cfg_drift_rejected, "Checkpoint loader failed to reject rms_norm_eps drift!"

        # (ii) rope_parameters.rope_theta drift (same param bytes!)
        base_rope = copy.deepcopy(base_gen)
        if isinstance(getattr(base_rope.config, "rope_parameters", None), dict):
            base_rope.config.rope_parameters = dict(base_rope.config.rope_parameters, rope_theta=100.0)
        else:
            base_rope.config.rope_theta = 100.0
        rope_rejected = False
        try:
            load_f02_checkpoint(base_rope, tmpd2, expected_parent_sha256=saved_fp)
        except ValueError:
            rope_rejected = True
        assert rope_rejected, "Checkpoint loader failed to reject rope_parameters drift!"

        # (iii) generation_config policy drift (suppress_tokens change)
        base_gpol = copy.deepcopy(base_gen)
        base_gpol.generation_config.suppress_tokens = [17]
        gpol_rejected = False
        try:
            load_f02_checkpoint(base_gpol, tmpd2, expected_parent_sha256=saved_fp)
        except ValueError:
            gpol_rejected = True
        assert gpol_rejected, "Checkpoint loader failed to reject generation_config policy drift!"

    # 7F. InfiLoop RMS overflow guard ([1e20, 1e20] must raise FloatingPointError) & STARS 1e-13 small-gain accuracy
    agg_ov = InfiLoopLogAggregator(hidden_size=2)
    with torch.no_grad():
        agg_ov.query.fill_(1.0)
    ov_rejected = False
    try:
        agg_ov.score_proposal(torch.tensor([[1e20, 1e20]], dtype=torch.float32))
    except FloatingPointError:
        ov_rejected = True
    assert ov_rejected, "InfiLoop failed to reject overflowing z^2!"

    _, p_small = stars_jacobian_penalty(lambda x: x * 1e-13, torch.zeros(1, 1, 4), seed=17, coeff=1.0)
    assert abs(float(p_small.item()) - 1e-26) <= 1e-28, f"STARS small-gain distorted: {p_small.item()}"

    # 7G. BF16 STARS FP32-shadow probe reaches all trainable adapters cleanly!
    base_bf_st = make_tiny_qwen2(seed=17, dtype=torch.bfloat16)
    for p in base_bf_st.parameters():
        p.requires_grad_(False)
    w_bf_st = F02RecurrentQwen2ForCausalLM(base_bf_st, F02RecurrentConfig(arm="plain_block", core_start=1, core_end=3, enabled_depths=(1, 2, 4), use_lora_adapters=True))
    with torch.no_grad():
        for ad in w_bf_st.core_adapters:
            ad.q_B.fill_(0.05)
            ad.o_B.fill_(0.05)
    pos_s = torch.arange(4).unsqueeze(0)
    h_in_s = torch.randn(1, 4, 64, dtype=torch.float32)
    pe_s = base_bf_st.model.rotary_emb(h_in_s.to(torch.bfloat16), pos_s)
    pen_bf, _ = stars_jacobian_penalty(
        lambda h: w_bf_st.core_block_fp32_shadow_forward(h, None, pe_s, use_adapters=True),
        h_in_s, seed=17, coeff=0.01,
    )
    pen_bf.backward()
    assert all(p.grad is not None and torch.isfinite(p.grad).all() and float(p.grad.abs().max()) > 0 for p in w_bf_st.core_adapters.parameters())

    for do_s in (False, True):
        g1 = w_gen.generate_f02(tok_8, R=2, max_new_tokens=8, do_sample=do_s, temperature=0.7, top_p=0.95, seed=2026, use_cache=True, return_scores=True)
        g2 = w_gen.generate_f02(tok_8, R=2, max_new_tokens=8, do_sample=do_s, temperature=0.7, top_p=0.95, seed=2026, use_cache=True, return_scores=True)
        assert torch.equal(g1["sequences"], g2["sequences"]), f"Non-deterministic generation do_sample={do_s}"
        for s1, s2 in zip(g1["scores"], g2["scores"]):
            assert torch.equal(s1, s2)

    print(f"  [§5 Level A PASS] All 10 dtype×arm cells + BF16/FP32 + grad_err={max_grad_err:.2e} + save/reload + generation", flush=True)
    return {
        "status": "PASS",
        "cells": cells,
        "bf16_vs_fp32_worst": bf_vs_fp_worst,
        "max_fp32_grad_err_vs_unroll": max_grad_err,
        "save_reload_byte_identical": True,
        "wrong_parent_rejected": True,
        "corrupted_state_rejected": True,
        "deterministic_generation_verified": True,
    }


# =====================================================================
# 4. §5 LEVEL B — REAL 28-LAYER QWEN2.5-1.5B SHAPE (META + CPU SMOKE)
# =====================================================================
def run_section5_level_b() -> Dict[str, Any]:
    print("[§5 Level B] Running real 28-layer Qwen2.5-1.5B meta checks + materialized CPU BF16 smoke...", flush=True)
    cfg_dict = json.load(open("/mnt/rsi-lab/models/Qwen2.5-1.5B/config.json"))
    cfg_dict["attn_implementation"] = "eager"
    qcfg = Qwen2Config(**cfg_dict)

    # 4A. Meta-tensor exact parameter & slot count verification
    with torch.device("meta"):
        meta_base = Qwen2ForCausalLM(qcfg)

    meta_counts: Dict[str, Any] = {}
    expected_extra = {
        ("native", False): 0,
        ("plain_block", False): 0,
        ("local_ungated", False): 0,
        ("local_gated", False): 12288,
        ("infiloop_scalar", False): 1537,
        ("infiloop_channel", False): 3072,
        ("plain_block", True): 196608,
        ("local_gated", True): 208896,
        ("infiloop_scalar", True): 198145,
    }
    for (arm, use_ad), exp_ex in expected_extra.items():
        ed = (1,) if arm == "native" else (1, 2, 4)
        w = F02RecurrentQwen2ForCausalLM(
            meta_base,
            F02RecurrentConfig(arm=arm, core_start=12, core_end=16, enabled_depths=ed, use_lora_adapters=use_ad, lora_rank=8),
        )
        c = w.unique_parameter_counts()
        assert c["base_unique_params"] == 1543714304, f"Base count mismatch: {c}"
        assert c["wrapper_extra_params"] == exp_ex, f"{arm}/{use_ad} extra mismatch: {c['wrapper_extra_params']} != {exp_ex}"
        assert c["embeddings_tied_by_ref"] is True
        slots = {f"R{r}": w.make_schedule(r).total_slots for r in ed}
        if arm != "native":
            assert slots == {"R1": 28, "R2": 32, "R4": 40}
        meta_counts[f"{arm}.lora={use_ad}"] = {"counts": c, "slots": slots}

    # 4B. Materialized 28-layer synthetic-weight BF16 CPU smoke (short len 1 & 4 inputs, R=1,2)
    torch.manual_seed(17)
    real_base = Qwen2ForCausalLM(qcfg).to(dtype=torch.bfloat16)
    real_base.eval()
    for p in real_base.parameters():
        p.requires_grad_(False)

    x1 = torch.tensor([[5]], dtype=torch.long)
    x4 = torch.tensor([[7, 11, 13, 17]], dtype=torch.long)
    pos4 = torch.arange(4).unsqueeze(0)
    mask4 = torch.ones((1, 4), dtype=torch.long)

    with torch.no_grad():
        ref_x1 = real_base(input_ids=x1, use_cache=False).logits
        ref_x4 = real_base(input_ids=x4, attention_mask=mask4, position_ids=pos4, use_cache=False).logits

    smoke_results: Dict[str, Any] = {}
    for arm in ("plain_block", "infiloop_scalar"):
        w = F02RecurrentQwen2ForCausalLM(
            real_base,
            F02RecurrentConfig(arm=arm, core_start=12, core_end=16, enabled_depths=(1, 2, 4), use_lora_adapters=True, lora_rank=8),
        )
        with torch.no_grad():
            # R=1 byte-identical bypass (forward + native sampled generation at seeds 17 & 2026!)
            assert torch.equal(w(input_ids=x1, use_cache=False, R=1).logits, ref_x1)
            assert torch.equal(w(input_ids=x4, attention_mask=mask4, position_ids=pos4, use_cache=False, R=1).logits, ref_x4)
            for gseed in (17, 2026):
                gkw = dict(max_new_tokens=3, do_sample=True, temperature=0.7, top_p=0.95, top_k=0, pad_token_id=0, eos_token_id=1, return_dict_in_generate=True, output_scores=True)
                torch.manual_seed(gseed)
                gp = real_base.generate(x4, **gkw)
                torch.manual_seed(gseed)
                gw = w.generate(x4, R=1, **gkw)
                assert torch.equal(gp.sequences, gw.sequences), f"28-layer BF16 R=1 sampled gen mismatch {arm} seed={gseed}"
                for sp, sw in zip(gp.scores, gw.scores):
                    assert torch.equal(sp, sw)

            # R=2 full vs cached 2+2 chunked parity
            full_r2 = w(input_ids=x4, attention_mask=mask4, position_ids=pos4, use_cache=False, R=2).logits
            c = w.new_cache(2)
            l1 = w(input_ids=x4[:, :2], attention_mask=mask4[:, :2], position_ids=pos4[:, :2], cache=c, use_cache=True, R=2).logits
            l2 = w(input_ids=x4[:, 2:], attention_mask=mask4[:, :4], position_ids=pos4[:, 2:], cache=c, use_cache=True, R=2).logits
            chunk_r2 = torch.cat([l1, l2], dim=1)
            assert len(c) == 32 and c.get_seq_length() == 4
            c.verify_no_storage_aliasing()
            st_c = compare_tensors(chunk_r2, full_r2)
            assert st_c["max_abs"] <= 0.125 and st_c["rms"] <= 0.04, f"28-layer BF16 cache parity failed {arm}: {st_c}"

            # Causality check on position 0..1 when mutating token 2..3
            x4_pert = x4.clone()
            x4_pert[0, 2:] = torch.tensor([999, 1001])
            pert_r2 = w(input_ids=x4_pert, attention_mask=mask4, position_ids=pos4, use_cache=False, R=2).logits
            assert torch.equal(pert_r2[:, :2, :], full_r2[:, :2, :]), f"28-layer causality failed {arm}"

        # Short adapter backward smoke (finite gradients on trainable adapter/aggregator)
        labels4 = x4.clone()
        labels4[:, :1] = -100
        loss = w(input_ids=x4, attention_mask=mask4, position_ids=pos4, labels=labels4, use_cache=False, R=2).loss
        assert torch.isfinite(loss), f"28-layer non-finite loss {arm}"
        loss.backward()
        grad_ok = any(p.grad is not None and torch.isfinite(p.grad).all() and float(p.grad.abs().max()) > 0 for p in w.core_adapters.parameters())
        assert grad_ok, f"28-layer adapter grad missing/zero {arm}"
        smoke_results[arm] = {
            "status": "PASS",
            "r1_bypass_byte_identical": True,
            "r2_slots": 32,
            "r2_cache_max_abs": st_c["max_abs"],
            "r2_cache_rms": st_c["rms"],
            "r2_causality_byte_identical": True,
            "r2_loss": float(loss.item()),
            "r2_adapter_grad_finite_nonzero": True,
        }

    del real_base
    print("  [§5 Level B PASS] Exact 28-layer meta counts & materialized CPU BF16 smoke verified.", flush=True)
    return {"status": "PASS", "meta_counts": meta_counts, "cpu_bf16_smoke": smoke_results}


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while True:
            b = f.read(1 << 20)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def main():
    t0 = time.time()
    set_deterministic_cpu()
    assert not torch.cuda.is_available(), "P1 CPU parity suite MUST run with CUDA_VISIBLE_DEVICES=''!"

    r_s3 = run_section3_infiloop_tests()
    r_s4 = run_section4_stars_tests()
    r_la = run_section5_level_a()
    r_lb = run_section5_level_b()

    src_files = [
        WORKTREE_ROOT / "f02_recurrent/__init__.py",
        WORKTREE_ROOT / "f02_recurrent/cache.py",
        WORKTREE_ROOT / "f02_recurrent/aggregator.py",
        WORKTREE_ROOT / "f02_recurrent/stars.py",
        WORKTREE_ROOT / "f02_recurrent/architecture.py",
        WORKTREE_ROOT / "f02_recurrent/tests/test_p1_parity.py",
    ]
    file_hashes = {str(p.relative_to(WORKTREE_ROOT)): sha256_file(p) for p in src_files}

    report = {
        "schema_version": "f02-rec-p1-cpu-parity-v1",
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "elapsed_sec": round(time.time() - t0, 2),
        "execution_mode": "CPU_SINGLE_THREAD_EAGER_DETERMINISTIC",
        "cuda_available": torch.cuda.is_available(),
        "torch_version": torch.__version__,
        "evidence_levels_completed": ["Level_A_Tiny_4Layer_FP32_BF16", "Level_B_Real_28Layer_Meta_And_CPU_BF16_Smoke"],
        "evidence_levels_pending": ["Level_C_Completed_F01_SFT_5p5h_Weights", "GPU_Production_Backend_Parity_Pending_Director_Auth"],
        "overall_status": "PASS_CPU_LEVELS_A_AND_B",
        "section3_infiloop": r_s3,
        "section4_stars": r_s4,
        "section5_level_a": r_la,
        "section5_level_b": r_lb,
        "source_file_sha256": file_hashes,
    }
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(REPORT_PATH, "w") as f:
        json.dump(report, f, indent=2)
    print(f"\n=== F02-REC P1 CPU PARITY COMPLETE ({report['elapsed_sec']}s) -> {REPORT_PATH} ===", flush=True)


if __name__ == "__main__":
    main()
