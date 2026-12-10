# Lean 4 compact-prover ecosystem (1.5B–8B), 2025–2026: research report (Wave 8 · Sub #46)

**Bottom line:** no published pass@k number exists for any compact prover on Lean 4.34.x. Every open model in this class was trained and scored on Lean 4.9–4.15, so any Lean 4.34.1 figure has to be measured, not cited. On the old toolchains, the best open small-model results are OProver-8B (91.8% miniF2F-test, agentic pass@32), Pythagoras-Prover-4B (86.1%), Goedel-Prover-V2-8B (84.6% claimed, 79.4% in a third-party re-run) and Kimina-Prover-RL-1.7B (76.2–76.6%).

Tags: **[V]** read on the primary page this session; **[S]** search-snippet only; **[C]** my calculation; **[U]** not confirmed.

## 1. Compact provers and recipes

| Model | Source | Base / licence | Lean pin | miniF2F-test | Recipe |
|---|---|---|---|---|---|
| DeepSeek-Prover-V2-7B | [2504.21801](https://arxiv.org/abs/2504.21801), [card](https://huggingface.co/deepseek-ai/DeepSeek-Prover-V2-7B) | DeepSeek-Prover-V1.5-Base; custom Model Agreement, MIT code | 4.9.0-rc2 | CoT 58.6 / 75.6 / 79.9 / 82.0 at pass@1 / 32 / 1024 / 8192; non-CoT 55.5 / 68.0 / 73.2 / 75.0 [V] | Subgoal cold start from DeepSeek-V3, expert iteration, GRPO (256 problems × 32 samples, binary reward, early consistency reward), then distilled from 671B rollouts and RL'd again |
| Goedel-Prover-V2-8B | [2508.03613](https://arxiv.org/abs/2508.03613), [card](https://huggingface.co/Goedel-LM/Goedel-Prover-V2-8B) | Qwen3-8B; Apache-2.0 | 4.9.0-rc1 | 84.6 at pass@32, 87.9 at 1024, 90.2 at 8192; self-correction 86.7 at 32 [V] | SFT on DeepSeek-V2 outputs, scaffolded synthesis, hybrid GRPO (Dr.GRPO + DAPO parts, pass rate in (0, 0.75]), averaging with base weights, 2 repair rounds |
| Kimina-Prover-Distill-1.7B / 8B | [2504.11354](https://arxiv.org/abs/2504.11354), [blog](https://huggingface.co/blog/AI-MO/kimina-prover), [1.7B card](https://huggingface.co/AI-MO/Kimina-Prover-Distill-1.7B) | Qwen3; Apache-2.0 | Mathlib v4.15.0 | 1.7B: 46.7 at pass@1, 72.95–73.4 at 32. 8B: 61.1 at 1, 77.86–78.3 at 32 [V] | Distilled from the RL-trained 72B teacher; T=0.6, top-p 0.95, 8,096 max tokens |
| Kimina-Prover-RL-1.7B / 0.6B | [blog](https://huggingface.co/blog/AI-MO/kimina-prover-rl), [repo](https://github.com/project-numina/kimina-prover-rl/tree/main/recipe/kimina_prover_rl) | Distill checkpoints | [U] | 1.7B: 76.23 (table) or 76.63 (intro), 77.87 with one fix turn. 0.6B: 71.30 [V] | Dr.GRPO on verl, 256 × 8 rollouts per step, half the batch error-fix samples, 8×H100 for 48 h |
| STP | [2502.00212](https://arxiv.org/abs/2502.00212) | DeepSeek-Prover-V1.5-SFT | [U] | 61.2 at pass@128, 65.0 at 3200, 67.6 at 25,600 [V] | Conjecturer/prover self-play: 48 iterations, 3.6M conjectures, 51.3B tokens |
| BFS-Prover-V2-7B | [2509.06493](https://arxiv.org/abs/2509.06493), [card](https://huggingface.co/ByteDance-Seed/BFS-Prover-V2-7B) | Qwen2.5-Math-7B; Apache-2.0 | 4.10.0 + LeanDojo | 82.4, budget only "accumulative" [V] | Tactic-step expert iteration, about 10^7 searches per round, perplexity filtering, periodic retrain from base |
| OProver-8B | [2605.17283](https://arxiv.org/abs/2605.17283), [HF](https://huggingface.co/m-a-p/OProver-8B) | Qwen3-family [U]; weight licence [U] | 4.15.0 | 91.8; 87.7 without feedback; 86.2 without feedback or retrieval [V] | 65B-token continued pretraining, then 3 rounds of agentic rollouts, repair SFT and GSPO |
| Pythagoras-Prover-4B | [2606.12594](https://arxiv.org/abs/2606.12594), [HF](https://huggingface.co/Pythagoras-LM) | Qwen3-4B; licence [U] | 4.9.0-rc1 | 86.1 at pass@32, 88.1 at 1024, 89.8 at 2048 [V] | Curriculum LoRA SFT (8k context), GRPO ("modest gains"), then self-distillation on about 2M mutated statements |
| Leanabell-Prover-V2 | [2507.08649](https://arxiv.org/abs/2507.08649) | Post-trains Kimina-7B / DeepSeek-V2-7B | [U] | +3.2 / +2.0 at pass@128 [V] | Multi-turn verifier-feedback RL |

Older or non-compact systems:
- **BFS-Prover V1-7B** ([2502.03438](https://arxiv.org/abs/2502.03438)): 72.95% with a 2048×2×600 search budget [V].
- **InternLM2.5-StepProver** ([2410.15700](https://arxiv.org/abs/2410.15700)): critic-guided search lifts 59.4% to 65.9% after more than 20,000 CPU-days; the abstract does not name the benchmark [V].
- **Lean-STaR** ([2407.10040](https://arxiv.org/abs/2407.10040)): 43.4% to 46.3% at pass@64 [V].
- **Herald** ([2410.10878](https://arxiv.org/abs/2410.10878)): an autoformalization dataset and translator, 93.2% statement accuracy on miniF2F-test at pass@128 [V].
- **Aristotle** ([2510.01346](https://arxiv.org/abs/2510.01346)), **Seed-Prover** ([2507.23726](https://arxiv.org/abs/2507.23726)) and **Seed-Prover 1.5** ([2512.17260](https://arxiv.org/abs/2512.17260), 88% PutnamBench): no weights or code release is stated on the arXiv pages [V].

## 2. Benchmarks and contamination

| Benchmark | Size and pin | Contamination and validity notes |
|---|---|---|
| miniF2F (Kimina revision, `AI-MO/minif2f_test`) | 244 test / 244 valid | DeepSeek-V2 puts miniF2F-valid into curriculum training; STP trains on miniF2F-valid and ProofNet-valid [V] |
| [miniF2F-v2](https://arxiv.org/abs/2511.03108) ([repo](https://github.com/roozbeh-yz/miniF2F_v2)) | v2s and v2c variants; Lean pin [U] | Over half of v1 problems had formal/informal mismatches. v1-test → v2s → v2c: Goedel-V2 82.0 → 74.2 → 72.5; DeepSeek-V2-7B 73.4 → 68.1 → 64.4; Kimina-Distill-7B 65.2 → 59.0 → 57.0 (budget unstated) [V] |
| MiniF2F-ALF (Pythagoras paper) | 488 mutated statements | pass@32 drops: Pythagoras-4B 86.1 → 83.2; Goedel-V2-32B 88.1 → 83.6 [V] |
| [ProofNet-Verified](https://github.com/marcusm117/ProofNet-Verified) | 367 problems; Lean and Mathlib v4.34.0, plus a 4.28 archive; Apache-2.0 | 205/367 (55.9%) of original ProofNet and 103/367 of ProofNet# were flawed. Proofs are zipped to limit leakage; no prover scores published [V] |
| [PutnamBench](https://github.com/trishullab/PutnamBench) | 672 Lean problems now | Papers use denominators of 644, 658 or 672. Maintainers ask that no proofs be published [V]. Current leaderboard rows did not render [U] |
| [CombiBench](https://arxiv.org/abs/2505.03171) | 100 | DeepSeek-V2-7B CoT 7/100 at pass@16, with only 77 evaluated [V] |
| [FormalMATH](https://arxiv.org/abs/2505.02735) | 5,560 | DeepSeek-V2-7B: 22.41% on All and 51.76% on Lite at pass@32 [V] |
| ProverBench | 325 (15 AIME 24–25) | DeepSeek-V2-7B CoT 49.0% at pass@32 [V] |
| [FATE](https://arxiv.org/abs/2511.02872) | M 150, H 100, X 100; Lean 4.16.0 for M and H, 4.19.0 for X [S] | Best model 3% on FATE-H at pass@64 and 0% on FATE-X [V]. FATE-M originated in REAL-Prover with 141 problems [S] |
| Omni-MATH-Lean | Not found | No benchmark by this name. The only hit is a 300-problem Omni-MATH formalizer test in Goedel-V2: 228 vs 161 for Kimina's autoformalizer [V] |

Training-set overlap warnings:
- **[Lean Workbook](https://huggingface.co/datasets/internlm/Lean-Workbook)** (57,231 + 82,893 problems, Lean 4.8.0-rc1, Apache-2.0 [V]): an OpenReview submission reportedly found 37 miniF2F-test statements inside it [S]; OpenReview blocked my fetch.
- **[NuminaMath-LEAN](https://huggingface.co/datasets/AI-MO/NuminaMath-LEAN)** (104,155 rows, Mathlib v4.15.0, Apache-2.0 [V]): includes IMO, IMO-shortlist and USAMO problems, and the card has no overlap warning. Kimina reportedly applies a 13-gram filter and removes AMC12/AIME/IMO items [S].
- **Goedel-Pset** (1.64M statements autoformalized from Numina [V]): I found no documented benchmark filter.
- **STP's public dataset** contains ProofNet-valid variants, which DeepSeek-V2 inherits [V].
- **OProver** has no stated benchmark dedup, and its retrieval memory is built from these same public corpora [V].
- **Pythagoras** screens only miniF2F and PutnamBench, with five stages and no removal counts [V].
- **[Corpus-scale audit](https://arxiv.org/abs/2606.29493)** (ICML 2026): 4,833 findings and 398 mechanically certified defects across five Lean benchmarks [V].

## 3. Whole-proof vs tactic search on one B200 + 30 vCPUs + Lean 4.34.1

No source measures this configuration, so everything below is built from published component numbers.

Toolchain status:
- **Lean 4.34.1** (2026-09-24) is a three-fix runtime patch over 4.34.0; two of the fixes close kernel-soundness holes [V].
- **Tags:** REPL `v4.34.0` and Mathlib `v4.34.0` exist; I found no `v4.34.1` tag for either [V].
- **[Kimina Lean Server](https://github.com/project-numina/kimina-lean-server)** defaults to v4.26.0 and is rebuildable through `LEAN_SERVER_LEAN_VERSION` [V].
- **Pantograph** `main` showed v4.18.0 at the raw URL I fetched [V]; that may not be its active branch.

CPU side ([Kimina Lean Server paper](https://arxiv.org/abs/2504.21230), Lean 4.15, 9,419 clean human proofs):

| Cores | Time | Throughput [C] |
|---|---|---|
| 8 | 42:40 | ~3.7 proofs/s |
| 16 | 21:48 | ~7.2 proofs/s |
| 32 | 11:33 | ~13.6 proofs/s |
| 64 | 7:56 | ~19.8 proofs/s |

- Header caching is worth 1.94× [V].
- 30 vCPUs gives roughly 12 proofs/s at best [C]. Failing model outputs heavy in `nlinarith` will be several times slower, and 4.34 timings are unmeasured.

GPU side:
- The only B200 figure I found is 14,045 tok/s for Qwen2.5-Coder-7B, from a [Runpod post](https://www.runpod.io/blog/comparing-the-5090-to-the-4090-and-b200-how-does-it-stack-up) with unknown configuration [S]. Treat it as an optimistic assumption.
- DeepSeek-V2-7B averages 4,488.5 output tokens per sample in CoT mode and 442.6 in non-CoT [V].

Derived estimates [C]:
- **CoT whole-proof:** about 3 samples/s from the GPU against 12 proofs/s of verification, so it is GPU-bound to roughly balanced.
- **miniF2F pass@32 in CoT** (7,808 samples, 35M tokens): about 45–60 minutes. pass@1024 is about 22 GPU-hours.
- **Non-CoT whole-proof:** about 31 samples/s, so CPU-bound by 2.5× or more.
- **Tactic-step search:** CPU-starved. BFS-Prover V1's budget allows up to 2.46M expansions per theorem.

Compute-normalized points, from published tables:
- **DeepSeek-V2-7B:** CoT pass@32 (about 144k tokens, 75.6) beats non-CoT pass@1024 (about 453k tokens, 73.2). Below about 14k tokens, non-CoT pass@32 (68.0) wins [C].
- **Goedel-V2-8B:** self-correction at pass@32 (86.7) matches standard at pass@128–256, and at pass@1024 (89.3) matches standard at pass@4096. That is about 4× fewer samples for a 40k rather than 32k token cap [V/C].
- **Sampling saturates:** 32 → 8192 samples buys only +5.6 points for Goedel-V2-8B and +6.4 for DeepSeek-V2-7B [C].

## 4. Largest verified jumps at 1.5B–8B

| Technique | Delta (miniF2F-test) | Contamination caveat |
|---|---|---|
| Iterative agentic expert iteration with repair SFT and RL (OProver-8B) | 79.5 → 86.2 → 87.0 → 91.8 over 3 rounds | No benchmark dedup stated; retrieval memory |
| CoT distillation from a large RL teacher (DeepSeek-V2-7B) | +7.6 at pass@32 (68.0 → 75.6) | miniF2F-valid in the curriculum |
| Self-distillation on mutated statements (Pythagoras-4B) | +7.0 at pass@32 (79.10 → 86.07) | Data not Lean-verified (87.8% compile in a spot check); seed proofs from Goedel-V2-32B |
| Self-play conjecturing (STP) | +10.8 at pass@128 over its base; conjectures alone about +2–3 | Trains on miniF2F-valid and ProofNet-valid |
| Multi-round compiler feedback | OProver-8B +4.1; Kimina-1.7B +2.5; Goedel-V2-8B +2.1; Leanabell-V2 +2.0 to +3.2 at pass@128 | Inference-time, so clean if no retrieval |
| GRPO at small scale (Kimina-RL) | 1.7B +3.3; 0.6B +2.45, for 384 H100-hours | Training set is NuminaMath-LEAN-derived |
| Planner subgoal decomposition (BFS-V2) | +9.0, but only for 32B with Gemini 2.5 Pro | Not a small-model result |

Two cautions on RL:
- Goedel-V2 reports that RL raises pass@1 while plain pass@N plateaus, and Pythagoras calls its RL gains modest.
- DeepSeek-V2-7B learned to exploit a Lean 4.9.0 `apply?` bug; its 13 "extra" PutnamBench solves were fake. A binary reward needs a strict sorry/axiom check.

## 5. Verification flags for the Gemini 4 Neon and GPT-6.2 Astra auditors

1. **Goedel-V2-8B pass@32:** 84.6 (paper, GitHub) vs 83.0 (HF card) vs 79.4 (OProver re-run on Lean 4.15).
2. **Goedel-V2-32B PutnamBench:** 86 at pass@184 (abstract) vs pass@192 (card); 43 vs 44 at pass@32; an unexplained "64 at pass@64".
3. **Kimina:** 1.7B 72.95 (card) vs 73.4 (blog); 8B 77.86 vs 78.3; RL-1.7B 76.23 vs 76.63. The Preview paper names 1.5B/7B distills, later releases are 0.6B/1.7B/8B, and "70B" and "72B" are both used.
4. **OProver-8B:** 91.8 (paper) vs 91.2 (README [S]). The rounds-per-rollout for the main table is unstated, so its pass@32 is not comparable to single-shot pass@32. Corpus counts are internally inconsistent.
5. **DeepSeek-V2:** 49 Putnam solves in the abstract, 47 after corrections. In OProver's table the 7B gets 73.9, not 75.6.
6. **Pythagoras:** its Table 6 deltas contradict its own rows. The 32B drops more on ALF (4.8 [C]) than Goedel-32B (4.5). Model and data licences are unstated.
7. **miniF2F-v2:** the abstract gives both 36% and 40% for the v1 pipeline; the sampling budget for the repo table is unstated.
8. **Counts:** ProofNet# errors 99 vs 103 [S]; FATE-M 141 vs 150 [S]; BFS-Prover-V2-7B is listed as 8B params on its card.
9. **72.95% collision:** BFS-Prover V1 and Kimina-Distill-1.7B report the identical figure under completely different budgets.
10. **Not reached:** paper appendices beyond 100k characters (DeepSeek-V2 Appendix D, Goedel-V2 RL appendix, STP compute); PutnamBench live leaderboard; OpenReview PDF `EeDSMy5Ruj`; any Lean 4.34 prover score; a documented single-B200 vLLM benchmark.
11. **Third-party only:** [marin PR #11277](https://github.com/marin-community/marin/pull/11277) on loader-level benchmark filters [S].
