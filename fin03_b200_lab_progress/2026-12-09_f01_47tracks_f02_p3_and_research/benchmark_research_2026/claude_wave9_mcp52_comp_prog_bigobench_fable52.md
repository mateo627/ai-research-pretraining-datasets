# Algorithmic reasoning, rolling competitive programming and complexity-verified coding benchmarks (Wave 9 · Sub #52)

**Bottom line:** the only slice with real published signal at 1.5B is the LiveCodeBench post-Aug-2024 window, where 1.5B models span 5.3 → 40.1 pass@1. Every olympiad/ICPC-tier suite is at the floor for 1.5B. No suite here is both complexity-graded and Docker-free on native Windows.

**Evidence tags:** **[P]** = read from the primary page this session, **[S]** = search snippet or secondary only, **[M]** = my inference or calculation. Every [P] read went through a page-summarising fetch tool, so exact digits still deserve a direct spot-check.

## 1. Rolling and frontier competitive programming suites

| Suite | ID / source | Size and window | Licence | Execution | Tag |
|---|---|---|---|---|---|
| LiveCodeBench v5 | [repo](https://github.com/livecodebench/livecodebench), arXiv 2403.07974 [S] | `release_v5`: 880 problems, May 2023 – Jan 2025 | Code MIT; data card says only "cc" | Local Python, in-process `exec`, no Docker | [P] |
| LiveCodeBench v6 | same | `release_v6`: 1055 problems, May 2023 – Apr 2025; nothing newer listed | same | same | [P] |
| LiveCodeBench Pro | [2506.11928](https://arxiv.org/abs/2506.11928) | 584 problems before 25 Apr 2025; Codeforces, ICPC, IOI series; Easy ≤2000, Medium (2000, 3000], Hard >3000 | Dataset licence not stated in paper; Apache-2.0 on HF is [S] | Third-party online judges (Codeforces, QOJ), C++ | [P] |
| CodeElo | [2501.01257](https://arxiv.org/html/2501.01257) | 387 problems, 54 contests, 4 May – 4 Nov 2024 | [HF card](https://huggingface.co/datasets/Qwen/CodeElo) apache-2.0 | Bot submission to Codeforces; no hidden tests shipped; scaffold not released | [P] |
| OJBench | [2506.16395](https://arxiv.org/html/2506.16395v1), [repo](https://github.com/He-Ren/OJBench) | 232 problems (NOI 159, ICPC 73); Easy 36 / Medium 79 / Hard 117; no date range given | Repo AGPL-3.0; paper says commercial use prohibited | Local DMOJ judge-server + g++17 + PyPy3, no Docker mentioned | [P] |
| ICPC-Eval | [2506.04894](https://arxiv.org/abs/2506.04894) | 118 problems, 11 ICPC contests, late 2024 | not found | Local g++ pipeline, no online judge | [S] |
| USACO | [2404.10952](https://arxiv.org/abs/2404.10952), [repo](https://github.com/princeton-nlp/USACO) | 307 problems (paper set); 484 in `usaco_v2`, up to Sep 2023 | No licence file in repo | Local Python `exec`, no Docker | [P] |
| LiveOIBench | [2510.09595](https://arxiv.org/html/2510.09595v3) | 403 problems, 72 contests, 14 olympiads, 2023–2025 | Paper CC BY-NC-SA 4.0; data licence not stated | "Self-contained" offline judge, C++; Docker status unconfirmed | [P] |
| AetherCode | [2508.16402](https://arxiv.org/pdf/2508.16402) | 456 problems (380 ICPC, 76 OI); 400 public | CC-BY-4.0 on HF | not checked | [S] |
| CodeContests+ | [2506.05817](https://arxiv.org/html/2506.05817v1) | 11,690 problems (from 13,610); testlib generators, validators, checkers | not stated | SandboxFusion | [P] |
| CodeContests-O | [2601.13682](https://arxiv.org/pdf/2601.13682) | 11,682 problems, about 40 tests each | not found | not checked | [S] |
| TACO / TACO-verified | [2312.14852](https://arxiv.org/pdf/2312.14852), [HF](https://huggingface.co/datasets/likaixin/TACO-verified) | TACO 25,443 train + 1,000 test; verified subset 12,898 problems | Apache-2.0 from a secondary source only | n/a (dataset) | [S] |
| APPS-verified | [HF](https://huggingface.co/datasets/likaixin/APPS-verified) | 4,211 of 5,000 APPS train problems | not found | n/a (dataset) | [S] |

- **Names that did not resolve:** I found nothing called "IOI-Bench" or "USACO-Bench"; the table maps them to LiveOIBench and the Princeton USACO benchmark.
- **No Codeforces-only rolling benchmark for 2025/2026 surfaced.** CodeElo is a fixed 2024 window. One review ([2610.38977](https://arxiv.org/pdf/2610.38977)) says LiveCodeBench Pro's quarterly refresh ended with the Jul–Sep 2025 set [S].
- **LiveCodeBench is effectively frozen at April 2025.** Any model with a later training cutoff is no longer guaranteed unseen problems.
- **LiveCodeBench on native Windows:** the harness times out with `signal.SIGALRM`, which Windows lacks, so it needs WSL or a patch. This comes from one file, [testing_util.py](https://raw.githubusercontent.com/LiveCodeBench/LiveCodeBench/main/lcb_runner/evaluation/testing_util.py); I did not read the caller.

## 2. Complexity and performance-oracle suites

| Suite | ID | Size | How it measures | Sandbox | Licence | Tag |
|---|---|---|---|---|---|---|
| BigO(Bench) | [2503.15242](https://arxiv.org/html/2503.15242v1), [repo](https://github.com/facebookresearch/BigOBench) | Time: 311 problems / 640 solutions / 11 classes; space: 308 / 636 / 5; training pool 3,105 problems | Grows inputs, profiles with cProfile and tracemalloc, fits classes by non-negative least squares, then ensembles | Bubblewrap (Linux) | CC-BY-NC, version unstated | [P] |
| EffiBench | [2402.02037](https://arxiv.org/abs/2402.02037) | 1,000 LeetCode problems | Wall time and memory normalised to a canonical solution | not checked | not found | [S] |
| EffiBench-X | [2505.13004](https://arxiv.org/pdf/2505.13004) | 623 problems, 6 languages | 10 kHz profiler, memory integral, pinned cores | Docker required | Apache-2.0 | [S] |
| Mercury | [2402.07844](https://arxiv.org/html/2402.07844), [HF](https://huggingface.co/datasets/Elfsong/Mercury) | 1,889 tasks; 256 eval | "Beyond" = pass weighted by runtime percentile against reference solutions | Custom sandbox | cc-by-nc-4.0 [P] | [S] |
| PIE | [2302.07867](https://arxiv.org/abs/2302.07867), [repo](https://github.com/LearningOpt/pie) | 77K+ C++ pairs | gem5 simulation of Intel Skylake | Docker required | Apache-2.0 | [P] |
| COFFE | [2502.02827](https://arxiv.org/pdf/2502.02827) | not checked | CPU instruction count relative to ground-truth solutions | not checked | not found | [S] |

No artifact named "PIE-verified" came up; I only searched for PIE itself.

**How these avoid noise:**
- **Simulation (PIE):** the repo states that, given termination without timeout, results are deterministic. Programs near the timeout threshold can still flip across hosts.
- **Instruction counts (COFFE):** relative standard deviation of 0.003–0.005%, against 2.37–5.65% for wall time, with 0.99 correlation between the two [S].
- **Curve fitting (BigO):** it grades the complexity class, not absolute time. Agreement with human labels is 92% (time) and 84% (space) on 50 samples each; self-consistency is 91.9% and 89.1%. The authors concede measurements are noisy.
- **Relative-to-reference scoring (Mercury, EffiBench):** this cancels machine speed but not run-to-run jitter.

**How they resist reward hacking:**
- **Correctness gate first:** a wrong solution scores zero on Mercury Beyond, on BigO's coefficient ranking and on COFFE's efficient@k.
- **Seeded hidden tests:** CodeContests+ derives the generator seed from a hash of the command, so tests are identical across platforms.
- **Weak points in LiveCodeBench's harness:**
  - Its guard is documented as "NOT a security sandbox".
  - The timeout exception subclasses `Exception`, so a broad `except` can swallow it.
  - Numeric output is compared exactly, with no tolerance.
- **Dataset quality:** only 67.1% of original CodeContests tests pass validators. A third-party audit kept 878 of 1,000 EffiBench problems [S].

**Docker-free reality:** BigO(Bench) needs Bubblewrap, and PIE and EffiBench-X need Docker. A native deterministic oracle would have to be built, for example by counting Python bytecode events or Linux `perf` user-mode instructions; that is my suggestion, not a published harness [M].

## 3. Verified-algorithm benchmarks

| Suite | ID | Size | Prover | Best published result | Tag |
|---|---|---|---|---|---|
| AlgoVeri | [2602.09464](https://arxiv.org/html/2602.09464v2), [repo](https://github.com/haoyuzhao123/algoveri) | 77 classical algorithms, aligned across three languages | Dafny, Verus, Lean 4 | Gemini-3 Flash with semantic filter: 40.26 / 24.68 / 7.79% | [P] |
| VeriContest | [2605.08553](https://arxiv.org/abs/2605.08553) | 1,006 LeetCode and Codeforces problems | Rust + Verus | Proof generation 13.82%, end-to-end 6.76% | [P] |
| VERINA | [2505.23135](https://arxiv.org/abs/2505.23135) | 189 tasks | Lean | o3: code 72.6%, spec 52.3%, proof 4.9% | [P] |
| Vericoding | [2509.22908](https://arxiv.org/abs/2509.22908) | 12,504 specs (Lean 7,141; Dafny 3,029; Verus 2,334) | all three | Model-union success: Dafny 82%, Verus 44%, Lean 27% | [S] |
| CLEVER | [2505.13938](https://arxiv.org/pdf/2505.13938) | 161 HumanEval problems | Lean 4 | 1 of 161 end to end | [S] |
| FVAPPS | [2502.05714](https://arxiv.org/pdf/2502.05714) | 4,715 samples, 1,083 curated | Lean 4 | not checked | [S] |

- **AlgoVeri is the closest bridge** to competitive algorithms: segment trees, red-black trees, union-find with path compression, Bellman-Ford, Edmonds-Karp, Tarjan's SCC.
- **AlgoVeri's cheating controls:** a two-stage check, where the compiler verifies and then an LLM judge rejects `assume`/`sorry` tricks and degenerate algorithms.
- **No small-model data:** the smallest model in AlgoVeri is 80B. I found no 1.5B–8B scores on any suite in this section, and none for a Python/Z3 benchmark.

## 4. Published 1.5B–8B scores

**LiveCodeBench pass@1 (windows differ; do not compare across rows without checking)**

| Model | Score | Window | Source | Tag |
|---|---|---|---|---|
| Qwen2.5-1.5B-Instruct | 5.3 | 2410–2502 | [Qwen3 report](https://arxiv.org/html/2505.09388v1) T20 | [P] |
| Qwen2.5-Coder-1.5B-Instruct | 6.1 | 2407–2409 | [Qwen2.5-Coder report](https://arxiv.org/html/2409.12186v3) T16 | [P] |
| Qwen2.5-Coder-1.5B-Instruct | 6.5 | 2408–2502 | [rStar-Coder](https://arxiv.org/html/2505.21297v1) | [P] |
| Qwen3-1.7B, non-thinking | 11.6 | 2410–2502 | Qwen3 report T20 | [P] |
| R1-Distill-Qwen-1.5B | 13.2 | 2410–2502 | Qwen3 report T19 | [P] |
| R1-Distill-Qwen-1.5B | 16.9 | 2408–2501 [S] | [DeepSeek card](https://huggingface.co/deepseek-ai/DeepSeek-R1-Distill-Qwen-1.5B) | [P] |
| DeepCoder-1.5B-Preview | 25.1 | 8/1/24–2/1/25 | [Agentica card](https://huggingface.co/agentica-org/DeepCoder-1.5B-Preview) | [P] |
| Qwen3-1.7B, thinking | 33.2 | 2410–2502 | Qwen3 report T19 | [P] |
| rStar-Coder-1.5B | 40.1 | 2408–2502 | rStar-Coder T2 | [P] |
| Qwen2.5-7B-Instruct | 14.4 | 2410–2502 | Qwen3 report T18 | [P] |
| Qwen2.5-Coder-7B-Instruct | 17.3 / 17.4 / 18.2 | 2410–2502 / 2408–2502 / 2407–2409 | [Seed-Coder card](https://huggingface.co/ByteDance-Seed/Seed-Coder-8B-Instruct), rStar-Coder, Coder report | [P] |
| Qwen3-4B, non-thinking / thinking | 21.3 / 54.2 | 2410–2502 | Qwen3 report T18, T17 | [P] |
| Qwen3-8B, non-thinking / thinking | 22.8 / 57.5 | 2410–2502 | Qwen3 report T18, T17 | [P] |
| R1-Distill-Qwen-7B | 37.6 | 2408–2501 [S] | DeepSeek card | [P] |
| R1-Distill-Llama-8B | 39.6 / 42.5 | 2408–2501 [S] / 2410–2502 | DeepSeek card / Qwen3 report | [P] |
| rStar-Coder-7B | 57.3 | 2408–2502 | rStar-Coder T2 | [P] |

**Codeforces-style ratings**

| Model | Rating | Method | Tag |
|---|---|---|---|
| Qwen2.5-Coder-1.5B-Instruct | 93 (Div. 4: 514) | CodeElo paper | [P] |
| Qwen2.5-Coder-7B-Instruct | 397 | CodeElo paper | [P] |
| Qwen2.5-7B-Instruct | 315 vs 191 | CodeElo paper vs Qwen3 report | [P] |
| Qwen3-4B, non-thinking / thinking | 842 / 1671 | Qwen3 report (CodeElo method) | [P] |
| Qwen3-8B, non-thinking / thinking | 1110 / 1785 | Qwen3 report | [P] |
| R1-Distill-Qwen-1.5B | 954 vs 615 | DeepSeek card vs Agentica card | [P] |
| DeepCoder-1.5B-Preview | 963 | Agentica card | [P] |
| R1-Distill-Qwen-7B | 1189 | DeepSeek card | [P] |
| Qwen3-1.7B | none published | Qwen3 report has no Codeforces row for it | [P] |

**Harder suites: floor effects**

| Suite | Small-model result | Tag |
|---|---|---|
| CodeElo, Qwen2.5-Coder-1.5B | pass@1 1.26%; Easy 6.73%, Medium 0, Hard 0 | [P] |
| OJBench, R1-Distill-Qwen-1.5B | Python 2.59%, C++ 0.05%; Easy 13.54%, Medium 1.42%, Hard 0 | [P] |
| OJBench, R1-Distill-Qwen-7B | Python 8.94%, C++ 0.97%; Easy 39.93% | [P] |
| OJBench, Qwen2.5-Coder-7B | Python 3.50%; Easy 20.49% | [P] |
| USACO 2025 (12 problems), R1-Distill-Qwen-7B | 4.68% average, Bronze only | [P] |
| LiveCodeBench Pro | Smallest model tested is 27B (Gemma 3: Easy 8.5%) | [P] |
| BigO(Bench), Llama 3.1 8B | Time prediction 46.5 / generation 5.2; nothing below 8B | [P] |

**Sweet spots at 1.5B** (noise figures are my binomial estimates [M])

| Slice | 1.5B range | Problems | Approx. standard error | Verdict |
|---|---|---|---|---|
| LiveCodeBench, post-Aug-2024 window | 5.3 – 40.1% | 175 new in v6 | about 3.3 pts at 25% | Best: wide dynamic range, local, Python |
| HumanEval+ | 58.3 – 81.7% | 164 | about 3.5 pts | Sanity floor only; near saturation |
| BigO(Bench) time prediction | 46.5% at 8B; no 1.5B data | 311 | about 2.8 pts | Promising and execution-free, but unproven at 1.5B |
| CodeElo overall | 1.26% | 387 | about 0.6 pts, 45% relative | Too few solves; needs online submission |
| OJBench Easy | 13.5% | 36 | about 5.7 pts | Too small |

- **Evaluate the same model with thinking on.** For Qwen3-1.7B it moves the score from 11.6 to 33.2, a larger shift than most training interventions.
- **Prefer Python over C++ for R1-distills.** On OJBench their C++ scores collapse (1.5B: 2.59 → 0.05).
- **Per-difficulty LiveCodeBench splits at 1.5B are unpublished** as far as I could find; the closest is 8B-class data in the Seed-Coder paper [S].

## 5. Verification flags for the Gemini 4 Neon and GPT-6.2 Astra auditors

1. **R1-Distill-Qwen-1.5B Codeforces rating:** 954 (DeepSeek) against 615 (Agentica). Different contest sets and methods; neither card documents enough to reconcile them.
2. **R1-Distill-Qwen-1.5B LiveCodeBench:** 16.9 against 13.2. The window differs; the DeepSeek window (Aug 2024 – Jan 2025) is snippet-only.
3. **Qwen2.5-Coder-7B LiveCodeBench:** Table 16 of v3 prints 18.2 while the prose says 37.6. The table value matches two independent re-runs (17.3, 17.4); 37.6 probably belongs to the older 2305–2409 window [S].
4. **CodeElo size:** the paper says 387 problems, the HF card shows 408 rows.
5. **LiveCodeBench v6:** the README gives 1055 and "Apr 2025", but the HF card stops at v5. The 175-problem increment is by subtraction; one secondary source says 142; exact end date 2025-04-06 is third-party.
6. **LiveCodeBench Pro cadence:** the paper says daily updates; the end of quarterly refreshes after Q3 2025 is secondary only. Per-tier and per-source counts are not in the paper.
7. **OJBench licence conflict:** AGPL-3.0 in the repo against "commercial use strictly prohibited" in the paper. The paper's Tables 2 and 3 also disagree on Qwen3-235B Hard (4.27 vs 1.07).
8. **Windows blocker for LiveCodeBench:** inferred from one file; confirm in the caller before patching.
9. **DMOJ judge-server on Windows:** I expect it is Linux-only, but that is from memory, not checked.
10. **Licences not confirmed:** LiveCodeBench data ("cc" with no variant), LiveCodeBench Pro, USACO (none shown), TACO, APPS-verified, CodeContests+, AlgoVeri repo, BigO(Bench) CC-BY-NC version.
11. **Count conflicts:** TACO 25,443 vs 25,433 training problems; VeriContest 1,006 vs 1,007.
12. **Qwen2.5-1.5B-Instruct LiveCodeBench 14.8** in the Qwen2.5 report is snippet-only with an unknown window; I left it out of the table.
13. **Snippet-only rows:** ICPC-Eval, AetherCode, EffiBench, EffiBench-X, COFFE, Vericoding, CLEVER, FVAPPS, TACO, Mercury's metric definition. EvalPerf's arXiv ID (2408.06450) is from memory and unverified.
14. **Truncated reads:** LiveOIBench (small-model rows are in an appendix I did not reach), LiveCodeBench Pro, AlgoVeri, Qwen3 and BigO(Bench) pages were cut off at 100K characters.
15. **Standard-error figures** assume independent problems and ignore multi-sample averaging; recompute for the actual slice used.

## Blocked on me
Nothing.

## Changed
Nothing; this was read-only. No files, repos, checkpoints or GPUs were touched.

## Found
- LiveCodeBench's post-Aug-2024 window is the only verified high-signal slice at 1.5B.
- Thinking mode and answer language move small-model scores more than most training changes do.
- No complexity-graded suite runs natively without Docker or Bubblewrap.
- Published small-model numbers disagree across sources for the same model (flags 1–3), so baselines should be re-measured locally and not quoted.