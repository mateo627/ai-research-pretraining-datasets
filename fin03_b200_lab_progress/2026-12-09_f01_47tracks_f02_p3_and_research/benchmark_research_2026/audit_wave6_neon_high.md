# Independent Audit Wave 6 — Wave 8 MCP Claude Research Reports (MCP #45–#50)

- **Auditor:** Independent Audit Wave 6 (Gemini 4 Neon high)
- **Date:** 2026-12-09
- **Mode:** Strictly read-only & zero-GPU audit. No input report, repository, checkpoint, or protected split was modified.
- **Host Audited Against:** `loud-tree-closes-fin-03` — Linux `7.0.0-44-generic` x86_64, Ubuntu 26.04.1 LTS, 30 vCPUs, 167 GiB RAM (0 swap), non-root user (`uid=1001`), `gcc 15.2.0`, `/usr/bin/objdump`, `/usr/bin/python3` (`3.14.4`), `/home/rsi/.local/bin/python3.12` (`3.12.16`), `/mnt/rsi-lab/toolchains/bin/uv` (`uv` / `uvx`), `/mnt/rsi-lab/toolchains/elan/toolchains/` (`v4.34.1` and `v4.36.0`, no default toolchain configured). **Absent:** Docker, KVM, Podman, Apptainer, `bwrap`, `opam`, `java`, `mvn`, `dotnet`, `rustup`, `forge`, `solc`, `ghidra`, `coqc`, `isabelle`.

---

## 1. Input Integrity Verification (SHA-256 Before & After)

All six Wave 8 input reports in `/mnt/rsi-lab/work/f02_rec_artifacts/benchmark_research_2026/` matched their expected SHA-256 digests prior to audit and were re-verified unchanged after writing this report:

| # | Report File | Expected & Verified SHA-256 (Pre & Post) | Audit Grade |
|---|---|---|---|
| 45 | `claude_wave8_mcp45_smartcontract_zkvm_opus55.md` | `dceaf19acc803c79b4d461012ccd198170fa82030feef31d6f535c2d6d6a9f3a` | **PASS WITH CORRECTIONS** |
| 46 | `claude_wave8_mcp46_lean4_prover_ecosystem_fable52.md` | `cec4bab0323766916372fb44553158ee6f62905762994e288c444ce821c1f799` | **PASS** |
| 47 | `claude_wave8_mcp47_decompile_exebench_noise_mythos52.md` | `ec90818e742bcb984f8ba2ff5f320311a925b3959ca1bfbfe1b8787c1d817151` | **PASS WITH CORRECTIONS** |
| 48 | `claude_wave8_mcp48_repo_refactor_build_opus55.md` | `e52cf298ae0de0e03f60f6e84a95e8bc1e714d15cfc1ad3f6745d5b524bfb069` | **PASS WITH CORRECTIONS** |
| 49 | `claude_wave8_mcp49_cross_itp_dafny_isabelle_fable52.md` | `bccc66960485f2e69935de76822deecad296222d2afbee5135534f64e1f3c242` | **PASS WITH CORRECTIONS** |
| 50 | `claude_wave8_mcp50_ai_rd_rebench_mle_sonnet55.md` | `539bbd0d420b30f5c32281b413941a02fd25f3251cde8e1e1fe647105dfdaeed` | **PASS WITH CORRECTIONS** |

**Overall Wave 8 Quality Verdict:** High epistemic discipline across all six reports (**1 `PASS`**, **5 `PASS WITH CORRECTIONS`**, **0 `FAIL`**). Zero fabricated papers or fatal methodological errors were found; several reports surfaced genuine upstream traps (SWE-Lancer arXiv ID confusion, METR `3.13×→1.49×` misattribution, Lean 4.34.1 unmeasured baseline gap, vulnerability-dataset label noise). Corrections below resolve unverified licenses, minor numeric/count discrepancies, and host-specific execution/sandboxing constraints on `loud-tree-closes-fin-03`.

---

## 2. Host Feasibility Ground-Truth Check (`loud-tree-closes-fin-03`)

Direct read-only inspection of the host revealed four operational facts that affect Wave 8 feasibility conclusions:

1. **Python & `uv` are stronger than MCP48 assumed:** `/usr/bin/python3` is **Python 3.14.4**, `/home/rsi/.local/bin/python3.12` (`3.12.16`) is installed under `/mnt/rsi-lab/toolchains/python/`, and **`/mnt/rsi-lab/toolchains/bin/uv` is already installed**. Provisioning isolated non-root CPython 3.10 venvs (for BigCodeBench / ClassEval / EvoCodeBench) requires zero root access.
2. **Lean `elan` has two toolchains and no global default:** `/mnt/rsi-lab/toolchains/elan/toolchains/` contains both `leanprover--lean4---v4.34.1` and `leanprover--lean4---v4.36.0`, with no default configured. Evaluation harnesses must explicitly pin `ELAN_HOME=/mnt/rsi-lab/toolchains/elan` and target `v4.34.1` (and test compatibility with Mathlib/REPL `v4.34.0` tags, as no `v4.34.1` tag exists).
3. **`gcc 15.2.0` defaults to C23 (`-std=gnu23`):** Legacy C benchmarks (HumanEval-Decompile, ExeBench, Juliet C/C++ 1.3) will suffer spurious compile failures on `gcc 15.2` unless harnesses explicitly pass `-std=gnu17` (or `-std=gnu11`).
4. **No container or user-namespace sandbox (`docker`/`bwrap`/`firejail`/`KVM` all absent):** Executing untrusted model-generated code (BigCodeBench `--execution local`, HumanEval-Decompile, AlgoTune) or scraped GitHub C (ExeBench) lacks filesystem/network namespace isolation. Strictly require non-root `RLIMIT_AS`/`RLIMIT_CPU`/`RLIMIT_NPROC`/timeout wrappers and private scratch directories (never `rm -rf /tmp/*`), and defer scraped untrusted C (ExeBench) until an isolated runner is available.
5. **Ubuntu 26.04 apt repository check confirms MCP49:** `apt-cache policy` confirms **no `dotnet-sdk-8.0`** (only `dotnet-sdk-10.0`), `coq` `8.20.1+dfsg-1build4` (requires root to apt-install), and `agda` `2.8.0-2build1`.

---

## 3. Per-Report Independent Audit

### Report #45 — Smart-Contract, DeFi, Move/Solidity & Formal Bytecode (`claude_wave8_mcp45_smartcontract_zkvm_opus55.md`)
- **Grade:** **`PASS WITH CORRECTIONS`**
- **Verified Core Claims:**
  - **EVMbench (`arXiv:2603.04915`):** Confirmed OpenAI × Paradigm × OtterSec (March 2026). Reconciles Flag 1: launched with **120** curated high-severity vulnerabilities across 40 audits, refined to **117** after dropping 3 items during validation. Confirmed Claude Opus 4.6 best on Detect (**45.9%**), GPT-5.3-Codex Patch (**41.7%**) and Exploit (**71.0%** / **72.2%** across eval configurations), MIT harness (`openai/frontier-evals`), Apache-2.0 UI, **Docker required**.
  - **SolBench (`arXiv:2503.01098`, FSE 2026):** Confirmed **28,825** functions from **7,604** Ethereum contracts, MIT license, modified multi-process **Diffusc + Echidna** oracle, `docker_compile_echidna` build path present in repo, and 4,178 corresponds to an earlier/filtered subset referenced alongside SolContractEval (124 contract-level tasks). Real small-model signal (49.06–71.83 Pass@1 across 1.3B–7B), but 25.49% Jaccard ≥ 0.9 overlap with The Stack requires deduplication.
  - **ScaBench (`scabench-org/scabench`):** Confirmed **31 projects / 555 vulnerabilities**, **MIT** license, Python/no-Docker, integrated with Harbor; LLM-judge oracle makes it non-deterministic and near-floor for 1.5B–8B models.
  - **SmartBugs-Curated (`smartbugs/smartbugs-curated`):** Confirmed 143 contracts / 208 original tagged vulnerabilities (206/180 in downstream parser/fork variants); pre-0.5 Solidity and saturated.
  - **AuditBench:** Confirmed no smart-contract benchmark by this name exists. `arXiv:2606.10281` is confirmed as *"Benchmarking and Exploring the Capabilities of LLMs for Attack Investigations"* (system audit logs on Linux/Windows, >50 tasks). *(Audit enrichment: another 2026 paper named `AuditBench`, `arXiv:2602.22755`, evaluates LLM alignment auditing on 56 models — likewise unrelated to smart contracts.)*
  - **Formal corpora verified:** `Certora/CertoraProver` (**GPL-3.0**, open-sourced Feb 2025), `fsainas/contracts-verification-benchmark` + `arXiv:2509.19153` (*LLMs as verification oracles for Solidity*, GPT-5 vs SolCMC/Certora), `MSG` (`arXiv:2509.24515`, Aptos Move Prover), `EquiVM` (`arXiv:2607.26306`, Lean refinement proofs for EVM bytecode + Stele), `VeriSynth` (`arXiv:2607.19795`, Python/Z3 zkEVM constraint synthesis).
- **Required Corrections & Resolved Verification Flags:**
  1. **Licenses resolved (previously `❌`):**
     - `pzy2000/SolEval`: **MIT License** (code & dataset, confirmed via repo and ACL Anthology).
     - `asymptotic-code/sui-prover`: **Apache-2.0** (confirmed).
     - `utopia-group/VeriSoftBench`: **MIT License** for evaluation code; underlying 23 Lean 4 repositories keep original licenses in `THIRD_PARTY_NOTICES.txt`. Confirmed **500 tasks across 23 Lean 4 software-verification/PL-semantics repos** (not Mathlib).
  2. **Orphan citations in Flag 14:** Line 225 cites `2610.38621` and `2610.19764` as "cited arXiv IDs", but neither appears in the report body. Independent verification confirms both are genuine Oct 2026 papers: `arXiv:2610.38621` (*"When LLM Architectures Meet Smart Contract Vulnerability Detection: a Replication Study"*) and `arXiv:2610.19764` (*"Verifying deployed bytecode against executable EVM semantics, with exact gas and no added axioms"* — **Blanc / Jaune** in Lean 4, verifying 8 deployed contracts including Beacon deposit, Uniswap V2 pairs, WETH9, and EIP-7002). `2610.19764` should be added to §2.
  3. **Host zero-Docker nuance:** `loud-tree-closes-fin-03` has no preinstalled `forge`, `solc`, `java`, or `dotnet`. `SolEval` (`forge` + `solc-select` + Slither) and `Halmos` (`uv tool install`) are installable in user space without root/Docker, whereas `CertoraProver` requires a user-space JDK 19+ tarball and `SolBench` requires confirming native Echidna builds outside `docker_compile_echidna`.

---

### Report #46 — Lean 4 Compact-Prover Ecosystem (`claude_wave8_mcp46_lean4_prover_ecosystem_fable52.md`)
- **Grade:** **`PASS`** *(zero factual errors found; two `[U]` licenses resolved and one host `elan` note added below)*
- **Verified Core Claims:**
  - **Bottom line verified:** No published compact-prover pass@k benchmarks exist on **Lean 4.34.x**; all published 0.6B–8B scores run on Lean 4.9–4.15.
  - **Lean 4.34.1 & Soundness:** Confirmed September 2026 Lean 4.34.0/4.34.1 release series focused heavily on kernel soundness hardening following the "Summer of Soundness Bugs" (e.g., order-independent `is_def_eq` caching and kernel/elaborator fixes).
  - **Compact provers & arXiv IDs all verified:**
    - `DeepSeek-Prover-V2-7B` (`2504.21801`), `Goedel-Prover-V2-8B` (`2508.03613`: 84.6% pass@32 claimed; 83.0%/79.4% variants; 32B solves 86 on PutnamBench at pass@184), `Kimina-Prover` (`2504.11354`: RL-1.7B 76.23%/76.63%), `STP` (`2502.00212`), `BFS-Prover-V2-7B/8B` (`2509.06493`: 82.4%), `OProver-8B` (`2605.17283`: 91.8% agentic pass@32), `Pythagoras-Prover-4B` (`2606.12594`: 86.1% / 86.07% pass@32).
  - **Benchmarks & contamination verified:**
    - `marcusm117/ProofNet-Verified` (*"Ground False"*, NeurIPS): **367** audited problems, upgraded to **Lean/Mathlib v4.34.0**, **Apache-2.0**.
    - `miniF2F-v2` (`2511.03108`, Ospanov/Farnia/Yousefzadeh): over half of v1 mismatched; `v2s` and `v2c` splits confirmed.
    - `FATE` (`2511.02872`): FATE-H (100) best model **3% pass@64**, FATE-X (100) **0%**.
    - **Corpus-scale audit (`2606.29493`, ICML 2026, Ammanamanchi/Bhat/Biderman):** *"Faults in Our Formal Benchmarking: Dataset Defects and Evaluation Failures in Lean Theorem Proving"* — **4,833 findings** and **398 mechanically certified defects** across 5 Lean benchmarks (exact match!).
    - `Kimina Lean Server` (`2504.21230`): REPL + LRU header caching (~1.5–2× speedup, 1.94× reported).
- **Audit Enrichments (Resolving `[U]` Flags):**
  1. **Licenses resolved:**
     - **OProver-8B (`2605.17283`):** **Apache-2.0** (code) / **CC BY 4.0** (paper).
     - **Pythagoras-Prover-4B (`2606.12594`):** **Apache-2.0** (HF repository & model cards).
  2. **Host `elan` configuration:** `loud-tree-closes-fin-03` has both `v4.34.1` and `v4.36.0` installed under `/mnt/rsi-lab/toolchains/elan/toolchains/` with no default set. Because Mathlib/REPL tag `v4.34.0` (not `v4.34.1`), test `v4.34.1` olean compatibility with `ProofNet-Verified` (`v4.34.0`) before launching large eval sweeps.
  3. **Comparability reminder:** Emphasize Flag 4 operationally — OProver-8B's 91.8% agentic multi-round pass@32 is not directly comparable to single-shot pass@32; always evaluate on matched token/verifier budgets with mandatory `sorry`/axiom/elaborator-exploit checks.

---

### Report #47 — Binary Decompilation, ExeBench, Firmware Triage & Label Noise (`claude_wave8_mcp47_decompile_exebench_noise_mythos52.md`)
- **Grade:** **`PASS WITH CORRECTIONS`**
- **Verified Core Claims:**
  - **Decompilation benchmarks & scores verified:**
    - `HumanEval-Decompile` (`arXiv:2403.05286`, EMNLP 2024): 164 × O0–O3 = **656** items, MIT code, End-1.3B **27.32%**, End-6.7B **45.37%**, Ref-6.7B **52.74%**, native `gcc` + `objdump` (no Docker).
    - `ReF Decompile` (`2502.12221`, **61.43%**) and `SK²Decompile` (`2509.22114`, **69.00%**) verified.
    - `REBench` (`2604.27319`, `OSUSecLab/REBench`): stripped-binary name/type recovery across x86/x64/ARM/MIPS, static Ghidra ground truth (not execution-verified decompilation).
    - `DecompileBench` (`2505.11340`) requires Docker/OSS-Fuzz; no `"Ghidra-bench"` exists.
  - **Label-noise forensics verified:**
    - `PrimeVul` (`2403.18624`): **6,968** vulnerable / **228,800** benign, StarCoder2-7B F1 **18.05** (below random pairwise P-C floor).
    - `Risse et al.` (`2408.12986`): manual audit of 100 vulnerable functions per dataset — **BigVul 39%**, **Devign 47%**, **DiverseVul 65%** true accuracy.
    - `CleanVul` (`2411.17274`): 8,198 functions at score ≥ 3 (~90.6% precision), LLM-heuristic filtered.
    - `R2Vul` (`2504.04699`), `VulnLLM-R` (`2512.07533`, Qwen2.5-7B), `SecVulEval` (`2505.19828`, 25,440 functions / 5,867 CVEs) all verified.
  - **Patch presence & firmware verified:** `BinPool` (`2504.19055`: **603 CVEs**, 89 CWEs, 6,144 Debian binaries), `Lares` (`2511.01252`), `PatchAlign` (`2610.25071`, Oct 18, 2026: *"Locate, Then Reason: End-to-End Patch Presence Testing in Stripped Binaries"*), `IoTPwnBench` (`2611.15316`: **716** paired vulnerable/fixed images, 28 CWEs, requires Docker Compose / Yocto).
- **Required Corrections & Host Caveats:**
  1. **Arithmetic error in Flag 5:** Line 113 cites Risse et al.'s mislabeled percentages as `(61 / 50 / 35)` corresponding to Table accuracy `(39% / 47% / 65%)`. For Devign, `100% − 47% = 53%`, **not `50%`** (the summarizer miscalculated by 3 pp).
  2. **Host `gcc 15.2.0` C23 breakage risk:** Report checks `gcc` generically but misses that Ubuntu 26.04's **GCC 15.2 defaults to `-std=gnu23`**, which rejects legacy C idioms common in HumanEval-Decompile, ExeBench, and Juliet 1.3. Harnesses **must explicitly pass `-std=gnu17` (or `-std=gnu11`)**.
  3. **Host no-sandbox risk for ExeBench:** Report recommends running ExeBench "in a sandbox", but `loud-tree-closes-fin-03` has **no Docker, no `bwrap`, no `firejail`, and no KVM**. Executing arbitrary scraped GitHub C (ExeBench) on a shared non-sandboxed host is unsafe; prioritize **HumanEval-Decompile** (164 self-contained C functions, still guarded with strict `RLIMIT`s & timeout) and defer ExeBench execution until containerized isolation is available.

---

### Report #48 — Repo-Scale Refactoring, Library-from-Scratch, Migration, Build-Repair & Code Review (`claude_wave8_mcp48_repo_refactor_build_opus55.md`)
- **Grade:** **`PASS WITH CORRECTIONS`**
- **Verified Core Claims:**
  - **Standout verification catch (Flag 1):** Independently confirmed **SWE-Lancer is `arXiv:2502.12115`** (OpenAI, >1,400 tasks, $1M, Diamond split, unified Docker image), whereas **`arXiv:2502.12454`** is an unrelated computer-vision paper (*"Zero-shot Emotion Annotation in Facial Images Using Large Multimodal Models"*, MRAC'25).
  - **Archival & Docker triage verified:**
    - `bigcode-project/bigcodebench` confirmed **archived 2026-07-20**; `microsoft/RefactorBench` confirmed **archived September 2026**. Pin commit SHAs!
    - Docker-required verdicts confirmed for `FeatureBench` (`2602.10975`: 200 tasks / 24 repos), `SWE-PolyBench` (`2504.08703`: 2,110 total / 382 Verified), `SWE-Lancer` (`2502.12115`), `BuildBench` (`2509.25248`), and `CompileBench` (Quesma / Harbor).
    - `RefactorBench` (`2503.07832`) confirmed **100 handcrafted multi-file tasks** across Python repos including Ansible (GPLv3), Django, Celery, verified via custom AST unit tests (resolving Flag 7 count).
    - `MigrationBench` (`2505.09569`) confirmed **5,102 full / 300 curated** Java 8→17/21 repos, Apache-2.0.
    - `SWR-Bench` (`2509.01494`, 1,000 verified PRs) and `c-CRAB` (`2603.23448`, executable test oracles from GitHub PR feedback) verified.
  - **Small-model signal verdict verified:** `BigCodeBench-Full` (1,140 tasks, SE ≈ 1.4 pp) is the only repo/library-level suite here with reliable, published 1.5B–8B spread (~33%→52%). Leaderboard vs Qwen2.5-Coder report discrepancy on `Qwen2.5-Coder-7B-Instruct` Instruct-Hard (20.3 vs 18.2) confirmed to reflect split/version (`v0.1.2` vs `v0.1.4`) differences; always pin one split + harness version.
- **Required Corrections & Resolved Verification Flags:**
  1. **Host Python & `uv` environment:** Report frames the host as "Python 3.12" and marks `uv`-managed CPython 3.10 as an unverified suggestion. On `loud-tree-closes-fin-03`, system Python is **3.14.4**, Python `3.12.16` is in `/mnt/rsi-lab/toolchains/python/`, and **`/mnt/rsi-lab/toolchains/bin/uv` is already installed**, making non-root CPython 3.10 provisioning immediately turnkey.
  2. **CodeFuse-CR-Bench / SWE-CARE (`2509.14856`) size correction:** Report states `1K–10K items (HF tag) ⚠️`, whereas the primary paper reports **601 high-quality instances across 70 Python projects**.
  3. **Commit0 live repo size:** Paper (`2412.01769`) reported 54 libraries; the current `wentingzhao/commit0` repo lists **57 core Python libraries**.
  4. **FeatureBench Lite size resolved (Flag 8):** Confirmed **30 tasks** (validating the report's inference from 1/30 score granularity).
  5. **BigCodeBench `--execution local` host warning:** Because `loud-tree-closes-fin-03` lacks Docker and `bwrap`, `--execution local` executes generated Python directly on the host. Enforce subprocess `RLIMIT`s, disabled outbound network, isolated scratch `TMPDIR`, and `--check-gt-only` denominator freezing (to drop tasks needing missing root apt packages like `r-base`, `libgdal-dev`, `python3-tk`).

---

### Report #49 — Cross-ITP Formal Verification Beyond Lean 4 (`claude_wave8_mcp49_cross_itp_dafny_isabelle_fable52.md`)
- **Grade:** **`PASS WITH CORRECTIONS`**
- **Verified Core Claims:**
  - **Transfer & small-model conclusions verified:** No primary 1.5B–8B Lean→Dafny/Verus/Rocq/Isabelle transfer study exists; `ProofWala` (`2502.04671`), `NTP4VC` (`2601.18944`, 600 VCs where Lean provers score 2–3%), `ITPEval` (`2607.19407`, 6,848 aligned lemmas), and `AlgoVeri` (`2602.09464`, 77 aligned algorithms) confirm cross-prover transfer is weak and in-language SFT/RL dominates.
  - **Program-verification suites verified:** `DafnyBench` (`2406.08467`, 782 programs), `miniF2F-Dafny` (`2512.10187`, **39–44% empty-proof** SMT solve rate), `ATLAS` (`2512.10173`, Qwen2.5-Coder-7B **56.9%** on DafnyBench), `Re:Form` (`2507.16331`, Qwen2.5 0.5B–14B RL on Dafny), `VeriCoding` (`2509.22908`, 12,504 specs: Lean 7,141 / Dafny 3,029 / Verus 2,334; 82%/44%/27% union), `CoqStoq`/`Rango` (`2412.14063`, 196,929 theorems, **32.0%** with DeepSeek-Coder-1.3B), `FStarDataSet` (`2405.01787`, Phi-2 **31.10%**), `FormalBench` (`2503.04779`, 700 Java JML programs — correctly excluded as not multi-ITP).
  - **Host deployment ranking (1. Dafny, 2. Isabelle, 3. Verus) verified:** `apt-cache policy` on `loud-tree-closes-fin-03` directly confirms Ubuntu 26.04 has **no `dotnet-sdk-8.0`** (only `10.0`), while shipping `coq 8.20.1` and `agda 2.8.0` (apt-only, needing root). `dafny-4.11.0-x64-ubuntu-22.04.zip` (self-contained) and `Isabelle2026_linux.tar.gz` are confirmed zero-Docker, zero-opam, zero-root archives.
- **Required Corrections & Resolved Verification Flags:**
  1. **VeruSAGE-Bench (`2512.18436`) project count:** Report line 18 lists `9 projects`, whereas the paper specifies **8 open-source Verus-verified Rust systems** (task count **849** confirmed).
  2. **Flag 11 resolved (`F*` `INSTALL.md` Z3 version):** `z3-5.3.0` is **not garbled** — F*'s `INSTALL.md` explicitly expects `z3-5.3.0` for manual installs, while prebuilt F* tarballs bundle Z3 automatically.
  3. **Flag 16 resolved (Verus zip Z3 bundling):** Official `verus-lang/verus` Linux release zips **do bundle the Z3 binary** alongside `verus` and `vstd`, while still requiring user-space `rustup` to pull the pinned Rust toolchain.
  4. **Flag 5 resolved (AutoVerus 137/150 vs 87/150):** Confirmed from `KVerus` (`arXiv:2605.03822`, Liu et al. 2026) that KVerus's re-run evaluated AutoVerus at **87/150** vs KVerus **132/150** on Verus-Bench (illustrating strong harness/budget sensitivity).
  5. **Host compatibility smoke test required:** Because `dafny-4.11.0-x64-ubuntu-22.04.zip` is built against Ubuntu 22.04 libraries (`.NET`/ICU/OpenSSL), run a quick 1-file `dafny verify` smoke test on Ubuntu 26.04 before scheduling full DafnyBench runs; also restrict DafnyBench to **evaluation-only** unless GPL-3.0 / unlicensed source files are filtered out.

---

### Report #50 — Autonomous AI R&D, Kernel/Compiler Tuning & Compute-Normalized Horizons (`claude_wave8_mcp50_ai_rd_rebench_mle_sonnet55.md`)
- **Grade:** **`PASS WITH CORRECTIONS`**
- **Verified Core Claims:**
  - **Standout forensic catch (Flag 1):** Independently confirmed that the widely cited **`3.13× → 1.49×`** KernelBench drop is **NOT** from METR's Feb 2025 kernel audit; it comes from **Lange, Sun, Prasad, Faldor, Tang, Ha / Sakana AI (Sept 2025), *"Towards Robust Agentic CUDA Kernel Benchmarking, Verification, and Optimization"* (`robust-kbench`)**!
  - **Benchmarks & papers verified:**
    - `RE-Bench` (`2411.15114`), `MLE-bench` (`2410.07095`, leaderboard confirmed **paused 2026-04-24**), `PaperBench` (`2504.01848`), `WeirdML v3` (Epoch AI), `Epoch ECI` / *Rosetta Stone* (`2512.00193`).
    - `KernelBench-Verified` (`2607.16241`, Meta & Stanford, June 2026): confirmed **GPT-5.5 drops 1.43× → 0.88×** under TF32-enabled baseline + 4-distribution hidden suite.
    - `FlashInfer-Bench` (`2601.00227`, B200), `SOL-ExecBench` (`2603.19173`, NVIDIA, 235 CUDA problems targeting **Blackwell B200**), `AlgoTune` (`2507.15887`, 154 CPU tasks, MIT, AlgoTuner 1.72×), `hacker-fixer` (`2606.08960`: **323/1,968** terminal-agent tasks hackable; KernelBench attack success **62% → 0%**).
    - **METR Q4 2026 update (`2026-11-20`):** confirmed TH1.1 + TH2 combined doubling rate of **3.61 months** (95% CI 2.08–4.94).
    - **Compute-normalization & looped-model papers verified:** `Think Fast` (`2606.07157`), `Compute-Accuracy Pareto Frontiers` (`2512.24776`), UK AISI `How Inference Compute Shapes Frontier LLM Evaluation` (`2606.17930`), and **`arXiv:2610.23036` (*"Towards Looped Models Done Right, Part I: Topology, Input Injection, Recurrent-State Design"*, Oct 16, 2026)** — directly validates §4's dual-anchor protocol (parameter-matched + unrolled-depth/FLOPs-matched baselines) for **F02-REC**!
- **Required Corrections & Resolved Verification Flags:**
  1. **Flag 4 (Licenses) resolved:**
     - `openai/mle-bench`: **MIT License** (confirmed).
     - `ScalingIntelligence/KernelBench`: **MIT License** (confirmed).
     - `facebookresearch/CompilerGym`: **MIT License** (confirmed).
     - `SOL-ExecBench` (`2603.19173`): **Apache-2.0** (GitHub harness) + **NVIDIA Evaluation Dataset License Agreement** (dataset — review terms before training/redistribution); confirmed targeting **NVIDIA Blackwell B200**.
     - `FlashInfer-Bench` (`2601.00227`): **CC BY-SA 4.0** (share-alike terms apply to adapted artifacts).
  2. **Flag 6 resolved (PaperBench hardware & judge cost):** Confirmed from `2504.01848` — clean Ubuntu 24.04 VM with **1× NVIDIA A10 GPU**, **12-hour** reproduction limit; `SimpleJudge` (`o3-mini` high) costs **~$66/paper** (~$1,320 for 20 papers; ~50M input + 2M output tokens/paper), or **~$10/paper** on `PaperBench Code-Dev` (no GPU execution).
  3. **Flag 14 resolved (B200 memory 180 GB vs 192 GB):** Reconciled — physical HBM3e architecture is 192 GB, whereas production HGX/DGX B200 enterprise systems expose **180 GB usable software-visible VRAM** (~7.7–8.0 TB/s).
  4. **Clearer CPU-host vs B200-lab split:** On `loud-tree-closes-fin-03` (zero-Docker, zero-GPU), only **AlgoTune** (154 CPU tasks, MIT) is immediately runnable; KernelBench-Verified, FlashInfer-Bench, SOL-ExecBench, and MLE-bench-Lite belong strictly to the future single-B200 / containerized lab.

---

## 4. Top Audit-Cleared Zero-Docker Additions from Wave 8

### A. Immediate Zero-Docker Additions for F01 (1.5B) & F02-REC (Recurrent 1.5B) on `loud-tree-closes-fin-03`

| Priority | Benchmark / Protocol | Source Report | Size & License | Why Audit-Cleared for 1.5B + Host | Mandatory Host / Anti-Gaming Guardrails |
|---|---|---|---|---|---|
| **1** | **BigCodeBench-Full** (Complete & Instruct) | MCP48 | 1,140 tasks; **Apache-2.0** | Only repo/library suite with proven 1.5B→8B spread (~33%→52%, SE ≈ 1.4 pp). `uv` is already installed to create a non-root CPython 3.10 venv. | Pin archived commit SHA (2026-07-20); run `--check-gt-only` first to freeze passing denominator without apt pkgs; enforce `RLIMIT`s, no network, private `TMPDIR` (never `rm -rf /tmp/*`). |
| **2** | **HumanEval-Decompile** | MCP47 | 656 items (164 × O0–O3); **MIT** | Strongest compact-model security/systems signal (0% base → 27.3–69.0% at 1.3B–6.7B). Uses host's native `gcc 15.2` + `objdump`. | **Mandatory `-std=gnu17` (or `-std=gnu11`)** to override GCC 15.2's C23 default; report vs Ghidra (20.12%) and base (0.00%); wrap compiled binaries with `RLIMIT` + timeout. |
| **3** | **ProofNet-Verified + miniF2F-v2 (`v2s`/`v2c`)** on Lean 4.34.1 | MCP46 | 367 (**Apache-2.0**, Lean v4.34.0) + 244 test | Zero compact-prover scores exist on Lean 4.34.1; fixes 55.9% ProofNet flaws and >50% miniF2F mismatches. Host already has Lean `v4.34.1`. | Pin `ELAN_HOME=/mnt/rsi-lab/toolchains/elan` to `v4.34.1`; verify `v4.34.0` Mathlib olean compat; enforce strict `sorry`/axiom/elaborator-exploit gate. |
| **4** | **DafnyBench (eval-only) + miniF2F-Dafny** | MCP49 | 782 + 488; mixed repo licenses (**eval-only**) | 65 MB self-contained zip with Z3 bundled (no Docker, no `dotnet-8`). Proven small-model SFT/RL signal (Re:Form 0.5B–14B, ATLAS 7B 32.4%→56.9%). | Run 1-file Ubuntu 26.04 `dafny verify` smoke test first; on miniF2F-Dafny report lift over the **39–44% empty-proof SMT floor**; do not train on GPL/unlicensed files. |
| **5** | **AlgoTune (CPU-only)** | MCP50 | 154 tasks; **MIT** | Native Python CPU optimization oracle; zero Docker, zero GPU, deterministic timing on 30-vCPU host. | Pin single core + subprocess `RLIMIT`/timeout; report **% tasks sped up ≥ 1.1×** alongside harmonic-mean speedup (avoid 1.0× floor masking); audit top speedups for caching/reference loopholes. |
| **6** | **SolEval** (optional Web3 track) | MCP45 | 1,125 samples / 9 repos; **MIT** | Native user-space Foundry (`forge`) + `solc-select` + Slither; cleaner license/setup than SolBench (avoids `docker_compile_echidna` & 25.49% Stack overlap). | Install Foundry in `~/.foundry` and `solc-select` via `uv`; pin `solc` versions & seeds. |
| **7** | **Juliet C/C++ 1.3 (deduped pairs) + PrimeVul Paired (diagnostic)** | MCP47 | 118 CWEs (**CC0**) + 564 pairs (**MIT**) | Only clean zero-Docker C/C++ vuln-triage path. Explicitly **ban** BigVul, Devign, CVEfixes function labels, D2A, ReVeal, MegaVul. | Compile Juliet with `gcc -std=gnu17`, dedupe by template, score good/bad pairs only; on PrimeVul report pairwise P-C vs **22.70% random floor**. |
| **Core** | **F02-REC Dual-Anchor Compute-Normalized Protocol** | MCP50 (+`2610.23036`) | Methodology | Prevents parameter-vs-FLOPs confounding on recurrent/looped 1.5B models. | Always benchmark F02-REC against **both** F01 (parameter-matched 1.5B) and an unrolled-FLOPs-matched dense anchor; log resident params, unrolled depth, inference FLOPs/tok, KV bytes, wall-clock; never tune loop count on test splits. |

### B. Staged Additions for Future 7B–32B Single-B200 Lab (with Hardened Container / VM Isolation)

1. **Hardened GPU Kernel Engineering:** **KernelBench L1–L3** gated by **KernelBench-Verified (`2607.16241`)** (TF32 baseline + 4 hidden transforms, MIT harness), **SOL-ExecBench (`2603.19173`)** (235 Blackwell B200 CUDA tasks, Apache-2.0 harness; verify NVIDIA eval dataset license), and **FlashInfer-Bench (`2601.00227`)** (B200 native, CC BY-SA 4.0) — always with isolated subprocesses, L2 flush, clock locking, and manual review of >1.2× speedups.
2. **Formal Verification Beyond Contest Math:** **VeriSoftBench** (500 Lean 4 software-verification tasks, MIT code), **FATE-M/H/X** (frontier algebra headroom), **Isabelle2026** (`PISA`, `PutnamBench-Isabelle`, `NTP4VC` via self-contained tarball — zero Docker, already fits 30 vCPU / 167 GiB), and **Verus** (`Verus-Bench` / `VeruSAGE-Bench`, MIT, user-space zip with Z3 + `rustup`).
3. **Docker-Required Agentic Benchmarks (7B–32B+):** **EVMbench Patch** (44 vulns, MIT, deterministic executable oracle), **FeatureBench Lite** (30 tasks, MIT, low contamination), and **MLE-bench-Lite** (22 tasks, 158 GB, MIT — report valid-submission rate and normalized rank alongside medals).
