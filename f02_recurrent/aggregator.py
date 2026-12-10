"""
InfiLoop-Inspired FP32 Log-Domain Streaming Aggregator (§3 of f02_architecture_and_eval_spec_v01.md).

Implements exact overflow-free FP32 streaming recurrence:
  z_0 = F(x)
  s_t = q^T [z_t / sqrt(mean_j z_{t,j}^2 + eps)]    (FP32, no affine/bias/clipping)
  log_beta = logsigmoid(b) = -softplus(-b) < 0      (scalar b in R or vector b in R^H)
  At t=0: m_0 = s_0, l_0 = 1, h_0 = z_0             (in FP32)
  At t>=1:
    a = m_{t-1} + log_beta
    m_t = max(a, s_t)
    u = l_{t-1} * exp(a - m_t)
    v = exp(s_t - m_t)
    l_t = u + v
    h_t = (u / l_t) * h_{t-1} + (v / l_t) * z_t

Equivalence: h_t = sum_{k=0}^t beta^{t-k} exp(s_k) z_k / sum_{k=0}^t beta^{t-k} exp(s_k)
Parameter counts at H=1536:
  - scalar decay: H + 1 = 1,537 FP32 parameters (q: [H], b: [1])
  - channel decay: 2H = 3,072 FP32 parameters (q: [H], b: [H])
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Tuple

import torch
import torch.nn as nn
import torch.nn.functional as F


@dataclass
class AggregatorState:
    h: torch.Tensor        # [..., H] FP32
    m: torch.Tensor        # [..., 1] or [..., H] FP32
    ell: torch.Tensor      # [..., 1] or [..., H] FP32
    last_gamma: torch.Tensor  # [..., 1] or [..., H] FP32
    step: int


class InfiLoopLogAggregator(nn.Module):
    def __init__(self, hidden_size: int, channel_decay: bool = False, rms_eps: float = 1e-6):
        super().__init__()
        self.hidden_size = int(hidden_size)
        self.channel_decay = bool(channel_decay)
        self.rms_eps = float(rms_eps)
        # Always FP32 parameters (initialized q=0, b=0 -> beta=0.5)
        self.query = nn.Parameter(torch.zeros(self.hidden_size, dtype=torch.float32))
        if self.channel_decay:
            self.raw_decay = nn.Parameter(torch.zeros(self.hidden_size, dtype=torch.float32))
        else:
            self.raw_decay = nn.Parameter(torch.zeros(1, dtype=torch.float32))

    def log_beta(self) -> torch.Tensor:
        with torch.amp.autocast(device_type="cuda", enabled=False), torch.amp.autocast(device_type="cpu", enabled=False):
            b = self.raw_decay.float()
            if not torch.isfinite(b).all():
                raise FloatingPointError("Non-finite raw_decay parameter in InfiLoopLogAggregator")
            lb = F.logsigmoid(b)
            if not torch.isfinite(lb).all() or not (lb < 0.0).all():
                raise FloatingPointError(
                    f"InfiLoopLogAggregator log_beta saturated or non-finite: min={lb.min().item()}, max={lb.max().item()}"
                )
            return lb

    def score_proposal(self, z: torch.Tensor) -> torch.Tensor:
        """Compute s_t = q^T RMSNorm(z_t) in FP32 with autocast disabled. Returns shape [..., 1]."""
        with torch.amp.autocast(device_type="cuda", enabled=False), torch.amp.autocast(device_type="cpu", enabled=False):
            zf = z.float()
            if not torch.isfinite(zf).all():
                raise FloatingPointError("Non-finite proposal tensor z passed to InfiLoopLogAggregator")
            q = self.query.float()
            if not torch.isfinite(q).all():
                raise FloatingPointError("Non-finite query parameter in InfiLoopLogAggregator")
            z_sq = zf.pow(2)
            if not torch.isfinite(z_sq).all():
                raise FloatingPointError("Overflow in intermediate z^2 during RMSNorm in InfiLoopLogAggregator")
            rms = torch.sqrt(z_sq.mean(dim=-1, keepdim=True) + self.rms_eps)
            if not torch.isfinite(rms).all():
                raise FloatingPointError("Non-finite RMS denominator in InfiLoopLogAggregator")
            z_norm = zf / rms
            if not torch.isfinite(z_norm).all():
                raise FloatingPointError("Non-finite normalized proposal in InfiLoopLogAggregator")
            s = torch.matmul(z_norm, q).unsqueeze(-1)  # [..., 1]
            if not torch.isfinite(s).all():
                raise FloatingPointError("Non-finite score s_t in InfiLoopLogAggregator")
            return s

    def init_state(self, z0: torch.Tensor, score0: Optional[torch.Tensor] = None) -> AggregatorState:
        """Initialize streaming state at proposal t=0 in FP32."""
        with torch.amp.autocast(device_type="cuda", enabled=False), torch.amp.autocast(device_type="cpu", enabled=False):
            z0_f = z0.float()
            if not torch.isfinite(z0_f).all():
                raise FloatingPointError("Non-finite initial proposal z0 in InfiLoopLogAggregator")
            s0 = self.score_proposal(z0_f) if score0 is None else score0.float()
            if s0.ndim == z0_f.ndim - 1:
                s0 = s0.unsqueeze(-1)
            if not torch.isfinite(s0).all():
                raise FloatingPointError("Non-finite initial score s0 in InfiLoopLogAggregator")
            if self.channel_decay:
                # Broadcast scalar score s0 across H channels
                m0 = s0.expand_as(z0_f).clone()
                ell0 = torch.ones_like(z0_f, dtype=torch.float32)
            else:
                m0 = s0
                ell0 = torch.ones_like(s0, dtype=torch.float32)
            return AggregatorState(
                h=z0_f,
                m=m0,
                ell=ell0,
                last_gamma=torch.ones_like(ell0),
                step=0,
            )

    def update(
        self,
        state: AggregatorState,
        z_t: torch.Tensor,
        score_t: Optional[torch.Tensor] = None,
    ) -> AggregatorState:
        """Single streaming update at proposal t >= 1 in strict FP32."""
        with torch.amp.autocast(device_type="cuda", enabled=False), torch.amp.autocast(device_type="cpu", enabled=False):
            zf = z_t.float()
            if not torch.isfinite(zf).all():
                raise FloatingPointError(f"Non-finite proposal z_t at step {state.step + 1}")
            st = self.score_proposal(zf) if score_t is None else score_t.float()
            if st.ndim == zf.ndim - 1:
                st = st.unsqueeze(-1)
            if not torch.isfinite(st).all():
                raise FloatingPointError(f"Non-finite score s_t at step {state.step + 1}")
            lb = self.log_beta()
            # Broadcast lb to match m shape: [..., 1] or [..., H]
            view_shape = [1] * (zf.ndim - 1) + [lb.numel()]
            lb_b = lb.view(*view_shape)
            st_b = st.expand_as(zf) if self.channel_decay else st

            a = state.m + lb_b
            m_new = torch.maximum(a, st_b)
            u = state.ell * torch.exp(a - m_new)
            v = torch.exp(st_b - m_new)
            ell_new = u + v
            w_old = u / ell_new
            w_new = v / ell_new
            h_new = w_old * state.h + w_new * zf

            if not (torch.isfinite(m_new).all() and torch.isfinite(ell_new).all() and torch.isfinite(h_new).all()):
                raise FloatingPointError(f"Non-finite state update at step {state.step + 1}")

            return AggregatorState(
                h=h_new,
                m=m_new,
                ell=ell_new,
                last_gamma=w_new,
                step=state.step + 1,
            )

    @staticmethod
    def log_mass(state: AggregatorState) -> torch.Tensor:
        """Exact log D_t = m_t + log(ell_t) in FP32."""
        return state.m + torch.log(state.ell)

    def aggregate_sequence(
        self,
        proposals: list[torch.Tensor],
        scores: Optional[list[torch.Tensor]] = None,
    ) -> Tuple[torch.Tensor, AggregatorState]:
        """Helper for standalone reference testing over a list of proposals [z_0, ..., z_{R-1}]."""
        if not proposals:
            raise ValueError("proposals must be non-empty")
        st = self.init_state(proposals[0], None if scores is None else scores[0])
        for t in range(1, len(proposals)):
            st = self.update(st, proposals[t], None if scores is None else scores[t])
        return st.h, st
