I've finished the source sweep and am writing up the report now.

# Report: long-context code comprehension and multi-turn debugging benchmarks for 1.5B–7B models and `F02-REC`

**Bottom line:**
- **No published 1.5B scores.** I found no published RepoQA, LongBench v2 code-repo, or SWE-QA score for any model between 1B and 3B, so whether 1.5B models show context rot on code navigation is unmeasured in public sources. You would have to produce that evidence yourself.
- **The no-Docker core is RepoQA + RULER + MRCR/GraphWalks + LiveCodeBench.** RepoQA already shows strong separation among ≤7B models, from 2.2 to 62.8.
- **None of the benchmarks measures 1→2→4-turn feedback use with loop detection.** It has to be built on top of existing data (design in §3).

The brief asked me to escalate the task beyond a list. I did it on two axes: a short list of benchmarks you can actually run (§4), and a test design for depth-indexed KV caching that separates KV-sharing failures from position-extrapolation failures (§5). Everything not confirmed from a primary source is tagged **[UNVERIFIED]**.

---

## 1. Long-context codebase and reasoning benchmarks

| Benchmark | Task and metric | Size / length | License | Contamination | Runs without Docker? |
|---|---|---|---|---|---|
| **[RepoQA](https://arxiv.org/html/2406.06025)** (EvalPlus) | Search-Needle-Function: retrieve a function from a description that doesn't name it. Pass = the output is the closest function (tree-sitter, BLEU) **and** similarity ≥ 0.8 | 500 tests = 5 languages × 10 repos × 10 needles; 16K-token context; needle depth 10–100% | Code [Apache-2.0](https://github.com/evalplus/repoqa); the dataset itself has no separate license stated | **High**: popular permissive repos, descriptions written by GPT-4-Turbo | **Yes**: pip, vLLM/HF backends, nothing executed |
| **[LongBench v2](https://arxiv.org/html/2412.15204)** "Code repo understanding" | 4-way multiple choice, accuracy (random = 25%) | **Only 50 items**, median 167K words; experts score 44% | Repo [MIT](https://github.com/THUDM/LongBench); data license **[UNVERIFIED]** | **Measured**: the authors say models score well *without context* on this task, likely because they've seen the repos | Yes |
| **[RULER](https://github.com/NVIDIA/RULER)** | 13 synthetic tasks (NIAH ×8, variable tracking, CWE/FWE, QA ×2). Effective length = longest context scoring above a threshold | Any length you configure | Apache-2.0 | Low (generated fresh) | Yes for generation and scoring. Whether the repo *requires* its Docker image is **[UNVERIFIED]** |
| **[NoLiMa](https://arxiv.org/html/2502.05167v3)** | Needle with little word overlap with the question. Effective length = longest context keeping ≥ 85% of the base score | 1K–128K | **Adobe Research License: non-commercial research only** ([LICENSE](https://github.com/adobe-research/NoLiMa/blob/main/LICENSE)) | Low | Yes |
| **[BABILong](https://arxiv.org/html/2406.10149v2)** | bAbI facts hidden in PG-19 text, 10 tasks, accuracy | 13 length splits up to ≥1M | Code [Apache-2.0](https://github.com/booydar/babilong); sources are PG-19 (Apache) and bAbI (BSD); generated dataset license **[UNVERIFIED]** | Low to medium (bAbI is well known) | Yes |
| **[OpenAI-MRCR](https://huggingface.co/datasets/openai/mrcr)** | Reproduce the i-th of 2, 4 or 8 identical requests in a long conversation | 2.4K rows, 100 per length bin, 4K–1M+ | MIT | Medium: public set, so keep a freshly generated held-out set | Yes |
| **[GraphWalks](https://huggingface.co/datasets/openai/graphwalks)** | Return nodes at exact BFS depth k, or a node's parents, from a list of edges | 1.15K rows | MIT | Medium (same reason) | Yes |
| **[Michelangelo](https://www.researchgate.net/publication/384155252_Michelangelo_Long_Context_Evaluations_Beyond_Haystacks_via_Latent_Structure_Queries)** | Latent List (tracks list state through a stream of code-like instructions), MRCR, IDK | Up to 1M | Whether the data is public is **[UNVERIFIED]**; I found no release | Low by design | n/a |
| **[Long Code Arena](https://arxiv.org/pdf/2406.11612)** | 6 tasks: library-based codegen, CI build repair, project-level completion, commit messages, bug localization, module summarization | Varies | Datasets Apache-2.0 (I checked one card only), baselines [MIT](https://github.com/JetBrains-Research/lca-baselines) | Medium (permissive GitHub repos) | Mixed: completion, localization and summarization yes; CI repair needs GitHub Actions |
| **[SWE-QA](https://arxiv.org/pdf/2509.14635)** | Open-ended repo questions. An LLM judge scores 5 dimensions to 0–100 (Pass ≥ 70) | 720 questions, 15 Python repos (SWE-bench), 3.4M lines of code | Apache-2.0 per a third-party tracker, **[UNVERIFIED]** in the repo itself | **High**: Django, Flask etc. are heavily represented in pretraining | Yes, but needs repo clones and a judge model (cost, judge bias) |
| **[InfiniteBench Code.Debug](https://arxiv.org/html/2402.13718v3)** | Multiple choice: which function contains the crashing bug | 394 items, about 115K tokens | Repo license **[UNVERIFIED]** | Medium | Yes |
| **[LongCodeBench](https://arxiv.org/abs/2505.07897)** (addition) | LongCodeQA (multiple choice) + LongSWE-Bench (patches) | 1,043 items, 32K–1M | **[UNVERIFIED]** | Medium | QA yes; SWE part needs SWE-bench Docker |

### 1a. Scores for ≤8B models that I could confirm

**RepoQA SNF, 16K context, threshold 0.8** (paper Table, [arXiv 2406.06025](https://arxiv.org/html/2406.06025)):

| Model | Average | Python | C++ | Java | TypeScript | Rust |
|---|---|---|---|---|---|---|
| CodeQwen1.5-7B-Chat | **62.8** | 69 | 47 | 74 | 67 | 56 |
| Mistral-7B-Instruct-v0.3 | 62.0 | 61 | 56 | 61 | 80 | 51 |
| Llama-3-8B-Instruct | 53.6 | 54 | 48 | 53 | 62 | 51 |
| Mistral-7B-v0.2 | 47.4 | | | | | |
| Phi-3-small-128k | 39.6 | | | | | |
| CodeLlama-7B-Instruct | 28.2 | | | | | |
| Magicoder-S-DS-6.7B | 23.2 | | | | | |
| Phi-3-mini-128k (3.8B) | 22.4 | | | | | |
| Mistral-7B-v0.1 | 11.0 | | | | | |
| deepseek-coder-6.7b-instruct | 10.6 | | | | | |
| Qwen1.5-7B-Chat | 2.8 | | | | | |
| codegemma-7b-it | **2.2** | | | | | |

- At the top, Claude-3-Opus, Gemini-1.5-Pro and GPT-4o all score 90.6.
- Same parameter count, a 60-point spread: this benchmark separates small models strongly.
- Removing comments *raised* scores for most models (gpt-4-turbo 76.4 → 92.6; Llama-3-8B 53.6 → 56.2). Gemini-1.5-Flash fell from 90.0 to 54.2 because it started "continuing to count line numbers" in the padding.
- **The paper reports no per-depth breakdown, even though needles are placed at 10–100%.** To see context rot by depth you must re-score the released per-sample outputs.
- **Not found:** no RepoQA numbers for Qwen2.5-Coder-1.5B or 7B anywhere I searched.
- **Conflict to resolve:** the project page says context is counted with the CodeLlama tokenizer; the README says the DeepSeekCoder tokenizer.

**LongBench v2** ([paper](https://arxiv.org/html/2412.15204)):
- Overall, zero-shot / with CoT: Qwen2.5-7B-Instruct 27.0 / 29.8; Llama-3.1-8B-Instruct 30.0 / 30.4.
- Code-repo slice, with context / without context: Llama-3.1-8B 32.0 / 22.0; GLM-4-9B **28.0 / 34.0** (better *without* the code).
- **The 50-item slice cannot rank small models.** The binomial 95% confidence interval is about ±12 points around 30%, so a 1.5B vs 7B comparison is noise.
- The Qwen2.5-7B with-YaRN row reads 30.0 / 35.6 in one extraction and differently in another snippet. **[UNVERIFIED]**: re-read Table 4 directly.

**RULER, Qwen2.5-7B-Instruct, 4K→128K** ([Qwen2.5-1M report, Table 4](https://arxiv.org/html/2501.15383v1)):

| Setting | 4K | 8K | 16K | 32K | 64K | 128K |
|---|---|---|---|---|---|---|
| Plain RoPE | 96.7 | 95.1 | 93.7 | 89.4 | **74.5** | **31.4** |
| DCA + YaRN | 96.7 | 95.1 | 93.7 | 89.4 | 82.3 | 55.1 |
| Qwen2.5-7B-Instruct-1M | | | | | 90.4 | 84.4 |

- Llama-3.1-8B: claims 128K, effective length 32K; scores 95.5 → 77.0 ([Jamba-1.5 paper, citing the RULER repo](https://arxiv.org/pdf/2408.12570)).
- On Llama-3.1-8B, the frequent-word-extraction task collapses: 89.6 → 50.4 → 9.5 at 16K/32K/64K ([Double-P](https://arxiv.org/pdf/2602.05191)).

**NoLiMa:** Llama-3.1-8B has base 76.7 and an **effective length of 1K**. GPT-4o-mini is below 1K. 11 of 13 models score half or less of their base at 32K ([paper](https://arxiv.org/html/2502.05167v3)).

**InfiniteBench Code.Debug:**
- Yi-6B-200K scored 9.14 and ChatGLM3-6B-128K 7.36 in the official results. **Both are below the 25% random rate**, which means they failed the answer format rather than the reasoning.
- LOOM-Eval re-ran ChatGLM3 and got **28.05** ([LOOM](https://loom-scope.readthedocs.io/en/latest/benchmarks/Retrieve/InfiniteBench.html)). For small models, how answers are parsed dominates the score.
- GPT-4's official score is 37.06 (ACL version) or 39.59 (arXiv v3).

**LongCodeU (ACL 2025):** sharp drops past 32K for all 9 models, including Qwen2.5-Coder. The exact Qwen numbers are **[UNVERIFIED]**; I only saw a secondary summary ([arXiv 2503.04359](https://arxiv.org/abs/2503.04359)).

**Context rot in general:** [Chroma's report](https://www.trychroma.com/research/context-rot) tested 18 models and all degraded with input length, even on trivial copying tasks. The worst cases were needles with low similarity to the question and added distractors. No model under 7B was in that set **[UNVERIFIED for whether any small Qwen3 was included]**.

---

## 2. Interactive and multi-turn debugging / repair benchmarks

| Benchmark | Protocol and metric | Size | License | Contamination | Runs without Docker? | Small-model evidence |
|---|---|---|---|---|---|---|
| **[DebugBench](https://arxiv.org/pdf/2401.04621)** | Single-shot fix; pass rate on **hidden LeetCode tests** | 4,253 items (C++ 1,438 / Java 1,401 / Py 1,414); 4 bug categories, 18 subtypes | [Apache-2.0](https://huggingface.co/datasets/Rtian/DebugBench), but the source code comes from LeetCode | Post-July-2022 cutoff no longer protects any 2024+ model; the hidden tests partly mitigate this | **Needs the LeetCode online judge** (account, network, rate limits, terms of service). This is a practical blocker | Open models far below GPT-4 (75.0%) ([2409.03031](https://arxiv.org/pdf/2409.03031)) |
| **[InterCode](https://arxiv.org/html/2306.14898v3)** | Multi-turn: code is the action, execution output the observation; success rate | Bash 200, SQL 1,034, Python 117 (MBPP), plus CTF and SWE | Code [MIT](https://github.com/princeton-nlp/intercode); NL2Bash data is GPLv3 | Medium (Spider and MBPP are old) | **No: Docker required** | Vicuna-13B: SQL 2.6 → 6.3, Bash 16.0 → 24.5 over 10 turns. Paper: models "repeat earlier actions"; scores plateau |
| **"CodeDebug"**: no benchmark by exactly that name. Read as **[DebugEval](https://arxiv.org/html/2408.05006v1)** and/or InfiniteBench Code.Debug **[name ambiguity flagged]** | DebugEval: 4 tasks (localization, bug identification, code review/recognition, repair) | Size **[UNVERIFIED]** | **[UNVERIFIED]** | | Multiple-choice parts yes; repair **[UNVERIFIED]** | 7B models are weak; COAST fine-tuning brings 7B to about GPT-3.5 level, but repair improves only slightly |
| **[RepairBench](https://arxiv.org/abs/2409.18952)** | Execution-based plus AST match to the human fix | Defects4J (484 used) + GitBug-Java (90) | **[UNVERIFIED]** | Defects4J high; GitBug-Java covers 2023 bugs, so it is now before most models' cutoffs | Defects4J needs JDK + the defects4j framework. Whether GitBug-Java needs Docker is **[UNVERIFIED]** | Frontier models only. The [leaderboard appears stale since Oct 2025](https://github.com/ASSERT-KTH/repairbench) |
| **[LiveCodeBench self-repair](https://arxiv.org/html/2403.07974)** | **One repair step only.** Pass@1 counts success on the first try *or* after the repair | Problems filtered by time window | Paper CC-BY-4.0; code license **[UNVERIFIED]** | **Lowest of this group**: pick problems released after the model's cutoff | Yes (local Python execution) | Repair correlates 0.98 with generation. GPT-4-Turbo 24.5 → 36.9; Gemini-Pro 8.5 → 9.4 |
| **[ConvCodeWorld / ConvCodeBench](https://arxiv.org/pdf/2502.19852)** | 9 feedback mixes (compiler, partial/full tests, novice/expert verbal); Pass@1, MRR, Recall | BigCodeBench-based | **[UNVERIFIED]** | Medium | Execution required; the static ConvCodeBench logs avoid the GPT-4o cost (Spearman 0.82–0.99 against the live version) | **DeepSeek-Coder-6.7B and Llama-3.1-8B with expert feedback beat GPT-4o single-turn.** Qwen1.5-32B got worse with execution feedback (distracted) |
| **[FeedbackEval](https://arxiv.org/html/2504.06939)** | Repair@k over 3 iterations, 5 feedback types | 572 tasks | **[UNVERIFIED]** | Medium | **[UNVERIFIED]** | Gains "stabilize after two to three iterations" |
| **[debug-gym](https://arxiv.org/html/2503.21557v1)** | Agent with pdb tools | Mini-nightmare, SWE-bench | MIT **[UNVERIFIED]** | | Mini-nightmare likely; SWE-bench needs Docker | Giving pdb to weaker models from the start *hurt* performance |

**"Multi-turn EvalPlus" does not exist as a released benchmark. I found no such artifact.** The closest published protocols:
- **RLEF** ([2410.02089](https://arxiv.org/pdf/2410.02089)): instruct models "frequently output the same code solution despite inline feedback." This is the looping behaviour you asked about.
- **"What Makes LLMs Reason in Multi-Turn Code Gen"** ([2410.08105](https://arxiv.org/html/2410.08105v2), ICLR 2025, on CodeContests): at a fixed sample budget, multi-turn can **lose** to single-turn. Detailed feedback makes consecutive attempts too similar; simple pass/fail feedback is often enough.
- **"Is Self-Repair a Silver Bullet?"** ([2306.09896](https://arxiv.org/html/2306.09896v5)): the bottleneck is the quality of the feedback the model writes about its own code, not its ability to act on feedback.
- **Murphy** ([2511.07833](https://arxiv.org/html/2511.07833)): Qwen3-1.7B/4B and OLMo-2-7B, evaluated at Iter-1/3/5 on HumanEval, MBPP and LCB-v6. The closest existing work to a 1→2→4-turn protocol at your sizes.
- **μCode** ([2502.20380](https://arxiv.org/abs/2502.20380)): 1B and 8B models.

---

## 3. Proposed protocol: 1→2→4-turn feedback use with loop detection

This is my design, not a published benchmark.

- **Data:** HumanEval+/MBPP+ and post-cutoff LiveCodeBench problems.
- **Feedback channel:** only the *base* tests (or LCB public tests) are shown to the model, as a traceback plus the failing test.
- **Judge:** the hidden *plus* or private tests. This stops "repair" from meaning overfitting to the visible tests.

Report per turn t ∈ {1, 2, 4}:

1. **pass@1 after turn t**, plus the **marginal fixes per turn** (Δ from t-1 to t). FeedbackEval and InterCode predict a plateau by turn 2–3.
2. **Identical-resubmission rate:** the share of turns where the code is unchanged after formatting/AST normalization. Once a failure is confirmed, resubmitting the same program can never fix it. This is the direct loop metric (RLEF; [MDPI 2026](https://www.mdpi.com/2673-2688/7/10/392)).
3. **Near-duplicate rate:** normalized edit distance below a threshold, to catch cycling between two wrong versions.
4. **Compute-matched baseline:** independent resampling with the same token budget. Multi-turn only counts as a win if it beats this (per Olausson and 2410.08105).
5. **Regressions:** tests that passed at turn t-1 and fail at turn t ([2607.01855](https://arxiv.org/pdf/2607.01855)).

**Proof bar:** fix seeds and greedy-or-fixed-temperature decoding, save per-sample JSONL of (turn, code hash, test vector), and accept a result only if a rerun reproduces it bit-for-bit.

---

## 4. Shortlist for 1.5B–7B models

1. **RepoQA SNF, swept over context lengths** {2K, 4K, 8K, 16K} and needle depth, using `--code-context-size`.
   - Strong separation among small models, no Docker, Apache code.
   - Use the comment-free variant to reduce the benefit of memorized repos.
2. **RULER (variable tracking + multi-key NIAH + FWE)** at 4K–64K. Variable tracking is the closest synthetic stand-in for following a chain of name bindings in code.
3. **MRCR 2/4/8-needle plus GraphWalks** (MIT). GraphWalks BFS-depth-k is effectively a call-graph navigation test.
4. **The §3 multi-turn protocol on LiveCodeBench and EvalPlus.**
5. **Optional:**
   - InfiniteBench Code.Debug: only with strict answer parsing, given the below-random small-model scores above.
   - SWE-QA: only if you budget for a judge model.
   - NoLiMa: research use only.

**Drop or deprioritize:**
- LongBench v2 code slice (n = 50, too noisy).
- DebugBench (depends on the LeetCode judge).
- InterCode and LongSWE-Bench (need Docker).
- RepairBench (needs a Java toolchain; frontier-oriented).

---

## 5. `F02-REC` fit: testing depth-indexed KV caching

What the literature establishes:
- **Huginn-3.5B** ([2502.05171](https://arxiv.org/pdf/2502.05171)):
  - Zero-shot KV sharing (attending to the deepest available entry) did not hurt MT-Bench or GSM8K.
  - Its HF implementation offers a fixed-size cyclic cache (`compress-s16`).
  - **It was trained on 4096-token sequences** ([dataset card](https://huggingface.co/datasets/tomg-group-umd/huginn-dataset)).
- **Ouro:** keeps a separate KV cache per loop.
  - Sharing a single cache during prefill reportedly costs about 10 points on GSM8K **[secondary source, UNVERIFIED]**; reusing the last step's cache works at decode time.
  - Naive post-hoc sharing did not preserve its accuracy ([WaveFront](https://arxiv.org/pdf/2609.23033)).
  - At 32K: 6 GiB per loop for 1.4B, 12 GiB for 2.6B ([LoopCache](https://arxiv.org/html/2611.24301v1)).
- **MELT:** a shared cache drifts further from the original model the farther generation moves from the prompt ([2605.07721](https://arxiv.org/html/2605.07721)).

**Proposed test matrix:**
- **Cache strategies:** per-depth cache (reference), last-depth, averaged, and cyclic-k ∈ {16, 4, 1}.
- **Tasks:** RepoQA SNF at {2K, 4K, 8K, 16K} × needle depth; RULER variable tracking with hops ∈ {2, 4, 8}; MRCR 2/4/8-needle.
- **Report:** accuracy Δ against the per-depth reference, and KV GiB per token.

**Main confound:** if `F02-REC` was trained at short context like Huginn's 4096, a failure at 16K could come from **position extrapolation, not KV sharing**.
- Every cache strategy must therefore include a control at ≤ the training context.
- Only the *interaction* (cache strategy × length beyond the training context) shows a cost from depth-indexing.

I have no information about `F02-REC`'s actual training context or architecture. Every claim about it above is conditional.

---

## Blocked on me
Nothing blocked the research. Three things need your input before anything runs:
- What `F02-REC`'s training context length is.
- Whether non-commercial licenses (NoLiMa) are acceptable for your use.
- Whether a LeetCode account or an LLM judge budget is acceptable, which decides DebugBench and SWE-QA.

## Changed
Nothing. This was read-only: no files, repos, checkpoints or GPU jobs were touched.

## Found
- **The 1.5B gap:** I found no public RepoQA, LongBench v2 code-repo or SWE-QA score for any 1–3B model. Context rot in 1.5B code navigation is unmeasured publicly.
- **RepoQA separates ≤7B models from 2.2 to 62.8 at 16K**, but publishes no depth breakdown.
- **Qwen2.5-7B RULER** falls 89.4 → 74.5 → 31.4 at 32K/64K/128K without YaRN.
- **Looping is documented** (RLEF, InterCode), and gains plateau after 2–3 turns (FeedbackEval). The existing feedback benchmarks offer either one repair step (LCB) or up to about three iterations (FeedbackEval, Murphy); none reports loop or resubmission metrics. Hence the custom protocol in §3.

**Unverified, for the Neon & Astra auditors:**
- Licenses: LongBench v2 data, BABILong generated data, SWE-QA (third-party source only), RepairBench, LiveCodeBench code, DebugEval, FeedbackEval, ConvCodeWorld, Long Code Arena datasets other than one card.
- Whether Michelangelo's data is public.
- Whether RULER and GitBug-Java require Docker.
- The Qwen2.5-7B with-YaRN LongBench v2 row (sources conflict).
- GPT-4's InfiniteBench Code.Debug score: 37.06 vs 39.59.
- RepoQA tokenizer: CodeLlama vs DeepSeekCoder.
- The Ouro −10 GSM8K figure (secondary source).
- FeedbackEval's DeepSeek-R1 63.4% (secondary source).
- LongCodeU's per-length Qwen2.5-Coder numbers.

**Where I looked:** arXiv papers and HTML (RepoQA, LongBench v2, NoLiMa, BABILong, InfiniteBench, LCB, InterCode, ConvCodeWorld, FeedbackEval, RLEF, Murphy, μCode, Huginn, Qwen2.5-1M), GitHub repos (evalplus/repoqa, THUDM/LongBench, NVIDIA/RULER, princeton-nlp/intercode, booydar/babilong, ASSERT-KTH/repairbench), Hugging Face dataset cards (openai/mrcr, openai/graphwalks, Rtian/DebugBench, amodaresi/NoLiMa), and the Chroma context-rot report.

### Summary

| Benchmark | Skill tested | Runs without Docker | License | Contamination | ≤7B data found | 1.5B data found | Use for F02-REC |
|---|---|---|---|---|---|---|---|
| RepoQA | Code navigation | ✅ | Apache-2.0 (code) | High | ✅ 12 models | ❌ | **Core** |
| LongBench v2 code repo | Repo QA | ✅ | MIT repo / data ? | Measured high | ✅ (n = 50) | ❌ | Skip |
| RULER | Synthetic recall and tracking | ✅? | Apache-2.0 | Low | ✅ | ❌ | **Core** |
| NoLiMa | Non-literal recall | ✅ | Non-commercial | Low | ✅ 8B | ❌ | Optional |
| BABILong | Reasoning over long text | ✅ | Apache-2.0 (code) | Low–medium | Partial | ❌ | Optional |
| MRCR / GraphWalks | Multi-needle / graph walk | ✅ | MIT | Medium | ❌ | ❌ | **Core** |
| Michelangelo | Latent structure | ? | ? | Low | ❌ | ❌ | Unavailable? |
| Long Code Arena | 6 repo-level tasks | Partial | Apache / MIT | Medium | ? | ❌ | Optional |
| SWE-QA | Repo QA (LLM judge) | ✅ | Apache? | High | ❌ | ❌ | Optional |
| InfiniteBench Code.Debug | Bug localization (multiple choice) | ✅ | ? | Medium | ✅ (below random) | ❌ | With strict parsing |
| DebugBench | Single-shot fix | ❌ LeetCode judge | Apache-2.0 | High now | Partial | ❌ | Skip |
| InterCode | Interactive coding | ❌ Docker | MIT | Medium | ❌ (13B+) | ❌ | Skip |
| RepairBench | Java repair | ❌ Java toolchain | ? | High / medium | ❌ | ❌ | Skip |
| LCB self-repair | One repair step | ✅ | ? | Low | Partial | ❌ | **Core, via §3** |
| ConvCodeWorld | Feedback mixes | Execution required | ? | Medium | ✅ 6.7B, 8B | ❌ | Optional |
| FeedbackEval / Murphy | Iterative repair | ? / ✅ | ? | Medium | ✅ 1.7B, 4B, 7B | ❌ | Reference |