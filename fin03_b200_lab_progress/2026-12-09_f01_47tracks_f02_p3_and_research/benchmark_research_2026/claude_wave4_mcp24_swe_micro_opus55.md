# Decomposed SWE micro-benchmarks for 1.5B–7B models: research report

**Bottom line:** For a 1.5B model, repo-scale SWE-bench gives no usable signal. The number of solved tasks is smaller than the noise floor. Four task families do give clean, checkable signal at this scale:
- **Execution reasoning:** CRUXEval, the LiveCodeBench execution split, and REval.
- **Localization:** finding the right file or function from an issue (SWE-bench based, Loc-Bench), and finding the faulty method from a failing test (Defects4J).
- **Continuous test-generation metrics:** applicability (does the test patch apply) and change coverage (how much of the fix the tests execute). The binary fail-to-pass success rate stays near zero below 7B.
- **Program equivalence:** EquiBench.

Patch-discrimination data exists, but its class imbalance and contamination have to be handled before it can be scored.

Everything below is sourced from web search and paper/repo fetches. Items marked **[UNVERIFIED]** are for the Neon and Astra auditors. I created no files, so there is no TASKS.md (the brief forbade file writes).

---

## 1. Why full SWE-bench hits a floor at 1.5B

**The scores we do have for small models:**

| Evidence | Number | Source |
|---|---|---|
| Qwen2.5-Coder-7B-Instruct, OpenHands, zero-shot | 1.0% SWE-bench Lite | [SWE-Gym](https://arxiv.org/pdf/2412.21139) |
| Same model, SWE-bench Verified | 1.8% (taken from a later paper's table) | [2512.12216](https://arxiv.org/pdf/2512.12216) **[UNVERIFIED that this is SWE-Gym's own zero-shot row]** |
| Same 7B, MoatlessTools scaffold | 7.0% Lite, with a 56.3% empty-patch rate | SWE-Gym |
| SWT-bench Verified (test generation), base models | Llama-3.1-8B 0.23%, Qwen2.5-Coder-7B 1.15%, 14B 1.39% | [SWE-Tester](https://arxiv.org/html/2601.13713) |
| Mixtral 8x22B + SWE-Agent on SWT-bench Lite | 3.3% of patches apply, 0.7% success | [SWT-bench](https://arxiv.org/html/2406.12952v3) |
| **Any 1.5B model on SWE-bench** | **No published number found [UNVERIFIED]** | Searched SWE-Gym, SWE-Dev, SWE-smith, and agent surveys |

**Why this is noise, not a weak signal.** Take two checkpoints compared on separate samples (95% confidence, 80% power). The smallest difference you could reliably detect is about 2.8 × √(2p(1−p)/n):
- **SWE-bench Verified** (n = 500, p ≈ 1.8%): about 2.4 points. That is larger than the score itself.
- **SWT-bench Verified** (n = 433, p ≈ 1.15%): about 2.0 points, against a signal of 1.15.

A 7B model's score here is 5 to 9 solved tasks. A 1.5B model is extrapolated to land at 0 to 2 tasks, so every checkpoint ties.

The floor comes from three bottlenecks stacked together: tool use and patch formatting, localization, and the actual edit. The base 7B LocAgent model "performs poorly due to its limited tool-use capability" ([LocAgent](https://arxiv.org/html/2503.09089v1)). Splitting the task lets you measure each stage separately.

---

## 2. The sub-benchmarks

### 2a. Test generation and bug reproduction

| Benchmark | Size | Metrics | License | Small-model baselines |
|---|---|---|---|---|
| [SWT-bench](https://github.com/logic-star-ai/swt-bench) (NeurIPS'24) | Lite 276 / Verified 433 / Full 2,294 | Applicability W, success S (fail-to-pass, no new failures), F→X, coverage delta ΔC | MIT (repo) | 7B base → SFT: W 40.4→85.0, ΔC 3.2→21.3, S 1.15→8.31 ([SWE-Tester](https://arxiv.org/html/2601.13713)) |
| [TDD-Bench-Verified](https://github.com/IBM/TDD-Bench-Verified) (IBM) | 449, filtered from SWE-bench Verified | Fail-to-pass rate, change coverage, TDD score (formula **[UNVERIFIED]**) | Apache-2.0 | None at ≤7B found. GPT-4o zero-shot 18.7% ([e-Otter](https://arxiv.org/pdf/2508.06365)) |
| [TestGenEval](https://arxiv.org/html/2410.00752v1) (ICLR'25) | 1,210 file pairs; Lite 160 | All-pass@1, pass@1, coverage, mutation score; completion pass@1/5 | **[UNVERIFIED]**; artifact on figshare | CodeLlama-7B: pass 4.1, coverage 1.2. Llama-3.1-8B: 30.5 / 14.1 / mutation 6.8. Gemma-2-9B: 42.1 / 20.2 / 9.0 |
| "Spec-to-Test" | **No benchmark by this name exists.** Nearest: [Req2Test-Bench](https://arxiv.org/pdf/2610.36584) and [SpecGuardBench](https://arxiv.org/pdf/2610.16870) (2026) | — | **[UNVERIFIED]** | None found |

**How the two fail-to-pass checks differ.** TDD-Bench runs only the added or changed tests. SWT-bench runs the whole test files that contain them, so TDD-Bench should evaluate faster. On SWT-bench, the binary success rate S is at floor below 7B, but applicability and ΔC are continuous and move a lot after training. **Use them as the primary small-model metrics.**

### 2b. Fault localization

| Benchmark | Size | Metric | Small-model baselines |
|---|---|---|---|
| SWE-bench Lite localization (LocAgent setup) | 274 of 300 | File Acc@1/3/5, function Acc@5/10, counted only if *all* gold locations are found | Fine-tuned Qwen2.5-7B: file 70.8 / 84.7 / 88.3, function@10 71.5. Non-LLM floor: BM25 38.7, CodeRankEmbed 52.6 file@1 |
| [Loc-Bench](https://arxiv.org/html/2503.09089v1) | 660 (282 bugs, 203 features, 31 security, 144 performance) | File@5/10, function@10/15 | Fine-tuned 7B: file@5 79.2, function@10 51.9 |
| [MULocBench](https://arxiv.org/pdf/2509.25242) | — | Acc@5 | Best of any model ≤35.2 file, 22.0 function. Harder, low ceiling |
| Defects4J v2.0 (835 bugs), [FlexFL](https://arxiv.org/html/2411.10714v2) | 835 | Method-level Top-1/3/5 | Llama3-8B: 350 / 478 / 529 (41.9% Top-1). Qwen2-7B: 329 / 456 / 500. Ochiai (SBFL) 167 / 316 / 389 |
| Defects4J v1.0 (353), [AutoFL](https://arxiv.org/pdf/2308.05487) (FSE'24) | 353 | Top-k | AutoFL-Llama3-8B 105 Top-1, FlexFL-Llama3-8B 164, AutoFL-GPT-4 187 |
| Defects4J chunked, [2606.09956](https://arxiv.org/pdf/2606.09956) | — | Top-1/5 | PEFT Qwen3-1.7B: 16.3% Top-1, 39.5% Top-5. **Closest ≤2B data point; not standard method-level FL** |

- **"SWE-FL" and "Defects4J-FL" are not established benchmark names.** The literature uses SWE-bench Lite/Verified and Defects4J v1.2/2.0/3.0.1 directly ([2610.25826](https://arxiv.org/html/2610.25826)).
- **Scoring needs no execution.** Localization is scored by matching predicted files or methods against the gold patch.
- **Caveat on the two FlexFL 7–8B models:** they differ by 2.5 points on 835 bugs. The minimum detectable difference there is about 6.7 points (unpaired), so they cannot be ranked.

### 2c. Execution and semantic reasoning

| Benchmark | Size | Metric | License | Baselines at ≤7B |
|---|---|---|---|---|
| [CRUXEval](https://github.com/facebookresearch/cruxeval) | 800 functions (3–13 lines) | pass@1 / pass@5 for input prediction (I) and output prediction (O) | MIT (repo; data license implied, not stated) | See below |
| [LiveCodeBench](https://github.com/livecodebench/livecodebench) execution split | 479 samples from only 85 problems (May–Nov 2023) | `assert f(input) == pred` | Code MIT; data **[UNVERIFIED]** | DS-Coder-6.7B: 23.4 / 25.0 with chain-of-thought (CoT) |
| [REval](https://arxiv.org/html/2403.16437v2) (ICSE'25) | 3,152 items from HumanEval and ClassEval | Coverage acc/F1, program state, execution path, output, plus a consistency (IC) score | **[UNVERIFIED]** | StarCoder2-3B avg 37.3, Gemma-2B 29.3, Mistral-7B 48.0. Path prediction only 5–36% at ≤7B |
| [CodeMind](https://github.com/Intelligent-CAT-Lab/CodeMind) | Framework over 5 benchmarks | IER, SR, DSR tasks | **[UNVERIFIED]** | No ≤7B numbers extracted **[UNVERIFIED]** |

**CRUXEval with CoT across the Qwen2.5-Coder family** ([technical report](https://arxiv.org/html/2409.12186)):

| Model | 0.5B | 1.5B | 3B | 7B |
|---|---|---|---|---|
| Base, input / output | 35.2 / 23.0 | 43.8 / 34.6 | 46.5 / 43.8 | 56.5 / 56.0 |
| Instruct, input / output | 33.9 / 27.8 | 45.4 / 37.5 | 53.2 / 56.0 | 65.8 / 65.9 |

- **Output prediction steps up by 9–12 points at every size**, above the ~6.7-point detectable difference. This is the cleanest signal at 1.5B.
- Base input prediction gains only 2.7 points from 1.5B to 3B, which is not separable without a paired test.
- **Noise:** the CRUXEval authors give about 1.5% from the choice of 800 items and about 0.2% from decoding.
- **Formatting failure:** a greedy 0.5B run scored 1.0% because of output formatting ([2606.17648](https://arxiv.org/pdf/2606.17648)). The answer parser has to be robust.
- **Saturation risk:** adding Python execution traces in mid-training lifted an 8B model's output prediction from 44.6 to 73.9 (CWM, secondary source **[UNVERIFIED]**).

### 2d. Patch discrimination, equivalence and mutation

- **[PatchDiff](https://arxiv.org/abs/2503.15223)** (ICSE'26): this is a technique, not a benchmark.
  - It found tests that tell the generated and gold patches apart for 29.6% of plausible SWE-bench Verified patches.
  - Of 77 sampled, 28.6% were certainly incorrect. A later audit relabelled them as 22 incorrect, 4 correct and 51 uncertain ([2611.10837](https://arxiv.org/pdf/2611.10837)).
  - Artifact license **[UNVERIFIED]**.
- **[UTBoost](https://github.com/cuhk-shenzhen-se/utboost)** (ACL'25):
  - 36 SWE-bench instances had insufficient tests: 26 in Verified (5.2%) and 23 in Lite (7.7%).
  - Patches that passed but were wrong: 15.7% of 584 in Verified, 28.4% of 599 in Lite.
  - License **[UNVERIFIED]**.
- **Defects4J patch-correctness datasets:**

| Dataset | Size | Note |
|---|---|---|
| Lin et al. | 1,179 patches over 356 bugs | 646 of the 825 tool-generated patches are overfitting, so always answering "overfitting" scores **78%** |
| [CL4SE](https://arxiv.org/pdf/2602.23047) | 2,274 patches (1,169 overfitting / 1,105 correct) | Nearly balanced; preferred |
| [Invalidator](https://arxiv.org/pdf/2301.01113) | 1,028 patches | — |

  LLM4PatchCorrect reaches 84.4% accuracy ([ESEM'26](https://drops.dagstuhl.de/storage/00lipics/lipics-vol394-esem2026/LIPIcs.ESEM.2026.21/LIPIcs.ESEM.2026.21.pdf)). The model size behind that number is **[UNVERIFIED]**, and no ≤7B judge result was found.
- **[EquiBench](https://arxiv.org/html/2502.12466v1)** (EMNLP'25): 2,400 balanced pairs, so chance is 50%.
  - Llama-3.2-3B scores 50.7, i.e. chance.
  - Qwen2.5-7B scores 60.6 overall, but most of that comes from the variable-renaming category (80.8). Most models are near chance on the dead-code and CUDA categories.
  - Small models lean toward one answer: the Llama models and Qwen2.5-Coder lean toward "not equivalent", Mistral-7B toward "equivalent" ([2608.23061](https://arxiv.org/pdf/2608.23961)). Report balanced accuracy or MCC, not raw accuracy.
- **Mutant killing:** no standard benchmark for comparing small models was found. TestGenEval's mutation score is the closest. Mutation runs are capped at one hour per file, and 20% of files hit the cap. [MuTAP](https://arxiv.org/abs/2308.16557) uses HumanEval.

---

## 3. Contamination and evaluation speed on 30 CPU cores

### Contamination risk

| Risk | Benchmarks | Evidence |
|---|---|---|
| **Very high** | Anything derived from SWE-bench: SWT, TDD, TestGenEval, SWE-bench localization, UTBoost, PatchDiff | [SWE-Bench Illusion](https://arxiv.org/pdf/2506.12286): from the issue text alone, o3 names the buggy file 76% of the time on Verified, versus ≤53% on outside repos. 5-gram overlap is 35% versus 18%. **Issue-to-file localization on Verified is the most contaminated sub-task.** |
| **Very high** | Defects4J, BugsInPy | Data from 2014 to 2020. Patch-correctness work flags StarCoder-7B possibly having seen Defects4J ([2603.11262](https://arxiv.org/pdf/2603.11262)) |
| High | REval (HumanEval/ClassEval), CRUXEval (public since January 2024), LiveCodeBench execution split (2023 problems, so the "live" protection no longer applies) | — |
| Low (can be regenerated) | EquiBench pipelines (CSmith, TVM, Stoke), CRUXEval-style generators, Loc-Bench and MULocBench | Fresh items can be generated after a model's training cutoff |

### Wall-clock estimates for scoring only

These are my extrapolations, not measured. The SWE-bench harness guidance caps workers at min(0.75 × cores, 24), which is 22 workers on 30 cores.

| Suite | Estimate | Basis |
|---|---|---|
| CRUXEval, LiveCodeBench execution, EquiBench, all localization | Under 1–2 minutes | CRUXEval states "around a minute". EquiBench and localization need no execution at all |
| SWE-bench Lite harness | About 15–20 minutes | Measured at ~30 min on 16 cores / 12 workers ([docs](https://www.swebench.com/SWE-bench/reference/harness/)). Needs ≥120 GB disk |
| SWT-bench | Roughly 2× SWE-bench | Runs the tests before and after the gold patch, plus coverage tracking |
| TDD-Bench | Faster than SWT-bench | Runs only the added or changed tests |
| TestGenEval with mutation scoring | Worst case ~7 h (Lite) or ~55 h (full) | Up to one hour per file. Score coverage only, without mutation, during training |
| Agentic Defects4J localization | Minutes per bug | Java toolchain needed; the Java version is **[UNVERIFIED]** |

---

## 4. Proposed suite

These tiers are inferred from the baselines above.

1. **Signal from 1.5B up:**
   - CRUXEval output prediction plus input prediction, using freshly regenerated variants.
   - REval's coverage, state and output tasks.
   - The LiveCodeBench execution split, clustered by problem when computing error bars.
2. **Signal from 3B to 7B:** localization with context supplied up front, so tool-use failures don't mask the result.
   - Gold function list given, model ranks top-k.
   - Use Loc-Bench or fresh repos rather than SWE-bench Verified.
   - Add Defects4J method-level localization from a failing test.
3. **Signal at 7B:**
   - Applicability and change coverage on SWT-bench and TDD-Bench.
   - Coverage and pass@1 on TestGenEval Lite.
   - EquiBench's Python categories, scored by balanced accuracy.
4. **7B and up:**
   - Fail-to-pass success rate.
   - Balanced patch discrimination: gold patch versus a plausible but incorrect patch, using UTBoost and PatchDiff instances.

**Acceptance bar:**
- Each tier must rise strictly across Qwen2.5-Coder 0.5B → 1.5B → 3B → 7B.
- Each step must exceed the detectable difference under a paired bootstrap.
- CRUXEval output prediction already passes this bar. Input prediction from 1.5B to 3B and FlexFL 7B vs 8B do not.

---

## For the auditors: unverified items
- No 1.5B SWE-bench score exists. The "0% floor" is an extrapolation from 7B results of 1.0–1.8%.
- The 1.8% Verified figure for 7B comes from a secondary paper.
- Licenses not confirmed: TestGenEval, REval, CodeMind, AutoFL, UTBoost, PatchDiff, Loc-Bench, EquiBench data, LiveCodeBench data.
- BugsInPy's license conflicts between sources: issue #94 says there is none, while a third-party repo listed it as MIT in October 2026.
- Defects4J's MIT license is from secondary sources only.
- The model size behind LLM4PatchCorrect's 84.4% is unknown.
- The TDD-Bench score formula was not checked.
- The CWM 44.6 → 73.9 figure is from a search snippet only.
- SWE-Tester's Table 5 exactly duplicates Table 1.
- The Qwen2.5-Coder report describes CRUXEval-I backwards and gives conflicting LiveCodeBench numbers for 7B (37.6 in the text, 18.2 in the table).
- All 30-core runtimes are extrapolated.
- The idea that paired tests shrink the detectable difference 2–3× is my estimate.

**Where I looked:** arXiv HTML/PDF for 2406.12952, 2601.13713, 2401.03065, 2409.12186, 2410.00752, 2403.16437, 2411.10714, 2503.09089, 2502.12466, 2503.15223 and 2506.12286. GitHub READMEs for swt-bench, TDD-Bench-Verified, cruxeval and livecodebench. The swebench.com harness docs. The testgeneval.github.io site. Web searches for the rest, cited inline.

## Blocked on me
Nothing. Several licenses can only be settled by checking the repos' LICENSE files directly, which I could not fully do from web search.

## Changed
Nothing. The task was read-only: no files, repos, checkpoints or GPU jobs were touched.

## Found
- At 1.5B, SWE-bench and fail-to-pass success are noise. CRUXEval output prediction is the strongest scaling signal at that size.
- At 7B, the useful signals are applicability and change coverage on SWT-bench, and localization (fine-tuned 7B: 70.8% file@1 on SWE-bench Lite; Llama3-8B: 41.9% Top-1 on Defects4J).
- SWE-bench Verified localization and Defects4J are heavily contaminated. Benchmarks that can be regenerated (EquiBench- and CRUXEval-style) carry the least contamination risk.