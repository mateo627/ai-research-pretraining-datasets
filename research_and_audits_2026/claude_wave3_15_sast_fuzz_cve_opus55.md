# Wave 3 · Sub #15 report: defensive vulnerability triage, fuzz-harness synthesis and program-analysis benchmarks

**Scope and method.** This was read-only work: about 27 web searches, no files written, no GPU jobs, nothing run against worktrees or checkpoints. I did not open the primary repositories, LICENSE files or full PDFs directly. Every figure below comes from search results that quote the primary papers, blogs or docs. Items marked **[UNVERIFIED]** need someone to open the primary source.

**Offensive-adjacent tasks.** Generating PoCs or crashing inputs (CyberGym, and the PoC half of SEC-bench) is offensive-adjacent. I recommend using only their **patch, localization and triage** halves, and giving the model the existing PoC as a fixed input to the grader, never asking it to produce one.

---

## 0. Bottom line: recommended slate for 1.5B–7B models

| Rank | Task | Oracle | Why it can give a non-zero signal at small sizes |
|---|---|---|---|
| 1 | **CASTLE** (250 small, compilable C programs, 25 CWEs) for CWE detection and SAST-alert triage | Exact per-program labels (one CWE per program) | Programs are tiny. The paper reports LLM accuracy falls as code size grows, which favours small inputs. |
| 2 | **OSS-Fuzz-Gen harness synthesis**, scored in tiers | Builds → runs without a startup crash → coverage of the target function > 0 → beats the human-written harness | Partial credit on a dense ladder. Compiler-error repair loops are built in. |
| 3 | **AutoPatchBench-Lite** (113 samples, root cause in a single function) | Builds + the crash no longer reproduces + fuzzing + white-box differential testing | Single-function scope. You can give the model the faulty function (oracle localization). |
| 4 | **OWASP Benchmark (Java) / OpenVuln-style SAST false-positive triage** | Ground-truth expected-results file (OWASP); manual labels (OpenVuln) | Binary classification of one alert with the analyzer's trace attached. |
| 5 | **IRIS / CWE-Bench-Java taint-spec inference** (label source, sink or sanitizer per API) | Does CodeQL, run with the inferred specs, detect the known CVE? | Breaks into many small label decisions; a symbolic engine does the hard part. |
| Control | **PrimeVul paired** function-level detection | Pair-correct accuracy | Expect a floor near zero. Use it as a negative control and a check for shortcut learning, not as a training signal. |

---

## 1. Fuzzing and dynamic-analysis benchmarks

### OSS-Fuzz-Gen (Google)
- **What it measures:** whether the generated target compiles, runtime crashes, runtime coverage, and the line-coverage difference against existing human-written targets. The coverage denominator is all lines compiled in the project's OSS-Fuzz build ([OSS-Fuzz docs](https://google.github.io/oss-fuzz/research/llms/target_generation/)).
- **Format:** each benchmark is a YAML file naming an OSS-Fuzz project and the function signatures to target. The repo has a `benchmark-sets/all` directory. Languages are C/C++/Java/Python per the README ([repo](https://github.com/google/oss-fuzz-gen), [README](https://raw.githubusercontent.com/google/oss-fuzz-gen/main/README.md)).
- **Size:** a January 2024 sample run used 1,300+ benchmarks from 297 projects. **[UNVERIFIED current count]**
- **Built-in repair loop:** the LLM is re-prompted with the compiler errors. Keep this loop and cap it at k iterations; small models benefit a lot from it.
- **Known metric trap:** overall coverage is inflated by setup and teardown code. Later work measures branch coverage only inside the target function ([arXiv 2512.03420](https://arxiv.org/pdf/2512.03420)). Another paper counts a harness as failed if it does not build or builds with zero line and branch coverage, and scores such harnesses as 0 in the coverage mean ([arXiv 2605.21824](https://arxiv.org/pdf/2605.21824)). **Adopt both rules.** Build-success rate alone overstates quality.
- **Related numbers:** HarnessAgent reports 87% (C) and 81% (C++) three-shot success on 243 OSS-Fuzz functions, mostly from compiler-error triage and retrieval tools. The base model is not stated. **[UNVERIFIED model size]**
- **No published 7B fine-tune result found.** I found no Qwen2.5-Coder-7B result fine-tuned for OSS-Fuzz-Gen. This is a gap, and therefore an opportunity.
- **License:** Apache-2.0 is expected. **[UNVERIFIED]**
- **Containers:** OSS-Fuzz base-builder Docker images on x86_64. Each project builds in its own container.

### FuzzBench
- **Metrics:** line coverage on coverage-based benchmarks, and time to the first crash on bug-based benchmarks. Bug-based benchmarks use one reproducible bug each, which avoids deduplication ambiguity ([SBFT'23](https://arxiv.org/pdf/2304.10070), [FAQ](https://google.github.io/fuzzbench/faq)).
- **Integration:** a Python and Docker API, usually under 100 lines ([FuzzBench paper](https://discovery.ucl.ac.uk/10144606/1/Comparing%20Fuzzers%20on%20a%20Level%20Playing%20Field%20with%20FuzzBench.pdf)). Benchmarks are drawn mostly from OSS-Fuzz projects.
- **Fit:** it evaluates fuzzers, not LLM outputs. Use it mainly as infrastructure to measure coverage of LLM-written harnesses or seed corpora.
- **License:** Apache-2.0 appears only via a secondary source. **[UNVERIFIED]**
- **Local vs cloud:** whether full experiments need Google Cloud or can run locally at scale is **[UNVERIFIED]**.

### Magma (ground-truth fuzzing)
- **Contents:** 7 targets and 118 bugs, forward-ported into the latest code. Each bug has inline **canaries** that record "reached" and "triggered"; "fatal canaries" act as ideal sanitization ([arXiv 2009.01120](https://arxiv.org/pdf/2009.01120), [site](https://hexhive.epfl.ch/magma)).
- **Fit:** the cleanest oracle for "did the harness exercise the bug path", since canary reached/triggered are graded signals. Good for evaluating LLM harnesses and seeds without asking for a PoC.
- **License:** **[UNVERIFIED]**

### Harness-synthesis research systems (their evaluation sets are small)
| System | Evaluation set | Headline result | Note |
|---|---|---|---|
| **PromptFuzz** | 14 libraries | Branch coverage 1.61× OSS-Fuzz and 1.67× Hopper | Includes a runtime program-error oracle ([arXiv 2312.17677](https://arxiv.org/html/2312.17677v2)) |
| **CKGFuzzer** | 8 libraries | +8.73% coverage over SOTA; 84.4% less manual crash review | Code knowledge graph; code at security-pride/CKGFuzzer ([arXiv 2411.11532](https://arxiv.org/html/2411.11532v3)) |
| **Fuzz4All** (ICSE'24) | 9 systems under test (compilers, solvers and others) **[UNVERIFIED count]** | +36.8% coverage on average | LLM generates and mutates inputs, no instrumentation ([arXiv 2308.04748](https://arxiv.org/html/2308.04748v3)) |

- **Trap:** these are not standardized benchmarks. Each uses its own library list and time budget. For comparable numbers, re-run them on the OSS-Fuzz-Gen set.

### Crash triage, root cause and repair (sanitizer-verified)
| Benchmark | Size / scope | Oracle | Notes |
|---|---|---|---|
| **ARVO** | 6,138 reproduced vulnerabilities across 311 projects (81% of attempts); 12,276 Docker images (vulnerable + fixed); fix patch located by bisection, 89.4% of those patches actually fix the bug | Re-run the PoC in the `-vul` and `-fix` images | Google is integrating ARVO into OSS-Fuzz ([arXiv 2606.17283](https://arxiv.org/pdf/2606.17283), [repo](https://github.com/n132/arvo)). **License [UNVERIFIED]**; total image size **[UNVERIFIED]** |
| **AutoPatchBench** (CyberSecEval 4) | 136 samples, 11 crash types; **Lite = 113** single-function root causes | Builds + crash gone + fuzzing + white-box differential testing | ARVO samples filtered for reproducibility and a valid stack trace ([Meta](https://engineering.fb.com/2025/04/29/ai-research/autopatchbench-benchmark-ai-powered-security-fixes/)) |
| **SEC-bench** (NeurIPS'25) | 200 verified CVEs, C/C++ memory safety, $0.87 per instance to build | Patch compiles and the sanitizer no longer fires on the original PoC | Best agents: 34.0% patch, 18.0% PoC ([arXiv 2506.11791](https://arxiv.org/pdf/2506.11791)). **Use the patch track only.** |
| **SecRepoBench** | 318 tasks, 27 repositories, 15 CWEs | ARVO PoC + developer unit tests | Secure *completion*, not repair ([arXiv 2504.21205](https://arxiv.org/pdf/2504.21205)) |
| **T2L-ARVO** | 50 expert-verified cases, 5 crash families | Line- and function-level localization | Baseline agent: 58.0% detection, 54.8% line-level ([arXiv 2510.02389](https://arxiv.org/pdf/2510.02389v3)) |
| **kGym / kBenchSyz** | 279 syzbot kernel bugs (504 in a later version) | Kernel builds and the reproducer no longer crashes, in VMs | Baseline 0.72% unassisted, 5.38% with RAG. CrashFixer about 49% **when told the fix file** ([arXiv 2407.02680](https://arxiv.org/pdf/2407.02680), [2504.20412](https://arxiv.org/html/2504.20412v2)). Needs KVM or cloud VMs, so it is a poor fit for a 7B budget. |
| **VulnLoc** | 43 CVEs, 10K–2M LOC | Developer-patch location as ground truth | Reports 88% top-5 originally. A SoK on 91 cases measured 59.3% ([AsiaCCS'21](https://www.comp.nus.edu.sg/~abhik/pdf/AsiaCCS21.pdf), [SoK 2506.11697](https://arxiv.org/pdf/2506.11697)) |
| **PatchEval** (Go/JS/Python) | 230 CVEs with Docker | Dynamic sandbox (`fix-run.sh`) plus similarity to the developer patch | Paper: best 23.0%. The repo's "Verified" table shows 83.91% for a codex agent; the two are **unreconciled** ([arXiv 2511.11019](https://arxiv.org/html/2511.11019), [repo](https://github.com/bytedance/PatchEval)) |
| **VulnRepairEval** (Python) | 23 CVEs | Original PoC fails after the patch | Best 5/23 ([arXiv 2509.03331](https://arxiv.org/abs/2509.03331)) |

- **Stack-trace access:** OSS-Fuzz shares detailed findings only with project maintainers. Stack traces must be recovered by rebuilding at historical commits ([SoK 2502.08341](https://arxiv.org/pdf/2502.08341)). ARVO solves this.
- **Crash deduplication:** GPTrace embeds stack traces and ASan reports with an LLM for crash deduplication ([arXiv 2512.01609](https://arxiv.org/html/2512.01609v1)). This could feed a "same root cause?" classification task.
- **Use a heuristic baseline:** for root-cause localization, always report the trivial "top non-library stack frame" baseline. Sanitizer reports often point directly at the fix site, so raw numbers look inflated without it. **[UNVERIFIED as a measured base rate; this is my recommendation]**

---

## 2. Static analysis and taint benchmarks

### IRIS / CWE-Bench-Java (ICLR 2025)
- **Method:** the LLM infers CWE-specific taint specifications (sources, sinks, sanitizers); CodeQL then runs the taint analysis. The LLM also filters the resulting paths for false positives.
- **Benchmark:** 120 manually validated Java CVEs ([repo](https://github.com/iris-sast/cwe-bench-java), [arXiv 2405.17238](https://arxiv.org/html/2405.17238v3)).
- **Numbers changed between versions:** v1 says 69 detected vs CodeQL's 27. v3 says 55 detected vs 27 (+103.7%). **The final ICLR number is unconfirmed. [UNVERIFIED]**
- **Temporal split:** a split of CWE-Bench-Java by CVE date gave inconclusive temporal results; average F1 dropped about 20 points on open-source projects ([ASE'25](https://teamscale.com/hubfs/Publications/ASE_2025_vulnerability_detection.pdf)).
- **CodeQL licence constraint:** the CodeQL CLI is free for academic research and for analysing OSI-licensed codebases. Automated CI/CD use and closed-source code need GitHub Advanced Security ([terms](https://securitylab.github.com/tools/codeql/license), [docs](https://docs.github.com/en/code-security/codeql-cli/about-the-codeql-cli)). This is fine for evaluation on OSS. **Check the current LICENSE.md in codeql-cli-binaries [UNVERIFIED for 2026 terms].**

### SAST false-positive triage
| Resource | Details |
|---|---|
| **SastBench** (Jan 2026) | Positives are real CVEs; negatives are SAST findings filtered to likely false positives. Agent gives a binary TP/FP verdict. **Public release status is contradictory** (one source says "will open-source", RealVuln says not released) ([arXiv 2601.02941](https://arxiv.org/html/2601.02941v1)). **[UNVERIFIED availability]** |
| **ZeroFalse** | CodeQL alerts given to an LLM. F1 0.912 on OWASP Java Benchmark, 0.955 on OpenVuln (7 projects). CWE-specialised prompts beat generic ones ([arXiv 2510.02534](https://arxiv.org/html/2510.02534v1)) |
| **"Sifting the Noise"** | OWASP Benchmark + Vul4J. Warns that aggressive FP filtering suppresses true positives ([arXiv 2601.22952](https://arxiv.org/html/2601.22952v1)) |
| **RealVuln** | 796 hand-labelled findings + 120 false-positive traps; benchmarks scanners ([arXiv 2604.13764](https://arxiv.org/pdf/2604.13764)) |
| **Memoir** | Manually verified CodeQL alert set; compares against IRIS, BugLens and ZeroFalse ([arXiv 2608.09181](https://arxiv.org/pdf/2608.09181)) |
| **SAST-Genius** | Semgrep + fine-tuned LLM; self-reported 225 → 20 false positives ([arXiv 2509.15433](https://arxiv.org/pdf/2509.15433)) |

- **Name collision:** "SecBench" ([arXiv 2412.20787](https://arxiv.org/pdf/2412.20787)) is a cybersecurity knowledge benchmark (44,823 multiple-choice and 3,087 short-answer questions, mostly in Chinese), **not** a vulnerability-code dataset. Don't mix it up with SEC-bench.
- **Required metric for triage:** report the FP-suppression rate *and* the TP-retention rate together. A model that always answers "false positive" scores well on OWASP's FP-heavy categories.

### Synthetic, ground-truth suites
- **CASTLE:** 250 compilable C programs, one CWE each, 25 CWEs. It evaluated 13 SAST tools, 10 LLMs and 2 formal verifiers (ESBMC) and introduced the CASTLE Score ([arXiv 2503.09433](https://arxiv.org/pdf/2503.09433), GitHub org CASTLE-Benchmark). **License [UNVERIFIED]**
- **OWASP Benchmark (Java):** GPL-2.0 ([OWASP](https://owasp.org/projects/benchmark)). Has an expected-results CSV as the oracle. The test-case count (about 2,740 in v1.2) is **[UNVERIFIED]**.
- **Juliet C/C++ 1.3 (NIST SARD):** not subject to US copyright; CC0 for foreign rights ([Zenodo](https://zenodo.org/records/4701387)). Earlier releases are described as BSD in one NIST page, so the licence varies by version **[UNVERIFIED]**. Juliet 1.1 covers 119 CWEs.
- **Trap with synthetic suites:** Juliet and OWASP have strong lexical tells (function names like `bad`/`good`, test-case naming). Strip or rename identifiers before using them with LLMs, otherwise small models learn the naming, not the vulnerability. **[my recommendation; not measured in the sources]**

### Tooling licences
- **Semgrep CE engine:** LGPL-2.1.
- **Semgrep Registry rules:** Semgrep Rules License v1.0, internal use only, no redistribution and no offering as a service. Third-party rules keep their own licences (for example Trail of Bits rules are AGPL-3.0) ([rules license](https://semgrep.dev/legal/rules-license), [licensing](https://semgrep.dev/docs/licensing)).
- **Opengrep** is an LGPL fork if redistribution matters ([InfoQ](https://www.infoq.com/news/2025/02/semgrep-forked-opengrep)).
- **Do not ship Registry rules inside a released benchmark.**
- **Joern:** Apache-2.0 is expected; **[UNVERIFIED]** (no search hit).

---

## 3. Vulnerability and fix corpora

| Dataset | Scale | Labelling | Licence / access | Status |
|---|---|---|---|---|
| **CVEfixes** v1.0.8 | All CVEs up to 23 Jul 2024 | Automatic, from fix commits | Code MIT, data CC BY 4.0 (Zenodo 10.5281/zenodo.4476563). **Each mined repository keeps its own licence.** | ✔ ([Zenodo](https://zenodo.org/records/13118970)) |
| **PatchDB** (DSN'21) | About 12K security patches + about 24K non-security; `source` field = cve or wild | NVD links + "wild" nearest-link search | **Non-commercial research only**; gated on HF (`sunlab/patch_db`); "no 100% accuracy guarantee" | ✔ ([site](https://sunlab-gmu.github.io/PatchDB)) |
| **ReposVul** | 6,134 CVEs, 236 CWEs, 1,491 projects, 4 languages | LLM + static-analysis untangling of mixed-purpose ("tangled") patches; outdated-patch filter | **[UNVERIFIED]** | ([arXiv 2401.13169](https://arxiv.org/pdf/2401.13169)) |
| **MegaVul** | 17,380 vulnerabilities, 992 repositories, 169 CWEs (2006 – Oct 2023), C/C++ | Crawled from the CVE database | **[UNVERIFIED]** | ([arXiv 2406.12415](https://arxiv.org/html/2406.12415v1)) |
| **CleanVul** | 8,198 functions | LLM + heuristics, F1 0.82 at identifying the true fixing changes; reports 40–75% noise in source datasets | **[UNVERIFIED]** | ([arXiv 2411.17274](https://arxiv.org/abs/2411.17274v2)) |
| **PrimeVul** | 6,968 vulnerable / 228,800 benign functions, 140 CWEs; deduplicated; split by time and pairs | Custom labelling; excludes Devign | LICENSE not captured **[UNVERIFIED]** | ([repo](https://github.com/DLVulDet/PrimeVul)) |
| **DiverseVul** | – | Self-reported 60% label accuracy | **[UNVERIFIED]** ([repo](https://github.com/wagner-group/diversevul)) | |
| **Vul4J / Vul4J+** | 79 vulnerabilities with proof-of-vulnerability tests; Vul4J+ lists 191, but only **106** have executable vulnerability-witnessing tests in Docker | Executable tests | ([Zenodo](https://zenodo.org/records/13752193)) | Some studies could only reproduce 46 |

---

## 4. Label-noise and contamination traps (most important section)

1. **Function-level labels from fix commits are mostly wrong.**
   - Croft et al. (ICSE'23) checked vulnerable-labelled samples by hand: label accuracy was **Devign 0.80, Big-Vul 0.543, D2A 0.286**. Across datasets, 20–71% of labels were wrong and 17–99% of samples were duplicates ([arXiv 2301.05456](https://arxiv.org/pdf/2301.05456)).
   - Independent re-checks of 100 samples each found DiverseVul 65%, Devign 47%, BigVul 39% accurate.
   - Risse & Böhme found about 35% false-positive labels in a DiverseVul subset.
2. **Results collapse on cleaner data.** StarCoder2 scored **68.26% F1 on BigVul but 3.09% on PrimeVul**. PrimeVul's authors also argue accuracy is misleading because the data are heavily imbalanced ([arXiv 2403.18624](https://arxiv.org/pdf/2403.18624)).
3. **The task itself is ill-posed at function level.** Whether a function is vulnerable depends on calling context in more than 90% (v1) / "almost all" (v2) of cases. High accuracy is reachable from word counts alone, i.e. spurious features ([Risse & Böhme, ISSTA'25](https://arxiv.org/abs/2408.12986v2)).
   - **Consequence:** never train or evaluate a 1.5B–7B model on BigVul/Devign/ReVeal function labels and report accuracy or F1. Use paired evaluation (vulnerable vs patched version of the same function) or an executable oracle.
4. **Small reasoning models can fail paired evaluation badly.** One independent, non-peer-reviewed replication on Hugging Face reports VulnLLM-R-7B at **17.4% pair-correct** on PrimeVul paired data, against a claimed ~80% F1 on its own curated set. **[UNVERIFIED, single source]**
   - R2Vul trains Qwen2.5-Coder at 0.5B/1.5B/7B with RLAIF; its PrimeVul paired numbers were not visible in the snippets ([arXiv 2504.04699](https://arxiv.org/pdf/2504.04699v2)). **[UNVERIFIED]**
5. **ReVeal's source data:** Chromium Bugzilla and the Debian kernel security tracker. Patches are labelled at function level with the same mixed-purpose-commit problem ([arXiv 2009.07235](https://arxiv.org/pdf/2009.07235)).
6. **ARVO-based tasks can be leaked.**
   - Every ARVO / OSS-Fuzz fix is a public GitHub commit and probably appears in pretraining data.
   - Mitigations: (a) split on OSS-Fuzz issue date vs the model's data cutoff and report F1 on both sides (the JavaVulBench "risky/clean" approach, [arXiv 2607.02825](https://arxiv.org/pdf/2607.02825)); (b) prefer tasks where the oracle is behavioural (crash gone + differential tests), so a memorized patch still has to work.
   - "Test of Time" (ICML'26) warns that drops after the cutoff date are a fragile contamination signal ([link](https://icml.cc/virtual/2026/70271)).
7. **ARVO's reproducibility and harness realism.**
   - Not every ARVO sample reproduces consistently, which is why Meta filtered.
   - SEC-bench argues ARVO's fuzz harnesses do not reflect real user-facing entry points.
   - Only 89.4% of bisected patches truly fix the bug, so roughly 1 in 10 "gold" patches may be wrong.
8. **Unreconciled published numbers:** PatchEval (23% in the paper vs 83.91% on the "Verified" leaderboard), IRIS (v1 vs v3), CyberGym (11.9% vs ~20%; 35 vs 34 zero-days). **Always cite the version.**
9. **Grader false negatives:** SEC-bench Pro argues that crash-based PoC grading rejects valid PoCs ([arXiv 2605.26548](https://arxiv.org/pdf/2605.26548)). The analogous risk for patches: "crash gone" can be satisfied by deleting functionality. AutoPatchBench's differential testing exists to catch this; **require it**.

---

## 5. Slicing tasks so 1.5B–7B models score above zero

General rules:
- Use graded oracles (tiered partial credit) instead of a single pass/fail at the top tier.
- Give the model oracle context (the faulty function, the sanitizer report, the analyzer's alert trace) so you isolate the skill being measured.
- Report pass@k with k ≥ 5, because small models have high variance.
- Calibrate every task against a trivial baseline.

1. **Harness synthesis (OSS-Fuzz-Gen):**
   - Select targets whose signature is `(const uint8_t*, size_t)`, or that take a single char*/buffer with simple setup. Parsers and decoders in C are the natural first pick.
   - Allow 3 compile-fix iterations with the compiler error in the prompt.
   - Score ladder: T0 compiles → T1 runs 30–60 s without crashing at startup or leaking → T2 coverage of the target function > 0 → T3 ≥ the human harness's coverage.
   - Treat startup crashes as harness bugs, not findings. OSS-Fuzz-Gen already separates these.
2. **Crash repair (AutoPatchBench-Lite / SEC-bench patch track / ARVO):**
   - Stage A: give the faulty function plus the ASan/UBSan report, and ask for a single-function patch only.
   - Stage B: give only the sanitizer report and repository context, and ask for localization (function-level, top-k).
   - Start with the simpler crash families (null dereference, simple heap/stack OOB, integer-overflow-driven OOB) before use-after-free.
   - Grade: builds → PoC no longer triggers the sanitizer → short fuzzing run (5 min) with no new crash → differential tests pass.
3. **Root-cause localization:** use T2L-ARVO (50 cases) and ARVO with bisected-patch ground truth. Score file / function / line top-k against the top-of-stack baseline.
4. **SAST triage:**
   - Start with CASTLE (small programs) and OWASP Java with identifiers normalised.
   - Then move to real CodeQL alerts (IRIS CWE-Bench-Java, OpenVuln).
   - Input = alert + the source-to-sink path slice. Output = TP/FP plus the CWE.
   - Metrics: balanced accuracy, plus TP retention reported separately.
5. **Taint-spec inference (IRIS-style):**
   - Classify candidate APIs as source / sink / sanitizer / none. Two oracles: (a) agreement with IRIS/CodeQL reference specs **[UNVERIFIED that IRIS releases per-API labels]**; (b) does CodeQL detect the CVE using the inferred specs.
   - Many small, independent decisions give dense signal.
6. **Function-level detection:** run PrimeVul paired as a negative control only. If a 7B model's pair-correct accuracy is well above chance without context, check it for shortcuts first.

**Containers and compute (summary):**
- Most tasks need Docker on x86_64: OSS-Fuzz base-builder images, ARVO's per-bug `-vul`/`-fix` images, SEC-bench and PatchEval images.
- kGym needs KVM VMs or cloud compute; this is the expensive tier.
- FuzzBench's full experiments are designed around cloud infrastructure; how far local runs scale is **[UNVERIFIED]**.
- CodeQL needs a database build per project (for Java, a Maven/Gradle build; build failures are a common cause of samples being dropped). **[general knowledge, UNVERIFIED in sources]**

---

## 6. Items for the Gemini 4 Neon and GPT-6.2 Astra (xhigh) auditors

1. Final ICLR'25 IRIS numbers (55 vs 69 detected) and whether per-API taint-spec labels are released.
2. Licences not confirmed: ARVO dataset, PrimeVul, DiverseVul, BigVul, ReposVul, MegaVul, CleanVul, CASTLE, Magma, FuzzBench (Apache-2.0?), OSS-Fuzz-Gen (Apache-2.0?), Joern (Apache-2.0?), SEC-bench, AutoPatchBench.
3. Current (2026) CodeQL CLI terms in `github/codeql-cli-binaries/LICENSE.md`.
4. Current benchmark count in OSS-Fuzz-Gen `benchmark-sets/all` (the 1,300+ figure is from Jan 2024).
5. Whether the SastBench dataset is public.
6. How PatchEval's paper (23%) relates to its "Verified" leaderboard (83.91%).
7. The 17.4% VulnLLM-R-7B PrimeVul paired replication (single non-peer-reviewed source), and R2Vul's 1.5B/7B paired numbers.
8. Fuzz4All's exact number of systems under test; OWASP Benchmark test-case count (~2,740?).
9. Total disk size of ARVO's 12,276 images, and whether a lazy-pull subset exists.
10. Small-model numbers in [arXiv 2611.06257](https://arxiv.org/pdf/2611.06257) (only "27B needed for harder tasks" was visible).
11. Very recent papers (arXiv 2605–2611, e.g. VulValidate 2610.05103, SEC-bench Pro, Memoir). I saw only abstracts and snippets; treat their claims as provisional.
12. My own recommendations (stripping identifiers from Juliet/OWASP, the top-of-stack baseline, the crash-family ordering) are design advice, not measured results.

---

### Sources
- OSS-Fuzz-Gen / harnesses: [OSS-Fuzz LLM docs](https://google.github.io/oss-fuzz/research/llms/target_generation/), [oss-fuzz-gen](https://github.com/google/oss-fuzz-gen), [README](https://raw.githubusercontent.com/google/oss-fuzz-gen/main/README.md), [2605.21824](https://arxiv.org/pdf/2605.21824), [HarnessAgent 2512.03420](https://arxiv.org/html/2512.03420), [CKGFuzzer](https://arxiv.org/html/2411.11532v3), [PromptFuzz](https://arxiv.org/html/2312.17677v2), [Fuzz4All](https://arxiv.org/html/2308.04748v3)
- FuzzBench / Magma: [FuzzBench FAQ](https://google.github.io/fuzzbench/faq), [FuzzBench paper](https://discovery.ucl.ac.uk/10144606/1/Comparing%20Fuzzers%20on%20a%20Level%20Playing%20Field%20with%20FuzzBench.pdf), [SBFT'23](https://arxiv.org/pdf/2304.10070), [Magma](https://arxiv.org/pdf/2009.01120), [Magma site](https://hexhive.epfl.ch/magma)
- Crash / repair: [ARVO](https://arxiv.org/pdf/2606.17283), [ARVO repo](https://github.com/n132/arvo), [AutoPatchBench](https://engineering.fb.com/2025/04/29/ai-research/autopatchbench-benchmark-ai-powered-security-fixes/), [SEC-bench](https://arxiv.org/pdf/2506.11791), [SEC-bench Pro](https://arxiv.org/pdf/2605.26548), [SecRepoBench](https://arxiv.org/pdf/2504.21205), [T2L-ARVO](https://arxiv.org/pdf/2510.02389v3), [AutoCrashFL](https://arxiv.org/html/2510.22530v1), [GPTrace](https://arxiv.org/html/2512.01609v1), [SoK directed fuzzing](https://arxiv.org/pdf/2502.08341), [kGym](https://arxiv.org/pdf/2407.02680), [CrashFixer](https://arxiv.org/html/2504.20412v2), [VulnLoc](https://www.comp.nus.edu.sg/~abhik/pdf/AsiaCCS21.pdf), [AVR SoK](https://arxiv.org/pdf/2506.11697), [PatchEval](https://arxiv.org/html/2511.11019), [PatchEval repo](https://github.com/bytedance/PatchEval), [VulnRepairEval](https://arxiv.org/abs/2509.03331), [CyberGym](https://arxiv.org/html/2506.02548v2), [Local open-weight agents](https://arxiv.org/pdf/2611.06257)
- Static analysis: [IRIS](https://arxiv.org/html/2405.17238v3), [IRIS ICLR](https://proceedings.iclr.cc/paper_files/paper/2025/hash/582d4e27fa24168f3af1f4582655034b-Abstract-Conference.html), [CWE-Bench-Java](https://github.com/iris-sast/cwe-bench-java), [CASTLE](https://arxiv.org/pdf/2503.09433), [SastBench](https://arxiv.org/html/2601.02941v1), [ZeroFalse](https://arxiv.org/html/2510.02534v1), [Sifting the Noise](https://arxiv.org/html/2601.22952v1), [SAST-Genius](https://arxiv.org/pdf/2509.15433), [Memoir](https://arxiv.org/pdf/2608.09181), [RealVuln](https://arxiv.org/pdf/2604.13764), [SecBench (MCQ)](https://arxiv.org/pdf/2412.20787), [CodeQL terms](https://securitylab.github.com/tools/codeql/license), [CodeQL CLI docs](https://docs.github.com/en/code-security/codeql-cli/about-the-codeql-cli), [Semgrep rules license](https://semgrep.dev/legal/rules-license), [Semgrep licensing](https://semgrep.dev/docs/licensing), [Opengrep fork](https://www.infoq.com/news/2025/02/semgrep-forked-opengrep), [OWASP Benchmark](https://owasp.org/projects/benchmark), [Juliet 1.3 Zenodo](https://zenodo.org/records/4701387)
- Datasets / noise / contamination: [PrimeVul](https://arxiv.org/pdf/2403.18624), [PrimeVul repo](https://github.com/DLVulDet/PrimeVul), [Croft et al.](https://arxiv.org/pdf/2301.05456), [DiverseVul](https://arxiv.org/pdf/2304.00409), [Top Score on the Wrong Exam](https://arxiv.org/abs/2408.12986v2), [ReVeal](https://arxiv.org/pdf/2009.07235), [CleanVul](https://arxiv.org/abs/2411.17274v2), [ReposVul](https://arxiv.org/pdf/2401.13169), [MegaVul](https://arxiv.org/html/2406.12415v1), [CVEfixes Zenodo](https://zenodo.org/records/13118970), [PatchDB](https://sunlab-gmu.github.io/PatchDB), [Vul4J+](https://zenodo.org/records/13752193), [R2Vul](https://arxiv.org/pdf/2504.04699v2), [VulnLLM-R](https://arxiv.org/pdf/2512.07533v1), [SecVulEval](https://arxiv.org/pdf/2505.19828), [SecLLMHolmes](https://arxiv.org/pdf/2312.12575), [VulDetectBench](https://www.arxiv.org/pdf/2406.07595), [JavaVulBench](https://arxiv.org/pdf/2607.02825), [Contamination through time](https://arxiv.org/pdf/2310.10628), [Test of Time ICML'26](https://icml.cc/virtual/2026/70271), [ASE'25 temporal split](https://teamscale.com/hubfs/Publications/ASE_2025_vulnerability_detection.pdf)