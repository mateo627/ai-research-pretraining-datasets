# Verified data flywheels, repetition limits and decontamination for 1.5B–7B provers (Wave 10 · Sub #61)

The headline finding: at 1.5B–8B, distillation and expert iteration on verified proofs move scores by tens of points, while RL on top adds only about +2–3 pass@32 and that gain shrinks at large sampling budgets. No paper I read publishes a controlled replay sweep for a prover, and none proves zero leakage.

**How to read the tags**
- **[P]** = read on the primary page (arXiv HTML or dataset/model card) by a fetch pass that returned verbatim quotes. I did not view the raw pages myself.
- **[S]** = search snippet or secondary source only.
- **[E]** = my inference or estimate.
- Figure-only values were unreadable and are listed as not found.

I could not resolve what `F01-EI2`, `F02-REC P3` and `F03` are: the T3 thread search returned nothing and the local repo was off-limits. Section 4 states the reading I assumed.

## 1. Verified flywheels: what each loop cost and bought

All scores are miniF2F-test unless noted.

| System | Size / base | Loop and data | Result | Licence |
|---|---|---|---|---|
| [DeepSeek-Prover-V1.5](https://arxiv.org/abs/2408.08152) | 7B | SFT: 9B tokens, 9,645k sequences, batch 2,048, lr 1e-4, ctx 4,096. GRPO: ~4.5k statements, 32 samples, batch 512, lr 5e-6, KL 0.02 | SFT→RL: 48.2→50.0 @32; 53.3→54.9 @3200; 57.4→60.2 @16×6400 [P] | deepseek-license |
| [Goedel-Prover](https://arxiv.org/abs/2502.07640) | 7B | Expert iteration, rounds 0–9, 16 samples/statement, one proof kept per statement, retrain from base, 1–2 epochs, lr 1e-4 or 5e-5. Final set 928.2K + 30.3K Lean Workbook + 104K Mathlib4 | 57.6 @32, 62.7 @3200. DPO 60.3 / 64.6. GRPO 60.5 / 63.1 [P] | model MIT; Pset has no licence field |
| [STP](https://arxiv.org/abs/2502.00212) (v4) | 7B | 48 iterations, 3.6M conjectures, 241M proofs, 51.3B tokens. Replay buffer of last 3 iterations, lr 5e-5, final retrain from base with ≤16 proofs/statement | 61.2 @128, 65.0 @3200, 67.6 @25,600. Without valid sets: 57.2 @128 [P] | MIT |
| [DeepSeek-Prover-V2-7B](https://arxiv.org/abs/2504.21801) | 7B, ctx 32K | SFT on the 671B model's RL rollouts, then GRPO (256 problems × 32 proofs per iteration, binary reward) | CoT: 58.6 @1, 75.6 @32, 79.9 @1024, 82.0 @8192. FormalMATH-Lite 51.76 @32 [P] | DeepSeek model licence (file not opened) |
| [Kimina Preview distills](https://arxiv.org/abs/2504.11354) | 1.5B / 7B | SFT only on 72B rollouts, 3 epochs, lr 2e-5 cosine | 1.5B: 42.6 @1, 56.2 @32. 7B: 52.5 @1, 63.1 @32 [P] | Apache-2.0 |
| [Kimina-Prover-RL](https://huggingface.co/blog/AI-MO/kimina-prover-rl) | 0.6B / 1.7B (Qwen3) | Dr.GRPO in verl, 256 samples × 8 rollouts per step, half error-fix samples, 24,418 prompts, 48 h on 8 H100 | 1.7B: 72.95→76.23 @32 (77.87 with one fix turn). 0.6B: 68.85→71.30 [P] | Apache-2.0 |
| [Goedel-Prover-V2-8B](https://arxiv.org/abs/2508.03613) | Qwen3-8B | Staged SFT (self-correction, scaffolded synthesis), then RL: 46K inputs, 1 epoch, 128 × 8, no KL, pass rate in (0, 0.75], then weight averaging with base | 84.6 @32, 86.7 with self-correction, 90.2 @8192 [P] | Apache-2.0 |
| [rStar-Math](https://arxiv.org/abs/2501.04519) | 1.5B–7B | 4 MCTS rounds over 747k problems, retrain from base each round, 2 epochs | Coverage 60.17→90.25%. 7B greedy MATH 69.6→78.4 [P] | not checked |
| [DeepScaleR](https://huggingface.co/agentica-org/DeepScaleR-1.5B-Preview) | 1.5B | GRPO, ~40K problems, context 8K→16K→24K | AIME24 28.8→43.1 [P]; 3,800 A100-hours [S] | MIT |
| [STILL-3](https://arxiv.org/abs/2503.04548) | 1.5B | lr 2e-6, batch 128, 8 rollouts, KL 1e-3 | AIME24 28.67→39.33 [P] | no licence tag |
| [Open-Reasoner-Zero](https://arxiv.org/abs/2503.24290) | 0.5B–32B, from base | PPO, GAE λ=γ=1, no KL, 128 prompts × 64 responses, 57k problems | AIME24: 1.5B 3.5, 7B 17.9, 32B 48.1 [P] | not checked |

**What this implies for 1.5B–8B [E]**
- **Distillation is the cheapest large lever.** A 1.7B student of a 72B teacher reaches 72.95 @32, above the 7B self-bootstrapped DeepSeek-Prover-V1.5-RL at 50.0.
- **RL adds about +2–3 @32 and less at large budgets.** Goedel's GRPO gave +3.0 @32 but only +0.4 @3200, and the paper says RL "may reduce output diversity". Its pass@16 plateaued after about 20 steps.
- **Prompt difficulty matters.** Goedel's best band was pass rate (0, 1/2]: 60.4 against 58.2 for (0, 1/4] and 59.2 for (0, 1].
- **Conjecturing is worth about +3 @128.** STP's retrain without conjectures scored 58.3 against 61.2.
- **Self-correction is worth about +2 @32** (Goedel-V2 8B: 84.6→86.7).
- **RL from a raw base is weak at small scale.** Open-Reasoner-Zero's 1.5B reaches 3.5 on AIME24; DeepScaleR's 1.5B, starting from a distilled model, reaches 43.1.
- **Two 2026 results** (fetch pass only, post-dating my training data):
  - [Pythagoras-Prover](https://arxiv.org/abs/2606.12594) 4B goes from 79.10 (SFT only) to 86.07 @32 with augmented formalisation data, and reports "RL yields only modest gains".
  - [daVinci-Prover](https://arxiv.org/abs/2611.16433) lifts Qwen3-8B from 73.4 to 85.3 with a 33.7B-token mid-training corpus.

## 2. Repetition and replay

**Repetition limits**
- [Muennighoff et al.](https://arxiv.org/abs/2305.16264): up to 4 epochs is nearly as good as unique data (8.7B model: 0.5% higher validation loss). [P]
- The fitted half-life is R_D* = 15.39 repetitions, about 16 epochs; beyond that returns "diminish extremely fast". [P]
- At 44 epochs the 8.7B model's downstream average fell from 26.2 to 18.3. [P]
- These are from-scratch pretraining runs on C4; applying them to fine-tuning on proofs is my inference. [E]
- Epochs used in practice [P]:
  - 1 epoch: STP.
  - 1–2 epochs: Goedel.
  - 2 epochs: rStar-Math, Pythagoras.
  - 3 epochs: Kimina distills, Qwen2.5-Math SFT.
  - 5 epochs: daVinci SFT.
- Controls on per-statement repetition [P]:
  - Goedel keeps one proof per statement.
  - STP weights examples by 1/(number of verified proofs), caps at 16 proofs, and dedups by exact match.

**Replay and mixture**

| Source | Finding | Tag |
|---|---|---|
| [Qwen2.5-Coder](https://arxiv.org/abs/2409.12186) Table 3 (7B) | Code:Text:Math 100:0:0 gives MATH 10.3, GSM8K 23.8, MMLU 42.8. 70:20:10 gives 33.2, 64.5, 62.9, at a cost of 1.5–2.0 points on the two code columns. 70:20:10 was chosen. | [P] |
| [Ibrahim et al.](https://arxiv.org/abs/2403.08763) | Strong shift: loss 2.34 with no replay, 1.97 at 1%, 1.75 at 25% (matches joint training). Weak shift: 5% suffices. 50% replay slows adaptation. Re-warm and re-decay the learning rate. | [P] |
| Same, 10B model | MMLU stayed lower with 5% replay than joint training (28.79 vs 37.78). | [P] |
| [SmolLM2](https://arxiv.org/abs/2502.02737) final stage | 58% web, 24% code, 14% math; aims to "stay close to the recommended 4–5 epoch threshold". | [P] |
| daVinci-Prover | 5.11B replay tokens in 33.7B, which is 15.2%. | [P] |
| Goedel-Prover Table 4 | Adding Mathlib4: ProofNet +2.3, miniF2F −2.5. | [P] |
| Kimina | Mixes informal math during RL to stop format collapse; batches 500 prior failures with 500 standard problems. | [P] |

No source gives an exact replay proportion that both prevents forgetting on code, math and general benchmarks and maximises proof gains. The defensible range is 15–30% non-Lean replay [E], bracketed by daVinci's 15.2%, Ibrahim's 25% and Qwen2.5-Coder's 30%.

## 3. Decontamination

**Published methods [P]**

| Method | Parameters | Source |
|---|---|---|
| Word n-gram | 10-gram against HumanEval, MBPP, GSM8K, MATH | Qwen2.5-Coder |
| n-gram plus LCS | 13-gram and longest-common-subsequence ratio > 0.6 | [Qwen2.5-Math](https://arxiv.org/abs/2409.12122), FineMath |
| n-gram plus source ban | 13-gram, and removal of all AMC12, AIME and IMO problems | Kimina |
| String match | Whitespace-stripped docstrings and solutions (HumanEval, MBPP, APPS, DS-1000, GSM8K) | [StarCoder2](https://arxiv.org/abs/2402.19173) |
| MinHash near-dedup | 5-grams, Jaccard 0.7 (StarCoder2); 2,048 hashes, 16 bands × 128 rows (OpenCoder) | StarCoder2, [OpenCoder](https://arxiv.org/abs/2411.04905) |
| Surface plus AST | Levenshtein and Dolos | [Riddell et al.](https://arxiv.org/abs/2403.04811) |
| Normalised Lean exact match | Strip comments and proof bodies, anonymise declaration name | daVinci-Prover |
| Five-stage Lean | MD5 of α-renamed statements; 10-gram NL / 5-gram Lean; embeddings (threshold not given); tree equivalence; proof skeletons | Pythagoras-Prover |
| Bidirectional equivalence | BEq+: deterministic, CPU-only, precision 98.0, recall 48.3 | [Poiroux et al.](https://arxiv.org/abs/2406.07222) |

**Why it matters [P]**
- Riddell: StarCoderBase scores 71.2 on MBPP problems it has seen and 33.8 on unseen ones.
- daVinci found 16 of 244 miniF2F problems in a corpus built from NuminaMath-LEAN, AoPS, Lean Workbook and Goedel data.
- Pythagoras' perturbed miniF2F costs current provers 2.9–4.8 points @32.

**Known leak channels [P]**
- DeepSeek-Prover-V1.5's SFT data includes miniF2F-valid and ProofNet-valid; STP trains on both.
- The STP public dataset contains "variants of the ProofNet-valid problems" (stated in the DeepSeek-Prover-V2 paper).
- [Lean Workbook](https://arxiv.org/abs/2406.03847)'s translator was trained on all of miniF2F and ProofNet, with no test filtering reported.
- [FormalMATH](https://arxiv.org/abs/2505.02735) draws 2,409 problems from Numina-Olympiad and 1,210 from Omni-math, so NuminaMath-derived training sets are a likely leak into it. The source counts are [P]; the leak risk is [E].
- [CRUXEval](https://arxiv.org/abs/2401.03065) functions were generated by Code Llama 34B and only exact-match decontaminated.
- [LiveCodeBench](https://arxiv.org/abs/2403.07974) is only clean for problems dated after your data cutoff.

**Benchmark hygiene [P]**
- [Faults in Our Formal Benchmarking](https://arxiv.org/abs/2606.29493): 4,833 findings across 13 variants, 398 with a certificate of unprovability or vacuity. 199 axiom hits are in ProverBench.
- A Lean bug before 4.20.0 let `apply?` report false success. DeepSeek-Prover-V2 retracted results over it.
- [miniF2F-Lean Revisited](https://arxiv.org/abs/2511.03108): 16 unprovable problems, and over 300 corrected statements.

**Pipeline I recommend [E]**

Zero leakage can only be claimed relative to a defined matcher, so each gate should log its hit count.
1. Ban sources outright: all miniF2F, ProofNet, PutnamBench and FormalMATH IDs, the AMC/AIME/IMO subsets, and the STP, Lean Workbook and valid-split data unless re-filtered.
2. Hash α-normalised Lean statements with the declaration name anonymised.
3. Run 13-gram plus LCS > 0.6 on informal text and 5-gram on Lean.
4. Run MinHash (5-gram, Jaccard 0.7) for near-duplicates.
5. Send embedding neighbours to manual or BEq+ confirmation. BEq+ is a confirmer, not a filter, given its 48.3% recall.
6. Match proof skeletons against benchmark proofs.
7. For code, remove entry-point names and 10-gram overlaps, and cut LiveCodeBench by date.
8. For private held-out Lean components, embed a canary string and run gates 2–6 in both directions.

## 4. Recipe for the next iterations on 1×B200

I assumed `F01-EI2` is a second expert-iteration round, `F02-REC P3` is phase 3 of a replay or recovery track, and `F03` is the RL or conjecturing stage. Everything here is [E] built on the [P] numbers above.

A B200 has about 180 GB usable memory [S: third-party, consistent with NVIDIA's 1,440 GB per 8-GPU DGX]. Kimina's 1.7B RL run cost about 384 H100-hours, so on one GPU scale the batch down. Lean verification on CPU will probably be the bottleneck: Goedel used 8,000 CPUs for 10 hours, and Kimina used 640 cores.

**F01-EI2**
- Sample 16–32 proofs per unsolved statement, and keep only statements with pass rate below 1/2.
- Cap at 4–16 distinct proofs per statement and weight by 1/count.
- Retrain from base on the cumulative set, 1–2 epochs at 7B (lr 5e-5 to 1e-4) or 3 epochs at 1.5B (lr 2e-5 cosine).
- Keep any proof under 4 effective exposures.
- Compare paired per-problem results; with 244 problems the sampling error is about 3 points.

**F02-REC P3**
- Mix about 70–80% Lean with 20–30% replay (code, informal math, general text).
- Sweep 10%, 20% and 30%.
- Re-warm the learning rate over 1% of steps and re-decay.
- Track HumanEval+, a post-cutoff LiveCodeBench slice, CRUXEval, MATH and MMLU against the pre-F01 baseline.

**F03**
- Use GRPO or Dr.GRPO with a binary Lean reward: 8 rollouts, lr 2e-6 to 5e-6, KL 0 to 0.02.
- Draw prompts with pass rate in (0, 0.5], and make half of them one-turn error-fix samples.
- Stop within 20–90 steps, then average weights with the pre-RL checkpoint (Goedel-V2 swept α over 0.6–0.9).
- Evaluate at pass@1024 as well as pass@32.
- Add STP-style conjecturing only if the unsolved pool stalls.
- Guard against format collapse as Kimina does: require a tactic block, and drop negative-gradient samples with probability 0.5.
- Verify on Lean 4.20 or later, check `#print axioms`, and ban `native_decide`, `sorry` and `admit`.

**Contamination-safe curves**
- At every checkpoint, plot the pinned public benchmark, a perturbed variant, the private held-out set and the retention panel.
- A public-minus-perturbed gap above about 5 points is a leak signal.

## 5. Verification flags for the Gemini 4 Neon and GPT-6.2 Astra auditors

1. **STP totals differ by version.** v4 says 48 iterations, 241M proofs, 51.3B tokens, 28.5% of Lean Workbook; a snippet of an earlier version says ~120M proofs and 26.3%. The brief's "19.8B tokens" was not found anywhere. The model card gives 61.7 @3200; the paper gives 65.0.
2. **DeepSeek-Prover-V2.** 88.9% is the 671B model; the 7B maximum is 82.0. PutnamBench is 47 in v2 (the card still says 49). Appendix D on miniF2F revisions was not read.
3. **Goedel-Prover.** "8 iterations" in the text against rounds 0–9 in Table 8. The problem set is 1.64M, 1.73M or 1.78M depending on source. Card and paper differ on DPO and GRPO numbers, and Table 10 (62K) conflicts with Appendix E.2 (80K).
4. **Goedel-Prover-V2.** Only v1 exists on arXiv; the ICLR version was not read. The 8B card says 83.0, the paper 84.6. PutnamBench is 43 or 44. α is defined two ways and the final value is not given. There is no numeric component ablation.
5. **Kimina.** 1.7B RL is 76.23 in the table and 76.63 on the card. Distill 1.7B is 72.95 on the card and 73.4 in the blog. The paper fixed eight miniF2F problems, not five. The RL learning rate, KL and total steps are not given.
6. **Qwen2.5-Coder.** 5.2T against 5.5T tokens. The middle mixture row is 85:10:5 in prose and 85/15/5 in the table. The 100:0:0 average (31.3) does not equal the mean of its row (about 37.3).
7. **Cross-paper conflict.** rStar-Math lists Qwen2.5-Math-1.5B-Instruct at 60.0 on MATH; Qwen's own report says 75.8.
8. **DeepScaleR.** The 3,800 A100-hours and $4,500 come from a Notion page that would not render, confirmed only by snippet and a secondary paper. The card's stage numbers are internally inconsistent.
9. **Open-Reasoner-Zero.** The 129k figure was not found; v2 says 57k. Step counts are figure-only.
10. **STILL-3.** Paper says 5 samples per question, card says 64. The RL algorithm is not named.
11. **Muennighoff.** No 40-epoch claim exists. Transfer to fine-tuning is my inference.
12. **miniF2F-Lean Revisited.** Per-category counts (Appendix H) were not read. The abstract's 40% and Table 1's 49.2 were not reconciled.
13. **2026 papers.** daVinci (2611.16433), Pythagoras (2606.12594) and Faults (2606.29493) were read by fetch pass only; confirm IDs independently. Pythagoras says both 2M and 22M for its corpus, and evaluates on Lean 4.9.0-rc1, inside the buggy range.
14. **Licences not confirmed.** miniF2F, ProofNet, PutnamBench, rStar-Math and Open-Reasoner-Zero were not checked. Goedel-Pset and Lean-workbook-proofs show no licence field. LiveCodeBench shows "cc" with no variant.
15. **Everything in section 4** and the replay range in section 2 are my recommendations, not published results.

## Blocked on me
- What `F01-EI2`, `F02-REC P3` and `F03` actually are (model size, current data, current scores), so section 4 can be fitted to them.

## Changed
- Nothing. No files, repos, checkpoints or GPU were touched.

## Found
- Distillation and expert iteration dominate at this scale; RL is a +2–3 point polish that fades at large budgets.
- There is no published replay sweep for provers; 15–30% is an inferred range.
- Several popular training sets carry benchmark-adjacent data (Lean Workbook, STP, NuminaMath against FormalMATH).