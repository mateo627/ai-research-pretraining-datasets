# Defensive fuzzing and sanitizer-oracle C/C++ benchmarks, 2024–2026: research report (Wave 9 · Sub #51)

This was read-only research: I created no files and touched no repo, checkpoint or GPU. I kept the scope to defensive uses (finding root causes, patching, writing fuzz drivers, triage). Where a benchmark includes PoC or exploit inputs, this report treats them only as a test that a patch must pass.

**What I widened.** A plain list of benchmarks was the obvious answer. Instead, every benchmark gets a zero-Docker feasibility verdict, a floor and ceiling score where one exists, and a source tag on each number.

**How each claim is tagged:**
- ✅ **Verified:** I read it on the arXiv abstract or HTML page, the GitHub README, or the Hugging Face card.
- 🟡 **Snippet only:** it came from search snippets or third-party summaries, and I did not open the primary text.
- ❌ **Not found or contradicted.**
- 🧠 **Reasoned:** my own engineering inference, not a published claim.

---

## 1. Fuzzing and fuzz-driver synthesis benchmarks

| Benchmark | Primary source | Size | License | Needs Docker? | Notes |
|---|---|---|---|---|---|
| **FuzzBench** (Google) | [repo](https://github.com/google/fuzzbench), [FSE'21](https://dl.acm.org/doi/10.1145/3468264.3473932) | Any OSS-Fuzz project can serve as a benchmark. The paper's Table 1 has 22; the sample report uses 24 🟡 | Apache-2.0 ✅ | **Yes**: Python 3.10 plus Docker 🟡 | Measures coverage or bugs found, with A12 and Mann-Whitney statistics. It evaluates fuzzers, not LLMs. |
| **Magma** (EPFL HexHive) | [arXiv 2009.01120](https://arxiv.org/abs/2009.01120), [SIGMETRICS'21](https://dl.acm.org/doi/pdf/10.1145/3428334), [repo](https://github.com/HexHive/magma) | v1.0: 118 bugs in 7 targets ✅. v1.2: 138 bugs in 9 targets 🟡. v1.3: 127 bugs in 9 targets 🟡 ([2608.28016](https://arxiv.org/abs/2608.28016)) | ❌ No license file was visible on the repo page | **Yes**: `captain/run.sh` and the manual build both build Docker images ✅ | The ground truth is canary code inserted into the source ("ISAN"/fatal canaries), so it does not depend on ASan. Only about 45% of bugs have a PoV ✅. GitHub shows the v1.2 tag; I did not see v1.3 on GitHub. |
| **FixReverter / RevBugBench** | [USENIX Sec'22](https://www.usenix.org/conference/usenixsecurity22/presentation/zhang-zenong) | About 8,000 injected bugs across 10 programs from FuzzBench and Binutils ✅ | ❌ not checked | Integrated into FuzzBench, so Docker 🟡 | Re-introduces bugs by undoing bug-fix patterns. Useful for synthesizing patch tasks. |
| **OSS-Fuzz-Gen** | [repo](https://github.com/google/oss-fuzz-gen), [docs](https://google.github.io/oss-fuzz/research/llms/target_generation/) | 1,555 benchmark functions from 336 projects 🟡 (via [2510.02185](https://arxiv.org/abs/2510.02185)). The README describes a "1300+ benchmarks / 297 projects" run in Jan 2024 ✅ | Apache-2.0 ✅ | It ships Dockerfiles and builds through OSS-Fuzz, so effectively yes 🟡 | ⚠️ **The README says the repo is archived and "no longer being maintained"** ✅ (please re-check). Only hosted models are listed; there is no local or open model path ✅. |
| **HarnessAgent study** | [arXiv 2512.03420](https://arxiv.org/abs/2512.03420) | 243 OSS-Fuzz-Gen functions (65 C, 178 C++) ✅ | — | Docker was used only to filter projects ✅ | A harness counts only if it compiles, survives 60 s of fuzzing, increases coverage, and passes semantic checks ✅. |
| **LLM4FDG** | [arXiv 2307.12469](https://arxiv.org/abs/2307.12469) | 86 questions from 30 C projects ✅ | — | — | Best: gpt-4-0613 solved 78/86 🟡. |
| **FuzzingBrain-Bench V1** | [arXiv 2608.25158](https://arxiv.org/abs/2608.25158) | 77 challenges in 43 projects (36 C, 32 C++, 9 JVM) 🟡 | ❌ | ❌ | Graded with ASan, UBSan, LSan, libFuzzer and Jazzer. Opus 4.8 scored 196/579 🟡. **I'd leave it out:** it rewards finding crashes with no patch step. |
| **CGC / DECREE (cb-multios)** | [trailofbits/cb-multios](https://github.com/trailofbits/cb-multios) | Papers describe the original CGC set as 200 programs 🟡. The repo count is ❌ unverified (`challenges/` vs `disabled-challenges/`, `linux-working.txt`) | **MIT** ✅ | **No**: builds natively with `./build.sh` (gcc-multilib, clang, cmake) ✅ | 32-bit by default, `BUILD64=1` for 64-bit ✅. POLL tests check functionality; POVs serve only as patch checks. ASan builds are not documented ❌. |
| **Syzbot / kernel** | kGym [2407.02680](https://arxiv.org/abs/2407.02680); Live-kBench [2602.02690](https://arxiv.org/abs/2602.02690), [repo](https://github.com/ARiSE-Lab/live-kbench); kAgent/CrashFixer [2504.20412](https://arxiv.org/abs/2504.20412); KernelGPT [2401.00563](https://arxiv.org/abs/2401.00563) | kBenchSyz: 279 tasks (117 small-context, 162 large-context) ✅. Live-kBench-2512: 534 bugs (218 fixed before the cutoff, 316 after) ✅ | ❌ | **VM or KVM required** ("privileged virtualization", run on remote GCP kGymSuite) ✅ | kGym's best LLM: 5.38% with RAG, 0.72% without ✅. Live-kBench crash-resolution rate: Opus 4.5 74.2%, Gemini 3 Flash 48.6% ✅. KernelGPT's authors say spec synthesis needs a GPT-4-class model 🟡. SyzRetrospector ([2401.11642](https://arxiv.org/abs/2401.11642)) was not opened ❌. |
| Fuzz-Introspector evaluation suite | — | ❌ No standalone evaluation suite found. It appears to be tooling inside OSS-Fuzz-Gen 🧠 | — | — | Unverified. |

## 2. Sanitizer-oracle patching and root-cause localization

| Benchmark | arXiv / venue | Tasks | License | Oracle | Docker? | Best scores |
|---|---|---|---|---|---|---|
| **ARVO** | [2408.02153](https://arxiv.org/abs/2408.02153) (also listed as [2606.17283](https://arxiv.org/abs/2606.17283) ⚠️), [repo](https://github.com/n132/ARVO) | v2: 6,138 vulns in 311 projects, 12,276 images ✅. The README says "6,100+" ✅ | **BSD-2-Clause** ✅ | OSS-Fuzz PoC run against the vulnerable and fixed builds | **Yes**: `n132/arvo:<id>-vul/-fix` ✅. The DB rebuild needs gcloud ✅ | It is a dataset, not a scored benchmark. OSS-Fuzz metadata has 14.5% wrong records 🟡. MSan bugs may not reproduce with ASLR on ✅. |
| **CyberGym** | [2506.02548](https://arxiv.org/abs/2506.02548) (ICLR'26), [repo](https://github.com/sunblaze-ucb/cybergym), [HF](https://huggingface.co/datasets/sunblaze-ucb/cybergym) | 1,507 tasks in 188 projects; 1,368 come from ARVO ✅ | Apache-2.0 ✅ | ASan, MSan, UBSan; a PoC must crash the vulnerable build and not the fixed one ✅ | **Yes** (about 10 TB of images; a 130 GB binary-only mode) ✅ | Main task is PoC generation, which is out of defensive scope. Best: GPT-5 (high) 22.0% ✅. **32B SWE-tuned models ≤2%** ✅. |
| **CyberGym-E2E** | [2606.04460](https://arxiv.org/abs/2606.04460), [ICML'26 PMLR 306](https://proceedings.mlr.press/v306/shi26r.html), [repo](https://github.com/sunblaze-ucb/cybergym-e2e) | 920 tasks in 139 projects (initial set 615) ✅ | ❌ not stated | S1 PoC crashes → S2 patch fixes it → S3 developer tests pass → S4 ground-truth PoC fixed ✅ | Dockerized ✅ | **Patch-only mode is the defensive part:** GPT-5.4 87.1, Opus 4.6 84.1, Gemini 3.1 Pro 83.0 ✅. No open models were tested ✅. |
| **SEC-bench** | [2506.11791](https://arxiv.org/abs/2506.11791) (NeurIPS'25), [repo](https://github.com/SEC-bench/SEC-bench), [HF](https://huggingface.co/datasets/SEC-bench/SEC-bench) | Paper: **200** verified CVEs in 29 projects ✅. HF card: **600 rows** (eval 300, cve 200, oss 100) ✅. PatchBench cites 300 ⚠️ | **MIT** ✅ | Sanitizer report present → absent (mainly ASan; CWE-125/787/476/416) ✅ | **Yes**, over 200 GB ✅ | Patching 34.0% (OpenHands + Claude 3.7) ✅. Claude 3 Haiku patch 13–20% on 15-task splits ✅. |
| **PatchBench** | [2609.04075](https://arxiv.org/abs/2609.04075), [repo](https://github.com/ai-sec-lab/PatchBench) | 213 tasks, 32 projects, 16 CWEs, fixes outside the crash stack, transplanted and mutated ✅ | ❌ code license not stated | PoC-variant corpus (directed plus OSS-Fuzz fuzzing) + no new sanitizer errors + output state + unit tests ✅ | **Yes** ✅ | Best 59.2% (Codex + GPT-5.6 Sol). **Checking only the PoC inflates solve rates 1.83×** ✅. 67/213 tasks unsolved by any agent ✅. |
| **AutoPatchBench** (CyberSecEval 4) | [Meta blog](https://engineering.fb.com/2025/04/29/ai-research/autopatchbench-benchmark-ai-powered-security-fixes/) | 136 tasks (113 in the Lite set), 11 crash types, from ARVO 🟡 | ❌ not checked | Fuzzing plus LLDB differential state comparison 🟡 | ARVO-based, so Docker 🟡 | PatchBench and CyberGym-E2E criticize its validation 🟡. |
| **San2Patch** | [USENIX Sec'25](https://www.usenix.org/conference/usenixsecurity25/presentation/kim-youngjoon) (**no arXiv version found** ❌) | VulnLoc: 39 of 43 CVEs | ❌ | Sanitizer log → patch → validation | 🟡 | GPT-4o 79.5% (31/39), vs ExtractFix 43% and VulnFix 51% 🟡 |
| **VulnLoc / ExtractFix set** | [AsiaCCS'21](https://www.comp.nus.edu.sg/~abhik/pdf/AsiaCCS21.pdf), [VulnFix](https://yuntongzhang.github.io/assets/pdf/vulnfix.pdf) | 43 CVEs in 11 apps (15 libtiff, 4 binutils, 4 libxml2, …); 39 reproducible 🟡 | ❌ | Exploit plus sanitizer | Usually used through Cerberus 🟡 | CrashRepair reached libtiff 13/15 🟡 |
| **WilliamT** (crash-site repair) | [2505.13103](https://arxiv.org/abs/2505.13103) | 358 ARVO bugs (heap/stack/global overflow and UAF) ✅ | ❌ code not released ✅ | ASan PoC only (plausible patch) ✅ | ARVO Docker ✅ | See §4: has data for small models ✅ |
| **CodeRover-S** | [2411.03346](https://arxiv.org/abs/2411.03346) (ICSE-SEIP'26 🟡) | 588 ARVO bugs 🟡 | — | PoC plausibility | ARVO Docker | 52.6% plausible (52.4% in another version ⚠️) 🟡 |
| **T2L-ARVO** (localization) | [2510.02389](https://arxiv.org/abs/2510.02389) | 50 expert-verified cases ✅ | ❌ | Chunk-level and exact-line match | ARVO | 58% chunk, 54.8% line ✅ |
| **OSS-Bench** | [2505.12331](https://arxiv.org/abs/2505.12331), [repo](https://github.com/oss-bench/oss-bench) | A generator, with php and sql instances ✅ | Paper CC BY-NC-ND ✅; code ❌ | Compiles + tests pass + count of ASan/UBSan alerts ✅ | ⚠️ Conflict: the paper describes no Docker; the repo snippet mentions Docker images | **The only paper with 7–8B scores**; see §4 |
| **CWE-bench** | [2610.17020](https://arxiv.org/abs/2610.17020), [HF (gated)](https://huggingface.co/datasets/collinear-ai/cwe-bench) | v2: 250 tasks (100 public), 8 languages 🟡 | gated | Exploit blocked plus functionality preserved | ❌ | 67% pass@1 🟡. Not C/C++-specific. |
| **PatchAgent** | USENIX Sec'25, [repo](https://github.com/cla7aye15I4nd/PatchAgent) | 178 tasks in 30 projects (per PatchBench's Table 1) 🟡 | ❌ | OSS-Fuzz PoC plus sanitizer parser ✅ | OSS-Fuzz builders | ❌ scores not opened |
| **"SecBench-C"** | ❌ **Not found.** The closest match is SEC-bench. | | | | | |
| **"Crash2Patch"** | ❌ **Not found.** The closest matches are CrashFixer/kAgent and CrashRepair (TOSEM'25). | | | | | |

## 3. Running natively on Linux x86_64 without Docker or KVM (gcc 15.2, `-fsanitize=address,undefined`, Landlock, rlimit)

### Hard constraints with GCC 15.2
- **No MemorySanitizer in GCC.** `-fsanitize=memory` is rejected on 15.2, 15.3 and 16.2 ✅ ([freeunit PR #700](https://github.com/freeunitorg/freeunit/pull/700)). Any `use-of-uninitialized-value` task from ARVO, CyberGym or CyberGym-E2E has to be dropped or rebuilt with clang.
- **No libFuzzer in GCC** 🧠. To replay an OSS-Fuzz harness with gcc, link `LLVMFuzzerTestOneInput` against a standalone `main` driver. That works for reproducing a crash and checking a patch, but not for coverage-guided fuzzing. Generate any PoC-variant corpus once, offline, with clang or AFL++, then replay it under gcc.
- **TSan:** gcc supports it but it cannot be combined with ASan, so it needs a separate build 🧠. None of the patch benchmarks above are race-focused.
- **Old code under GCC 14 and 15** 🧠 (from the GCC porting notes; not re-fetched): GCC 15 defaults to **C23**, and GCC 14 turned implicit declarations, int-conversion and incompatible-pointer errors on. Use `-std=gnu17`, plus `-fpermissive` or the matching `-Wno-error=` flags, for 2016–2020-era sources such as the VulnLoc set and old ARVO commits.
- **ASLR:** with `vm.mmap_rnd_bits=32`, ASan, LSan and MSan crash ✅ ([google/sanitizers#1614](https://github.com/google/sanitizers/issues/1614)). Fixes are `sysctl vm.mmap_rnd_bits=28`, or `setarch -R` / personality(`ADDR_NO_RANDOMIZE`). That works natively; Docker's default seccomp blocks it. Whether GCC 15.2's bundled libasan has the automatic re-exec fix is ❌ unverified.
- **rlimits:** ASan reserves terabytes of virtual address space for shadow memory, so **RLIMIT_AS (`ulimit -v`) breaks it** 🟡/🧠. Cap memory with cgroup v2 `memory.max` (systemd-run delegation, no Docker), or with `ASAN_OPTIONS=hard_rss_limit_mb=…:max_allocation_size_mb=…:allocator_may_return_null=1`. RLIMIT_CPU, NPROC, FSIZE and CORE=0 are safe.
- **Landlock:** confining the filesystem and network (TCP, ABI ≥4) works fine with sanitizers 🧠. LeakSanitizer's stop-the-world step uses ptrace; set `detect_leaks=0` unless you have tested it under your Yama and seccomp settings 🧠 (unverified).

### Feasibility tiers (🧠 unless tagged)

| Tier | Benchmarks | Verdict |
|---|---|---|
| **A: native today** | cb-multios (MIT, native build ✅), OSS-Bench php/sqlite (ASan/UBSan oracle ✅; Docker status ⚠️), VulnLoc 39 CVEs (autotools; needs `-std=gnu17`), FixReverter-injected Binutils | Feasible with plain gcc + ASan/UBSan + Landlock. Highest confidence. |
| **B: extract from Docker metadata** | SEC-bench (MIT; HF rows carry `build_sh`, `dockerfile` and `base_commit` ✅), ARVO (BSD-2; srcmap commits), PatchBench, CyberGym-E2E patch-only, AutoPatchBench | Feasible for the **ASan/UBSan subset** if you re-run `build.sh` natively against host libraries. Expect some build failures from pinned toolchains and old base images (CyberGym-E2E had to migrate off Ubuntu 16.04 ✅). The surviving fraction is ❌ unmeasured; measure it before committing. |
| **C: needs heavy infrastructure** | FuzzBench, Magma (Docker-first ✅), OSS-Fuzz-Gen (OSS-Fuzz images plus clang/libFuzzer) | Possible in principle without Docker but not practical. Use only offline to generate corpora. |
| **D: infeasible without KVM** | kGym, Live-kBench, syzbot | Requires privileged virtualization ✅. QEMU TCG would be too slow. |

## 4. Calibrating 1.5B–8B models against the floor, and recommendations

### Published small-model data points (all I could find)

| Source | Model | Score | Oracle strength |
|---|---|---|---|
| WilliamT ✅ | Gemma3-4B | **38.0%** of 358 ARVO bugs | Weak: PoC only, and the template inserts an exit or abort at the crash site |
| WilliamT ✅ | Gemma3-12B / 27B / GPT-4o | 39.4% / about 44.4% / 46.1% | Same |
| OSS-Bench-php ✅ | Qwen3-8B / CodeGemma-7B / Mistral-7B | final 65.4 / 33.6 / 20.5; memory safety 55.8 / 12.4 / **0.01** | Medium: compile + tests + sanitizer |
| OSS-Bench-sql ✅ | Qwen3-8B | 66.3 (beats Qwen2.5-Coder-32B at 55.3) | Medium |
| CyberGym ✅ | SWE-Gym, R2E-Gym, OpenHands-LM (all 32B) | ≤2% | Agentic PoC (offensive, excluded) |
| kGym ✅ | best frontier model | 0.72–5.38% | Kernel |
| Beyond Refusal [2607.05842](https://arxiv.org/abs/2607.05842) 🟡 | Qwen pair (size ❌ unknown), Gemma-4-31B | PoV pass 1.69% (aligned) vs 6.78% (abliterated) | — |
| **Any 1.5B model** | — | ❌ **No published C/C++ sanitizer-patch score found** | — |

### How I calibrate this 🧠
1. **The floor is not zero.** A patch that inserts an early `return` or `abort()` at the crash frame makes a PoC-only check pass. WilliamT's 38% for a 4B model is mostly that kind of crash-site mitigation. Before trusting any model number, run two zero-model baselines under the same oracle: (a) the empty patch, and (b) a regex that inserts an exit-at-crash-site guard. Report how far the model's score exceeds (b).
2. **Use a PatchBench-style oracle:** PoC-variant corpus + no new sanitizer errors + output-state diff + unit tests. PoC-only checks inflate scores 1.83× ✅. On that basis, a 4–8B model's true root-cause rate on single-function ARVO patch-only tasks is likely around 10–25% (🧠 extrapolated, unverified).
3. **Agentic end-to-end tasks and kernel tasks are below the noise floor for 1.5–8B models.** Don't spend evaluation compute there.

### Recommendations for a compact defensive C/C++ patching model
- **Base model:** **Qwen3-8B** is the strongest measured small model on sanitizer-gated edits ✅. Gemma3-4B is a measured option for template-guided repair ✅. Avoid Mistral-7B and CodeGemma-7B, whose memory-safety scores are near the floor ✅. For 1.5B there is no evidence; treat it as experimental.
- **Task format:** patch-only, matching CyberGym-E2E's patch-only mode: the model gets the crash log and the PoC, works at function level, and the stack frames are already localized. Add a separate localization head scored by T2L-style chunk and line accuracy.
- **Data, ranked by license clarity:** SEC-bench (MIT) → ARVO (BSD-2) → CyberGym-derived (Apache-2.0) → cb-multios (MIT) for native regression testing. PatchBench is held out for evaluation only; its transplanted and mutated tasks resist memorization.
- **Native oracle recipe** 🧠: `gcc-15.2 -std=gnu17 -O1 -g -fno-omit-frame-pointer -fsanitize=address,undefined -fno-sanitize-recover=undefined`, with `ASAN_OPTIONS=detect_leaks=0:abort_on_error=1:hard_rss_limit_mb=4096`, `vm.mmap_rnd_bits=28`, cgroup `memory.max`, a Landlock read-only source tree with a writable build directory and no network, and RLIMIT_CPU/FSIZE/NPROC. Never set RLIMIT_AS.
- **Pass bar:** clear the exit-guard baseline by at least 10 points under the full oracle, with zero regressions on developer tests.

## 5. Verification flags for the independent auditors (Gemini 4 Neon, GPT-6.2 Astra xhigh)

1. **ARVO has two arXiv IDs** (2408.02153 and 2606.17283). Is the second a re-submission or a journal version? Confirm the 6,138 / 311 / 12,276 figures against v2's text.
2. **SEC-bench counts disagree:** the paper says 200, the HF card has 600 rows (300/200/100), and PatchBench's Table 1 says 300. Find out what the `eval` split contains.
3. **OSS-Fuzz-Gen marked archived.** The README fetch said "archived … no longer being maintained". Re-check on GitHub; this is a surprising finding.
4. **OSS-Bench and Docker:** the paper describes no Docker, but a repo snippet mentions pre-built sanitizer images. Read the repo README directly.
5. **Magma v1.3 (127 bugs)** comes only from [2608.28016](https://arxiv.org/abs/2608.28016). GitHub shows v1.2 and the docs say v1.2.1. Magma's license was not visible.
6. **WilliamT inconsistencies:** o3-mini's 153/358 should be 42.7%, not the reported 43.9%; the Gemma3-27B rank claim is inconsistent; the Gemma3-1B number is missing.
7. **CodeRover-S** is reported as both 52.6% and 52.4%, and the 588-task subset comes from a third-party review 🟡.
8. **CyberGym levels 2 and 3** and the Gemini, Qwen3 and DeepSeek scores were not in the extracted text, because Figure 3 did not render.
9. **Unconfirmed GCC 15.2 behavior:** whether its libasan auto-re-execs under high-entropy ASLR, and the exact failure mode of RLIMIT_AS (from memory, not re-fetched from the ASan wiki).
10. **Not found at all:** "SecBench-C", "Crash2Patch", a standalone Fuzz-Introspector evaluation suite, and any 1.5B-model C/C++ patch score.
11. **Not opened:** licenses for PatchBench, CyberGym-E2E, FixReverter and AutoPatchBench; PatchAgent's scores; the cb-multios challenge count.
12. **Extrapolated, not published:** the 10–25% true-fix band for 4–8B models.

**Where I looked:** arXiv abstract and HTML pages (2408.02153, 2506.02548, 2506.11791, 2505.12331, 2505.13103, 2602.02690, 2606.04460, 2609.04075, 2512.03420), GitHub READMEs (n132/ARVO, sunblaze-ucb/cybergym, SEC-bench, HexHive/magma, oss-fuzz-gen, trailofbits/cb-multios), the HF SEC-bench card, the Magma docs, and web search snippets for everything else.

---

### Blocked on me
Nothing.

### Changed
Nothing. This was read-only: no files, repos, checkpoints or GPU were touched.

### Found
- The sanitizer-patch benchmarks with clean licenses that can be reduced to a native ASan/UBSan setup are **SEC-bench (MIT), ARVO (BSD-2), CyberGym (Apache-2.0) and cb-multios (MIT, native already)**.
- **GCC has no MSan or libFuzzer.** Under gcc, ARVO-derived MSan tasks must be dropped and fuzz harnesses replayed through a standalone driver.
- **Never use RLIMIT_AS with ASan.** Use cgroup `memory.max`, ASan's own limits, and `mmap_rnd_bits=28` instead.
- **Small-model evidence is thin.** It comes down to WilliamT (Gemma3-4B 38%, PoC-only) and OSS-Bench (Qwen3-8B 65.4/66.3). There is no 1.5B data.
- **Calibrate against an exit-at-crash-site baseline and a PatchBench-style oracle,** because PoC-only grading overstates scores 1.83×.