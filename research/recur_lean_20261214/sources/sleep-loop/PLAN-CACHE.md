# How much can we save by updating fewer tokens during sleep?

We designed this exploratory extension after seeing some scores for the original models and before evaluating any of the cache variants. It changes only the memory that the second window will use. Trained parameters remain fixed. The study reuses the final examples from the other comparisons.

## Design

Test `sleep`, `sleep4` and `sleep_moe` with all four seeds. For retrieval, use eight associations and a length test with twelve associations. For text, use the same final blocks. Keep the original training durations. For each sequence, compare logits and scores with the full floating-point model. Fix the budgets before inspecting the answers.

The first sleep pass processes the entire window. Starting with the second pass, selective variants score each token by dividing the norm of the previous state change by the norm of the starting state, with a denominator floor of 0.000001. Keep at most half the window and sort the retained indices by position. Inactive tokens keep their caches, accumulated proposals and representations.

In the basic selective variant, active queries attend to all keys. The partial attention variant also selects half the columns in each head, ranked by total attention probability in the preceding pass. It keeps the previous contribution of omitted columns and redistributes only the probability mass previously assigned to the updated columns. This prototype operates on a window the model has already read. It never selects tokens using a future window.

## Seven conditions

| Name | Cache read by the query window | Computation during sleep |
| --- | --- | --- |
| `oracle` | Final FP32 cache | Original implementation |
| `dense` | Final FP32 cache | Separate reference implementation with identical operations |
| `final4` | Final cache only, at 4 bits | Full |
| `residual4` | Base and residuals at 4 bits | Full |
| `sparse` | Final FP32 cache | Half the tokens active |
| `columns` | Final FP32 cache | Half the tokens active and half the attention columns updated |
| `combined` | Base and active residuals at 4 bits | Half the tokens active and half the attention columns updated |

Quantize symmetrically for each token, tensor and head. Pack two values per byte in the range −7 to 7, using one FP16 scale per block and a fixed integer offset of 8 for storage. In the residual variants, quantize the difference from the previous reconstruction. Use that reconstruction when mixing the cache. Count one int16 index per active position per example when selecting tokens. Decode the packed values before use and verify the round trip.

## Measurements

* Record loss in nats per target, accuracy, the fraction of queries whose prediction changes and the maximum absolute logit difference. For retrieval, report the first eight or twelve targets separately and the fraction of completely solved blocks. For text, report the second window. Treat seeds as the independent training replicates.
* Measure the actual tensor bytes that would be retained to reconstruct the cache. Break out values, scales and indices. Record additional working tensors required by approximate attention separately. Peak memory, weights and allocator overhead are different quantities. This model can keep only its final cache, so a chain of differences may cost more than directly compressing the final state.
* Time the entire computation on one CPU thread, including selection, quantization and reconstruction. Differences from the reference include Python prototype overhead. We cannot run FlashLoop's CUDA implementation here. Before scoring, use synthetic inputs to verify dense equivalence, causality and actual 4-bit packing.

The [FlashLoop paper](https://arxiv.org/abs/2609.29812) motivates the comparison. We adapt its ideas to a completed window and a shared projected cache. The architecture and hardware optimizations differ.

## Protocol history

This English translation preserves the design in the [original protocol](https://github.com/mateo627/ai-research-pretraining-datasets/blob/03741a8c36ba41e89571c56608fb7fcec5444df0/research/recur_lean_20261214/sources/sleep-loop/PLAN-CACHE.md). The SHA-256 of that version is `8e5a89c1efbee1698efb1af5f2c0d1226c8c0d0d1b4638fecc126ba37025d4ac`.
