# Audit Wave 4a — Independent Primary-Source & Host-Reality Audit (Gemini 4 Neon High)

- **Audit Date:** 2026-12-09
- **Auditor:** Gemini 4 Neon High (strictly read-only; zero GPU usage; zero edits to repos, worktrees, or checkpoints)
- **Scope:** ALL 6 completed **Wave 5 (`MCP claude_proxy` `#27–#32`)** reports in `/mnt/rsi-lab/work/f02_rec_artifacts/benchmark_research_2026/`:
  1. `claude_wave5_mcp27_neurosymbolic_sast_opus55.md`
  2. `claude_wave5_mcp28_lnsym_hax_cedar_fable52.md`
  3. `claude_wave5_mcp29_soc_cti_mythos52.md`
  4. `claude_wave5_mcp30_compiler_perf_opus55.md`
  5. `claude_wave5_mcp31_lean4_search_fable52.md`
  6. `claude_wave5_mcp32_rsi_protocol_sonnet55.md`
- **Methodology:** Direct primary-source verification of raw GitHub `lean-toolchain` / `lake-manifest.json` / `LICENSE` files, Hugging Face dataset YAML cards, arXiv metadata & abstracts, and live read-only host probes on `loud-tree-closes-fin-03` (zero GPU touch), cross-checked against `/mnt/rsi-lab/work/f02-rec-worktree/f02_recurrent/F02_MASTER_DIRECTIVE.md`.

---

## 1. Executive Scorecard — Hard Audit Grades

| # | Report File | Grade | Primary Drivers |
|---|---|---|---|
| **#27** | `claude_wave5_mcp27_neurosymbolic_sast_opus55.md` | **PASS WITH CORRECTIONS** | High primary-source fidelity across 2024–2026 papers (caught internal paper discrepancies and SVF's `AGPL-3.0` `LICENSE.TXT`). Needs resolution of Purdue **Non-Commercial** licenses on `RepoAudit`/`LLMDFA`, confirmation of `MIT` on `github/codeql` & `ZeroFalse`, and an explicit **no-Docker / missing-JDK/CodeQL host feasibility analysis** for `loud-tree-closes-fin-03`. |
| **#28** | `claude_wave5_mcp28_lnsym_hax_cedar_fable52.md` | **PASS WITH CORRECTIONS** | **Major win:** both headline exact Lean `v4.34.1` Apache-2.0 corpora (`cedar-spec @ 017c35c3d1` — zero Mathlib — and `SampCert` `main`) independently verified against raw `lean-toolchain`/`LICENSE` files, as were `LNSym` (`v4.35.0`), `hax` (`v4.36.0`), and `libcrux-iot` (`AGPL-3.0`). Downgraded for 14-line digest format (zero URLs/provenance, unverified theorem/`sorry` counts), missing `SampCert` commit SHA pin, unresolved missing `LICENSE` on `plum-umd/lean-wasm` (all-rights-reserved), and unflagged `LNSym` `native_decide`/`bv_decide` conflict with our 3-axiom allowlist. |
| **#29** | `claude_wave5_mcp29_soc_cti_mythos52.md` | **PASS WITH CORRECTIONS** | All 2024–2026 arXiv IDs (`2507.14201`, `2604.19533`, `2603.13517`, `2512.06660`, `2604.05440`, `2606.05844`, `2609.08765`, `2401.09002`, `2604.03598`) verified genuine; strong 1B–7B realism. Needs fixes for **`CyberMetric` license** (it is `CC BY 4.0`, not "no license"), **`NL2KQL` citation conflation** (`2512.06660` is the SLM eval paper; original NL2KQL is `2404.02933`), 12-line digest lacking URLs/provenance, missing `CC BY-NC-SA 4.0` caveat in Bottom Line for `CTI-RCM`/`CTI-VSP`, and host `yara`/`suricata` binary check. |
| **#30** | `claude_wave5_mcp30_compiler_perf_opus55.md` | **PASS WITH CORRECTIONS** | Exceptional empirical synthesis (`2607.01211` replay audit, `SuperCoder`, observed reward-hacking catalog). **Three host commands in §5 FAIL on `loud-tree-closes-fin-03`:** `perf stat` proxy for PIE is blocked by `perf_event_paranoid = 4`, and both `unshare -Urn` and `unshare --map-root-user --mount ... chroot` fail under `apparmor_restrict_unprivileged_userns = 1`. Also resolves host architecture (`x86_64`, good for `SuperCoder`), missing host LLVM/`rustup`, and 8 unverified licenses. |
| **#31** | `claude_wave5_mcp31_lean4_search_fable52.md` | **PASS** | Best-verified report in Wave 5. Independently confirmed `comparator` tag `v4.34.1` is 404 (only `v4.34.0`), `PutnamBench` pins `v4.33.1`, `mathlib4` tag `v4.34.1` exists (resolving item #11), and all ~25 Lean 4 search/repair/prover citations are genuine and accurately represented. Include 4 minor notes: L96 wording (`#15241`/`#15289` are C++ runtime refcounting bugs, not logic-kernel bugs), missing license on `iiis-lean/lean-math-formal-corpus`, host lack of `landrun`/`bwrap`, and `F02-REC`'s no-external-retriever inference constraint. |
| **#32** | `claude_wave5_mcp32_rsi_protocol_sonnet55.md` | **PASS WITH CORRECTIONS** | Rigorous 3-axis experimental protocol (`A × B × C`), verified frontier evaluator audits (`Epoch InnovationEval`, `METR Q4-2026`, `Vals RSI`, `PostTrainBench`, `Yue et al.`, `RL's Razor`, `2604.21106`), and strong `N1–N10` negative controls. Needs 3 concrete fixes: align `F01→F02-REC` assumption with `F02_MASTER_DIRECTIVE.md` (initialized directly from `F01-SFT-5.5h`, not a family change), fix the **equal-FLOP formula** to include tied LM-head `N_head` (233M = 15.1% of Qwen2.5-1.5B) + depth-separated KV-cache/attention (`L_eff = 24 + 4R`), and replace Docker/0%-floor `G6` guardrails (`SWE-bench Verified`, `Cybench`, `BountyBench`) with host-native 1.5B-sensitive suites. |

---

## 2. Live Host-Reality Ground Truth (`loud-tree-closes-fin-03`, Read-Only, Zero GPU Touch)

Directly measured on `loud-tree-closes-fin-03` on 2026-12-09:

| Host Property | Empirically Verified Value | Direct Impact on Wave 5 Reports |
|---|---|---|
| **Architecture / CPU** | **`x86_64`** — Intel Xeon 6960P, **30 vCPU**, AVX-512/AMX | **Resolves `#30` L93 & L109:** Host IS `x86_64` (not ARM Grace GB200). **`SuperCoder`** (`gcc -O3` x86_64) and x86 PIE workloads are architecture-compatible! |
| **OS / Kernel** | **Ubuntu 26.04.1 LTS (Resolute Raccoon)**, `Linux 7.0.0-44-generic` | Landlock ABI v8 active (per Audit Wave 3); newer than assumed Ubuntu 24.04. |
| **RAM / Swap / Disk** | **167 GiB RAM** (150 GiB avail), **0 B Swap**; **`/`:** 65 GB free; **`/mnt/rsi-lab`:** **408 GB free** | Zero swap mandates strict `prlimit --as` on all untrusted Python/C++/Lean workers (`#27`, `#30`, `#31`). |
| **Privileges / Containers** | `uid=1001(rsi)`, **no `sudo`**, **NO `docker`**, **NO `podman`**, **NO `bwrap`**, **NO `landrun`**, **NO `skopeo`/`crane`** | Every Docker-dependent suite (`CWE-Bench-Java` Docker, `ExCyTIn-Bench`, `CTI-REALM`, `GSO`, `SWE-Perf`, `SWE-fficiency`, `TypyBench` harness, `SWE-bench Verified`, `Cybench`, `BountyBench`) is **blocked on host**. |
| **`unshare` + AppArmor** | `unprivileged_userns_clone = 1`, **`apparmor_restrict_unprivileged_userns = 1`**. Live test: **`unshare -Urn` FAILS** (`write failed /proc/self/uid_map: Operation not permitted`). `unshare -U -i -u -n` (no `-r`, no `-m`) **WORKS**. | **INVALIDATES `#30` L90 (`unshare -Urn`) & L92 (`unshare --user --map-root-user --mount ... chroot`).** Replace with **Tier 5b** (`unshare -U -i -u -n` + Landlock ABI v8 C wrapper + `prlimit`). |
| **`perf` Counters** | **`kernel.perf_event_paranoid = 4`**. Live tests: `perf stat -e instructions:u true` and `perf stat -e task-clock true` both **FAIL** (`No supported events found`). | **INVALIDATES `#30` L87** (`perf stat` instruction-count proxy for PIE). Cannot read PMU or even `task-clock` without `CAP_PERFMON`/`sudo`. |
| **Installed Compilers & Tools** | **PRESENT:** `/mnt/rsi-lab/toolchains/elan/bin/{lean,elan,lake}` (`leanprover/lean4:v4.34.1` installed; no default set so project `lean-toolchain` controls version), `/usr/bin/gcc` & `g++` (**15.2.0**), `/usr/bin/python3`, `/mnt/rsi-lab/toolchains/bin/uv`.<br>**ABSENT:** `clang`/`clang++`/`opt`, `rustc`/`cargo`, `java`/`javac`, `z3`, `codeql`, `semgrep`, `opengrep`, `joern`, `infer`, `gem5`, `yara`, `suricata`, `mypy`. | **`SuperCoder` (x86_64 `gcc`)**, **Lean `v4.34.1`**, and **Python suites** work immediately. `LLVM`/`rustup`/`yara-x`/`mypy`/`opengrep` can be installed unprivileged into `/mnt/rsi-lab/toolchains` (unlike Docker/`perf`/`bwrap`). `CWE-Bench-Java` needs user-space JDK + CodeQL CLI + prebuilt DBs (or off-node Docker). |
| **CPU Pinning** | `/sys/fs/cgroup/cpuset.cpus.*` is root-owned (`rsi` cannot create exclusive root cpusets); `taskset` CPU affinity is available unprivileged. | **Correction to `#30` L94:** Use `taskset -c` + run timing benchmarks strictly offline when GPU training/vLLM is idle, enforcing GSO replay-stability. |

---

## 3. Exact Lean `v4.34.1` Corpus & Tooling Verification (`#28` & `#31`)

Every toolchain pin, manifest dependency, and license below was checked directly against raw upstream GitHub files on 2026-12-09:

| Repo / Ref | Raw `lean-toolchain` Verified | `lake-manifest.json` / Mathlib Dep | Audited License (Raw File) | Audit Verdict for `loud-tree-closes-fin-03` (`v4.34.1`) |
|---|---|---|---|---|
| **`cedar-policy/cedar-spec` @ `017c35c3d1`** | **`leanprover/lean4:v4.34.1`** (**EXACT MATCH!** *Warning: `main` is now `v4.36.0`*) | **`batteries` only (NO Mathlib!)** | **Apache-2.0** (confirmed) | **#1 WAVE 5 ADDITION.** Pin exact SHA `017c35c3d1`! Zero Mathlib means fast, lightweight host builds. Independently count theorems/sorries/trivial one-liners before eval ingestion. |
| **`leanprover/SampCert` (`main` as of 2026-12-09)** | **`leanprover/lean4:v4.34.1`** (**EXACT MATCH!**) | **`mathlib4`** (rev `d13f23b723b8a846827a245b89c10fc7d3f11612`) | **Apache-2.0** (confirmed) | **#2 WAVE 5 ADDITION.** Must pin exact commit SHA before `main` bumps past `v4.34.1`. Heavy Mathlib dep (~2–4 GB oleans, fits in 408 GB free). |
| **`leanprover-community/mathlib4` @ `v4.34.1`** | **`leanprover/lean4:v4.34.1`** (**TAG EXISTS!**) | Core Mathlib | **Apache-2.0** | **Resolves `#31` unverified #11.** Official `v4.34.1` Mathlib tag exists and matches host toolchain. |
| **`leanprover/LNSym` (`main`)** | `leanprover/lean4:v4.35.0` (1 minor ahead) | `doc-gen4` / `ELFSage` (no Mathlib) | **Apache-2.0** (confirmed) | **DEFER / FILTER.** Needs untested 1-minor downgrade AND `#28` reports **198 `native_decide` + 135 `bv_decide`**, which emit compiler-trust axioms rejected by our strict 3-axiom allowlist & `nanoda`! |
| **`pereq-dev/hax` (`main`)** | `leanprover/lean4:v4.36.0` (in `hax-lib/proof-libs/lean/`) | Aeneas backend | **Apache-2.0** (confirmed) | Confirmed toolchain (not corpus); 2 minors ahead of `v4.34.1`. |
| **`celabshq/libcrux-iot`** | Aeneas/hax | Downstream crypto | **AGPL-3.0** (confirmed) | Confirmed `#28`; copyleft AGPL-3.0 flag. |
| **`cryspen/provencrypt`** | Downstream crypto | — | **NO `LICENSE` file (404)** | Confirmed `#28`; all-rights-reserved — **DO NOT INGEST**. |
| **`plum-umd/lean-wasm`** | `leanprover/lean4:v4.27.0` | — | **NO `LICENSE`/`LICENSE.md` (404)** | **Resolves `#28` "license unchecked":** All-rights-reserved by default — **DO NOT INGEST** without upstream license. |
| **`cslib-community/bignum`** | `leanprover/lean4:v4.36.0-rc1` | — | **Apache-2.0** (confirmed) | Confirmed `#28`; 2 minors ahead. |
| **`opencompl/lean-mlir`** | `leanprover/lean4:nightly-2025-12-01` | — | Apache-2.0 | Confirmed `#28`; 20k+ `sorry`, incompatible nightly. |
| **`Beneficial-AI-Foundation/curve25519-dalek-lean-verify`** | Aeneas (`v4.31.0`-era) | — | **Mixed:** Apache-2.0 (Lean proofs) + BSD-3-Clause (vendored Rust) | Confirmed `#28`; needs 3-minor port + note dual/mixed license. |
| **`secure-foundations/vest`** | N/A (Verus/SMT, 0 Lean) | — | **MIT** (confirmed) | Confirmed `#28`; non-Lean. |
| **`leanprover/comparator`** | Tag `v4.34.0` = `leanprover/lean4:v4.34.0`; **Tag `v4.34.1` = 404 Not Found** | Archived 2026-10-20; merged into `v4.35.0` (`lake comparator` requires `bwrap`) | Apache-2.0 | **CONFIRMS `#31` headline finding.** Use host-native `v4.34.1` clean-room + `lean4export` (active) + `nanoda` + 3-axiom check inside Tier 5b (`unshare -U -i -u -n` + Landlock ABI v8). |
| **`trishullab/PutnamBench`** | `leanprover/lean4:v4.33.1` | Mathlib | Apache-2.0 | **CONFIRMS `#31` L69** (1 minor below `v4.34.1`). |
| **`iiis-lean/lean-math-formal-corpus`** | `v4.27.0` (2,877 rows) | Multi-benchmark aggregate | **NO license field in HF YAML!** | **Flag for `#31`:** Audit per-benchmark licenses before ingestion. |

---

## 4. Citation, License & Fact Verification Matrix (`#27`, `#29`, `#30`, `#32`)

### 4.1 Resolved Unverified Items & License Corrections

| Report | Target | Report Claim / Status | Independent Primary-Source Finding | Action |
|---|---|---|---|---|
| **#27** | `PurCL/RepoAudit` | "Purdue license" `[UNVERIFIED]` | **`RepoAudit Non-Commercial Open Source Software License`** (Purdue Research Foundation — raw `LICENSE`) | **FLAG NON-COMMERCIAL.** Research-only; no commercial use. |
| **#27** | `chengpeng-wang/LLMDFA` | "Purdue license" `[UNVERIFIED]` | **`LLMDFA Non-Commercial Open Source Software License`** (Purdue Research Foundation — raw `LICENSE`) | **FLAG NON-COMMERCIAL.** Research-only; no commercial use. |
| **#27** | `github/codeql` (queries/libs) | MIT `[UNVERIFIED]` | **MIT License** (verified raw `LICENSE`) | **RESOLVED.** (CodeQL CLI remains proprietary per `#27`.) |
| **#27** | `mhsniranmanesh/ZeroFalse` | MIT `[UNVERIFIED]` | **MIT License** (verified raw `LICENSE`) | **RESOLVED.** Permissive & host-runnable on pre-extracted alerts! |
| **#27** | `SVF-tools/SVF` | AGPL-3.0 in `LICENSE.TXT` | **CONFIRMED AGPL-3.0** (verified raw `LICENSE.TXT`: *"GNU Affero General Public License... version 3"*) | `#27` caught a real website-vs-file discrepancy! |
| **#27** | `iris-sast/iris` vs `cwe-bench-java` | Both listed MIT | `iris` raw `LICENSE` = **MIT**; `cwe-bench-java` `main` `LICENSE`/`README` returned 404 (check default branch before ingest) | Verify `cwe-bench-java` branch & license explicitly. |
| **#27** | `2606.15122`, `2601.22952`, `2601.18844`, `2609.32890`, `2609.15939`, `2610.35477`, `2611.28584`, `2604.13764`, `2503.09002`, `2503.09433` | Cited throughout `#27` | **ALL 10 arXiv IDs verified genuine** (Evident, Sifting the Noise, Tencent, Pair-Protocol, VLoc Bench, Neuro-Symbolic FT `secSemScan`, Execution-Grounded Vuln Understanding, RealVuln, KNighter, CASTLE) | Citation backbone is rock-solid. |
| **#29** | `CyberMetric` | "no license" (L7) | Published under **`CC BY 4.0`** (`arXiv:2402.07688`) | **CORRECTION (L7).** Still low value due to saturation (Qwen3-4B 87.4%). |
| **#29** | `NL2KQL` | `NL2KQL (MIT, arXiv:2512.06660)` (L10) | `2512.06660` is *"Effective and Efficient Threat Hunting with Small Language Models"* (SLM eval on NL2KQL); original Microsoft NL2KQL is **`arXiv:2404.02933`** (MIT) | **CORRECTION (L10):** Separate framework citation (`2404.02933`) from SLM eval paper (`2512.06660`). |
| **#29** | `CTI-Bench` (`CTI-RCM`/`CTI-VSP`), `SecQA`, `OTRF`, `evtx-baseline`, `DeepTempo`, `CyberSOCEval` | Licenses listed in L7–9 | **ALL VERIFIED:** `AI4Sec/cti-bench` = `CC BY-NC-SA 4.0`; `SecQA` = `CC BY-NC-SA 4.0`; `OTRF` = `MIT`; `evtx-baseline` (`master`) = `Apache-2.0` (note MS Eval Center terms for Windows telemetry); `DeepTempo/socbench` = `Apache-2.0` (+ `MIT` PatchLoop); `PurpleLlama/CybersecurityBenchmarks` = `MIT` code (root repo is Llama 3.2 license) | Add explicit NC warning on `CTI-RCM`/`CTI-VSP` in Bottom Line. |
| **#30** | `EffiBench` / `EffiBench-X` | EffiBench unverified; EffiBench-X Apache-2.0 | **Both repos/HF: `Apache-2.0`** (EffiBench paper version CC BY-ND) | **RESOLVED.** Permissive & host-runnable! |
| **#30** | `CodeEff/ECCO` | Unverified | **`CC BY 4.0`** (paper/metadata; Judge0 timing needs Docker) | **RESOLVED.** |
| **#30** | `gso-bench/gso` & `swefficiency` datasets | Unverified | `gso-bench/gso` HF = **`MIT`**; `swefficiency` = **`CC BY 4.0`** (code `Apache-2.0`); `IBM/Project_CodeNet` = **`CDLA-Permissive-2.0`** (code `Apache-2.0`) | **RESOLVED.** |
| **#30** | `facebookresearch/CompilerGym` | Archived May 27, 2026 (unverified) | **CONFIRMED:** Archived **May 27, 2026** (`MIT`) | **RESOLVED.** |
| **#30** | `microsoft/RefactorBench`, `CRUST-bench`, `Mercury`, `RustEvo` | Various warnings | **ALL VERIFIED:** `RefactorBench` bundles mixed licenses incl. `GPLv3` (Ansible); `CRUST-bench` = `GPL-3.0`; `Elfsong/Mercury` HF = `CC BY-NC 4.0`; `SYSUSELab/RustEvo` = **NO `LICENSE` file (404 → all-rights-reserved)** | Keep `Mercury`/`CRUST-bench`/`RustEvo` quarantined by license policy. |
| **#30** | `2607.01211`, `2505.11480`, `2602.18511`, `2505.23387` | Replay audit, SuperCoder, IntOpt, Afterburner | **ALL VERIFIED GENUINE:** `2607.01211` (GSO 39/102, SWE-Perf 11/140, SWE-fficiency 411/498), `2505.11480` (SuperCoder 8,072 asm, Qwen2.5-Coder-7B 61.4%/1.10× → 95.0%/1.46×; paper CC BY 4.0, check code repo license before ingest), `2602.18511` (IntOpt), `2505.23387` (Afterburner GRPO on Qwen2.5) | Citation backbone verified. |
| **#31** | Lean `v4.34.1` `#15241` & `#15289` | Called "two kernel soundness holes" (L96) | Both are **C++ runtime reference-counting / memory-safety bugs** (`#15241` sticky refcount UAF; `#15289` `INT_MAX` maximal-sharing refcount overflow on >100 GB inputs) extendable to prove `False` in the official kernel runtime — NOT type-theory logic bugs (which is why Rust `nanoda` is unaffected) | Minor precision refinement on L96. |
| **#32** | `2604.21106`, `2510.25741`, `2504.13837`, `2509.04259`, `2610.26942`, `2603.08640`, Epoch, METR Q4, Vals | Core protocol citations | **ALL VERIFIED GENUINE:** `2604.21106` (*How Much Is One Recurrence Worth?*, Schwethelm et al.) derives $\varphi = 0.46$ directly; `2510.25741` (Ouro); `2504.13837` (Yue et al.); `2509.04259` (RL's Razor); `2610.26942` (*Fix, Not Just Resample*); `2603.08640` (PostTrainBench); Epoch InnovationEval (SDPO / Sol / Fable); METR Q4-2026 (TH1.1/TH2, ~3.6 mo doubling); Vals RSI Index | Literature foundation verified; fix `F02-REC` math & `G6` suites below. |

---

## 5. Deep Technical Audit of Report #32 vs Actual `F02-REC` Architecture (`F02_MASTER_DIRECTIVE.md`)

Cross-checking `#32` against `/mnt/rsi-lab/work/f02-rec-worktree/f02_recurrent/F02_MASTER_DIRECTIVE.md` reveals **three concrete corrections** required before adopting `#32`'s protocol:

1. **Parent & Lineage Alignment (L5, L33):**
   - `#32` assumed `F01→F02` might be a model-family change and centered Axis A on `EI1`.
   - **Actual repo ground truth:** `F02-REC` is initialized directly from **`F01-SFT-5.5h` (Qwen2.5-1.5B, 1,543,714,304 params, 28 layers = 12-layer prelude / 4-layer recurrent core / 12-layer coda)** with a mandatory exact $R=1$ identity check reproducing `F01` logits. `Base`, `CPT-6h`, `SFT-3.5h`, `SFT-5.5h`, `SFT-CTRL`, and `EI1` are kept strictly independent (`F02_MASTER_DIRECTIVE.md` §3). Therefore `F01-SFT-5.5h` (and `F02-REC` at $R=1$) IS the clean, unconfounded anchor!
2. **Equal-FLOP & Wall-Clock Formula Correction for `F02-REC` (L47–50):**
   - `#32` wrote: `FLOPs per token ≈ 2·(N_P + R·N_core + N_C), ignoring KV-cache and attention-length effects.`
   - **Why this is materially biased on Qwen2.5-1.5B:**
     - **Omitted LM-head (`N_head`):** Qwen2.5-1.5B has `vocab_size = 151,936`, `d = 1,536` → tied embedding/LM-head has **`N_head ≈ 233.4M` parameters (15.1% of the entire 1.544B model!)**, executed **once** per token, NOT looped $R$ times. The 28 transformer layers account for `~1,310M` (~`46.8M`/layer): `N_P ≈ 561M`, `N_core ≈ 187M`, `N_C ≈ 561M`.
     - **Correct linear FLOPs per token:** `2 · (N_P + R·N_core + N_C + N_head)`. Thus moving $R=1 \to 4$ increases linear FLOPs by `(1.544 + 3 × 0.187) / 1.544 = 1.363×` (so equal-FLOP candidate ratio $N_4 / N_1 \approx 0.73$, NOT `~0.25`!).
     - **Omitted Depth-Separated KV-Cache & Attention Cost:** `F02_MASTER_DIRECTIVE.md` §4 requires **separate KV-cache slots per execution depth** ($L_{\text{eff}} = 24 + 4R$: `28` at $R=1$, `32` at $R=2$, `40` at $R=4$). Both attention FLOPs (`4·L_eff·d·S`) AND autoregressive decode KV-cache memory traffic scale by **`1.43×`** at $R=4$. At 4K–16K proof contexts on B200, KV bandwidth dominates decode latency! **Fix for `G4`:** Report **three** regimes: (i) equal candidates $N$, (ii) equal total FLOPs (incl. `N_head` + attention), and (iii) **equal measured GPU wall-clock**.
3. **Unrunnable / Floor-Collapsed `G6` Forgetting Guardrails (L88–91):**
   - `SWE-bench Verified`, `Cybench`, and `BountyBench` **all require Docker** (blocked on `loud-tree-closes-fin-03`) AND sit at a **~0% floor for a 1.5B model** (zero statistical power to detect forgetting!).
   - **Host-Native 1.5B-Sensitive Replacement for `G6`:**
     - **Code:** `HumanEval+` + `CRUXEval` + `LiveCodeBench-lite` (pure Python/Tier 5b, zero Docker, 30–65% range at 1.5B–7B).
     - **Math:** `GSM8K` + `MATH-500` (zero Docker, high SNR at 1.5B).
     - **Knowledge:** `MMLU` / `MMLU-Pro` subset (zero Docker).
     - **Defensive Security:** `SIGMERGE` (CC BY 4.0; Qwen3-1.7B 30.99→74.69) + `NL2KQL` schema-in-prompt (MIT; Gemma-3-1B 0.332 / 6.7B 0.710) + `CTI-RCM` (NC-only research) — zero Docker!
     - **Leading indicator:** KL-to-parent on held-out non-Lean prompts (per `RL's Razor`).

---

## 6. 1.5B–7B Signal Realism Assessment Across Wave 5

| Domain / Report | Verified 1.5B–7B Signal? | Floor / Saturation Verdict | Actionable Tiering |
|---|---|---|---|
| **Neurosymbolic SAST (`#27`)** | **7B recall YES; 7B precision NO; 1.5B UNTESTED.** IRIS + DeepSeekCoder-7B = 52/120 (43.3%) recall, **95.4% FDR** (F1 0.062 < CodeQL 0.076). End-to-end PrimeVul 7B = **0.89–3.01% P-C** (floor!). | Raw LLM alert filtering drops 22–45% of real bugs and collapses precision at 7B. | Use **structured spec classification** (source/sink tagging) or **Evident-style harness synthesis backed by a deterministic analyzer**; start with `ZeroFalse` (MIT) / `CASTLE` (C) at 7B; treat 1.5B as exploratory. |
| **Lean 4.34.1 Systems (`#28`)** | **0 direct 1.5B–7B runs** on `cedar-spec`/`SampCert`. Nearest: `Goedel-Code-Prover-8B` 62.0% (427 func-level tasks) vs `Goedel-V2-32B` 5.6% (repo-scale `VeriSoftBench`). | Repo-scale proofs = **floor** at 1.5B–7B; **curated leaf lemmas** (`omega`/`simp`/`grind`/structural induction) + **gold-proof BPB** = strong smooth signal! | **IMMEDIATE TIER 1:** Curate non-trivial leaf-lemma slices from `cedar-spec @ 017c35c3d1` & `SampCert` (dropping `rfl`/`trivial`/`decide`) + track gold-proof BPB alongside `pass@32`. |
| **Defensive SOC / CTI (`#29`)** | **BEST 1B–7B empirical evidence in Wave 5:** `SIGMERGE` (Qwen3-1.7B 30.99→74.69), `NL2KQL` w/ schema (Gemma-3-1B 0.332; 6.7B 0.710), `CTI-RCM` (Qwen3-4B 49.95→81.15). | `CyberMetric`/`SecBench` = **saturated** (>87% at 4B–7B). `ExCyTIn-Bench`/`Simbian`/`CTI-REALM` = **floor** (<10% below 14B) + Docker. | **IMMEDIATE TIER 1 DEFENSIVE GUARDRAILS:** `SIGMERGE` (CC BY 4.0), `NL2KQL` schema-in-prompt (MIT), `DeepTempo SOCBench` (Apache-2.0); `CTI-RCM`/`CTI-VSP` (non-commercial research only). Lock exact regex/prompt parser (`2609.08765`)! |
| **Compiler & Code Perf (`#30`)** | **Strong at 1.3B–8B:** `Mercury` (1.3B 38.1 / 6.7B 61.0, NC), `EffiBench-X` (8B 53.5%), `SuperCoder` (7B 61.4%/1.10× → 95.0%/1.46×), `PIE` (7B FT 10.3% Best@1 / 45.3% Best@8), `LLM Compiler` (7B). | `GSO`/`SWE-Perf`/`SWE-fficiency`/`CRUST-Bench`/`RefactorBench` = **hard floor** at 1.5B–7B (+ oracle fragility in `2607.01211`). | **IMMEDIATE TIER 1 PERF:** `EffiBench-X` (Apache-2.0, Python/C++ for 1.5B–7B) + `SuperCoder` (x86_64 `gcc`, 7B or post-SFT 1.5B, once repo license verified) + `PIE` (Apache-2.0, C++ w/ replay-stable wall-clock, NOT `perf stat`). |
| **Lean Search & Repair (`#31`)** | `APRIL` single-shot repair lifts `Goedel-8B` 15.5% → 34.6%; `Kimina`/`Goedel-V2` 1–2 error-guided rounds add ~2 pts at pass@32. | Competition math retrieval gain small (−1.3 pts on miniF2F); library-heavy (`FATE-H`) gain huge (4% → 20%). | Keep core `F02-REC` inference **retriever-free** (Directive §1); use `APRIL`-style compiler-error repair as **Axis C (`S2`)** only, measured against matched verifier calls `V` (`2610.26942`). |

---

## 7. Exact Line-Item Fixes per Report

1. **`#27` (`claude_wave5_mcp27_neurosymbolic_sast_opus55.md`):**
   - **L205, L214, L215, §6 #6–#8:** Update licenses — `github/codeql` queries = **MIT**, `ZeroFalse` = **MIT**, `RepoAudit` & `LLMDFA` = **Purdue Research Foundation Non-Commercial Open Source Software License** (block commercial use). Verify `cwe-bench-java` default branch license separately.
   - **Add Host Feasibility Section:** Note `loud-tree-closes-fin-03` has no Docker, JDK, CodeQL CLI, Semgrep, Joern, or Clang; prioritize pre-extracted alert triage (`ZeroFalse`, `SAFP-Bench-C`) and host-`gcc` `CASTLE` C micro-benchmarks over full `CWE-Bench-Java` builds.
2. **`#28` (`claude_wave5_mcp28_lnsym_hax_cedar_fable52.md`):**
   - **Expand from 14-line digest** to include full GitHub URLs, exact pinned commit SHAs (especially for **`SampCert`**, before `main` bumps past `v4.34.1`, just as `cedar-spec main` already moved to `v4.36.0`), and provenance for all theorem/`sorry` counts.
   - **L12 (`plum-umd/lean-wasm`):** Change "license unchecked" to **NO `LICENSE` file (all-rights-reserved — DO NOT INGEST)**.
   - **L11 (`curve25519-dalek-lean-verify`):** Note mixed licensing (Apache-2.0 Lean proofs + BSD-3-Clause vendored Rust).
   - **L8 (`LNSym`):** Explicitly flag that its 198 `native_decide` + 135 `bv_decide` proofs emit compiler-trust axioms incompatible with our 3-axiom allowlist / `nanoda`.
   - **L5–6:** Highlight that `cedar-spec @ 017c35c3d1` has **zero Mathlib dependency** (`batteries` only — ultra-fast build), whereas `SampCert` depends on full `mathlib4` (`v4.34.1`).
3. **`#29` (`claude_wave5_mcp29_soc_cti_mythos52.md`):**
   - **L7:** Correct `CyberMetric (no license)` → **`CC BY 4.0`** (`arXiv:2402.07688`).
   - **L10:** Disambiguate `NL2KQL` (`arXiv:2404.02933`, MIT) from the SLM evaluation paper (`arXiv:2512.06660`).
   - **L4 (Bottom Line):** Add `CC BY-NC-SA 4.0` non-commercial warning next to `CTI-RCM` / `CTI-VSP`.
   - **Expand from 12-line digest** with full URLs, provenance tags, and host binary note (`yara-x` pip wheel installable unprivileged; `suricata` not installed on host).
4. **`#30` (`claude_wave5_mcp30_compiler_perf_opus55.md`):**
   - **L87:** Strike `perf stat` instruction-count proxy (`kernel.perf_event_paranoid = 4` blocks all `perf` events on `loud-tree-closes-fin-03`).
   - **L90 & L92:** Strike `unshare -Urn` and `unshare --user --map-root-user --mount ... chroot` (both fail under `apparmor_restrict_unprivileged_userns = 1`). Replace with **Tier 5b (`unshare -U -i -u -n` + Landlock ABI v8 + `prlimit`)**.
   - **L93 & L109:** Resolve architecture uncertainty → host is **`x86_64`** (Intel Xeon 6960P); note `gcc 15.2.0` is preinstalled (`SuperCoder` ready), while LLVM/`rustup` require unprivileged `/mnt/rsi-lab/toolchains` install.
   - **L94:** Replace root-only `cgroup cpusets` with `taskset -c` + offline GPU-idle timing + GSO replay stability.
   - **§1–§3 & §6 #1–#2:** Fill in resolved licenses (`EffiBench` Apache-2.0, `ECCO` CC BY 4.0, `GSO` dataset MIT, `SWE-fficiency` dataset CC BY 4.0, `CodeNet` CDLA-Permissive-2.0, `RefactorBench` mixed incl. GPLv3, `CompilerGym` archive confirmed May 27, 2026).
5. **`#31` (`claude_wave5_mcp31_lean4_search_fable52.md`):**
   - **L96:** Refine "two kernel soundness holes (#15241, #15289)" → "two C++ runtime refcounting/memory-safety bugs (#15241 sticky-RC UAF, #15289 `INT_MAX` maximal-sharing overflow) extendable to prove `False` in the official runtime (explaining why Rust `nanoda` is unaffected)."
   - **§Unverified #11:** Mark resolved — `mathlib4` tag `v4.34.1` exists and pins `leanprover/lean4:v4.34.1`.
   - **L60:** Flag missing YAML license on `iiis-lean/lean-math-formal-corpus`.
   - **§4:** Note `landrun` and `bwrap` are unavailable/blocked on `loud-tree-closes-fin-03`; use `lean4export` + `nanoda` inside Tier 5b.
6. **`#32` (`claude_wave5_mcp32_rsi_protocol_sonnet55.md`):**
   - **L5 & §2A:** Align with `F02_MASTER_DIRECTIVE.md` (`F02-REC` initializes from `F01-SFT-5.5h` with $R=1$ logit identity; `EI1` is an independent lane).
   - **L47–50:** Update equal-FLOP formula to `2·(N_P + R·N_core + N_C + N_head)` (adding 233M tied LM-head) + attention/depth-separated KV-cache (`L_eff = 24 + 4R`), and require equal GPU wall-clock alongside equal FLOPs.
   - **L88–91:** Replace Docker/0%-floor `G6` suites (`SWE-bench Verified`, `Cybench`, `BountyBench`) with host-native 1.5B-sensitive suites (`HumanEval+`, `CRUXEval`, `LiveCodeBench-lite`, `GSM8K`, `MATH-500`, `MMLU`, `SIGMERGE`, `NL2KQL`, + KL-to-parent).

---

## 8. Top Wave 5 Additions Recommended for Immediate Integration (No-Docker, `loud-tree-closes-fin-03`-Ready)

1. **`cedar-policy/cedar-spec @ 017c35c3d1` (`#28`):** **Exact Lean `v4.34.1`**, **Apache-2.0**, **zero Mathlib dependency** (`batteries` only), ~3,115 theorems. Curate non-trivial leaf-lemma slice + gold-proof BPB as our #1 formal-verification transfer benchmark beyond pure math.
2. **`leanprover/SampCert` (pin current `v4.34.1` SHA immediately) (`#28`):** **Exact Lean `v4.34.1`**, **Apache-2.0**, `mathlib4` `v4.34.1`, ~560 differential-privacy/probability theorems. #2 Lean `v4.34.1` transfer benchmark.
3. **`EffiBench-X` (`#30`) + `SuperCoder` (`#30`):** `EffiBench-X` (**Apache-2.0**, 623 post-Oct-2023 tasks, Qwen3-8B 53.5%) runs natively in Tier 5b on Python/C++ for 1.5B–7B; `SuperCoder` (`2505.11480`, 8,072 x86_64 `gcc -O3` assembly programs, 7B 61.4%→95.0% / 1.46×) matches host `x86_64` + `gcc 15.2.0` natively (verify dataset repo license before ingest).
4. **`SIGMERGE` + `NL2KQL` (schema-in-prompt) + `DeepTempo SOCBench` (`#29`):** Permissive (`CC BY 4.0` / `MIT` / `Apache-2.0`), zero-Docker, proven non-zero 1B–7B defensive blue-team guardrails (with frozen prompt/regex parser per `arXiv:2609.08765`).
5. **`ZeroFalse` (MIT) + `CASTLE` C micro-benchmarks (`#27`):** Zero-Docker neurosymbolic/SAST alert-triage benchmarks free of CodeQL private-code restrictions and Purdue Non-Commercial terms.
6. **Hardened Lean `v4.34.1` & `F02-REC` Protocol Controls (`#31` & `#32`):** Negated-theorem canary (`N4`), strict 3-axiom allowlist via `lean4export` + `nanoda` inside **Tier 5b (`unshare -U -i -u -n` + Landlock ABI v8 + `prlimit`)**, corrected `F02-REC` equal-FLOP + equal-wall-clock ledger (`N_head` + `L_eff = 24 + 4R`), Yue et al. large-$k$ new-solve set-difference, and `RL's Razor` KL-to-parent forgetting check.
