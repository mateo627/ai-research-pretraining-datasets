"""
F02-REC Recurrent Qwen2 Wrapper (§2, §3, §5, §7 of f02_architecture_and_eval_spec_v01.md).

Wraps an unmodified Qwen2ForCausalLM with:
  - Arms:
      * native:           unmodified parent (R=1 only)
      * plain_block:      y_r = F(y_{r-1}) over core_layers [core_start, core_end), +0 params
      * local_ungated:    apply each core layer L_i R times before advancing i, +0 params
      * local_gated:      UpLoop-inspired per-layer channel tanh gates on r>0, +4*2H=12,288 params
      * infiloop_scalar:  whole-block core + FP32 log-domain scalar-decay aggregator, +H+1=1,537 params
      * infiloop_channel: whole-block core + FP32 log-domain channel-decay aggregator, +2H=3,072 params
  - Optional RepeatLoRAAdapter (P3 tier 1): rank-8 on Q & O projections in core layers (+196,608 params).
      * For recurrent arms: active ONLY on extra visits (r > 0), preserving exact R=1 F01 identity.
      * For ordinary SFT control arm S (`adapter_on_first_visit=True`): active on r = 0.
  - Exact R=1 Public Bypass: dispatches directly to unchanged parent forward/generate when R=1
    (unless `force_generic_one_pass=True` for §5 wrapper-graph testing or `adapter_on_first_visit=True`).
  - Depth-indexed KV cache (`DepthIndexedKVCache`) with zero physical layer mutation.
  - Strict checkpoint save/load verifying parent SHA-256, config, tied embeddings, and shapes.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
from dataclasses import asdict, dataclass
from typing import Any, Callable, Dict, List, Optional, Tuple

import torch
import torch.nn as nn
import torch.nn.functional as F
from transformers.cache_utils import Cache
from transformers.masking_utils import create_causal_mask, create_sliding_window_causal_mask
from transformers.modeling_outputs import CausalLMOutputWithPast
from transformers.modeling_utils import ALL_ATTENTION_FUNCTIONS
from transformers.models.qwen2.modeling_qwen2 import (
    Qwen2DecoderLayer,
    Qwen2ForCausalLM,
    apply_rotary_pos_emb,
    eager_attention_forward,
)

from .aggregator import AggregatorState, InfiLoopLogAggregator
from .cache import DepthIndexedKVCache, DepthSchedule

VALID_ARMS = {
    "native",
    "plain_block",
    "local_ungated",
    "local_gated",
    "infiloop_scalar",
    "infiloop_channel",
}


@dataclass
class F02RecurrentConfig:
    arm: str = "plain_block"
    core_start: int = 12
    core_end: int = 16  # exclusive -> layers 12, 13, 14, 15
    enabled_depths: Tuple[int, ...] = (1, 2, 4)
    default_R: int = 1
    use_lora_adapters: bool = False
    lora_rank: int = 8
    adapter_on_first_visit: bool = False  # True ONLY for ordinary SFT control arm S
    lora_init_seed: int = 17
    schema_version: str = "f02-rec-arch-v0.1"

    def validate(self, num_hidden_layers: int) -> None:
        if self.arm not in VALID_ARMS:
            raise ValueError(f"Unknown arm {self.arm!r}; must be in {sorted(VALID_ARMS)}")
        if not (0 <= self.core_start < self.core_end <= num_hidden_layers):
            raise ValueError(
                f"Invalid core [{self.core_start}, {self.core_end}) for {num_hidden_layers} layers"
            )
        if not self.enabled_depths:
            raise ValueError("enabled_depths must be non-empty")
        for r in self.enabled_depths:
            if not isinstance(r, int) or isinstance(r, bool) or r < 1:
                raise ValueError(f"Invalid enabled depth {r!r}")
        if self.arm == "native" and tuple(self.enabled_depths) != (1,):
            raise ValueError("native arm only supports enabled_depths=(1,)")
        if self.default_R not in self.enabled_depths:
            raise ValueError(f"default_R={self.default_R} not in enabled_depths={self.enabled_depths}")
        if self.adapter_on_first_visit and not self.use_lora_adapters:
            raise ValueError("adapter_on_first_visit=True requires use_lora_adapters=True")


class RepeatLoRAAdapter(nn.Module):
    """
    Rank-r low-rank update DeltaW = B @ A (scale alpha/r = 1) on Q & O projections
    for a single physical core layer.
    A ~ Uniform(-1/sqrt(H), +1/sqrt(H)), B = 0, no bias/dropout.
    """

    def __init__(self, hidden_size: int, rank: int = 8, seed: int = 17):
        super().__init__()
        self.hidden_size = int(hidden_size)
        self.rank = int(rank)
        gen = torch.Generator(device="cpu")
        gen.manual_seed(int(seed))
        bound = 1.0 / math.sqrt(float(self.hidden_size))
        a_q = torch.empty((self.rank, self.hidden_size), dtype=torch.float32).uniform_(-bound, bound, generator=gen)
        a_o = torch.empty((self.rank, self.hidden_size), dtype=torch.float32).uniform_(-bound, bound, generator=gen)
        self.q_A = nn.Parameter(a_q)
        self.q_B = nn.Parameter(torch.zeros((self.hidden_size, self.rank), dtype=torch.float32))
        self.o_A = nn.Parameter(a_o)
        self.o_B = nn.Parameter(torch.zeros((self.hidden_size, self.rank), dtype=torch.float32))

    def delta_q(self, x: torch.Tensor) -> torch.Tensor:
        orig_dtype = x.dtype
        out = F.linear(F.linear(x, self.q_A.to(orig_dtype)), self.q_B.to(orig_dtype))
        return out

    def delta_o(self, x: torch.Tensor) -> torch.Tensor:
        orig_dtype = x.dtype
        out = F.linear(F.linear(x, self.o_A.to(orig_dtype)), self.o_B.to(orig_dtype))
        return out


class F02RecurrentQwen2ForCausalLM(nn.Module):
    """
    Wrapper around an unmodified Qwen2ForCausalLM implementing F02-REC §2, §3, §5, §7.
    """

    def __init__(self, base_model: Qwen2ForCausalLM, rec_config: F02RecurrentConfig):
        super().__init__()
        self.base_model = base_model
        self.config = base_model.config
        self.rec_config = rec_config
        self.rec_config.validate(self.config.num_hidden_layers)

        h = int(self.config.hidden_size)
        core_len = self.rec_config.core_end - self.rec_config.core_start

        # Arm-specific extra parameters (strictly matching §2 table)
        self.local_attn_gates: Optional[nn.ParameterList] = None
        self.local_mlp_gates: Optional[nn.ParameterList] = None
        self.aggregator: Optional[InfiLoopLogAggregator] = None
        self.core_adapters: Optional[nn.ModuleList] = None

        if self.rec_config.arm == "local_gated":
            # 4 * 2H = 12,288 params at H=1536, initialized to 0 (tanh(0)=0)
            self.local_attn_gates = nn.ParameterList(
                [nn.Parameter(torch.zeros(h, dtype=torch.float32)) for _ in range(core_len)]
            )
            self.local_mlp_gates = nn.ParameterList(
                [nn.Parameter(torch.zeros(h, dtype=torch.float32)) for _ in range(core_len)]
            )
        elif self.rec_config.arm == "infiloop_scalar":
            self.aggregator = InfiLoopLogAggregator(h, channel_decay=False, rms_eps=self.config.rms_norm_eps)
        elif self.rec_config.arm == "infiloop_channel":
            self.aggregator = InfiLoopLogAggregator(h, channel_decay=True, rms_eps=self.config.rms_norm_eps)

        if self.rec_config.use_lora_adapters:
            self.core_adapters = nn.ModuleList(
                [
                    RepeatLoRAAdapter(h, rank=self.rec_config.lora_rank, seed=self.rec_config.lora_init_seed + idx)
                    for idx in range(core_len)
                ]
            )

    def validate_R(self, R: Optional[int]) -> int:
        val = self.rec_config.default_R if R is None else R
        if not isinstance(val, int) or isinstance(val, bool) or val < 1:
            raise ValueError(f"R must be a positive integer >= 1, got {val!r}")
        if val not in self.rec_config.enabled_depths:
            raise ValueError(f"Requested R={val} is not in enabled_depths={self.rec_config.enabled_depths}")
        return val

    def make_schedule(self, R: int) -> DepthSchedule:
        p0 = next(self.base_model.parameters())
        cfg_fp = _config_behavior_fingerprint(self.config, getattr(self.base_model, "generation_config", None))
        h = hashlib.sha256()
        h.update(f"{cfg_fp}|{p0.dtype}|{id(self.base_model)}|{id(self)}|{p0.data_ptr() if not p0.is_meta else 'meta'}".encode("utf-8"))
        # Bind wrapper's own learned adapter/gate/aggregator weights so two wrappers sharing one parent cannot alias caches!
        for name, wp in sorted(self.named_parameters()):
            if name.startswith("base_model."):
                continue
            h.update(f"|{name}:{tuple(wp.shape)}:{wp.dtype}:".encode("utf-8"))
            if not wp.is_meta:
                h.update(wp.detach().cpu().contiguous().view(torch.uint8).numpy().tobytes())
        return DepthSchedule(
            arm=self.rec_config.arm,
            num_hidden_layers=self.config.num_hidden_layers,
            core_start=self.rec_config.core_start,
            core_end=self.rec_config.core_end,
            R=R,
            model_fingerprint=h.hexdigest()[:24],
            dtype=str(p0.dtype),
        )

    def new_cache(self, R: int, metadata: Optional[Dict[str, Any]] = None) -> DepthIndexedKVCache:
        R = self.validate_R(R)
        return DepthIndexedKVCache(self.make_schedule(R), metadata=metadata)

    def unique_parameter_counts(self) -> Dict[str, int]:
        """Count unique Parameter storage by data_ptr (respecting weight tying!)."""
        def count_unique(params) -> int:
            seen = set()
            total = 0
            for p in params:
                key = id(p)
                if key not in seen:
                    seen.add(key)
                    total += p.numel()
            return total

        base_total = count_unique(self.base_model.parameters())
        extra_params = [
            p for n, p in self.named_parameters() if not n.startswith("base_model.")
        ]
        extra_total = count_unique(extra_params)
        all_total = count_unique(self.parameters())
        trainable_total = count_unique(p for p in self.parameters() if p.requires_grad)
        return {
            "base_unique_params": base_total,
            "wrapper_extra_params": extra_total,
            "total_unique_params": all_total,
            "trainable_unique_params": trainable_total,
            "embeddings_tied_by_ref": (
                self.base_model.model.embed_tokens.weight.data_ptr() == self.base_model.lm_head.weight.data_ptr()
                if not self.base_model.model.embed_tokens.weight.is_meta
                else (self.base_model.model.embed_tokens.weight is self.base_model.lm_head.weight)
            ),
        }

    def _run_decoder_layer_with_options(
        self,
        layer: Qwen2DecoderLayer,
        hidden_states: torch.Tensor,
        attention_mask: Optional[torch.Tensor],
        position_ids: torch.LongTensor,
        position_embeddings: Tuple[torch.Tensor, torch.Tensor],
        cache_view: Any,
        use_cache: bool,
        attn_gate: Optional[torch.Tensor] = None,
        mlp_gate: Optional[torch.Tensor] = None,
        adapter: Optional[RepeatLoRAAdapter] = None,
        return_attn_weights: bool = False,
        **kwargs: Any,
    ):
        """
        Execute one physical Qwen2DecoderLayer.
        When attn_gate is None, mlp_gate is None, adapter is None, and return_attn_weights is False,
        calls native layer.forward directly!
        When return_attn_weights is True, returns (hidden_states, attn_weights).
        """
        if attn_gate is None and mlp_gate is None and adapter is None and not return_attn_weights:
            return layer(
                hidden_states,
                attention_mask=attention_mask,
                position_embeddings=position_embeddings,
                position_ids=position_ids,
                cache=cache_view,
                use_cache=use_cache,
                **kwargs,
            )

        # Pure-functional local attention + optional Q/O adapter path:
        # ZERO shared module forward hooks -> 100% thread-safe & concurrent-request isolated!
        residual = hidden_states
        normed = layer.input_layernorm(hidden_states)
        attn_weights: Optional[torch.Tensor] = None

        if adapter is None:
            attn_out, attn_weights = layer.self_attn(
                hidden_states=normed,
                attention_mask=attention_mask,
                position_ids=position_ids,
                cache=cache_view,
                use_cache=use_cache,
                position_embeddings=position_embeddings,
                output_attentions=return_attn_weights,
                **kwargs,
            )
        else:
            attn = layer.self_attn
            input_shape = normed.shape[:-1]
            hidden_shape = (*input_shape, -1, attn.head_dim)

            q_proj_out = attn.q_proj(normed) + adapter.delta_q(normed)
            query_states = q_proj_out.view(hidden_shape).transpose(1, 2)
            key_states = attn.k_proj(normed).view(hidden_shape).transpose(1, 2)
            value_states = attn.v_proj(normed).view(hidden_shape).transpose(1, 2)

            cos, sin = position_embeddings
            query_states, key_states = apply_rotary_pos_emb(query_states, key_states, cos, sin)

            if cache_view is not None:
                key_states, value_states = cache_view.update(key_states, value_states, attn.layer_idx, kwargs=kwargs)

            attention_interface = ALL_ATTENTION_FUNCTIONS.get_interface(
                attn.config._attn_implementation, eager_attention_forward
            )
            attn_raw, attn_weights = attention_interface(
                attn,
                query_states,
                key_states,
                value_states,
                attention_mask,
                dropout=0.0 if not attn.training else attn.attention_dropout,
                scaling=attn.scaling,
                sliding_window=attn.sliding_window,
                output_attentions=return_attn_weights,
                **kwargs,
            )
            attn_flat = attn_raw.reshape(*input_shape, -1).contiguous()
            attn_out = attn.o_proj(attn_flat) + adapter.delta_o(attn_flat)

        if attn_gate is not None:
            g_a = torch.tanh(attn_gate).to(dtype=attn_out.dtype, device=attn_out.device)
            hidden_states = residual + attn_out * g_a
        else:
            hidden_states = residual + attn_out

        residual = hidden_states
        mlp_out = layer.mlp(layer.post_attention_layernorm(hidden_states))
        if mlp_gate is not None:
            g_m = torch.tanh(mlp_gate).to(dtype=mlp_out.dtype, device=mlp_out.device)
            hidden_states = residual + mlp_out * g_m
        else:
            hidden_states = residual + mlp_out

        if return_attn_weights:
            return hidden_states, attn_weights
        return hidden_states

    def _prepare_masks_and_positions(
        self,
        inputs_embeds: torch.Tensor,
        attention_mask: Optional[torch.Tensor],
        position_ids: Optional[torch.LongTensor],
        cache: Optional[Cache],
    ) -> Tuple[torch.LongTensor, Dict[str, Optional[torch.Tensor]], Tuple[torch.Tensor, torch.Tensor]]:
        base_m = self.base_model.model
        if position_ids is None:
            past_seen = cache.get_seq_length() if cache is not None else 0
            position_ids = torch.arange(inputs_embeds.shape[1], device=inputs_embeds.device) + past_seen
            position_ids = position_ids.unsqueeze(0)

        if not isinstance(causal_mask_mapping := attention_mask, dict):
            mask_kwargs = {
                "config": self.config,
                "inputs_embeds": inputs_embeds,
                "attention_mask": attention_mask,
                "cache": cache,
                "position_ids": position_ids,
            }
            causal_mask_mapping = {
                "full_attention": create_causal_mask(**mask_kwargs),
            }
            if base_m.has_sliding_layers:
                causal_mask_mapping["sliding_attention"] = create_sliding_window_causal_mask(**mask_kwargs)

        position_embeddings = base_m.rotary_emb(inputs_embeds, position_ids)
        return position_ids, causal_mask_mapping, position_embeddings

    def core_block_forward(
        self,
        hidden_states: torch.Tensor,
        causal_mask_mapping: Dict[str, Optional[torch.Tensor]],
        position_ids: torch.LongTensor,
        position_embeddings: Tuple[torch.Tensor, torch.Tensor],
        use_adapters: bool = False,
        cache: Optional[DepthIndexedKVCache] = None,
        loop_idx: int = 0,
        use_cache: bool = False,
        trace_hook: Optional[Callable[[int, int], None]] = None,
        collected_hidden: Optional[List[torch.Tensor]] = None,
        collected_attns: Optional[List[torch.Tensor]] = None,
        **kwargs: Any,
    ) -> torch.Tensor:
        """Execute one full pass of the physical core block [core_start, core_end)."""
        layers = self.base_model.model.layers
        layer_types = self.config.layer_types
        h = hidden_states
        for offset, i in enumerate(range(self.rec_config.core_start, self.rec_config.core_end)):
            if trace_hook is not None:
                trace_hook(i, loop_idx)
            adapter = self.core_adapters[offset] if (use_adapters and self.core_adapters is not None) else None
            cview = cache.slot_view(i, loop_idx) if cache is not None else None
            res = self._run_decoder_layer_with_options(
                layers[i],
                h,
                attention_mask=causal_mask_mapping[layer_types[i]],
                position_ids=position_ids,
                position_embeddings=position_embeddings,
                cache_view=cview,
                use_cache=use_cache,
                adapter=adapter,
                return_attn_weights=(collected_attns is not None),
                **kwargs,
            )
            if collected_attns is not None:
                h, w_attn = res
                if w_attn is not None:
                    collected_attns.append(w_attn)
            else:
                h = res
            if collected_hidden is not None:
                collected_hidden.append(h)
        return h

    def core_block_fp32_shadow_forward(
        self,
        hidden_states_fp32: torch.Tensor,
        attention_mask_fp32: Optional[torch.Tensor],
        position_embeddings_fp32: Tuple[torch.Tensor, torch.Tensor],
        use_adapters: bool = True,
    ) -> torch.Tensor:
        """
        FP32 shadow forward of the 4-layer core block for §4 STARS Jacobian probes on BF16 models.
        Casts frozen parent weights to FP32 on-the-fly while preserving live FP32 autograd graph
        through trainable RepeatLoRAAdapter parameters!
        """
        layers = self.base_model.model.layers
        eps = float(self.config.rms_norm_eps)
        h = hidden_states_fp32.float()
        cos, sin = position_embeddings_fp32[0].float(), position_embeddings_fp32[1].float()
        mask_f = attention_mask_fp32.float() if attention_mask_fp32 is not None else None

        for offset, i in enumerate(range(self.rec_config.core_start, self.rec_config.core_end)):
            layer = layers[i]
            adapter = self.core_adapters[offset] if (use_adapters and self.core_adapters is not None) else None

            # Input RMSNorm in FP32
            res = h
            var = h.pow(2).mean(dim=-1, keepdim=True)
            normed = h * torch.rsqrt(var + eps) * layer.input_layernorm.weight.detach().float()

            attn = layer.self_attn
            input_shape = normed.shape[:-1]
            hidden_shape = (*input_shape, -1, attn.head_dim)
            q_lin = F.linear(normed, attn.q_proj.weight.detach().float(), None if attn.q_proj.bias is None else attn.q_proj.bias.detach().float())
            if adapter is not None:
                q_lin = q_lin + F.linear(F.linear(normed, adapter.q_A.float()), adapter.q_B.float())
            k_lin = F.linear(normed, attn.k_proj.weight.detach().float(), None if attn.k_proj.bias is None else attn.k_proj.bias.detach().float())
            v_lin = F.linear(normed, attn.v_proj.weight.detach().float(), None if attn.v_proj.bias is None else attn.v_proj.bias.detach().float())

            q = q_lin.view(hidden_shape).transpose(1, 2)
            k = k_lin.view(hidden_shape).transpose(1, 2)
            v = v_lin.view(hidden_shape).transpose(1, 2)
            q, k = apply_rotary_pos_emb(q, k, cos, sin)

            # Eager GQA attention in FP32 (supports double-backward cleanly!)
            n_rep = attn.num_key_value_groups
            if n_rep > 1:
                k = k[:, :, None, :, :].expand(k.shape[0], k.shape[1], n_rep, k.shape[2], k.shape[3]).reshape(k.shape[0], k.shape[1] * n_rep, k.shape[2], k.shape[3])
                v = v[:, :, None, :, :].expand(v.shape[0], v.shape[1], n_rep, v.shape[2], v.shape[3]).reshape(v.shape[0], v.shape[1] * n_rep, v.shape[2], v.shape[3])
            scores = torch.matmul(q, k.transpose(-2, -1)) * float(attn.scaling)
            if mask_f is not None:
                scores = scores + mask_f[:, :, :, : k.shape[-2]]
            probs = F.softmax(scores, dim=-1)
            attn_raw = torch.matmul(probs, v).transpose(1, 2).reshape(*input_shape, -1).contiguous()
            o_lin = F.linear(attn_raw, attn.o_proj.weight.detach().float(), None if attn.o_proj.bias is None else attn.o_proj.bias.detach().float())
            if adapter is not None:
                o_lin = o_lin + F.linear(F.linear(attn_raw, adapter.o_A.float()), adapter.o_B.float())
            h = res + o_lin

            # Post-attention RMSNorm + SwiGLU MLP in FP32
            res = h
            var2 = h.pow(2).mean(dim=-1, keepdim=True)
            n2 = h * torch.rsqrt(var2 + eps) * layer.post_attention_layernorm.weight.detach().float()
            mlp = layer.mlp
            gate = F.silu(F.linear(n2, mlp.gate_proj.weight.detach().float()))
            up = F.linear(n2, mlp.up_proj.weight.detach().float())
            down = F.linear(gate * up, mlp.down_proj.weight.detach().float())
            h = res + down
        return h

    def forward(
        self,
        input_ids: Optional[torch.LongTensor] = None,
        attention_mask: Optional[torch.Tensor] = None,
        position_ids: Optional[torch.LongTensor] = None,
        past_key_values: Optional[Any] = None,
        cache: Optional[Any] = None,
        inputs_embeds: Optional[torch.Tensor] = None,
        labels: Optional[torch.LongTensor] = None,
        use_cache: Optional[bool] = None,
        logits_to_keep: int | torch.Tensor = 0,
        output_attentions: Optional[bool] = None,
        output_hidden_states: Optional[bool] = None,
        return_dict: Optional[bool] = None,
        R: Optional[int] = None,
        force_generic_one_pass: bool = False,
        trace_hook: Optional[Callable[[int, int], None]] = None,
        return_diagnostics: bool = False,
        **kwargs: Any,
    ):
        if past_key_values is not None and cache is not None:
            raise ValueError("Specify at most one of cache or past_key_values")
        active_cache = cache if cache is not None else past_key_values

        R_val = self.validate_R(R)
        use_cache_flag = self.config.use_cache if use_cache is None else bool(use_cache)
        out_attn_flag = self.config.output_attentions if output_attentions is None else bool(output_attentions)
        out_hid_flag = self.config.output_hidden_states if output_hidden_states is None else bool(output_hidden_states)

        # EXACT R=1 PUBLIC BYPASS (§2 Identity Theorem):
        # Dispatch directly to unchanged parent forward with native cache interface.
        can_public_bypass = (
            R_val == 1
            and not force_generic_one_pass
            and not self.rec_config.adapter_on_first_visit
            and trace_hook is None
            and not isinstance(active_cache, DepthIndexedKVCache)
        )
        if can_public_bypass:
            return self.base_model(
                input_ids=input_ids,
                attention_mask=attention_mask,
                position_ids=position_ids,
                cache=active_cache,
                inputs_embeds=inputs_embeds,
                labels=labels,
                use_cache=use_cache_flag,
                logits_to_keep=logits_to_keep,
                output_attentions=output_attentions,
                output_hidden_states=output_hidden_states,
                return_dict=return_dict,
                **kwargs,
            )

        if (input_ids is None) ^ (inputs_embeds is not None):
            raise ValueError("You must specify exactly one of input_ids or inputs_embeds")

        base_m = self.base_model.model
        if inputs_embeds is None:
            inputs_embeds = base_m.embed_tokens(input_ids)

        schedule = self.make_schedule(R_val)
        depth_cache: Optional[DepthIndexedKVCache] = None
        if use_cache_flag:
            if active_cache is None:
                depth_cache = DepthIndexedKVCache(schedule)
            elif isinstance(active_cache, DepthIndexedKVCache):
                active_cache.assert_schedule_matches(schedule)
                depth_cache = active_cache
            else:
                raise TypeError(
                    f"Expected DepthIndexedKVCache for generic/recurrent path (R={R_val}), "
                    f"got {type(active_cache).__name__}"
                )
        elif active_cache is not None:
            if isinstance(active_cache, DepthIndexedKVCache):
                active_cache.assert_schedule_matches(schedule)

        q_len = int(inputs_embeds.shape[1])
        if depth_cache is not None:
            depth_cache.begin_transaction(q_len)

        diagnostics: Dict[str, Any] = {"R": R_val, "arm": self.rec_config.arm}

        try:
            position_ids, causal_mask_mapping, position_embeddings = self._prepare_masks_and_positions(
                inputs_embeds=inputs_embeds,
                attention_mask=attention_mask,
                position_ids=position_ids,
                cache=depth_cache,
            )

            layers = base_m.layers
            layer_types = self.config.layer_types
            hidden_states = inputs_embeds
            collected_hidden: Optional[List[torch.Tensor]] = [hidden_states] if out_hid_flag else None
            collected_attns: Optional[List[torch.Tensor]] = [] if out_attn_flag else None

            # 1. Prelude [0, core_start)
            for i in range(0, self.rec_config.core_start):
                if trace_hook is not None:
                    trace_hook(i, 0)
                cview = depth_cache.slot_view(i, 0) if depth_cache is not None else None
                res = self._run_decoder_layer_with_options(
                    layers[i],
                    hidden_states,
                    attention_mask=causal_mask_mapping[layer_types[i]],
                    position_ids=position_ids,
                    position_embeddings=position_embeddings,
                    cache_view=cview,
                    use_cache=use_cache_flag,
                    return_attn_weights=out_attn_flag,
                    **kwargs,
                )
                if out_attn_flag:
                    hidden_states, w_attn = res
                    if w_attn is not None:
                        collected_attns.append(w_attn)
                else:
                    hidden_states = res
                if collected_hidden is not None:
                    collected_hidden.append(hidden_states)

            # 2. Recurrent core [core_start, core_end)
            arm = self.rec_config.arm
            core_inputs_extra: List[torch.Tensor] = []

            if arm in ("local_ungated", "local_gated"):
                for offset, i in enumerate(range(self.rec_config.core_start, self.rec_config.core_end)):
                    for r in range(R_val):
                        if trace_hook is not None:
                            trace_hook(i, r)
                        use_ad = self.rec_config.use_lora_adapters and (
                            (r == 0 and self.rec_config.adapter_on_first_visit) or (r > 0)
                        )
                        adapter = self.core_adapters[offset] if (use_ad and self.core_adapters is not None) else None
                        if arm == "local_gated" and r > 0:
                            g_a = self.local_attn_gates[offset]
                            g_m = self.local_mlp_gates[offset]
                        else:
                            g_a = None
                            g_m = None
                        cview = depth_cache.slot_view(i, r) if depth_cache is not None else None
                        res = self._run_decoder_layer_with_options(
                            layers[i],
                            hidden_states,
                            attention_mask=causal_mask_mapping[layer_types[i]],
                            position_ids=position_ids,
                            position_embeddings=position_embeddings,
                            cache_view=cview,
                            use_cache=use_cache_flag,
                            attn_gate=g_a,
                            mlp_gate=g_m,
                            adapter=adapter,
                            return_attn_weights=out_attn_flag,
                            **kwargs,
                        )
                        if out_attn_flag:
                            hidden_states, w_attn = res
                            if w_attn is not None:
                                collected_attns.append(w_attn)
                        else:
                            hidden_states = res
                        if collected_hidden is not None:
                            collected_hidden.append(hidden_states)
            elif arm in ("infiloop_scalar", "infiloop_channel"):
                assert self.aggregator is not None
                orig_dtype = hidden_states.dtype
                # r = 0: native core pass
                z0 = self.core_block_forward(
                    hidden_states,
                    causal_mask_mapping,
                    position_ids,
                    position_embeddings,
                    use_adapters=self.rec_config.adapter_on_first_visit,
                    cache=depth_cache,
                    loop_idx=0,
                    use_cache=use_cache_flag,
                    trace_hook=trace_hook,
                    collected_hidden=collected_hidden,
                    collected_attns=collected_attns,
                    **kwargs,
                )
                if R_val == 1:
                    # Exact one-pass identity: no scoring/blending/casting
                    hidden_states = z0
                else:
                    agg_state: AggregatorState = self.aggregator.init_state(z0)
                    for r in range(1, R_val):
                        h_in = agg_state.h.to(dtype=orig_dtype)
                        if return_diagnostics:
                            core_inputs_extra.append(h_in)
                        z_r = self.core_block_forward(
                            h_in,
                            causal_mask_mapping,
                            position_ids,
                            position_embeddings,
                            use_adapters=self.rec_config.use_lora_adapters,
                            cache=depth_cache,
                            loop_idx=r,
                            use_cache=use_cache_flag,
                            trace_hook=trace_hook,
                            collected_hidden=collected_hidden,
                            collected_attns=collected_attns,
                            **kwargs,
                        )
                        agg_state = self.aggregator.update(agg_state, z_r)
                    hidden_states = agg_state.h.to(dtype=orig_dtype)
                    if return_diagnostics:
                        diagnostics["agg_last_gamma_mean"] = float(agg_state.last_gamma.mean().item())
                        diagnostics["agg_log_mass_max"] = float(self.aggregator.log_mass(agg_state).max().item())
            else:
                # native / plain_block
                for r in range(R_val):
                    if r > 0 and return_diagnostics:
                        core_inputs_extra.append(hidden_states)
                    use_ad = self.rec_config.use_lora_adapters and (
                        (r == 0 and self.rec_config.adapter_on_first_visit) or (r > 0)
                    )
                    hidden_states = self.core_block_forward(
                        hidden_states,
                        causal_mask_mapping,
                        position_ids,
                        position_embeddings,
                        use_adapters=use_ad,
                        cache=depth_cache,
                        loop_idx=r,
                        use_cache=use_cache_flag,
                        trace_hook=trace_hook,
                        collected_hidden=collected_hidden,
                        collected_attns=collected_attns,
                        **kwargs,
                    )

            # 3. Coda [core_end, num_hidden_layers)
            for i in range(self.rec_config.core_end, self.config.num_hidden_layers):
                if trace_hook is not None:
                    trace_hook(i, 0)
                cview = depth_cache.slot_view(i, 0) if depth_cache is not None else None
                res = self._run_decoder_layer_with_options(
                    layers[i],
                    hidden_states,
                    attention_mask=causal_mask_mapping[layer_types[i]],
                    position_ids=position_ids,
                    position_embeddings=position_embeddings,
                    cache_view=cview,
                    use_cache=use_cache_flag,
                    return_attn_weights=out_attn_flag,
                    **kwargs,
                )
                if out_attn_flag:
                    hidden_states, w_attn = res
                    if w_attn is not None:
                        collected_attns.append(w_attn)
                else:
                    hidden_states = res
                if collected_hidden is not None and i < self.config.num_hidden_layers - 1:
                    collected_hidden.append(hidden_states)

            hidden_states = base_m.norm(hidden_states)
            if collected_hidden is not None:
                collected_hidden.append(hidden_states)
            slice_indices = slice(-logits_to_keep, None) if isinstance(logits_to_keep, int) else logits_to_keep
            logits = self.base_model.lm_head(hidden_states[:, slice_indices, :])

            loss = None
            if labels is not None:
                loss = self.base_model.loss_function(
                    logits=logits, labels=labels, vocab_size=self.config.vocab_size, **kwargs
                )

            if depth_cache is not None:
                depth_cache.commit_transaction()
        except Exception:
            if depth_cache is not None:
                depth_cache.abort_transaction()
            raise

        out = CausalLMOutputWithPast(
            loss=loss,
            logits=logits,
            cache=depth_cache if use_cache_flag else None,
            hidden_states=tuple(collected_hidden) if collected_hidden is not None else None,
            attentions=tuple(collected_attns) if collected_attns is not None else None,
        )
        use_return_dict = self.config.use_return_dict if return_dict is None else bool(return_dict)
        if not use_return_dict:
            return out.to_tuple()
        if return_diagnostics:
            diagnostics["core_inputs_extra"] = core_inputs_extra
            out.f02_diagnostics = diagnostics  # type: ignore[attr-defined]
        return out

    @torch.no_grad()
    def generate(
        self,
        *args: Any,
        R: Optional[int] = None,
        **kwargs: Any,
    ):
        """
        Public generation entry point (§2 Identity Theorem):
          - For R=1 (and not adapter_on_first_visit), dispatches DIRECTLY to `self.base_model.generate(...)`
            preserving 100% byte-identical tokens, processed scores, padding positions, and RNG semantics!
          - For R>1, routes cleanly to `generate_f02(...)`.
        """
        R_val = self.validate_R(R)
        if R_val == 1 and not self.rec_config.adapter_on_first_visit:
            return self.base_model.generate(*args, **kwargs)
        return self.generate_f02(*args, R=R_val, **kwargs)

    @torch.no_grad()
    def generate_f02(
        self,
        input_ids: torch.LongTensor,
        attention_mask: Optional[torch.Tensor] = None,
        R: Optional[int] = None,
        max_new_tokens: int = 8,
        do_sample: bool = False,
        temperature: float = 0.7,
        top_p: float = 0.95,
        eos_token_id: Optional[int] = None,
        pad_token_id: Optional[int] = None,
        seed: Optional[int] = None,
        use_cache: bool = True,
        return_scores: bool = False,
    ) -> Dict[str, Any]:
        """
        Deterministic, auditable autoregressive generation supporting R=1 exact bypass
        and R>=1 depth-indexed KV caching with explicit per-call torch.Generator.
        """
        R_val = self.validate_R(R)
        if max_new_tokens < 0:
            raise ValueError("max_new_tokens must be >= 0")

        # Exact R=1 identity guarantee even if a caller invokes generate_f02 directly!
        if R_val == 1 and not self.rec_config.adapter_on_first_visit:
            if seed is not None:
                torch.manual_seed(int(seed))
            gkw: Dict[str, Any] = dict(
                attention_mask=attention_mask,
                max_new_tokens=max_new_tokens,
                do_sample=do_sample,
                num_beams=1,
                use_cache=use_cache,
                return_dict_in_generate=True,
                output_scores=return_scores,
            )
            if do_sample:
                gkw.update(temperature=temperature, top_p=top_p, top_k=0)
            if eos_token_id is not None:
                gkw["eos_token_id"] = eos_token_id
            if pad_token_id is not None:
                gkw["pad_token_id"] = pad_token_id
            nat = self.base_model.generate(input_ids, **gkw)
            # Build updated attention_mask aligned with nat.sequences
            B_nat, S_in = input_ids.shape
            S_out = nat.sequences.shape[1]
            in_mask = (
                torch.ones((B_nat, S_in), dtype=torch.long, device=input_ids.device)
                if attention_mask is None
                else attention_mask.long()
            )
            if S_out > S_in:
                gen_part = nat.sequences[:, S_in:]
                if pad_token_id is not None and eos_token_id is not None and pad_token_id != eos_token_id:
                    gen_mask = (gen_part != pad_token_id).long()
                else:
                    gen_mask = torch.ones_like(gen_part, dtype=torch.long)
                out_mask = torch.cat([in_mask, gen_mask], dim=-1)
            else:
                out_mask = in_mask
            res_nat: Dict[str, Any] = {"sequences": nat.sequences, "attention_mask": out_mask}
            if return_scores:
                res_nat["scores"] = list(nat.scores)
            return res_nat

        B, S = input_ids.shape
        device = input_ids.device
        if attention_mask is None:
            attention_mask = torch.ones((B, S), dtype=torch.long, device=device)

        # Compute left-padding-aware position_ids matching installed HF parent convention (fill masked pad with 0)
        position_ids = attention_mask.long().cumsum(-1) - 1
        position_ids.masked_fill_(attention_mask == 0, 0)

        gen_rng: Optional[torch.Generator] = None
        if do_sample:
            gen_rng = torch.Generator(device=device)
            if seed is not None:
                gen_rng.manual_seed(int(seed))

        seq = input_ids.clone()
        cur_mask = attention_mask.clone()
        finished = torch.zeros((B,), dtype=torch.bool, device=device)
        scores: List[torch.Tensor] = []

        active_cache: Optional[Any] = None
        cur_input = seq
        cur_pos = position_ids

        for _step in range(max_new_tokens):
            out = self.forward(
                input_ids=cur_input,
                attention_mask=cur_mask,
                position_ids=cur_pos,
                cache=active_cache if use_cache else None,
                use_cache=use_cache,
                R=R_val,
            )
            next_logits = out.logits[:, -1, :]  # [B, V]
            if return_scores:
                scores.append(next_logits.clone())

            if do_sample:
                scaled = next_logits.float() / float(temperature)
                sorted_logits, sorted_idx = torch.sort(scaled, descending=True, dim=-1)
                probs = torch.softmax(sorted_logits, dim=-1)
                cum_probs = torch.cumsum(probs, dim=-1)
                # Remove tokens with cumulative probability above top_p (always keep rank 0)
                remove_mask = cum_probs > float(top_p)
                remove_mask[..., 1:] = remove_mask[..., :-1].clone()
                remove_mask[..., 0] = False
                sorted_logits = sorted_logits.masked_fill(remove_mask, float("-inf"))
                filt_probs = torch.softmax(sorted_logits, dim=-1)
                sampled_pos = torch.multinomial(filt_probs, num_samples=1, generator=gen_rng)
                next_tok = sorted_idx.gather(-1, sampled_pos).squeeze(-1)
            else:
                next_tok = torch.argmax(next_logits, dim=-1)

            if pad_token_id is not None:
                next_tok = torch.where(finished, torch.full_like(next_tok, pad_token_id), next_tok)

            seq = torch.cat([seq, next_tok.unsqueeze(-1)], dim=-1)
            cur_mask = torch.cat([cur_mask, (~finished).long().unsqueeze(-1)], dim=-1)

            if eos_token_id is not None:
                finished = finished | (next_tok == eos_token_id)

            if use_cache:
                active_cache = out.past_key_values
                cur_input = next_tok.unsqueeze(-1)
                # Advance logical position by +1 for active sequences
                cur_pos = cur_pos[:, -1:] + 1
            else:
                cur_input = seq
                cur_pos = cur_mask.long().cumsum(-1) - 1
                cur_pos.masked_fill_(cur_mask == 0, 0)

            if bool(finished.all()):
                break

        res: Dict[str, Any] = {"sequences": seq, "attention_mask": cur_mask}
        if return_scores:
            res["scores"] = scores
        return res


def _sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _config_behavior_fingerprint(cfg, gen_cfg=None) -> str:
    cfg_dict = cfg.to_dict()
    behav = {
        k: cfg_dict.get(k)
        for k in (
            "architectures",
            "num_hidden_layers",
            "hidden_size",
            "intermediate_size",
            "num_attention_heads",
            "num_key_value_heads",
            "vocab_size",
            "tie_word_embeddings",
            "rms_norm_eps",
            "rope_theta",
            "rope_scaling",
            "rope_parameters",
            "hidden_act",
            "attention_dropout",
            "use_sliding_window",
            "sliding_window",
            "max_window_layers",
            "max_position_embeddings",
            "bos_token_id",
            "eos_token_id",
            "layer_types",
        )
    }
    if gen_cfg is not None:
        behav["generation_config"] = gen_cfg.to_dict()
    return hashlib.sha256(json.dumps(behav, sort_keys=True, default=str).encode("utf-8")).hexdigest()


def _parent_fingerprint(base_model: Qwen2ForCausalLM) -> str:
    """Deterministic fingerprint over ALL behavior-relevant config + generation_config + base parameter AND buffer bytes/dtypes."""
    h = hashlib.sha256()
    h.update(_config_behavior_fingerprint(base_model.config, getattr(base_model, "generation_config", None)).encode("utf-8"))
    for name, p in sorted(base_model.named_parameters()):
        h.update(f"P:{name}:{tuple(p.shape)}:{p.dtype}\n".encode("utf-8"))
        t_cpu = p.detach().cpu().contiguous()
        h.update(t_cpu.view(torch.uint8).numpy().tobytes())
    for name, b in sorted(base_model.named_buffers()):
        h.update(f"B:{name}:{tuple(b.shape)}:{b.dtype}\n".encode("utf-8"))
        b_cpu = b.detach().cpu().contiguous()
        h.update(b_cpu.view(torch.uint8).numpy().tobytes())
    return h.hexdigest()


def save_f02_checkpoint(
    wrapper: F02RecurrentQwen2ForCausalLM,
    out_dir: str,
    parent_sha256: Optional[str] = None,
    tokenizer_sha256: Optional[str] = None,
    generation_config_sha256: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Save F02 wrapper state (non-base parameters only) plus strict actual parent fingerprint,
    behavior config digest, dtypes, and optional tokenizer/generation config digests.
    """
    os.makedirs(out_dir, exist_ok=True)
    actual_parent_fp = _parent_fingerprint(wrapper.base_model)
    if parent_sha256 is not None and parent_sha256 != actual_parent_fp:
        raise ValueError(f"Supplied parent_sha256 {parent_sha256} != actual parent fingerprint {actual_parent_fp}")
    wrapper_sd = {
        k: v.detach().cpu().clone()
        for k, v in wrapper.state_dict().items()
        if not k.startswith("base_model.")
    }
    state_path = os.path.join(out_dir, "f02_wrapper_state.pt")
    torch.save(wrapper_sd, state_path)
    with open(state_path, "rb") as f:
        state_sha = _sha256_bytes(f.read())

    meta = {
        "schema_version": "f02-wrapper-ckpt-v0.1",
        "rec_config": asdict(wrapper.rec_config),
        "parent_fingerprint_sha256": actual_parent_fp,
        "parent_config_behavior_sha256": _config_behavior_fingerprint(wrapper.config, getattr(wrapper.base_model, "generation_config", None)),
        "parent_dtype": str(next(wrapper.base_model.parameters()).dtype),
        "tokenizer_sha256": tokenizer_sha256,
        "generation_config_sha256": generation_config_sha256,
        "parameter_counts": wrapper.unique_parameter_counts(),
        "wrapper_state_keys": sorted(wrapper_sd.keys()),
        "wrapper_state_dtypes": {k: str(v.dtype) for k, v in sorted(wrapper_sd.items())},
        "wrapper_state_sha256": state_sha,
    }
    meta_path = os.path.join(out_dir, "f02_wrapper_meta.json")
    with open(meta_path, "w") as f:
        json.dump(meta, f, indent=2)
    return meta


def load_f02_checkpoint(
    base_model: Qwen2ForCausalLM,
    ckpt_dir: str,
    expected_parent_sha256: Optional[str] = None,
    expected_tokenizer_sha256: Optional[str] = None,
    expected_generation_config_sha256: Optional[str] = None,
) -> F02RecurrentQwen2ForCausalLM:
    """Strict fail-closed loader verifying actual parent weights+buffers+config+generation_config, exact dtypes, keys, shapes, and tie."""
    meta_path = os.path.join(ckpt_dir, "f02_wrapper_meta.json")
    state_path = os.path.join(ckpt_dir, "f02_wrapper_state.pt")
    if not (os.path.exists(meta_path) and os.path.exists(state_path)):
        raise FileNotFoundError(f"Missing F02 checkpoint files in {ckpt_dir}")

    meta = json.load(open(meta_path))
    if meta.get("schema_version") != "f02-wrapper-ckpt-v0.1":
        raise ValueError(f"Unsupported checkpoint schema: {meta.get('schema_version')}")

    with open(state_path, "rb") as f:
        actual_state_sha = _sha256_bytes(f.read())
    if actual_state_sha != meta["wrapper_state_sha256"]:
        raise ValueError(
            f"Corrupted F02 wrapper state: SHA mismatch {actual_state_sha} != {meta['wrapper_state_sha256']}"
        )

    # ALWAYS verify actual base_model fingerprint + behavior config + generation_config + dtype (never bypassed!)
    actual_parent_fp = _parent_fingerprint(base_model)
    if actual_parent_fp != meta["parent_fingerprint_sha256"]:
        raise ValueError(
            f"Parent model mismatch: actual fingerprint {actual_parent_fp} != "
            f"checkpoint parent {meta['parent_fingerprint_sha256']}"
        )
    if expected_parent_sha256 is not None and expected_parent_sha256 != actual_parent_fp:
        raise ValueError(
            f"Expected parent SHA {expected_parent_sha256} != actual base_model fingerprint {actual_parent_fp}"
        )
    actual_cfg_fp = _config_behavior_fingerprint(base_model.config, getattr(base_model, "generation_config", None))
    if meta.get("parent_config_behavior_sha256") and actual_cfg_fp != meta["parent_config_behavior_sha256"]:
        raise ValueError(f"Parent config behavior drift: {actual_cfg_fp} != {meta['parent_config_behavior_sha256']}")
    if expected_tokenizer_sha256 is not None and meta.get("tokenizer_sha256") != expected_tokenizer_sha256:
        raise ValueError(
            f"Tokenizer SHA mismatch: expected {expected_tokenizer_sha256} != checkpoint {meta.get('tokenizer_sha256')}"
        )
    if expected_generation_config_sha256 is not None and meta.get("generation_config_sha256") != expected_generation_config_sha256:
        raise ValueError(
            f"Generation config SHA mismatch: expected {expected_generation_config_sha256} != checkpoint {meta.get('generation_config_sha256')}"
        )
    actual_parent_dtype = str(next(base_model.parameters()).dtype)
    if actual_parent_dtype != meta.get("parent_dtype"):
        raise ValueError(f"Parent dtype mismatch: {actual_parent_dtype} != {meta.get('parent_dtype')}")

    rc_dict = dict(meta["rec_config"])
    rc_dict["enabled_depths"] = tuple(rc_dict["enabled_depths"])
    rec_cfg = F02RecurrentConfig(**rc_dict)
    wrapper = F02RecurrentQwen2ForCausalLM(base_model, rec_cfg)

    wrapper_sd = torch.load(state_path, map_location="cpu", weights_only=True)
    expected_keys = sorted(k for k in wrapper.state_dict().keys() if not k.startswith("base_model."))
    if sorted(wrapper_sd.keys()) != expected_keys:
        raise ValueError(f"Wrapper state key mismatch: got {sorted(wrapper_sd.keys())}, expected {expected_keys}")

    own_state = wrapper.state_dict()
    expected_dtypes = meta.get("wrapper_state_dtypes", {})
    for k, v in wrapper_sd.items():
        if own_state[k].shape != v.shape:
            raise ValueError(f"Shape mismatch for {k}: {v.shape} != {own_state[k].shape}")
        if str(v.dtype) != str(own_state[k].dtype) or (k in expected_dtypes and str(v.dtype) != expected_dtypes[k]):
            raise ValueError(f"Dtype mismatch for {k}: loaded={v.dtype}, expected={own_state[k].dtype}")
        if not torch.isfinite(v).all():
            raise FloatingPointError(f"Non-finite loaded tensor {k}")
        own_state[k].copy_(v.to(device=own_state[k].device))

    counts = wrapper.unique_parameter_counts()
    if counts != meta["parameter_counts"]:
        raise ValueError(f"Reloaded parameter count/tie mismatch: {counts} != {meta['parameter_counts']}")
    return wrapper
