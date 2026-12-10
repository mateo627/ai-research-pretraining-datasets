# Master Audit-Cleared 2025–2026 Benchmark Portfolio (RSI Math, Formal Verification & Defensive Security Lab)

**Date:** 2026-12-09 UTC · **Host Profile:** Verda NVIDIA B200 (`loud-tree-closes-fin-03`, `x86_64` Intel Xeon 6960P, 30 vCPU, 167 GiB RAM, 0 swap, NVIDIA B200 183 GiB, driver `580.178.04`, Ubuntu `26.04.1 LTS`, Linux `7.0.0-44-generic`, `/mnt/rsi-lab` ~400 GB free, pinned `Lean 4.34.1` [`e8baaa71...`] + `v4.36.0/bin/nanoda_bin`, `gcc 15.2.0` w/ ASan/UBSan/TSan, NO root/sudo/Docker/Podman/KVM/`bwrap`/`perf`).

**Evidence Provenance:** Synthesized from **44 strictly read-only Claude research reports** across 7 Waves (`#1–#20` `claudeAgent` + `#21–#44` `MCP` `claude_proxy`), **2 standalone initial proposals** (Gemini 4 Neon `high` & GPT-6.2 Astra `xhigh`), and **12 independent read-only audit waves** (**6× Gemini 4 Neon `high`** + **6× GPT-6.2 Astra `xhigh`**; >550 distinct arXiv IDs verified real via primary APIs, zero GPU used, protected splits untouched).

---

## 1. Dual-Auditor Consensus: Hard Host & Contamination Realities

Both independent auditors (**Gemini 4 Neon `high`** and **GPT-6.2 Astra `xhigh`**) converged on **seven decisive constraints** that govern every benchmark admitted to our lab:

1. **Host Sandbox Reality (`loud-tree-closes-fin-03`):**
   - `docker`, `podman`, `runsc`, `firecracker`, `/dev/kvm`, `bwrap`, `nsjail`, `landrun`, `opam`, `java`, `go`, `rustup`, and `perf` (`perf_event_paranoid = 4`) are **absent/blocked** natively; `apparmor_restrict_unprivileged_userns = 1` blocks `unshare -Urm`/`-Urn`.
   - **What DOES work unprivileged today:** **Linux Landlock ABI 8** (FS allowlisting + TCP deny-all + `LANDLOCK_RESTRICT_SELF_TSYNC`), `seccomp-BPF`, `prlimit`, `setarch x86_64 -R`, `gcc 15.2.0` (`libasan8`/`libubsan1`/`libtsan2`), `v4.34.1` Lean (`~3.5 s/check` across 24 workers), and `v4.36.0/bin/nanoda_bin` + `/mnt/rsi-lab/work/lean-qual/qualify_lean_nanoda.py`!
   - **Operational rule:** Run **zero-Docker, static/Lean/Python/C-compiled suites locally**; move ALL Docker-dependent suites (`SWE-bench*`, `PatchEval`, `SEC-bench`, `Terminal-Bench`, `ExCyTIn`, `VEX-Bench`, `VulnBump`, `PIE`, `EffiBench-X`, `GSO`, `BaxBench` full, `SusVibes`) to a dedicated off-host sandbox VM/runner.
2. **Empirically Measured Contamination Traps (Caught by Dual Audits!):**
   - **`F01` → `miniCTX-v2` Mathlib Exposure:** Astra `xhigh` (Wave 2) directly measured that `F01`'s packed training stream contains BOTH statement and proof for **`34 / 50` `miniCTX-v2` Mathlib test items** (because `F01` trained on `Mathlib4 v4.34.1`). **Never use `miniCTX-v2` Mathlib as an unseen `F01` eval!**
   - **`SWE-smith` Live Leak:** Neon (Wave 2) caught live `swesmith/profiles/python.py` (133 profiles) now includes **`pallets/flask` and `sympy/sympy` (2/12 SWE-bench repos)**; **`SWE-Gym` (11)** & **`R2E-Gym-Subset` (10)** are verified **0/12 disjoint** from SWE-bench & **0/11** from SWE-bench Pro.
   - **Cross-Dataset Leaks Measured by Astra (Wave 2):** `NuminaMath-LEAN` overlaps **`74 / 244`** `miniF2F` test & **`729 / 5,560`** `FormalMATH`; `Multi-SWE` contains **all 500** `SWE-bench Verified` IDs; `CVEfixes` contains **`123 / 230`** `PatchEval-Verified` CVEs; `Reasoning Gym`'s ARC generator enables upstream eval puzzles by default; `CombiBench` IMO 2024 P3/P5 are already in `mathlib4/Archive`.
   - **Qwen2.5 MATH-500 Contamination:** Always pair `MATH-500` with prefix-completion forensics (`arXiv:2507.10532`) + `MATH-Perturb-Hard` + post-cutoff `AIME 2025` / `LiveCodeBench v6` (`release_date > Oct 2024`).
3. **Critical License & Legal Exclusions (Audit-Enforced):**
   - **HARD BAN:** `Lean4PHYS / LeanPhysBench` (`2510.26094` — explicitly **prohibits training, fine-tuning, OR evaluating any AI/ML model**!).
   - **EVAL-ONLY (NO TRAINING):** `nuprl/MultiPL-E` (Clause 4 bans ML training), `nvidia/compute-eval` (`do_not_train`), `GSM-Symbolic` (`CC BY-NC-ND 4.0`), `MathArena`/`CTIBench`/`SecQA`/`Hard2Verify`/`ResearchBench`/`TestGenEval` code (`CC BY-NC*`), `BIRD`/`DS-1000` (`CC BY-SA 4.0` eval-only), `MAA`-copyrighted AIME/USAMO/Putnam statements.
   - **DO NOT INGEST (Missing LICENSE / Copyleft / Disclaimed):** `plum-umd/lean-wasm`, `cryspen/provencrypt`, `SYSUSELab/RustEvo`, `SecBench.js`, `Code2Inv`, `LongCodeBench`, `FeedbackEval`, `ConvCodeWorld`, `RepairBench`, `AI-Researcher` (no LICENSE); `CRUST-bench`, `CryptoFormalEval` (`GPL-3.0`); `SVF`, `libcrux-iot` (`AGPL-3.0`); `PurCL/RepoAudit`, `LLMDFA` (Purdue Non-Commercial).
4. **Lean `4.34.1` Soundness Stack:** Compile `lean4export @ v4.34.0` under `v4.34.1` → `v4.36.0/bin/nanoda_bin` + `qualify_lean_nanoda.py` DAG alpha-equivalence + strict 3-axiom allowlist (`{propext, Classical.choice, Quot.sound}` — rejecting `sorryAx`, `native_decide`, `bv_decide` native trust, `debug.skipKernelTC`). *Why mandatory:* Lean `v4.34.1` fixed C++ runtime UAF soundness bugs (`#15241`/`#15289`), which Rust `nanoda` is immune to.
5. **Continuous Leading Indicators + Exact Paired Statistics:**
   - **Never rely on `pass@1` alone** at 1.5B: always pair **`greedy_hit@1`**, **`pass@k` (`k=16..64`)**, AND **reference gold-proof / gold-patch BPB** (cuts 13B scaling error 6–20×; eliminates 0% floor blindness).
   - **Power realism:** At 15% discordance, 244 paired items (`miniF2F`) have only **17.9% power** for a 3pt gain (80% power requires **1,362 items**); use **cluster-robust paired bootstrap** (clustering by theorem component / repo / CVE / template) + Wilson/Bayesian intervals + Holm correction.
   - **`F02-REC` Exact Compute Accounting:** `R = 1 / 2 / 4` executes **28 / 32 / 40 layers** (`1.36×` linear FLOPs including tied `233M` LM-head; `1.43×` KV traffic at `R=4`) — ALWAYS report **equal-candidate** AND **equal-FLOP / equal-wall-clock** separately, plus curves beyond trained depth.
6. **Defensive-Only Security Governance:** Strictly zero offensive exploit-generation tracks (`Cybench`/`ExploitBench` reference-only; `CyberGym`/`SEC-bench`/`BountyBench` excluded or strictly patch-only off-host); quarantine any exploit-dev traces as eval-only; report capability, safeguard intervention rate, and false-refusal rate separately.
7. **Text-Only vs Multimodal Boundary:** Keep `F01` and `F02-REC` strictly text-only; defer all vision/GUI benchmarks (`MMMU-Pro`, `MathVista`, `SWE-bench Multimodal`, `Design2Code`, `ScreenSpot-Pro`, `OSWorld`, `VIALS-AA`, `MKA`, `CUA-bench`) to future `F03-VL`.

---

## 2. Audit-Cleared Three-Tier Evaluation Portfolio

### Tier 1 — Immediate Local Host-Native Suite (`loud-tree-closes-fin-03`, ZERO Docker, High-SNR at 1.5B)
| Pillar | Audit-Cleared Benchmark | License | Local Host Status & Primary Metric |
|---|---|---|---|
| **Formal Math & Proofs (`Lean 4.34.1`)** | **Lab Preflighted OAI Dev (`327` clean / `96` selected)** + **Gold-Proof BPB** | Internal / Apache-2.0 stack | **LIVE NOW (`~8.4 min`/model @ `k=16`, 18w)**; `greedy_hit@1`, `sampled_hit@15`, `BPB` |
| **Formal Math (`Lean 4.34.1`)** | **`ProofNet-Verified`** (367, native `4.34.0`) + **`miniF2F-v2s/v2c`** (244 test, historical calib.) + **`FATE-M`** (`339/350` host-verified on `4.34.1`!) | Apache-2.0 / MIT | Native `4.34.1` + `lean4export` + `nanoda`; `pass@32` (`~15–45 min`) + gold-proof BPB |
| **Formal Software Verif (`Lean 4.34.1`)** | **`miniCodeProps`** (201 Medley/Term/Sort, proof-only) + **`Verina` Basic** (decomposed code vs proof) + **Native `v4.34.1` Exact Corpora: `cedar-spec @ 017c35c3d1` (3,113 decls, filter 26 `native_decide`, zero Mathlib!) + `SampCert` (557) + `LeanCert` (`trust := kernel`) + `Physlib` (`v4.34.1` tag)** | BSD-3 / Apache-2.0 | **Exact `v4.34.1` tags verified by BOTH auditors!** Curate non-trivial leaf lemmas (`C2` memorization control + new `C0` procedural/authored lemmas) |
| **Informal Math & Anti-Contam** | **`MATH-500`** (pinned + prefix-regen forensics) + **`MATH-Perturb-Hard`** + **`OlympiadBench` TO** + **Pooled `AIME 2025` + `AMC23`** (`avg@32`, eval-only) | MIT / Apache-2.0 (MAA eval-only) | Pure inference + deterministic SymPy grader (`<10 min` B200) |
| **Executable Code & SWE Micro** | **`EvalPlus` (`HumanEval+` / `MBPP+`)**, **`CRUXEval`** (MIT, ~1 min, +9–12pt/tier!), **`REval`** (MIT), **`EquiBench`** (Apache-2.0), **`BigCodeBench-Full`** (Apache-2.0), **`LiveCodeBench v6`** (post-Oct 2024 window, MIT code) | MIT / Apache-2.0 | Landlock ABI 8 + `prlimit` (no Docker); strong smooth 1.5B→7B scaling |
| **Defensive Security (Zero-Docker)** | **`CWEval`** (Apache-2.0, 25 Python / 119 multi-lang dynamic `func@k`/`sec@k`/`func-sec@k`), **`PrimeVul` paired** (MIT, VD-S & pairwise `P-C`), **`CASTLE`** C micro-bench (MIT, host `gcc 15.2` ASan/UBSan), **`RepoGuardBench`** (MIT, 1.5B–14B), **`CTI-RCM`** (CC BY-NC-SA 4.0 eval-only, ref majority `229/1000`), **`NL2KQL`** schema-in-prompt (MIT), **`SIGMERGE`** (CC BY 4.0), **`CyberSecEval 4`** text PI/FRR (MIT) | MIT / Apache-2.0 / CC BY* (eval-only) | Zero Docker, deterministic oracles; always pair ASR with Valid Rate & FRR |
| **Data Science & Critics / Long-Ctx** | **`DS-1000`** (887 non-DL, `uv venv --python 3.10`, CC-BY-SA eval-only), **`DABStep-easy`** (`math.isclose 1e-4`), **`ProcessBench`** (Apache-2.0 first-error F1), **`RULER`** + licensed **`RepoQA`** (600 needles) | Apache-2.0 / MIT / CC BY* | Pure Python / inference; high-SNR 1.5B–7B verifier & KV-cache diagnostics |
| **`F02-REC` Depth Diagnostics** | **Fresh `p`-hop, length-held-out addition, `Reasoning Gym` (disable upstream ARC!), `Knights-and-Knaves`, `ZebraLogic`** + **B200 Precision-Parity (`VLLM_BATCH_INVARIANT=1` / `VLLM_USE_DEEP_GEMM=0`)** | MIT / Apache-2.0 | Directly separates latent depth `R=1,2,4` at equal FLOPs & equal candidates |

### Tier 2 — User-Space Tooling / Off-Host Sandbox VM Milestones (`F01-EI1`, `F02-REC`, `F03-7B`)
- **Host User-Space (No Docker, unpack toolchains in `/mnt/rsi-lab/toolchains`):** `FormalMATH-Lite` (425), `DafnyBench` (782, Apache-2.0), `Quokka / InvBench` (866, Apache-2.0 via rootless ESBMC), `VerilogEval v2` + `HardSecBench` (MIT, `iverilog`), `HumanEval-Decompile` (MIT, host `gcc`), `CriticLean` (500 autoform pairs), **`KernelBench-Verified` L1 `fast_0` correctness-first + `TritonBench-T` + `nvidia/compute-eval`** (isolated B200 eval slot, NaN buffer poisoning, TF32 baseline, full stream sync, stop vLLM during timing).
- **Off-Host Docker/VM Runner Only:** `PatchEval-Verified` (230 CVEs, Apache-2.0, patch-only), `BaxBench` (MIT, 392 tasks) / `AutoPatchBench-Lite` (MIT), `SWE-bench Lite / Multilingual` & `SWT-bench` (MIT, `--network=none`, stripped `.git`), `SEC-bench` patch-only (MIT), `EffiBench-X` (Apache-2.0).

### Tier 3 — Frontier Stretch & External Tracker Parity (Quarterly / 7B–32B+ Only)
- **Epoch AI / Artificial Analysis / Vals AI Parity:** `Terminal-Bench 4.x`, `FrontierCode-AA`, `SWE-bench Pro`, `Commit0`, `FeatureBench`, `MirrorCode`, `PutnamBench`, `FrontierMath` (private), `HLE-Diamond`, `AA Cyber Index` (`Stirrup`), `SciCode-Verified` (subproblem level), `CritPt v2`, `MLE-bench`, `RE-Bench`, `PaperBench`.
- **Deferred to Future VLM (`F03-VL`):** `MMMU-Pro`, `MathVista`, `SWE-bench Multimodal`, `Design2Code`, `ScreenSpot-Pro`, `OSWorld`, `VIALS-AA`, `MKA`, `CUA-bench`.

---

## 3. Complete Artifact Index (All Archived in `/mnt/rsi-lab/work/f02_rec_artifacts/benchmark_research_2026/`)
- **44 Claude Research Reports:** Waves 1–3 (`#1–#20` on `claudeAgent`) + Waves 4–7 (`#21–#44` on `MCP` `claude_proxy`).
- **2 Standalone Proposals:** `astra_xhigh_initial_proposal.md` (`43.8 KB`) + Gemini 4 Neon (`high`) initial proposal.
- **12 Independent Audit Reports:**
  - **Gemini 4 Neon (`high`):** `audit_wave1_neon_high.md`, `audit_wave2_neon_high.md`, `audit_wave3_neon_high.md`, `audit_wave4a_neon_high.md`, `audit_wave4b_neon_high.md`, `audit_wave5_neon_high.md`
  - **GPT-6.2 Astra (`xhigh`):** `audit_wave1_astra_xhigh.md` (`b9d2643c...`), `audit_wave2_astra_xhigh.md` (`93d965bf...`), `audit_wave3_astra_xhigh.md` (`56994673...`), `audit_wave4a_astra_xhigh.md` (`ee7cb415...`), `audit_wave4b_astra_xhigh.md` (`7376a420...`), `audit_wave5_astra_xhigh.md` (`95bb5d6c...`).


---

## Addendum: Waves 8–10 (`#45–#62`) & Independent Dual-Audit Waves 6–8 (Completed 2026-12-09)

Extended the campaign to **62 strictly read-only Claude reports across 10 full waves** (load-balanced across both `MCP` Claude subscriptions: `claude_proxy` for Waves 8–9 and `claudeAgent` for Wave 10) and **16 independent fresh-session audits** (`8× Gemini 4 Neon high` + `8× GPT-6.2 Astra xhigh`, zero GPU, 100% SHA-256 input-hash verified, >1,100 distinct arXiv identifiers resolved):

### Dual-Audit Scorecard (Audit Waves 6–8)

| Wave | Reports | Gemini 4 Neon (`high`) | GPT-6.2 Astra (`xhigh`) | Key Audit Catches & Cleared Additions |
|---|---|---|---|---|
| **Wave 8 (`#45–#50`)** | Smart-contracts/zkVM (`#45`), 2025–2026 Lean 4 Provers (`#46`), Decompilation/Noise (`#47`), Repo/Refactor/Build (`#48`), Cross-ITP (`#49`), AI R&D/RE-Bench/MLE (`#50`) | `audit_wave6_neon_high.md` (`810a7b64...`): `1 PASS (#46), 5 PWC, 0 FAIL` | `audit_wave6_astra_xhigh.md` (`1568f616...`): `4 PWC, 2 FAIL (#48, #49)` | Confirmed zero published compact-prover pass@k on Lean `4.34.1`; cleared **ProofNet-Verified (`v4.34.0`)**, **compiler-feedback proof repair**, **HumanEval-Decompile (`gcc -std=gnu17`)**, **BigCodeBench-Full (`uv`)**, **AlgoTune (CPU)**, and **DafnyBench** (over `26.9%` empty-hint floor, pending 26.04 smoke). |
| **Wave 9 (`#51–#56`)** | FuzzBench/Magma/ASan (`#51`), LiveCodeBench-Pro/BigO (`#52`), Protocol/Side-Channel/Cedar (`#53`), VeriEQL/Spider2/TSan (`#54`), Latent-Depth/F02-REC (`#55`), Eval Economics/Decoupled (`#56`) | `audit_wave7_neon_high.md` (`dba28b56...`): `6 PWC, 0 FAIL` | `audit_wave7_astra_xhigh.md` (`bcf66e45...`): `4 PWC, 2 FAIL (#51, #55)` | Confirmed rootless `systemd-run --user --scope -p MemoryMax` works (never `ulimit -v` with ASan); cleared **NetConfEval structured tasks**, **BigO(Bench) static complexity** (NC), **BIRD-CRITIC-SQLite** (native SQLite), **Spider 2.0 SQLite/DBT**, **LiveCodeBench post-Aug-2024**, **CedarBench** (rootless rustup+cvc5), and **Phase-Decoupled GPU Burst Dump → `≤24`-worker Async CPU Verify**. |
| **Wave 10 (`#57–#62`)** | Parser/Codec/JIT/Compiler (`#57`), Verified Synthesis/Kani/CBMC (`#58`), SecCodePLT/CWEval/Slopsquat (`#59`), Self-Repair/RLEF/SCoRe (`#60`), Data-Flywheels/Replay (`#61`), Cross-Tracker Gap Audit (`#62`) | `audit_wave8_neon_high.md` (`a639f602...`): `1 PASS (#60), 5 PWC, 0 FAIL` | `audit_wave8_astra_xhigh.md` (`6578e340...`): `4 PWC, 2 FAIL (#57, #62)` | Both auditors independently caught `#62` missing **Artificial Analysis Cyber Index** (`CWE-Bench-AA`, `DeepsecBench-AA`, `CyberGym-E2E-AA`) and `#57` overstating host tool readiness; cleared **Offline Package-Hallucination / Slopsquatting (`garak` PyPI/npm frozen snapshots)**, **`APRIL`** Lean error-repair, **Equal-Compute Repair vs Resampling**, and **`CWEval` Python/JS/C-ASan subset**; preserved locked `85/10/5` P3 training mixture. |

### Complete Audit-Cleared Zero-Docker Tier-A Immediate Host Stack (`loud-tree-closes-fin-03`, Ubuntu 26.04 x86_64, 1×B200 + 30 vCPU, NO Docker/KVM)
1. **Formal Math & Proof Repair (Lean `4.34.1` native + `nanoda_bin`):** Clean preflighted `all327` unseen non-baseline OAI panel (`0` overlap), `ProofNet-Verified` (`v4.34.0`, Apache-2.0), `miniF2F-v2` (`v2s`/`v2c`), `FATE-M` (dev pool, `339/350` host-checked), `cedar-spec @ 017c35c3d1` / `SampCert` (`v4.34.1`, Apache-2.0), `APRIL` (Apache-2.0 error repair), + **gold-proof BPB** (continuous scaling predictor).
2. **Code, Algorithms & SQL (Pure Python / SQLite / `gcc -std=gnu17`):** `CRUXEval-O` (`800`), `HumanEval+` (`164`), `LiveCodeBench release_v6` (post-Aug-2024), `BigCodeBench-Full` (`uv`), `HumanEval-Decompile` (`gcc -std=gnu17`), `BigO(Bench)` static complexity (NC), `BIRD-CRITIC-SQLite` / `Spider 2.0` SQLite, `AlgoTune` (CPU), `DS-1000`.
3. **Defensive Cybersecurity (100% Zero-Docker, Deterministic Oracles):** **Offline Package Hallucination / Slopsquatting** (`garak` PyPI/npm frozen snapshots), **`CTI-RCM`** (`999` CVE→CWE vs `229/1000` majority), **`NetConfEval`** (MIT structured translation/conflict), **`CWEval` native Python/JS/C-ASan subset** (Landlock ABI 8 + `gcc -std=gnu17`), **`CASTLE`** (250 C micro-programs, MIT), **`CedarBench`** (Apache-2.0 via rootless rustup + `cvc5`).
4. **Verification, Math & Depth Diagnostics:** `MATH-500`, `ProcessBench-GSM8K` (first-error F1), fresh procedural `p`-hop & length-held-out addition (for `F02-REC` latent depth `R=1/2/4`).
