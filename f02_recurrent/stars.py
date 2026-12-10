"""
Training-Only STARS Jacobian Spectral-Radius Probe (§4 of f02_architecture_and_eval_spec_v01.md).

Computes two-step power-iteration directional gain estimate in FP32 on the whole
recurrent core map f_theta:
  1. Draw seeded Rademacher vector v_0 on valid token coordinates, zeroing padding,
     normalized to unit Euclidean norm per sequence.
  2. w = J v_0 via autodiff JVP at detached sampled state h.
  3. v_1 = stopgrad(w / ||w||_2) (zero if ||w||_2 == 0).
  4. u = J v_1 via autodiff JVP retaining graph to trainable theta (stopgrad on h and v_1 only!).
  5. p_ex = ||u||_2^2 per example (0 if ||w||_2 == 0); penalty = coeff * mean(p_ex).

Adds zero learned parameters. Disabled completely at inference.
"""

from __future__ import annotations

from typing import Callable, Optional, Tuple

import torch


def _jvp_double_backward(
    func: Callable[[torch.Tensor], torch.Tensor],
    primals: torch.Tensor,
    tangents: torch.Tensor,
    create_graph: bool,
) -> torch.Tensor:
    """
    Compute directional derivative J(primals) @ tangents using reverse-over-reverse
    (double-VJP trick) so that ALL PyTorch ops (including SDPA/RMSNorm/SiLU) support
    `create_graph=True` with gradients flowing cleanly back to trainable parameters theta!

    Proof:
      Let g(u) = <u, func(h)> where u is a dummy vector with same shape as output.
      vjp_h = d/dh <u, func(h)> = J^T u.
      Then d/du <vjp_h, v> = d/du <J^T u, v> = d/du <u, J v> = J v!
      Keeping create_graph=True on the second grad preserves the exact graph wrt theta!
    """
    h = primals.detach().requires_grad_(True)
    y = func(h)
    u = torch.zeros_like(y, requires_grad=True)
    (vjp_h,) = torch.autograd.grad(
        outputs=y,
        inputs=h,
        grad_outputs=u,
        create_graph=True,
        retain_graph=True,
        allow_unused=False,
    )
    (jvp_out,) = torch.autograd.grad(
        outputs=vjp_h,
        inputs=u,
        grad_outputs=tangents.detach(),
        create_graph=create_graph,
        retain_graph=create_graph,
        allow_unused=False,
    )
    return jvp_out


def sample_rademacher_unit_probe(
    shape: Tuple[int, ...],
    valid_mask: Optional[torch.Tensor],
    device: torch.device,
    seed: int,
) -> torch.Tensor:
    """Draw seeded FP32 Rademacher vector on valid coordinates, unit L2 norm per batch item."""
    gen = torch.Generator(device="cpu")
    gen.manual_seed(int(seed))
    bits = torch.randint(0, 2, shape, generator=gen, dtype=torch.int8)
    v = (bits.to(torch.float32) * 2.0 - 1.0).to(device)
    if valid_mask is not None:
        m = valid_mask.to(device=device, dtype=torch.float32)
        while m.ndim < v.ndim:
            m = m.unsqueeze(-1)
        v = v * m
    # Normalize per batch element (dim 0 is batch) without distorting tiny nonzero norms
    reduce_dims = tuple(range(1, v.ndim))
    norms = torch.linalg.vector_norm(v, ord=2, dim=reduce_dims, keepdim=True)
    safe_norms = torch.where(norms > 0.0, norms, torch.ones_like(norms))
    v = torch.where(norms > 0.0, v / safe_norms, torch.zeros_like(v))
    return v


def stars_jacobian_penalty(
    core_map_fn: Callable[[torch.Tensor], torch.Tensor],
    sampled_h: torch.Tensor,
    valid_mask: Optional[torch.Tensor] = None,
    seed: int = 17,
    coeff: float = 0.01,
) -> Tuple[torch.Tensor, torch.Tensor]:
    """
    Compute STARS directional Jacobian penalty in FP32 with autocast disabled.

    Args:
      core_map_fn: Callable taking h [B, S, H] (FP32) and returning f_theta(h) [B, S, H] (FP32),
                   holding mask/positions/conditioning constant.
      sampled_h:   Detached hidden state [B, S, H] from a uniformly sampled extra repeat.
      valid_mask:  Optional [B, S] boolean/float mask (1=valid token, 0=padding).
      seed:        Deterministic seed for Rademacher probe v_0.
      coeff:       Penalty weight (default 0.01 per §4).

    Returns:
      (weighted_penalty_scalar, per_example_p_tensor)
    """
    with torch.amp.autocast(device_type="cuda", enabled=False), torch.amp.autocast(device_type="cpu", enabled=False):
        h_f = sampled_h.detach().float()
        if not torch.isfinite(h_f).all():
            raise FloatingPointError("Non-finite sampled_h passed to stars_jacobian_penalty")

        mask_f: Optional[torch.Tensor] = None
        if valid_mask is not None:
            mask_f = valid_mask.to(device=h_f.device, dtype=torch.float32)
            while mask_f.ndim < h_f.ndim:
                mask_f = mask_f.unsqueeze(-1)

        def masked_map(h_in: torch.Tensor) -> torch.Tensor:
            out = core_map_fn(h_in).float()
            if mask_f is not None:
                out = out * mask_f
            return out

        v0 = sample_rademacher_unit_probe(tuple(h_f.shape), valid_mask, h_f.device, seed)

        # Step 1: w = J v_0 (no graph needed for v_1 direction; stopgrad applied to v_1)
        w = _jvp_double_backward(masked_map, h_f, v0, create_graph=False).detach()
        if mask_f is not None:
            w = w * mask_f
        reduce_dims = tuple(range(1, w.ndim))
        w_norm = torch.linalg.vector_norm(w, ord=2, dim=reduce_dims, keepdim=True)
        safe_w_norm = torch.where(w_norm > 0.0, w_norm, torch.ones_like(w_norm))
        v1 = torch.where(w_norm > 0.0, w / safe_w_norm, torch.zeros_like(w)).detach()

        # Step 2: u = J v_1 (MUST retain graph to trainable theta!)
        u = _jvp_double_backward(masked_map, h_f, v1, create_graph=True)
        if mask_f is not None:
            u = u * mask_f
        p_ex = u.pow(2).sum(dim=reduce_dims)  # [B]
        # Zero out examples where w == 0
        zero_mask = (w_norm.reshape(-1) > 0.0).to(p_ex.dtype)
        p_ex = p_ex * zero_mask

        if not torch.isfinite(p_ex).all():
            raise FloatingPointError("Non-finite STARS penalty p_ex")

        return coeff * p_ex.mean(), p_ex.detach()
