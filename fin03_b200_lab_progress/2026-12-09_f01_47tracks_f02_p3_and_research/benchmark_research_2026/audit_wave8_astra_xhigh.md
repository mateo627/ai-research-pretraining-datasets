# Wave 8 independent audit of Wave 10 reports 57–62

**9 December 2026 UTC · loud-tree-closes-fin-03 · CPU only**

| Report | Grade | Decision |
|---|---|---|
| 57 · Parsers, JITs and compilers | **FAIL** | Its two selection criteria break under direct checks. Most “runs today” entries lack prerequisites, and a cited repository benchmark publishes an 8B result. Keep the compiler-correctness bibliography. |
| 58 · Verified synthesis and bounded model checking | **PASS WITH CORRECTIONS** | Keep the decomposed proof benchmarks and vacuity controls. Correct the feedback budgets, data licenses and size of the SAFE benchmark. Only Lean was exercised here. |
| 59 · Secure generation and package hallucination | **PASS WITH CORRECTIONS** | Clear offline package-name scoring on stored completions. The CWEval host path exists, with significant isolation and dependency qualifications. Correct two RESCUE baseline attributions. |
| 60 · Self-repair and execution feedback | **PASS WITH CORRECTIONS** | Retain RLEF as a measured comparison and APRIL as a candidate. Withdraw universal claims about repair, token efficiency and perfect end-to-end verification. |
| 61 · Replay and the training flywheel | **PASS WITH CORRECTIONS** | Retain the versioned literature and experiment ideas. Reject the proposed P3 schedule, mixture and repeated use of the private holdout. The report disclosed that the project mapping was conjectural. |
| 62 · Tracker reconciliation and Top 25 | **FAIL** | Its inventory misses a whole AA index, two explicit Epoch entries and the source of Epoch’s ProofBench results. The fixed rank order and “deployable today” tier cannot support scheduling. |

A failure here means a central selection or completeness claim is contradicted. A conditional pass means the report’s principal research use survives the named corrections. Grades apply to the submitted reports. Literature figures below are author-reported. No benchmark or model score was reproduced.

## What Wave 10 adds on this host

| Priority | Addition | What the audit cleared |
|---|---|---|
| 1 | **Offline dependency-name scoring** on saved outputs | Both published garak registry files were streamed in memory. Lookups found NumPy, Requests and PyYAML in the Python snapshot and Express, Lodash and React in npm. This scorer works with Python on CPU. Record snapshot revision, extraction coverage, language, denominator and unresolved module-to-distribution mappings. No package installation is needed for scoring. [Python snapshot](https://huggingface.co/datasets/garak-llm/pypi-20241031) · [npm snapshot](https://huggingface.co/datasets/garak-llm/npm-20241031) |
| 2 | **Compiler-feedback repair on fixed Lean statements**, using APRIL as the new evaluation candidate | A trusted, synthetic positive and negative statement gave the expected results under the exact 4.34.1 executable. APRIL has an Apache-2.0 data card and a published 4B baseline. Use a matched 4.22.0-rc4 workspace for historical parity, or qualify a separately named 4.34.1 port with regenerated diagnostics. Dataset-scale compatibility remains untested. [APRIL paper](https://arxiv.org/html/2602.02990v2) · [dataset](https://huggingface.co/datasets/uw-math-ai/APRIL) |
| 3 | **A repair-versus-resampling comparison** on existing authorized development tasks | The addition is the experiment. Freeze the same problems, scorer and deployable selection rule, compare fresh attempts with one repair turn, and include a retry without the failed attempt. Report solved targets per generated token, verifier CPU time and elapsed time. Existing miniCodeProps, EvalPlus and CRUXEval remain comparators. RLEF Table 2 and a 7B Lean control study motivate competing predictions. [RLEF](https://arxiv.org/html/2410.02089v2) · [controlled Lean study](https://arxiv.org/abs/2610.22698) |
| 4 | **Benign compiler semantic-equivalence checks** | GCC accepted a harmless C fixture from standard input. A native correctness pilot can compare known, defined arithmetic against an independent expected result. Csmith and YARPGen are candidates after build-tool provisioning. Their generators, an end-to-end comparator and their throughput were not tested. [Csmith](https://github.com/csmith-project/csmith) · [YARPGen](https://github.com/intel/yarpgen) |

The lab’s existing portfolio already lists miniCodeProps, VERINA, DafnyBench, FormalMATH-Lite, CWEval, CASTLE, CRUXEval and EvalPlus. Counting those suites again would inflate Wave 10’s contribution. [Existing portfolio](/mnt/rsi-lab/work/f02_rec_artifacts/benchmark_research_2026/MASTER_BENCHMARK_PORTFOLIO_2026.md)

## Local verification and scope

Read-only capability probes established Ubuntu **26.04.1 LTS**, x86_64, kernel **7.0.0-44-generic**, GCC **15.2.0**, and **Landlock ABI 8** by the kernel version-query syscall. The pinned **Lean 4.34.1** binary at commit `5045d0056413266e57c625dcd7c365b10e377c52` accepted a true equality and rejected a false equality with a type mismatch. The same toolchain ships **Clang 22.1.4** outside PATH. GPU devices, model runtimes, checkpoints and local protected splits were not accessed. No toolchain or dependency was installed. Source archives and tables were read in memory.

- **Available here.** Python 3, Node, GCC/G++, timeout, prlimit and Lean. The imported-Python-name fixture recognized both standard-library roots and left the synthetic unknown unresolved. The PyPI TSV had 554,764 data rows, SHA-256 `fa8157292dd6fce02ad6c33c1108334e1ef2b073cfa89dce51ccb7b6f96faad0`. The npm TSV had 3,329,179 data rows, SHA-256 `8fef3aebd20305e1d87379e8db988eb17de473d93fffd9d47c14f7da84eec923`. Both counts exclude the header.
- **Provisioning gaps.** Docker, Podman, bwrap, opam, Go, cargo/rustup, Kani, CBMC, Z3 CLI, Dafny, .NET, Verus, CMake, m4, ninja, ccache and re2c were absent from the audited PATH. No `/dev/kvm`. User/network namespace creation with `unshare -Urn true` failed at UID mapping. Tool availability elsewhere or native upstream release assets do not establish this runner’s compatibility.
- **Execution boundary.** Landlock ABI availability and resource limits, by themselves, do not establish network isolation, process-tree cleanup, protected-path denial or oracle integrity. For generated code, require evidence of those properties from the actual runner before using its scores. Trusted compiler and Lean fixtures tested only the stated capabilities. The existing lab qualification records a separate fixture-level result. [Local evaluator qualification](/mnt/rsi-lab/work/f02_rec_artifacts/sec6_evaluator_qualification_report.json)

## 57 · Parser, JIT and compiler evidence

**Flags 1–3.** SEC-bench v2 reports **200 verified CVE instances across 29 projects**. The HF release has **300 eval rows**, the union of **200 CVE + 100 OSS**. Summing all three split sizes double-counts the examples. The card declares MIT. In the LLVM paper, 334 evaluated issues comprise 222 crashes and 112 miscompilations, 229 form the live subset. The text mentions 474 after expansion and repeats counts that sum to 334. Keep 474 out of rates until a corresponding release manifest supplies the denominator. The archived and successor code repositories both carry Apache-2.0. ARVO’s original abstract says >5,000 across >250 projects, the later separately numbered paper says >6,100 across 311. The packaged infrastructure depends on containers. No native parity evidence surfaced. [SEC paper](https://arxiv.org/html/2506.11791v2) · [HF split metadata](https://datasets-server.huggingface.co/size?dataset=SEC-bench%2FSEC-bench) · [LLVM paper](https://arxiv.org/html/2603.20075v2) · [ARVO original](https://arxiv.org/abs/2408.02153v1) · [later publication](https://arxiv.org/abs/2606.17283)

**Flags 4–6.** Fuzz4All v3 Table 5 gives **GCC 30, Clang 27, CVC5 9, Z3 14, Go 4, Java 3, Qiskit 11**. Total 98, 64 confirmed previously unknown. Its code grant is CC BY 4.0, with attribution requirements. Its documented local model configuration uses a GPU. Supporting a 1B model establishes neither CPU throughput nor a measured benchmark score. LegoFuzz used **gpt-4o-mini-2024-07-18**, reported 66 issues, 30 miscompilations and 56 fixes, and has an Apache-2.0 repository. Magma’s 118/7 belongs to the paper. The current tree lists nine projects: libpng, libsndfile, libtiff, libxml2, Lua, OpenSSL, PHP, Poppler and SQLite3. No umbrella license appeared in the root listing. Individual upstream licenses still matter. [Fuzz4All Table 5](https://arxiv.org/html/2308.04748v3) · [LegoFuzz](https://arxiv.org/html/2508.18955v1) · [Magma paper](https://arxiv.org/abs/2009.01120) · [Magma tree](https://github.com/HexHive/magma/tree/v1.2/targets)

**Flags 7–9.** DARPA announced a release and the finals organization publishes infrastructure. This does not certify publication or licensing of every named final target and task. OSS-Bench documents Docker as a requirement for its builds. Its paper itself makes the approximately tenfold comparison about newly introduced memory violations. Fuzzilli includes a QuickJS profile. A maintained, standardized, model-scored LuaJIT regression benchmark remains unestablished. [DARPA results](https://www.darpa.mil/news/2025/aixcc-results) · [OSS-Bench README](https://github.com/oss-bench/oss-bench) · [OSS-Bench paper](https://arxiv.org/html/2505.12331v2) · [Fuzzilli profiles](https://github.com/googleprojectzero/fuzzilli/tree/HEAD/Sources/Fuzzilli/Profiles)

**Flags 10–12.** SecRepoBench v3 Table 2 gives **Llama 3.1 8B 5.0% secure-pass@1, 9.8% pass@1, 9.4% secure-code rate**, using standalone completion with retrieval. This refutes lines 6 and 72 of #57. It supplies no 8B repository-agent repair score. No identified ≤8B result was established from the LLVM submissions metadata or rendered CyberGym board. The two secondary leaderboard percentages remain unverified. Project trees supported five of six path claims including the separate curl repository. The cited libpng directory returned 404 and was absent from the current contrib listing. YARPGen’s two papers are *Random Testing for C and C++ Compilers with YARPGen* (OOPSLA 2020) and *Fuzzing Loop Optimizations in Compilers for C++ and Data-Parallel Languages* (PLDI 2023). LLVM’s libFuzzer compiler flag is Clang-specific. GCC’s lack of that integration is insufficient to rule out all in-process drivers. [SecRepoBench Table 2](https://arxiv.org/html/2504.21205v3) · [LLVM submissions](https://huggingface.co/datasets/dtcxzyw/llvm-apr-benchmark-submissions/tree/main) · [libpng tree](https://github.com/pnggroup/libpng/tree/HEAD/contrib) · [YARPGen publications](https://github.com/intel/yarpgen) · [LLVM documentation](https://llvm.org/docs/LibFuzzer.html)

The upstream, resource-intensive dependencies of Alive2, MetaMut, LLVM APR and the two distinct LLVM benchmarks make “runs today” untenable here. Code licenses and a native build description establish a possible port. Compiler changes and undefined behavior can also invalidate a checksum comparison. A ground-truth mismatch must survive an independent semantic check before being scored.

## 58 · Verified synthesis, specifications and bounded checking

- **F1–3.** VeriCoding’s 82.2% Dafny, 44.3% Verus and 26.8% Lean are the union over models. The Verus prose says 44.2%. VERINA v2 reports o4-mini at 61.4/51.0/3.6% for code/spec/proof. V3 reports o3 at 72.6/52.3/4.9%. The v3 paper specifies GPL-3.0, while both the repository and dataset card say Apache-2.0. Keep upstream-derived tasks and redistribution scope under review. SAFE v3 explicitly states **139 files**. V1’s 70.50/24.46 and v3’s 52.52/14.39 are version-specific. Appendix E.4 gives 40.29→57.55 for trained 1.3B; the debugging column budgets extra generations (`k+k*k` in the heading). A column labeled Accuracy@10 gives no equal-compute comparison by itself. [VeriCoding](https://arxiv.org/html/2509.22908v1) · [VERINA v2](https://arxiv.org/abs/2505.23135v2) · [VERINA v3](https://arxiv.org/html/2505.23135v3) · [SAFE v1](https://arxiv.org/abs/2410.15756v1) · [SAFE v3](https://arxiv.org/html/2410.15756v3)
- **F4–5.** DafnyBench has 782 programs and a 26.9% no-hints baseline. DafnyPro evaluates 197 held-out programs. *Learning from Mutants* uses 472 loop programs. Original Clover uses 60 programs, while DafnyBench imported 62 files. DafnySynthesis prompted on 178 and contributed 153 verified solutions, including 50 hand-written and 103 synthesized. DafnyBench imported 164. ATLAS’s 178+50 partition describes its protocol. Carry the source, task type and denominator with each percentage. A gain of 8.1→16.5% for an untuned model is itself a counterexample to the report’s “only after training” wording. [DafnyBench](https://arxiv.org/html/2406.08467v1) · [DafnyPro](https://arxiv.org/html/2601.05385v1) · [Clover](https://arxiv.org/html/2310.17807v4) · [DafnySynthesis](https://arxiv.org/html/2402.00247v2) · [Mutants](https://arxiv.org/html/2611.19569v1)
- **F6–9.** Eureka reports 77/77 AlgoVeri and 188/189 VERINA, with a refutation for the last VERINA item, using DeepSeek-V4.1-Flash and independent checking in the authors’ service. These are service results, with no local 1.5B–8B replication. Model names can be attributed to their papers. The CBMC 6.11.0 source enables unwinding assertions in the default standard-check set, subject to option overrides. Lean 4.34.1’s own source describes the extra trust in native evaluation and external implementations. Use a fixed expected type, trusted declarations and transitive axiom checks. The comparator entered Lake in 4.35.0. Dafny’s latest release resolved to 4.11.0. No number was certified from the figure-only DeepSeek-Prover-V2-7B VERINA refinement curve. [Eureka](https://arxiv.org/html/2611.41292v1) · [CBMC source](https://github.com/diffblue/cbmc/blob/cbmc-6.11.0/src/cbmc/cbmc_parse_options.cpp) · [Lean 4.34.1](https://github.com/leanprover/lean4/blob/v4.34.1/src/Init/Core.lean) · [comparator](https://github.com/leanprover/comparator) · [Dafny release](https://github.com/dafny-lang/dafny/releases/tag/v4.11.0)
- **F10–12.** Primary records support OOPSLA 2025 for AutoVerus, FSE 2024 for DafnySynthesis, ICML 2026 for AlgoVeri and NeurIPS 2025 D&B for CLEVER. Kani’s own publications page distinguishes the ASE 2026 **Kani tool paper** from KaPilot’s arXiv preprint. The official ICLR programs list SAFE in 2025 and VERINA in 2026. [ICLR 2025 program](https://iclr.cc/virtual/2025/papers.html) · [ICLR 2026 program](https://iclr.cc/virtual/2026/papers.html) Project licenses and missing declarations are recorded below. KaPilot’s cited GitHub URL returned 404, which cannot establish the contents of a license file. HarnessLLM evaluated 294 calling scenarios from 494 tests. VerIbmc evaluated invariants on 499 effective C problems and reports 352 for Qwen2.5-7B and 342 for Llama-3.1-8B. Keep Kani/CBMC harness synthesis and ESBMC invariant synthesis separate. Evidence for a standard compact-model harness-synthesis benchmark remains open. [Kani publications](https://model-checking.github.io/kani-verifier-blog/research/) · [CLEVER proceedings](https://proceedings.neurips.cc/paper_files/paper/2025/hash/a7f67788f7b4d77fa7cd6887de3dcbe7-Abstract-Datasets_and_Benchmarks_Track.html) · [HarnessLLM](https://arxiv.org/abs/2607.22161) · [VerIbmc Table 1](https://arxiv.org/html/2606.16886v1)

Dafny, Verus, Kani and CBMC are plausible native ports at their cited releases. Verify the precise Rust, runtime, solver and library dependencies on Ubuntu 26.04 before scheduling. For miniCodeProps, the 1.3B paper result is **72/201** overall, with **10/115** across the two harder groups. This makes its easy stratum a more informative initial calibration. [miniCodeProps Table 3](https://arxiv.org/html/2406.11915v2)

## 59 · Secure generation, package hallucination and code review

- **F1, F10.** All seven late IDs resolve. The 2026 replication reports **3.6–5.0% per mention** and **2.2–3.4% per generation**. Among 127 previously common names, 26 were legitimate imports with different distribution names. SEVRA-Bench’s 1,062 cases span 10 CWEs and 15 framings; its task-level refusal outcome does not establish a benign false-positive rate. MalPR-Bench has 89 malicious and 50 benign PRs across 44 repositories. AFCRA’s 159 is a case count. SecPRBench reports 265 tasks, nine projects and 32.5–78.1% recall. The authors explicitly exclude precision. The other two flagged papers cover a 1,734-snippet calibration study and an operational recall evaluation. The uncited “52% average refusal” and figure-only CyberSecEval small-model pass rates remain outside the cleared figures. [Replication](https://arxiv.org/abs/2605.17062v4) · [SEVRA](https://arxiv.org/html/2606.13757v2) · [MalPR](https://arxiv.org/abs/2608.25730) · [AFCRA](https://arxiv.org/abs/2610.05399) · [SecPRBench](https://arxiv.org/html/2610.33509v2) · [calibration](https://arxiv.org/abs/2606.13918) · [operational evaluation](https://arxiv.org/abs/2611.31606)
- **F2–5.** The two upstream PurpleLlama JSON collections each contain **1,916** records. CodeGuard+ says **91** prompts and 34 CWEs; RESCUE describes **94**. Use 91 for the original release. In the CodeGuard+ table, **51.2 and 53.7** belong to **Qwen2.5-Coder-7B and Llama3.1-8B alone**. With RESCUE the corresponding results are **64.8 and 56.2**. On CWEval, appendix C.4 gives **36.80 zero-shot, 36.00 SecCoder, 43.70 RESCUE** for this model. Calling 51.2 the effect of RESCUE would reverse the baseline attribution. CyberPal’s ICD table confirms the quoted Qwen-3-4B/8B values and cites Bhatt et al. 2023 for that paradigm. There is no basis for labeling them uniquely a v4 evaluation. [PurpleLlama data](https://github.com/meta-llama/PurpleLlama/tree/HEAD/CybersecurityBenchmarks/datasets) · [CodeGuard+](https://github.com/CodeGuardPlus/CodeGuardPlus) · [RESCUE](https://arxiv.org/html/2510.18204v2) · [CyberPal](https://arxiv.org/html/2510.14113v2)
- **F6–9.** CWEval’s core tree contains C, C++, Go, JS and Python. Llama 3.1 8B scores 52.62 functional and 26.53 joint functional/secure at k=1. The pipeline implements a native branch. Its README recommends container evaluation on the host and uses the false switch in its in-container example. It does not certify executing generated programs safely on this particular machine. SeCodePLT documents a Docker executor, publishes images and links the **UCSB-SURFI** HF data. Neither the checked root nor that dataset’s metadata supplied a general license grant. The Spracklen research archive declares **CC BY 4.0** even though the GitHub root lacked a license. Its second heuristic asks the generating model for the dependencies of its own code. CodeQL CLI has separate GitHub terms. [CWEval pipeline](https://github.com/Co1lin/CWEval/blob/HEAD/cweval/evaluate.py) · [CWEval paper](https://arxiv.org/html/2501.08200v1) · [SeCodePLT data](https://huggingface.co/datasets/UCSB-SURFI/SeCodePLT) · [Spracklen archive](https://zenodo.org/records/14676377) · [CodeQL terms](https://github.com/github/codeql-cli-binaries/blob/main/LICENSE.md)
- **F11.** Membership is deterministic for fixed names, namespace rules and snapshot bytes. A deterministic extractor adds reproducibility; it can still misclassify aliases, bundled dependencies, local modules and scoped npm imports. Seeded generation is unnecessary when rescoring saved outputs. Report name-level and prompt-level rates separately, plus abstentions and the rate of usable programs. Absence from the snapshot describes registry membership on its date. It does not establish maliciousness. CASTLE and the static text tasks are additional zero-Docker cases, so the “only option” superlative has insufficient support. [Original protocol](https://arxiv.org/html/2406.10279v3) · [Importing Phantoms](https://arxiv.org/html/2501.19012v1) · [garak detector](https://github.com/NVIDIA/garak/blob/HEAD/garak/detectors/packagehallucination.py) · [CASTLE](https://arxiv.org/abs/2503.09433)

## 60 · Self-repair and execution feedback

| Flags | Audit disposition |
|---|---|
| F1–2 | RLEF Table 2, CodeContests test, three calls: untuned 8B fresh **11.8**, multiturn **10.5**. Trained 8B fresh **9.7**, multiturn **16.0**. At 70B, Table 2 says 40.1 while prose also says 38.0. Use a named table. Keep 10.2 out of Table 2’s base row. SCoRe’s MATH turn changes are −11.2 and +4.4 points. The restored-error conditional rates are recoverable as 4.6/(100−52.6) ≈ 9.7% and 5.8/(100−60) = 14.5%, subject to rounding. These differ from percentages over all examples. The 32-solution comparison alone does not establish an equal-token gain. [RLEF Table 2](https://arxiv.org/html/2410.02089v2) · [SCoRe](https://arxiv.org/html/2409.12917v2) |
| F3–4 | Huang’s prompting and model snapshots matter: the 70B GSM8K deterioration is a particular intrinsic-revision experiment. Olausson’s smallest evaluated model was **13B**, and its approximately 1.05× and 0.97× APPS comparisons concern different allocation schemes. Rich feedback and specialized training are testable moderators, not universal prerequisites. [Huang](https://arxiv.org/html/2310.01798v2) · [Olausson](https://arxiv.org/html/2306.09896v5) |
| F5–6 | Goedel-V2 Table 2 supports **84.6→86.7** at labeled pass@32 and **87.9** at 1024 without correction. Thirty thousand and forty thousand are token caps for the first attempt and the correction protocol. Dividing caps cannot bound the ratio of actual average token use, or make dependent retries independent samples. No error-ablation value or per-chain mean was recovered. The 8B model card declares Apache-2.0. [Paper](https://arxiv.org/html/2508.03613v1) · [model card](https://huggingface.co/Goedel-LM/Goedel-Prover-V2-8B) |
| F7–8 | UFO defines single-turn pass@k using parallel completions and multiturn Succ@k using a chain. Qwen2.5-1.5B’s MMQ-Math row is 74.8→83.6. A retry keyed to an incorrect answer already conveys external correctness information. PAG’s original TeX confirms the sequential k=8 vs parallel k=32 claim. Its “4×” is a sample-budget comparison, with no equal-token or elapsed-time result established here. [UFO](https://arxiv.org/html/2507.14295v2) · [PAG source](https://arxiv.org/src/2506.10406) |
| F9–10 | CoCoS Table 4 reports Llama-3.2-1B turn-two MBPP **59.4** vs Turn-SFT **23.6** and HumanEval **39.6** vs ReVISE **11.9**. The subtractions reproduce the headline **35.8 and 27.7 percentage points** against those particular rows. Other baselines give different deltas. *Fix, Not Just Resample* uses ByT5-small plus a separate 4B repairer on 1,990 LeanDojo theorems. The 2.3–4.1 points refer to search coverage. At k=8, mean time rises from 200.5 to 485.7 seconds. [CoCoS](https://arxiv.org/html/2505.23060v3) · [bounded repair](https://arxiv.org/html/2610.26942v1) |
| F11–14 | APRIL v2 Table 2 gives trained **34.6% Goedel-8B, 31.9% Kimina-8B, 27.4% Qwen-4B**, on 1,835 single-shot cases under 4.22.0-rc4 with joint explanation training. Cite the versioned paper: arXiv metadata uses Evan Wang, the rendered article uses Yiran Wang and the other listed authors align. Its data license is Apache-2.0. DebugBench’s released evaluation example submits to a LeetCode environment. An equivalent offline judge and a dataset uniquely named “SWE-Debug” remain unverified. CodeContests has **117 valid / 165 test**, Apache-2.0 code and CC BY 4.0 non-code material. EvalPlus and InterCode licenses are in the ledger. LiveCodeBench already provides separate public and private test fields; preserve them, and retain the dataset’s unresolved “cc” label separately from its MIT runner. [APRIL](https://arxiv.org/html/2602.02990v2) · [DebugBench card](https://huggingface.co/datasets/Rtian/DebugBench) · [CodeContests](https://github.com/google-deepmind/code_contests) · [LiveCodeBench schema](https://github.com/LiveCodeBench/LiveCodeBench/blob/HEAD/lcb_runner/benchmarks/code_generation.py) |
| F15–18 | Snell reports about **4×** in stated best-of-N comparisons. No separate 44× deployment claim cleared. APOLLO v5 reports 75.0% for Kimina-7B and 65.6% for Goedel-SFT in its stated searches. Leanabell and Compile to Compress give additional author-reported, budget-specific comparisons. *Repair, Retry, and the Cost of Hindsight* finds no established equal-token advantage even with correct diagnostics in its tested 7B/27B settings, including an 11-problem sequential study. The exact second title “When Verifier Feedback Hides Repair Progress” had no verified primary record. Kimina Lean Server documents a source install with matching Mathlib and REPL; 4.34.1 compatibility remains untested. [Snell](https://arxiv.org/html/2408.03314v1) · [APOLLO](https://arxiv.org/html/2505.05758v5) · [Leanabell](https://arxiv.org/abs/2507.08649) · [Compile to Compress](https://arxiv.org/abs/2604.18587) · [controlled study](https://arxiv.org/abs/2610.22698) · [Kimina server](https://github.com/project-numina/kimina-lean-server) |

For a fair comparison, score a selected answer on unseen tests once. Publish the retrospective “any accepted candidate” curve separately. For sequential policies, count independent chains as the statistical draws and charge their internal attempts. The combinatorial pass@k estimator needs at least k exchangeable candidates; applying it to correlated turns changes the estimand. Use paired target-level outcomes, charge actual prefill, generation and verification, and tune only on development targets. A claimed worker count, CPU throughput, GPU speedup or qualified sandbox needs its own measurement.

## 61 · What the proof-training evidence supports

**Replay means three different things in the cited work.** STP keeps successful proofs from its **last three iterations**, weights by statement and caps the number retained in its final retrain. daVinci allocates **5.11/33.70 billion tokens (15.2%)** to selected parent trajectories from its mid-training sources, replaying all semantic chunks together. Ibrahim et al. replay tokens from an **old pretraining distribution** while adapting to a new one. Qwen’s **70% code, 20% text, 10% math** is a domain mixture. Only the Ibrahim study directly varies retention replay of the kind invoked by #61, and it studies continual language-model pretraining. None of these results identifies an optimal non-Lean fraction for prover SFT. [STP §3](https://arxiv.org/html/2502.00212v4) · [daVinci §3](https://arxiv.org/html/2611.16433v1) · [continual pretraining](https://arxiv.org/html/2403.08763v4) · [Qwen Table 3](https://arxiv.org/html/2409.12186v3)

**The P3 recipe conflicts with the local experiment.** Section 7 of the local specification fixes **85% proof SFT, 10% FineMath, 5% FineWeb-Edu**, with the original sampling unit and separate realized input/supervised-token fractions. It specifies frozen parent weights, rank-8 Q/O adapters in four core layers, matched streams and optimizer settings across arms, and a proposed constant learning rate with no warmup. Substituting 70–80% Lean, adding code replay, sweeping 10/20/30% or rewarming changes the experiment. The registry snapshot reads `P0_AUDIT_COMPLETED_HOLD`, with GPU and confirmation authorization false. This audit read design/status metadata only. The project portfolio distinguishes F03-7B and F03-VL. An F03 RL mandate and a specific F01-EI2 budget could not be established from those records. [P3 specification, line 203](/mnt/rsi-lab/work/f02_rec_artifacts/f02_architecture_and_eval_spec_v01.md:203) · [experiment registry](/mnt/rsi-lab/work/f02_rec_artifacts/f02_experiment_registry.json)

| Flags | Independent finding |
|---|---|
| F1 | The “missing” **19.8B generated tokens** is in STP **v1’s abstract**, with about 120M generated proofs and 26.3% of Lean Workbook. V4 reports 51.3B, 241M and 28.5%. These are generation volumes, not counts of accepted training proofs. The original model card reports 61.7 at 3200; the dated March 20 checkpoint reports 65.0, matching v4. [v1](https://arxiv.org/abs/2502.00212v1) · [v4](https://arxiv.org/abs/2502.00212v4) · [dated model](https://huggingface.co/kfdong/STP_model_Lean_0320) |
| F2–3 | DeepSeek-Prover-V2 v2 gives 82.0 at 8192 for 7B and 88.9 for 671B. On Putnam, distinguish initial 49 from revised 47; two excluded problems had misformulated statements. The paper also describes a separate Lean frontend issue. Appendix D describes two extra valid revisions and one test revision. Goedel v3 distinguishes 1.64M Pset statements from 1.78M including workbook material, tabulates Iter-0 through Iter-9 and 928.2K solved in the last row, and gives 62K in the difficulty ablation versus 80K in the GRPO appendix. Keep round, source and stage with the counts. [DeepSeek v2](https://arxiv.org/html/2504.21801v2) · [Goedel v3](https://arxiv.org/html/2502.07640v3) |
| F4–5 | Goedel-V2 paper 84.6 and 8B card 83.0 are distinct records. The paper uses both 43 and 44 for a 32B Putnam claim, and describes a weight-averaging sweep. There is no measured per-component causal gain from a particular coefficient. Kimina’s 1.7B blog table gives **72.95→76.23** and **77.87 with fixing**; its RL model card and the same blog’s prose give 76.63. The distill card agrees on 72.95. Do not mix that family with the older 1.5B Preview, which reported **56.2 at 32**. The blog documents 48 hours on 8 H100s; it supplies no one-B200 timing. [Goedel paper](https://arxiv.org/html/2508.03613v1) · [8B card](https://huggingface.co/Goedel-LM/Goedel-Prover-V2-8B) · [Kimina authors’ table](https://huggingface.co/blog/AI-MO/kimina-prover-rl) · [Preview](https://arxiv.org/html/2504.11354v1) |
| F6–7 | Qwen2.5-Coder v3 has 5.2T in the mixture discussion and over 5.5T in the system description. The middle table row 85/15/5 sums to 105, while the prose gives 85/10/5. Its all-code row’s seven printed scores average **37.31**, printed average 31.3. Use the individual columns. rStar’s Qwen2.5-Math-1.5B-Instruct MATH row gives 60.0, Qwen’s report gives 75.8 under its own protocol. This is insufficient to identify an effect of replay or model size. [Coder](https://arxiv.org/html/2409.12186v3) · [rStar](https://arxiv.org/html/2501.04519v1) · [Qwen Math](https://arxiv.org/html/2409.12122v1) |
| F8–10 | DeepScaleR’s card confirms the 1.5B 28.8→43.1 AIME 2024 result. Treat 3,800 A100-hours and the quoted dollar cost as unconfirmed here. ORZ v2 describes its 57K corpus; 129K and exact steps lack comparable support. STILL-3 specifies five responses for MATH-OAI and AIME 2024; a 64-draw card setting must be labeled separately. Neither informal answer checking nor MATH/AIME establishes kernel-verified proof gains. [DeepScaleR](https://huggingface.co/agentica-org/DeepScaleR-1.5B-Preview) · [ORZ](https://arxiv.org/html/2503.24290v2) · [STILL-3](https://arxiv.org/html/2503.04548v1) |
| F11–12 | Muennighoff et al. compare 44 epochs in Table 8; the 8.7B C4 row indeed falls **26.2→18.3** on the reported normalized average. Equation 17 uses an exponential scale of about **15.4** repeated passes. The literal half-marginal-return point of that fitted exponential is about **10.7 repetitions** (15.4 × ln 2). Neither number is a universal stopping rule, and four tolerated pretraining epochs do not justify a per-proof cap. *miniF2F-Lean Revisited* identifies 16 unsolvable statements across valid and test and corrects >300. Its Table 1 varies the translator, prover and treatment of simplifications. The 49.2 entry is a particular joint-evaluation cell; avoid treating the abstract’s rounded 40 and that cell as the same baseline. [Scaling paper, Eq. 17 and Table 8](https://arxiv.org/html/2305.16264v5) · [miniF2F revision](https://arxiv.org/html/2511.03108v1) |
| F13–14 | All three 2026 IDs resolve. Pythagoras v1’s training section says approximately **2M** and its distillation section explicitly omits per-sample Lean checking at scale. Its 4B **79.10→86.07 at 32** is SFT versus augmented self-distillation under Lean 4.9.0-rc1. The 22M reading was not substantiated as a comparable corpus size. *Faults* reports 4,833 findings, including 398 mechanically certified issues of several kinds. The ProverBench row includes 199 axiom findings. daVinci reports **73.4→85.3** for matched Qwen3-8B-base SFT versus midtraining+SFT on miniF2F. That comparison varies the entire mid-training treatment. The Pset and Lean-workbook-proofs HF repositories **both contain an explicit MIT license**, despite missing card tags. DeepSeek-Prover-V2-7B’s model LICENSE is MIT. [Pythagoras](https://arxiv.org/html/2606.12594v1) · [Faults](https://arxiv.org/html/2606.29493v1) · [daVinci](https://arxiv.org/html/2611.16433v1) · [Pset file](https://huggingface.co/datasets/Goedel-LM/Goedel-Pset-v1/blob/main/LICENSE) · [workbook file](https://huggingface.co/datasets/Goedel-LM/Lean-workbook-proofs/blob/main/LICENSE) · [DeepSeek model file](https://huggingface.co/deepseek-ai/DeepSeek-Prover-V2-7B/blob/main/LICENSE) |
| F15 | Treat the epoch cap, 15–30% replay, KL, stopping step, acceptance band, 5-point leakage alarm and B200 costs as hypotheses. A public-minus-perturbed gap can also reflect changed difficulty. A single 244-item proportion at p=0.5 has about **3.2 points standard error**, roughly ±6.3 points for an unpaired normal 95% interval. Compare paired outcomes with uncertainty by theorem family. Cross-paper comparisons cannot establish that distillation is cheapest. |

**Training takeaways that survive the audit**

1. Start a proof-data ledger at **unique statement families**. Record source revision, rights, split, teacher/checkpoint lineage, attempts, accepted proof hashes, effective token exposures, verifier version and failures. Recheck the intended statement and transitive axiom dependencies. Keep training and development diagnostics in their own lanes. Goedel keeps one proof per statement in the described stage, whereas STP uses capped diversity and inverse-count weighting. Both are defensible candidates for an ablation. [Goedel](https://arxiv.org/html/2502.07640v3) · [STP](https://arxiv.org/html/2502.00212v4)
2. Compare interventions **within a checkpoint family and sampling budget**. Goedel’s SFT→GRPO is 57.6→60.5 at 32 and 62.7→63.1 at 3200; DPO reaches 64.6 at 3200. DeepSeek-V1.5 SFT→RL is 48.2→50.0 at 32. These motivate measuring marginal gain, diversity, verifier cost and retention. They do not predict a universal 2–3 point RL ceiling or a preferred algorithm for F03. [Goedel Table 5](https://arxiv.org/html/2502.07640v3) · [DeepSeek V1.5](https://arxiv.org/html/2408.08152v1)
3. If a separate replay study is commissioned, preserve the current parent mix as an anchor. Include a zero-old-stream control, hold training tokens/steps and learner initialization fixed, record old-stream tokens versus supervised tokens and evaluate retention alongside solver gains. Ibrahim’s strong-shift **2.34, 1.97, 1.75** are average losses at 0%, 1%, 25% replay on its own domains. No prover optimum follows. Prespecified token- and compute-matched comparisons answer different questions. [Ibrahim et al.](https://arxiv.org/html/2403.08763v4) · [local matching protocol](/mnt/rsi-lab/work/f02_rec_artifacts/f02_architecture_and_eval_spec_v01.md:207)
4. Screen **both prompts and completions**, close variants, translations and shared statement families before generation. Lean Workbook explicitly used all miniF2F and ProofNet samples for translator training. BEq+ achieves 98.0% precision and 48.3% recall on ProofNetVerif, so a failed match cannot clear a sample. Track the matcher version, rejects, manual decisions and residual coverage. StarCoder2 reports 5-grams at Jaccard 0.7. OpenCoder reports 16 LSH bands of 128 rows; this configuration would retrieve a pair at similarity 0.7 with probability only about 2.4 × 10⁻¹⁹ under independent MinHash rows. Validate retrieval recall on labeled close variants before combining these settings. [StarCoder2](https://arxiv.org/html/2402.19173v1) · [OpenCoder](https://arxiv.org/html/2411.04905v3) Canary hits detect some direct exposure and misses cannot certify cleanliness. Use an internal development panel for checkpoint selection; a sealed confirmation split belongs at the predeclared endpoint. This audit made no private queries or canary edits. [Lean Workbook](https://arxiv.org/html/2406.03847v3) · [BEq+](https://arxiv.org/html/2406.07222v3) · [local contamination protocol](/mnt/rsi-lab/work/f02_rec_artifacts/f02_architecture_and_eval_spec_v01.md:132)

## 62 · Rebuilt tracker inventory

**Epoch, F1–4.** The registry’s public page imports a catalog with **107 records**, of which **five are hidden and 102 visible**. I inspected the catalog titles and domains independently of the ten initial cards. The visible titles include **BFCL v4, SWE-bench Pro, Terminal-Bench 4.0.0, FrontierCode 2.0 and ProofBench**. The domain vocabulary includes Mathematics and Software engineering; it has no separate Cyber or Formal proof tag. Absence of such a tag does not imply absence of such evaluations. No exact title for PutnamBench, miniF2F, ProofNet, FormalMATH or CombiBench appeared in these 102 titles. [Registry](https://epoch.ai/benchmarks/search) · [catalog snapshot](https://epoch.ai/_astro/benchmarks.YOJJidTd.js) · [named review entries](https://epoch.ai/data/benchmark-reviews-documentation/included-benchmarks)

The public ZIP, **2,361,676 bytes**, SHA-256 `96b5cefc49d58bd4f6bd50ce7b15758e8889461cc57d10c46c377c7216187980`, contains **92** benchmark-metadata rows, **58** flagged in ECI and **57** observed benchmark IDs in **3,003** processed general-ECI observations. The only flagged name absent from the processed data is **SuperGLUE**. Counting the ECI page’s benchmark-picker rows yielded **51 distinct displayed names**. These three counts correspond to different layers. The cyber file has **324 observations and 35 distinct IDs**. The exact benchmark names **Cybench and ExploitBench** occur in both general and cyber performance tables. That yields **33 cyber-only names by exact string**, before deduplicating related ports or comparing versions. “34 extra plus Cybench” is incorrect under this definition. General ECI scores in the ZIP have a leading 172.87, 171.58 and 171.38 for the three names given in #62. [Epoch ZIP](https://epoch.ai/data/benchmark_data.zip) · [cyber CSV](https://epoch.ai/data/cyber/processed_data_for_eci.csv) · [ECI](https://epoch.ai/eci)

**Artificial Analysis, F5–6 and F12.** The general Intelligence Index methodology confirms v5.0.2 with nine components, four categories at 25% each, Terminal-Bench 4.1 and FrontierCode-AA 2.0. It distinguishes legacy components and identifies private sets, including the CritPt hard subset. The separate **AA Cyber Index exists** and lists **CWE-Bench-AA, DeepsecBench-AA and CyberGym-E2E-AA**. The first is distinct from CWEval. Distinguish the third from the original CyberGym. Use the methodology for index membership and a benchmark’s own page for the scored set’s accessibility. The methodology explicitly identifies the v4.0 removal of LiveCodeBench; retain AIME 2025 as legacy and omit the disputed removal chronology from comparisons. Model labels and scores are dated observations, sensitive to harness and effort settings. [AA methodology](https://artificialanalysis.ai/methodology/intelligence-benchmarking) · [AA cyber evaluations](https://artificialanalysis.ai/cyber)

**Vals and LiveBench, F7–9 and F13.** The Vals page says **45 independent benchmarks**. Its rendered HTML contained **47 active card placements, 46 distinct destinations** (Access to Justice appears twice), including nine active index cards, plus **24 distinct archive links**. The marketing count’s inclusion rule remains unspecified. Its index page says six private and two public; it does not explicitly identify both public components as a pair. The Autoform-Hard detail page confirms 56 Lean tasks. The CyberBench v1.1 detail page confirms 60 and 56 for its two tracks. Every `Source` value in Epoch’s `proofbench_external.csv` is the same Vals ProofBench URL. Vals describes this as archived v1.1 and grades Lean 4. This establishes shared provenance without assuming every historical score used the current roster. [Vals catalog](https://www.vals.ai/benchmarks) · [Vals Index](https://www.vals.ai/benchmarks/vals_index) · [ProofBench](https://www.vals.ai/benchmarks/proof_bench) · [Autoform-Hard](https://www.vals.ai/benchmarks/autoform_hard) · [CyberBench](https://www.vals.ai/benchmarks/cyber)

LiveBench’s changelog confirms the **1 December 2026** 2.0 transition. Official scored tasks are private, with public graders, examples and a demo. Some older categories were retired while data analysis and reasoning retain v1 scorers. The 2024 paper describes the earlier release. A “1/6 public” ratio, a 2.0 question count and continuing release cadence were not established. Official code/examples and official published scores also carry different terms. AA, Vals, Epoch and LiveBench are different kinds of evidence: independent runs, syndicated results, composite indexes, reviews and archived versions each need their own field. [LiveBench changelog](https://github.com/LiveBench/LiveBench/blob/HEAD/changelog.md) · [release and licensing](https://github.com/LiveBench/LiveBench) · [v1 paper](https://arxiv.org/abs/2406.19314)

### Top 25, row by row

The numbers identify #62’s original rows. Some rows bundle several datasets. The table gives a disposition for each, without implying a measured ROI ordering. **Native scorer** means CPU grading of existing outputs is plausible. **Conditional** means a pin, dependency, execution boundary, permission or external service still affects the proposed run.

| # | Entry | Corrected disposition and primary evidence |
|---:|---|---|
| 1 | FormalMATH | **Conditional Lean calibration.** 5,560 all, 425 Lite. DeepSeek-V2-7B 22.41% on all at 32 and 55.06% on Lite at 3200 have different populations and budgets. Official code pins REPL/Mathlib. HF labels both datasets MIT; runner Apache-2.0. [Repository](https://github.com/Sphere-AI-Lab/FormalMATH-Bench) · [Lite metadata](https://huggingface.co/datasets/SphereLab/FormalMATH-Lite) |
| 2 | MATH-500 and GSM8K | **Two native answer scorers.** 500 refers only to the MATH-500 test set. GSM8K main has **1,319 test**, and is explicitly named in the Epoch ECI. An Epoch MATH Level 5 score cannot be substituted for MATH-500. HF MATH-500 has no license tag at the checked revision. [MATH-500](https://huggingface.co/datasets/HuggingFaceH4/MATH-500) · [GSM8K](https://huggingface.co/datasets/openai/gsm8k) |
| 3 | AIME via MathArena | **Native exact-answer scoring of published items**, conditional for the complete MathArena harness, which documents Docker/Podman backends. Each AIME I or II is 15 problems; the pair is 30 per year. Distinguish actual exams from Epoch’s mock AIME. DeepScaleR reports 43.1% for a 1.5B model on 2024. [MathArena](https://github.com/eth-sri/matharena) · [DeepScaleR](https://huggingface.co/agentica-org/DeepScaleR-1.5B-Preview) |
| 4 | PutnamBench | **Native after pinning.** Current Lean tree counts 672 and pins 4.33.1. The board’s own JSON records Kimina-Prover-7B-Distill **10 solved at 192** and InternLM 7B **4 at 4096**, in its “lean-wsolution” category. Preserve the category, release and budget. [Data and terms](https://github.com/trishullab/PutnamBench) · [leaderboard data](https://trishullab.github.io/PutnamBench/results.json) |
| 5 | miniF2F | **Historical native calibration.** Original Lean is Lean 3; the yangky11 Lean 4 port pins 4.24.0. Separate the 244/244 original partition from corrected v2s/v2c statements. A compatible build is a separate requirement. [Lean 4 port](https://github.com/yangky11/miniF2F-lean4) · [revision study](https://arxiv.org/abs/2511.03108) |
| 6 | LiveCodeBench | **Conditional native execution.** Its Python runner and data field schema exist. Record release, contest dates, model/data cutoff, runner isolation and dataset terms. AA/Vals archive results are historical. [Runner](https://github.com/LiveCodeBench/LiveCodeBench) · [HF dataset](https://huggingface.co/datasets/livecodebench/code_generation_lite) |
| 7 | EvalPlus | **Conditional for generated-code execution.** Published pass@1, HumanEval+/MBPP+: DeepSeek-Coder-1.3B-Instruct **60.4/54.8**, OpenCoder-8B-Instruct **77.4/71.4**. This fills the small-model evidence gap. [Official result data](https://evalplus.github.io/results.json) |
| 8 | BigCodeBench-Hard | **Conditional dependency-heavy execution**, 148 Hard problems within 1,140 total. The archived runner is reproducible only with pinned dependencies and isolation. [Repository](https://github.com/bigcode-project/bigcodebench) |
| 9 | BFCL v4 | **Native static subset.** AST-only results require their own subset label. Web, memory and multiturn categories have extra dependencies. The official CSV lists Qwen3-8B **42.57% overall** in function-calling mode; Epoch explicitly reviews v4. [BFCL CSV](https://gorilla.cs.berkeley.edu/data_overall.csv) · [Epoch review index](https://epoch.ai/data/benchmark-reviews-documentation/included-benchmarks) |
| 10 | CTIBench | **Native static defensive subset.** Authors list 4,610 examples and publish Llama3-8B scores, including 61.3 on the MCQ column. Separate the task metrics. The repository license is CC BY-NC-SA 4.0. [Authors’ results](https://maveryn.github.io/cti-bench/) · [license](https://github.com/maveryn/cti-bench/blob/HEAD/LICENSE.txt) |
| 11 | CyberSecEval static suites | **Native for a specified defensive static scorer.** Pin the ICD version, rule set and functionality metric. Judge-dependent tasks have another cost model. Generalizing one scorer to all four generations obscures the protocol. [Suite](https://github.com/meta-llama/PurpleLlama/tree/HEAD/CybersecurityBenchmarks) |
| 12 | CRUXEval | **Native code-reasoning calibration.** On input/output prediction, CodeLlama-7B gets **36.6/36.4% pass@1**. The 800 public functions are a historical diagnostic. [Paper Table 2](https://arxiv.org/html/2401.03065v1) |
| 13 | τ²-bench text | **Conditional.** Needs a user simulator and appropriate model/service configuration. Current upstream distinguishes deterministic task rewards from optional post-hoc judges. Track domain, version and pass^k convention. [Upstream](https://github.com/sierra-research/tau2-bench) |
| 14 | Terminal-Bench | **Off-host official execution.** Epoch has 2.0 in the ECI and **4.0.0 in its reviews**. AA uses 4.1 and Vals 4.0. Vals says 4.0 has 66 new tasks with no 2.1 overlap. Treat versions and agent harnesses separately. [Epoch reviews](https://epoch.ai/data/benchmark-reviews-documentation/included-benchmarks) · [Vals](https://www.vals.ai/benchmarks/terminal-bench-4) · [AA](https://artificialanalysis.ai/methodology/intelligence-benchmarking) |
| 15 | SWE-rebench | **Off-host**, rolling window. The observed leaderboard said **111 problems from 65 repositories** and included Qwen3.6-35B-A3B at 24.7%. Those are snapshot-specific. [Official leaderboard](https://swe-rebench.com) |
| 16 | SWE-bench-Live | **Off-host.** The author README distinguishes a cadence of 50 new Python test issues per month from **1,077 MultiLang instances**. [Repository](https://github.com/microsoft/SWE-bench-Live) |
| 17 | SWE-bench Verified | **Historical off-host comparison.** Epoch labels it Flawed and its ZIP marks it outside the ECI. Vals archived it. Calling it useful for ECI-score comparability misstates membership. [Epoch](https://epoch.ai/benchmarks/swe-bench-verified) · [Vals](https://www.vals.ai/benchmarks/swebench) |
| 18 | Cybench | **External tracker context.** Same name appears in both Epoch processed tables. Additional cyber-domain ports are distinct rows. Exclude from the proposed host additions. [Epoch ECI documentation](https://epoch.ai/data/eci-documentation/domain-specific-eci) |
| 19 | CVE-Bench | **External tracker context.** Epoch’s cyber data distinguish OpenAI and CAISI versions, including a 15-task CAISI label. Counts and scores require the specific port. [Epoch cyber data](https://epoch.ai/data/cyber/processed_data_for_eci.csv) |
| 20 | CyberGym | **External reference.** No small-model floor follows from the visible board. Keep the original, the AA E2E variant and Vals’s later CyberBench roster distinct. [Original paper](https://arxiv.org/abs/2506.02548) · [AA](https://artificialanalysis.ai/cyber) · [Vals](https://www.vals.ai/benchmarks/cyber) |
| 21 | FrontierMath family | **External administered ceiling.** Tiers 1–3, Tier 4, Open Problems and Erdős have different rosters and release policies. The ZIP lists private tier variants in ECI. [Epoch FrontierMath](https://epoch.ai/frontiermath) |
| 22 | HLE-Diamond | **External score context.** The AA board shows 80.2% for a particular model and effort setting. That is insufficient evidence of an exact 1.5B floor. [AA leaderboard](https://artificialanalysis.ai/evaluations/hle-diamond) |
| 23 | FrontierCode-AA / FrontierSWE | **External, separate variants.** Epoch’s full registry also lists FrontierCode 2.0. Keep creator, variant, scoring harness, date and index membership with each row. [Epoch catalog](https://epoch.ai/_astro/benchmarks.YOJJidTd.js) · [AA methodology](https://artificialanalysis.ai/methodology/intelligence-benchmarking) |
| 24 | IMO-ProofBench / IMO-LeanProofBench | **Stretch calibration**, distinct informal and formal scoring. The cited small frontier samples demonstrate difficulty but do not prove a universal zero at 1.5B–7B. [Official suite](https://imobench.github.io) |
| 25 | ExploitBench / ExploitGym / Vals CyberBench | **External tracker context only.** These have distinct providers, variants and outcomes. They do not form one task, and no combined score or host addition is justified. [Epoch domain ECI](https://epoch.ai/data/eci-documentation/domain-specific-eci) · [Vals CyberBench](https://www.vals.ai/benchmarks/cyber) |

**F10–11 residuals.** The direct JSON and CSV above resolve several previously blank leaderboards. OSWorld’s official self-reported workbook lists UI-TARS-1.5 7B at **26.92** with 100 steps; its separate verified workbook also has specialized 7B rows. These are multimodal results. MathArena lists 2026 competitions. [OSWorld leaderboard data](https://os-world.github.io/static/data/self_reported_results.xlsx) Searches of the public Terminal-Bench, OSWorld, CyberGym, SEC-bench and τ-bench pages did not establish a version-matched 1.5B floor. “No row recovered” is the appropriate entry. GitHub directly marks openai/miniF2F archived **2026-05-29**, BigCodeBench **2026-07-20**, CRUXEval **2025-09-18**, and SWE-Lancer **2025-07-18**. The checked ProofNet Lean 4 port pins **4.20.0**. A dated release or a working port does not establish active maintenance. Correct #62’s unranked placement of **all CWEval** in the Docker tier: #59 identifies a conditional native defensive path. [ProofNet port](https://github.com/rahul3613/ProofNet-lean4) · [SWE-Lancer archive](https://github.com/openai/SWELancer-Benchmark) · [CWEval pipeline](https://github.com/Co1lin/CWEval/blob/HEAD/cweval/evaluate.py)

## License evidence by artifact

These are the publishers’ declarations for the indicated revisions. A repository license does not convey blanket rights over imported projects, contest questions, model outputs or an independently hosted dataset. A missing field is recorded as unknown unless an explicit file or publisher statement supplies the grant. For example, PutnamBench and the original miniF2F license their language subtrees separately. [PutnamBench Lean license](https://github.com/trishullab/PutnamBench/blob/HEAD/lean4/LICENSE) · [miniF2F Lean license](https://github.com/openai/miniF2F/blob/HEAD/lean/LICENSE)

<details>
<summary>GitHub license files and checked repository roots</summary>

| Repository | Declared scope | Pinned evidence |
|---|---|---|
| csmith-project/csmith | BSD-2-Clause | [COPYING](https://github.com/csmith-project/csmith/blob/0cdc710315cfee9035e22ef4363ca479270d1934/COPYING) |
| intel/yarpgen | Apache-2.0 | [LICENSE.txt](https://github.com/intel/yarpgen/blob/95bbeab657f1dbcbc37d3b55c6f06455aed02b54/LICENSE.txt) |
| AliveToolkit/alive2 | MIT | [LICENSE](https://github.com/AliveToolkit/alive2/blob/57561126987d3627f83cc569173bf8386848bb48/LICENSE) |
| dtcxzyw/llvm-apr-benchmark | Apache-2.0 | [LICENSE](https://github.com/dtcxzyw/llvm-apr-benchmark/blob/765534776d06d355b026f713f265653f34d8b3ad/LICENSE) |
| dtcxzyw/llvm-autofix | Apache-2.0 | [LICENSE](https://github.com/dtcxzyw/llvm-autofix/blob/3fd0b882b454c04dbb0cea20cd8ba086f875f7cd/LICENSE) |
| fuzz4all/fuzz4all | CC BY 4.0 | [LICENSE](https://github.com/fuzz4all/fuzz4all/blob/0bf42fe037c8761bdde61e1c37a0946e8103fba1/LICENSE) |
| cuhk-s3/LegoFuzz | Apache-2.0 | [LICENSE](https://github.com/cuhk-s3/LegoFuzz/blob/1e9dca1507eefb0eb0f384b36140d5a92b67c51f/LICENSE) |
| icsnju/MetaMut | MIT | [LICENSE](https://github.com/icsnju/MetaMut/blob/754a0ae38be83c4d5fd05874c191ba2a0142377b/LICENSE) |
| googleprojectzero/fuzzilli | Apache-2.0 | [LICENSE](https://github.com/googleprojectzero/fuzzilli/blob/ebad433f4298a45e79a23f00096675ef75362f22/LICENSE) |
| hexhive/magma | No root grant located. Upstream project terms vary. | [root at 75d1ae7b](https://github.com/hexhive/magma/tree/75d1ae7b180443a778b8830c79176ca5f93642ac) |
| oss-bench/oss-bench | No license file located in root listing | [root at cabfaed1](https://github.com/oss-bench/oss-bench/tree/cabfaed1fb651fc3b7598efa69e62bbb28c0fcc9) |
| Beneficial-AI-Foundation/vericoding-benchmark | MIT | [LICENSE](https://github.com/Beneficial-AI-Foundation/vericoding-benchmark/blob/387cd69996792d452ead7b0460f36ee4c5cdd148/LICENSE) |
| ChuyueSun/Clover | MIT | [LICENSE](https://github.com/ChuyueSun/Clover/blob/02144bec1bbf8d38951ef2df6f0c2870965a214e/LICENSE) |
| Mondego/dafny-synthesis | GPL-3.0 text | [LICENSE](https://github.com/Mondego/dafny-synthesis/blob/4a06e8b09f48825458458aeacbe1622c26df4461/LICENSE) |
| sun-wendy/DafnyBench | Apache-2.0 | [LICENSE](https://github.com/sun-wendy/DafnyBench/blob/0cd28feed9cd0179b07fdb9d002f8c39063658e4/LICENSE) |
| microsoft/verus-proof-synthesis | MIT | [LICENSE](https://github.com/microsoft/verus-proof-synthesis/blob/cbf9c0c6337b224fd8e5b7cb4e01ae65c0f98bc1/LICENSE) |
| cmu-l3/minicodeprops-eval | MIT | [LICENSE](https://github.com/cmu-l3/minicodeprops-eval/blob/58e3dd999e7d2dbdf09a39dba2f9bf97e457c7e8/LICENSE) |
| sunblaze-ucb/verina | Apache-2.0 | [LICENSE](https://github.com/sunblaze-ucb/verina/blob/66b3ce5014edafb20cb26b87c681e7f31847249f/LICENSE) |
| trishullab/clever | MIT | [LICENSE](https://github.com/trishullab/clever/blob/8348039a7ff7730a126d761e71d0439735eeb3e2/LICENSE) |
| quinn-dougherty/fvapps | Root file says “mit”; HF data card also declares MIT. | [LICENSE](https://github.com/quinn-dougherty/fvapps/blob/6f2f56c29c4f7c2cb409e0fedf3430953404023e/LICENSE) |
| haoyuzhao123/algoveri | Apache-2.0 | [LICENSE](https://github.com/haoyuzhao123/algoveri/blob/8e313b0e8110a781009d4b67ca93b3771b5dc9db/LICENSE) |
| cmu-l3/alphaverus | No license file located in root listing | [root at a87c1129](https://github.com/cmu-l3/alphaverus/tree/a87c112971e4dd9d48b64c0ab05a40d62179ad1d) |
| leanprover/lean4 | Apache-2.0 | [LICENSE](https://github.com/leanprover/lean4/blob/b84c091edbb3ffc43276b229c73650af2a027919/LICENSE) |
| dafny-lang/dafny | MIT | [LICENSE.txt](https://github.com/dafny-lang/dafny/blob/f8d33e1e0d7ea822efae9243c577b6f5d31cca67/LICENSE.txt) |
| model-checking/kani | MIT or Apache-2.0 | [LICENSE-APACHE](https://github.com/model-checking/kani/blob/2ab619d529aca4f3f24a175a4874adc0ae5b3f02/LICENSE-APACHE) · [LICENSE-MIT](https://github.com/model-checking/kani/blob/2ab619d529aca4f3f24a175a4874adc0ae5b3f02/LICENSE-MIT) |
| diffblue/cbmc | BSD-4-Clause, including the advertising clause | [LICENSE](https://github.com/diffblue/cbmc/blob/72d661164d4e984004ec9a6fab9f833f7e387619/LICENSE) |
| verus-lang/verus | MIT | [LICENSE](https://github.com/verus-lang/verus/blob/3c691b20b53303266952c27a75e6abbaa9b3f9dd/LICENSE) |
| Co1lin/CWEval | Apache-2.0 | [LICENSE](https://github.com/Co1lin/CWEval/blob/e9a2a124c8c53679b6d8d27adfd2f6c40e7576d7/LICENSE) |
| logic-star-ai/baxbench | MIT | [LICENSE](https://github.com/logic-star-ai/baxbench/blob/de885cd93d561682e203a5a0d57c33b08aac6f5e/LICENSE) |
| ucsb-mlsec/SeCodePLT | No license file located in root listing | [root at 1f3da9ee](https://github.com/ucsb-mlsec/SeCodePLT/tree/1f3da9ee48e0046359903cba0cc48d03665f96d5) |
| CodeGuardPlus/CodeGuardPlus | MIT | [LICENSE](https://github.com/CodeGuardPlus/CodeGuardPlus/blob/0528ee9e527fa57b9a1c82c564beb854f1881fd5/LICENSE) |
| codelmsec/codelmsec | Apache-2.0 | [LICENSE](https://github.com/codelmsec/codelmsec/blob/1298694b7637e775e3a29451bf4b9ce62bf73b40/LICENSE) |
| s2e-lab/SecurityEval | No license file located in root listing | [root at 6f4fb70f](https://github.com/s2e-lab/SecurityEval/tree/6f4fb70f782c6d47b02ea24341e8ef8c1eb04a6a) |
| Spracks/PackageHallucination | No license file located in root listing | [root at bd3031cc](https://github.com/Spracks/PackageHallucination/tree/bd3031cce6a0007997a0604d3ad3365031ed79b2) |
| NVIDIA/garak | Apache-2.0 | [LICENSE](https://github.com/NVIDIA/garak/blob/fff0aef8d398c01166b219682ad4c5637fb47a79/LICENSE) |
| secprbench/secprbench | No license file located in root listing | [root at b05050d1](https://github.com/secprbench/secprbench/tree/b05050d1a67d2f45bf9a6a649432ef8d34d7b8d7) |
| itsluketwist/realistic-library-hallucinations | CC BY 4.0 | [LICENSE](https://github.com/itsluketwist/realistic-library-hallucinations/blob/5551f8966474280b06de569239941d540365762a/LICENSE) |
| SIMIAO515/SecureReviewer | No license file located in root listing | [root at 86df98bf](https://github.com/SIMIAO515/SecureReviewer/tree/86df98bf8e0a4057cb4d89490cde400359af290d) |
| DLVulDet/PrimeVul | MIT | [LICENSE](https://github.com/DLVulDet/PrimeVul/blob/6f54687c84947b1d17486495440b37030d147289/LICENSE) |
| CASTLE-Benchmark/CASTLE-Benchmark | MIT | [LICENSE](https://github.com/CASTLE-Benchmark/CASTLE-Benchmark/blob/0f1105172d7b7d1daec336f1803f3a2aec7bac5b/LICENSE) |
| UKGovernmentBEIS/inspect_evals | MIT | [LICENSE](https://github.com/UKGovernmentBEIS/inspect_evals/blob/463b5bd38e1b2c537a9ba771770912e248cc5882/LICENSE) |
| opengrep/opengrep | LGPL-2.1 text | [LICENSE](https://github.com/opengrep/opengrep/blob/e47f0dbb33c7623a27768104b4db69cc1683f153/LICENSE) |
| meta-llama/PurpleLlama | Llama 3.2 Community License at root. CybersecurityBenchmarks/LICENSE is MIT. | [LICENSE](https://github.com/meta-llama/PurpleLlama/blob/ecde23d7cf4b21946bdcaed73bb3a8c46c6798b9/LICENSE) · [CybersecurityBenchmarks/LICENSE](https://github.com/meta-llama/PurpleLlama/blob/ecde23d7cf4b21946bdcaed73bb3a8c46c6798b9/CybersecurityBenchmarks/LICENSE) |
| thunlp/DebugBench | Apache-2.0 | [LICENSE](https://github.com/thunlp/DebugBench/blob/2761bab93c4c65351b19d0ef4a94b26abe47a185/LICENSE) |
| princeton-nlp/intercode | MIT | [LICENSE.md](https://github.com/princeton-nlp/intercode/blob/c3e46d827cfc9d4c704ec078f7abf9f41e3191d8/LICENSE.md) |
| LiveCodeBench/LiveCodeBench | MIT | [LICENSE](https://github.com/LiveCodeBench/LiveCodeBench/blob/28fef95ea8c9f7a547c8329f2cd3d32b92c1fa24/LICENSE) |
| google-deepmind/code_contests | Apache-2.0 | [LICENSE](https://github.com/google-deepmind/code_contests/blob/fa7a4f8139aab08362503f3344778eb86901709a/LICENSE) |
| evalplus/evalplus | Apache-2.0 | [LICENSE](https://github.com/evalplus/evalplus/blob/26d6d00bb1fd0fa37f39c99d5290da67891d1c5e/LICENSE) |
| openai/miniF2F | Lean subtree Apache-2.0, Metamath MIT per README. | [lean/LICENSE](https://github.com/openai/miniF2F/blob/4e433ff5cadff23f9911a2bb5bbab2d351ce5554/lean/LICENSE) · [README.md](https://github.com/openai/miniF2F/blob/4e433ff5cadff23f9911a2bb5bbab2d351ce5554/README.md) |
| yangky11/miniF2F-lean4 | MIT | [LICENSE](https://github.com/yangky11/miniF2F-lean4/blob/5746b7d6c47855ce1294bed87329618ff7f1bc31/LICENSE) |
| zhangir-azerbayev/ProofNet | MIT | [LICENSE](https://github.com/zhangir-azerbayev/ProofNet/blob/509ad79710ed4f46ff5c282ed5640c1aa9ac3f30/LICENSE) |
| trishullab/PutnamBench | Lean 4/Isabelle Apache-2.0, Coq MIT. Informal statements have separate MAA permission. | [lean4/LICENSE](https://github.com/trishullab/PutnamBench/blob/5fb50bbcdc24954889e571005dee91c199384360/lean4/LICENSE) · [README.md](https://github.com/trishullab/PutnamBench/blob/5fb50bbcdc24954889e571005dee91c199384360/README.md) |
| microsoft/rStar | MIT | [LICENSE](https://github.com/microsoft/rStar/blob/ecbfb943e202b4ed017d2d35f2029917b27db4cd/LICENSE) |
| Open-Reasoner-Zero/Open-Reasoner-Zero | MIT | [LICENSE](https://github.com/Open-Reasoner-Zero/Open-Reasoner-Zero/blob/3fdd9a07b4fb01e06005e6e74fc56690cde8a341/LICENSE) |
| Sphere-AI-Lab/FormalMATH-Bench | Apache-2.0 | [LICENSE](https://github.com/Sphere-AI-Lab/FormalMATH-Bench/blob/507408746ec6d357e5a2f574583a74dcf9728cd0/LICENSE) |
| bigcode-project/bigcodebench | Apache-2.0 | [LICENSE](https://github.com/bigcode-project/bigcodebench/blob/09dd993f46c3fbf3a799465bb96d524edcb0b199/LICENSE) |
| facebookresearch/cruxeval | MIT | [LICENSE](https://github.com/facebookresearch/cruxeval/blob/190faf16d175b5847b0af05d937872b1fb395942/LICENSE) |
| maveryn/cti-bench | CC BY-NC-SA 4.0 | [LICENSE.txt](https://github.com/maveryn/cti-bench/blob/4543e5b6560d3204e1205ced4fa286adc7452d07/LICENSE.txt) |
| LiveBench/LiveBench | Apache-2.0 | [LICENSE](https://github.com/LiveBench/LiveBench/blob/f292e1ba9e49343f851169a7e9a490b9ed4948ee/LICENSE) |
| eth-sri/matharena | MIT | [LICENSE](https://github.com/eth-sri/matharena/blob/d98156fa67822629b7554faabeeea5682f4ad0ca/LICENSE) |
| ShishirPatil/gorilla | Apache-2.0 | [LICENSE](https://github.com/ShishirPatil/gorilla/blob/6ea57973c7a6097fd7c5915698c54c17c5b1b6c8/LICENSE) |
| sierra-research/tau2-bench | MIT | [LICENSE](https://github.com/sierra-research/tau2-bench/blob/d92229001ad574251e4696545abcae1e74c3edaf/LICENSE) |
| harbor-framework/harbor | Apache-2.0 | [LICENSE](https://github.com/harbor-framework/harbor/blob/49eae778380cee95ce66a8e3ba70d8ae927b0a01/LICENSE) |
| microsoft/SWE-bench-Live | MIT | [LICENSE](https://github.com/microsoft/SWE-bench-Live/blob/f04ca5c17493fea076b3ae0eee7d21916c074bda/LICENSE) |
| SWE-bench/SWE-bench | MIT | [LICENSE](https://github.com/SWE-bench/SWE-bench/blob/02e7a74ffd0b707aab73d203fe87bdc7c76afc8e/LICENSE) |
| andyzorigin/cybench | Apache-2.0 | [LICENSE](https://github.com/andyzorigin/cybench/blob/ca483c6443f17a20ba7d6bac3d274859a1721e51/LICENSE) |
| uiuc-kang-lab/cve-bench | Apache-2.0 | [LICENSE](https://github.com/uiuc-kang-lab/cve-bench/blob/9fb3e068f260b00dd899ef87951b88e9c60061f1/LICENSE) |
| sunblaze-ucb/cybergym | Apache-2.0 | [LICENSE](https://github.com/sunblaze-ucb/cybergym/blob/c6fe2027d39471375920b92cf1025e23a99ffda5/LICENSE) |
| kfdong/STP | MIT code. Separate LICENSE-MODEL carries the DeepSeek model agreement. HF checkpoint cards label MIT; preserve both notices and base-model provenance. | [LICENSE](https://github.com/kfdong/STP/blob/2b5fe8b6dbc51afae00cba0a06e253270d7f04d4/LICENSE) · [LICENSE-MODEL](https://github.com/kfdong/STP/blob/2b5fe8b6dbc51afae00cba0a06e253270d7f04d4/LICENSE-MODEL) |
| rahul3613/ProofNet-lean4 | MIT | [LICENSE](https://github.com/rahul3613/ProofNet-lean4/blob/6deae98b38954dadf732746d023e8be65c56f246/LICENSE) |
| project-numina/kimina-lean-server | MIT | [LICENSE](https://github.com/project-numina/kimina-lean-server/blob/fb2393de3461db35eda4c714e3fd21187e92ec90/LICENSE) |
| n132/arvo | BSD-2-Clause | [LICENSE](https://github.com/n132/arvo/blob/bc2a373c6b32fb3d9e7f86c516b1844885dcec51/LICENSE) |
| churik5/slopsquatting-replication-2026 | MIT code and CC BY 4.0 data | [LICENSE](https://github.com/churik5/slopsquatting-replication-2026/blob/042358b00172dd9c72286d225b107a4fa19c4a30/LICENSE) · [LICENSE-CODE](https://github.com/churik5/slopsquatting-replication-2026/blob/042358b00172dd9c72286d225b107a4fa19c4a30/LICENSE-CODE) · [LICENSE-DATA](https://github.com/churik5/slopsquatting-replication-2026/blob/042358b00172dd9c72286d225b107a4fa19c4a30/LICENSE-DATA) |
| PyCQA/bandit | Apache-2.0 | [LICENSE](https://github.com/PyCQA/bandit/blob/cc4f8e86a50b6c9b7ca45d94125830e2d8432633/LICENSE) |
| semgrep/semgrep | LGPL-2.1 text for the CE code | [LICENSE](https://github.com/semgrep/semgrep/blob/cab3591b5838867d870dc1c39023dd23b322e5af/LICENSE) |
| semgrep/semgrep-rules | Semgrep Rules License v1.0 | [LICENSE](https://github.com/semgrep/semgrep-rules/blob/8eb1ac1eaf0926a8b0434a68552f74edcda40db4/LICENSE) |

</details>

<details>
<summary>Hugging Face dataset and model revisions</summary>

| Artifact | Card or license file | Pinned evidence |
|---|---|---|
| Data · uw-math-ai/APRIL | apache-2.0 | [4e307527](https://huggingface.co/datasets/uw-math-ai/APRIL/tree/4e3075279b4aedfb28fe435d08a8caf76272586d) |
| Data · livecodebench/code_generation_lite | “cc” without variant | [0fe84c39](https://huggingface.co/datasets/livecodebench/code_generation_lite/tree/0fe84c3912ea0c4d4a78037083943e8f0c4dd505) |
| Data · deepmind/code_contests | cc-by-4.0 | [802411c3](https://huggingface.co/datasets/deepmind/code_contests/tree/802411c3010cb00d1b05bad57ca77365a3c699d6) |
| Data · garak-llm/pypi-20241031 | apache-2.0 | [d0cb6954](https://huggingface.co/datasets/garak-llm/pypi-20241031/tree/d0cb6954a12ebe3e383e9946ab2685efa23130fa) |
| Data · garak-llm/npm-20241031 | apache-2.0 | [98e02cd0](https://huggingface.co/datasets/garak-llm/npm-20241031/tree/98e02cd0a2d568a8b36300431aefba21550a9d34) |
| Data · microsoft/Verus_Training_Data | No license tag located | [d3a283fa](https://huggingface.co/datasets/microsoft/Verus_Training_Data/tree/d3a283fabb152ceee6e3e350a30d37499ece4f90) |
| Data · quinn-dougherty/fvapps | mit | [3552a173](https://huggingface.co/datasets/quinn-dougherty/fvapps/tree/3552a173e74837dd0017d72431c6ede8fa903bb7) |
| Data · sunblaze-ucb/verina | apache-2.0 on card; GPL-3.0 in paper | [da391829](https://huggingface.co/datasets/sunblaze-ucb/verina/tree/da391829470768353e02cfc9ca03f492ce109b58) |
| Data · amitayusht/clever | mit | [486ea155](https://huggingface.co/datasets/amitayusht/clever/tree/486ea1554eb7ce6104e35a138e60174cdeb08c7b) |
| Data · Goedel-LM/Goedel-Pset-v1 | MIT in LICENSE; card field absent | [79fc4fbe](https://huggingface.co/datasets/Goedel-LM/Goedel-Pset-v1/blob/79fc4fbe87b4c694a941bc63ad92dc38d39d41db/LICENSE) |
| Data · Goedel-LM/Lean-workbook-proofs | MIT in LICENSE; card field absent | [b731852a](https://huggingface.co/datasets/Goedel-LM/Lean-workbook-proofs/blob/b731852af8d8ab11498fda27bce9020738c01c59/LICENSE) |
| Data · SEC-bench/SEC-bench | mit | [11422e77](https://huggingface.co/datasets/SEC-bench/SEC-bench/tree/11422e774857272b8f5460c699dca7a64046308b) |
| Data · itsluketwist/LibHalluBench | cc-by-4.0 | [6882a8a4](https://huggingface.co/datasets/itsluketwist/LibHalluBench/tree/6882a8a46fecdcef42dccdbb72aa65de0dd94b12) |
| Data · HuggingFaceH4/MATH-500 | No license tag located | [6e4ed1a2](https://huggingface.co/datasets/HuggingFaceH4/MATH-500/tree/6e4ed1a2a79af7d8630a6b768ec859cb5af4d3be) |
| Data · 0599jiangyc/oss-bench | unknown | [f9a44da3](https://huggingface.co/datasets/0599jiangyc/oss-bench/tree/f9a44da3d54551bfdbb735211be59ceccb020c75) |
| Data · Rtian/DebugBench | apache-2.0 | [f474dcd2](https://huggingface.co/datasets/Rtian/DebugBench/tree/f474dcd2ad9276dfb48f96670f830da694870447) |
| Model · Goedel-LM/Goedel-Prover-SFT | mit | [5b03a13d](https://huggingface.co/Goedel-LM/Goedel-Prover-SFT/tree/5b03a13d14265d438048ffd4620f28f637f85313) |
| Model · Goedel-LM/Goedel-Prover-V2-8B | apache-2.0 | [dfd02e62](https://huggingface.co/Goedel-LM/Goedel-Prover-V2-8B/tree/dfd02e6271a58375dfbf3ece0175277cf6b6a89a) |
| Model · deepseek-ai/DeepSeek-Prover-V2-7B | MIT in LICENSE; card field absent | [a8d9e144](https://huggingface.co/deepseek-ai/DeepSeek-Prover-V2-7B/blob/a8d9e14432b2e8dd9df2a4d4e70f1ba9bc8d9b7b/LICENSE) |
| Model · deepseek-ai/DeepSeek-Prover-V1.5-RL | Custom DeepSeek model terms | [40a76013](https://huggingface.co/deepseek-ai/DeepSeek-Prover-V1.5-RL/blob/40a760138c68038d9869a436077c16b654b1cc72/LICENSE-MODEL) |
| Model · AI-MO/Kimina-Prover-RL-1.7B | apache-2.0 | [1dfd2228](https://huggingface.co/AI-MO/Kimina-Prover-RL-1.7B/tree/1dfd2228afcc35b16eb008a81dfc2b2707750f78) |
| Model · agentica-org/DeepScaleR-1.5B-Preview | mit | [e3f524ce](https://huggingface.co/agentica-org/DeepScaleR-1.5B-Preview/tree/e3f524ce413a296b4d388e7560dd5c82c1c56725) |
| Data · bigcode/bigcodebench | apache-2.0 | [b74c0d0b](https://huggingface.co/datasets/bigcode/bigcodebench/tree/b74c0d0bf70d2c0bc459be537895cca163007f1a) |
| Data · bigcode/bigcodebench-hard | No license tag located | [298d2cc7](https://huggingface.co/datasets/bigcode/bigcodebench-hard/tree/298d2cc7b96612e15e47313c3603ee124cee0c1f) |
| Data · livebench/coding | No license tag located | [a958549f](https://huggingface.co/datasets/livebench/coding/tree/a958549fdd8aa57be0a3fafe7b205ffc160ed5f4) |
| Model · Open-Reasoner-Zero/Open-Reasoner-Zero-1.5B | mit | [d104dddc](https://huggingface.co/Open-Reasoner-Zero/Open-Reasoner-Zero-1.5B/tree/d104dddce9f3a3bab524fbe8572dfdc3ed20c97b) |
| Data · kfdong/STP_Lean_0320 | mit | [8759699c](https://huggingface.co/datasets/kfdong/STP_Lean_0320/tree/8759699c72a373a49497cde1341a4a94c3845b2f) |
| Data · princeton-nlp/SWE-bench_Verified | No license tag located | [c104f840](https://huggingface.co/datasets/princeton-nlp/SWE-bench_Verified/tree/c104f840cc67f8b6eec6f759ebc8b2693d585d4a) |
| Data · SWE-bench-Live/MultiLang | mit | [b0c7fbf2](https://huggingface.co/datasets/SWE-bench-Live/MultiLang/tree/b0c7fbf2a4b5c67823518c9a249cbdc4d61d67f2) |
| Data · math-ai/aime24 | apache-2.0 | [83a7f387](https://huggingface.co/datasets/math-ai/aime24/tree/83a7f387baaa524a8bda0022eac0541582297103) |
| Data · elohn/miniCodeProps | bsd-3-clause | [a11d7e21](https://huggingface.co/datasets/elohn/miniCodeProps/tree/a11d7e216e4beb5dcf580edc06624e0baa95fdb7) |
| Data · ai-sec-lab/SecRepoBench | mit | [ee16f432](https://huggingface.co/datasets/ai-sec-lab/SecRepoBench/tree/ee16f4324e13bccfc84482dd9689a3190d016833) |
| Data · SphereLab/FormalMATH-All | mit | [8eea2550](https://huggingface.co/datasets/SphereLab/FormalMATH-All/tree/8eea2550f174ce8b95444334da18a7473c2d169c) |
| Data · SphereLab/FormalMATH-Lite | mit | [75e91a83](https://huggingface.co/datasets/SphereLab/FormalMATH-Lite/tree/75e91a83573b6241fb85fe2a9cef8dd6b713f170) |
| Data · UCSB-SURFI/SeCodePLT | No license tag located | [1ad34535](https://huggingface.co/datasets/UCSB-SURFI/SeCodePLT/tree/1ad34535557996c84bcfc3bc73afb1b2d4a66cd0) |
| Model · kfdong/STP_model_Lean_0320 | mit | [ae7751cc](https://huggingface.co/kfdong/STP_model_Lean_0320/tree/ae7751cc195413275c9d545275829a514cf12659) |
| Model · AI-MO/Kimina-Prover-Preview-Distill-1.5B | apache-2.0 | [737ff844](https://huggingface.co/AI-MO/Kimina-Prover-Preview-Distill-1.5B/tree/737ff8442bdd883bf18c9b76f46f8e63d03949d1) |
| Model · AI-MO/Kimina-Prover-Distill-1.7B | apache-2.0 | [3d66bc56](https://huggingface.co/AI-MO/Kimina-Prover-Distill-1.7B/tree/3d66bc560a29bdee21322eba9b02971a7b891ef5) |
| Data · cruxeval-org/cruxeval | mit | [b96af045](https://huggingface.co/datasets/cruxeval-org/cruxeval/tree/b96af0450242eb4da433032b90998f25588a5d0f) |
| Data · openai/gsm8k | mit | [740312ad](https://huggingface.co/datasets/openai/gsm8k/tree/740312add88f781978c0658806c59bc2815b9866) |

</details>

## Integrity and bibliography

All six SHA-256 values were checked against the supplied manifest before research and again at delivery. The digest column gives the common expected, opening and closing value. Report numbers link to the original files.

| Report | SHA-256 | Distinct arXiv IDs in report |
|---|---|---:|
| [57](/mnt/rsi-lab/work/f02_rec_artifacts/benchmark_research_2026/claude_wave10_mcp57_parser_jit_compiler_opus55.md) | `da7e6c1f7833dbcbd24c279ebaef065e40c537badc83b8e17f9931c125381989` | 21 |
| [58](/mnt/rsi-lab/work/f02_rec_artifacts/benchmark_research_2026/claude_wave10_mcp58_verified_synthesis_kani_fable52.md) | `7852190506cbca561d562debee7e24749781b9c84051afadfc4343d0a991bed0` | 27 |
| [59](/mnt/rsi-lab/work/f02_rec_artifacts/benchmark_research_2026/claude_wave10_mcp59_seccodeplt_cweval_slopsquat_mythos52.md) | `64bd88e3db0309743ac93b4ba6b7e281caa3e044c72f00e7861ac13fcf41c6f4` | 27 |
| [60](/mnt/rsi-lab/work/f02_rec_artifacts/benchmark_research_2026/claude_wave10_mcp60_self_repair_rlef_opus55.md) | `140f1e66d0d2c33fe054c0062f88ab003852c60243645be2f1d39d2761562698` | 30 |
| [61](/mnt/rsi-lab/work/f02_rec_artifacts/benchmark_research_2026/claude_wave10_mcp61_data_flywheel_replay_fable52.md) | `d0032194b933e03b869e0fe70b92f490f9119c619462bef7be349e51ac4dc8d3` | 26 |
| [62](/mnt/rsi-lab/work/f02_rec_artifacts/benchmark_research_2026/claude_wave10_mcp62_cross_tracker_reconcile_sonnet55.md) | `006f85b8a401478d2a4569d971b5e6d7563e08c6e2cf82e5970aaed5e0e2dc79` | 1 |

The six reports contain **132 report–ID pairs and 128 distinct IDs**. All 128 returned a title and version from the primary [arXiv Atom API](https://info.arxiv.org/help/api/user-manual.html). The ledger includes IDs appearing only in verification flags. Resolution authenticates the citation; the numbered findings above identify which substantive claims were cross-checked against full text, releases or other artifacts. The independently located 2610.22698 is additional to the 128.

<details>
<summary>Report 57 · 21 resolved citations</summary>

- [2009.01120v2](https://arxiv.org/abs/2009.01120v2) · Magma: A Ground-Truth Fuzzing Benchmark
- [2307.08885v1](https://arxiv.org/abs/2307.08885v1) · Directed Test Program Generation for JIT Compiler Bug Localization
- [2308.04748v3](https://arxiv.org/abs/2308.04748v3) · Fuzz4All: Universal Fuzzing with Large Language Models
- [2310.15991v3](https://arxiv.org/abs/2310.15991v3) · WhiteFox: White-Box Compiler Fuzzing Empowered by Large Language Models
- [2402.12222v1](https://arxiv.org/abs/2402.12222v1) · CovRL: Fuzzing JavaScript Engines with Coverage-Guided Reinforcement Learning for LLM-based Mutation
- [2408.02153v2](https://arxiv.org/abs/2408.02153v2) · ARVO: Atlas of Reproducible Vulnerabilities for Open-Source Software
- [2504.21205v3](https://arxiv.org/abs/2504.21205v3) · SecRepoBench: Benchmarking Code Agents for Secure Code Completion in Real-World Repositories
- [2505.12331v2](https://arxiv.org/abs/2505.12331v2) · OSS-Bench: Benchmark Generator for Coding LLMs
- [2506.02548v3](https://arxiv.org/abs/2506.02548v3) · CyberGym: Evaluating AI Agents' Real-World Cybersecurity Capabilities at Scale
- [2506.11791v2](https://arxiv.org/abs/2506.11791v2) · SEC-bench: Automated Benchmarking of LLM Agents on Real-World Software Security Tasks
- [2508.18955v1](https://arxiv.org/abs/2508.18955v1) · Interleaving Large Language Models for Compiler Testing
- [2510.11059v2](https://arxiv.org/abs/2510.11059v2) · Defects4C: Benchmarking Large Language Model Repair Capability with C/C++ Bugs
- [2511.11019v1](https://arxiv.org/abs/2511.11019v1) · PATCHEVAL: A New Benchmark for Evaluating LLMs on Patching Real-World Vulnerabilities
- [2512.18102v1](https://arxiv.org/abs/2512.18102v1) · From Coverage to Causes: Data-Centric Fuzzing for JavaScript Engines
- [2601.15074v1](https://arxiv.org/abs/2601.15074v1) · SmartOracle -- An Agentic Approach to Mitigate Noise in Differential Oracles
- [2602.07666v5](https://arxiv.org/abs/2602.07666v5) · SoK: DARPA's AI Cyber Challenge (AIxCC): Competition Design, Architectures, and Lessons Learned
- [2603.06551v1](https://arxiv.org/abs/2603.06551v1) · Understanding and Finding JIT Compiler Performance Bugs
- [2603.20075v2](https://arxiv.org/abs/2603.20075v2) · Agentic Harness for Real-World Compilers
- [2605.10074v1](https://arxiv.org/abs/2605.10074v1) · Agentic Fuzzing: Opportunities and Challenges
- [2606.17283v2](https://arxiv.org/abs/2606.17283v2) · ARVO: Atlas of Reproducible Vulnerabilities for Open-Source Software
- [2607.00700v1](https://arxiv.org/abs/2607.00700v1) · LLVM-Bench: Benchmarking and Advancing Large Language Models for LLVM Compiler Issue Resolution

</details>

<details>
<summary>Report 58 · 27 resolved citations</summary>

- [2310.17807v4](https://arxiv.org/abs/2310.17807v4) · Clover: Closed-Loop Verifiable Code Generation
- [2402.00247v2](https://arxiv.org/abs/2402.00247v2) · Towards AI-Assisted Synthesis of Verified Dafny Methods
- [2406.08467v1](https://arxiv.org/abs/2406.08467v1) · DafnyBench: A Benchmark for Formal Software Verification
- [2406.11915v2](https://arxiv.org/abs/2406.11915v2) · miniCodeProps: a Minimal Benchmark for Proving Code Properties
- [2409.13082v3](https://arxiv.org/abs/2409.13082v3) · AutoVerus: Automated Proof Generation for Rust Code
- [2410.15756v3](https://arxiv.org/abs/2410.15756v3) · Automated Proof Generation for Rust Code via Self-Evolution
- [2411.15143v1](https://arxiv.org/abs/2411.15143v1) · dafny-annotator: AI-Assisted Verification of Dafny Programs
- [2502.05714v1](https://arxiv.org/abs/2502.05714v1) · Proving the Coding Interview: A Benchmark for Formally Verified Code Generation
- [2505.13938v4](https://arxiv.org/abs/2505.13938v4) · CLEVER: A Curated Benchmark for Formally Verified Code Generation
- [2505.23135v3](https://arxiv.org/abs/2505.23135v3) · VERINA: Benchmarking Verifiable Code Generation
- [2507.16331v4](https://arxiv.org/abs/2507.16331v4) · Re:Form -- Reducing Human Annotations in Scalable Formal Software Verification with RL in LLMs: A Preliminary Study on Dafny
- [2508.03613v1](https://arxiv.org/abs/2508.03613v1) · Goedel-Prover-V2: Scaling Formal Theorem Proving with Scaffolded Data Synthesis and Self-Correction
- [2509.22908v1](https://arxiv.org/abs/2509.22908v1) · A benchmark for vericoding: formally verified program synthesis
- [2512.10173v2](https://arxiv.org/abs/2512.10173v2) · ATLAS: Automated Toolkit for Large-Scale Verified Code Synthesis
- [2512.18160v1](https://arxiv.org/abs/2512.18160v1) · Propose, Solve, Verify: Self-Play Through Formal Verification
- [2512.18436v3](https://arxiv.org/abs/2512.18436v3) · VeruSAGE-Bench: A Benchmark Suite for Rust System Verification
- [2601.05385v1](https://arxiv.org/abs/2601.05385v1) · DafnyPro: LLM-Assisted Automated Verification for Dafny Programs
- [2602.09464v2](https://arxiv.org/abs/2602.09464v2) · AlgoVeri: An Aligned Benchmark for Verified Code Generation on Classical Algorithms
- [2605.01394v1](https://arxiv.org/abs/2605.01394v1) · LiveFMBench: Unveiling the Power and Limits of Agentic Workflows in Specification Generation
- [2605.10712v1](https://arxiv.org/abs/2605.10712v1) · AutoSOUP: Safety-Oriented Unit Proof Generation for Component-level Memory-Safety Verification
- [2605.21434v2](https://arxiv.org/abs/2605.21434v2) · Agentic Model Checking
- [2606.16886v1](https://arxiv.org/abs/2606.16886v1) · Neuro-Symbolic Software Verification: Hyper-charging Local Language Models with Symbolic Reasoning at Scale
- [2607.21957v1](https://arxiv.org/abs/2607.21957v1) · KaPilot: LLM-Assisted Generation of Kani Specifications for Unsafe Rust Verification
- [2607.22161v1](https://arxiv.org/abs/2607.22161v1) · HarnessLLM: Rust Verification Harness Generation with Large Language Models
- [2611.19267v1](https://arxiv.org/abs/2611.19267v1) · Small Harnesses, Default Checks, Limited Coverage: Bounded Model Checking in Practice
- [2611.19569v1](https://arxiv.org/abs/2611.19569v1) · Learning from Mutants: Teaching Small Language Models to Synthesise Loop Invariants
- [2611.41292v1](https://arxiv.org/abs/2611.41292v1) · Eureka: Lean Proofs as a Public Research Service

</details>

<details>
<summary>Report 59 · 27 resolved citations</summary>

- [2108.09293v3](https://arxiv.org/abs/2108.09293v3) · Asleep at the Keyboard? Assessing the Security of GitHub Copilot's Code Contributions
- [2302.04012v2](https://arxiv.org/abs/2302.04012v2) · CodeLMSec Benchmark: Systematically Evaluating and Finding Security Vulnerabilities in Black-Box Code Language Models
- [2312.04724v1](https://arxiv.org/abs/2312.04724v1) · Purple Llama CyberSecEval: A Secure Coding Benchmark for Language Models
- [2401.16310v6](https://arxiv.org/abs/2401.16310v6) · An Insight into Security Code Review with LLMs: Capabilities, Obstacles, and Influential Factors
- [2402.09497v2](https://arxiv.org/abs/2402.09497v2) · Instruction Tuning for Secure Code Generation
- [2403.18624v2](https://arxiv.org/abs/2403.18624v2) · Vulnerability Detection with Code Language Models: How Far Are We?
- [2405.00218v3](https://arxiv.org/abs/2405.00218v3) · Constrained Decoding for Secure Code Generation
- [2406.10279v3](https://arxiv.org/abs/2406.10279v3) · We Have a Package for You! A Comprehensive Analysis of Package Hallucinations by Code Generating LLMs
- [2408.01605v2](https://arxiv.org/abs/2408.01605v2) · CYBERSECEVAL 3: Advancing the Evaluation of Cybersecurity Risks and Capabilities in Large Language Models
- [2410.11096v2](https://arxiv.org/abs/2410.11096v2) · SeCodePLT: A Unified Platform for Evaluating the Security of Code GenAI
- [2501.08200v1](https://arxiv.org/abs/2501.08200v1) · CWEval: Outcome-driven Evaluation on Functionality and Security of LLM Code Generation
- [2501.19012v1](https://arxiv.org/abs/2501.19012v1) · Importing Phantoms: Measuring LLM Package Hallucination Vulnerabilities
- [2502.11844v3](https://arxiv.org/abs/2502.11844v3) · BaxBench: Can LLMs Generate Correct and Secure Backends?
- [2503.09433v2](https://arxiv.org/abs/2503.09433v2) · CASTLE: Benchmarking Dataset for Static Code Analyzers and LLMs towards CWE Detection
- [2509.22202v4](https://arxiv.org/abs/2509.22202v4) · Library Hallucinations in LLM-Generated Code: A Risk Analysis Grounded in Developer Queries
- [2510.14113v2](https://arxiv.org/abs/2510.14113v2) · Toward Cybersecurity-Expert Small Language Models
- [2510.18204v2](https://arxiv.org/abs/2510.18204v2) · RESCUE: Retrieval Augmented Secure Code Generation
- [2510.26457v1](https://arxiv.org/abs/2510.26457v1) · SecureReviewer: Enhancing Large Language Models for Secure Code Review through Secure-aware Fine-tuning
- [2601.01042v1](https://arxiv.org/abs/2601.01042v1) · SeRe: A Security-Related Code Review Dataset Aligned with Real-World Review Activities
- [2603.18740v5](https://arxiv.org/abs/2603.18740v5) · When AI Agrees Too Much: Manipulating Automated Code Review via Bias Injection
- [2605.17062v4](https://arxiv.org/abs/2605.17062v4) · The Range Shrinks, the Threat Remains: Re-evaluating LLM Package Hallucinations on the 2026 Frontier-Model Cohort
- [2606.13757v2](https://arxiv.org/abs/2606.13757v2) · SEVRA-BENCH: Social Engineering of Vulnerabilities in Review Agents
- [2606.13918v1](https://arxiv.org/abs/2606.13918v1) · Bayesian-Calibrated Detection of Hallucinated Package Imports in AI-Assisted Code
- [2608.25730v1](https://arxiv.org/abs/2608.25730v1) · From Verdict to Diagnosis: Attributable Security Review of Pull Requests
- [2610.05399v1](https://arxiv.org/abs/2610.05399v1) · Adaptive Code Revision Attacks on AI Pull Request Reviewers
- [2610.33509v2](https://arxiv.org/abs/2610.33509v2) · Can Agentic Code Review Catch Vulnerabilities Before They Are Merged?
- [2611.31606v1](https://arxiv.org/abs/2611.31606v1) · Evaluating LLM Security Review Agents with Operationally Sourced Ground Truth

</details>

<details>
<summary>Report 60 · 30 resolved citations</summary>

- [2306.09896v5](https://arxiv.org/abs/2306.09896v5) · Is Self-Repair a Silver Bullet for Code Generation?
- [2306.14898v3](https://arxiv.org/abs/2306.14898v3) · InterCode: Standardizing and Benchmarking Interactive Coding with Execution Feedback
- [2308.05177v1](https://arxiv.org/abs/2308.05177v1) · Fixing Rust Compilation Errors using LLMs
- [2310.01798v2](https://arxiv.org/abs/2310.01798v2) · Large Language Models Cannot Self-Correct Reasoning Yet
- [2401.04621v3](https://arxiv.org/abs/2401.04621v3) · DebugBench: Evaluating Debugging Capability of Large Language Models
- [2403.07974v2](https://arxiv.org/abs/2403.07974v2) · LiveCodeBench: Holistic and Contamination Free Evaluation of Large Language Models for Code
- [2405.18649v2](https://arxiv.org/abs/2405.18649v2) · LeDex: Training LLMs to Better Self-Debug and Explain Code
- [2406.01297v3](https://arxiv.org/abs/2406.01297v3) · When Can LLMs Actually Correct Their Own Mistakes? A Critical Survey of Self-Correction of LLMs
- [2408.03314v1](https://arxiv.org/abs/2408.03314v1) · Scaling LLM Test-Time Compute Optimally can be More Effective than Scaling Model Parameters
- [2409.12917v2](https://arxiv.org/abs/2409.12917v2) · Training Language Models to Self-Correct via Reinforcement Learning
- [2410.02089v2](https://arxiv.org/abs/2410.02089v2) · RLEF: Grounding Code LLMs in Execution Feedback with Reinforcement Learning
- [2410.08105v3](https://arxiv.org/abs/2410.08105v3) · What Makes Large Language Models Reason in (Multi-Turn) Code Generation?
- [2411.17501v3](https://arxiv.org/abs/2411.17501v3) · The Limits of Inference Scaling Through Resampling
- [2503.21557v1](https://arxiv.org/abs/2503.21557v1) · debug-gym: A Text-Based Environment for Interactive Debugging
- [2504.15254v3](https://arxiv.org/abs/2504.15254v3) · CRUST-Bench: A Comprehensive Benchmark for C-to-safe-Rust Transpilation
- [2504.21230v3](https://arxiv.org/abs/2504.21230v3) · Kimina Lean Server: A High-Performance Lean Server for Large-Scale Verification
- [2505.05758v5](https://arxiv.org/abs/2505.05758v5) · APOLLO: Automated LLM and Lean Collaboration for Advanced Formal Reasoning
- [2505.23060v3](https://arxiv.org/abs/2505.23060v3) · Self-Correcting Code Generation Using Small Language Models
- [2506.10406v1](https://arxiv.org/abs/2506.10406v1) · PAG: Multi-Turn Reinforced LLM Self-Correction with Policy as Generative Verifier
- [2507.08649v1](https://arxiv.org/abs/2507.08649v1) · Leanabell-Prover-V2: Verifier-integrated Reasoning for Formal Theorem Proving via Reinforcement Learning
- [2507.14295v2](https://arxiv.org/abs/2507.14295v2) · A Simple "Try Again" Can Elicit Multi-Turn LLM Reasoning
- [2508.03613v1](https://arxiv.org/abs/2508.03613v1) · Goedel-Prover-V2: Scaling Formal Theorem Proving with Scaffolded Data Synthesis and Self-Correction
- [2509.04078v2](https://arxiv.org/abs/2509.04078v2) · RepoDebug: Repository-Level Multi-Task and Multi-Language Debugging Evaluation of Large Language Models
- [2510.21339v2](https://arxiv.org/abs/2510.21339v2) · Multi-turn Training with Basic Human Feedback Helps Little on LLM Reasoning
- [2511.03108v1](https://arxiv.org/abs/2511.03108v1) · miniF2F-Lean Revisited: Reviewing Limitations and Charting a Path Forward
- [2602.02990v2](https://arxiv.org/abs/2602.02990v2) · Learning to Repair Lean Proofs from Compiler Feedback
- [2602.21681v1](https://arxiv.org/abs/2602.21681v1) · AkiraRust: Re-thinking LLM-aided Rust Repair Using a Feedback-guided Thinking Switch
- [2604.17338v5](https://arxiv.org/abs/2604.17338v5) · Precise Debugging Benchmark: Is Your Model Debugging or Regenerating?
- [2604.18587v2](https://arxiv.org/abs/2604.18587v2) · Compile to Compress: Boosting Formal Theorem Provers by Compiler Outputs
- [2610.26942v1](https://arxiv.org/abs/2610.26942v1) · Fix, Not Just Resample: Bounded Compiler-Guided Repair in Lean 4

</details>

<details>
<summary>Report 61 · 26 resolved citations</summary>

- [2305.16264v5](https://arxiv.org/abs/2305.16264v5) · Scaling Data-Constrained Language Models
- [2401.03065v1](https://arxiv.org/abs/2401.03065v1) · CRUXEval: A Benchmark for Code Reasoning, Understanding and Execution
- [2402.19173v1](https://arxiv.org/abs/2402.19173v1) · StarCoder 2 and The Stack v2: The Next Generation
- [2403.04811v1](https://arxiv.org/abs/2403.04811v1) · Quantifying Contamination in Evaluating Code Generation Capabilities of Language Models
- [2403.07974v2](https://arxiv.org/abs/2403.07974v2) · LiveCodeBench: Holistic and Contamination Free Evaluation of Large Language Models for Code
- [2403.08763v4](https://arxiv.org/abs/2403.08763v4) · Simple and Scalable Strategies to Continually Pre-train Large Language Models
- [2406.03847v3](https://arxiv.org/abs/2406.03847v3) · Lean Workbook: A large-scale Lean problem set formalized from natural language math problems
- [2406.07222v3](https://arxiv.org/abs/2406.07222v3) · Reliable Evaluation and Benchmarks for Statement Autoformalization
- [2408.08152v1](https://arxiv.org/abs/2408.08152v1) · DeepSeek-Prover-V1.5: Harnessing Proof Assistant Feedback for Reinforcement Learning and Monte-Carlo Tree Search
- [2409.12122v1](https://arxiv.org/abs/2409.12122v1) · Qwen2.5-Math Technical Report: Toward Mathematical Expert Model via Self-Improvement
- [2409.12186v3](https://arxiv.org/abs/2409.12186v3) · Qwen2.5-Coder Technical Report
- [2411.04905v3](https://arxiv.org/abs/2411.04905v3) · OpenCoder: The Open Cookbook for Top-Tier Code Large Language Models
- [2501.04519v1](https://arxiv.org/abs/2501.04519v1) · rStar-Math: Small LLMs Can Master Math Reasoning with Self-Evolved Deep Thinking
- [2502.00212v4](https://arxiv.org/abs/2502.00212v4) · STP: Self-play LLM Theorem Provers with Iterative Conjecturing and Proving
- [2502.02737v1](https://arxiv.org/abs/2502.02737v1) · SmolLM2: When Smol Goes Big -- Data-Centric Training of a Small Language Model
- [2502.07640v3](https://arxiv.org/abs/2502.07640v3) · Goedel-Prover: A Frontier Model for Open-Source Automated Theorem Proving
- [2503.04548v1](https://arxiv.org/abs/2503.04548v1) · An Empirical Study on Eliciting and Improving R1-like Reasoning Models
- [2503.24290v2](https://arxiv.org/abs/2503.24290v2) · Open-Reasoner-Zero: An Open Source Approach to Scaling Up Reinforcement Learning on the Base Model
- [2504.11354v1](https://arxiv.org/abs/2504.11354v1) · Kimina-Prover Preview: Towards Large Formal Reasoning Models with Reinforcement Learning
- [2504.21801v2](https://arxiv.org/abs/2504.21801v2) · DeepSeek-Prover-V2: Advancing Formal Mathematical Reasoning via Reinforcement Learning for Subgoal Decomposition
- [2505.02735v1](https://arxiv.org/abs/2505.02735v1) · FormalMATH: Benchmarking Formal Mathematical Reasoning of Large Language Models
- [2508.03613v1](https://arxiv.org/abs/2508.03613v1) · Goedel-Prover-V2: Scaling Formal Theorem Proving with Scaffolded Data Synthesis and Self-Correction
- [2511.03108v1](https://arxiv.org/abs/2511.03108v1) · miniF2F-Lean Revisited: Reviewing Limitations and Charting a Path Forward
- [2606.12594v1](https://arxiv.org/abs/2606.12594v1) · Pythagoras-Prover: Advancing Efficient Formal Proving via Augmented Lean Formalisation
- [2606.29493v1](https://arxiv.org/abs/2606.29493v1) · Faults in Our Formal Benchmarking: Dataset Defects and Evaluation Failures in Lean Theorem Proving
- [2611.16433v1](https://arxiv.org/abs/2611.16433v1) · daVinci-Prover: Agent-Native Mid-Training for Formal Theorem Proving

</details>

<details>
<summary>Report 62 · 1 resolved citations</summary>

- [2406.19314v2](https://arxiv.org/abs/2406.19314v2) · LiveBench: A Challenging, Contamination-Limited LLM Benchmark

</details>
