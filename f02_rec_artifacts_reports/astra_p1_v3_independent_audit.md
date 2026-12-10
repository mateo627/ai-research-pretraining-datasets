# F02-REC Part A · Independent P1 CPU re-audit, v3

Audited on 2026-12-09 UTC at commit `9b307b56fa74ae6e06e60bedc32a47282068b497`.

| Gate | Verdict | Decisive observation |
|---|---|---|
| P1 CPU Level A · 4-layer synthetic Qwen2 | **FAIL** | Batch repeat left two tensor-valued sequence IDs for four KV rows. A directly constructed cache also committed all 6 slots with FP32 keys and FP64 values. |
| P1 CPU Level B · materialized 28-layer synthetic Qwen2 | **FAIL** | The same sequence-ID error occurred in FP32 and BF16. The 28-layer direct-transaction reproducer committed all 32 mixed-dtype slots and advanced the cursor to 2. |

The patched paths pass with wrapper-created, dtype-pinned caches and list-valued sequence IDs. Two public cache inputs still violate the requested invariants. The gate decision includes both because the cache accepts a tensor of per-row IDs and its exported schedule constructor permits omission of the dtype. Each input produced a successful operation with inconsistent state. [Cache contract](/mnt/rsi-lab/work/f02_rec_artifacts/f02_architecture_and_eval_spec_v01.md:51) · [Public cache exports](/mnt/rsi-lab/work/f02-rec-worktree/f02_recurrent/__init__.py:9) · [Prior audit](/mnt/rsi-lab/work/f02_rec_artifacts/astra_p1_v2_independent_audit.md)

## Cache failures

**1. Batch repeat loses the correspondence between rows and tensor sequence IDs.** I created a cache with `wrapper.new_cache(2, metadata=...)`, supplied distinct per-row masks, logical positions and `sequence_ids=torch.tensor([101,202], dtype=torch.int64)`, and populated it with a real four-token forward. After `batch_repeat_interleave(2)`, every K, V, mask and position row equaled its source row in order `[0,0,1,1]`. The cache still carried IDs `[101,202]`. It needed `[101,101,202,202]`. After `crop(3)`, all KV tensors, masks and positions contained exactly the first three columns, while the cache still had only two IDs for its four rows. The repeat method handles sequence IDs only when they are Python lists. This failure occurred on all four materialized fixtures. [Batch repeat implementation](/mnt/rsi-lab/work/f02-rec-worktree/f02_recurrent/cache.py:285) · [Metadata constructor](/mnt/rsi-lab/work/f02-rec-worktree/f02_recurrent/cache.py:115) · [Independent test](/tmp/astra-p1-v3.loVWYWKF/edges.py)

With list IDs `["alpha","beta"]`, repeat and crop both passed. The IDs became `["alpha","alpha","beta","beta"]` and remained valid through the sequence-length crop. The final KV shapes were `[4,2,3,16]` in every tiny slot and `[4,2,3,128]` in every 28-layer slot. The submitted suite exercises the list representation. [Submitted metadata fixture](/mnt/rsi-lab/work/f02-rec-worktree/f02_recurrent/tests/test_p1_parity.py:920)

**2. A direct transaction can commit FP32 keys with FP64 values.** The public `DepthSchedule` constructor defaults `dtype` to an empty string. In this case the transaction skips both dtype checks. In a two-token transaction, all 6 tiny slots or all 32 real-shape slots successfully committed mixed pairs. The committed cursor advanced to 2. This lower-level reproducer uses real KV dimensions and explicitly chosen key/value dtypes. It is independent of model arithmetic. [Schedule defaults](/mnt/rsi-lab/work/f02-rec-worktree/f02_recurrent/cache.py:29) · [Dtype validation](/mnt/rsi-lab/work/f02-rec-worktree/f02_recurrent/cache.py:200) · [Independent reproducer](/tmp/astra-p1-v3.loVWYWKF/direct.py)

```python
# Use (L, lo, hi, head_dim) = (4, 1, 3, 16) or (28, 12, 16, 128).
from f02_recurrent import DepthIndexedKVCache, DepthSchedule
import torch

schedule = DepthSchedule("infiloop_scalar", L, lo, hi, R=2)
cache = DepthIndexedKVCache(schedule)
cache.begin_transaction(2)
shape = (2, 2, 2, head_dim)
for slot in cache.ordered_keys:
    cache.stage_update_slot(*slot, torch.zeros(shape, dtype=torch.float32),
                            torch.zeros(shape, dtype=torch.float64))
cache.commit_transaction()
```

With a schedule obtained from `wrapper.make_schedule(2)`, the mixed pair correctly raised `ValueError`. I also used a key matching the fixture dtype with an FP64 value to isolate the value check on BF16. After staging a valid slot before the failing pair, explicit abort left zero committed slots, zero staged slots and cursor zero. A valid retry then committed the entire transaction. The submitted test uses a wrapper-created, dtype-pinned cache. [Submitted dtype fixture](/mnt/rsi-lab/work/f02-rec-worktree/f02_recurrent/tests/test_p1_parity.py:909) · [Transaction controls](/tmp/astra-p1-v3.loVWYWKF/edges.py)

## Requested parity and strict-load checks

| Observation | 4-layer FP32 | 4-layer BF16 | 28-layer FP32 | 28-layer BF16 |
|---|---|---|---|---|
| Public and direct R=1 generation against native, both modes and seeds | Exact | Exact | Exact | Exact |
| Forced-generic tuples, without / with labels | 1 / 2, exact | 1 / 2, exact | 1 / 2, exact | 1 / 2, exact |
| Eager hidden states / attentions, every tensor | 5 / 4, exact | 5 / 4, exact | 29 / 28, exact | 29 / 28, exact |
| `logits_to_keep=1` | Exact | Exact | Exact | Exact |
| R=4 extra core inputs retained, diagnostics off / on | 0 / 3 | 0 / 3 | 0 / 3 | 0 / 3 |
| R=2 sibling wrapper on donor cache | Rejected | Rejected | Rejected | Rejected |
| Strict reload, three isolated drifts | 3 rejected | 3 rejected | 3 rejected | 3 rejected |

**Generation.** Each fixture used the same frozen parent for native `base.generate`, public `wrapper.generate(R=1)` and direct `generate_f02(R=1)`. The wrapper had nonzero recurrent-only adapters and scalar aggregator weights. The two-row batch had valid lengths 3 and 8. The shorter prompt was `[7,11,13]`, left-padded to eight. The longer prompt was `[7,11,13,17,19,23,29,31]`. Pad/EOS were 0/1 on tiny and 151643/151643 on the real config. Each run used eight new tokens, cache enabled, one beam, and either greedy decoding or sampling at temperature 0.7, top-p 0.95 and top-k 0. Both modes ran at seeds 17 and 2026. The direct helper sets top-k to 0 internally. [Generation driver](/tmp/astra-p1-v3.loVWYWKF/generation.py) · [Direct helper](/mnt/rsi-lab/work/f02-rec-worktree/f02_recurrent/architecture.py:785)

Each of the 16 fixture/mode/seed cases compared both wrapper paths with native, then repeated in a fresh Python process. All 64 sequence comparisons and 512 per-step score comparisons matched in shape, dtype and bytes. Scores were FP32 across the full vocabulary, including the negative infinities introduced by sampling. The final CPU RNG state also matched on every path. The table gives the first sampled continuation token in the shorter row and the digest of the complete per-fixture record, including every native score tensor’s SHA-256. [Generation fixture and byte comparison](/tmp/astra-p1-v3.loVWYWKF/fixtures.py)

| Fixture | First sampled token, seed 17 / 2026 | SHA-256 of generation record, identical across repetitions |
|---|---|---|
| 4-fp32 | 230 / 224 | `0363dd6988c1e4af03f8ccf6add3d245eee1caf6f60f215730030c38403c28dc` |
| 4-bf16 | 230 / 224 | `ab4cdaa73af4145963e3fcb969388053007f360a288ceffbab0a2475554d9f7c` |
| 28-fp32 | 68842 / 77851 | `c7d49b590e7d902d95cff6ed3bc4f1212d75f5ab22425acb7a5fbce770c13442` |
| 28-bf16 | 68842 / 77851 | `e947e5b1de3905f8208968472689f2896ed8a16e1d9243020898324103f4e4a2` |

**Forced-generic forward.** I ran the tuple, hidden-state, attention and logit-slicing checks on all six arms for each fixture. Each generic one-pass trace visited every physical layer exactly once in order. With cache disabled, tuple contents included native-identical loss and logits when labels were supplied. The hidden-state comparison included the embedding output and final normalized output. The sliced logit tensors were `[2,1,257]` and `[2,1,151936]`. For scalar aggregation, a live forward-frame observation found zero retained `core_inputs_extra` entries at depths 1, 2 and 4 with diagnostics off. With diagnostics on, it found 0, 1 and 3. [Six-arm comparisons](/tmp/astra-p1-v3.loVWYWKF/arms.py) · [Retention measurement](/tmp/astra-p1-v3.loVWYWKF/edges.py)

**Cache ownership.** Two scalar-aggregation wrappers shared the same frozen parent object and had independently initialized, distinct learned adapter and aggregator weights. After a four-token donor prefill, the sibling continuation raised a schedule-mismatch `ValueError` on all four fixtures. Every committed K/V hash and the cursor of 4 survived the rejected reuse. An owner continuation on a clone advanced normally to 5. [Schedule identity](/mnt/rsi-lab/work/f02-rec-worktree/f02_recurrent/architecture.py:172) · [Ownership probe](/tmp/astra-p1-v3.loVWYWKF/edges.py)

**Checkpoint reload.** Each fixture saved a learned wrapper, then a fresh process reconstructed its seeded parent. With the saved `expected_parent_sha256` supplied on every load, clean loads matched all reference logit bytes at R=1, 2 and 4. Each of three independently varied inputs raised a parent-fingerprint `ValueError`. The probes changed `config.rope_parameters["rope_theta"]` from 1,000,000 to 100, halved the first element of `model.rotary_emb.inv_freq`, and set `generation_config.suppress_tokens` from `None` to `[17]`. Each mutation was restored before the next test. After all restorations, reload and all three logit checks passed again. [Fingerprint construction](/mnt/rsi-lab/work/f02-rec-worktree/f02_recurrent/architecture.py:968) · [Fresh-process strict reload](/tmp/astra-p1-v3.loVWYWKF/reload.py)

## Reproduction and integrity

The unmodified `test_p1_parity.py` completed in 39.56 seconds with assertions enabled and exit code 0. I imported its normal `main()` and redirected only its `REPORT_PATH` to scratch, with stdout and stderr also in scratch. The submitted and regenerated JSON matched field for field except `created_utc` and `elapsed_sec`. This includes the ten tiny dtype/arm cells, 15,312 aggregation prefixes, STARS checks, nine real-shape parameter-count configurations, both BF16 backward smokes and all six source hashes. Each listed source hash was independently recomputed from the target checkout. [Suite runner](/tmp/astra-p1-v3.loVWYWKF/suite.py) · [Suite output](/tmp/astra-p1-v3.loVWYWKF/suite.log) · [Regenerated JSON](/tmp/astra-p1-v3.loVWYWKF/suite.json)

CPU eager, single-thread deterministic execution used Python 3.12.16, Torch 2.14.1+cu130 and Transformers 5.27.0. All model processes started with `CUDA_VISIBLE_DEVICES=""`, saw zero CUDA devices and completed with CUDA uninitialized. Tiny parent seed was 2026 and 28-layer parent seed was 17. Real-shape checks materialized the local Qwen2.5-1.5B config with 1,543,714,304 unique parameters and tied embeddings, one full-size parent at a time. All weights were synthetic. The scope was Part A CPU Levels A and B. [CPU environment](/tmp/astra-p1-v3.loVWYWKF/cpu-env.sh) · [Fixture construction](/tmp/astra-p1-v3.loVWYWKF/fixtures.py)

| Evidence | SHA-256 or Git commit |
|---|---|
| Audited worktree HEAD and branch `f02-rec-p0-prep`, clean before and after | `9b307b56fa74ae6e06e60bedc32a47282068b497` |
| Protected checkout HEAD and branch `main`, clean before and after | `21b0c26d138cd039526dba8fd5fcc85cd454efe2` |
| Submitted P1 JSON, before and after | `276b35a7e0ca64fcaf02526772da1960a7e703dc928bc5381c87985d91839f48` |
| Regenerated P1 JSON, raw | `a28cd179918d1f4d83571c1799014704664f9cbf3d509aedc8fdffc2bcdb89b0` |
| Both reports, sorted compact JSON excluding the two timing fields | `9c7b378e44bb8a0f18de9dd2b4337afbb8d9f80fb6b21986268c479875b49f0a` |
| Reference specification | `fdc9dd08e9137942cbe647ef2073d8f3dcdc1705f986d6b2d6c694bf720b4957` |
| Local 28-layer config | `0e8c8aa86468aba09c9d32157ff4bc2301c7e6c50e4398960425b2ea71e66f77` |

The per-fixture `edges-*.json`, `direct-*.json`, `reload-*.json` and generation records are temporary evidence. The final check verified both branch refs, both HEADs, empty porcelain status including untracked files, and the submitted JSON digest. [Validation script](/tmp/astra-p1-v3.loVWYWKF/validate.py) · [Validated results](/tmp/astra-p1-v3.loVWYWKF/validation.json)
