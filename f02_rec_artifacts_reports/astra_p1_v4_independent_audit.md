# F02-REC Part A · Independent P1 CPU re-audit, v4

**P1 CPU Level A — PASS. P1 CPU Level B — PASS.** Both v3 cache findings are closed at commit `03420b5f80c623454a8408763b9441efc937d7ee`. The unmodified parity suite passed. Independent tests also passed on all four materialized synthetic Qwen2 fixtures on 2026-12-09 UTC.

| Level and parent | Parent dtype | R=2 slots | Batch operations verified | Invalid transactions rejected and retried |
|---|---|---:|---:|---:|
| A · 4 layers | FP32 | 6 | 27/27 | 5/5 |
| A · 4 layers | BF16 | 6 | 27/27 | 5/5 |
| B · 28 layers | FP32 | 32 | 27/27 | 5/5 |
| B · 28 layers | BF16 | 32 | 27/27 | 5/5 |

## Batch metadata and KV rows

Each fixture performed four-token prefills on three distinct, left-padded rows of valid lengths 2, 3 and 4. Every prefill populated all recurrent slots with an actual model forward. Each of the three metadata fields took tensor, list and tuple form across nine combinations per fixture. Tensor sequence IDs were `[101, 202, 303]`. List and tuple IDs used the strings `alpha`, `beta` and `gamma`.

| Operation | Argument | Expected source rows from the original prefill |
|---|---|---|
| `batch_repeat_interleave` | `2` | `[0, 0, 1, 1, 2, 2]` |
| `reorder_cache` | `[4, 1, 5, 3, 0, 3]` | `[2, 0, 2, 1, 0, 1]` |
| `batch_select_indices` | `[3, 0, 3]` | `[1, 2, 1]` |

The operations ran consecutively. After each, every key and value matched the original source rows byte for byte in every slot. Attention masks, position IDs and sequence IDs matched the same mapping and retained their container types. The token cursor stayed at four. Before the transforms, all three rows were distinguishable in every K and V tensor. Initial slot shapes were `[3, 2, 4, 16]` on tiny and `[3, 2, 4, 128]` on the 28-layer model. [Batch implementation](/mnt/rsi-lab/work/f02-rec-worktree/f02_recurrent/cache.py:286) · [Independent test driver](/tmp/astra-p1-v4.1fv2baxv/probe.py)

## Direct cache transactions

The tests constructed `DepthIndexedKVCache(DepthSchedule(...))` directly and verified both the omitted dtype default and explicit `dtype=""`. On every fixture, the first slot rejected an FP32 key with an FP64 value. Two late-failure tests staged 5 of 6 or 31 of 32 valid slots before attempting the last slot. One supplied an FP64 value with a fixture-dtype key. The other supplied a matching K/V pair whose dtype differed from the staged slots, exercising FP32→BF16 and BF16→FP32. Each failed at staging with the expected dtype-specific `ValueError`.

For each empty-cache failure, explicit `abort_transaction()` left zero committed slots, zero staged slots, an inactive transaction and cursor zero. A valid retry on the same cache committed all slots and advanced the cursor to two. Two further tests attempted a dtype change against a committed two-token prefix, on the first or the last append slot. Abort preserved every committed byte and the cursor of two. A valid append then advanced the cursor to four. [Dtype checks](/mnt/rsi-lab/work/f02-rec-worktree/f02_recurrent/cache.py:200) · [Validated results](/tmp/astra-p1-v4.1fv2baxv/validation.json)

The same tiny control run against archived v3 and v4 commits confirmed the regression. V3 repeated the KV batch to four rows while retaining two tensor IDs, and committed all six slots in both invalid dtype cases. V4 produced four correct IDs and zero committed slots for both invalid transactions after abort. [Control driver](/tmp/astra-p1-v4.1fv2baxv/controls.py) · [v3 observations](/tmp/astra-p1-v4.1fv2baxv/control-v3.json) · [v4 observations](/tmp/astra-p1-v4.1fv2baxv/control-v4.json)

## Reproduction and integrity

The suite ran from a Git archive of the audited package. Its normal `main()` ran with assertions enabled and only its report destination redirected. Stdout, stderr and the regenerated JSON went to scratch. It exited 0 in 35.85 seconds. All 10 tiny dtype/arm cells, 15,312 aggregation prefixes, STARS checks, nine 28-layer parameter-count configurations and both materialized BF16 backward smokes passed. The independent 28-layer cache tests used a fully materialized 1,543,714,304-parameter synthetic parent in each dtype. All model processes started with `CUDA_VISIBLE_DEVICES=""`, saw zero CUDA devices and finished with CUDA uninitialized. Execution used CPU eager attention, one compute thread, Python 3.12.16, Torch 2.14.1+cu130 and Transformers 5.27.0. [Suite runner](/tmp/astra-p1-v4.1fv2baxv/suite.py) · [Suite log](/tmp/astra-p1-v4.1fv2baxv/suite.log) · [Regenerated JSON](/tmp/astra-p1-v4.1fv2baxv/suite.json)

The submitted and regenerated JSON differed only in `created_utc` and `elapsed_sec`. All six source hashes matched both the archived package and the audited checkout.

| Evidence | SHA-256 |
|---|---|
| Submitted P1 JSON, verified before and after | `1d3d106253c3cd90c7dcde504179c5d3ecfe06cb300cdc1e69c693e464d6dbef` |
| Regenerated P1 JSON, raw | `eda16ede4ed4da64b12572a59def3fcbff116d725d1986509fe9ea8edb46b387` |
| Both reports, sorted compact JSON excluding the two timing fields | `4f03245fe5229ab96fb4996ba0ac93e54565dc345a2a0c6dc1256f87b439b601` |

The diff from `9b307b56fa74ae6e06e60bedc32a47282068b497` to `03420b5f80c623454a8408763b9441efc937d7ee` modified exactly `f02_recurrent/cache.py` and `f02_recurrent/tests/test_p1_parity.py`. Before and after testing, porcelain status including untracked files was empty on both checkouts. The audit branch `f02-rec-p0-prep` stayed at the v4 commit and `main` stayed at `21b0c26d138cd039526dba8fd5fcc85cd454efe2`. These verdicts cover Part A CPU Levels A and B with synthetic weights. [Integrity checks](/tmp/astra-p1-v4.1fv2baxv/validate.py)
