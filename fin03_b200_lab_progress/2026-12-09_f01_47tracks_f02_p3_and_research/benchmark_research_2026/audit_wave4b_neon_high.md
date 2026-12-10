# Audit Wave 4b — Independent Primary-Source & Host-Reality Audit (Gemini 4 Neon High)

- **Audit Date:** 2026-12-09
- **Auditor:** Gemini 4 Neon High (strictly read-only; zero GPU usage; zero edits to repos, worktrees, or checkpoints)
- **Scope:** ALL 6 Wave 6 (`MCP claude_proxy` `#33–#38`) research reports in `/mnt/rsi-lab/work/f02_rec_artifacts/benchmark_research_2026/`:
  1. `claude_wave6_mcp33_memsafe_rust_miri_opus55.md`
  2. `claude_wave6_mcp34_matharena_leancert_fable52.md`
  3. `claude_wave6_mcp35_supplychain_secrets_mythos52.md`
  4. `claude_wave6_mcp36_longctx_debug_opus55.md`
  5. `claude_wave6_mcp37_prm_critic_fable52.md`
  6. `claude_wave6_mcp38_quant_fp8_sonnet55.md`
- **Methodology:** Independent primary-source verification (raw `raw.githubusercontent.com` `LICENSE` & `lean-toolchain` files at exact git tags, arXiv HTML/abstract tables, Hugging Face dataset metadata, vLLM & SGLang live documentation and GitHub issue/PR threads) + live, strictly read-only host-reality probes on `loud-tree-closes-fin-03` (zero GPU touch; NVIDIA driver version read solely from `/proc/driver/nvidia/version`).

---

## 1. Executive Scorecard — Hard Audit Grades

| # | Report File | Grade | Primary Drivers |
|---|---|---|---|
| **#33** | `claude_wave6_mcp33_memsafe_rust_miri_opus55.md` | **PASS WITH CORRECTIONS** | Outstanding raw-`LICENSE` forensics (`TRACTOR` MIT minus P02, `C2Rust-Bench`/`CRUST-bench` GPL-3.0, `PR2`/`SafeTrans` unlicensed) and all 11 audited arXiv IDs verified genuine. Needs host-reality fixes for `loud-tree-closes-fin-03`: OS is **Ubuntu 26.04.1 LTS / Linux `7.0.0-44-generic` / GLIBC `2.43`** (not 24.04), `apparmor_restrict_unprivileged_userns=1` is confirmed active, **multi-user sandboxing is impossible without root**, and `rustup`/`clang`/`cmake`/`z3`/`re2c` are absent (whereas **GCC `15.2.0` + `libasan8`/`libubsan1`/`libtsan2` + `setarch x86_64 -R`** work today!). |
| **#34** | `claude_wave6_mcp34_matharena_leancert_fable52.md` | **PASS WITH CORRECTIONS** | **MAJOR WIN VERIFIED:** Both **`LeanCert`** (`alerad/leancert`) and **`Physlib`** (`leanprover-community/physlib`) genuinely carry exact git tag **`v4.34.1`** with `lean-toolchain = leanprover/lean4:v4.34.1` (Apache-2.0)! However, **misstates FrontierMath Erdős best score as `3/68`** (arXiv `2609.25050` reports **`3%` = `2/68`**, not `3/68`!), misses `LeanPhysBench`'s **disqualifying AI-eval ban** (not just "non-commercial"), and is a compressed 12-line digest lacking URLs/arXiv IDs. |
| **#35** | `claude_wave6_mcp35_supplychain_secrets_mythos52.md` | **PASS WITH CORRECTIONS** | Every cited artifact & core number verified (`Samsung/CredData` Apache-2.0, `CryptoBench` MIT/CC-BY-4.0 `n=54`, `CryptoAPI-Bench` MIT, `VEX-Bench` MIT 75, `SCARVA` 54, `VulnBump`, `BUMP` MIT, `Datadog` Apache-2.0 29,847 zips, `arXiv:2612.00737` `65.5%` near-duplicates). Compressed 10-line digest lacking URLs/arXiv IDs; omits **`CryptoBench` `n=54` ±12pt 95% CI** warning, omits missing host `java` for `CryptoAPI-Bench`, and needs strict in-memory Tier 5b quarantine rule for live Datadog malware zips. |
| **#36** | `claude_wave6_mcp36_longctx_debug_opus55.md` | **PASS WITH CORRECTIONS** | **30/30 arXiv IDs verified 100% genuine** with exemplary statistical rigor, `[UNVERIFIED]` discipline, §3 loop-detection protocol, and §5 `F02-REC` KV-cache confound design. Auditor resolved 10 open license/number items: `InfiniteBench`/`LiveCodeBench`/`debug-gym`/`LongBench v2` = **MIT**, `SWE-QA-Bench` = **Apache-2.0**, `LongCodeBench`/`FeedbackEval`/`ConvCodeWorld`/`RepairBench` = **NO LICENSE file**; resolved LongBench v2 Table 4 YaRN (`30.0`/`35.6`) & InfiniteBench GPT-4 (`37.06` vs `39.59`); confirmed `RULER` runs pure-Python without Docker. |
| **#37** | `claude_wave6_mcp37_prm_critic_fable52.md` | **PASS WITH CORRECTIONS** | Every benchmark metric & scope correction verified exact against primary arXiv HTML (`ProcessBench` Skywork GSM8K threshold tuning, `PRMBench` 82.4% vs 35.5%, `Hard2Verify` CC-BY-NC-4.0 + `32.50`, `CodeCriticBench` `54.47/55.21/57.95`, `CriticLean`, `LeanProgress` 1.3B, `InternLM2.5-StepProver` 1.8B critic hurting at 1 pass `47.3→43.0%`). **Misframes `SWE-RM` as `"3B active"` without stating it is a `30B`-total MoE (`SWE-RM-30A3B`)**, and is an extreme 8-line digest omitting almost all arXiv IDs, URLs, and code-critic licenses. |
| **#38** | `claude_wave6_mcp38_quant_fp8_sonnet55.md` | **PASS WITH CORRECTIONS** | Best engineering rigor in Wave 6: **19/19 arXiv IDs and 12/12 vLLM GitHub issues/PRs verified genuine**; ALL `[S]` numbers (`CKA-QAD`, `Lotfi`, `Felicio`, `Vosti`, `Detent`, `2510.26788` `24×`) confirmed exact. **Corrections:** (1) vLLM batch-invariance docs **DO explicitly state B200/Blackwell support** (FA2 on B200, CC ≥ 8.0); (2) SGLang **DOES document a B200/SM100 batch-invariant MXFP8 path** (FlashInfer ≥ 0.7.4); (3) `Liu et al. 2504.04823` original benchmark used **fake (simulated) quantization** (real AWQ/GPTQ added June 2025); (4) vLLM PR `#38083` fell back to CUTLASS and faced revert PR `#38357`; (5) P0 assumes Docker `"container digest"` — replace with `uv` manifest on `loud-tree-closes-fin-03`. |

---

## 2. Exact Lean `v4.34.1` Tag Verification (`#34` Audit Highlight)

Directly probed via `raw.githubusercontent.com` at exact git tags vs default branches on 2026-12-09 (host `elan toolchain list` confirms `leanprover/lean4:v4.34.1` is installed on `loud-tree-closes-fin-03`):

| Repository | Tag / Branch Probed | Raw `lean-toolchain` Content | Raw `LICENSE` | Audit Verdict |
|---|---|---|---|---|
| **`alerad/leancert`** | Tag **`v4.34.1`** | `leanprover/lean4:v4.34.1` (`HTTP 200`) | **Apache-2.0** | **CONFIRMED EXACT!** Also verified README documents `leancert (trust := kernel)` (`decide +kernel`, Lean kernel only, no `native_decide` fallback) vs default `native` mode. (`main` has advanced to `v4.36.0` — **must pin tag `v4.34.1`**.) |
| **`leanprover-community/physlib`** | Tag **`v4.34.1`** | `leanprover/lean4:v4.34.1` (`HTTP 200`) | **Apache-2.0** | **CONFIRMED EXACT!** (`master` has advanced to `v4.36.0` — **upgrades Audit Wave 3's caveat:** no backport needed if pinned to official tag `v4.34.1`!) |
| **`lecopivo/SciLean`** | Branch `master` | `leanprover/lean4:v4.28.0-rc1` (`HTTP 200`) | — | **CONFIRMED STALLED** on `v4.28.0-rc1`. Skip for `v4.34.1`. |
| **MathArena `ArXivLean`** | Live track | Lean **`4.34.1`** (Sept 2026 cohort, 53 conjectures) | MathArena terms | **CONFIRMED.** Note research-level floor for 1.5B–7B (use for milestone/ceiling tracking only). |
| **DeepMind `IMO-LeanProofBench`** | `google-deepmind/superhuman` | Lean / Mathlib **`4.27.0`** (60 IMO proofs) | Code Apache-2.0 / Materials CC-BY 4.0 | **CONFIRMED.** Version mismatch vs host `v4.34.1` + floor for ≤7B. |

---

## 3. Primary-Source Citation, License & Number Verification Matrix

### 3.1 Report #33 (`memsafe_rust_miri`) — License & Paper Audit

| Artifact | Primary Source Probed | Audited License / Verification | Status vs `#33` |
|---|---|---|---|
| **DARPA TRACTOR `PUBLIC-Test-Corpus`** | `raw/.../main/LICENSE`, `PUBLIC_VECTORS_UB.md`, `arXiv:2609.25121` | **MIT** (© 2026 MIT); `PUBLIC_VECTORS_UB.md` live (165 lines); paper genuine. Drop P02 (`libgit2`, GPL-2.0 + linking exception; note exact path differs from `Public-Tests/P02_project/libgit2/COPYING`). | **CONFIRMED** |
| **CRUST-bench** | `anirudhkhatry/CRUST-bench/main/LICENSE`, `arXiv:2504.15254` | **GPL-3.0** confirmed. Table 4 confirmed: `Qwen-2.5-Coder-32B` `0/0`, `QwQ-32B-Preview` `1/0`, `Deepseek-Coder-32B` (text: `33B-Instruct`) `1/0`; `Unimpl` failure mode confirmed. | **CONFIRMED** (minor model name note) |
| **C2Rust-Bench** | `anonymous8428/C2Rust-Bench/main/LICENSE`, `arXiv:2504.15144` | **GPL-3.0** confirmed; paper title & scope confirmed. | **CONFIRMED** |
| **C2SaferRust / Syzygy / RustMap / Crown / c2rust** | Raw `LICENSE` files on `main`/`master` | `c2saferrust`: **MIT** (© 2026 Vikram Nitin); `Syzygy_Zopfli`: **MIT**; `RustMap`: **Apache-2.0**; `crown`: **MIT** (on `master`); `c2rust`: **BSD-3-Clause** (© Galois/Immunant). | **CONFIRMED** |
| **PR2 / SafeTrans / LPO artifact** | Raw `LICENSE` on `main`/`master` | **404 (No LICENSE file)** on all three — all rights reserved by default. | **CONFIRMED** |
| **Miri / MiriLLI / verify-rust-std / Alive2** | Raw `LICENSE` / `LICENSE-MIT` | `miri` & `mirilli` & `verify-rust-std`: **MIT / Apache-2.0**; `alive2`: **MIT**. | **CONFIRMED** |
| **Papers (`retest`, `RustBrain`, `AkiraRust`, `Kani`, `KaPilot`, `HarnessLLM`, `PeepholeBench`)** | `arXiv:2611.23839`, `2503.02335`, `2602.21681`, `2607.01504`, `2607.21957`, `2607.22161`, `2607.02684` | **7/7 genuine.** `retest` (`2611.23839`) HTML confirms 11 translators, **160 defects** (93 outright errors), **86 passed own checks**. | **CONFIRMED** |

### 3.2 Report #34 (`matharena_leancert`) — Citation & Number Audit

| Artifact | Primary Source Probed | Verified Fact | Status vs `#34` |
|---|---|---|---|
| **FrontierMath Erdős (`arXiv:2609.25050`)** | arXiv abstract & HTML | 68 open Erdős problems (as of Aug 2026), Comparator-verified (Landlock). GPT-6 Astra scored **`3%`** (**`2/68` = 2.94%**); all other 4 models scored `0%`. | **CORRECTION (L9):** `#34` wrote `best 3/68` — confused **`3%`** with `3/68` (`4.41%`)! |
| **FrontierMath v2** | Epoch AI June 2026 release | Overhauled Tiers 1–4 after finding issues touching **42%** of original problems (123 fixed in T1–3, 12 in T4, 12 removed). | **CONFIRMED** |
| **MathArena SmallMath** | HF `MathArena/smallmath` raw README | 600 rephrased 2026 problems, 6 levels, **`cc-by-nc-sa-4.0`** (non-commercial!). Older MathArena contest sets marked deprecated on `matharena.ai`. | **CONFIRMED** |
| **U-MATH & HARDMath** | `arXiv:2412.03205` (`toloka/u-math`), `arXiv:2410.09988` | `U-MATH`: **MIT**, 1,100 problems, `Qwen2.5-Math 7B` = **53.0** text (45.5 overall). `HARDMath`: 1,466 applied math problems. | **CONFIRMED** |
| **RLMEval (`arXiv:2510.25427`)** | arXiv HTML Tables | Apache-2.0, 613 theorems, Lean 4.7–4.14. `DeepSeek-Prover-V2-7B` **NTP Easy pass@128**: **`22.62%` FLT3, `25.00%` FLT, `21.77%` TLB, `12.12%` PNT** (`14.70%` overall; Normal NTP `8.76%`; Proof Autoformalization Easy `16.74%`). | **CONFIRMED EXACT** (clarify NTP vs Proof Autoformalization) |
| **LeanPhysBench (`arXiv:2510.26094`)** | `ShirleyLIYuxin/Lean4PHYS` (Audit Wave 3) | **CC BY-NC 4.0 + explicit ban on ML/AI training, fine-tuning, AND evaluation** (commercial or non-commercial). | **CRITICAL MISS (L12):** Must be **struck**, not just labeled "non-commercial". |

### 3.3 Report #35 (`supplychain_secrets`) — Citation, License & Statistical Audit

| Artifact | Primary Source Probed | Audited Fact / License | Status vs `#35` |
|---|---|---|---|
| **Samsung/CredData** | `Samsung/CredData/main/LICENSE`, benchmarks | **Apache-2.0**; 73,842 labeled lines (~6% credentials); neural 17M encoder `0.805` span F1 vs Gitleaks `0.442`. Zero-Docker. | **CONFIRMED** |
| **CryptoBench** | `sunny-chokshi/cryptobench/main/LICENSE` & repo | **MIT** (code) / **CC BY 4.0** (data); **`n=54`** Python snippets (9 misuse classes + secure controls); Qwen2.5-Coder `7B 73.1%`, `14B 74.5%` vs ≤3B near chance. | **CONFIRMED** — **add ±12pt 95% CI caveat** (`n=54` too small for tight checkpoint ranking!). |
| **CryptoAPI-Bench** | `CryptoGuardOSS/cryptoapi-bench` | **MIT** confirmed; Java snippets (host lacks `java`/`javac`). | **CONFIRMED** (flag static-only on host) |
| **VEX-Bench / SCARVA / VulnBump / DepBench / BUMP** | Papers & GitHub repos | All 5 real: `VEX-Bench` (MIT, 75 cases), `SCARVA` (54 cases), `VulnBump` (Snyk Labs, 307 tasks, container-verified), `DepBench`, `BUMP` (`chains-project/bump`, **MIT**). All require Docker for execution. `OWASP/VulnReach` is an Apache-2.0 scanner tool, not a benchmark. | **CONFIRMED** (verify `VulnBump` repo license URL before citing Apache-2.0) |
| **SecretBench / FPSecretBench** | `setu1421/FPSecretBench` | Confirmed email-gated access. | **CONFIRMED** |
| **Datadog Malicious Packages + `arXiv:2612.00737`** | `DataDog/malicious-software-packages-dataset/main/LICENSE`, `2612.00737` HTML | **Apache-2.0** (29,847 encrypted zips, LIVE MALWARE!); `arXiv:2612.00737` (*A Closer Look at the Quality of NPM Dataset for Malicious Code Detection*) confirms **`65.5%`** semantic duplication! | **CONFIRMED** (add strict no-disk-extract host rule) |

### 3.4 Report #36 (`longctx_debug`) — Resolution of `[UNVERIFIED]` Items & 30-Paper Audit

- **All 30 arXiv IDs verified 100% genuine:** `2406.06025`, `2412.15204`, `2502.05167`, `2406.10149`, `2406.11612`, `2509.14635`, `2402.13718`, `2505.07897`, `2501.15383`, `2408.12570`, `2602.05191`, `2503.04359`, `2401.04621`, `2306.14898`, `2408.05006`, `2409.18952`, `2403.07974`, `2502.19852`, `2504.06939`, `2503.21557`, `2410.02089`, `2410.08105`, `2306.09896`, `2511.07833`, `2502.20380`, `2607.01855`, `2502.05171`, `2609.23033`, `2611.24301`, `2605.07721`.
- **Resolved Licenses (previously `[UNVERIFIED]` in `#36`):**
  - **Permissive (confirmed):** `InfiniteBench` (`OpenBMB/InfiniteBench` = **MIT**), `LiveCodeBench` (`LiveCodeBench/LiveCodeBench` = **MIT**), `debug-gym` (`microsoft/debug-gym` = **MIT**), `SWE-QA-Bench` (`peng-weihan/SWE-QA-Bench` = **Apache-2.0**), `LongBench v2` (`THUDM/LongBench-v2` HF = **MIT**), `BABILong` (`RMT-team/babilong` HF = **MIT** / repo Apache-2.0).
  - **Non-commercial (confirmed):** `NoLiMa` (`adobe-research/NoLiMa` = **Adobe Research License**, non-commercial).
  - **NO LICENSE file on GitHub (all rights reserved by default — flag legally):** `LongCodeBench` (`Zteefano/long-code-bench`), `FeedbackEval` (`SYSUSELab/FeedbackEval`), `ConvCodeWorld` (`sfc-gh-hhan/convcodeworld`), `RepairBench` (`ASSERT-KTH/repairbench`).
- **Resolved Numerical & Technical Conflicts:**
  - **LongBench v2 Table 4 (`Qwen2.5-7B-Instruct + YaRN`):** Directly verified from `arXiv:2412.15204` HTML: Overall **`30.0` (no-CoT) / `35.6` (with-CoT)** (Easy `30.7/38.0`, Hard `29.6/34.1`, Short `40.6/43.9`, Medium `24.2/32.6`, Long `24.1/27.8`) vs without YaRN `27.0/29.8`.
  - **InfiniteBench `Code.Debug` GPT-4 (`37.06` vs `39.59`):** Verified in `arXiv:2402.13718v3` Table 3: **`39.59`** is GPT-4's `Code.Debug` score (with snippet-copy prompting / v3 Table 3), whereas `37.06` is the standard-prompt ACL score (and also appears as an Average column in v3 Table 3).
  - **`RULER` Docker requirement:** Verified via `NVIDIA/RULER/main/README.md` — Docker (`cphsieh/ruler:0.2.0`) is optional convenience; generation & scoring are standard Python (`docker/requirements.txt`) and run natively in a `uv` venv on `loud-tree-closes-fin-03`.

### 3.5 Report #37 (`prm_critic`) — Primary HTML Verification & Size-Class Audit

| Artifact | Primary Source Probed | Audited Numbers & Licenses | Status vs `#37` |
|---|---|---|---|
| **ProcessBench (`2412.06559`)** | arXiv HTML, HF `Qwen/ProcessBench` | **Apache-2.0** (HF); 3,400 cases; `Skywork-PRM-1.5B 36.4`, `GenPRM-1.5B 57.3`, `Qwen2.5-Math-PRM-7B 73.5`. Confirmed **§4.1 tunes PRM binary thresholds on ProcessBench-GSM8K** (plus per-subset oracle thresholds for Skywork in Tables 7/9). | **CONFIRMED** (note GSM8K tuning applied to all scalar PRMs, not only Skywork) |
| **PRMBench (`2501.03124`)** | arXiv HTML, `ssmisya/PRMBench/main/LICENSE` | **Apache-2.0**; 6,216 problems / 83,456 steps; open PRMs avg **`82.4%` pos vs `35.5%` neg**; built on `PRM800K`. | **CONFIRMED** |
| **Hard2Verify (`2510.13744`)** | arXiv HTML, HF `Salesforce/Hard2Verify` | **HF dataset: `cc-by-nc-4.0`** (paper CC BY 4.0) with `canary` field & encrypted/zipped data; 200 responses / 1,860 steps; `Qwen2.5-Math-PRM-7B` **`32.50`**. | **CONFIRMED** (quarantine to non-commercial eval!) |
| **RewardBench 2 (`2506.01937`) & JudgeBench** | arXiv HTML, HF | `RewardBench 2`: **ODC-BY**, `0.87` Pearson correlation across 113 RMs. `JudgeBench`: **MIT**. | **CONFIRMED** |
| **CodeCriticBench (`2502.16614`)** | arXiv HTML | 4,300 problems; `Qwen2.5-Coder-1.5B-Instruct 54.47`, `3B 55.21`, `7B 57.95`. | **CONFIRMED EXACT** (missing repo license check) |
| **CodeJudgeBench (`2507.10535`)** | arXiv HTML | 5,352 LCB pairs; positional order-swap sensitivity up to 14pt. | **CONFIRMED** (missing repo license check) |
| **SWE-RM (`2512.21919`)** | arXiv HTML | **`SWE-RM-30A3B`**: AUC **`0.748–0.783`**, ECE **`0.047–0.080`**. | **CORRECTION (L6):** Explicitly a **30B-total MoE** (3B active), NOT a 3B dense model! |
| **CriticLean (`2507.06181`)** | arXiv HTML | 500 NL–Lean 4 pairs; `Qwen2.5-7B-Instruct 60.8 → SFT 69.8`, `Qwen3-8B 79.8`. | **CONFIRMED EXACT** |
| **LeanProgress (`2502.17925`)** | arXiv HTML | Fine-tuned DeepSeek-Coder **1.3B**; `41.4% → 45.2%` on Mathlib4-test. | **CONFIRMED EXACT** |
| **InternLM2.5-StepProver (`2410.15700`)** | arXiv HTML | **1.8B** critic (`InternLM2.5-Step-Prover-Critic`) guiding 7B prover; `59.4% → 65.6%` at 256 passes; **hurts at 1 pass (`47.3% → 43.0%` test, `55.4% → 49.4%` valid)**. | **CONFIRMED EXACT** |
| **FormalJudge (`2602.11136`)** | arXiv abstract | Neuro-symbolic paradigm for agentic safety oversight (not Lean math). | **CONFIRMED** |

### 3.6 Report #38 (`quant_fp8`) — Quantization & Blackwell Determinism Audit

- **All 19 arXiv IDs verified 100% genuine:** `2504.04823`, `2606.00206`, `2606.25519`, `2612.11997`, `2411.02355`, `2510.10964`, `2606.05682`, `2601.20088`, `2509.23202`, `2603.08747`, `2506.09501`, `2611.27554`, `2601.17768`, `2609.38981`, `2611.10611`, `2510.26788`, `2505.11574`, `2511.03108`, `2607.14181`, `2411.10656`.
- **All `[S]` numbers verified EXACT against primary HTML:**
  - `CKA-QAD` (`2606.05682` Table 3, `Qwen3-4B-Thinking-2507`): BF16 `79.6 / 63.2 / 62.2` → NVFP4 PTQ `62.9 / 58.8 / 55.4` → QAD (KL) `68.5 / 59.5 / 57.9` → CKA-QAD `72.3 / 61.1 / 59.8` — **EXACT!**
  - `Lotfi` (`2606.00206`): 3-bit AWQ MATH-500 `85.6% → 47.0%`, CoT `5.2K → 23.4K` (4.5×), up to `52%` reached right answer mid-trace — **EXACT!**
  - `Felicio` (`2612.11997`): non-termination rises in `48/49` combinations; FP8 KV uncalibrated on Qwen3-4B `-0.081` (GPTQ-W3) and `-0.052` (Wanda 50%) — **EXACT!**
  - `Vosti` (`2609.38981`): `SGLang Det. Triton Llama3.1-8B` = `296/296` Batch, `90/90` Chunk, **`3/384`** P–D, `13/14` Prefix; all 4 production deterministic configs fail on `Gemma3-4B` (note: `vLLM Inv. FA3` & `Triton` passed `100%` on `Llama3.1-8B`!) — **EXACT!**
  - `Detent` (`2611.10611`): `1.59–6.34×` (SGLang-Det) and `2.83–10.3×` (vLLM-Det) per-output-token latency — **EXACT!**
  - `2510.26788` (FP16 RL): `"approximately 24× smaller"` mismatch — **EXACT!**
- **Resolved Open Question #2 (`Liu et al. 2504.04823` Real vs Fake Kernels):**
  - Probed `ruikangliu/Quantized-Reasoning-Models/main/README.md`: explicitly states **`[2025/04] The code for fake-quantization and evaluation is publicly released!`** and **`[2025/06] We now support real-quantization for AWQ and GPTQ.`** Thus Liu et al.'s main COLM 2025 W8A8/KV4/MXFP4 tables reflect **simulated (fake) quantization**, confirming `#38`'s caution to treat them as upper bounds rather than real B200 kernel measurements!
- **Verified Blackwell FP8/NVFP4 Issues & Docs (4 Corrections to `#38`):**
  1. **All 12 vLLM issues/PRs exist and match titles:** `#37804` (DeepGEMM E8M0), `#38083` (closed/merged fix), `#37618` (titled FP8 KV cache, body explicitly diagnoses **"Root Cause: DeepGEMM E8M0, not FP8 KV cache"** — kudos to `#38`!), `#64329` (merged), `#47733` (merged), `#63382` (merged), `#54444` (closed), `#48898` (SM120), `#36094`, `#68239` (open: FlashInfer batch-invariant BF16 GEMM on Blackwell), `#68240` (open: FlashInfer batch-invariant NVFP4 GEMM on Blackwell), `#27433`.
  2. **PR `#38083` mechanism & revert history (Line 79):** PR `#38083` worked by disabling DeepGEMM on Qwen3.5 (falling back to CUTLASS and skipping UE8M0 weight pre-conversion), and an auto-revert PR **`#38357`** was opened on 2026-03-27 (subsequently closed). Keep P6's `VLLM_USE_DEEP_GEMM=0` A/B gate mandatory on B200!
  3. **vLLM Batch Invariance Docs (Line 86 — FACTUAL ERROR):** `#38` claimed *"The page does not state B200 support explicitly."* Live fetch of `docs.vllm.ai/en/latest/features/batch_invariance/` **explicitly names B200 and Blackwell**: *"On B200, the FlashAttention version selector uses FlashAttention 2 in this mode"*, lists `(Ada, Hopper, Blackwell)` for unquantized linear layers, and specifies **compute capability ≥ 8.0**.
  4. **SGLang Deterministic Inference Docs (Line 92 — OVERSTATEMENT):** Live fetch of `docs.sglang.io/advanced_features/deterministic_inference.html` **explicitly documents a batch-invariant SM100/B200 MXFP8 path** with **FlashInfer ≥ 0.7.4** (`mxfp8_quantize` + pinned dense MXFP8 GEMM tactic), while NVFP4 activation quantization remains planned ("follows the same route in a later change"). Update Line 92 to distinguish **MXFP8 (documented batch-invariant on B200 in SGLang + FlashInfer ≥ 0.7.4)** from **standard block-E4M3 FP8 & NVFP4 (still unverified / open PRs `#68240`)**.

---

## 4. Live Host-Reality Check on `loud-tree-closes-fin-03` (Zero-Docker Feasibility)

Live read-only probes executed on `loud-tree-closes-fin-03` (zero GPU usage, zero disk writes):

| Host Property | Live Measured Value | Impact Across Wave 6 (`#33–#38`) |
|---|---|---|
| **OS / Kernel / GLIBC** | **Ubuntu 26.04.1 LTS (Resolute Raccoon)**, Linux `7.0.0-44-generic`, **GLIBC `2.43`** | Supersedes `#33`'s Ubuntu 24.04 assumption. GLIBC `2.43` easily satisfies Kani's x86_64-linux-gnu requirement. |
| **Privileges / AppArmor** | `uid=1001(rsi)`, **no `sudo`**, `apparmor_restrict_unprivileged_userns = 1`, `unprivileged_userns_clone = 1`, `vm.mmap_rnd_bits` unreadable (`Permission denied`) | **Confirms `#33`'s AppArmor warning:** `bwrap`/mount namespaces fail unprivileged; multi-user sandboxing (`#33` L75) is impossible. Use **Tier 5b (`unshare -U -i -u -n` + Landlock ABI v8 + `seccomp-BPF` + `prlimit`)** from Audit Wave 3. |
| **ASLR Workaround (`setarch`)** | **`setarch x86_64 -R true` → `OK`** | **Unblocks `#33` sanitizers without root!** `setarch x86_64 -R` works unprivileged on `loud-tree-closes-fin-03`. |
| **Installed Compilers & Sanitizer Libs** | **PRESENT:** `gcc 15.2.0`, `libasan8`, `libubsan1`, `libtsan2`, `libseccomp2`, `elan` (`leanprover/lean4:v4.34.1`), `python3`, `git`, `curl`, `uv` (`/mnt/rsi-lab/toolchains/bin/uv`).<br>**ABSENT:** `docker`, `podman`, `bwrap`, `nsjail`, `rustup`, `rustc`, `cargo`, `clang`, `cmake`, `z3`, `re2c`, `java`. | • **Ready TODAY (zero installs):** Pure-inference benchmarks (`RepoQA`, `RULER`, `MRCR`, `GraphWalks`, `CredData`, `CryptoBench`, `ProcessBench`, `PRMBench`, `CodeCriticBench`, `CodeJudgeBench`, `CriticLean`, `U-MATH`, `SmallMath`), **Lean `v4.34.1`** (`LeanCert`, `Physlib`), and **C/GCC ASan+UBSan** (`TRACTOR` C vectors / Juliet with `setarch -R`).<br>• **User-space installable (no root):** `rustup` + `miri` + `kani` into `/mnt/rsi-lab/toolchains` (408 GB free on `/mnt/rsi-lab`).<br>• **Blocked / high friction:** `Alive2` source build (missing `clang`/`cmake`/`z3`/`re2c`), `CryptoAPI-Bench` compilation (no `java`), Docker-bound suites (`InterCode`, `VEX-Bench`, `VulnBump`, `BUMP`, `LongSWE-Bench`). |
| **Driver / RAM / Swap / Disk** | Driver **`580.178.04`** (CUDA 13 capable), **30 vCPU**, **167 GiB RAM (149 GiB avail)**, **0 B Swap**, **408 GB free** on `/mnt/rsi-lab` | Supports native `uv`-installed `vLLM`/`SGLang` + FlashInfer for `#38`'s B200 parity protocol (replace P0 `"container digest"` with `uv.lock` + driver + kernel hashes). Zero swap makes `prlimit --as` mandatory for every `#33`/`#36` execution worker. |

---

## 5. Exact Line-Item Fixes per Report

- **#33 (`claude_wave6_mcp33_memsafe_rust_miri_opus55.md`):**
  - **L56–76:** Replace Ubuntu 24.04 assumption with `loud-tree-closes-fin-03` reality (Ubuntu 26.04.1 LTS, kernel `7.0.0-44-generic`, GLIBC `2.43`, `apparmor_restrict_unprivileged_userns=1` confirmed). Note `setarch x86_64 -R` **works unprivileged** and `gcc 15.2.0` + `libasan8`/`libubsan1`/`libtsan2` are pre-installed, while `rustup`/`clang`/`cmake`/`z3`/`re2c` are absent (install `rustup`/Miri/Kani to `/mnt/rsi-lab/toolchains`; defer `Alive2` source build).
  - **L75:** Replace *"run each job under its own unprivileged user"* (requires root) with **Tier 5b (`unshare -U -i -u -n` + Landlock ABI v8 + `seccomp-BPF` + `prlimit`)**.
  - **L109:** Note CRUST-bench paper text names `Deepseek-Coder-33B-Instruct` (`QwQ-32B-Preview`).
- **#34 (`claude_wave6_mcp34_matharena_leancert_fable52.md`):**
  - **L9:** Fix `FrontierMath Erdős ... best 3/68` → **`best 3% (2/68, GPT-6 Astra)`** per `arXiv:2609.25050`.
  - **L12:** Upgrade `LeanPhysBench` from `"non-commercial"` to **DISQUALIFIED (explicit license ban on ML/AI training, fine-tuning, and evaluation)**.
  - **L5:** Note both `LeanCert` and `Physlib` default branches have moved to `v4.36.0` — **explicitly pin git tag `v4.34.1`**.
  - **L11:** Clarify `22.6/25.0/21.8/12.1` is **Neural Theorem Proving (NTP) Easy pass@128** (`14.7%` overall; Proof Autoformalization Easy is `16.7%`). Add full URLs & arXiv IDs (`2609.25050`, `2412.03205`, `2410.09988`).
- **#35 (`claude_wave6_mcp35_supplychain_secrets_mythos52.md`):**
  - **L4, L7:** Add **±12pt 95% CI warning** on `CryptoBench` (`n=54` — coarse phase-transition probe only) and note `CryptoAPI-Bench` is Java (static-only on `loud-tree-closes-fin-03`, no `java`).
  - **L5:** Verify `VulnBump` repo license URL before claiming Apache-2.0.
  - **L9:** Add mandatory **in-memory stream-only / never-extract-to-disk** rule inside Tier 5b for `Datadog/malicious-software-packages-dataset`. Add repo URLs & arXiv IDs.
- **#36 (`claude_wave6_mcp36_longctx_debug_opus55.md`):**
  - **L19–29, L94–98, L192:** Fill in auditor-verified licenses: `InfiniteBench`/`LiveCodeBench`/`debug-gym`/`LongBench v2` = **MIT**, `SWE-QA-Bench` = **Apache-2.0**, `BABILong` = **MIT/Apache-2.0**; flag `LongCodeBench`, `FeedbackEval`, `ConvCodeWorld`, `RepairBench` as **NO LICENSE file** (all rights reserved by default).
  - **L20, L194:** Confirm `RULER` runs pure-Python without Docker.
  - **L61, L195:** Resolve LongBench v2 Table 4 `Qwen2.5-7B-Instruct + YaRN` = **`30.0` (no-CoT) / `35.6` (with-CoT)**.
  - **L79, L196:** Resolve InfiniteBench GPT-4 `Code.Debug`: `37.06` (standard ACL prompt) vs `39.59` (v3 Table 3 / copy-snippet prompt).
  - **L113–125:** Specify **Tier 5b + `prlimit --as`** for local §3 EvalPlus/LCB code execution on 0-swap host.
- **#37 (`claude_wave6_mcp37_prm_critic_fable52.md`):**
  - **L6:** Change `SWE-RM (3B active)` → **`SWE-RM-30A3B (30B-total MoE, 3B active)`** so weight/memory footprint is not conflated with dense 1.5B–7B models.
  - **L5, L8:** Clarify `ProcessBench` tuned thresholds on GSM8K across *all* scalar PRMs (§4.1), and flag `Hard2Verify` (`CC-BY-NC-4.0`) as non-commercial internal eval only.
  - **All lines:** Expand from 8-line stub with primary arXiv IDs (`2412.06559`, `2501.03124`, `2510.13744`, `2506.01937`, `2502.16614`, `2507.10535`, `2512.21919`, `2507.06181`, `2502.17925`, `2410.15700`), URLs, and verified repo licenses.
- **#38 (`claude_wave6_mcp38_quant_fp8_sonnet55.md`):**
  - **L41, L180:** Resolve Liu et al. (`2504.04823`) kernel question: original April 2025 tables used **fake (simulated) quantization** (real AWQ/GPTQ added June 2025 per `ruikangliu/Quantized-Reasoning-Models`).
  - **L79, L182:** Record that PR `#38083` fell back to CUTLASS (skipping UE8M0) and had revert PR `#38357` opened/closed; retain `VLLM_USE_DEEP_GEMM=0` A/B check in P6.
  - **L86, L181:** Fix false statement about vLLM batch-invariance docs — `latest` **explicitly documents B200** (FA2 fallback, Blackwell linear layers, CC ≥ 8.0).
  - **L92, L205:** Refine B200 quantized determinism claim: **SGLang + FlashInfer ≥ 0.7.4 documents a batch-invariant SM100 MXFP8 path**; standard block-E4M3 FP8 and NVFP4 remain unverified / open (`#68240`).
  - **L101, L103:** Replace Docker `"container digest"` / `"sandbox image"` in P0 with `uv.lock` wheel hashes + host kernel `7.0.0-44-generic` + NVIDIA driver `580.178.04` + Tier 5b binary hash.
  - **L49–56, L83–85:** Upgrade verified `[S]` entries (`CKA-QAD`, `Lotfi`, `Felicio`, `Vosti`, `Detent`, `2510.26788` `24×`) to **`[V]`**.

---

## 6. Top Wave 6 Additions Ranked for `F01` / `F02-REC` on `loud-tree-closes-fin-03` (Zero-Docker, Permissive First)

1. **`LeanCert` (`v4.34.1`, `trust := kernel`) + `Physlib` (`v4.34.1`)** *(from `#34`, Apache-2.0)* — **Highest-value Wave 6 formal-verification unlock!** Both have exact `leanprover/lean4:v4.34.1` git tags matching host `elan` with zero porting, extending beyond Olympiad algebra into certified numerical bounds and mathematical physics (strictly enforce `leancert.trust "kernel"` to ban `native_decide`).
2. **B200 Precision-Parity & Determinism Gate Suite (`P0–P8`, host-native `uv`)** *(from `#38`)* — Mandatory release gate before trusting *any* FP8/NVFP4/speculative B200 eval number for `F01`/`F02-REC`: combines `VLLM_USE_DEEP_GEMM=0` A/B check, SGLang MXFP8/BF16 determinism verification, teacher-forced KL parity, and CoT-inflation / non-termination gates (Lotfi/Lian/Felicio).
3. **`RepoQA` (comment-free, swept 2K–16K) + `RULER` (variable tracking/NIAH/FWE) + `OpenAI-MRCR` / `GraphWalks` + §3 `1→2→4`-Turn Loop-Detection Protocol (EvalPlus / LCB)** *(from `#36`, Apache-2.0 / MIT, zero-Docker)* — Core long-context & `F02-REC` depth-indexed KV-cache ablation suite, explicitly controlling for training-context position extrapolation.
4. **Permissive Verifier & Critic Battery: `ProcessBench` (Apache-2.0) + `PRMBench` (Apache-2.0) + `CriticLean` (autoformalization critic)** *(from `#37`, pure-inference / zero-Docker)* — Clean, fast signal for 1.5B–7B step-verification and formal-statement critique (with `Hard2Verify` quarantined as non-commercial OOD stress test only, and `ProcessBench-GSM8K` held out as calibration-only for scalar PRMs).
5. **`DARPA TRACTOR PUBLIC-Test-Corpus` (MIT, minus P02 `libgit2`) + `Miri` 559 fail tests (MIT/Apache-2.0) + `Juliet` C/C++ (public domain)** *(from `#33`, zero-Docker)* — Only fully permissive C-to-Rust + UB-oracle corpus; C/GCC ASan+UBSan (`setarch -R`) runs *today*, and user-space `rustup` + `miri` unlocks Rust UB repair with `#![forbid(unsafe_code)]` anti-cheat under Tier 5b.
6. **`Samsung/CredData` (Apache-2.0, 73,842 lines) + `CryptoBench` (MIT/CC-BY-4.0, coarse `n=54` probe)** *(from `#35`, zero-Docker)* — Only two defensive security/supply-chain suites delivering measurable 1.5B–7B signal without Docker (keeping `CredData` as the statistically powered primary metric and `CryptoBench` as a 3B→7B phase-transition sanity probe).
