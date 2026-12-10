# Research report: autonomous ML research benchmarks and repo-scale software engineering benchmarks

**Scope and method:** I ran 27 web searches and pulled LICENSE files straight from GitHub. I edited no files, ran no GPU jobs and touched no worktrees.

**Evidence tags:**
- **[V]**: confirmed in a primary source (paper, official repo or official page).
- **[S]**: secondary source only (aggregator, blog or press).
- **[M]**: from my own memory, not re-checked in this session.
- **⚠ AUDIT**: claims Neon and Astra should check by hand.

## 0. Key findings

1. **Benchmarks where a 1.5B–7B model can score above zero.** The best are the ones that already give **continuous or partial credit**:
   - Commit0 (unit-test pass rate)
   - TheAgentCompany (0.5·checkpoints + 0.5·full completion)
   - RE-Bench (0 = starting solution, 1 = reference solution)
   - MLE-bench (valid / above-median / medal flags)
   - ScienceAgentBench (valid execution rate)
   - PaperBench Code-Dev (weighted binary rubric leaves)
   - MLGym (AUP)
   - RepoBench and CrossCodeEval (exact match and edit similarity)
   - ResearchBench (inspiration-retrieval hit rate)

   On benchmarks that only give a pass/fail per task, small models are near 0%: SWE-bench Pro, FeatureBench (frontier models score 11.0%), PaperBench full, Vals RSI and OSWorld.
2. **Small models do get non-zero scores in published results:**
   - 7B agents resolve **15–23% of SWE-bench Verified**: SWE-agent-LM-7B 15.2%, SWE-Gym-7B 10.6%, SWE-DEV-7B 23.4% [S].
   - A single **Qwen 3.5 9B reached 13.6% any-medal on MLE-bench Lite** (CPU-only, arXiv 2611.28420) [S].
   - Training on synthetic tasks **raised MLGym AUP by 9% for Qwen3-4B and 12% for Qwen3-8B** (arXiv 2603.17216) [S].
3. **Licenses that block commercial use:** **MLGym is CC-BY-NC-4.0** [V]. RefactorBench has a mixed, per-project license [V]. SWE-bench Pro's task repos are GPL/copyleft, so redistributing patches carries obligations [V].
4. **Which tracker covers what is mostly unconfirmed:**
   - Confirmed: Epoch tracks SWE-bench Verified (and rated it "Flawed" on 2026-09-03) [V]; Vals AI owns the RSI Index [V]; METR owns RE-Bench and the time horizons [V]; Scale owns SWE-bench Pro [V].
   - **Artificial Analysis dropped τ²-Bench** in v4.1 (replaced by τ³-Banking) and then dropped that in v4.3 [S].
   - I could **not** confirm that Epoch tracks MLE-bench, RE-Bench or PaperBench ⚠ AUDIT.

---

## 1. Autonomous ML and AI research-engineering benchmarks

### 1.1 MLE-bench (OpenAI)
- **Paper and repo:** arXiv 2410.07095, github.com/openai/mle-bench. License: **MIT** [V] (the LICENSE file says MIT, though GitHub's API shows NOASSERTION). Kaggle data is under each competition's own rules ⚠ AUDIT.
- **Scoring:** the local `mlebench grade` script scores the submission against held-out test labels. It then places the score on the **private Kaggle leaderboard** using medal thresholds. Each run yields three booleans: `valid_submission`, `above_median`, `any_medal` [V]. A missing score stays in the denominator. Report any-medal as mean ± SE over ≥3 seeds [V].
- **Splits:** 75 competitions; **Lite/Low = 22** ("<2h for an experienced ML engineer, excluding training") [V].
- **Compute:** reference setup is 24h, 36 vCPU, 440GB RAM and one 24GB A10 per run [V]. Many papers use A800/H100 instead, so scores are not directly comparable [V]. The full dataset download is multi-TB [M] ⚠ AUDIT.
- **Scores:**
  - o1-preview with AIDE: 16.9% (2024) [V].
  - **The official leaderboard has paused new submissions** [V].
  - Self-reported tops: Famou-Agent 2.0 64.44, AIBuildAI with Claude Opus 4.6 at 63.11 [S].
  - Some entries used test-set feedback, e.g. "Disarray" at 77.78 [S] ⚠ AUDIT.
  - Lite example: AIDE scored 54.9% valid, 14.4% above median, 8.7% medal [S].
- **Contamination:** moderate. Kaggle discussions and winning notebooks are public. The paper studies familiarity effects.
- **Trackers:** OpenAI's own board. Epoch is unconfirmed ⚠.
- **Micro-tasks for a 1.5–7B model:**
  - (a) **Submission-format compliance**, scored by `valid_submission`. Dense signal; even weak models clear it.
  - (b) **Normalized raw score per competition**, (score − sample_submission) / (gold − sample_submission). This needs our own normalization; it is not official.
  - (c) **Above-median rate on Lite tabular and text competitions.**
  - (d) **"Fix the crashing train.py" sub-tasks** carved from agent trajectories.
  - Evidence: Qwen 3.5 9B got **13.6% any-medal on Lite** [S].

### 1.2 RE-Bench (METR)
- **Paper and repo:** arXiv 2411.15114 (ICML 2025). Environments at github.com/METR/RE-Bench, license **MIT** [V]. The `METR/ai-rd-tasks` path now redirects. Solutions are password-protected to keep them out of training data [S].
- **Scoring:** a task-specific scoring function, **normalized so the starting solution = 0 and the authors' reference solution = 1**. Scores above 1 are possible [V]. Some environments use log-transformed metrics such as loss or runtime [M].
- **The 7 environments** [V]:
  - Optimize LLM Foundry
  - Optimize a Kernel
  - Fix Embedding
  - Scaling Law Experiment
  - Restricted Architecture MLM
  - Finetune GPT-2 for QA
  - Scaffolding for Rust CodeContests
- **Human baseline:** 71 eight-hour attempts by 61 experts. **82% of attempts were non-zero; 24% matched or beat the reference** [V].
- **Agents vs humans:** agents score 4× humans at a 2h budget. Humans narrowly lead at 8h and reach 2× agents at 32h [V].
- **Compute:** **1–6 H100s per environment**, 8h attempts [V]. This is our most expensive benchmark.
- **Contamination:** good (only 7 tasks, protected solutions). But the small task count means high variance.
- **Trackers:** METR; RE-Bench tasks also feed METR's time-horizon suite [M].
- **Micro-tasks:**
  - (a) **Run the scoring script without regressing**: a score ≥0 versus a crash is a useful binary signal.
  - (b) **Single-edit hill-climb**: one hyperparameter or code change; score the delta from the start.
  - (c) **Kernel task** only: correctness unit test plus a speedup ratio. A 7B coder can get partial credit [M].
  - (d) **Scaling Law task** cut down to "fit and predict from given runs", with no training compute needed.

### 1.3 PaperBench (OpenAI)
- **Paper and code:** arXiv 2504.01848 (ICML 2025). Code is in openai/frontier-evals (`preparedness` now redirects) ⚠ AUDIT license.
- **Scoring:** **20 ICML 2024 Spotlight/Oral papers**, with author-co-developed hierarchical rubrics totalling **8,316 gradable leaves** [V].
  - An LLM judge, **SimpleJudge** (o3-mini-based; sources disagree on o3-mini vs o3-mini-high [S]), grades each leaf **0 or 1**.
  - Parent nodes are the weighted mean of their children; the root is the replication score [V].
  - Code-Dev grades only the "Code Development" leaves, with no execution [V].
- **Scores:** best agent ~21% (v1) / 27% (ICML version) versus **humans 41%** [V]. o1 scored **43.4% on Code-Dev** [S].
- **Compute:** a single A10 GPU, a 12h agent budget and a $-heavy judge [M] ⚠ AUDIT (not confirmed this session).
- **Contamination:** weak. These are 2024 papers with public code, and the benchmark blacklists the authors' repos.
- **Micro-tasks:** the best fine-grained oracle of any benchmark here.
  - (a) **Leaf-level pass rate on Code-Dev leaves**: there are thousands of independent binary checks.
  - (b) **JudgeEval**: train or evaluate a small model *as the judge* against human leaf grades (F1) [M ⚠].
  - (c) **Single-section replication**: one rubric subtree, such as "implement loss X".

### 1.4 ScienceAgentBench (OSU NLP)
- **Paper and repo:** arXiv 2410.05080 (ICLR 2025), github.com/OSU-NLP-Group/ScienceAgentBench, **MIT** [V].
- **Scale:** 102 tasks from 44 papers across 4 disciplines, validated by 9 subject-matter experts [V].
- **Scoring** (averaged over 3 samples) [V]:
  - **VER**: the program runs and writes the right output file.
  - **SR**: task-specific success criteria, with GPT-4o judging the figure tasks.
  - **CodeBERTScore**: similarity to the reference program; CBS is set to 1 when SR = 1.
- **Scores:** best 32.4% independent, 34.3% with expert knowledge [V]. o1-preview 42.2% [S].
- **Tracker:** HAL (Princeton) [V].
- **Compute:** CPU-only, conda/docker [M].
- **Micro-tasks:**
  - **VER is a natural non-zero floor.**
  - CBS gives a dense signal.
  - The sub-step "load dataset → produce output file with the correct schema" can be graded deterministically.

### 1.5 MLAgentBench (Stanford)
- **Paper and repo:** arXiv 2310.03302 (ICML 2024), **MIT** [V].
- **Scale:** 13 tasks, from CIFAR-10 up to BabyLM.
- **Scoring:** **success = >10% improvement over the starter-code baseline at the final step** [V].
- **Scores:** best 37.5% (Claude 3 Opus); house-prices 100%; Kaggle tasks and BabyLM 0–25% [V].
- **Status and value:** old, so contamination is high. Still cheap and useful as a **smoke test**: the per-task % improvement is continuous.

### 1.6 MLGym (Meta)
- **Paper and repo:** arXiv 2502.14499. License: **CC-BY-NC-4.0** [V], which **forbids commercial use** ⚠.
- **Scale:** 13 tasks covering CV, NLP, RL and game theory [V].
- **Scoring:** performance profiles and **AUP (area under the performance profile)** [V]. Best attempt and best submission are taken over 4 trials [V].
- **Small-model evidence:** ML-AutoResearch reports AUP gains for Qwen3-4B and 8B [S].
- **Micro-tasks:** the "beat the provided baseline" binary per task, plus the continuous metric. It is a gym API, so it is ready for RL.

### 1.7 ResearchBench
- **Paper and data:** arXiv 2503.21248 (ACL Findings 2026). Dataset at HF `ankilok/ResearchBench` (gated: you must accept terms) [V].
- **Scope:** 1,386 papers from 2024 onward across 12 disciplines [V].
- **Three sub-tasks:** inspiration retrieval, hypothesis composition and hypothesis ranking [V].
- **Scoring:** retrieval hit rate. GPT-4o's top-4% selection includes the ground truth 45.7% of the time [V]. Composition is judged by an LLM [M].
- **Contamination:** good. The pipeline can be re-run on newer papers [V].
- **Micro-tasks:** inspiration retrieval and ranking are **classification/ranking with an exact oracle**. This is ideal for 1.5B models.

### 1.8 AI-Researcher / Scientist-Bench (HKU) and SciBench
- **AI-Researcher** (arXiv 2505.18705, NeurIPS 2025 Spotlight):
  - Scientist-Bench L1 (guided implementation) and L2 (open-ended), over 22 papers [V].
  - **Graded only by LLM evaluators**, which is a weak oracle. Its LICENSE could not be fetched ⚠.
- **SciBench** (arXiv 2307.10635, ICML 2024, **MIT**):
  - 789 college-level chemistry, physics and math problems; numeric answers checked within a tolerance [V]. Best 43.22% [V].
  - **It is not agentic.** It is a cheap static QA oracle, good for sanity-checking a 1.5B model's math/science skill.
  - Do not confuse it with "AI-Researcher".

### 1.9 Vals AI RSI Index
- **Page:** vals.ai/benchmarks/rsi_index; built with CoreWeave and marimo [S]. A preprint is listed on alphaXiv ("2609.rsi-index…") ⚠ unverified ID.
- **Tasks:** **compression, LM training, judge-harness engineering and post-training** [S].
  - The post-training task improves **Qwen3.6-35B-A3B on Finance Agent v2**, scored on 126 held-out tasks over 3 runs [S].
  - One source says there are 5 tasks ⚠.
- **Scoring:** a **reference-anchored log scale**: 0 = baseline, 50% = published/human/frontier reference, 100% = theoretical best. The index is the mean of the four tasks [S].
- **Harness:** each vendor's own agent harness (Claude Code, Codex, …), single runs [S].
- **Scores:** v1.1 (2026-09-29): **Claude Opus 5.5 37.31%**, Fable 5.1 36.09% [S via BenchLM]. Another source says Fable 5.1 leads at 35.0% ⚠ conflict.
- **Status:** the harness is closed, so we can't reproduce it. We can only use it **as a design template** (baseline-anchored log scoring is good for small models).

### 1.10 METR time horizons
- **What it measures:** the 50% (and 80%) **time horizon**, i.e. the human-time length of tasks a model completes with p = 0.5. It comes from a logistic fit over the HCAST, RE-Bench and SWAA suites; the current suite is TH1.1 [V].
- **Methodology correction:** a March 2026 fix lowered recent estimates by up to 20% [S].
- **Q4 2026 update** (2026-11-20) [S, multiple outlets]:
  - GPT-6 Astra ~40h (95% CI 13–2,645h); Claude Opus 5.5 ~39h (12–1,253h).
  - Doubling time 3.61 months (CI 2.08–4.94).
  - ⚠ AUDIT these against metr.org directly. Secondary outlets give conflicting numbers (17h / 27h / 40h).
- **Micro-tasks:** **SWAA (Software Atomic Actions, 1–30 seconds of human time)** is the exact component built to give non-zero signal to weak models. Early models (GPT-2-era) were fit to second-scale horizons [M]. A 1.5–7B model's horizon is measurable on SWAA plus short HCAST tasks.

---

## 2. Repo-scale software engineering beyond SWE-bench Verified

| Benchmark | Size / languages | Oracle | License [V] | Contamination | Tracker |
|---|---|---|---|---|---|
| **SWE-bench Pro** (Scale, arXiv 2509.16941) | Public 731 / held-out 858 / commercial 276 [S] | Hidden fail→pass and pass→pass tests in Docker | Harness MIT; **task repos GPL/copyleft** | Good: copyleft rationale plus private sets. A community audit flags overlap in 12/731 instances [S] | Scale leaderboard |
| **SWE-bench Live** (MSR + Shanghai AI Lab, arXiv 2505.23419) | 1,319 → 1,890 tasks; monthly updates; Lite split of 300 [V/S] | Same as SWE-bench; RepoLaunch builds the environments | MIT | **Best**: date-sliced | Its own board; submit by PR |
| **Multi-SWE-bench** (ByteDance Seed, arXiv 2504.02605) | 1,632 tasks, 7 languages; mini (2025-04) and flash (2025-07) subsets [V] | Test-based | Apache-2.0 | Moderate | Its own board; llm-stats (self-reported) [S] |
| **SWE-bench Multimodal** (arXiv 2410.03859) | 619 total (test 517 / dev 102), JS/visual [V] | Test-based | MIT (SWE-bench repo) | Moderate | swebench.com |
| **Commit0** (Cohere/Cornell, arXiv 2412.01769) | 54 libraries; **lite 16** [V] | **Unit-test pass rate** | MIT | Moderate (popular libraries) | commit-0.github.io |
| **FeatureBench** (arXiv 2602.10975, ICLR 2026) | 200 tasks, 3,825 environments, 24 repos [V] | Tests traced along a dependency graph | ⚠ not checked | Updatable [V] | Paper |
| **FeatBench** (separate: Tsinghua, arXiv 2509.22237) | 157 tasks / 27 repos; best 29.94% [S] | Fail→pass plus regression tests | ⚠ | — | — |
| **DevBench** (OpenCompass, arXiv 2403.08604) | Design → environment setup → implementation → tests [V] | LLM-judge (design) plus execution | Apache-2.0 | Low | Paper |
| **RepoBench** (arXiv 2306.03091 [M]) | Python and Java; retrieval / completion / pipeline [V] | Acc@k, **EM, edit similarity** | CC-BY-4.0 | Low–moderate | Paper |
| **CrossCodeEval** (Amazon) | ~10k examples; Python, Java, TS, C# [V] | EM, ES, identifier match | Apache-2.0 | Moderate | Paper |
| **RefactorBench** (MSR, arXiv 2503.07832, ICLR 2025) | 100 multi-file tasks across 9 Python repos; 3 instruction granularities [V/S] | **AST-based unit tests; success only if all pass** | Mixed, per-project | Good (handcrafted) | Paper |
| **OSWorld-Verified** (xlang) | ~369 tasks [M]; humans 72.36% [S] | Execution-based state checkers per task | Apache-2.0 | Moderate | xlang board (verified by the xlang team) |
| **TheAgentCompany** (CMU, arXiv 2412.14161) | 175 tasks [S] | **0.5·(checkpoints passed / total) + 0.5·full completion** (weighted checkpoints) [S] | MIT | Good (synthetic company) | Its own board |
| **τ²-bench** (Sierra, arXiv 2506.07982, ICML 2026 oral) | airline, retail, **telecom (dual-control)** | DB end-state plus action/communication checks; **pass^k** [S] | MIT | Moderate; Amazon publishes `tau2-bench-verified` [S] | Artificial Analysis (removed in v4.1) [S]; llm-stats self-reported [S] |

**Reported scores:**
- **SWE-bench Pro:** paper tops are 23.3% (public) and 17.8% (commercial) [V]. The open-source board shows ~43.7% for Claude 4.5 Sonnet [S], a different setup ⚠.
- **SWE-bench Live:** OpenHands with Claude 3.7 scored 19.25% on Live versus 43.2% on Verified [V].
- **SWE-bench Multimodal:** the original best was **12%** [V].
- **Commit0:** 29.3% on lite and 6.12% on all [S]. The paper's no-feedback baseline was 17% (lite) [V].
- **FeatureBench:** **Claude 4.5 Opus scores 11.0%**, versus 74.4% on SWE-bench Verified [V].
- **RefactorBench:** agents ~22% versus humans 87% [S].
- **OSWorld:** sources disagree on the top entry (90.19% versus 86.1%) ⚠.
- **TheAgentCompany:** Gemini 2.5 Pro 30.3% full / 39.3% score [S].
- **τ²-bench telecom:** reported near saturation at 0.99 [S], unclear whether that is pass^1 ⚠.

**Compute and sandbox cost** (all [M] ⚠ AUDIT):
- **SWE-family** (Pro, Live, Multi, M): CPU-only, one Docker image per instance (SWE-bench Pro images are large). Multi-SWE "mini/flash" exist specifically to cut cost.
- **Commit0:** CPU containers, but test suites run repeatedly.
- **OSWorld:** one full VM per task.
- **TheAgentCompany:** self-hosted GitLab, RocketChat, ownCloud and Plane, so heavy.
- **τ²-bench:** cheap (no sandbox), but needs an LLM user simulator.

### Micro-task decompositions for SWE (1.5–7B)

Published 7B results on SWE-bench Verified [S]: SWE-agent-LM-7B 15.2%, SWE-Gym-7B 10.6%, Lingma-SWE-GPT-7B 18.2%, SWE-Mirror-7B 22.8%, SWE-DEV-7B 23.4%. Expect much lower, possibly near 0%, on Pro, FeatureBench and Multimodal ⚠ extrapolation.

1. **Localization**: file-level and function-level recall@k against the files the gold patch touches. Applies to SWE-bench Pro, Live, Multi and M. This is the standard Agentless-style sub-metric.
2. **Patch-applies / builds rate**: a deterministic, dense signal.
3. **Per-test pass fraction**: share of FAIL_TO_PASS tests passing, with PASS_TO_PASS regressions as a penalty. Not official, but derivable from the harness logs.
4. **Commit0 per-function fill**: one empty function plus its unit tests. Unit-test pass rate is the official metric.
5. **RefactorBench**: use the *most specific* instruction tier and report the AST-test pass fraction, not just all-pass.
6. **RepoBench and CrossCodeEval**: next-line completion (EM/ES) and retrieval Acc@k. Both were designed around 1B–15B code LMs, so non-zero scores are guaranteed.
7. **DevBench**: environment-setup and unit-test-generation stages (executable); skip the LLM-judged design stage.
8. **TheAgentCompany**: checkpoint score. A small model can pass early checkpoints such as "cloned repo" or "opened file".
9. **τ²-bench**: per-task DB-state match on retail and airline; partial action-match is a dense proxy ⚠ check the repo exposes it.
10. **OSWorld**: restrict to single-app task subsets (e.g., VS Code or LibreOffice Calc); a 7B GUI VLM is needed ⚠ (published UI-TARS-7B-class numbers not re-checked).

---

## 3. Recommendations (by signal per dollar for 1.5–7B)

1. **Tier A** (cheap, exact oracle, non-zero almost guaranteed):
   - RepoBench and CrossCodeEval
   - ResearchBench retrieval
   - SciBench
   - Commit0-lite per-function
   - SWAA-style atomic actions
2. **Tier B** (agentic, partial credit):
   - MLE-bench Lite (valid, above-median, normalized score)
   - ScienceAgentBench (VER, then SR)
   - SWE-bench Live Lite (localization, then resolved)
   - TheAgentCompany (checkpoints)
   - RefactorBench
3. **Tier C** (credibility for headline numbers, small models likely near 0%):
   - SWE-bench Pro public
   - FeatureBench
   - PaperBench Code-Dev leaves
   - RE-Bench (needs H100s)
   - Do **not** use MLGym for commercial work (CC-BY-NC).

---

## 4. ⚠ AUDIT list for Neon and Astra (unverified or conflicting)

**Leaderboards and model scores**
1. METR Q4 2026 horizons (39–40h) and their CIs come only from secondary outlets. Other outlets say 17h or 27h. One source says METR stopped updating its time-horizons page in 2026-09.
2. Vals RSI: number of tasks (4 or 5), launch date (Aug or Sep 9, 2026), leader (Opus 5.5 37.31 or Fable 5.1 35.0), and the alphaXiv preprint ID.
3. MLE-bench leaderboard tops (64.44 / 63.11) and the claim that some entries are test-feedback-contaminated; the board is paused.
4. The SWE-bench Pro scaffold number of 43.7%, versus the paper's 23.3%.
5. OSWorld-Verified leader (90.19 versus 86.1) and the task count.
6. τ²-bench telecom 0.99 scores: which metric (pass^1 or pass^k) and whether self-reported.
7. Commit0 29.3% / 21.46% and Multi-SWE 0.527 (MiniMax M2.7) come from aggregators.

**Benchmark mechanics and compute**
8. PaperBench: A10 / 12h budget, the judge model version, JudgeEval F1, and the redirected repo's license.
9. TheAgentCompany score formula is from secondary pages; check the equation in arXiv 2412.14161.
10. MLE-bench dataset size, and whether the Kaggle data license allows training on it.
11. Every compute and sandbox cost figure tagged [M].

**Licenses, tracker coverage and small-model numbers**
12. Whether Epoch tracks MLE-bench, RE-Bench or PaperBench (not confirmed).
13. FeatureBench and AI-Researcher licenses (not fetched).
14. The OpenHands-LM-7B figure of 37.2% on SWE-bench Verified likely belongs to the 32B model; exclude it.
15. ML-AutoResearch's Qwen3-4B/8B AUP gains and the Qwen 3.5 9B 13.6% Lite result: single papers, not reproduced.

---

### Sources
- MLE-bench: [repo](https://github.com/openai/mle-bench) · [paper](https://arxiv.org/pdf/2410.07095) · [Inspect Evals](https://ukgovernmentbeis.github.io/inspect_evals/evals/coding/mle_bench/) · [Wizwand](https://www.wizwand.com/sota/machine-learning-engineering-on-mle-bench-all) · [agentmarketcap](https://agentmarketcap.ai/blog/2026/04/11/mle-bench-2026-kaggle-agent-benchmark) · [Small-model ensembles 2611.28420](https://arxiv.org/pdf/2611.28420) · [MLExpert](https://arxiv.org/pdf/2610.22344)
- RE-Bench: [arXiv](https://arxiv.org/abs/2411.15114v1) · [METR blog](https://metr.org/blog/2024-11-22-evaluating-r-d-capabilities-of-llms) · [Report](https://metr.org/AI_R_D_Evaluation_Report.pdf) · [PMLR](https://proceedings.mlr.press/v267/wijk25a.html)
- PaperBench: [arXiv](https://arxiv.org/html/2504.01848v3) · [OpenAI](https://openai.com/index/paperbench) · [ICML](https://icml.cc/virtual/2025/poster/43586)
- [ScienceAgentBench](https://arxiv.org/pdf/2410.05080) · [HAL](https://hal.cs.princeton.edu/scienceagentbench)
- [MLAgentBench](https://arxiv.org/html/2310.03302v2) · [MLGym](https://arxiv.org/abs/2502.14499) · [ML-AutoResearch](https://arxiv.org/html/2603.17216v1)
- [ResearchBench](https://arxiv.org/html/2503.21248v2) · [HF dataset](https://huggingface.co/datasets/ankilok/ResearchBench) · [AI-Researcher](https://arxiv.org/abs/2505.18705) · [SciBench](https://arxiv.org/abs/2307.10635)
- Vals RSI: [page](https://www.vals.ai/benchmarks/rsi_index) · [Vals blog](https://www.vals.ai/content/recursive-self-improvement-ai) · [BenchLM](https://benchlm.ai/benchmarks/vals-rsi-index) · [CryptoBriefing](https://cryptobriefing.com/vals-ai-recursive-self-improvement-index/)
- METR time horizons: [time-horizons](https://metr.org/time-horizons/) · [Q4 2026 update](https://metr.org/blog/2026-11-20-q4-2026-capability-update/) · [TH 1.1](https://metr.org/blog/2026-1-29-time-horizon-1-1) · [modelling note](https://metr.org/notes/2026-03-20-impact-of-modelling-assumptions-on-time-horizon-results/) · [MIT Tech Review](https://www.technologyreview.com/2026/11/20/1149399/the-most-misunderstood-graph-in-AI-just-got-a-major-update/) · [pebblous](https://blog.pebblous.ai/report/metr-time-horizon-eval-cost-2026-11/en/) · [nglobenews](https://nglobenews.com/en/article/us-metr-ai-time-horizon-40-hours-2026-11-22)
- SWE-bench Pro: [arXiv](https://arxiv.org/html/2509.16941v2) · [Scale board](https://scale.com/leaderboard/swe_bench_pro_public) · [Scale blog](https://scale.com/blog/swe-bench-pro) · [OSS page](https://scaleapi.github.io/SWE-bench_Pro-os) · [AgentSeal audit](https://discuss.huggingface.co/t/agentseal-a-corpus-availability-audit-of-swe-bench-pro/177267)
- [SWE-bench Live](https://arxiv.org/html/2505.23419v2) · [site](https://swe-bench-live.github.io) · [alphaXiv](https://alphaxiv.org/benchmarks/shanghai-artificial-intelligence-laboratory/swe-bench-live)
- [Multi-SWE-bench](https://export.arxiv.org/pdf/2504.02605) · [HF](https://huggingface.co/datasets/ByteDance-Seed/Multi-SWE-bench) · [llm-stats](https://llm-stats.com/benchmarks/multi-swe-bench)
- [SWE-bench Multimodal](https://arxiv.org/abs/2410.03859) · [Commit0](https://arxiv.org/html/2412.01769v1) · [alphaXiv Commit0](https://alphaxiv.org/benchmarks/cohere/commit0)
- [FeatureBench](https://arxiv.org/abs/2602.10975) · [FeatBench](https://arxiv.org/html/2509.22237v2) · [RefactorBench](https://arxiv.org/abs/2503.07832v1) · [DevBench](https://arxiv.org/html/2403.08604v2)
- [SWE-smith](https://arxiv.org/pdf/2504.21798) · [SWE-agent-LM-7B](https://huggingface.co/SWE-bench/SWE-agent-LM-7B) · [FIM-7B](https://huggingface.co/TIGER-Lab/FIM-7B) · [OpenHands-LM-7B](https://huggingface.co/all-hands/openhands-lm-7b-v0.1)
- OSWorld: [xlang OSWorld-Verified](https://xlang.ai/blog/osworld-verified) · [BenchLM](https://www.benchlm.ai/benchmarks/osworld-verified) · [CryptoBriefing](https://cryptobriefing.com/computer-use-agents-85-percent-osworld-benchmark/)
- TheAgentCompany: [arXiv](https://arxiv.org/html/2412.14161v3) · [Inspect Evals](https://ukgovernmentbeis.github.io/inspect_evals/evals/theagentcompany/index.html) · [EmergentMind](https://www.emergentmind.com/topics/theagentcompany-benchmark)
- τ²-bench: [arXiv](https://arxiv.org/abs/arXiv:2506.07982) · [tau2-bench-verified](https://github.com/amazon-agi/tau2-bench-verified) · [AA τ²](https://artificialanalysis.ai/evaluations/tau2-bench) · [llm-stats](https://llm-stats.com/benchmarks/tau2-telecom)
- Artificial Analysis: [v4.1](https://artificialanalysis.ai/articles/artificial-analysis-intelligence-index-v4-1) · [v4.3](https://artificialanalysis.ai/de/articles/artificial-analysis-intelligence-index-v4-3)
- Epoch: [SWE-bench Verified](https://epoch.ai/benchmarks/swe-bench-verified) · [review](https://epoch.ai/benchmarks/swe-bench-verified/review) · [hub](https://epoch.ai/benchmarks)
- LICENSE files fetched from raw.githubusercontent.com for: openai/mle-bench, METR/RE-Bench, facebookresearch/MLGym, microsoft/RefactorBench, open-compass/DevBench, Leolty/repobench, amazon-science/cceval, xlang-ai/OSWorld, TheAgentCompany/TheAgentCompany, sierra-research/tau2-bench, mandyyyyii/scibench. SPDX IDs from the GitHub API for the rest.