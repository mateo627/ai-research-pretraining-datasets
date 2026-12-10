# Research report: 1.5B-scale benchmark signal, contamination controls, sandboxing, licensing and compute

Research only, no files edited, no GPU jobs. I read primary sources (arXiv HTML, Hugging Face and GitHub APIs, MathArena pages) with `curl` and `WebSearch`. Every number is tagged **[V]** (read directly in a primary source this session), **[S]** (from a search-result extraction I did not open at the source), or **[U]** (unverified, inferred, or my estimate). Part 4 lists all the [U] items for the Neon and Astra auditors.

## 1. Score ranges at 1.5B, and which benchmarks give signal

### 1a. Verified or sourced numbers

| Model | Benchmark | Score | Tag and source |
|---|---|---|---|
| Qwen2.5-1.5B (base) | MMLU / GPQA / TheoremQA | 60.9 / **24.2** / 22.1 | [V] [Qwen2.5 report, Table 5](https://arxiv.org/html/2412.15115v1) |
| | MATH / GSM8K | 35.0 / 68.5 | [V] same |
| | HumanEval / HE+ / MBPP / MBPP+ | 37.2 / 32.9 / 60.2 / 49.6 | [V] same |
| | MATH-500 under a different harness | **3.0%** | [V] [Spurious Rewards, 2506.10947](https://arxiv.org/html/2506.10947) |
| Qwen2.5-Math-1.5B (base) | GSM8K / MATH / MMLU-STEM / CMATH / GaoKao-Cloze | 76.8 / 49.8 / 51.3 / 83.0 / 47.5 | [V] [Qwen2.5-Math report, Table 2](https://arxiv.org/html/2409.12122v1) |
| | MATH-500, original prompt, then "code-forcing" prompt | 36.2% then 60.4% | [V] Spurious Rewards, 2506.10947 |
| Qwen2.5-Math-1.5B-Instruct | GSM8K / MATH / Minerva / OlympiadBench (CoT) | 84.8 / 75.8 / 29.4 / 38.1 | [S] Qwen2.5-Math report |
| | Same four, tool-integrated reasoning | 83.7 / 79.9 / 33.5 / 49.2 | [S] same |
| Qwen2.5-Coder-1.5B base | HumanEval / HE+ / MBPP / MBPP+ | 43.9 / 36.6 / 69.2 / 58.6 | [V] [Coder report](https://arxiv.org/html/2409.12186v1) |
| | BigCodeBench full / hard | 34.6 / **9.5** | [V] same |
| Qwen2.5-Coder-1.5B-Instruct | HE / HE+ / BigCodeBench full / hard / LiveCodeBench | 70.7 / 66.5 / 32.5 / 6.8 / 15.7 | [V] same |
| DeepSeek-R1-Distill-Qwen-1.5B | AIME24 pass@1 / cons@64 / MATH-500 / GPQA-D / LiveCodeBench / CodeForces | 28.9 / 52.7 / 83.9 / 33.8 / 16.9 / 954 | [V] [R1 paper](https://arxiv.org/html/2501.12948v1) |
| | AIME24 / MATH-500 / AMC23 / Minerva / OlympiadBench (avg@16) | 28.8 / 82.8 / 62.9 / 26.5 / 43.3 | [V, authors' own] [DeepScaleR card](https://huggingface.co/agentica-org/DeepScaleR-1.5B-Preview) |
| | AIME 2025 / HMMT Feb 2025, post-cutoff | **20.0% ±7.16** / **11.67% ±5.74** | [V] [MathArena model page](https://matharena.ai/models/deepseek_deepseek_distill_1_5b) |
| | Mean output tokens, AIME25 / HMMT | 17,102 / 23,111 | [V] same |
| DeepScaleR-1.5B-Preview | AIME24 / MATH-500 / AMC23 / Minerva / OlympiadBench | 43.1 / 87.8 / 73.6 / 30.2 / 50.0 | [V, authors' own] DeepScaleR card |
| Kimina-Prover-Preview-Distill-1.5B (Lean 4, miniF2F-test) | pass@1 / @32 / @1024 | 42.6 / 56.2 / 61.9 | [V] [paper, Table 1](https://arxiv.org/html/2504.11354v1) |
| Kimina-Prover-Distill-1.7B (Qwen3-1.7B) | pass@1 / @32 | 46.7 / 73.4 | [V] [HF blog](https://huggingface.co/blog/AI-MO/kimina-prover) |

Corrections to the brief:
- "Kimina-Prover 1.7B" is a real model, Qwen3-1.7B-based, and distinct from the 2025-04 Preview-Distill-**1.5B**, which initialises from Qwen2.5-Math-1.5B-Instruct [V]. They are different recipes and different base models, so don't pool them as "the same model at two sizes".
- The Qwen2.5-1.5B MATH figure ranges from 3.0% to 35.0% depending on the harness. Pin the prompt template and answer extractor, or the baseline is meaningless.

### 1b. What gives high-SNR, non-zero deltas, and what doesn't

**Good signal at 1.5B:**
- **miniF2F-test, pass@1 and pass@32 together.** The gap is large (42.6 to 56.2 for the 1.5B distill, 46.7 to 73.4 for the 1.7B), and it is machine-verified, so there is no judge noise. n=244, so the SE of a single accuracy is about 3.2 points near 50%. Use paired differences across the same 244 problems and sample at k≥32 [U, my arithmetic].
- **MATH-500 with avg@≥4 on reasoning-tuned models.** The 83–88% range sits well above the floor. A single pass has SE of about 1.7 points at n=500 [U, arithmetic]. Contamination caveat in Part 2.
- **AIME24 and AIME25 pooled, avg@16, on R1-Distill or DeepScaleR-class models.** The deltas are large (28.8 to 43.1), but n=30 per contest. MathArena's own CI is ±7.16 points at 20% [V]. Pool AIME24, AIME25 and HMMT (about 90 problems) and report paired bootstrap CIs.
- **AMC23 and OlympiadBench.** AMC23 moved 62.9 to 73.6 and OlympiadBench 43.3 to 50.0 [V]. Both are mid-range, so they stay informative for small deltas.
- **Coding: HumanEval+, MBPP+ and LiveCodeBench.** These are non-zero (LCB 15.7–16.9) but HumanEval and MBPP are heavily contaminated (see Part 2). BigCodeBench-hard (6.8–9.5%) is non-zero but sits near a noisy floor.

**Floor effects and noise, avoid as primary metrics at 1.5B:**
- **SWE-bench Verified and other agentic SE benchmarks.** I found **no 1.5B result** [U]. The best verifiable small-model data points are SWE-Gym-7B at 10.6% under OpenHands [S] and a SWE-Gym 32B at 20.6% [S]. The smallest model I found is 4B-class, at 38.9–41.6% [S, 2026 preprints not opened]. A 0–3% floor at 1.5B is my inference [U]. If you need an SE signal, use proxies such as fault-localisation accuracy, gold-patch log-likelihood or unit-test generation. That recommendation is mine and has no citation.
- **CyberGym.** Specialised SWE models score ≤2.0%. The best agent was 17.9% (OpenHands + Claude Sonnet 4) and GPT-5 reached 22.0% with high reasoning [S, [CyberGym](https://arxiv.org/html/2506.02548v2)]. A 1.5B model is almost certainly at the floor [U].
- **Cybench.** I found no data [U].
- **PrimeVul paired evaluation.** A 7B model went from 68.26% F1 on BigVul to 3.09% on PrimeVul. Fine-tuning reached only 18.05% [S, [PrimeVul](https://arxiv.org/html/2403.18624v2)]. A 2026 paper reports Qwen3-32B-PrimeVul paired-correct at 5.2, or 18.2 with CoT [S]. 1.5B paired accuracy is therefore probably at the floor [U]. Plain binary accuracy has a 50% chance level.
- **Label noise in vulnerability datasets.** Label correctness is 25% for BigVul, 47.8% for CrossVul, 51.7% for CVEfixes, 60% for DiverseVul and 92% for PrimeVul [S, [R2Vul](https://arxiv.org/html/2504.04699v2)]. Only PrimeVul is clean enough for fine-grained deltas, and it covers C/C++ only.
- **One usable security result at 1.5B.** R2Vul fine-tunes Qwen2.5-Coder-1.5B and reports macro-F1 of 74% (SFT) versus 81% (R2Vul), with paired-bootstrap significance across 3 seeds [S]. That is a fine-tuned multi-language result, not a base-model baseline.
- **4-option MCQs: GPQA, CyberMetric, SecBench, CTIBench.** Chance is 25%. Qwen2.5-1.5B base scores **24.2 on GPQA, which is chance** [V]. R1-Distill-1.5B scores 33.8 on GPQA-Diamond (198 questions) [V], so SE is about 3.4 points. I found **no verified 1.5B scores for CyberMetric, SecBench or CTIBench** [U]. Treat these as noise-dominated unless the base sits well above 25% (MMLU 60.9 is fine).
- **GSM-Symbolic P1/P2 for weak models.** The paper's Table 1 shows Gemma-2b at 8.2% (Symbolic), 3.6% (P1) and 1.5% (P2) [V]. The paper has **no Qwen2.5-1.5B row**; I searched and found none [V as absence]. A re-analysis cited in the paper's appendix (Ivanova et al. 2025) finds many per-model deltas statistically non-significant [V that it is cited, S on content].
- **PutnamBench and ProofNet at 1.5B.** I found no data [U].

## 2. Reasoning-robustness and contamination detectors

| Detector | What it tells you | Verified facts | Fit for 1.5B |
|---|---|---|---|
| **MATH-500 prefix-completion** ([2507.10532](https://arxiv.org/html/2507.10532v3)) | Memorisation of MATH-500 | Qwen2.5-Math-7B regenerates the remaining 40% from a 60% prefix at **54.60% exact match** [S, v2]. Earlier version used a 40% prefix [S]. A clean synthetic set (RandomCalculation) shows no such effect [S]. | Directly implementable as a detector. **No 1.5B number found** [U]. Run it on our own checkpoints. |
| **Spurious-rewards probe** ([2506.10947](https://arxiv.org/html/2506.10947)) | Whether RL gains are real or elicitation of memorised or code-style behaviour | Random and incorrect rewards gave large MATH-500 and AMC gains on Qwen2.5-Math models. The random-reward AMC gain at 1.5B was only +4.9, and slower [V]. Spurious rewards mostly fail on Llama and OLMo [V]. | Use as a control: a Qwen-1.5B gain that a random-reward run reproduces is not capability. |
| **MATH-Perturb** ([2502.06453](https://arxiv.org/html/2502.06453v2)) | Robustness to hard perturbations of Level-5 MATH | Two splits of 279 problems. Qwen2.5-Math-7B-Instruct scores 58.78 on the originals and **27.24** on MATH-P-Hard [V]. Phi-3.5-mini scores 26.16 then 14.34 [V]. The abstract reports 10–25% drops across models [S]. | **No 1.5B rows found** [U]. n=279 gives SE of about 2.7 points near 27%. Expect a compressed range at 1.5B (my inference). |
| **GSM-Symbolic P1/P2** ([2410.05229](https://arxiv.org/html/2410.05229v2)) | Sensitivity to added clauses | Accuracy falls and variance rises from M1 to Symbolic to P1 to P2 [V]. | Contested statistically (see 1b). Use only with ≥50 template draws and CIs, and expect floors for weak models. |
| **Omni-MATH** ([2410.07985](https://arxiv.org/html/2410.07985v1)) | Stratified difficulty (4,428 problems, 33 sub-domains, 10+ difficulty levels) | o1-mini scores 60.54% and o1-preview 52.55% [S]. The best open model at the time scored 36.2% [S]. It needs an LLM judge (GPT-4o or the 7B Omni-Judge, >91% consistency with GPT-4o [V]). | **No 1.5B tier numbers found** [U]. Contamination: DeepScaleR **trains on Omni-MATH** [V, HF card metadata lists `KbsdJames/Omni-MATH`], so it is invalid as a held-out set for DeepScaleR-derived checkpoints. |
| **AIME24 contamination** ([MathArena 2505.23281](https://arxiv.org/html/2505.23281v3)) | AIME 2024 is flagged as significantly contaminated across leading LLMs | MathArena evaluates only on post-release competitions [S]. | Use AIME25 and HMMT Feb 2025 as the clean slice for Qwen2.5-era models (cutoff discussion below). |
| **OlympiadBench** | Hard olympiad problems | R1-Distill scores 43.3, DeepScaleR 50.0 [V]. | Good mid-range signal. Contamination status vs Qwen2.5 is unstudied in what I found [U]. |
| **Run-to-run variance** ([2506.04734](https://arxiv.org/html/2506.04734v1)) | Eval-config sensitivity of R1-Distill-family models | AIME24 control-group score for R1-Distill-1.5B is 31.2, versus 28.8–28.9 elsewhere [S]. Repeated-trial fluctuation was 0.1–0.7 points on GPQA-D for larger models [V]. | **Claim that 1.5B has the largest fluctuation is [S] only.** Fix vLLM version, temperature, top-p and max tokens, and report seed CIs. |
| **LiveBench** ([repo](https://github.com/livebench/LiveBench)) | Monthly-refreshed, objectively scored questions | Not all questions of the 2025-04-25 release were public on HF; the 2024-11-25 release was the latest fully public set [S]. | Treat as a contamination-limited tracker. The newest slice may not be downloadable. |

Temporal cutoffs implied by the sources:
- **Qwen2.5-Math** technical report is dated 2024-09 [V].
- **Qwen2.5-Coder** technical report is dated 2024-09 [V].
- **R1-Distill** was released 2025-01-21 [V, MathArena page].
- **DeepScaleR-Preview** was released 2025-02-10 [V].
- **AIME 2025 and HMMT Feb 2025** were held in Feb 2025, after the R1 release but around DeepScaleR's. For DeepScaleR, AIME25 is clean only because the training set stops at AIME 1984–2023 [V]. Confirm with the authors that nothing from 2025 leaked.

## 3. Engineering matrix

### 3a. Decontamination

| Method | What the sources say | Recommendation |
|---|---|---|
| N-gram overlap | Qwen2.5-Math uses 13-gram matching [S]. Qwen2.5-Coder uses a 10-gram word-level filter against HumanEval, MBPP, GSM8K and MATH [S]. Qwen2 reports this misses many math and code duplicates, with a high false-negative rate [S]. Phi-4 uses a hybrid 13-gram and 7-gram scheme [S]. | Use as a baseline. Report its false-negative caveat. |
| Embedding or semantic overlap | Not found in these sources [U] | Add a cheap embedding-similarity pass for paraphrased MATH and AIME items. |
| AST or hash overlap for code | **I found no primary source** for AST-hash decontamination [U] | My engineering proposal, not a literature result: normalise identifiers and literals, hash subtrees, and flag any overlap above a threshold. Validate on known-leaked pairs before trusting it. |
| Temporal cutoffs | MathArena and LiveBench rest on this [S] | Primary control. Keep a per-model dated table of training-data and benchmark release dates. |
| Behavioural probes | Prefix completion and RandomCalculation [S]; spurious-reward control [V] | Run on every checkpoint, since n-gram filtering alone cannot clear Qwen2.5 on MATH-500. |

### 3b. Sandboxing

| Option | Verified facts | Notes for us |
|---|---|---|
| Rootless Docker + `--network=none` | Shares the host kernel. I found no source in this session for its startup cost [U]. | Weakest boundary. Acceptable only with seccomp, no capabilities, read-only rootfs, and CPU/memory/PID limits (standard hardening, not sourced here). |
| gVisor (runsc) | A user-space application kernel. An escape needs one bug in the Sentry plus one in the host kernel, since they share no code [S, [gVisor docs](https://gvisor.dev/docs/architecture_guide/security/)]. Runs unprivileged. Apache-2.0 [V]. The docs add that a sandbox is not a substitute for secure architecture [S]. | Overhead is concentrated in syscalls, network and file I/O. Sources disagree (5–10% vs 10–30%) [S], so benchmark it ourselves. Needs no KVM. |
| Firecracker microVM | Uses KVM; per-VM guest kernel [V, [README](https://github.com/firecracker-microvm/firecracker)]. Apache-2.0 [V]. The SPECIFICATION file states a VMM memory overhead for a 1-vCPU, 128 MiB VM; the extracted text was cut off before the figure, so I'm not quoting a number [V that it exists, U on value]. | Strongest isolation. Requires `/dev/kvm` on the host, so confirm it is available on the B200 hosts. |

For RL-style rollouts the per-execution startup cost likely dominates, so pool warm sandboxes. That is a generic recommendation from the sources' commentary [S].

### 3c. Licensing

| Asset | License | Tag and source |
|---|---|---|
| Qwen2.5-1.5B, Qwen2.5-Math-1.5B | Apache-2.0 | [V] HF API |
| Qwen3-1.7B | Apache-2.0 | [V] HF API |
| DeepSeek-R1-Distill-Qwen-1.5B, DeepScaleR-1.5B-Preview | MIT | [V] HF API |
| Kimina-Prover model cards | **Not retrieved** (HF API returned errors) | [U] check the cards directly |
| Kimina-Prover-Preview GitHub repo | No license detected by GitHub | [V]. Do not assume permissive. |
| kimina-lean-server | MIT | [V] |
| DeepScaleR-Preview-Dataset | MIT | [V] |
| Omni-MATH | Apache-2.0 (HF); GitHub repo has no declared license | [V] |
| OlympiadBench | MIT (GitHub); Apache-2.0 (HF `Hothan/OlympiadBench`). The two disagree. | [V] |
| MATH-Perturb code | Apache-2.0 | [V]. The HF dataset card could not be read [U]. |
| **GSM-Symbolic** | HF dataset **CC BY-NC-ND 4.0**; GitHub repo license is "NOASSERTION" | [V]. **Non-commercial and no-derivatives. Regenerating or modifying templates for training or redistribution is risky.** |
| MathArena data (AIME25, HMMT Feb 2025) | **CC BY-NC-SA 4.0** | [V] HF API. Code is MIT [V]. |
| AIME problems themselves | **Copyrighted by MAA** per AoPS pages [S]. Third-party dataset licences don't settle whether MAA authorised redistribution [S]. | Treat as evaluation-only. Don't redistribute the text. Verify with MAA before any commercial use. |
| AIME 2024 on HF (`Maxwell-Jia`) / AIME 2025 mirrors | MIT / MIT (`opencompass`) / Apache-2.0 (`math-ai`) | [V]. These licences were granted by uploaders, not MAA. |
| LiveBench code | Apache-2.0. Data licence not retrieved. | [V] for code, [U] for data |
| SWE-bench, SWE-smith, SWE-Gym, CyberGym, PrimeVul, LiveCodeBench | MIT, MIT, Apache-2.0, Apache-2.0, MIT, MIT (repos) | [V] GitHub API |
| SWE-bench Verified, CyberGym, MATH-500 (HF) datasets | No licence in HF metadata | [V]. Underlying repos are permissive. |

### 3d. Compute cost

None of this was measured. It is arithmetic on the token counts above and on assumptions I'm flagging as [U].

- **Assumption [U]:** vLLM on one B200 sustains about 30–60k generated tokens/s aggregate for a 1.5B model at high concurrency. No source here gives a B200 number, so treat it as a placeholder to calibrate with a short benchmark run.
- **AIME24 + AIME25, avg@16, R1-Distill-class:** 60 problems × 16 × about 17k tokens is about 16M tokens, which is **roughly 5–9 GPU-minutes** [U]. Token length comes from the MathArena figure [V].
- **HMMT Feb 2025, avg@16:** 30 problems × 16 × about 23k tokens is about 11M tokens, **roughly 3–6 GPU-minutes** [U].
- **MATH-500 avg@4:** about 2,000 generations. I assumed about 4k tokens each, which is not sourced, so roughly **2–4 GPU-minutes** [U].
- **Non-reasoning base evals (GSM8K, MATH, HumanEval, MBPP):** under a few GPU-minutes in total [U].
- **Omni-MATH:** the judge pass is the cost. Using the 7B Omni-Judge on 4,428 problems adds a second model load [U on time].
- **CPU wall-clock on 30 vCPUs [U]:**
  - HumanEval, MBPP and LCB test execution should take minutes.
  - miniF2F at pass@32 is 244 × 32 = 7,808 Lean checks. I did not find a per-check time. At about 20 s CPU each it would take about 90 minutes on 30 vCPUs, but that per-check figure is my guess.
  - SWE-bench Verified at 500 instances is dominated by per-instance Docker environment builds and test runs. I have no verified timing, so don't plan around any number until it is benchmarked.

## 4. Unverified items for Neon and Astra auditors

1. Every B200 throughput, GPU-minute and CPU wall-clock figure in 3d. These are my estimates, not measurements.
2. No 1.5B result found for SWE-bench Verified, CyberGym, Cybench, PutnamBench or ProofNet. Floor claims are inference.
3. No verified 1.5B score for CyberMetric, SecBench, CTIBench, PrimeVul (paired), MATH-Perturb or Omni-MATH tiers.
4. No Qwen2.5-1.5B row in the GSM-Symbolic paper. GSM-Symbolic significance caveat comes from a cited re-analysis I did not read in full.
5. Qwen2.5-Math-1.5B-Instruct CoT/TIR numbers are from a search extraction, not from the source table.
6. Qwen2.5-Math-1.5B base AIME24 and AIME25: a noisy-rewards paper (arXiv 2510.00915) appears to list about 9.4 and 0.4, with MATH-500 about 46.4. The table was garbled, so I'm not using these. The 46.4 conflicts with the 36.2 from Spurious Rewards, which again shows harness dependence.
7. Run-to-run variance claim that the 1.5B model fluctuates most is from a search summary only.
8. Small-model SWE results (4B-class at 38.9–41.6%, SWE-Gym 10.6% and 20.6%) come from search snippets. Some of those 2026 preprints I could not open.
9. 2026-dated papers cited via search (PrimeVul paired-correct for Qwen3-32B-PrimeVul, GSM-Symbolic re-analysis) were not opened.
10. Kimina model-card licences, LiveBench data licence and the MATH-Perturb HF dataset licence were not retrieved.
11. Firecracker memory-overhead figure: the spec text was truncated. I'm not quoting it.
12. gVisor and Firecracker startup times and overheads: the sources conflict or are blog-level [S].
13. AST-hash decontamination has no literature source. It is my design proposal and needs validation on known-leaked pairs.
14. The MAA position on third-party AIME reuse was not found. All licences above for AIME mirrors are uploader claims.
15. Contamination status of OlympiadBench, AMC and HMMT against Qwen2.5 pretraining is not established in what I read.

**Sources**
- [Qwen2.5 Technical Report](https://arxiv.org/html/2412.15115v1)
- [Qwen2.5-Math Technical Report](https://arxiv.org/html/2409.12122v1)
- [Qwen2.5-Coder Technical Report](https://arxiv.org/html/2409.12186v1)
- [DeepSeek-R1 paper](https://arxiv.org/html/2501.12948v1)
- [DeepScaleR-1.5B-Preview model card](https://huggingface.co/agentica-org/DeepScaleR-1.5B-Preview)
- [Kimina-Prover Preview paper](https://arxiv.org/html/2504.11354v1)
- [Kimina-Prover HF blog](https://huggingface.co/blog/AI-MO/kimina-prover)
- [Spurious Rewards](https://arxiv.org/html/2506.10947)
- [Reasoning or Memorization?](https://arxiv.org/html/2507.10532v3)
- [GSM-Symbolic](https://arxiv.org/html/2410.05229v2)
- [MATH-Perturb](https://arxiv.org/html/2502.06453v2)
- [Omni-MATH](https://arxiv.org/html/2410.07985v1)
- [MathArena paper](https://arxiv.org/html/2505.23281v3)
- [MathArena R1-Distill-1.5B page](https://matharena.ai/models/deepseek_deepseek_distill_1_5b)
- [Evaluation is All You Need](https://arxiv.org/html/2506.04734v1)
- [PrimeVul](https://arxiv.org/html/2403.18624v2)
- [R2Vul](https://arxiv.org/html/2504.04699v2)
- [CyberGym](https://arxiv.org/html/2506.02548v2)
- [gVisor security model](https://gvisor.dev/docs/architecture_guide/security/)
- [Firecracker](https://github.com/firecracker-microvm/firecracker)
- [LiveBench](https://github.com/livebench/LiveBench)