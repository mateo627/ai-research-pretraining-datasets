"""F02-REC: Recurrent Computation Architecture & Hardened Evaluation Package."""

from .aggregator import InfiLoopLogAggregator
from .architecture import (
    F02RecurrentConfig,
    F02RecurrentQwen2ForCausalLM,
    RepeatLoRAAdapter,
    load_f02_checkpoint,
    save_f02_checkpoint,
)
from .cache import DepthIndexedKVCache, DepthSchedule
from .stars import stars_jacobian_penalty

__all__ = [
    "DepthIndexedKVCache",
    "DepthSchedule",
    "F02RecurrentConfig",
    "F02RecurrentQwen2ForCausalLM",
    "InfiLoopLogAggregator",
    "RepeatLoRAAdapter",
    "load_f02_checkpoint",
    "save_f02_checkpoint",
    "stars_jacobian_penalty",
]
