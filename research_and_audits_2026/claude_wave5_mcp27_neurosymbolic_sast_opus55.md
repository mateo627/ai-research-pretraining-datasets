I checked every headline number below against the paper's own tables (arXiv HTML) or official repo pages, not just abstracts. Where a paper contradicts itself, both values are shown. Anything I could not confirm is marked **[UNVERIFIED]** and collected in §6 for the Gemini 4 Neon and GPT-6.2 Astra auditors. I did not create, edit or run anything.

---

## 1. Benchmarks for LLM + static/symbolic analysis hybrids (2024–2026)

### 1a. IRIS (Li, Dutta, Naik — ICLR 2025): CodeQL plus an LLM that infers taint specs and filters alerts
Sources: [arXiv v3 HTML](https://arxiv.org/html/2405.17238v3), [ICLR proceedings](https://proceedings.iclr.cc/paper_files/paper/2025/file/582d4e27fa24168f3af1f4582655034b-Paper-Conference.pdf), [repo](https://github.com/iris-sast/iris), [CWE-Bench-Java](https://github.com/iris-sast/cwe-bench-java)

**Setup**
- Benchmark: CWE-Bench-Java v1, 120 CVEs, one per project, averaging about 300K lines of code.
- CWE split: CWE-22 has 55, CWE-78 has 13, CWE-79 has 31, CWE-94 has 21.
- Analysis engine: CodeQL 2.15.3, patched to add a throw→catch dataflow edge.

| Method | Detected/120 | Detection rate | Avg FDR | Avg F1 |
|---|---|---|---|---|
| CodeQL alone | 27 | 22.50% | 90.03% | 0.076 |
| IRIS + GPT-4 | 55 | 45.83% | 84.82% | **0.177** |
| IRIS + Llama-3 70B | 54 | 45.00% | 90.96% | 0.113 |
| **IRIS + DeepSeekCoder 7B** | **52** | 43.33% | 95.40% | 0.062 |
| IRIS + Llama-3 8B | 41 | 34.17% | 95.55% | 0.058 |
| IRIS + Qwen2.5-Coder 32B | 47 | 39.17% | 92.38% | 0.097 |
| IRIS + Gemma-2 27B | 45 | 37.50% | 91.23% | 0.100 |
| IRIS + GPT-3.5 | 47 | 39.17% | 90.42% | 0.096 |
| Infer / SpotBugs / Snyk | 0 / 4 / 23 | — | — | — |

**How the scores are defined**
- A finding is a true positive if its path passes through a fix-modified method.
- Recall is counted per project (1 if any true path is found, else 0).
- The authors call FDR an upper bound. A manual check of 50 GPT-4 alarms found 27 with a plausible attack surface, giving an estimated FDR of about 46%.

**Other results**
- Spec ablation with GPT-4: LLM-inferred sources plus CodeQL sinks finds 36; LLM sources plus LLM sinks finds 55.
- On the latest versions of 30 projects, IRIS found 4 new vulnerabilities.

**Version note**
- The arXiv and proceedings versions say 7 LLMs were tested; OpenReview says 8.
- An older arXiv v1 listed DeepSeekCoder 33B, Mistral 7B and Gemma 7B; v3 drops them.

**Current state of the repo (2025–26)**
- IRIS v2 adds 7 more CWEs.
- CWE-Bench-Java has grown to **213 CVEs across 49 CWEs**, with Docker images for 189 of them.
- Hand-written source/sink annotations exist for 50 CVEs.
- The README gives **no new detection numbers [UNVERIFIED for any v2 metrics]**.
- The recommended CodeQL version is now 2.23.2.

### 1b. RepoAudit (Guo, Wang, Xu, Su, Zhang — ICML 2025): compilation-free agent with a dataflow validator
Sources: [ICML poster](https://icml.cc/virtual/2025/poster/45170), [arXiv](https://arxiv.org/abs/2501.18160), [repo](https://github.com/PurCL/RepoAudit)

**Benchmark:** 15 C/C++ projects (null-pointer dereference, memory leak, use-after-free), averaging 251K lines of code, with 21 known bugs.

The precision figure changed between versions:

| Version | Model | TP | FP | Precision | Cost / time per project |
|---|---|---|---|---|---|
| v3 / ICML (May 2025) | Claude 3.5 Sonnet | 40 | 11 | **78.43%** | $2.54 / 0.44 h |
| v2 (Jan 2025) | Claude 3.5 Sonnet | 38 | 20 | 65.52% | $2.54 / 0.44 h |
| v2 | DeepSeek R1 | 44* | 14 | 75.86% | $0.57 / 4,572 s |
| v2 | GPT-4 Turbo | 14 | 25 | 35.90% | $3.47 |

\*The v2 table rows add up to 43, not 44.

**Baselines (v2)**
- Single-function LLM prompting found **1 bug**; multi-function prompting found 10.
- Meta Infer could only be run on 8 projects (7 TP, 2 FP).
- Amazon CodeGuru found **0 TP and 18 FP**.

**Ablations (Claude)**
- Without program abstraction: 21 TP, 41 FP, 33.87% precision.
- Without the validator: 38 TP, 41 FP.

**In the wild:** 185 new bugs found, 174 of them confirmed or fixed. Recall is not reported.

### 1c. LLMDFA (Wang et al. — NeurIPS 2024): compilation-free dataflow analysis
Sources: [arXiv HTML](https://arxiv.org/html/2402.10754), [NeurIPS](https://proceedings.neurips.cc/paper_files/paper/2024/file/ed9dcde1eb9c597f68c1d375bbecf3fc-Paper-Conference.pdf), [repo](https://github.com/chengpeng-wang/LLMDFA)

**How it works**
- Source/sink extraction is done by tree-sitter scripts that the LLM writes (synthesis).
- Each function's dataflow is summarised with few-shot chain-of-thought prompting.
- Path feasibility is checked by LLM-written Python/Z3 scripts, with up to 3 repairs before falling back to the LLM's own judgment.

**Juliet Java results with gpt-3.5 (Precision / Recall / F1)**

| Bug type | LLMDFA | CodeFuseQuery | Pinpoint |
|---|---|---|---|
| Divide-by-zero | 73.75 / 92.16 / 0.82 | 29.41 / 81.08 / 0.43 | 93.78 / 63.19 / 0.76 |
| XSS | 100 / 92.31 / 0.96 | 92.26 / 79.67 / 0.86 | 100 / 47.49 / 0.64 |
| OS command injection | 100 / 78.38 / 0.88 | 87.46 / 54.05 / 0.67 | 100 / 31.35 / 0.48 |

- With GPT-4, F1 is 0.87, 0.99 and 0.94 for the same three bug types.
- **Extraction phase:** 100/100 for every bug type and every LLM.

**Other benchmarks**
- **TaintBench (Android):** the table reports 75.38 / 61.25 / 0.67, but the introduction says 74.63 / 60.24.
- **Juliet C/C++:** F1 of 84.77%, 92.92% and 83.98%.
- **SecBench.js:** the table says 92.52% precision and 71.74% recall; the text says 92.54%.

**Model and cost notes**
- The headline "87.10% P / 80.77% R" in the abstract appears to be the mean of the four gpt-3.5 settings. This is my inference.
- **No open or small models were tested.**
- Total experiment cost was $1,622.

### 1d. False-positive triage benchmarks for alerts from CodeQL, Semgrep, Joern and others

**Sifting the Noise** — [arXiv 2601.22952](https://arxiv.org/html/2601.22952), ISSTA 2026 / PACMSE

How the scanners themselves score on the OWASP Benchmark v1.2 (2,740 cases):

| Tool | Precision | Recall | F1 | False-positive rate |
|---|---|---|---|---|
| CodeQL 2.23.7 | 60.3 | 97.0 | 74.4 | 68.2% |
| Semgrep 1.145.0 | 56.3 | 90.4 | 69.4 | 74.8% |
| SonarQube | 51.9 | 95.6 | 67.3 | 94.6% |
| Joern 4.0.454 | 54.7 | 8.2 | 14.3 | 7.2% |

- **Union of all four tools:** 98.3% false-positive rate, although the abstract says "over 92%".
- **Best agent setup (SWE-agent + Claude Sonnet 4):** cuts the remaining false-positive rate to 6.3%, but **keeps only 77.7% of true vulnerabilities (22.25% missed)**. Misses reach 77–85% for CWE-327, CWE-328 and CWE-501.
- **Vul4J** (50 CodeQL alerts): best F1 is 83.3, from GPT-5 + Aider.
- **OSS-Fuzz projects dated after the model's training cutoff:** F1 95.5.
- It includes contamination probes (see §3c).

**ZeroFalse** — [arXiv 2510.02534](https://arxiv.org/html/2510.02534): an LLM gives a verdict on each CodeQL alert. Here the positive class is inferred to be "this alert is a false positive."

| Model | OWASP F1 | OpenVuln F1 (58 alerts) |
|---|---|---|
| grok-4 | 0.912 | 0.923 |
| gemini-2.5-pro | 0.910 | 0.372 |
| gpt-5 | 0.811 | 0.955 |
| **gpt-oss-20b (21B total / 3.6B active)** | 0.884 (recall 0.900) | 0.904 (recall 0.943) |
| deepseek-r1-distill-llama-70b | 0.712 | 0.655 |
| mixtral-8x7b | 0.217 | 0.769 |

**Tencent industrial study** — [arXiv 2601.18844](https://arxiv.org/html/2601.18844v1): 433 alarms from Tencent's in-house analyzer (328 false, 105 real).
- The best method is **LLM4PFA**, a hybrid that checks path feasibility. It removes 94–98% of false alarms with recall of 0.75–0.88.
- Best combinations: Qwen-3-Coder reaches F1 0.86 at $0.0056 per alarm; DeepSeek-R1 reaches recall 0.86.
- Prompting the LLM alone tops out at F1 0.37–0.57.
- **LineVul labels every alarm as a false positive (precision and recall both 0).**

**LLM4PFA** — [arXiv 2506.10322](https://arxiv.org/abs/2506.10322): SAFP-Bench-C, 364 warnings from CodeQL, Infer and Cppcheck, of which 45 are real bugs.
- Filters 72–96% of false positives.
- Misses 3 of the 45 real bugs.

**BugLens** ([ASE 2025](https://www.cs.ucr.edu/~zhiyunq/pub/ase25_buglens.pdf)) and **LLift** ([OOPSLA 2024](https://dl.acm.org/doi/10.1145/3649828))
- BugLens, on Linux and Android kernel taint warnings: precision rises from **0.10 to 0.72**, with 4 new bugs and CVE-2025-47350.
- LLift, on UBITect use-before-initialisation cases: **50% precision** (13 of 26) and 100% recall on known bugs.
- For comparison, UBITect alone has a precision of 0.02 or a recall of 0.

**Evident ("Hitchhiker's Guide Part III")** — [arXiv 2606.15122](https://arxiv.org/abs/2606.15122)
- Here the LLM only builds a test harness; Frama-C/Eva makes the decision.
- On 200 Android kernel warnings, it filters **48.8–63.8% of false alarms with zero confirmed bugs missed**.
- When the LLM makes the final call instead (GPT-5.5), **27.5–45.0% of real bugs are missed**.

**Other hybrids worth knowing**
- **NESA/LLMSA** ([arXiv 2412.14399](https://arxiv.org/abs/2412.14399)), a Datalog-style policy language: TaintBench P 66.27 / R 78.57 / F1 0.72.
- **KNighter** ([SOSP 2025](https://arxiv.org/abs/2503.09002)) synthesises Clang Static Analyzer checkers: 92 new kernel bugs, 77 confirmed, 30 CVEs. **No false-positive rate is stated in the abstract.**

---

## 2. Why "static analyzer + compact model" avoids the 0% floor

**Evidence that end-to-end auditing collapses toward zero:**
- **PrimeVul** ([ICSE 2025](https://arxiv.org/html/2403.18624)): a model must flag the vulnerable function and clear its patched twin (pair-correct, "P-C").
  - Fine-tuned 7B models trained on BigVul and tested on PrimeVul score P-C of **0.89%** (StarCoder2-7B) and **1.24%** (CodeGen2.5-7B).
  - Their F1 falls from 68.26% to **3.09%**.
  - Even trained on PrimeVul itself, P-C is only 2.30–3.01%.
  - GPT-4 with chain-of-thought reaches P-C 12.94%. **Random guessing scores 22.70%.**
- **Pair-benchmark protocol study** ([arXiv 2609.32890](https://arxiv.org/abs/2609.32890)), 68 models from 1.5B to 36B:
  - For 37 of 68 models, the gap between correct and reversed pairs is not distinguishable from zero.
  - Function-level F1 tracks how often a model flags anything (ρ = +0.86), not whether it gets pairs right (+0.16).
- **Repository scale:**
  - VLoc Bench ([arXiv 2609.15939](https://arxiv.org/abs/2609.15939)): the best system reaches file-level F1 of 0.229, and 38.4% of tasks were solved by no model.
  - SecVulEval: the best statement-level F1 is 23.83%.
  - RepoAudit's single-function prompting found 1 bug.
  - CodeGuru found 0 TP; Infer found 0 of 120 on CWE-Bench-Java.

**Why the hybrid works:**
1. **The scanner sets a recall floor.** Recall can never be lower than the analyzer's own (CodeQL alone finds 27 of 120). The LLM only adds candidates or removes them; it never has to find a vulnerability from scratch.
2. **Each decision becomes a small, local classification.** "Is this API a source, sink or sanitizer?" or "Is this alert real?" are questions where small models still carry signal. Whole-program reachability, aliasing and cross-function composition stay with the symbolic engine.
   - In IRIS, a **7B model reaches 52 of 120 detections, against 55 for GPT-4.**
   - The paper's ablation with GPT-4 specs shows LLM-inferred sources alone lift detections from 27 to 36. I am inferring that small models' gains come from the same mechanism.
3. **Removing the symbolic part sinks precision.** In RepoAudit, precision falls from 78.43% (v3; 65.52% in v2) to 33.87% without program abstraction.

**What the hybrid does not fix:**
- Precision does not carry over to small models. DeepSeekCoder 7B has a 95.40% false discovery rate and F1 0.062, worse than CodeQL's 0.076.
- IRIS reports that its contextual filter made small models *worse*, because they tend to answer "vulnerable."
- Any filter where the LLM makes the final call suppresses real bugs: 22.25% in Sifting the Noise, 27.5–45% in Evident's baselines, and roughly 12–25% recall loss in the Tencent study.
- **Takeaway:** a compact model works best on the *spec-inference* side, where it raises recall. On the *filtering* side it should only prune when a symbolic check confirms the alert is infeasible (the Evident or LLM4PFA pattern), not on its own verdict.

**Evidence on 1.5B–7B models specifically (sparse):**
- IRIS: DeepSeekCoder 7B and Llama-3 8B results, in the table above.
- ZeroFalse: gpt-oss-20b, which has only 3.6B active parameters but needs about 21B total in memory.
- Neuro-symbolic fine-tuning ([arXiv 2610.35477](https://arxiv.org/abs/2610.35477)): Qwen2.5-Coder-7B verdict accuracy goes from 4.8% to 96.6%. **Caveat: the prompt includes the evidence and the verdict, so this does not measure detection.**
- VulnLLM-R-7B (Apache-2.0, built on Qwen2.5-7B-Instruct): the authors claim state-of-the-art results. Independent studies (2609.32890, 2611.28584) find it close to the null rule on pairs. **Those figures came from search snippets [UNVERIFIED in full text].**
- **I found no published hybrid pipeline evaluated with a 1.5B model.** Treat 1.5B feasibility as an open question.

---

## 3. Repos, licenses, toolchains and contamination

### 3a. Licenses

| Component | License | Caveat |
|---|---|---|
| **CodeQL CLI** | Proprietary [GitHub CodeQL Terms](https://github.com/github/codeql-cli-binaries/blob/main/LICENSE.md) | See notes below this table |
| CodeQL queries/libs (github/codeql) | MIT **[UNVERIFIED this session]** | — |
| Semgrep CE engine | LGPL-2.1 | — |
| **Semgrep-maintained rules** | Semgrep Rules License v1.0 (not open source) | [Since Dec 2024](https://semgrep.dev/blog/2024/important-updates-to-semgrep-oss/): internal use only, no distribution, no SaaS |
| Opengrep | LGPL-2.1, forked from Semgrep v1.100.0 | Rules fork predates the license change |
| Joern | Apache-2.0 | — |
| Clang Static Analyzer | Apache-2.0 WITH LLVM-exception | — |
| Infer | MIT | Java support may pull in GPL components |
| SVF | **AGPL-3.0** in LICENSE.TXT | The website still says GPLv3, which conflicts |
| IRIS / CWE-Bench-Java | MIT | The 120–213 upstream projects keep their own licenses (my inference) |
| RepoAudit, LLMDFA | "Purdue license" | **Terms not read [UNVERIFIED]** |
| ZeroFalse | MIT per search snippet | **Not confirmed on the repo page [UNVERIFIED]** |
| Vulnhuntr (Protect AI, likely the "VulnHunter" you meant) | AGPL-3.0 | Python only; no published precision/recall |
| VulnLLM-R-7B | Apache-2.0 | — |

**CodeQL CLI restrictions, from the license text:**
- Free for academic research and for OSI-licensed codebases only.
- Automated or CI use is allowed only for open-source code hosted on GitHub.com.
- **No use on any non-open-source codebase without a paid GitHub Advanced Security / Code Security license.**
- No redistribution and no offering it as a hosted service.
- The terms say nothing either way about sharing generated databases or results.

**Practical consequence:** IRIS, ZeroFalse, Sifting the Noise and BugLens (CodeQL-OOB) are fine for research on open-source code. Shipping a 7B CodeQL triager to run on private code is not allowed without a license. Joern, Clang Static Analyzer, Infer and Opengrep with your own rules are the unencumbered alternatives. SVF's AGPL matters if you run it as a network service.

### 3b. Benchmarks whose names did not resolve
- **"SecBench-Java/C" does not exist under that name.** The nearest matches are:
  - SecBench.js (the JavaScript set used by LLMDFA).
  - SEC-bench (NeurIPS 2025, PoC and patch tasks).
  - SecVulEval (C/C++).
  - CASTLE: 250 C micro-benchmarks covering 25 CWEs, comparing 13 static analyzers with 10 LLMs. Its per-tool scores are **[UNVERIFIED]**.
- **"VulnHunter"**: I found no peer-reviewed paper with that name.

### 3c. Contamination risks
- **Highest risk:** Juliet (LLMDFA strips comments and obfuscates names), the OWASP Benchmark (descriptive test names), and fixes for public CVEs (CWE-Bench-Java, Vul4J, OpenVuln).
- **Only Sifting the Noise actually tests for it:**
  - Asking the model with only the filename gives chance accuracy (49.8–51.6%).
  - None of 15,636 agent trajectories mention prior exposure.
  - Data dated after the training cutoff still gives F1 95.5.
- IRIS, RepoAudit and ZeroFalse do not discuss contamination.
- VulnLLM-R trains on PrimeVul, Juliet and SecLLMHolmes and then evaluates on related sets, so leakage between training and test splits is a concern.
- RealVuln ([arXiv 2604.13764](https://arxiv.org/abs/2604.13764)) uses capture-the-flag apps and is maintained by the vendor of its top-ranked tool, a conflict of interest.

---

## 6. Checklist for the auditors (Gemini 4 Neon, GPT-6.2 Astra)

Items I could not confirm:
1. RepoAudit precision with o3-mini (82.35%) and the 88.46% figure. OpenReview blocked my fetch.
2. Any IRIS v2 / 213-CVE detection metrics.
3. PrimeVul pairwise numbers for VulnLLM-R-7B from 2609.32890 and 2611.28584 (search snippets only).
4. CASTLE per-tool scores.
5. KNighter false-positive rate.
6. The exact terms of the "Purdue license" on RepoAudit and LLMDFA.
7. ZeroFalse's repo license.
8. MIT license on github/codeql queries.
9. When SVF switched from GPL to AGPL.
10. QASecClaw F1 of 90.93 vs Semgrep's 78.39 (snippet only).
11. CQLLM: "Qwen2.5-7B / Qwen3-8B score zero on all metrics" (preprint snippet only).

Internal inconsistencies in the papers themselves:
- LLMDFA: TaintBench figures differ between table and introduction; the 92.52 vs 92.54 precision; F1 gain of +0.35 vs +0.36.
- Sifting the Noise: 98.3% vs ">92%" for the combined false-positive rate.
- IRIS: 7 vs 8 LLMs tested.
- RepoAudit v2: DeepSeek R1 rows sum to 43 TP, text says 44.

---

### Blocked on me
Nothing.

### Changed
Nothing. No files were created or edited, and no jobs were run.

### Found
- **Neurosymbolic pipelines stay well above zero where end-to-end models don't.**
  - IRIS with a 7B model finds 52 of 120 (43%).
  - End-to-end detectors score P-C of 0.9–3% on PrimeVul, against 22.7% for random guessing.
- **Compact models in these pipelines raise recall but not precision.** IRIS with a 7B model has a 95.4% false discovery rate.
- **Filters where the LLM has the final say hide 22–45% of real bugs. Filters checked by a symbolic tool (Evident) miss none.**
- **CodeQL's license rules out private-code deployment without a paid license.** Joern, Clang Static Analyzer, Infer and Opengrep are the unencumbered alternatives.