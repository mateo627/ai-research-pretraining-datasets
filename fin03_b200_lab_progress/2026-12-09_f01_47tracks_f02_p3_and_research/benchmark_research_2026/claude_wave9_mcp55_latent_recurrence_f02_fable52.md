# Latent-depth / looped transformers vs explicit CoT (2024–2026): audit for F02-REC

**Bottom line for a 1.5B retrofit:** recurrence reliably beats a *parameter-matched* twin and usually loses to a *FLOP-matched* dense model. Post-hoc loops have paid off only at ≤~2B parameters, with full unfreezing and billions of tokens. Zero-shot looping and LoRA-only conversion give at most ~1–2 pp, mostly non-significant, and naive (undamped) repetition collapses. No paper retrofits Qwen2.5-1.5B itself; the closest evidence is Qwen3-1.7B, Qwen3.5-0.8B and Llama-3.2-1B.

**How to read the tags.** Every number came through a fetch-and-summarise tool on arXiv pages; I did not view raw tables, so treat all figures as needing a PDF re-check.
- **[F]** full-text HTML extracted (often truncated at 100k characters, so appendices may be missing).
- **[A]** abstract page only.
- **[S]** search snippet only.

## 1. Core architectures

| Model | ID | Size / design | Headline | Where it fails or regresses |
|---|---|---|---|---|
| Huginn-0125 [F] | [2502.05171](https://arxiv.org/abs/2502.05171) | 3.5B; (2,4,2) layers, h=5280; r̄=32 log-normal-Poisson; backprop through last 8 | r=32: GSM8K CoT 34.80/42.08, HumanEval 23.17 | r=1: GSM8K 0.00; only same-data baseline stops at 180B tokens |
| Ouro / LoopLM [F, v4; v6 HTML 404] | [2510.25741](https://arxiv.org/abs/2510.25741) | 1.4B (24L) and 2.6B (48L), whole stack tied, T=4, 7.7T tokens | 1.4B R4: GSM8K 78.92, MATH500 82.40, vs Qwen2.5-1.5B 60.73 / 17.60 (different data) | T>4 degrades: 2.6B-Thinking OlympiadBench 76.44 → 39.26 at T=8; T=8 training was unstable |
| UpLoop [F] | [2610.25004](https://arxiv.org/abs/2610.25004) | Qwen3-4B; layer-wise loops with gates, first/last 3 layers unlooped; full fine-tune, ~13B tokens | R=3: 20-benchmark average 51.90 → 58.07 | Ungated R=3 regresses HumanEval+ (62.20 vs 64.85); R=4 only +0.63 over R=3; no matched-compute baseline |
| InfiLoop [F] | [2610.11570](https://arxiv.org/abs/2610.11570) | 7M puzzle model, decayed attention residual over past loop states | Sudoku-Extreme 97.9%, ARC-AGI-2 13.6% pass@2 | No LLM experiments; re-implemented on Qwen3-1.7B by LoopRes it gives +0.7% |
| STARS [F, arXiv v1; PMLR PDF unreadable] | [2605.26733](https://arxiv.org/abs/2605.26733), [PMLR v306](https://proceedings.mlr.press/v306/yang26t.html) | Ouro-1.4B fine-tune; one-step JVP spectral-radius penalty (λ=0.1) plus random loop counts | 5-task math average at 4 loops 74.18 vs 70.46 (SFT); at 8 loops 65.55 vs 52.97 | Still drops 4→8 loops; ~2.04× training cost; nothing tested past 8 |
| Coconut [F] | [2412.06769](https://arxiv.org/abs/2412.06769) | GPT-2; hidden state fed back as next input | ProsQA 97.0 vs CoT 77.5 | GSM8K 34.1 vs CoT 42.9; gains shrink on Llama-3-8B (42.2 → 43.6) |
| Pause tokens [A] | [2310.02226](https://arxiv.org/abs/2310.02226) | 1B and 130M | 1B: +18% SQuAD EM, +1% GSM8K | Helps only if both pretrained and fine-tuned with pauses; in Coconut's table 16.4 on GSM8K (= no-CoT) |
| Mixture-of-Recursions [F] | [2507.10524](https://arxiv.org/abs/2507.10524) | 135M–1.7B; per-token routed depth | N_r=2 at equal FLOPs: NLL 2.7511 vs 2.7824 | N_r=3,4 worse NLL than vanilla; worse at 135M; no reasoning benchmarks |
| Looped Transformers (theory/toy) | Giannou [2301.13196](https://arxiv.org/abs/2301.13196) [A], Yang [2311.12424](https://arxiv.org/abs/2311.12424) [A], Fan [2409.15647](https://arxiv.org/abs/2409.15647) [F], Saunshi [2502.17416](https://arxiv.org/abs/2502.17416) [F] | Toy to 1.5B | See §2 | Saunshi: looped is worse on perplexity for every k |
| Universal Transformer / ACT [A] | [1807.03819](https://arxiv.org/abs/1807.03819), [1603.08983](https://arxiv.org/abs/1603.08983) | Tied layers plus per-position halting | +0.9 BLEU WMT14 En-De | ACT gave no large gain on character-level language modelling |

## 2. Benchmarks that separate latent depth R from token CoT

| Diagnostic | Result | Source |
|---|---|---|
| p-hop induction (p=16 / 32) | (1⊗6) loop 99.9 / 99.5; 6-layer 99.9 / 99.6; 1-layer 48.9 / 49.0 | Saunshi [F] |
| n-ary addition (n=32) | (1⊗12) 99.6; 12-layer 100.0; 2-layer 38.8 (best of 3 seeds) | Saunshi [F] |
| Length generalisation | Train ≤20: parity to 40+, addition to 30; needs the ground-truth step count in training | Fan [F, figures only] |
| 100-digit addition | Up to 99% after training on 20 digits, with recurrence plus input injection | [2405.17399](https://arxiv.org/abs/2405.17399) [A] |
| Modular-arithmetic trees (L=24) | (3⊗4) 92.2 vs 12-layer 34.8 (best of 3 seeds) | Ouro [F] |
| Regular languages, graph connectivity | Expressible at Θ(log n) depth; depth scaling cheaper than width or CoT steps | [2503.03961](https://arxiv.org/abs/2503.03961) [A] |
| Graph reachability | One-layer loop needs O(log D) steps vs O(D) continuous CoT (theory only) | Ouro [F] |
| CoT vs loop, formal | Loops win on deterministic parallel (DAG) tasks; stochastic CoT wins on approximate inference | [2505.19245](https://arxiv.org/abs/2505.19245) [A] |
| GSM8K, latent only | Huginn without CoT: 3.11 (r=4) → 4.93 (r=32), flat to r=256; with CoT 24.87/38.13 | [2507.02199](https://arxiv.org/abs/2507.02199) [F] |
| GSM8K, same data and tokens | 1.4B LoopLM 4 iterations 83.32 vs dense 1.4B 69.14 vs dense 3.9B 82.79 | [2610.00673](https://arxiv.org/abs/2610.00673) [F] |
| MATH, same data | LoopLM 63.80 vs dense 1.4B 54.10 vs dense 3.9B 64.54 | same |
| CRUXEval-O / -I, from scratch | LoopLM 16.60 / 21.21 vs dense 1.4B 6.15 / 4.61 vs dense 3.9B 18.48 / 21.80 | same |
| CRUXEval-O, retrofit | Looped Qwen3-1.7B 29.90 vs dense twin 30.48 (a regression, within noise) | same |
| CruxEval, UpLoop | 63.44 → 66.32 (R=2) → 65.75 (R=3) | UpLoop [F] |
| miniF2F / Lean | No looped-model evaluation found (one search only) | — |
| Shortest path | Not searched specifically; no result to report | — |

**Reading:** latent depth replaces *layers*, not *tokens*. Every LLM-scale win above is measured with explicit CoT still on. The one claimed exception is LOTUS, which says it matches explicit CoT at 3B with 2.5–6.9× lower thought latency ([2606.31779](https://arxiv.org/abs/2606.31779) [A]).

## 3. Retrofitting a dense ~1.5B model

| Approach | Evidence | Verdict |
|---|---|---|
| Zero-shot naive looping | Qwen3-0.6B, 4 undamped passes: −10.21 pp and LAMBADA perplexity ~13 → 1054; Qwen3-8B undamped MATH-500 54.0 vs 76.3 | Fails |
| Zero-shot damped looping (mid 4 layers) | Qwen3-1.7B +0.51 on a 16-task aggregate; Llama-3.2-1B MMLU −0.63, MMLU-Pro −1.36; window ≥6 layers negative, all 28 layers −27.73. Independent test: Qwen3-1.7B "small and mostly not significant" | ≤1 pp, multiple-choice only ([2605.23872](https://arxiv.org/abs/2605.23872), [2610.42030](https://arxiv.org/abs/2610.42030) [F]) |
| LoRA conversion | Qwen3-8B: within one point of its twin after conversion. Per-step rank-8 LoRA on Qwen3-1.7B collapses without a smoothed exit loss; rank-32 "adds little" | Weak. No paper tests frozen base + LoRA only on visits r>0 at ~1.5B |
| Full unfreeze, short budget (100M tokens) | Qwen3.5-0.8B: 44.2 → 48.3 vs twin; 45.1 → 48.0 vs best cheaper unlooped. 4B: 82.7 → 82.3; 9B: 86.5 → 85.9 | Works only at 0.8B |
| Full unfreeze, 60B tokens, scalar input mix | Qwen3-1.7B: GSM8K 66.64 → 70.96, MMLU-Pro 30.76 → 34.52; BoolQ and CRUXEval-O slightly down | Works; step 3 adds <0.001 nats over step 2 |
| Full unfreeze, ~50B tokens, drop layers, loop a block | Llama-3.2-1B, train mean 32: GSM8K 49.4 vs 37.1 twin. Train mean 4: r=2 36.2 (below twin), r=4 39.4 | Works at high R; marginal at R∈{2,4} ([2511.07384](https://arxiv.org/abs/2511.07384) [F]) |
| Loop residuals (LoopRes) | Qwen3-1.7B: SFT 43.2, SFT on 2× data 49.5, loop at 2× compute 55.8, 4× 57.8, 5× 56.7 | Strongest claim; no seeds, v3 dated 3 Dec 2026 ([2611.31094](https://arxiv.org/abs/2611.31094) [F]) |

Design choices:
- **Depth-indexed vs shared KV cache.** Sharing the last step's cache during decode is nearly free when depth was sampled in training: Ouro GSM8K 78.92 → 78.85, MATH-500 82.40 → 80.40. First-step sharing collapses in Ouro (18.73 GSM8K). Fixed-depth training breaks sharing: GSM8K 50.6 → 21.2 at 1.6B ([2610.06833](https://arxiv.org/abs/2610.06833) [F]). UpLoop: reusing loop 2's cache for loop 3 costs −0.03 average; reusing loop 1's for both costs −2.6. Prefill still needs per-step caches (Ouro: >10 GSM8K points).
- **Truncated vs full BPTT.** Sources conflict. Iso-depth scaling finds truncation to r/2 lowers the loop-equivalence exponent from 0.46 to 0.38, even though loss improves ([2604.21106](https://arxiv.org/abs/2604.21106) [F]). The fixed-point paper finds ≥4 backward steps match full BPTT within 1% perplexity at 400M. At R ≤ 4, full BPTT is affordable and avoids the question.
- **Contraction regularisers.** STARS (above); Parcae bounds the injection spectral norm ([2604.12946](https://arxiv.org/abs/2604.12946) [A]); gates in UpLoop cut the loop-2 update size from 1.19 to 0.47. Plain L2 between adjacent states gave "negligible benefits" in STARS.
- **Depth curriculum.** McLeish ramps mean recurrence as a staircase; UpLoop steps R=1 → 2 → 3 → 4 at steps 300 / 700 / 1,000. At 46–110M scale, including R=1 in the sampling range collapses gates to 0.1–0.5; sampling {2,3,4} was best ([2611.29704](https://arxiv.org/abs/2611.29704) [A]).
- **R=1 cost.** Loop-trained models are bad at R=1: McLeish TinyLlama 25.6 GSM8K vs 46.2 static; Huginn 0.00.

## 4. Compute-normalisation traps (R=1 vs 2 vs 4)

1. **R=1 of a looped checkpoint is not the non-recurrent baseline.** It is crippled (see above), so same-checkpoint R sweeps overstate the gain. Use an identically trained twin without the loop.
2. **Equal parameters ≠ equal FLOPs.** At ~equal inference FLOPs, dense 3.9B is ahead or level with 3-iteration 1.4B LoopLM on every benchmark; Qwen3-4B beats Looped Qwen3-1.7B by ~12 GSM8K points while the loop uses only 22% fewer FLOPs. Iso-depth: a 410M r=4 model matches a 580M dense one but trains at the cost of a 1B one.
3. **Equal candidates** (I read this as equal samples per problem). On Qwen3-1.7B, 4-sample self-consistency reaches 26.7 on AIME24 at 3.23× time, vs 13.3 for the loop at 2.43×.
4. **Termination confound.** Budget forcing alone lifts the 0.8B unlooped twin from 44 to 54, above the plain looped model at 48.
5. **Training-compute confound.** A 0.8B twin fine-tuned on 3× the tokens beats the 1× looped model (50.4 vs 48.6). LoopLM costs ~4× per-token training compute vs dense 1.4B.
6. **Tokens vs FLOPs.** LoopRes emits 15.1% fewer tokens at 2× per-token cost, so ~1.7× total compute.
7. **Wall-clock and memory.** A 1.25× layer count measured 1.18–1.26× latency, 0.77–0.80× throughput and 1.25–1.33× KV memory per token. Self-speculative decoding recovers 1.65–2.05×, but only relative to the looped model.
8. **Seeds and selection.** At 4B the sign flips across seeds; Saunshi and the Ouro synthetic tasks report best-of-3; mid-training mixtures contain benchmark train splits.

## 5. Verification flags for the auditors

- **All numbers:** extracted by a summarising fetch tool, not read from raw tables. Re-check against PDFs.
- **Ouro:** read from v4 HTML; v5 (Jul 2026) and v6 (Oct 2026) changes unverified. Internal inconsistencies between its Tables 7/8/10/11 (e.g. MMLU 67.35 vs 67.45).
- **STARS:** read from arXiv v1, assumed equal to the PMLR version. Its intro GSM8K claims (20.47% vs 8.26% drop) do not reproduce from its Table 2. It reports McLeish's Recurrent-Llama-3.2 at 13–15% GSM8K against McLeish's own 49.4 — probably an evaluation-protocol mismatch, unresolved.
- **UpLoop vs "No Free Loop":** conflict at 4B (+6.17 average vs no gain). Budgets differ (13B vs ≤0.5B tokens), and UpLoop does not state whether its baseline got the same SFT. Its SGLang speedup rows look internally inconsistent.
- **LoopRes:** its "Ouro" (−0.8%) and "InfiLoop" (+0.7%) baselines are modified re-implementations; "4B loop beats 8B SFT" contradicts trap 2 and is unreplicated.
- **Huginn:** learning rate stated as 5e-4 and 4e-5; OBQA 38.2 vs 38.80.
- **Abstract-only, numbers not checked:** LOTUS, Parcae, BeNice ([2610.31633](https://arxiv.org/abs/2610.31633)), loop-count schedules, Encode-Think-Decode ([2510.07358](https://arxiv.org/abs/2510.07358)), Relaxed Recursive ([2410.20672](https://arxiv.org/abs/2410.20672)), Painters ([2407.09298](https://arxiv.org/abs/2407.09298); its abstract does not mention layer repetition), pause tokens, UT, ACT, Abacus, CRUXEval, DEQ Jacobian regularisation ([2106.14342](https://arxiv.org/abs/2106.14342)).
- **Snippet-only:** LoopUS ([2605.11011](https://arxiv.org/abs/2605.11011)), DeepLoop (2607.13491), LoopSpec (2609.17184), adaptive looped (2609.35748), the 2026 survey's appendices ([2611.35712](https://arxiv.org/abs/2611.35712)).
- **Not found:** any looped-model result on miniF2F/Lean, shortest-path, or Qwen2.5-1.5B as a retrofit base.
