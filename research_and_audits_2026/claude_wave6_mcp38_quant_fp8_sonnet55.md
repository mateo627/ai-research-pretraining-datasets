# Quantization, speculative decoding and determinism risks for 1.5B–7B models on B200: research report

All research was web-only and read-only. I ran no GPU jobs and touched no local files or repos.

**Evidence labels:**
- **[V]** I fetched the primary page this session. WebFetch summarizes pages with a small model, so numbers are "as extracted".
- **[S]** I only saw a search snippet. Do not cite it without opening the source.
- **[U]** My inference, or I could not confirm it.

Most 2026 items are arXiv preprints, not peer-reviewed. I mark peer-reviewed status only where a page or proceedings URL showed it.

**I know nothing about `F01` or `F02-REC`** (architecture, base model, training precision, what "REC" means). Everything below is generic to 1.5B–7B reasoning, Lean and code models. Where I mention base-model traits, they are hypotheses.

## 1. Quantization and precision sensitivity (1.5B–7B)

### 1a. The anchor study

[Liu et al., "Quantization Hurts Reasoning?" (arXiv 2504.04823)](https://arxiv.org/abs/2504.04823) lists COLM 2025 in its comments field **[V]**. The setup is:
- Models are DeepSeek-R1-Distill-Qwen 1.5B and 7B.
- Sampling is T=0.6, top-p 0.95, 32,768 max tokens and 3 seeds, using Lighteval with a vLLM backend.
- Benchmarks are AIME-120, MATH-500, GSM8K, GPQA-D and LiveCodeBench (LCB).

Table values are from the HTML v2 table as extracted **[V]**. Δ is the change in the 5-benchmark average versus BF16, with LCB score in parentheses.

| Config | 1.5B (BF16 avg 49.0, LCB 16.4) | 7B (BF16 avg 63.8, LCB 36.7) |
|---|---|---|
| W8A8KV8 SmoothQuant | **−3.9** (15.7) | −0.6 (35.7) |
| W8A8KV8 FlatQuant | +0.2 (16.8) | −0.2 (36.2) |
| W8A8KV8 QuaRot | −0.1 (15.7) | not run (Hadamard dimension incompatibility) |
| W4A16 AWQ / GPTQ | −2.1 / −2.4 (13.9 / 13.4) | −2.1 / −1.6 (35.1 / 33.3) |
| W3A16 AWQ / GPTQ | −18.6 / −7.6 (3.2 / 8.7) | −6.3 / −5.4 (27.2 / 26.4) |
| KV4 KVQuant* / QuaRot | −1.4 / **−46.6 (collapse)** | −1.0 / −58.9 (collapse) |
| W4A4KV4 MXFP4 | **−45.0** (LCB 0.0) | −59.7 (LCB 0.0) |
| W4A4KV4 FlatQuant | −10.9 (7.5) | −11.8 (12.4) |

What the table says:
- **8-bit is not uniformly safe at 1.5B.** SmoothQuant W8A8 cost 3.9 points, versus about 0 for FlatQuant and QuaRot. Method and calibration matter.
- **W4A16 costs about 2 points** on both sizes. Code degrades more than math in relative terms. For example, 1.5B LCB drops 16.4→13.9 with AWQ, about −15% relative.
- **The authors attribute the KV collapse to extreme bias outliers in the key and value layers of the 1.5B and 7B models.** Per-bias handling in KVQuant* avoids it. If `F01`/`F02-REC` derive from Qwen2.x, test this explicitly **[U]**.
- **MXFP4 W4A4KV4 collapses to roughly zero.** This was not a tuned MXFP4/NVFP4 recipe, so do not read it as "FP4 cannot work" **[U]**.
- **I could not confirm whether the paper used real kernels or simulated (fake) quantization.** Neither page says. Treat the numbers as upper bounds on what real B200 kernels give **[U]**.
- **Two sets of numbers exist.** A search snippet gave 48.72 for the 1.5B BF16 average and different drops. That looks like v1 against v2 **[S]**. Cite v2.
- **Seed noise is large.** AIME std is 1–4 points and GPQA std up to 6. Single-run differences under about 2 points are not evidence.

### 1b. Related findings

| Finding | Source | Status |
|---|---|---|
| Aggressive PTQ lengthens CoT. In up to 52% of failures the quantized model reached the right answer mid-trace but never output it. Covers 5 models (1.5B–32B), 3 methods and 5 benchmarks (math, code, science). A logit penalty on hesitation tokens cuts CoT length 12–23%. | [Lotfi et al. 2606.00206](https://arxiv.org/abs/2606.00206) | V (abstract). The "3-bit AWQ 1.5B MATH-500 85.6→47.0, 5.2K→23.4K tokens" figures are S. |
| INT4/INT3 can keep accuracy while inflating reasoning tokens, across math, code, science QA and agentic benchmarks. Recommends reporting tokens next to accuracy. | [Lian et al. 2606.25519](https://arxiv.org/abs/2606.25519) | V (abstract). FP8 and NVFP4 are not in the abstract. |
| Severe compression (3-bit weights or 50% sparsity) raises non-termination in 48 of 49 combinations. Doubling the token budget fixes only 1% of loops. | [Felicio 2612.11997](https://arxiv.org/abs/2612.11997) | V (abstract), single author |
| FP8 W8A8 is "essentially lossless", INT8 loses about 1–3%, and W4A16 is competitive. Llama-3.1 only, non-reasoning, 500K+ evals. ACL 2025 per the comments field. | [Kurtic et al. 2411.02355](https://arxiv.org/abs/2411.02355) | V (abstract). Which sizes and code tasks it covers is U. |
| FP8 KV cache costs at most 1–2 points on Qwen3-30B-A3B-Thinking and at most 0.7 on Qwen3.5-27B. Tested with uncalibrated scale=1.0. On Hopper, a long-context FP32-accumulation bug dropped 128k needle accuracy from 91% to 13% (fixed with two-level accumulation). On B200 (FlashInfer) the issue is said to be fixed, but the match is "not uniformly as tight". | [vLLM blog, 2026-04-22](https://vllm.ai/blog/2026-04-22-fp8-kvcache) | V. Nothing below 27B was tested. |
| FP8 KV without calibrated scales cost −0.081 (GPTQ-W3) and −0.052 (Wanda-50%) on Qwen3-4B MATH-500, but ≈0 for the dense model. | [2612.11997](https://arxiv.org/abs/2612.11997) | S, from a search summary. Verify before citing. |
| Memory-optimal weight bits for math (AIME25) are 8 or 16, versus 4 for knowledge tasks. LiveCodeBench tracks AIME25. Critical threshold is about an 8-bit 4B model. ICLR 2026. | [Not All Bits Are Equal 2510.10964](https://arxiv.org/abs/2510.10964) | S. The ICLR PDF returned binary. This is memory-Pareto, not parity. |
| NVFP4 PTQ on Qwen3-4B-Thinking-2507: AIME25 79.6→62.9, GPQA-D 63.2→58.8, LCB-v5 62.2→55.4. QAD recovers part of it. NVFP4 PTQ on DeepSeek-R1-0528 loses ≤1%. | [CKA-QAD 2606.05682](https://arxiv.org/abs/2606.05682), [NVIDIA blog](https://developer.nvidia.com/blog/introducing-nvfp4-for-efficient-and-accurate-low-precision-inference/) | S (both). Closest to your size range, but not fetched. |
| QAD restores "near-BF16" NVFP4 accuracy on RL-trained Nemotron models. It argues QAT is unstable on multi-stage post-trained models. | [NVIDIA QAD 2601.20088](https://arxiv.org/abs/2601.20088) | V (abstract). No numbers seen. |
| NVFP4's small group size cancels standard outlier mitigations. MXFP4's power-of-two scales add error. MR-GPTQ closes most of the gap. "FP4 is not automatically better than INT4." B200 speedups are up to 3.6× layer-wise and 2.2× end-to-end vs FP16. | [Egiazarian et al. 2509.23202](https://arxiv.org/abs/2509.23202) | V (abstract). No venue listed. |
| FP4 sensitivity (Qwen2.5 0.5B/7B/14B): MLP up/down projections are most sensitive, attention projections least. Early blocks can be highly sensitive under MXFP4. | [Cim et al. 2603.08747](https://arxiv.org/abs/2603.08747) | V (abstract) |

### 1c. Evidence gaps

- **Lean 4.** Three searches found no study that quantizes a Lean prover (DeepSeek-Prover, Goedel-Prover, Kimina or similar) and measures pass@k. Only full-precision baselines turned up. Absence from search is not proof of absence. Any claim about quantization effects on Lean proving is currently **[U]**.
  - Mechanistic hypothesis **[U]**: a compile-checked proof fails on one wrong token. [Quantization Meets Reasoning (2505.11574)](https://arxiv.org/abs/2505.11574) reports that PTQ raises method and execution errors more than conceptual errors **[S]**.
  - Pin the benchmark version. One paper reports lower scores on miniF2F-v2 ([2511.03108](https://arxiv.org/abs/2511.03108)) **[S]**.
- **FP8 E4M3 on 1.5B–7B reasoning models.** I found no peer-reviewed study. Liu et al. test INT8 W8A8, and Kurtic et al. test FP8 on non-reasoning Llama. A Red Hat blog snippet claims FP8 and INT8 are near-lossless on R1-Distill models (INT8 1.5B about 97%, INT4 1.5B about 94%) **[S]**, which is vendor material.
- **NVFP4 or MXFP4 PTQ on 1.5B–7B R1-Distill with MATH-500 or Lean.** I found none. The nearest are Qwen3-4B (S) and Liu et al.'s untuned MXFP4 collapse (V).
- **Code-specific small-model studies.** These cover HumanEval/MBPP-class benchmarks and report 4-bit mostly preserved. Examples are [2607.14181](https://arxiv.org/pdf/2607.14181) and [2411.10656](https://arxiv.org/pdf/2411.10656) **[S]**. Those benchmarks are near-saturated and do not test long-CoT code.

## 2. Documented inference failure modes

| # | Failure mode | Evidence | Status |
|---|---|---|---|
| 1 | **Batch-size variance.** Under default kernels, 1000 greedy runs of one prompt (Qwen3-235B-A22B-Instruct-2507, non-thinking, 1000 tokens) gave 80 unique completions, diverging at token 103. Cause: RMSNorm, matmul and attention change reduction order with batch shape. With batch-invariant kernels all 1000 were identical. Cost on Qwen3-8B, 1 GPU: vLLM default 26 s, unoptimized deterministic 55 s, improved attention 42 s. | [Thinking Machines](https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference/) | V. It is a blog, not peer-reviewed. |
| 2 | **Hardware and config drift in long CoT.** Under BF16 greedy, R1-Distill-Qwen-7B shows up to 9% accuracy variation and a 9,000-token length difference across GPU count, GPU type and batch size. FP32 compute (LayerCast) fixes it. | [Yuan et al. 2506.09501](https://arxiv.org/abs/2506.09501) | V (abstract). I found no peer-review venue. B200 was not studied (L40S/A100 per a search summary, S). |
| 3 | **Speculative-decoding divergence.** vLLM says the sampler is "theoretically lossless up to the precision limits of hardware numerics". It also says batch changes "may cause variations in logprobs" and that stable logprobs are not guaranteed. | [vLLM docs](https://docs.vllm.ai/en/latest/features/speculative_decoding/) | V |
| 3b | Qwen3-0.6B BF16, 128 tokens: verifying 4 drafted tokens changed the text for 60% of 150 prompts, and padding changed 68%. Divergences occur at top-2 logit gaps ≤0.375. A one-token cache rebuild gives 0 of 100 differing but costs 7.2 passes per token. | [Vega-Fafnir 2611.27554](https://arxiv.org/abs/2611.27554) | V (abstract). Single GPU, one drafter, tiny model, Nov 2026 preprint. |
| 3c | LLM-42 uses verified speculation to make non-deterministic decoding deterministic. Mechanism only. | [2601.17768](https://arxiv.org/abs/2601.17768) | V (abstract, no numbers) |
| 4 | **Blackwell FP8 scale-format error.** On B200, DeepGEMM's E8M0 (power-of-two) scales on dense FP8 block-quant layers lose about 0.4–0.5 bits per layer. DeepGEMM's per-layer error was 1.44–1.65× CUTLASS's. The model was Qwen3.5-35B-A3B-FP8. GSM8K (5-shot) with TP=4 was 0.740 (DeepGEMM on) vs 0.782 (off). With DP=2+EP it was 0.692 vs 0.812. Workaround: `VLLM_USE_DEEP_GEMM=0`. #37804 was closed via PR #38083, but the fix content and post-fix accuracy were not visible. #37618 shows no linked fix. | [#37804](https://github.com/vllm-project/vllm/issues/37804), [#37618](https://github.com/vllm-project/vllm/issues/37618) | V. This was a 35B MoE. Impact on dense 1.5B–7B checkpoints is **U**. The dense linear layers are the ones affected. |
| 4b | Other scale-mismatch bugs on Blackwell: FP8 q_scale applied to BF16 queries in FlashInfer gave garbage text on B200 ([PR #64329](https://github.com/vllm-project/vllm/pull/64329)). A wrong scaling factor in the FlashInfer MoE all-to-all path ([PR #47733](https://github.com/vllm-project/vllm/pull/47733)). | | S |
| 5 | **NVFP4 checkpoint and kernel bugs.** Uninitialized or stale block-scale buffers gave NaN logits ([PR #63382](https://github.com/vllm-project/vllm/pull/63382)). Missing global scales were not validated ([PR #54444](https://github.com/vllm-project/vllm/pull/54444)). Garbage output under torch.compile with unaligned per-rank K, where eager mode was correct ([#48898](https://github.com/vllm-project/vllm/issues/48898)). Qwen3.5-397B NVFP4 scored GSM8K about 0.35 vs 0.90 ([#36094](https://github.com/vllm-project/vllm/issues/36094)). | | S. #48898 is SM120, not B200 (SM100). The cause was in the scale handling, not the format. |
| 6 | **Engine-vs-trainer mismatch.** vLLM and FSDP assign different token probabilities from identical weights. Truncated importance sampling is the proposed fix. NeurIPS 2025 listing. | [OpenReview PDF](https://openreview.net/pdf/325f91538e61ba160793adc5029888c00d06fa7a.pdf), [NeurIPS](https://neurips.cc/virtual/2025/124259) | S. Relevant if either checkpoint was RL-trained **[U]**. |
| 7 | **BF16 rounding versus FP16 in RL.** A reported "24× smaller mismatch" for FP16 comes from a secondary summary. Mismatch grows with response length. | [2510.26788](https://arxiv.org/abs/2510.26788) | S |
| 8 | **Determinism modes are partial.** SGLang deterministic Triton matched 3/384 prefill-decode pairs on Llama-3.1-8B (all batch and chunk pairs matched). All four SGLang production configs mismatched on Gemma3-4B. | [Vosti 2609.38981](https://arxiv.org/abs/2609.38981) | S |
| 8b | Engine deterministic modes run at 1.59–10.3× stock per-output-token latency. | [Detent 2611.10611](https://arxiv.org/abs/2611.10611) | S |
| 9 | **vLLM batch invariance (beta).** Enable with `VLLM_BATCH_INVARIANT=1`. Models tested include Qwen3-30B-A3B-Thinking-2507-FP8, Qwen3-4B/8B-AWQ and Qwen2.5-Coder-7B. Under TP, FlashInfer all-reduce is disabled. The page does not state B200 support explicitly. | [docs](https://docs.vllm.ai/en/latest/features/batch_invariance/) | V. The "stable" doc version reportedly says compute capability ≥9.0 while the "latest" page says ≥8.0 (S), so check the pinned version. |
| 9b | Batch-invariant FlashInfer BF16 and NVFP4 GEMMs on Blackwell are in open PRs ([#68239](https://github.com/vllm-project/vllm/pull/68239), [#68240](https://github.com/vllm-project/vllm/pull/68240)), as of the search. Tracker: [#27433](https://github.com/vllm-project/vllm/issues/27433). | | S |
| 10 | **SGLang deterministic mode.** Flag `--enable-deterministic-inference`. Backends: flashinfer, fa3, fa4, triton. FlashInfer lacks radix cache in this mode. On Blackwell, fused quant kernels are skipped. NVFP4 activation quantization is "planned", and MXFP8 batch-invariant paths need FlashInfer ≥0.7.4. Verify with `sglang.test.test_deterministic` ("Unique samples: 1"). | [docs](https://docs.sglang.io/advanced_features/deterministic_inference.html) | V |

**Not found: FlashAttention or cuDNN versus PyTorch-eager BF16 drift.** I found no peer-reviewed quantification specific to B200 (the engine-versus-trainer mismatch work in row 6 is the nearest). That item is **[U]**.

**Implication:** I could not confirm a bitwise-deterministic path for dense FP8 or NVFP4 serving on B200 in either engine. The BF16 path is better documented. The protocol below therefore tests determinism empirically and does not assume it.

## 3. Precision-parity and determinism protocol for `F01` and `F02-REC` on B200

Everything below is my proposal, not a literature standard. Gates marked **(P)** are my thresholds and need auditor sign-off. Nothing here was executed.

### P0. Freeze and manifest

- Record SHA-256 of weights, tokenizer, chat template and `generation_config`.
- Record the container digest, driver, CUDA, engine commit, FlashInfer version, torch version, TP/DP layout, and every backend and env var (`VLLM_USE_DEEP_GEMM`, `VLLM_BATCH_INVARIANT`, `--attention-backend`, `--kv-cache-dtype`).
- Log the actually selected GEMM, attention and MoE backends at startup. Fail the run if the log differs from the manifest.
- Pin the Lean and Mathlib commits, the LiveCodeBench release window and the sandbox image.
- Use B200 only. Do not extrapolate from L40S/A100 results (Yuan et al.).

### P1. Reference hierarchy

- **R0 (oracle):** BF16 storage with FP32 compute (LayerCast-style) or HF eager FP32. Slow, used only for teacher-forced scoring.
- **R1 (production reference):** BF16, with batch invariance on.
- **Arms:** BF16 default; FP8 W8A8 (E4M3, block-scale and per-tensor); W4A16; NVFP4 or MXFP4 if a vendor recipe exists; FP8 KV cache; speculative decoding (off by default).
- **Rule:** one factor changes per arm. Any "all-FP8" arm is a combined arm and is compared against single-factor arms.

### P2. Determinism gates (per arm)

1. **Batch-geometry sweep.** Batch sizes {1, 8, 64, max} with background load. Chunked prefill and prefix caching on and off. Test prefill-decode and prefix pairs explicitly, since Vosti shows those are the weak spots. 1000 greedy runs per prompt (Thinking Machines method).
   - Gate **(P)**: unique completions = 1 in the deterministic profile.
   - In the default profile, only report the count. It is the noise floor for P4.
2. **Engine self-check.** Run `sglang.test.test_deterministic` (single, prefix, radix_cache), and the vLLM equivalent with `VLLM_BATCH_INVARIANT=1`.
3. **Repeat and restart.** Re-run after a process restart and on a second B200 node. Gate **(P)**: bitwise equality in the deterministic profile. A failure means the arm is "statistically controlled, not bitwise".

### P3. Numerical parity gates (teacher-forced)

Replay R0 and R1 trajectories (up to 32K tokens) through each arm with forced tokens. Measure:
- Per-position top-1 agreement, KL and max |Δlogprob|.
- The distribution of first-divergence positions.
- The fraction of divergences at near-tie margins.

Gate **(P)**: arm-versus-R1 KL must not exceed the R1-versus-R1 cross-batch KL by more than a pre-registered factor. Pre-register the factor from the P2 noise-floor run. Do not pick it after seeing results.

For FP8 and NVFP4, also compute per-layer relative L2 error against BF16 on a fixed calibration set (the method used in vLLM #37618). Fail on any layer with outsized error, such as the dense attention and shared-FFN layers flagged there.

### P4. Task-level equivalence (paired)

- **Sampling:** use the arm's intended sampling settings. Liu et al. used T=0.6, top-p 0.95, max 32,768 tokens. Use ≥16 samples per problem for AIME-scale sets **(P)**. Three seeds gave std up to 4 points there.
- **Statistics:** use a problem-clustered paired bootstrap with a TOST equivalence test. Set the margin **(P)** to max(1.0 pt, 2× the BF16 cross-configuration std measured in P2). Do not demand a tighter margin than the BF16 baseline's own run-to-run noise.
- **Math:** MATH-500, AIME-class, GSM8K.
- **Lean:** pass@1 and pass@k on a pinned miniF2F version, with a fixed Lean kernel check. Also report error-type histograms (tactic failure, elaboration error, timeout). Pass@k is the sensitive metric here, because there is no literature baseline.
- **Code:** LiveCodeBench in a pinned window, and HumanEval+/MBPP+ as a saturation check. Use a deterministic sandbox with fixed time limits.

### P5. Length and termination gates

Measure:
- CoT token inflation ratio vs BF16 (Lian et al.).
- Non-termination and loop rate at the token cap (Felicio).
- "Correct answer reached but not emitted" rate (Lotfi et al.).

Gate **(P)**: no statistically significant increase over BF16 on any of these. A quantized arm that matches accuracy but inflates tokens is not a parity pass. It also cancels part of the speedup.

### P6. B200-specific kernel audits

- **FP8 A/B:** run default vs `VLLM_USE_DEEP_GEMM=0` on the dense FP8 path. Fail if the gap exceeds the P4 margin.
- **FP8 KV cache:** run with uncalibrated and calibrated scales. Add a long-context needle test and the reasoning suite. The two-level accumulation fix matters on Hopper, and the blog says B200 is fixed. Verify on your pinned build.
- **NVFP4:** validate that global and block scales are present, finite and non-NaN at load. Run both eager and `torch.compile`, and sweep the TP degree. Fail if logits contain NaN. Treat any checkpoint without a vendor-validated recipe as unproven.
- **Outliers:** if the base model is Qwen-family with QKV bias, run an explicit KV-outlier test (Liu et al.). Applicability to FP8 KV is **[U]**.

### P7. Speculative decoding (separate arm)

- Exclude lossy verifiers (FLy, margin-based) from any parity claim.
- **Greedy:** report the fraction of prompts whose text diverges with speculation versus without it, under batch-invariant mode and under default mode, at the production draft length.
- **Sampled:** compare teacher-forced KL and P4 accuracy.
- **Draft and target precision:** validate the draft against the exact target precision in production, not against BF16.
- **Acceptance:** log acceptance rate by position.
- **Rule:** produce all headline benchmark numbers with speculation off. Use speculation only if it passes P4 and P5.

### P8. Repeatable artifact

Emit one signed bundle:
- the P0 manifest and its hash;
- per-sample records (prompt hash, token IDs, logprobs, finish reason, backend log);
- the P2 uniqueness table;
- the P3 KL and divergence tables;
- the P4 TOST results;
- a one-command replay script.

Run the bundle twice, on two nodes, and require identical hashes for the deterministic profile.

## Claims for the Neon and Astra auditors to check

1. Every number marked **[S]** above, especially the NVFP4 Qwen3-4B figures, the "24× FP16" claim, Vosti and Detent, the SmoothQuant-style and Red Hat vendor claims, and all NVFP4 issue summaries.
2. Whether Liu et al. used real or simulated quantization kernels.
3. The vLLM batch-invariance hardware requirement, which differs between doc versions.
4. Whether vLLM PR #38083 actually fixes the DeepGEMM E8M0 accuracy loss.
5. Whether the E8M0 issue affects dense 1.5B–7B checkpoints. Only a 35B MoE was measured.
6. Everything about Lean 4. No quantization study was found.
7. Any claim about FlashAttention or cuDNN versus eager BF16 drift on B200. None was found.
8. All **(P)** thresholds, which are design choices.

## Blocked on me

- What `F01` and `F02-REC` are (base model, size, training precision, RL or SFT, tokenizer, chat template, intended decoding settings). I need these before any claim is specific to them.
- Whether the contract is bitwise determinism or statistical parity.
- The serving engine (vLLM or SGLang), the B200 count and TP layout.
- Whether I may open the full PDFs of the two papers WebFetch returned as binary: ICLR 2026 "Not All Bits Are Equal" and the NVIDIA QAD report.

## Changed

Nothing. I created no files, ran no GPU jobs and touched no repos. WebFetch cached two downloaded PDFs under the session's `tool-results` folder automatically. I did not write `TASKS.md` or use subagents, because the task was read-only web research. I checked the cited primary sources myself instead.

## Found

- **Strongest verified result:** 4-bit weight-only and good W8A8 are near-lossless on R1-Distill 7B. On 1.5B, the best 4-bit method still costs about 2 points, and naive SmoothQuant W8A8 costs 3.9. KV4 and W4A4 collapse on both sizes.
- **Hidden cost beyond accuracy:** quantization inflates CoT length and non-termination (V abstracts: Lotfi et al., Lian et al., Felicio).
- **B200-specific bug class:** scale-format and scale-handling errors on Blackwell (V for the DeepGEMM E8M0 issue). Large-model evidence only.
- **Biggest evidence hole:** no quantization study for Lean provers, and none for FP8 or NVFP4 on 1.5B–7B reasoning models.
- **Biggest practical risk:** BF16 determinism can be had (V), but a verified bitwise-deterministic FP8 or NVFP4 B200 path is not documented. Speculative decoding adds its own greedy divergence (V, but a tiny-model preprint).

| Area | Strongest evidence | Status | Open |
|---|---|---|---|
| 4-bit and 8-bit on 1.5B/7B reasoning, code | Liu et al. (COLM 2025) | V | Real vs simulated kernels |
| NVFP4 and MXFP4 small-model reasoning | Egiazarian, Cim, QAD abstracts | V (no small-model numbers) | Qwen3-4B numbers are S |
| Lean 4 | None found | U | Entire area |
| Batch non-determinism | Thinking Machines, Yuan et al. | V | B200 untested |
| Blackwell FP8 scale mismatch | vLLM #37804, #37618 | V | Dense small models, fix verification |
| Speculative-decoding divergence | vLLM docs, Vega-Fafnir | V | Real-size models, B200 |
| Protocol | My design | P | Thresholds need sign-off |

Sources:
- [Quantization Hurts Reasoning? (2504.04823)](https://arxiv.org/abs/2504.04823)
- [Lotfi et al. (2606.00206)](https://arxiv.org/abs/2606.00206)
- [Quantization Inflates Reasoning (2606.25519)](https://arxiv.org/abs/2606.25519)
- [How Compression Breaks Long CoT (2612.11997)](https://arxiv.org/abs/2612.11997)
- [Give Me BF16 or Give Me Death (2411.02355)](https://arxiv.org/abs/2411.02355)
- [Bridging the Gap for Microscaling FP4 (2509.23202)](https://arxiv.org/abs/2509.23202)
- [Diagnosing FP4 inference (2603.08747)](https://arxiv.org/abs/2603.08747)
- [NVFP4 QAD (2601.20088)](https://arxiv.org/abs/2601.20088)
- [Not All Bits Are Equal (2510.10964)](https://arxiv.org/abs/2510.10964)
- [vLLM FP8 KV-cache blog](https://vllm.ai/blog/2026-04-22-fp8-kvcache)
- [Thinking Machines: Defeating Nondeterminism](https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference/)
- [Yuan et al. (2506.09501)](https://arxiv.org/abs/2506.09501)
- [Vega-Fafnir (2611.27554)](https://arxiv.org/abs/2611.27554)
- [LLM-42 (2601.17768)](https://arxiv.org/abs/2601.17768)
- [Vosti (2609.38981)](https://arxiv.org/abs/2609.38981)
- [Detent (2611.10611)](https://arxiv.org/abs/2611.10611)
- [vLLM batch invariance docs](https://docs.vllm.ai/en/latest/features/batch_invariance/)
- [vLLM speculative decoding docs](https://docs.vllm.ai/en/latest/features/speculative_decoding/)
- [SGLang deterministic inference docs](https://docs.sglang.io/advanced_features/deterministic_inference.html)
- [vLLM #37804](https://github.com/vllm-project/vllm/issues/37804)
- [vLLM #37618](https://github.com/vllm-project/vllm/issues/37618)
- [vLLM #27433](https://github.com/vllm-project/vllm/issues/27433)
- [Rollout-Training Mismatch (OpenReview)](https://openreview.net/pdf/325f91538e61ba160793adc5029888c00d06fa7a.pdf)
- [Defeating the Training-Inference Mismatch via FP16 (2510.26788)](https://arxiv.org/abs/2510.26788)