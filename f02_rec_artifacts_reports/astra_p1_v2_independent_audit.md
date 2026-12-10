# F02-REC Part A independent re-audit of P1 CPU Levels A and B

**Decision for `b5c4756164be66b2444a304b1f0aafe5bf716c3d` on `loud-tree-closes-fin-03`, 2026-12-09 UTC.**

| Gate | Verdict | Decisive independent observation |
|---|---|---|
| P1 CPU Level A · tiny Qwen2 | **FAIL** | Forced-generic one-pass forward returned an extra tuple element. Reusing an R=2 cache from different learned wrapper weights changed valid next-token logits by up to 0.079203 in FP32. Checkpoint reload also accepted behavior-changing configuration drift. |
| P1 CPU Level B · exact 28-layer Qwen2 configuration, synthetic weights | **FAIL** | The same tuple and cache failures reproduced on materialized 28-layer models. Wrong-cache next-token errors reached 0.374390 in BF16 and 0.392266 in FP32. The native public generation comparison and the submitted BF16 backward smoke passed. |

The independent rerun of `test_p1_parity.py` completed in 37.26 seconds. Its JSON matched the submitted report in every field except creation time and elapsed time, including all six source hashes, ten tiny dtype/arm cells, 15,312 aggregation prefixes, meta counts and both BF16 smoke results. The submitted tuple assertion checks the container type and first tensor shape. It accepts both tuple lengths observed below. The gate requires parity of API returns, cache identity and strict reload. [Submitted report](/mnt/rsi-lab/work/f02_rec_artifacts/p1_cpu_parity_report.json) · [Tuple assertion](/mnt/rsi-lab/work/f02-rec-worktree/f02_recurrent/tests/test_p1_parity.py:844) · [Acceptance criteria](/mnt/rsi-lab/work/f02_rec_artifacts/f02_architecture_and_eval_spec_v01.md:95)

## Results for the six prior findings

**1. Public R=1 generation passes. The callable `generate_f02(R=1)` still diverges.** Native `base.generate` and public `wrapper.generate(R=1)` produced byte-identical token IDs and all eight processed FP32 score tensors for greedy and sampled decoding. RoPE position traces, score shapes, dtypes and final CPU RNG states matched. Each side ran twice in fresh processes at seeds 17 and 2026. Sampling used temperature 0.7, top-p 0.95, top-k 0, one beam, and explicit EOS/pad. The tiny left-padded row had prefill positions `[0,0,0,1,2]`. The custom helper also used the correct prefill positions at R=1 and R=2, with and without cache. [Public dispatch and helper](/mnt/rsi-lab/work/f02-rec-worktree/f02_recurrent/architecture.py:700)

| Model and first sampled token | Seed 17 | Seed 2026 |
|---|---:|---:|
| Tiny FP32, first row, native and public wrapper | 230 | 224 |
| Tiny FP32, direct helper | 208 | 162 |
| 28-layer BF16, native and public wrapper | 36613 | 77851 |
| 28-layer BF16, direct helper | 8509 | 25636 |

The helper returned raw BF16 scores on the 28-layer model. Its first score tensor differed from the parent's on both models and seeds. This independently reproduces the earlier failure for callers using that method. [Fresh-process generation driver](/tmp/astra-p1-v2.sZIw5sHi/generation.py) · [Direct-helper driver](/tmp/astra-p1-v2.sZIw5sHi/helper.py)

**2. Generic forward and diagnostics partially pass.** With `logits_to_keep=1`, the generic logits had the native shape, dtype and bytes. With `use_cache=False, return_dict=False`, the parent returned `(logits,)` and generic returned `(logits, None)`. With labels, the corresponding lengths were two and three. A request for hidden states and attentions produced 5 and 4 tensors on the tiny parent, and 29 and 28 on the large parent. Generic omitted both fields. The public bypass matched the parent in these tests. On the scalar aggregation arm at R=4, inspection of the live forward frame found zero entries in `core_inputs_extra` with diagnostics off and three with diagnostics on, on all three model/dtype fixtures. [Generic return construction](/mnt/rsi-lab/work/f02-rec-worktree/f02_recurrent/architecture.py:684) · [Tiny results](/tmp/astra-p1-v2.sZIw5sHi/edges-tiny.json)

**3. Concurrent adapter isolation passes.** A worker thread paused inside the first core layer's Q projection on its second visit. While it was paused, another thread completed public R=1 on the shared parent. The R=1 maximum logit error during overlap and after release was zero in tiny FP32, 28-layer FP32 and 28-layer BF16. R=2 also matched its serial control in every case. Zeroing the adapters changed serial R=2 logits by 0.1692, 0.7403 and 0.7522 respectively, confirming the test exercised active adapters. [Interleaving driver](/tmp/astra-p1-v2.sZIw5sHi/edges.py) · [Local projection updates](/mnt/rsi-lab/work/f02-rec-worktree/f02_recurrent/architecture.py:266)

**4. Cache identity and metadata still fail.** A different tiny parent and a change to the original parent dtype both raised a schedule mismatch and preserved the populated cursor. Two-token transactions rejected short K, short V and an unknown slot. Aborting each left zero committed slots. Constructor and clone metadata copies were independent. Selecting rows `[1,0,1]` permuted the supplied sequence IDs and positions correctly, and reset cleared the sequence metadata.

- Two scalar-aggregation wrappers sharing one frozen parent but carrying different learned adapters and aggregator parameters received the same cache identity. At R=2 the recipient accepted the donor's prefix. Against the identical continuation using a fresh recipient prefix, valid last-token logits differed by the maxima in the verdict table. The schedule fingerprint uses the parent object and first parameter storage address. [Schedule identity](/mnt/rsi-lab/work/f02-rec-worktree/f02_recurrent/architecture.py:172) · [28-layer BF16 results](/tmp/astra-p1-v2.sZIw5sHi/edges-largebf.json) · [28-layer FP32 results](/tmp/astra-p1-v2.sZIw5sHi/edges-largefp.json)
- Repeating a two-row cache twice produced four KV rows and left the mask, positions and sequence IDs at two rows. Cropping a tiny four-token prefix to three shortened every KV slot while the supplied mask and positions retained four columns. A direct tiny FP32 transaction with correctly shaped FP32 keys and FP64 values also committed all six slots at cursor 2. [Batch transforms](/mnt/rsi-lab/work/f02-rec-worktree/f02_recurrent/cache.py:283) · [Slot dtype check](/mnt/rsi-lab/work/f02-rec-worktree/f02_recurrent/cache.py:200)

**5. Checkpoint identity and dtype checks partially pass.** Fresh-process reload of the intended tiny parent preserved the embedding tie and every tested logit byte at R=1, 2 and 4. The loader rejected changed RMS epsilon (from 1e−6 to 1e−2, identical parameter bytes), a wrong-weight parent with the saved digest supplied, an incorrect expected digest on the correct parent, a BF16 parent for an FP32 checkpoint, and a serialized FP64 adapter for an FP32 destination. The last fixture had a recomputed state-file digest and matching FP64 dtype metadata.

- Changing the effective `rope_parameters.rope_theta` from 1,000,000 to 100 left parameter bytes identical. Reload accepted the changed parent with the saved expected digest. With positions `[1,43,89,251]` and an all-valid mask, the maximum R=1 logit change was 0.00832955. The fingerprint selects legacy RoPE keys and omits the effective `rope_parameters` mapping in this runtime.
- Save recorded the explicit generation-policy digest. Load accepted a parent whose changed token-suppression policy had a different digest. The same greedy prompt then continued with `[191,191]` in place of `[17,17]`. [Fingerprint fields](/mnt/rsi-lab/work/f02-rec-worktree/f02_recurrent/architecture.py:826) · [Loader](/mnt/rsi-lab/work/f02-rec-worktree/f02_recurrent/architecture.py:910) · [Fresh-process checkpoint evidence](/tmp/astra-p1-v2.sZIw5sHi/checkpoint-numeric.json)

**6. The requested numerical guards and BF16 STARS probes pass.** With query `[1,1]`, the proposal `[1e20,1e20]` raised `FloatingPointError` on the intermediate square. For gain 1e−13 at each seed, the measured squared gain was 1.000000066e−26 on the valid example and zero on an all-padding example. Its batch-mean derivative was 9.9999998e−14, consistent with the analytic 1e−13. [Numerical observations](/tmp/astra-p1-v2.sZIw5sHi/checkpoint-numeric.json)

The BF16 shadow test took the actual first extra-round input from a left-padded R=2 forward, fixed RoPE and an explicit causal/padding mask, and differentiated the FP32 shadow. The reference used FP32 copies of the native decoder layers, separate Q/O adapter parameters and forward-mode JVPs. Valid-token map outputs matched exactly. Relative L2 adapter-gradient errors were 2.32e−7 for the tiny core and 5.31e−7 for physical layers 12–15 of the full-size core. All 8 and 16 adapter tensors respectively received finite, nonzero gradients. The frozen parent stayed BF16 and accumulated zero parameter gradients. [Tiny shadow](/tmp/astra-p1-v2.sZIw5sHi/shadow-tiny.json) · [28-layer shadow](/tmp/astra-p1-v2.sZIw5sHi/shadow-large.json) · [Independent reference](/tmp/astra-p1-v2.sZIw5sHi/shadow.py)

## Reproduction and integrity

Both Git checkouts were clean before and after the tests. Local branch `f02-rec-p0-prep` and its worktree HEAD resolved to the audited SHA above. Local `main` and its worktree HEAD resolved to `21b0c26d138cd039526dba8fd5fcc85cd454efe2`. Every audit Python invocation inherited an explicitly empty `CUDA_VISIBLE_DEVICES`. The model processes used deterministic single-thread CPU eager execution, saw zero CUDA devices, and completed with CUDA uninitialized. Audit GPU use was zero. Python 3.12.16, Torch 2.14.1+cu130, Transformers 5.27.0. All model weights were synthetic. [Process environment](/tmp/astra-p1-v2.sZIw5sHi/cpu-env.sh) · [Model construction and device checks](/tmp/astra-p1-v2.sZIw5sHi/common.py)

| Evidence | SHA-256 |
|---|---|
| Submitted P1 JSON, before and after | `0f2fc7766c97fe0c21b03b07f68bcf4bac0e6e5275b33a16fc0bae060113ba78` |
| Submitted and regenerated JSON excluding the two timing fields, sorted compact JSON | `93127ac9b58752600852f6b6376f7bb043bc5060cdc074822a099021ee7d9d16` |
| Local 28-layer configuration | `0e8c8aa86468aba09c9d32157ff4bc2301c7e6c50e4398960425b2ea71e66f77` |
| Tiny generation record, identical for both entry points and fresh repetitions of the public comparison | `df35c5a68151a5ab57855ece24a50cdc811d078417007ace9347d2ae87aca591` |
| 28-layer BF16 generation record, same comparison | `c1f4ca26bf98b281ca1f6d819845ba101b56a69a5291857c2fcb390fb3f19995` |

The isolated suite runner imports the worktree test module, redirects only its report destination to scratch and calls its normal `main()` with assertions enabled. Inputs, raw observations and validation scripts are in temporary storage and may expire. [Suite invocation](/tmp/astra-p1-v2.sZIw5sHi/suite.py) · [Regenerated JSON](/tmp/astra-p1-v2.sZIw5sHi/suite.json) · [Result checks](/tmp/astra-p1-v2.sZIw5sHi/validate.py)

**Separate gates.** Level C with completed immutable `F01-SFT-5.5h` weights, production GPU backend parity and Part B Section 6 evaluator hardening remain separate. This re-audit covers Part A synthetic CPU evidence only.
