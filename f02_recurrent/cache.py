"""
Depth-Indexed KV Cache for F02-REC (§2 of f02_architecture_and_eval_spec_v01.md).

Guarantees:
  - Distinct KV slot `cache[(layer_idx, loop_idx)] = (K, V)` per physical layer & loop round.
  - Zero mutation of physical `layer_idx` on shared Qwen2Attention modules.
  - Snapshotted token cursor `S_0` per forward chunk; advances once after all slots succeed.
  - Atomic rollback on partial failure (no corrupted half-updated cache).
  - Schedule immutability enforcement: rejects mid-prefix schedule / R / arm mismatches.
  - Full batch reorder / select / repeat_interleave / crop / reset across all slots together.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Sequence, Tuple

import torch
from transformers.cache_utils import Cache


@dataclass(frozen=True)
class DepthSchedule:
    arm: str
    num_hidden_layers: int
    core_start: int
    core_end: int  # exclusive
    R: int
    model_fingerprint: str = ""
    dtype: str = ""

    def __post_init__(self):
        if not isinstance(self.R, int) or isinstance(self.R, bool) or self.R < 1:
            raise ValueError(f"R must be a positive integer >= 1, got {self.R!r}")
        if not (0 <= self.core_start < self.core_end <= self.num_hidden_layers):
            raise ValueError(
                f"Invalid core slice [{self.core_start}, {self.core_end}) for {self.num_hidden_layers} layers"
            )

    @property
    def core_size(self) -> int:
        return self.core_end - self.core_start

    @property
    def total_slots(self) -> int:
        return (self.num_hidden_layers - self.core_size) + self.core_size * self.R

    def execution_trace(self) -> List[Tuple[int, int]]:
        """Ordered list of (physical_layer_idx, loop_idx) for one forward pass."""
        trace: List[Tuple[int, int]] = []
        # Prelude
        for i in range(0, self.core_start):
            trace.append((i, 0))
        # Core
        if self.arm in ("local_ungated", "local_gated"):
            for i in range(self.core_start, self.core_end):
                for r in range(self.R):
                    trace.append((i, r))
        else:
            # native, plain_block, infiloop_scalar, infiloop_channel, stars_only
            for r in range(self.R):
                for i in range(self.core_start, self.core_end):
                    trace.append((i, r))
        # Coda
        for i in range(self.core_end, self.num_hidden_layers):
            trace.append((i, 0))
        return trace

    def slot_ordinal(self, layer_idx: int, loop_idx: int) -> int:
        if layer_idx < self.core_start:
            if loop_idx != 0:
                raise ValueError(f"Prelude layer {layer_idx} only supports loop_idx=0, got {loop_idx}")
            return layer_idx
        if layer_idx < self.core_end:
            if not (0 <= loop_idx < self.R):
                raise ValueError(f"Core layer {layer_idx} loop_idx={loop_idx} out of range [0, {self.R})")
            if self.arm in ("local_ungated", "local_gated"):
                return self.core_start + (layer_idx - self.core_start) * self.R + loop_idx
            return self.core_start + loop_idx * self.core_size + (layer_idx - self.core_start)
        if loop_idx != 0:
            raise ValueError(f"Coda layer {layer_idx} only supports loop_idx=0, got {loop_idx}")
        return self.core_start + self.core_size * self.R + (layer_idx - self.core_end)


class _SlotCacheView:
    """Lightweight per-call view routing `Qwen2Attention.forward`'s `cache.update(...)` to exact `(layer_idx, loop_idx)`."""

    def __init__(self, parent: "DepthIndexedKVCache", layer_idx: int, loop_idx: int):
        self._parent = parent
        self._layer_idx = layer_idx
        self._loop_idx = loop_idx

    def update(
        self,
        key_states: torch.Tensor,
        value_states: torch.Tensor,
        layer_idx: int,
        *args: Any,
        **kwargs: Any,
    ) -> Tuple[torch.Tensor, torch.Tensor]:
        if layer_idx != self._layer_idx:
            raise RuntimeError(
                f"SlotCacheView physical layer mismatch: expected {self._layer_idx}, got {layer_idx}"
            )
        return self._parent.stage_update_slot(self._layer_idx, self._loop_idx, key_states, value_states)

    def get_seq_length(self, layer_idx: int = 0) -> int:
        return self._parent.get_seq_length(layer_idx)

    def get_mask_sizes(self, cache_position: torch.Tensor, layer_idx: int = 0) -> Tuple[int, int]:
        return self._parent.get_mask_sizes(cache_position, layer_idx)


class DepthIndexedKVCache(Cache):
    """
    Transformers 5.27-compatible Cache storing independent `(K, V)` tensors per `(layer_idx, loop_idx)`.
    Uses staged updates within a forward transaction so partial failures never corrupt committed KVs.
    """

    def __init__(self, schedule: DepthSchedule, metadata: Optional[Dict[str, Any]] = None):
        # Do not call super().__init__ with layers list since we manage explicit (i, r) slots
        self.schedule = schedule
        self.metadata: Dict[str, Any] = self._deepcopy_metadata(metadata or {})
        self.ordered_keys: List[Tuple[int, int]] = schedule.execution_trace()
        self._slots: Dict[Tuple[int, int], Tuple[torch.Tensor, torch.Tensor]] = {}
        self._seq_len: int = 0
        # Transactional staging for active forward pass
        self._in_tx: bool = False
        self._tx_snapshot_len: int = 0
        self._tx_q_len: int = 0
        self._tx_staged: Dict[Tuple[int, int], Tuple[torch.Tensor, torch.Tensor]] = {}
        # Compatibility attributes expected by transformers helpers
        self.layers = []

    @staticmethod
    def _deepcopy_metadata(meta: Dict[str, Any]) -> Dict[str, Any]:
        import copy
        out: Dict[str, Any] = {}
        for k, v in meta.items():
            out[k] = v.clone() if isinstance(v, torch.Tensor) else copy.deepcopy(v)
        return out

    def assert_schedule_matches(self, schedule: DepthSchedule) -> None:
        if schedule != self.schedule:
            raise ValueError(
                f"DepthIndexedKVCache schedule mismatch: cache pinned to {self.schedule}, "
                f"but forward requested {schedule}. Rejecting mid-prefix schedule change."
            )

    def begin_transaction(self, q_len: int) -> int:
        if self._in_tx:
            raise RuntimeError("Nested DepthIndexedKVCache transaction is not allowed")
        self._in_tx = True
        self._tx_snapshot_len = self._seq_len
        self._tx_q_len = int(q_len)
        self._tx_staged = {}
        return self._tx_snapshot_len

    def commit_transaction(self) -> None:
        if not self._in_tx:
            raise RuntimeError("Cannot commit without active transaction")
        if len(self._tx_staged) != len(self.ordered_keys):
            missing = set(self.ordered_keys) - set(self._tx_staged.keys())
            self.abort_transaction()
            raise RuntimeError(f"Incomplete slot updates before commit; missing {len(missing)} slots: {sorted(missing)[:4]}")
        self._slots = self._tx_staged
        self._seq_len = self._tx_snapshot_len + self._tx_q_len
        self._tx_staged = {}
        self._in_tx = False

    def abort_transaction(self) -> None:
        self._tx_staged = {}
        self._in_tx = False

    def slot_view(self, layer_idx: int, loop_idx: int) -> _SlotCacheView:
        key = (layer_idx, loop_idx)
        if key not in self.ordered_keys:
            raise KeyError(f"Slot {key} is not part of schedule {self.schedule}")
        return _SlotCacheView(self, layer_idx, loop_idx)

    def stage_update_slot(
        self,
        layer_idx: int,
        loop_idx: int,
        key_states: torch.Tensor,
        value_states: torch.Tensor,
    ) -> Tuple[torch.Tensor, torch.Tensor]:
        if not self._in_tx:
            raise RuntimeError("stage_update_slot called outside active forward transaction")
        slot = (layer_idx, loop_idx)
        if slot not in self.ordered_keys:
            raise KeyError(f"Slot {slot} is not part of schedule {self.schedule}")
        if slot in self._tx_staged:
            raise RuntimeError(f"Duplicate write to slot {slot} within single forward pass")
        if key_states.shape[-2] != self._tx_q_len or value_states.shape[-2] != self._tx_q_len:
            raise ValueError(
                f"Slot {slot} append width mismatch: K={key_states.shape[-2]}, V={value_states.shape[-2]} "
                f"!= declared tx_q_len={self._tx_q_len}"
            )
        if key_states.dtype != value_states.dtype:
            raise ValueError(
                f"Slot {slot} K/V dtype mismatch: K={key_states.dtype} != V={value_states.dtype}"
            )
        if self.schedule.dtype and str(key_states.dtype) != self.schedule.dtype:
            raise ValueError(
                f"Slot {slot} dtype mismatch: K={key_states.dtype}, V={value_states.dtype} != pinned schedule dtype {self.schedule.dtype}"
            )
        if self._slots:
            existing_k, _ = next(iter(self._slots.values()))
            if key_states.dtype != existing_k.dtype:
                raise ValueError(
                    f"Slot {slot} dtype mismatch: {key_states.dtype} != existing cache dtype {existing_k.dtype}"
                )
        elif self._tx_staged:
            staged_k, _ = next(iter(self._tx_staged.values()))
            if key_states.dtype != staged_k.dtype:
                raise ValueError(
                    f"Slot {slot} dtype mismatch: {key_states.dtype} != staged transaction dtype {staged_k.dtype}"
                )
        if slot in self._slots:
            old_k, old_v = self._slots[slot]
            if old_k.shape[-2] != self._tx_snapshot_len:
                raise RuntimeError(
                    f"Slot {slot} length {old_k.shape[-2]} != snapshotted cursor {self._tx_snapshot_len}"
                )
            new_k = torch.cat([old_k, key_states], dim=-2)
            new_v = torch.cat([old_v, value_states], dim=-2)
        else:
            if self._tx_snapshot_len != 0:
                raise RuntimeError(f"Empty slot {slot} at non-zero cursor {self._tx_snapshot_len}")
            # Clone to guarantee independent backing storage per slot
            new_k = key_states.clone()
            new_v = value_states.clone()
        self._tx_staged[slot] = (new_k, new_v)
        return new_k, new_v

    def get_slot(self, layer_idx: int, loop_idx: int) -> Tuple[torch.Tensor, torch.Tensor]:
        return self._slots[(layer_idx, loop_idx)]

    def __len__(self) -> int:
        return len(self._slots)

    def __contains__(self, key: Tuple[int, int]) -> bool:
        return key in self._slots

    def __getitem__(self, key: Tuple[int, int]) -> Tuple[torch.Tensor, torch.Tensor]:
        return self._slots[key]

    def get_seq_length(self, layer_idx: int = 0) -> int:
        return self._tx_snapshot_len if self._in_tx else self._seq_len

    def get_mask_sizes(self, cache_position: Any, layer_idx: int = 0) -> Tuple[int, int]:
        """Required by transformers 5.27 create_causal_mask: returns (kv_length, kv_offset)."""
        q_len = int(cache_position) if isinstance(cache_position, int) else int(cache_position.shape[0])
        past_len = self.get_seq_length(layer_idx)
        return past_len + q_len, 0

    def get_max_length(self) -> Optional[int]:
        return None

    @property
    def is_initialized(self) -> bool:
        return len(self._slots) > 0

    @property
    def is_sliding(self) -> List[bool]:
        return [False] * len(self.ordered_keys)

    def has_previous_state(self) -> bool:
        return self._seq_len > 0

    def clone(self) -> "DepthIndexedKVCache":
        c = DepthIndexedKVCache(self.schedule, metadata=dict(self.metadata))
        c._seq_len = self._seq_len
        c._slots = {k: (kv[0].clone(), kv[1].clone()) for k, kv in self._slots.items()}
        return c

    def reset(self) -> None:
        self._slots = {}
        self._seq_len = 0
        self._tx_staged = {}
        self._in_tx = False
        for k in ("attention_mask", "position_ids", "sequence_ids"):
            self.metadata.pop(k, None)

    def reorder_cache(self, beam_idx: torch.LongTensor) -> None:
        for slot, (k, v) in list(self._slots.items()):
            idx = beam_idx.to(k.device)
            self._slots[slot] = (k.index_select(0, idx).contiguous(), v.index_select(0, idx).contiguous())
        for k in ("attention_mask", "position_ids", "sequence_ids"):
            if k in self.metadata:
                val = self.metadata[k]
                if isinstance(val, torch.Tensor):
                    self.metadata[k] = val.index_select(0, beam_idx.to(val.device)).contiguous()
                elif isinstance(val, list):
                    idxs = [int(i) for i in beam_idx.tolist()]
                    self.metadata[k] = [val[i] for i in idxs]
                elif isinstance(val, tuple):
                    idxs = [int(i) for i in beam_idx.tolist()]
                    self.metadata[k] = tuple(val[i] for i in idxs)

    def batch_select_indices(self, indices: torch.Tensor) -> None:
        self.reorder_cache(indices.long())

    def batch_repeat_interleave(self, repeats: int) -> None:
        for slot, (k, v) in list(self._slots.items()):
            self._slots[slot] = (
                k.repeat_interleave(repeats, dim=0).contiguous(),
                v.repeat_interleave(repeats, dim=0).contiguous(),
            )
        for k in ("attention_mask", "position_ids", "sequence_ids"):
            if k in self.metadata:
                val = self.metadata[k]
                if isinstance(val, torch.Tensor):
                    self.metadata[k] = val.repeat_interleave(repeats, dim=0).contiguous()
                elif isinstance(val, list):
                    self.metadata[k] = [s for s in val for _ in range(repeats)]
                elif isinstance(val, tuple):
                    self.metadata[k] = tuple(s for s in val for _ in range(repeats))

    def crop(self, max_length: int) -> None:
        if max_length < 0:
            max_length = max(0, self._seq_len + max_length)
        if self._seq_len <= max_length:
            return
        for slot, (k, v) in list(self._slots.items()):
            self._slots[slot] = (k[..., :max_length, :].contiguous(), v[..., :max_length, :].contiguous())
        for k in ("attention_mask", "position_ids"):
            if k in self.metadata and isinstance(self.metadata[k], torch.Tensor) and self.metadata[k].shape[-1] > max_length:
                self.metadata[k] = self.metadata[k][..., :max_length].contiguous()
        self._seq_len = max_length

    def payload_bytes(self) -> int:
        total = 0
        for k, v in self._slots.values():
            total += k.numel() * k.element_size() + v.numel() * v.element_size()
        return total

    def verify_no_storage_aliasing(self) -> None:
        """Fail if any two cached tensors overlap in underlying memory."""
        ranges: List[Tuple[int, int, str]] = []
        for slot, (k, v) in self._slots.items():
            for name, t in ((f"{slot}.K", k), (f"{slot}.V", v)):
                if t.numel() == 0:
                    continue
                base = t.data_ptr()
                # Conservative span covering full strided footprint
                span = t.storage_offset() * t.element_size()
                _ = span
                size_bytes = t.numel() * t.element_size()
                lo = base
                hi = base + size_bytes
                for o_lo, o_hi, o_name in ranges:
                    if not (hi <= o_lo or lo >= o_hi):
                        raise AssertionError(f"KV storage aliasing detected between {name} and {o_name}")
                ranges.append((lo, hi, name))
