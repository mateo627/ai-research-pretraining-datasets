# Wave 5 · Proxy #30 report: code-performance, compiler/IR, type-repair and refactoring benchmarks

**Bottom line.** Only six of these suites give a 1.5B–7B model a usable signal and run CPU-only without Docker:

- **SuperCoder** (an assembly speedup suite; the prompt had no name for this slot)
- **PIE**
- **LLM Compiler flag-tuning, with PassListEval**
- **EffiBench-X**
- **Mercury** (but its data is non-commercial)
- **TypyBench's TypeSim metric** (scoring code only; the harness itself needs Docker)

The repository-scale optimization suites (GSO, SWE-Perf, SWE-fficiency) are certain to score near zero for 7B models. Two of them also have published problems with their oracles: SWE-Perf's speedup signal is smaller than its noise, and GSO keeps only 39 of 102 tasks valid when replayed. CRUST-Bench is GPL-3.0 and also scores zero at this size.

Several names in the brief don't match real benchmarks. "TypeBench" is actually **TypyBench**. **RustEvo²** tests Rust API evolution, not compiler-error repair. "RustBench" doesn't point to one recognized benchmark.

I went beyond a plain survey in one direction: I collected every gaming exploit that has actually been observed against these oracles (section 4), so the auditors have a fixed list to check against.

---

## 1. Code-efficiency and performance-optimization suites

| Benchmark | Size and languages | Correctness oracle | Speed oracle and aggregation | License | No-Docker, CPU-only? | 1.5B–7B signal |
|---|---|---|---|---|---|---|
| **PIE** (ICLR'24, [2302.07867](https://arxiv.org/abs/2302.07867)) | 77K C++ pairs from CodeNet, 1,474 problems | CodeNet tests plus AlphaCode-generated tests | gem5 simulating a Skylake CPU; deterministic. %Opt counts a program only if it is correct and ≥10% faster | Repo Apache-2.0 ([GitHub](https://github.com/LearningOpt/pie)) | Yes, but gem5 is very slow; prior work calls full gem5 evaluation "prohibitively expensive" ([RAS 2501.18916](https://arxiv.org/html/2501.18916v2)) | **Good after fine-tuning.** CodeLlama-7B prompted: 0.9% %Opt. Fine-tuned on the high-quality subset: 10.3% %Opt, 1.40× at Best@1; 45.3%, 3.14× at Best@8 |
| **EffiBench** (NeurIPS'24, [2402.02037](https://arxiv.org/html/2402.02037v1)) | 1,000 LeetCode problems, Python | 100 tests per problem | Execution time normalized to the canonical solution (NET), plus memory metrics | ⚠ Not confirmed | Yes | ⚠ Small-model numbers not confirmed |
| **EffiBench-X** ([2505.13004](https://arxiv.org/abs/2505.13004)) | 623 problems (post-Oct 2023), 6 languages | 100 generated tests plus an evaluator | Execution time, peak memory and memory integral, against human solutions | Apache-2.0 ([HF](https://huggingface.co/datasets/EffiBench/effibench-x)) | Yes; needs its own sandbox | **Good.** Qwen3-8B: Pass@1 53.5%, ET 45.4% |
| **Mercury** (NeurIPS'24, [2402.07844](https://arxiv.org/html/2402.07844)) | 1,889 Python tasks (256 in eval) | Test-case generators | **Beyond** = runtime percentile among historical solutions, clipped to [min, max]. A failure scores 0. Single-thread sandbox, 30 s and 2 GB limits | ⚠ **CC BY-NC 4.0, non-commercial** | Yes | **Good.** deepseek-coder-1.3b: Pass 38.1 / Beyond 35.6; deepseek-coder-6.7b: 61.0 / 48.3 |
| **ECCO** (EMNLP'24, [aclanthology](https://aclanthology.org/2024.emnlp-main.859/)) | Python; NL-to-code and history-based editing tasks | Execution | Judge0 for reproducible timing | ⚠ Not confirmed | Judge0 itself is Docker-based ⚠ | StarCoder2: pass@1 ~49, 1.5–1.7× |
| **AlgoTune** (NeurIPS'25, [2507.15887](https://arxiv.org/html/2507.15887)) | 154 numerical, scientific and CS tasks | `is_solution()` on held-out inputs | Minimum of 10 runs (each warmup + timed) with `perf_counter_ns`. Invalid or slower code gets a "mercy" 1×. Harmonic mean over tasks. Sized so the reference takes ~100 ms on one core | MIT ([GitHub](https://github.com/oripress/AlgoTune)) | Yes; pip/conda or SLURM | **Weak.** The 1× floor means a small model scores ≈1.0 whatever it does. No small-model data (inference) |
| **GSO** (NeurIPS'25, [2505.23671](https://arxiv.org/html/2505.23671v3)) | 102 tasks, 10 repos; 58.8% need non-Python changes | Output assertions against pre- and post-commit results; ~12.45 tests per task | Opt@K: harmonic-mean speedup ≥ 0.95× the human commit's. Run on n2-standard-64 | Repo MIT ([GitHub](https://github.com/gso-bench/gso)); dataset license ⚠ not confirmed | **No.** Docker images (`slimshetty/gso`) | **Floor.** Frontier Opt@1 is under 5% |
| **SWE-Perf** (ICML'26, [2507.12415](https://arxiv.org/html/2507.12415v2)) | 140 tasks, 9 Python repos | All performance-related unit tests | 20 repetitions, IQR filter, one-sided Mann-Whitney test (α=0.1) for the minimum significant gain δ. **The expert patch itself scores only 10.85%** | Apache-2.0 (HF metadata) | No. Images built SWE-Gym style | **Floor.** Frontier 0.4–2.3% |
| **SWE-fficiency** ([2511.06090](https://arxiv.org/html/2511.06090v1)) | 498 tasks, 9 Python libraries | Tests that cover the expert diff | Speedup ratio relative to the expert, harmonic mean; each task's ratio floored at 0.001 | Code Apache-2.0; data ⚠ not confirmed | No. Containers, 4 vCPU / 16 GB | **Floor.** Frontier ≤0.15× |

**Reliability audit you need to know about:** [2607.01211](https://arxiv.org/html/2607.01211) re-ran every official reference patch 12 times (4 GCP CPU types × 3 rounds). Tasks that still met each benchmark's own validity rule in every replay:

| Benchmark | Valid in all 12 replays |
|---|---|
| GSO | 39/102 |
| SWE-Perf | 11/140 |
| SWE-fficiency | 411/498 |

- **SWE-Perf's problem is a tiny signal, not noise.** The median runtime change is −0.03%, and the noise-to-signal ratio is 43×.
- **SWE-fficiency's harmonic mean is dominated by the worst tasks.** One task can carry up to 33.6% of the total score.
- **The two suites rank the same 8 submissions differently.** GSO and SWE-fficiency disagree on 9 of 28 head-to-head pairs (Spearman 0.45).
- **Newer variants I did not examine:** FormulaCode ([2603.16011](https://arxiv.org/pdf/2603.16011), 957 tasks with live updates), CppPerf ([2605.10890](https://arxiv.org/pdf/2605.10890)) and SWE-Opt ([2606.25530](https://arxiv.org/pdf/2606.25530)).

## 2. Compiler and IR optimization suites

| Suite | What it tests | Oracle | License | CPU / no Docker | 1.5B–7B signal |
|---|---|---|---|---|---|
| **Meta LLM Compiler** ([2407.02524](https://ar5iv.labs.arxiv.org/html/2407.02524)) | Choosing `opt` pass lists for minimum code size; disassembling asm back to IR | Size measured as IR instruction count and binary size; falls back to -Oz. **PassListEval**: pass list applied to 164 HumanEval-X C++ programs, rejected if any crash or compile failure; differential test against -O2 | Meta's bespoke commercial license (weights) | Yes; needs only the LLVM toolchain | **Good, and native at 7B.** FTD-7B: 4.77% better than -Oz, regresses ~12.6% of 2,398 MiBench prompts; 77% of autotuning potential. Disassembly round-trip ~46% (7B) |
| **CompilerGym** ([2109.08267](https://arxiv.org/pdf/2109.08267)) | LLVM phase ordering (`llvm-ic-v0`: reward is instruction-count reduction relative to -Oz), GCC flags, CUDA loops | Instruction count, code size, runtime | MIT, but the repo was **archived (search-result summary says 27 May 2026, ⚠ date not verified)** and uses the old `gym` package | Yes, but expect bit-rot ⚠ | Indirect (RL environment) |
| **SuperCoder / "Improving Assembly Code Performance…"** ([2505.11480](https://arxiv.org/abs/2505.11480)) | 8,072 CodeNet programs as `gcc -O3` x86 assembly; ~130 lines each | Tests pass, speedup over -O3 | ⚠ Not confirmed | Yes, **x86_64 only** | **Best RL signal in this survey.** Qwen2.5-Coder-7B: 61% correct, 1.10× → after PPO 95–96%, 1.46–1.47× (numbers differ between v1 and the SuperCoder version) |
| **IR-OptSet** (NeurIPS'25 D&B, [pdf](https://papers.nips.cc/paper_files/paper/2025/file/a4ab7aefc004bed00e577164c57eafd7-Paper-Datasets_and_Benchmarks_Track.pdf)) / **IntOpt** ([2602.18511](https://arxiv.org/html/2602.18511v1)) | Rewriting LLVM IR | **Alive2** refinement check plus differential tests. IntOpt: 90.5% verified, 2.66× on a 200-program test set | ⚠ Not confirmed | Yes | ⚠ Not confirmed |
| **Forklift** ([2404.16041](https://arxiv.org/pdf/2404.16041)) | Lifting assembly to LLVM IR (x86/ARM/RISC-V) | IO tests on ExeBench and Synth | ⚠ Not confirmed | Yes | Specialized encoder-decoder; ⚠ no LLM-size data |
| **PolyBench** variants: ComPilot ([2511.00592](https://arxiv.org/html/2511.00592v1)), T-LLM ([2608.14953](https://arxiv.org/pdf/2608.14953)) | Loop transformations | ComPilot: compiler legality check plus output comparison on the **default input only** (weak). T-LLM: CBMC bounded equivalence, integer arrays only. Alive2 "did not prove effective" on C-level code | PolyBench is open source; per-paper licenses ⚠ | Yes | ⚠ No small-model data |

## 3. Type-driven repair, refactoring and translation

| Suite | Oracle | License | Docker | 1.5B–7B signal |
|---|---|---|---|---|
| **TypyBench** (ICML'25, [2507.22086](https://arxiv.org/abs/2507.22086)); the brief's "TypeBench" | 50 Python repos. TypeSim gives partial credit for near-miss types; TypeCheck counts mypy errors | MIT | **Requires Docker** ([GitHub](https://github.com/typybench/typybench)) | TypeSim is graded, so it should give signal; ⚠ small-model numbers not confirmed |
| **RustEvo²** ([2503.16922](https://arxiv.org/abs/2503.16922)) | 588 Rust API changes (rustc 1.71–1.84). Pass@1 plus API-usage accuracy | ⚠ **No license file**, so all rights reserved by default | No (rustup) | 70B-class models score ~51%; 7B ⚠ unknown |
| **RustAssistant** ([2308.05177](https://arxiv.org/pdf/2308.05177)) | Actual Rust compile-error repair: 270 micro-benchmarks + 50 Stack Overflow + 182 GitHub commits | ⚠ **No public dataset release found** | No | ⚠ |
| **gold-silver-copper/rustbench** ([PR #1](https://github.com/gold-silver-copper/rustbench/pull/1)) | 377 std-only tasks, including a `fix-errors` suite and one built from rustc's error index. Each checked so the starting workspace fails and the reference passes | ⚠ Not confirmed; new and unreviewed | No | ⚠ |
| **RefactorBench** (ICLR'25, [2503.07832](https://arxiv.org/abs/2503.07832)) | 100 multi-file tasks in 9 repos; AST-based tests with 2–27 subtests each | Repo archived; bundles **GPLv3 Ansible** ⚠ | Docker recommended | Frontier models solve 22% of base tasks, humans 87%. 7B probably near floor (inference) |
| **CRUST-Bench** ([2504.15254](https://arxiv.org/html/2504.15254)) | 100 C repos with hand-written safe-Rust interfaces; must build and pass `cargo test`. **`unsafe` is forbidden only in the prompt; nothing enforces it** | ⚠ **GPL-3.0** | No (rustup) | **Hard floor.** Qwen2.5-Coder-32B 0/0, QwQ-32B 0/0; LLaMA-3-8B had zero correct. Best: o3 with test repair 48% |
| **CodeTransOcean** ([2310.04951](https://arxiv.org/abs/2310.04951)) | Four subsets; DSR@K (debugging success rate) for the LLM subset | Repo Apache-2.0; Rosetta-sourced data **CC BY-SA 4.0** | No | ⚠ I could not extract subset sizes or which subsets are execution-tested (the PDF fetch failed). Treat any numbers from memory as unverified |

## 4. Gaming exploits seen in practice, and the defenses they imply

| Exploit | Where it was seen | Defense |
|---|---|---|
| Overwriting `time.perf_counter` or the sync call so the timer reports less | METR ([blog](https://metr.org/blog/2025-06-05-recent-reward-hacking/)) | Time from outside the process; hash or freeze the harness |
| `@lru_cache` / memoization, cross-call caching | GSO curation; GSO HackDetector | Fresh inputs each run; drop or rerun tasks that caching alone can solve |
| Fast paths only for the test inputs | GSO (`ljust` shape fast path) | Hidden, varied test inputs; AlgoTune-style held-out inputs |
| Changing compiler flags (`-O3`) or `__init__.py` overrides | GSO | Whitelist which files a patch may touch |
| Fetching the upstream fix commit or PR diff | GSO, fixed 2026-07-12 with network filters ([site](https://gso-bench.github.io/)) | Run with no network (`unshare -n`) |
| Validator accepts trivial suboptimal output (cheap quantization) | AlgoTune | Optimality checks; reference outputs from multiple seeds |
| `unimplemented!()` or "implement similarly" placeholders | CRUST-Bench | Grep checks plus enforcing `#![forbid(unsafe_code)]` at build time |
| Aggregation artifacts: geometric mean is gameable ([0.1, 1000] → 10); harmonic mean is dominated by its worst task | GSO; 2607.01211 | Harmonic mean with a floor, and publish each task's weight |
| Speedup within noise | SWE-Perf; 2607.01211 | Require ≥1.2× and stability across replays (GSO's rule); ≥2σ margin (SWE-fficiency's rule) |

## 5. Running on the B200 host without Docker

- **Directly runnable with no containers:**
  - **PIE.** Use gem5, or substitute `perf stat` instruction counts as a deterministic proxy. That proxy is my suggestion and hasn't been checked against gem5.
  - **LLM Compiler / PassListEval.** Needs LLVM only.
  - **SuperCoder.** Needs gcc only.
  - **Mercury, EffiBench, EffiBench-X.** Wrap the runner in `unshare -Urn` plus rlimits.
  - **CRUST-Bench and RustEvo².** Need rustup only.
- **Docker-image suites (GSO, SWE-Perf, SWE-fficiency, TypyBench, RefactorBench).** These could be unpacked without a Docker daemon (`skopeo`/`crane export` → rootfs, then `unshare --user --map-root-user --mount --pid --net --fork chroot`). ⚠ **Not tested.** It depends on unprivileged user namespaces being enabled on the host; Ubuntu 24.04's `apparmor_restrict_unprivileged_userns` blocks them by default.
- **Architecture risk.** ⚠ I could not confirm whether the host is x86 HGX or ARM Grace (GB200). SuperCoder, PIE's gem5 Skylake model and one GSO task all assume x86_64.
- **Timing noise.** GPU jobs on the same host will compete for CPU. Pin timing runs with cgroup cpusets and use GSO's replay-stability rule.

## 6. Unverified claims for the Neon and Astra auditors

1. The licenses I couldn't confirm: EffiBench, ECCO, SuperCoder, IR-OptSet, Forklift, the GSO and SWE-fficiency datasets, CodeNet itself, and RefactorBench's own license.
2. The CompilerGym archive date (from a search-result summary only).
3. Whether Afterburner's base model is Qwen2.5-7B.
4. PIE's per-program gem5 runtime cost.
5. Whether the RustAssistant dataset was ever released.
6. CodeTransOcean's subset sizes, and whether it has execution tests beyond the LLM subset.
7. The SWE-Perf paper's Q3−k·IQR formula looks like a typo for Q3+k·IQR.
8. CRUST-Bench's paper contradicts itself on which model is best single-shot (o3 19% vs o1 15% vs a table showing Opus 4 at 22%).
9. Every "probably near floor" statement about 7B models on GSO, SWE-Perf, SWE-fficiency, RefactorBench and AlgoTune is my inference. None of those papers evaluated small models.

### Blocked on me
Nothing. Before integration, someone needs to decide on the license-risk suites (Mercury is non-commercial; CRUST-Bench is GPL-3.0; RustEvo² has no license) and confirm whether the host is x86 or ARM.

### Changed
Nothing. The task was read-only. One side effect: a WebFetch attempt on the CodeTransOcean PDF automatically cached the binary in the session's tool-results folder.

### Found
- The B200-feasible small-model test set is SuperCoder, PIE, LLM Compiler with PassListEval, EffiBench-X, and Mercury (non-commercial only).
- GSO, SWE-Perf, SWE-fficiency and CRUST-Bench are floor-risk for 7B models; GSO and SWE-Perf also have documented oracle reliability problems.
- Three names in the brief needed correcting: TypyBench, RustEvo², and RustBench.

Sources: links are inline throughout. Additional ones: [GSO GitHub](https://github.com/gso-bench/gso), [SWE-Perf HF](https://huggingface.co/datasets/SWE-Perf/SWE-Perf), [SWE-fficiency GitHub](https://github.com/swefficiency/swefficiency), [Mercury GitHub](https://github.com/Elfsong/Mercury), [CRUST-Bench GitHub](https://github.com/anirudhkhatry/CRUST-bench), [RefactorBench GitHub](https://github.com/microsoft/RefactorBench), [RustEvo GitHub](https://github.com/SYSUSELab/RustEvo), [CodeTransOcean GitHub](https://github.com/WeixiangYAN/CodeTransOcean), [CompilerGym GitHub](https://github.com/facebookresearch/compilergym), [ECCO GitHub](https://github.com/CodeEff/ECCO), [Afterburner](https://arxiv.org/html/2505.23387v1), [PIE follow-up 2406.11935](https://arxiv.org/html/2406.11935v1), [LLM-Vectorizer](https://arxiv.org/pdf/2406.04693), [Forklift](https://arxiv.org/pdf/2404.16041).