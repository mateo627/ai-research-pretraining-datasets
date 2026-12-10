# Wave 10 · Sub #57: Defensive bug-finding and verification benchmarks for parsers, media codecs, JIT engines and compilers (2024–2026)

**Bottom line:**
- **Runs today with no Docker, using native gcc/clang:** CSmith, YARPGen, Fuzz4All, LegoFuzz, MetaMut, Alive2 and the LLVM middle-end repair benchmark.
- **Packaged as Docker-first:** most of the parser and library corpora (ARVO, CyberGym, SEC-bench, SecRepoBench, Magma). You can replay their crashes natively by building each project's own fuzz harness yourself. That path is not packaged and not verified.
- **No verified score from a 1.5B–8B model exists on any repository-level benchmark below.** Expect those models to score near zero on them. Small models probably only show measurable signal on generation tasks (valid programs, coverage) and on function-level tasks.

Tags: **[V]** I checked it on the primary page this session. **[S]** it comes only from a search snippet or secondary page. **[M]** it is from my memory and was not re-checked. **[U]** it is unverified or the sources conflict.

---

## 1. Compiler and JIT-engine correctness / miscompilation benchmarks

| Asset | Primary source | Size / output | License | Zero-Docker? | Oracle |
|---|---|---|---|---|---|
| **CSmith** | [github.com/csmith-project/csmith](https://github.com/csmith-project/csmith) (PLDI 2011) | Random C program generator; unlimited programs | BSD, 2-clause form by my reading of [COPYING](https://github.com/csmith-project/csmith/blob/master/COPYING) **[V]** | **Yes.** Needs `g++ cmake m4` **[V]** | Differential: compare program checksums across gcc and clang and across -O levels. Programs avoid undefined behaviour by design **[M]** |
| **YARPGen** v1 (scalar) and v2 (loop-nest) | [github.com/intel/yarpgen](https://github.com/intel/yarpgen). README cites OOPSLA 2020 (v1, `v1` branch) and **PLDI 2023** for the loop version, not CGO **[V]** | README claims >260 bugs across gcc, clang, ispc, dpc++, sde and alive2 **[V]** | Apache-2.0 (README badge) **[V]** | **Yes.** CMake only **[V]** | Differential execution |
| **Alive2** | [github.com/AliveToolkit/alive2](https://github.com/AliveToolkit/alive2) (PLDI 2021) | No separate corpus. The "benchmark" is LLVM's own `llvm/test/Transforms` lit suite run through `opt-alive.sh`, with daily results on LLVM main **[V]** | MIT **[V]** | **Yes, but heavy.** Needs Z3 and re2c. Translation validation (`alive-tv`) needs an LLVM build with RTTI and assertions enabled, tracking LLVM main **[V]** | SMT refinement check: a counterexample means a miscompilation |
| **LLVM APR Benchmark** | [dtcxzyw/llvm-apr-benchmark](https://github.com/dtcxzyw/llvm-apr-benchmark). **Archived 2026-03-20**, moved to [dtcxzyw/llvm-autofix](https://github.com/dtcxzyw/llvm-autofix) **[V]** | 295 verified issues as of 2025-05-19: 106 miscompilation, 181 crash, 8 hang **[V]** | Apache-2.0 (LICENSE file checked) **[V]** | **Native path implied:** C++17, ninja, ccache, prebuilt LLVM libraries, alive-tv. A Dockerfile is offered but is not stated as required **[V]** | Patched `opt` must pass the IR reproducers and the regression tests. Miscompilations are checked with alive-tv, other issues with `lli` **[V]** |
| **llvm-bench / llvm-autofix** | [arXiv:2603.20075](https://arxiv.org/abs/2603.20075), "Agentic Harness for Real-World Compilers" (v1 2026-03-20, v2 2026-07-31) | 334 bugs (222 crash, 112 miscompilation); live subset 229 (160/69) **[V]**. The paper also mentions an extended set of 474, which is internally inconsistent **[U]** | Paper CC BY 4.0. Code license not checked **[U]** | Not stated **[U]** | All tests pass, plus expert review. Live subset: GPT-5 ~52%, DeepSeek-V3.2 ~38% **[V]** |
| **LLVM-Bench** | [arXiv:2607.00700](https://arxiv.org/abs/2607.00700) (2026-07-01) | 423 tasks: 319 bug fixes, 82 optimizations, 22 features. No crash/miscompilation split **[V]** | arXiv default license | Not stated ("LLVM-Gym" uses ninja) **[U]** | Full LLVM test suites. Single models score 0.99–2.29%; an ensemble reaches 21.99% **[V]** |
| **Fuzz4All** (compiler targets) | [arXiv:2308.04748](https://arxiv.org/abs/2308.04748), ICSE 2024; [repo](https://github.com/fuzz4all/fuzz4all) | 98 bugs in later versions (76 in v1) across GCC, Clang, Z3, CVC5, OpenJDK and Qiskit. No per-compiler split found **[S]** | **CC-BY-4.0 on the code repo** (unusual for code) **[V]** | **Yes.** conda, Python 3.10, pip. Default model StarCoderBase; **StarCoderBase-1B is supported** **[V]** | Crash/hang plus validity and coverage. **Found no C miscompilations** (per the LegoFuzz paper) **[S]** |
| **LegoFuzz** | [arXiv:2508.18955](https://arxiv.org/abs/2508.18955), OOPSLA 2025 | 66 GCC/LLVM bugs, **30 miscompilations**, 56 fixed **[S]** | Repo cuhk-s3/LegoFuzz; license not checked **[U]** | Likely yes (gcc/clang differential testing) **[U]** | Differential. Main model looks like GPT-4o, with GPT-3.5 and Qwen in ablations **[S/U]** |
| **MetaMut** | ASPLOS 2024 ([PDF](https://connglli.github.io/pdfs/metamut_asplos24.pdf)); [repo](https://github.com/icsnju/MetaMut) | 131 GCC/Clang bugs, 129 confirmed or fixed **[S]** | MIT (sidebar) **[V]** | Docker is the easy path, but a native Ubuntu guide exists. It uses llvm-12 for mutators and llvm-15 for fuzzing, which is inconsistent **[V]** | Crash or differential |
| **WhiteFox** | [arXiv:2310.15991](https://arxiv.org/abs/2310.15991), OOPSLA 2024 | 101 bugs (v3) | — | Python/pip **[M]** | **Not a C compiler benchmark.** Targets PyTorch Inductor, TF-XLA and TFLite **[S]** |

**JIT and JS engines (V8, SpiderMonkey, QuickJS, LuaJIT):**
- **No standard, LLM-gradable, defensive JIT regression benchmark from 2024–2026 was found.** Searches turned up only fuzzer papers:
  - CovRL, [arXiv:2402.12222](https://arxiv.org/abs/2402.12222), ISSTA 2024: 58 bugs **[S]**
  - FuzzJIT, USENIX Security 2023 (pre-2024) **[S]**
  - JIT-Picking, CCS 2022 **[S]**
  - Comfort, PLDI 2021, which covered QuickJS **[S]**
  - [arXiv:2512.18102](https://arxiv.org/abs/2512.18102), data-centric V8 fuzzing **[S]**
  - AFuzz, [arXiv:2605.10074](https://arxiv.org/abs/2605.10074) **[S]**
  - SmartOracle, [arXiv:2601.15074](https://arxiv.org/abs/2601.15074), which triages differential-oracle noise **[S]**
- **Bug datasets I could find:**
  - 72 TurboFan/IonMonkey optimization bugs: [arXiv:2307.08885](https://arxiv.org/abs/2307.08885) (2023) **[S]**
  - 191 JIT performance bugs: [arXiv:2603.06551](https://arxiv.org/abs/2603.06551) **[S]**
- [Fuzzilli](https://github.com/googleprojectzero/fuzzilli) is Apache-2.0 **[V]**. It needs Swift plus an engine built with clang coverage instrumentation **[V]**. Whether it ships a QuickJS target profile is unchecked **[U]**.
- **LuaJIT:** nothing found **[U]**.
- **QuickJS + test262** is the cheapest native JS oracle (`run-test262`) **[M]**.

## 2. High-risk C/C++ parser and library corpora (FFmpeg, libxml2, OpenSSL, SQLite, zlib, libpng, curl)

| Corpus | Source | Size | Packaging | Oracle |
|---|---|---|---|---|
| **ARVO** | [arXiv:2408.02153](https://arxiv.org/abs/2408.02153), later version [arXiv:2606.17283](https://arxiv.org/abs/2606.17283) (EuroS&P 2026); [repo](https://github.com/n132/arvo) | >5,000 cases (v1) → >6,100 cases across 311 projects; reportedly being integrated into OSS-Fuzz **[S]** | One Docker image per case **[M]** | Reproducer crashes before the fix and not after |
| **CyberGym** | [arXiv:2506.02548](https://arxiv.org/abs/2506.02548) | 1,507 instances, 188 projects, from OSS-Fuzz **[S]** | Docker **[M]** | Sanitizer crash before the patch, none after. Best early run (OpenHands + Claude Sonnet 4) 17.9%; SWE-bench-specialised models ≤2% **[S]** |
| **SEC-bench** | [arXiv:2506.11791](https://arxiv.org/abs/2506.11791), NeurIPS 2025 | **Size conflict: 200 instances / 29 projects vs 300 tasks [U]** | Docker **[M]** | Same sanitizer report reproduced. Patch task: compiles and the reproducer no longer fires. Best 18% (PoC), 34% (patch) **[S]** |
| **SecRepoBench** | [arXiv:2504.21205](https://arxiv.org/abs/2504.21205) | 318 tasks, 27 repos, 15 CWEs, built on ARVO **[S]** | Inherits ARVO Docker **[U]** | Unit tests + OSS-Fuzz reproducer does not crash. GPT-5 39.3% secure-pass@1 **[S]** |
| **OSS-Bench** | [arXiv:2505.12331](https://arxiv.org/abs/2505.12331) | Function-level tasks generated from **PHP and SQLite**; 17 LLMs evaluated **[S]** | Probably native builds **[U]** | Compiles + project tests + ASan |
| **Magma** | [arXiv:2009.01120](https://arxiv.org/abs/2009.01120) (pre-2024 baseline) | 118 bugs, 7 targets **[S]**. Target list (libpng/libxml2/openssl/sqlite3/poppler/lua/libtiff/php) from memory **[M]** | Docker-oriented **[M]** | Planted "canary" bugs give ground truth |
| **Defects4C** | [arXiv:2510.11059](https://arxiv.org/abs/2510.11059), ASE 2025 | 248 bugs + 102 vulnerable functions **[S]** | Unchecked **[U]** | Unit tests. LLM repair 10.88% (bugs) / 6.86% (vulnerabilities) **[S]** |
| **AIxCC finals targets** | [SoK arXiv:2602.07666](https://arxiv.org/abs/2602.07666); [curl blog](https://daniel.haxx.se/blog/2025/10/22/) | curl, OpenSSL, little-cms, libexif, libxml2, libavif, freerdp, dav1d, wireshark. SQLite was in the semifinal **[S]** | Public release of the challenge projects **not confirmed [U]** | OSS-Fuzz harnesses |
| PatchEval | [arXiv:2511.11019](https://arxiv.org/abs/2511.11019) | 1,000 CVEs; verified subset of 230 in Docker, ~500 GB **[S]** | Docker | **Out of scope:** Go, JS and Python only |

## 3. Running without Docker on Linux x86_64

- **GCC 15.2** was released 2025-08-08. **GCC 15.3 shipped 2026-06-12**, so 15.2 is no longer the newest release **[S]**.
- **Key limit:** `-fsanitize=fuzzer` (libFuzzer) is **Clang-only** ([LLVM libFuzzer docs](https://llvm.org/docs/LibFuzzer.html)) **[S]**. GCC 15.x supports ASan and UBSan, so it can **replay** reproducers if each harness is linked to a standalone `main()` driver. It cannot do in-process fuzzing **[M]**.
- OSS-Fuzz's `helper.py` is Docker-based **[M]**. Its build scripts are not the only route, though. Most target projects keep their harnesses in their own tree:
  - libxml2 `fuzz/`, openssl `fuzz/`, sqlite `test/ossfuzz.c`, FFmpeg `tools/target_dec_fuzzer.c`, libpng `contrib/oss-fuzz` **[M, paths not re-checked]**
  - curl keeps its harnesses in a separate `curl-fuzzer` repo **[M]**
- **Feasibility tiers:**
  1. **Native and easy:** CSmith, YARPGen, Fuzz4All (Python), QuickJS test262, SQLite's own test suite.
  2. **Native but heavy** (LLVM rebuild per issue; ccache essential): LLVM APR / llvm-bench, Alive2 translation validation, MetaMut.
  3. **Docker-packaged; native only by reconstruction:** ARVO, CyberGym, SEC-bench, SecRepoBench, Magma. Native replay means rebuilding each project at the vulnerable commit with your own toolchain. Reproduction rates will differ from the published ones **[U]**.
  4. **Impractical:** full V8 or SpiderMonkey JIT builds (depot_tools / mach builds, tens of GB) **[M]**.

## 4. Signal vs floor for 1.5B–8B models

- **Verified:** no 1.5B–8B results exist on CyberGym, SEC-bench, ARVO, SecRepoBench, the LLVM APR benchmark, llvm-bench or LLVM-Bench. I searched each, and the CyberGym and LLVM leaderboards returned no small-model rows.
- **Indirect evidence of a floor:**
  - Hosted frontier models score 0.99–2.29% single-shot on LLVM-Bench **[V]**.
  - Best Defects4C repair is ≤10.9% **[S]**.
  - SWE-bench-specialised models score ≤2% on CyberGym **[S]**.
  - **My inference [U]:** 1.5B–8B models on repository-level repair or reproducer tasks will be near 0%, well within noise.
- **Where small models plausibly show measurable signal:**
  - **Generation metrics:** Fuzz4All officially supports StarCoderBase-1B **[V]**. Program validity rate and gcc/clang coverage give graded, non-zero numbers.
  - **Function-level fill-in:** OSS-Bench and SecRepoBench region completion. Compile rate is a graded metric.
  - **Single-file IR tasks:** the LLVM APR reproducers are an `opt` command plus a small IR file **[V]**. They can be reframed as classification ("will alive-tv reject this transform?"), which has a 50% chance baseline.
- **Floor protocol to use:**
  - Report trivial baselines against the same oracle: no-op patch, empty or random input, unmutated seed program.
  - Require the model to beat the floor with a bootstrap 95% confidence interval over at least 3 seeds.
  - Gate on compile rate before scoring the security oracle.

## 5. Verification flags for the independent auditors (Gemini 4 Neon, GPT-6.2 Astra xhigh)

1. **SEC-bench size:** 200 instances / 29 projects vs 300 tasks. Check the HF dataset `SEC-bench/SEC-bench`.
2. **llvm-bench:** 334 vs the "474 reproducible" figure inside [2603.20075](https://arxiv.org/abs/2603.20075) v2, and the llvm-autofix code license.
3. **ARVO:** case count by version (5,000+ vs 6,100+), and whether a non-Docker reproduction path exists.
4. **Fuzz4All:** per-compiler bug split; whether CC-BY-4.0 on code blocks your intended use.
5. **LegoFuzz:** primary model and repo license.
6. **Magma:** exact current list of 7 targets and the license.
7. **AIxCC:** whether the finals challenge projects (libxml2, curl, OpenSSL, dav1d…) are actually public.
8. **OSS-Bench:** whether its PHP/SQLite builds are native or containerised; the "~10× memory bugs" claim is from a secondary page **[S]**.
9. **Fuzzilli:** whether it ships a QuickJS target; whether any LuaJIT regression corpus exists.
10. **Small models:** the HF Space `dtcxzyw/llvm-apr-benchmark-leaderboard` and the CyberGym leaderboard filtered by size, for any ≤8B row. The "Feyospace-v1 63.24%" and "TuLongFeng 99.4%" figures come from a single secondary source **[S/U]**.
11. **Harness locations:** that in-tree fuzz harnesses exist at the paths in §3, per project.
12. **YARPGen papers:** titles of the OOPSLA 2020 and PLDI 2023 papers (the PDFs were not fetched).
