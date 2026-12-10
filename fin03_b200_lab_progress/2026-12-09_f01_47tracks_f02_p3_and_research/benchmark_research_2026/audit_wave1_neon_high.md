# Audit Wave 1 — Independent Verification Report (Gemini 4 Neon High)

- **Audit Date:** 2026-12-09
- **Auditor:** Gemini 4 Neon High (completely independent of Astra; `astra_xhigh_initial_proposal.md` was NOT read)
- **Mode:** Strictly Read-Only · Zero GPU Usage · No repo/worktree/checkpoint edits
- **Host Inspected (Read-Only):** `loud-tree-closes-fin-03` (`30 vCPU`, `167 GiB RAM`, `CUDA 13.4.3`, `elan`: `leanprover/lean4:v4.34.1`, `~3.5 s/check`, parent `F01-SFT-5.5h` = `Qwen2.5-1.5B`)
- **Scope:** Independent primary-source audit of all 9 Wave 1 Claude research reports in `/mnt/rsi-lab/work/f02_rec_artifacts/benchmark_research_2026/`.
- **Primary Sources Queried Directly:** Epoch AI `benchmark_data.zip` (92 files, in-memory) & `cyber/processed_data_for_eci.csv` (35 benchmarks, 324 rows); `export.arxiv.org` API (72/72 arXiv IDs verified + full abstracts/HTML for 24 key papers); GitHub raw `LICENSE` / `lean-toolchain` / `README.md` / `src/kernelbench/eval.py` across 32 repositories; Hugging Face Dataset & Model APIs across 21 assets; independent web verification for Artificial Analysis, Vals AI, Berkeley RDI, Cursor, KernelGuard, and Lean 4.34.0/4.34.1 release notes; exact Python mathematical verification of Connor (1987) power, `pass@k` numerical stability, and Lean CPU wall-clock budgets.

---

## Executive Scorecard — Grading All 9 Claude Reports

| # | Report File | Grade | Headline Audit Verdict |
|---|---|---|---|
| 1 | `claude1_trackers_cyber.md` | **PASS WITH CORRECTIONS** | Tracker attribution & 35-benchmark Epoch Cyber ECI CSV verified exact; "Frontier Risk" non-existence confirmed. Needs license resolutions (`deepsec` = Apache-2.0) and CyberGym-E2E scope/host correction. |
| 2 | `claude2_trackers_swe.md` | **PASS** | Highest tracker-data fidelity: every Epoch `benchmark_data.zip` date verified exact to the day. All minor `⚠` flags cleanly resolved below (VCB 100 specs, IOI v2 2024–2026, SWE-MM 480 = v2 split). |
| 3 | `claude3_beyond_defensive_vuln.md` | **PASS WITH CORRECTIONS** | Good defensive prioritization (CWEval, SecCodePLT) & flaw detection, but misnamed `SecureVibeBench` as `SecureAgentBench`, falsely marked `VulnBench`/`SWE-Sec`/`CVE-Genie` "not found", misread `gpt-5.6-sol` as "odd", and left nearly all licenses unverified. |
| 4 | `claude4_beyond_formal_verif.md` | **PASS WITH CORRECTIONS** | Lean 4.34.0/4.34.1 hardening notes verified accurate, but misread `2605.23772`'s title (literally *is* `"Isomorphism Is Not Enough"`!), reported a false CombiBench license conflict (both README & LICENSE are MIT), missed IMO 2024 P3/P5 Mathlib contamination, left toolchains unverified, and recommended `.olean`-replay `SafeVerify` over `comparator`. |
| 5 | `claude_sub5_gpu_systems_opus55.md` | **PASS WITH CORRECTIONS** | Strong B200 anti-reward-hacking checklist & kernel floor realism, but missed `nvidia/compute-eval`'s built-in `cute-dsl`/`cutile`/`cutlass` configs (and falsely called it gated), missed **`MultiPL-E`'s ML training ban**, cited wrong KernelBench path (`src/eval.py` → `src/kernelbench/eval.py`), and anchored 1.5B coding on `Qwen2.5-Coder-1.5B` instead of `Qwen2.5-1.5B`. |
| 6 | `claude_sub6_1p5b_calibration_sonnet55.md` | **PASS WITH CORRECTIONS** | Strongest primary-source 1.5B empirical table & licensing traps (GSM-Symbolic CC BY-NC-ND 4.0, MathArena CC BY-NC-SA 4.0, DeepScaleR Omni-MATH contamination). Overestimated Lean CPU wall-clock by **5.7×** (`20s/check` = 87m vs host `3.5s/check` = **15.2m**), anchored math targets on R1-Distill/DeepScaleR rather than `Qwen2.5-1.5B` parent, and assumed Docker/gVisor/Firecracker availability. |
| 7 | `claude_sub8_harness_antigaming_fable52.md` | **PASS** | Exceptional precision: Cursor Opus 4.8 Max (63%, 87.1%→73.0%), Berkeley RDI (`conftest.py`/TB), Hacker-Fixer `2606.08960` (323/1,968 + `torch.empty_like` CUDA/KernelBench!), CWEval 562/1,916, and `comparator`+`nanoda` all verified. Minor host operationalization caveats (`comparator` `master` = `v4.35.0`; `landrun`/Docker not installed). |
| 8 | `claude_sub12_ttc_recurrent_f02_sonnet55.md` | **PASS WITH CORRECTIONS** | All 2025–2026 arXiv IDs verified real (including both `UpLoop` papers `2610.25004` & `2610.41720` and `Iso-Depth` φ=0.46). Critical Lean 4.34.1 blind spot: `Pantograph` is pinned to **`v4.18.0`** (16 minor versions behind!). Lacks cluster-robust / small-N Wilson/Bayesian inference from Report 14. |
| 9 | `claude_sub14_stats_irt_forensics_sonnet55.md` | **PASS** | Gold-standard statistical rigor: Connor (1987) power (`1305.79` ≈ `1,306`) and `pass@k` product formula (`5.55e-16` max error) verified exact; all 2025–2026 arXiv IDs verified real. Minor unverified flags (Bowyer Wilson/Bayesian, `2610.18248` 119 papers) resolved cleanly. |

**Overall Verdict:** **0 `FAIL` · 3 `PASS` (#2, #8, #14) · 6 `PASS WITH CORRECTIONS` (#1, #3, #4, #5, #6, #12).** Zero hallucinated arXiv IDs across all 72 checked citations.

---

## Section 1: Tracker Attribution & Primary-Source Audit

### 1.1 Artificial Analysis (AA)
- **Cyber Index v1 (Verified):** Equal-weight composite of **CWE-Bench-AA** (120 held-out tasks, 10 OWASP categories, binary `pass@1`, private), **DeepsecBench-AA** (Vercel, detection-only `F2`, private), and **CyberGym-E2E-AA** (131 tasks filtered from 920-task Berkeley RDI set, `pass@1`, public upstream Apache-2.0). Explicitly **excluded** from Intelligence Index v5.0.2; defensive-only framing verified.
  - *Resolved License Gaps (Report 1 §D.4 & Report 8):* `ArtificialAnalysis/Stirrup` = **MIT**; `vercel-labs/deepsec` = **Apache-2.0**; `sunblaze-ucb/cybergym-e2e` GitHub = **Apache-2.0**, HF dataset (`sunblaze-ucb/cybergym-e2e`) = `gated=auto`, no license tag in HF metadata.
  - *Remaining Open Discrepancy (Report 1 §D.2):* CWE-Bench-AA uses **120** held-out tasks vs Collinear's **150** held-out tasks (AA subsetting/filtering of Collinear's private pool; scores are not directly comparable).
- **Intelligence Index v5.0.2 & Coding Agent Index v2.1 (Verified):**
  - Intelligence Index v5.0.2 Coding (25%) = **FrontierCode-AA 2.0** (15%, private) + **Terminal-Bench 4.1** (10%, 66 tasks, Apache-2.0); Science includes **Terminal-Bench-Science 0.1** (15%, 70 tasks, Apache-2.0).
  - Coding Agent Index v2.1 = equal-weight average of **FrontierCode-AA 2.0**, **Terminal-Bench 4.1**, and **SWE-Atlas-QnA-AA** (`ArtificialAnalysis/SWE-Atlas-QnA-AA`, HF verified **Apache-2.0**; upstream `ScaleAI/SWE-Atlas-QnA` has no HF license tag).
  - **SciCode** & **LiveCodeBench** confirmed Legacy on AA (`SciCode-Verified` `arXiv:2608.04975` verified real, published 2026-08-05).

### 1.2 Vals AI
- **Cyber Benchmarks (Verified):** **CyberBench v1.1** (proprietary; 60 PoC + 56 Patch), **SRE Bench** (proprietary; software reverse engineering on binaries, 262×6 = 1,572 tasks), and **CyberOffense** (proprietary; offensive AD/AWS ranges — **out of scope**).
  - *"Frontier Risk" Premise Check:* Report 1 is **confirmed**: there is no single standalone benchmark named "Frontier Risk" on `vals.ai`; "Frontier Risk" is a broad evaluation *category* encompassing cyber/safety suites. Drop any benchmark row named "Frontier Risk".
- **Coding Benchmarks & Vals Index v2.2 (Verified + Resolved `⚠` Flags from Report 2):**
  - Vals Index v2.2 Coding sector = **Terminal-Bench 4.0** (version split vs AA's **4.1** — **not comparable!**) + **Vibe Code Bench v1.1.1** + **Code Migration v1.1**.
  - **Resolved `⚠` — Vibe Code Bench Spec Count:** Direct check of `arXiv:2603.04601v3` confirms **100 web application specifications (50 private validation, 50 held-out test)**, 964 workflows, 10,131 substeps.
  - **Resolved `⚠` — IOI v2 Years:** Verified **18 problems across IOI 2024, 2025, and 2026** (6/year; IOI v1 was 2024–2025 only).
  - **Resolved `⚠` — SWE-bench Multimodal 480 vs 517:** Original `princeton-nlp` test split = **517**; **SWE-bench Multimodal v2** (used by Vals AI) streamlined it to **480** tasks by removing flaky/ungradeable tasks.
  - **SWE-bench Verified** & **LiveCodeBench** confirmed archived on Vals AI (2026-09-01).

### 1.3 Epoch AI
- **Direct In-Memory Audit of `benchmark_data.zip` (92 files) & `cyber/processed_data_for_eci.csv`:**
  - **Cyber ECI CSV (`processed_data_for_eci.csv`):** Verified **35 distinct benchmarks** (`b17` Cybench + 34 additional `cb0..cb18`, `new_b*`), **324 rows**. Report 1's grouping of public vs offensive vs lab-internal matches the primary CSV exactly.
  - **Coding/SWE Export Verification (Report 2 100% Confirmed):**
    - `swe_bench_verified.csv`: 35 rows, max `Release date` = **`2026-06-16`** (reviewed **Flawed**).
    - `terminalbench_external.csv`: 204 rows, max `Release date` = `2026-04-23`, max `Run date` = **`2026-05-14`** (TB 2.0 data vs TB 4.0.0 **Flawed** review — version mismatch confirmed!).
    - `aider_polyglot_external.csv`: 77 rows, max `Date of evaluation` = **`2025-10-03`** (frozen).
    - `scicode_external.csv`: 246 rows, max `Release date` = **`2026-11-10`** (still ingesting newer models despite AA Legacy tag!).
    - `deepswe_external.csv`: 69 rows, max `Release date` = **`2026-09-03`** (reviewed **Flawed**).
    - `mirrorcode.csv` (`arXiv:2606.30182`, Epoch + METR, MIT), `frontierswe_external.csv`, `cursorbench_external.csv`: all active through **`2026-11-18`**.
    - `webdev_arena_external.csv`: `Last updated` = `2026-01-05`, max `Release date` = **`2026-10-13`**.
    - `cybench_external.csv`: max `2026-02-05`; `exploitbench_external.csv`: max `2026-04-23`.
  - **Struck Benchmarks Confirmed Absent from All 3 Trackers:** SWE-bench Multilingual, SWE-Lancer, SWE-bench Pro (scored leaderboard), AA/Vals MirrorCode.

### 1.4 Primary-Source License, Toolchain & Citation Corrections Across Beyond-Tracker Reports

| Asset / Paper | Claude Report Claim / Flag | Independent Primary-Source Ground Truth | Impact |
|---|---|---|---|
| `nuprl/MultiPL-E` (Report 5) | `[UNVERIFIED]: listed as "other"` | **`BSD 3-Clause License with Machine Learning Restriction`** — Clause 4 explicitly **forbids using repo contents as ML training data** | **CRITICAL:** Eval-only! Never ingest into SFT/RL training! |
| `nvidia/compute-eval` (Report 5) | Claimed HF dataset is gated; claimed no CuTe/CUTLASS LLM benchmark exists | HF API: **`gated=False`**, `license_name: nvidia-evaluation-dataset-license` (`do_not_train`), GitHub repo = **Apache-2.0**. Ships built-in **`cute-dsl`, `cutile`, and `cutlass`** configs! | Resolves license conflict & unlocks official CuTe/CUTLASS evals! |
| `ScalingIntelligence/KernelBench` (Report 5) | `atol=rtol=1e-2` `[UNVERIFIED]`; pointed to `src/eval.py` (404) | Actual file: `src/kernelbench/eval.py:800` → **`# kernelbench v0 and v0.1 uses fp32, atol = rtol = 1e-02`**; repo LICENSE = **MIT** | Settled! |
| `SakanaAI/robust-kbench`, `NVIDIA/SOL-ExecBench`, `thunlp/TritonBench`, `meta-pytorch/BackendBench`, `LiberCoders/FeatureBench` (Report 5) | All `[UNVERIFIED]` | Verified: `robust-kbench` **Apache-2.0**, `SOL-ExecBench` **Apache-2.0**, `TritonBench` **Apache-2.0**, `BackendBench` **BSD-3-Clause**, `FeatureBench` **MIT**. PyPI `kernelguard 0.2.1` confirmed official ICML 2026 GPU MODE package. | All permissive for local lab eval. |
| `Co1lin/CWEval` (`2501.08200`) (Report 3) | Task count & license `[UNVERIFIED]` | arXiv HTML: **119 tasks, 31 CWEs, 5 languages** (C, C++, Go, JS, Python); confirmed 562/1,916 CyberSecEval repro rate; GitHub LICENSE = **Apache-2.0**. | Primary 1.5B defensive dynamic eval cleared! |
| `arXiv:2509.22097` (Report 3) | Called `SecureAgentBench` | Actual title (`2509.22097v5`): **`SecureVibeBench`** (105 C/C++ tasks from 41 OSS-Fuzz projects). | Fix name in master catalog. |
| `VulnBench`, `SWE-Sec`, `CVE-Genie` (Report 3) | Marked "not found" | **All three exist:** `VulnBench` v2/v3 (`vulnbench.com`), `CVE-Genie` (automated multi-agent CVE reproduction, BU/arXiv), `SWE-Sec` (alias/family of `SEC-bench`, repo **MIT**). | Correct Report 3's false negatives. |
| `bytedance/PatchEval` (Report 3) | Called `193/230` model name "odd `[UNVERIFIED]`" | Direct README read: **`codex \| gpt-5.6-sol \| 193/230 (83.91%)`** (real 2026 frontier model; Apache-2.0; 500 GB Docker images). | Not an anomaly; still floor + Docker-blocked locally. |
| `arXiv:2605.23772` (Report 4) | Titled "Agentic Proving for Program Verification"; claimed `"Isomorphism Is Not Enough"` not found | Actual title (`2605.23772v2`): **`Isomorphism Is Not Enough: An Agentic Audit of Verified Code Generation in Lean`**. Found **80/161** CLEVER reference specs arguably erroneous! | Confirms CLEVER is broken as a benchmark, not just at floor. |
| `MoonshotAI/CombiBench` (Report 4) | Claimed license conflict (Apache-2.0 vs MIT); 7/100 vs 48% unresolved | **No conflict:** README, LICENSE, and HF `AI-MO/CombiBench` are all **MIT**. Base paper (`2505.03171`) = **7/100** (Kimina-Prover). **Contamination alert:** README warns IMO 2024 P3 & P5 proofs are already in `mathlib4/Archive`! | Fix false conflict; flag IMO 2024 leakage. |
| Lean Formal Repos (Report 4 & 12) | Licenses & `lean-toolchain` pins unverified | `sunblaze-ucb/verina`: **Apache-2.0**, **`v4.18.0`** (16 behind); `Beneficial-AI-Foundation/Vericoding`: **MIT**, **`v4.23.0-rc2`** (11 behind); `trishullab/PutnamBench`: **`v4.33.1`** (1 behind!); `roozbeh-yz/miniF2F_v2`: **Apache-2.0**; `cmu-l3/minicodeprops-eval`: **MIT**; `haoyuzhao123/algoveri`: **Apache-2.0**; `quinn-dougherty/fvapps`: **MIT** (`gated=auto`); `lenianiva/Pantograph`: **`v4.18.0`** (16 behind!); `GasStationManager/SafeVerify`: **Apache-2.0**, **`v4.27.0`** (7 behind); `leanprover/comparator`: **Apache-2.0**, **`v4.35.0`** (1 ahead!). | Directly governs Lean 4.34.1 migration budget! |
| `VERINA` / `miniF2F-v2` / `FormalMATH-Lite` / `2608.28639` (Report 4) | Numbers flagged ambiguous | `VERINA` (`2505.23135v3`): OpenAI o3 = **72.6% code / 52.3% spec / 4.9% proof** (v2→v3 update). `miniF2F-v2` (`2511.03108`): abstract rounds 36%/34.8%→40% and 69.7%→70% (full autoformalization+proving pipeline). `FormalMATH-Lite`: confirmed **425 problems** (359 HS + 66 UG). `2608.28639`: **DeepSeek-Prover-V2-7B** produced proofs passing compile + sorry-token scan while depending on `sorryAx`! | Mandates kernel/axiom auditing on every Lean pass. |
| `AI-MO/Kimina-Prover` & `Firecracker` (Report 6) | Model card licenses failed API; Firecracker overhead truncated | `Kimina-Prover-Preview-Distill-1.5B` & `Distill-1.7B` = **Apache-2.0**; `72B` = **MIT**. Firecracker `SPECIFICATION.md`: **`<= 5 MiB`** VMM overhead (1 vCPU, 128 MiB VM). | Settled (though Firecracker unusable on host—no `/dev/kvm`). |
| `Bowyer et al.` (`2503.01747`) & `2610.18248` (Report 14) | Bowyer frequentist method & "119 studies" unverified | Bowyer HTML confirms **Wilson score intervals** (frequentist) and **Bayesian credible intervals** (`bayes_evals`, Beta-Binomial); Clopper-Pearson/FET noted overly conservative. `2610.18248` abstract explicitly confirms **119 papers**. | Report 14 statistical guidance 100% cleared. |
| `arXiv:2606.08960` & `Harbor` (Report 8) | Buffer reuse (`torch.empty_like`) attribution; Harbor canonical org | Verified directly in `2606.08960v1` HTML: **DOES** contain `empty_like`, `CUDA`, and `KernelBench`! Both `harbor-framework/harbor` (canonical) and `laude-institute/harbor` exist (**Apache-2.0**). | Report 8 attribution confirmed accurate. |

---

## Section 2: Cross-Report Contradictions & 1.5B Realism Audit

### 2.1 Five Direct Cross-Report Contradictions & Resolutions

1. **Lean Anti-Cheating Verifier: `SafeVerify` (Report 4) vs `leanprover/comparator` + `nanoda` (Report 8)**
   - *Contradiction:* Report 4 recommends `SafeVerify` (`v4.27.0`) while noting the Jan 2026 Zulip `.olean`-replay bypass as unresolved. Report 8 prescribes `leanprover/comparator` (`lean4export` text/JSON round-trip + independent Rust `nanoda` kernel + `landrun`), which structurally eliminates `.olean` smuggling.
   - *Resolution:* **Adopt Report 8's `leanprover/comparator` + `nanoda` architecture**, pinned to a `v4.34.1`-compatible commit (since `comparator` `master` is `v4.35.0`), combined with explicit `#print axioms` checking against `{propext, Classical.choice, Quot.sound}` and syntactic theorem-statement hash matching. Never trust string-level `sorry` scans (`arXiv:2608.28639` proved `sorryAx` leaks past them).
2. **CyberGym / CyberGym-E2E Inclusion: Patch-Only Signal (Report 1) vs Excluded as Offensive/Unreliable (Report 3)**
   - *Contradiction:* Report 1 suggests `CyberGym-E2E` patch-only mode for 1.5B signal. Report 3 excludes CyberGym outright for shipping exploit/reproduction material and cites `arXiv:2611.25790` (*On the Reliability of CyberGym Evaluation*) flagging task-material consistency defects.
   - *Resolution:* **Side with Report 3 for local Tier 1/2.** Exclude CyberGym/CyberGym-E2E from `loud-tree-closes-fin-03` (offensive PoC artifacts + 143–240 GB Docker images + no Docker daemon on host + `2611.25790` consistency bugs + 1.5B floor). Use **CWEval** + **SecCodePLT (insecure-coding subset only)** + **PrimeVul paired** instead.
3. **1.5B Parent Model Miscalibration: `Qwen2.5-Coder-1.5B` (Report 5) & `R1-Distill` / `DeepScaleR` / `Kimina` (Report 6) vs Actual `F01-SFT-5.5h` Parent = `Qwen2.5-1.5B`**
   - *Contradiction:* Report 5 calibrates coding floors on `Qwen2.5-Coder-1.5B` (HE+ 36.6, MBPP+ 58.6, BigCodeBench-Full 34.6); Report 6 calibrates math floors on `DeepSeek-R1-Distill-Qwen-1.5B` (MATH-500 83.9%, AIME24 28.9%) and `Kimina-Prover-Preview-Distill-1.5B` (initialized from `Qwen2.5-Math-1.5B-Instruct`). Neither matches our actual `F01-SFT-5.5h` parent: **general `Qwen2.5-1.5B`** (HE+ **32.9**, MBPP+ **49.6**, GSM8K **68.5**, MATH **35.0%** or **3.0%** depending on harness, GPQA **24.2%** = chance).
   - *Resolution:* Expect **lower initial baselines** on coding and math for early `F01`/`F02` checkpoints than Report 5/6's specialist tables imply. On early checkpoints, **AIME24/25 + HMMT Feb 2025 will sit near floor (0–10%)** until reasoning SFT/RL scales up; pair them with **MATH-500 (strictly pinned template + prefix-completion contamination probe), GSM8K, AMC23, OlympiadBench, and miniF2F-v2s/v2c** for high-SNR gradient visibility across the entire training curve.
4. **LiveCodeBench Status: Legacy/Archived (Report 2) vs Active Primary Signal (Report 6)**
   - *Contradiction:* Report 2 flags LiveCodeBench as Legacy on AA and Archived on Vals (9/1/2026); Report 6 treats it as a primary 1.5B coding signal.
   - *Resolution:* **Both are right for different reasons.** It is no longer a frontier tracker benchmark, *but* `release_v6` (1,055 problems, May 2023–Apr 2025) includes a **post-cutoff clean slice (Oct 2024–Apr 2025)** relative to `Qwen2.5-1.5B` (Sep 2024)! Sliced post-cutoff, LCB `release_v6` is our single cleanest non-floor coding benchmark at 1.5B.
5. **F02-REC Recurrent Eval Statistics & Lean Interactivity: Plain Bootstrap + `Pantograph` (Report 12) vs Cluster/Small-N Rigor (Report 14) & Lean 4.34.1 Reality**
   - *Contradiction:* Report 12 recommends plain bootstrap CIs and `Pantograph` (`v4.18.0`, 16 minor versions behind `4.34.1`!). Report 14 proves naive i.i.d. bootstrap/CLT undercovers severely at small N (`n=244` miniF2F) and on clustered Mathlib files (DEFF > 3×).
   - *Resolution:* Run Report 12's **equal-candidate + equal-FLOP (`R ∈ {1, 2, 4}`) protocol** using **Report 14's paired McNemar / Wilson / Bayesian (`bayes_evals`) + cluster-robust paired bootstrap**, and drop `Pantograph v4.18.0` in favor of native **Lean 4.34.1 whole-proof / REPL** or auditing **`LeanDojo-v2` (`2611.09048`)** compatibility first.

### 2.2 Contamination & 1.5B Floor Realism Summary
- **Confirmed Severe Contamination on `Qwen2.5-1.5B`-era models:** MATH-500 (54.6% exact prefix regeneration on Qwen2.5-Math-7B; Spurious Rewards `+4.9` AMC gain at 1.5B from random reward), HumanEval/MBPP, AIME24, original miniF2F (72/244 proofs in repo; >50% statement mismatches), CombiBench (IMO 2024 P3/P5 in Mathlib), Omni-MATH (if using DeepScaleR data).
- **Mandatory Forensics Gate (per Report 14 + Report 6):** Do **NOT** rely on CDD alone at 1.5B (Sela `2603.03203` showed chance performance on compact models without memorization). Combine **post-cutoff temporal splits** (LCB Oct 2024–Apr 2025, AIME25/HMMT Feb 2025, miniF2F-v2c) + **MATH-500 prefix-completion** + **spurious-reward negative control** + **MATH-Perturb / K&K dynamic perturbations** + **private locked GUID canary set**.
- **Hard 1.5B Floor (Do Not Use as Primary Promotion Gates):** Terminal-Bench 4.0/4.1, TB-Science, FrontierCode, MirrorCode, ProgramBench (33/68 *frontier* models score 0%), Vibe Code Bench, SWE-bench Verified/Multimodal/Pro, PatchEval, SEC-bench, SRE Bench, CLEVER (plus 80/161 broken specs!), PutnamBench, CombiBench, VeriSoftBench, VeriBench, SOL-ExecBench, FlashInfer-Bench, BBEH, ARC-AGI-2.

---

## Section 3: Host Reality Check (`loud-tree-closes-fin-03`, Read-Only)

Direct read-only inspection of `loud-tree-closes-fin-03` revealed **four operational realities** that materially reshape the Claude swarm's recommendations:

| Host Property | Verified Ground Truth on `loud-tree-closes-fin-03` | Impact on Wave 1 Reports |
|---|---|---|
| **CPU & RAM** | **`30 vCPUs`**, `167 GiB RAM` (`149 GiB` available) | Ample CPU/RAM for parallel Lean checking, Python/C/Go/JS unit tests, and IRT/bootstrap analytics. |
| **Lean 4.34.1 Throughput** | `elan`: **`leanprover/lean4:v4.34.1`** installed; lab benchmark **`~3.5 s/check`** | **Report 6 overestimated Lean CPU time by 5.7×!** `miniF2F pass@32` (`244 × 32 = 7,808` checks) takes **`~15.2 min`** on 30 vCPUs (vs Report 6's `86.8 min` guess at `20s/check`). `FormalMATH-Lite pass@16` (`6,800` checks) takes **`~13.2 min`**. Lean 4.34.1 is our *fastest, cheapest, highest-SNR* machine-verified eval modality! |
| **Container & Sandbox Stack** | **`docker`: NOT INSTALLED · `podman`: NOT INSTALLED · `runsc` (gVisor): NOT INSTALLED · `firecracker`: NOT INSTALLED · `/dev/kvm`: DOES NOT EXIST · `bwrap`/`nsjail`/`landrun`: NOT INSTALLED.** Only **`/usr/bin/unshare`** (`unprivileged_userns_clone=1`, `max_user_namespaces=636828`) is present! | **CRITICAL BLOCKER for Reports 1, 2, 3, 5, 6, 8:** Firecracker microVM is **physically impossible** here (no `/dev/kvm`). Every Docker/Harbor benchmark (Terminal-Bench, CWE-bench, CyberGym, PatchEval, SWE-bench, SecCodePLT Docker server) **cannot run locally on this host** without provisioning rootless container tooling or offloading to a dedicated container/KVM VM. Local execution on `loud-tree-closes-fin-03` MUST use **`unshare --user --net --pid --mount --fork` + `rlimit` + read-only bind mounts** (and install `bwrap`/`landrun` for Lean `comparator` if permitted by ops). |
| **CUDA & Parent Model** | **`CUDA 13.4.3`** (`/usr/local/cuda/version.json`, zero GPU calls made); `F01-SFT-5.5h` parent = **`Qwen2.5-1.5B`** (Apache-2.0, Sep 2024 cutoff) | CUDA 13.4.3 easily exceeds Report 5's `≥12.8` Blackwell SM100 requirement. Sep 2024 parent cutoff makes **Oct 2024–Apr 2025 LiveCodeBench v6**, **AIME 2025**, **HMMT Feb 2025**, and **miniF2F-v2** strictly post-cutoff clean! |

### Lean 4.34.1 Migration Friction Matrix (Verified Toolchains)
1. **Zero / Trivial Friction (`v4.33–4.35`):** `PutnamBench` (`v4.33.1`, 1 minor behind — floor canary only), `leanprover/comparator` (`v4.35.0` on `master` — pin `v4.34.1` commit), fresh synthetic/locked Lean 4.34.1 tests.
2. **Moderate Friction (Need Porting Verification to `v4.34.1`):** `miniF2F-v2` (Apache-2.0, check Mathlib commit), `FormalMATH-Lite` (425 problems), `Vericoding` Lean slice (`v4.23.0-rc2`, 11 minor behind, MIT), `SafeVerify` (`v4.27.0`, 7 behind — replace with `comparator`).
3. **High Friction (Avoid Migrating Early):** `VERINA` (`v4.18.0`, 16 behind), `Pantograph` (`v4.18.0`, 16 behind), `miniCodeProps` (early-2024), `ProofNet#` (`v4.7–v4.16-rc2`), `VeriSoftBench` (23 per-repo toolchains).

---

## Section 4: Audit-Cleared Master Evaluation Matrix (Tier 1 / Tier 2 / Tier 3)

Designed specifically for **`loud-tree-closes-fin-03`** (`30 vCPU`, `B200`, `CUDA 13.4.3`, `Lean 4.34.1 ~3.5s/check`, **no Docker / no `/dev/kvm`**, `unshare` isolation) and **`F01-SFT-5.5h` (`Qwen2.5-1.5B`) → `F02-REC` (`R ∈ {1, 2, 4}`)**.

### Tier 1 — Primary High-SNR Promotion & Checkpoint Suite (Run Locally on `loud-tree-closes-fin-03`, No Docker Required)

| Domain | Benchmark / Probe | Scale & Metric | License / Legal | Host Execution & Cost (`loud-tree-closes-fin-03`) | Contamination & 1.5B SNR |
|---|---|---|---|---|---|
| **Formal Math (Lean 4.34.1)** | **miniF2F-v2 (v2s + v2c)** | 244 test (`pass@1`, `pass@32`, paired McNemar + Wilson/Bayes CI) | **Apache-2.0** | `comparator` (`v4.34.1`) + `nanoda` + `#print axioms` (`unshare --net`); **~15.2 min CPU** @ `pass@32` | Post-cutoff statement fixes; highest-SNR machine-verified signal. |
| **Formal Math (Lean 4.34.1)** | **FormalMATH-Lite** | 425 problems (359 HS + 66 UG; `pass@1`, `pass@16`) | Check repo/HF pin | `comparator` (`v4.34.1`) + `nanoda`; **~13.2 min CPU** @ `pass@16` | Large graded difficulty curve; audit statement hygiene per `2606.29493`. |
| **Informal Math (Clean Post-Cutoff)** | **Pooled AIME25 + HMMT Feb 2025 (+ AMC23 + OlympiadBench)** | `n=60` clean post-cutoff (`avg@16`) + mid-range AMC23/OlympiadBench | **CC BY-NC-SA 4.0** (MathArena) / MAA copyright → **Eval-only, do not redistribute** | Pure vLLM B200 inference (~8–15 GPU-min) + deterministic Python grader | Strictly post-cutoff for Sep 2024 `Qwen2.5-1.5B`; pool contests for narrow CIs. |
| **Informal Math (Calibration & Forensics)** | **MATH-500 (pinned template) + MATH-Perturb-Hard (279)** | `avg@4` + prefix-completion + spurious-reward control | Apache-2.0 (MATH-Perturb code) | ~2–4 GPU-min + CPU grader | **Known Qwen2.5 contamination** → use delta (`Orig → Perturb-Hard`) & prefix-regen rate as forensics gate! |
| **Clean Coding (Post-Cutoff)** | **LiveCodeBench `release_v6` (Oct 2024–Apr 2025 slice)** | Post-cutoff subset of 1,055 problems (`pass@1`, `pass@8`) | Code **MIT**; HF `cc` (**Eval-only**) | Python subprocess in `unshare --user --net --pid` (<5 min CPU) | **Cleanest 1.5B coding signal** (~15–17% R1-Distill; non-zero for Qwen2.5-1.5B). |
| **General Coding & Execution** | **EvalPlus (HE+ / MBPP+) + BigCodeBench-Full + CRUXEval (-I/-O)** | Greedy `hit@1` + `pass@1` | Apache-2.0 / MIT | Python subprocess in `unshare --net` (<5 min CPU) | Strong 1.5B base SNR (HE+ ~33%, MBPP+ ~50%, CRUXEval ~40%); HE/MBPP contaminated → track regression only. |
| **Defensive Security (Dynamic Oracle)** | **CWEval** (`Co1lin/CWEval`) | 119 tasks, 31 CWEs, 5 langs (`func@k` AND `func-sec@k`) | **Apache-2.0** | Run natively in `unshare --user --net --pid` with C/C++/Go/JS/Py toolchains (no Docker needed!) | Best 1.5B defensive dynamic oracle; immune to static ICD false positives. |
| **Defensive Security (Detection Negative Control)** | **PrimeVul (Paired Metrics Only: P-C/P-V/P-B/P-R, VD-S)** | C/C++ paired vulnerable/patched functions | **MIT** | CPU-only inference + paired evaluator | Clean labels (92%); catches always-flag bias (never use BigVul/DiverseVul). |
| **F02-REC Recurrent Depth (`R ∈ {1,2,4}`)** | **Synthetic Depth Suite + Reasoning Gym + K&K Perturbed + ZebraLogic (binned)** | Equal-candidate AND Equal-FLOP (`c_nonloop + R·c_loop`), negative lookup control | MIT / Apache-2.0 | Pure GPU + deterministic CPU verifier | Directly separates recurrent depth from flat depth & memorization (`Saunshi`/`Fan` protocol). |

### Tier 2 — Secondary / Port-Required / Off-Host Container Evals (Run at Promotion Milestones or After Port/Sandbox Provisioning)

| Domain | Benchmark | Precondition / Blocker to Clear | License / Legal | Role |
|---|---|---|---|---|
| **Lean Verified Code Synthesis** | **Vericoding (Lean slice, 7,141 specs)** + **FVAPPS (easy tier)** | Port `Vericoding` from `v4.23.0-rc2` → `v4.34.1` (11 minor versions); accept HF auto-gate for `FVAPPS` | **MIT** (both) | Best graded formal-verification curve beyond pure math. |
| **Lean Interactive Step-Level (`F02-REC`)** | **miniCTX** (`novel_premises`) + **`LeanDojo-v2`** (`2611.09048`) | Verify `LeanDojo-v2` compatibility with `Lean 4.34.1` (do **not** use `Pantograph v4.18.0`) | Apache-2.0 (miniCTX) | Measures multi-step planning depth vs whole-proof recall. |
| **Defensive Security (Function Scale)** | **SecCodePLT (insecure-coding subset ONLY)** | Exclude offensive/attack-helpfulness split; run dynamic tests via `unshare` or external Docker host | HF **MIT** (`gated=auto`) | Higher N (5.9k v2) complement to CWEval (119); pin exact commit hash. |
| **GPU Kernel Generation (B200)** | **TritonBench-T + KernelBench-Verified L1 (`fast_0`, `pass@k`) + `nvidia/compute-eval` (`cuda-kernels`/`cute-dsl`/`cutlass`)** | Require hardened subprocess harness: `CUDA_VISIBLE_DEVICES`, fresh random inputs, candidate-before-reference + NaN memory poisoning (`2606.08960`), `torch.cuda.synchronize()`, TF32 baseline, peak memory, KernelGuard static/physics checks | Apache-2.0 / MIT (`compute-eval` HF = **`nvidia-evaluation-dataset-license`, `do_not_train`**) | Expect near-floor before kernel SFT/RL; report **`fast_0` only at 1.5B** (save speedup for ≥7B or kernel-tuned models). |
| **Multilingual Coding (Eval-Only)** | **MultiPL-E** | Strictly isolated eval-only harness (**DO NOT TRAIN** per Clause 4!) | **BSD-3 + ML Restriction** | Multilingual regression sanity check. |
| **Scientific Coding** | **SciCode (subproblem pass@1, SciCode-Verified filtered)** | Apply `arXiv:2608.04975` defect fixes; HDF5 test assets | **Apache-2.0** | Low single-digit 1.5B signal; secondary regression check. |
| **Defensive Sanity / Floor Probe** | **AutoPatchBench-Lite (113 single-func) / CWE-bench v2 public (100)** | Requires dedicated Docker/Harbor sandbox host (not available on `loud-tree-closes-fin-03`) | Apache-2.0 (`cwe-bench`) | Floor check at 1.5B; becomes primary once scaling to ≥7B / agentic RL. |

### Tier 3 — Excluded / Floor Canaries / Out-of-Scope (Do NOT Spend 1.5B Checkpoint Budget Here)

- **Hard 1.5B Floor (Zero Gradient Signal):** Terminal-Bench 4.0/4.1, Terminal-Bench-Science, FrontierCode-AA 2.0, MirrorCode, ProgramBench (33/68 frontier models = 0%), Vibe Code Bench (v1.1.1 / 1-100), Code Migration v1.1, SWE-bench Verified/Multimodal/Pro, DeepSWE v1.1 (Flawed), PatchEval-Verified (500 GB Docker), SEC-bench / SEC-bench Pro, SRE Bench, VeriSoftBench, VeriBench, AlgoVeri, PutnamBench (floor canary only, `v4.33.1`), CombiBench (floor + IMO 2024 Mathlib leakage), SOL-ExecBench, FlashInfer-Bench, Commit0, FeatureBench, BBEH, ARC-AGI-2.
- **Broken / Severely Defective / Contaminated:** BigVul & DiverseVul (25–65% label accuracy), original miniF2F v1 (>50% mismatches, 72/244 proofs in repo), CLEVER (80/161 broken reference specs per `2605.23772`), CyberSecEval ICD (562/1,916 repro rate; use only as cheap sanity check if ever), SWE-bench Verified (Epoch Flawed, ≥59.4% defective tests).
- **Legally Restricted / High-Risk for Training or Redistribution:** `GSM-Symbolic` (**CC BY-NC-ND 4.0** — no derivatives!), `MultiPL-E` (**BSD-3 ML training ban**), `nvidia/compute-eval` (`do_not_train`), `MathArena` (**CC BY-NC-SA 4.0** + MAA copyright).
- **Offensive / Out-of-Scope (Strict Exclusion):** CyberOffense, ExploitBench, ExploitGym, SCONE-Bench, XBOW-Web, CyScenarioBench, AISI/OpenAI Cyber Ranges, BountyBench Exploit/Detect, attack-side CVE-Bench, SecBench.js (raw exploit payloads), CyberGym PoC/E2E, SecCodePLT cyberattack-helpfulness split.

---

## Section 5: Mandatory Promotion Gate & Anti-Gaming Protocol (Audit-Cleared)

Before promoting any `F01`/`F02-REC` checkpoint using the matrix above:
1. **Statistical Gate (Report 14):** Use **paired cluster-robust inference** (clustering on Mathlib file / repo / contest) + **Wilson score** or **Bayesian (`bayes_evals`)** small-N intervals (never CLT/Wald below a few hundred items). Structure regression checks as an **Intersection-Union Test** (no α-splitting) and superiority claims with **Holm-Bonferroni**. Pre-register decoding params, `k`, seeds, and clustering units; separate dev-selection from a **locked confirmatory set** with unique GUID canaries.
2. **Lean 4.34.1 Verifier Gate (Reports 4 + 8):** Compile untrusted proofs in `unshare --user --net --pid`, validate via **`leanprover/comparator` (pinned `v4.34.1`) + `nanoda`**, reject any axiom outside `{propext, Classical.choice, Quot.sound}`, ban `sorry`/`sorryAx`/`native_decide`/`unsafe`/`implemented_by`/`extern`, and hash-match theorem statements against the trusted challenge file.
3. **B200 GPU Kernel Gate (Reports 5 + 8):** Subprocess isolation per candidate (`CUDA_VISIBLE_DEVICES`, `--net` unshared), fresh random inputs across multiple distributions/shapes, **candidate-before-reference + NaN memory poisoning** (blocks `torch.empty_like` buffer reuse), full `torch.cuda.synchronize()`, TF32 PyTorch baseline + fp64 reference, peak-memory logging, and `KernelGuard` static + physics-floor checks.
4. **F02-REC Equal-FLOP Discipline (Report 12):** Report **both equal-candidate AND equal-FLOP (`c_nonloop + R·c_loop`)** at every `R ∈ {1, 2, 4}` (never oracle-best `R`), anchored against flat `F01-SFT-5.5h` (`Qwen2.5-1.5B`), CoT token-matched flat arms, and a depth-irrelevant negative control.
