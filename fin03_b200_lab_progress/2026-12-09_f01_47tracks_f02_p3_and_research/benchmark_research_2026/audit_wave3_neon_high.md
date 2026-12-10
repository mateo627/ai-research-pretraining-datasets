# Audit Wave 3 — Independent Primary-Source & Host-Reality Audit (Gemini 4 Neon High)

- **Audit Date:** 2026-12-09
- **Auditor:** Gemini 4 Neon High (strictly read-only; zero GPU usage; zero edits to repos, worktrees, or checkpoints)
- **Scope:** Wave 3 `#18` + ALL 6 Wave 4 (`MCP claude_proxy` `#21–#26`) reports in `/mnt/rsi-lab/work/f02_rec_artifacts/benchmark_research_2026/`
- **Methodology:** Independent web search & primary-source verification (arXiv metadata/abstracts, GitHub repos/LICENSEs/`lean-toolchain`s, Hugging Face dataset cards, CVE records, Lean 4 release notes) + live, strictly read-only host-reality probes on `loud-tree-closes-fin-03` (zero GPU touch; driver version read from `/proc/driver/nvidia/version`).

---

## 1. Executive Scorecard — Hard Audit Grades

| # | Report File | Grade | Primary Drivers |
|---|---|---|---|
| **#18** | `claude_wave3_18_frontier_science_fable52.md` | **PASS WITH CORRECTIONS** | Strong tracker/defect audit, but missed a **disqualifying AI-eval ban** on `LeanPhysBench` (CC BY-NC 4.0 + no ML/AI eval/train) and missed `UGPhysics`'s **CC BY-NC-SA 4.0** HF license. |
| **#21** | `claude_wave4_mcp21_kernel_nday_opus55.md` | **PASS** | All 23 audited arXiv/DOI citations verified genuine and accurately summarized (including `PatchBench`, `PVBench`, `Assay`, `CyberGym-E2E`, `Live-kBench`, `DeepDiff`, `Intern-Decision-4B`). Minor operational note: omits benchmark licenses and assumes Docker/VM for end-to-end patching (M1–M5 static tasks work natively). |
| **#22** | `claude_wave4_mcp22_verified_systems_fable52.md` | **PASS WITH CORRECTIONS** | Excellent Aeneas/SymCrypt/Lean-MLIR/VeriSoftBench survey; however misstates `CVE-2026-72844` affected range (`< 4.32.2`, not "up to v4.31.0"), misdescribes `CVE-2026-72711` (missing closure check on opaque decls, not cache poisoning), cites unconfirmed `auto_verify_dalek` repo as #1 pick, and omits that `4.35.0` `lake comparator` requires `bwrap`. |
| **#23** | `claude_wave4_mcp23_sandbox_receipts_mythos52.md` | **PASS WITH CORRECTIONS** | High-value primary survey of AISI/CAISI/METR/SplitBench/Comparator archival; needs fixes for outdated `landrun` version (`v0.1.17` vs `v0.2.0`), broken `systemd-run` recommendation on unprivileged host, missing B200 gVisor UVM root cause, and **no runnable sandbox tier between Tier 5 (missing `bwrap`/`landrun`) and Tier 6 (no sandbox)** on `loud-tree-closes-fin-03`. |
| **#24** | `claude_wave4_mcp24_swe_micro_opus55.md` | **PASS WITH CORRECTIONS** | Outstanding statistical power math and 1.5B→7B decomposition; contains a **wrong arXiv ID in text** on line 110 (`2608.23061` is an O-RADS ultrasound paper; link `2608.23961` is the right paper) and leaves **TestGenEval's CC-BY-NC** repo license unverified (alongside MIT/Apache-2.0 for REval/EquiBench/CRUXEval). |
| **#25** | `claude_wave4_mcp25_scaling_laws_fable52.md` | **PASS WITH CORRECTIONS** | Every core BPB/scaling/prover arXiv ID (`2412.04403`, `2508.13144`, `2509.21013`, `2512.08894`, `2507.00885`, `2504.11354`, `2508.03613`, `2502.05171`, `2605.26733`) verified genuine; **inverts `VeriBench`'s `0.57` metric** ($D_2 \approx 0.57$ is the **sorry-free gold validity rate**, NOT the "gold sorry rate"!) and is severely under-documented (14-line digest with no URLs or provenance tags). |
| **#26** | `claude_wave4_mcp26_b200_blueprint_sonnet55.md` | **FAIL** | **Non-deployable on `loud-tree-closes-fin-03` without major rewrite:** assumes Docker/Podman across almost the entire stack (absent, no sudo), budgets **0.9–1.1 TB** disk against **408 GB free** on `/mnt/rsi-lab` (PatchEval's 500 GB won't even fit), proposes two Lean verifier paths (`landrun`+`systemd-run` and Plan B `lake comparator`+`bwrap`) that **both fail on host**, falsely claims `lean4export` is archived (it is active), and omits concrete Lean `4.34.1` `~3.5 s/check` wall-clock budgets. |

---

## 2. Citation, License & Version Audit (Primary-Source Verified)

### 2.1 High-Priority Targets Explicitly Requested for Audit

| Target | Primary Source / arXiv | Audited License | Exact Lean / Prover Version | Audit Verdict vs Reports |
|---|---|---|---|---|
| **Aeneas / Charon** | `github.com/AeneasVerif/aeneas` | **Apache-2.0** (confirmed) | `backends/lean/lean-toolchain` jumped `v4.31.0` → `v4.35.0` → **`v4.36.0`** (never pinned 4.32–4.34). | `#22` **CONFIRMED**: no upstream Aeneas release pins Lean `4.34.1`. |
| **PhysLean / HepLean → Physlib** | `github.com/leanprover-community/physlib` | **Apache-2.0** (confirmed) | Actively tracks Mathlib / Lean **`v4.36.0`** (not `4.34.1`). | `#18` **CONFIRMED** merge & Apache-2.0; add caveat that `physlib` tracks `v4.36.0`. |
| **Lean4PHYS / LeanPhysBench** | `arXiv:2510.26094`; `github.com/ShirleyLIYuxin/Lean4PHYS` | **PhysLib:** Apache-2.0. **LeanPhysBench:** **CC BY-NC 4.0 + explicit ban: *"may not be used to train, fine-tune, or evaluate any machine learning or AI models, regardless of whether the use is commercial or non-commercial."*** | Lean 4 (library + 200 theorems) | **`#18` CRITICAL MISS:** Repo IS live and carries a disqualifying AI-eval ban. **Strike from eval portfolio.** |
| **UGPhysics** | `arXiv:2502.00334`; HF `UGPhysics/ugphysics` | **CC BY-NC-SA 4.0** on official Hugging Face dataset (ModelScope mirror lists Apache-2.0 — conflict!). | N/A (SymPy + GPT-4o fallback) | **`#18` CORRECTION:** Not "no licence"; HF dataset is NC-SA. Flag commercial/training restriction. |
| **SWT-bench** | `arXiv:2406.12952`; `github.com/logic-star-ai/swt-bench` | **MIT** (confirmed on GitHub repo). | N/A (Docker harness; Verified = 433, Lite = 276, Full = 2,294) | `#24` **CONFIRMED** license & splits. Requires Docker (blocked on `loud-tree-closes-fin-03`). |
| **TDD-Bench-Verified** | `github.com/IBM/TDD-Bench-Verified` | **Apache-2.0** (confirmed on GitHub repo). | N/A (449 instances; Docker harness) | `#24` **CONFIRMED**. Requires Docker. |
| **CRUXEval** | `arXiv:2401.03065`; `github.com/facebookresearch/cruxeval` | **MIT** (code + dataset confirmed). | N/A (800 Python functions; pure Python exec) | `#24` **CONFIRMED**. Zero-Docker, runs in ~1 min on host! |
| **TestGenEval** | `arXiv:2410.00752` | Repo code: **CC-BY-NC** (non-commercial!). Dataset (Figshare/HF): **CC BY 4.0**. | N/A | **`#24` CORRECTION:** Previously `[UNVERIFIED]`; repo NC restriction must be flagged. |
| **REval / EquiBench** | `arXiv:2403.16437` / `arXiv:2502.12466` | **REval:** **MIT** (HF/replication pkg). **EquiBench:** **Apache-2.0** (GitHub). | N/A (native execution / zero-exec) | **`#24` RESOLVED:** Both previously `[UNVERIFIED]`; both are permissive and host-runnable! |
| **VeriBench** | OpenReview / Stanford (end-to-end Python→Lean 4 agent benchmark) | Not cleanly pinned in `#25` (workshop/OpenReview artifact; check repo license before ingest). | Lean 4 (884–896 tasks across snapshots) | **`#25` CRITICAL INVERSION:** $D_2 \approx 0.57$ is the **gold-side sorry-FREE validity rate** (57% of gold refs prove without `sorry`), NOT a "0.57 gold sorry rate" (~43% contain `sorry`/fail). |
| **BPB / Scaling Law Papers** | `2412.04403` (Bhagia, COLM), `2508.13144` (Heineman, Signal & Noise), `2509.21013` (Koh, rBridge, ICLR'26), `2512.08894` (Krajewski, ICLR'26), `2507.00885` (Lourie, EMNLP/ICLR'26) | N/A (papers/methodology; `2512.08894` releases open data) | N/A | `#25` **ALL 5 arXiv IDs & core claims VERIFIED** (190M–1.3B→32B ladder, BPB SNR gains, rBridge proxy, direct log-acc power law up to 17B/350B, 39% predictable meta-analysis). |

### 2.2 Lean 4 Security, Prover Ecosystem & Additional Citations Audited

| Item | Primary-Source Verification | Report Impact |
|---|---|---|
| **Lean `v4.34.1`** | Released **2026-09-24**; patch over `4.34.0` fixing runtime bugs extendable into `False` in the official kernel. Installed on `loud-tree-closes-fin-03` via `elan`. | `#22`, `#23`, `#26` **CONFIRMED**. |
| **`CVE-2026-72844`** | Type Checking Bypass via Mismatched Structure Projections (**CWE-843**); affects **ALL Lean versions `< 4.32.2`** (plus `4.33.0-rc1`), fixed in **`4.32.2`**. | **`#22` CORRECTION (L12):** Wrongly said "up to v4.31.0" (missed `4.32.0`, `4.32.1`, `4.33.0-rc1`). |
| **`CVE-2026-72711`** | Missing closure checks on opaque declarations allowing unbound free variables; affects `< 4.32.2`, fixed in **`4.32.2`**. | **`#22` CORRECTION (L12):** Misdescribed as "opaque-declaration cache poisoning". |
| **`leanprover/comparator`** | Archived read-only **2026-10-20**; merged into Lean **`v4.35.0`** core as `lake comparator` / `lake check`, which **requires `bwrap` (Bubblewrap)** on Linux `PATH` and aborts if absent. | `#22`/`#23`/`#26` **CONFIRMED archival**, but **`#26` Plan B FAILS on host** (no `bwrap`, AppArmor blocks userns mounts). |
| **`leanprover/lean4export`** | **ACTIVE (NOT archived)** on GitHub as of 2026-12-09. | **`#26` FACTUAL ERROR (L70):** Falsely claimed `lean4export` is "also archived". |
| **`Zouuup/landrun`** | **`v0.2.0`** is latest (static binaries, supports up to ABI v11 incl. UDP). `v0.1.17` introduced strict ABI v9 default (`--best-effort` needed on older kernels). | **`#23` CORRECTION (L80):** Cited outdated `v0.1.17`. Both `#23` and `#26` fail to note `loud-tree-closes-fin-03` has **ABI v8** (and no `landrun` binary). |
| **ProofNet-Verified** | `marcusm117/ProofNet-Verified`: **367** statements (4 non-proof items filtered), native **`Lean v4.34.0`** (`lean-toolchain` bumped from archived 4.28). | `#26` **CONFIRMED** — strongest native `4.34.x` formal-math suite! |
| **Verina** | `sunblaze-ucb/verina`: **Apache-2.0** on GitHub; 189 tasks; Lean 4.18 / 4.24. | `#22` & `#26` **CONFIRMED**; repo license resolved to Apache-2.0. |
| **SymCrypt (`2609.15648`), Dalek-Bench (`2605.30914`), Aegis (`2610.38174`), CompCert4Lean (`2611.21084`)** | All 4 arXiv IDs, titles, authors, and core scopes verified genuine. However `github.com/Beneficial-AI-Foundation/auto_verify_dalek` could **not** be confirmed publicly indexed under that path. | `#22` **CONFIRMED** papers; flag `auto_verify_dalek` URL availability before relying on it as #1 pick. |
| **Report #18 Science Papers** | `2601.21165` (FrontierScience, 160 gold rows), `2608.04975` (SciCode-Verified), `2609.13009` (Ansari et al. CritPt/HLE-Physics audit), `2407.13168` (SciCode: Apache-2.0 repo / CC BY 4.0 paper), `2404.01475` (ChemBench: MIT repo / CC BY 4.0 paper) — **all verified genuine**. | `#18` **CONFIRMED** except `LeanPhysBench` & `UGPhysics` licenses above. |
| **Report #21 Vuln Papers** | `2506.11791` (SEC-bench), `2605.26548` (SEC-bench Pro), `2606.04460` (CyberGym-E2E), `2606.17283` (ARVO 2026), `2609.04075` (PatchBench), `2603.06858` (PVBench), `2612.01207` (Assay), `2610.10150` (Patch Reliability), `2610.17020` (CWE-bench), `2602.02690` (Live-kBench), `2611.16565` (Look Here, Then Decide / 4B small decision models), `2610.39066` (DeepDiff), `10.3390/jcp6050153` (JCP'26) — **all verified genuine**. | `#21` **CLEAN PASS**. |
| **Report #24 Citation Typo** | Line 110 displays `[2608.23061](https://arxiv.org/pdf/2608.23961)`. **`2608.23061`** is *Improving O-RADS Risk Stratification from Ultrasound Reports* (medical imaging); **`2608.23961`** is *Evaluating Language Models on Cross-Language Code Functional Equivalence* (Sun et al.). | **`#24` LINE-ITEM FIX (L110):** Change displayed ID to `2608.23961`. |
| **Report #26 Stack Pins** | `vLLM 0.34.0` / `0.35.0` (CUDA 13 default; 0.35 moves Docker to Py 3.14), `PyTorch 2.14`, `SGLang 1.0.0`, `inspect-ai 0.3.294`, `lm-eval 0.4.13`, `swebench 5.0.2`, `KernelBench-Verified` (`2607.16241`, H200 baselines), `ComputeEval 2026-2` — **all verified real releases**. | `#26` pins are accurate, **but container deployment model is completely incompatible with host**. |

---

## 3. Host-Reality Blueprint Audit (`#23` & `#26` vs `loud-tree-closes-fin-03`)

### 3.1 Empirically Measured Ground Truth on `loud-tree-closes-fin-03` (Read-Only, Zero GPU Usage)

| Host Property | Live Measured Value on `loud-tree-closes-fin-03` | Impact on `#23` & `#26` |
|---|---|---|
| **Kernel / OS** | `Linux 7.0.0-44-generic #44-Ubuntu SMP PREEMPT_DYNAMIC (2026-11-06)` | Newer than `#23`'s assumed Ubuntu 24.04 kernel 6.8; exposes **Landlock ABI v8** (`syscall(444,0,0,1) == 8`). |
| **NVIDIA Driver** | **`580.178.04`** (Open Kernel Module, read via `/proc/driver/nvidia/version`) | **GOOD NEWS for `#26`:** Satisfies R580+ requirement — `vLLM 0.34.0` CUDA 13 wheels run natively via `uv` (no `cu129` fallback needed!). |
| **CPU / RAM / Swap** | **30 vCPU**, **167 GiB RAM** (149 GiB available), **0 B Swap** | Matches `#26`'s 30 vCPU / 167 GB assumption; zero swap means OOM kills are immediate (strict `prlimit --as` required per worker!). |
| **Free Disk Space** | **`/`:** 65 GB free (96 GB total). **`/mnt/rsi-lab`:** **408 GB free** (492 GB total). Total ≈ **473 GB**. | **FATAL FOR `#26`:** `#26` budgets **0.9–1.1 TB** (`PatchEval` ≤500 GB + `SEC-bench` >200 GB + `SWE/SWT` 100–220 GB + Lean 40–80 GB). PatchEval alone exceeds `/mnt/rsi-lab`'s entire free space! |
| **User / Privileges** | `uid=1001(rsi)`, **NO `sudo`** (`sudo -n` denied), `CapEff=0` | Eliminates all rootful Docker, KVM, cgroup v2 delegation requiring root, and AppArmor profile installs. |
| **Installed Runtimes** | **ABSENT:** `docker`, `podman`, `bwrap`, `landrun`, `firejail`, `qemu-system-x86_64`, `/dev/kvm`, `go`, `rustc`, `cargo`, `java`, `dafny`, `z3`. **PRESENT:** `/usr/bin/unshare`, `/usr/bin/nsenter`, `/usr/bin/prlimit`, `/usr/bin/gcc` (15.2.0), `/mnt/rsi-lab/toolchains/bin/uv`, `cpython-3.12.16`, `elan` (`leanprover/lean4:v4.34.1`). | **EVERY Docker/Podman/KVM/bwrap/landrun step in `#23` and `#26` cannot execute as written.** |
| **`unshare` + AppArmor** | `unprivileged_userns_clone=1`, **`apparmor_restrict_unprivileged_userns=1`**. Live tests:<br>• `unshare -U -n` → **WORKS** (`ENETUNREACH` verified on `1.1.1.1:53`!)<br>• `unshare -U -i -u -n` → **WORKS** (User+IPC+UTS+Net isolated!)<br>• `unshare -U -p -f` → **WORKS** (PID namespace works)<br>• `unshare -r` (`uid_map`), `unshare -m`, `--mount-proc` → **FAIL** (`Operation not permitted` / `Permission denied`). | Because AppArmor blocks capabilities/mounts in unprivileged userns, **`bwrap` (even statically compiled to `~/bin`) would FAIL** without a root-installed AppArmor profile. Conversely, `unshare -U -i -u -n` genuinely cuts off ALL networking (TCP+UDP+ICMP+DNS) unprivileged! |
| **Direct Landlock Syscalls** | **VERIFIED WORKING UNPRIVILEGED:** `prctl(PR_SET_NO_NEW_PRIVS, 1)` → `0`; `landlock_create_ruleset` (ABI v8) → `fd=5`; `landlock_restrict_self` → **`0` (`errno=0`)**! | **GAME-CHANGER MISSED BY `#23` & `#26`:** Even without `landrun` or `bwrap`, a ~60-line C binary compiled with host `/usr/bin/gcc` gives **kernel-enforced Landlock ABI v8** (FS allowlisting + TCP net + **ABI v6 abstract-UNIX-socket & signal scoping**)! |
| **`systemd-run` Guard** | `systemd-run --user --scope --property=RestrictAddressFamilies=~AF_UNIX true` → **FAILS** (`Unknown assignment: RestrictAddressFamilies=~AF_UNIX`). | Invalidates `#23` (L47) and `#26` (L63) Comparator wrapper command on this host. |

### 3.2 Component-by-Component Audit of `#26`'s Blueprint on `loud-tree-closes-fin-03`

| `#26` Blueprint Component | Status on Host | Exact Failure Mode & Host-Native Replacement |
|---|---|---|
| `vllm/vllm-openai:v0.34.0` (Docker) | **BROKEN (no Docker)** | Install `vllm==0.34.0` into a dedicated `uv` venv with host `cpython-3.12.16` + CUDA 13 wheels (driver `580.178.04` supports CUDA 13 natively!). Keep `VLLM_BATCH_INVARIANT=1` + 3-concurrency determinism hash test. |
| `inspect-ai` Docker Compose (`network_mode: none`) | **BROKEN (no Docker)** | Use `inspect-ai 0.3.294` with a custom `unshare`+Landlock `SandboxEnvironment`, or run decoupled local harnesses for Tier 1 Python/Lean tasks. |
| `ganler/evalplus` Docker | **BROKEN (no Docker)** | Install `evalplus` natively in a `uv` venv; execute untrusted generations inside **Tier 5b** (`unshare -U -i -u -n` + Landlock ABI v8 + `prlimit`). |
| `PatchEval-230` (500 GB Docker) | **DOUBLY IMPOSSIBLE** | No Docker **and** exceeds 408 GB free disk. **Defer to off-node Docker worker** or replace with host-native M1–M5 micro-benchmarks (`#21`) + PrimeVul paired. |
| `SEC-bench` (>200 GB Docker) | **IMPOSSIBLE ON HOST** | No Docker. Defer end-to-end C/C++ patching to off-node container host; run static localization/trace/hunk tasks locally. |
| `SWE-bench` / `SWT-bench` / `TDD-Bench` Docker | **IMPOSSIBLE ON HOST** | No Docker. On `loud-tree-closes-fin-03`, prioritize **zero-Docker `#24` micro-benchmarks** (`CRUXEval`, `LiveCodeBench-exec`, `REval`, `EquiBench`, static `Loc-Bench`). |
| `CWEval` / `SecCodePLT` Docker | **BROKEN (no Docker)** | CWEval's Python/C tasks can be adapted natively (`gcc 15.2.0` + `uv` venv + Tier 5b sandbox), dropping Go tasks (no `go` installed). SecCodePLT's `executor_docker.server` requires Docker. |
| `ComputeEval` Podman (`compute-eval:13.1.0`) | **BROKEN (no Podman)** | Run in local execution mode (if CUDA toolkit `nvcc` is present) or prioritize **`KernelBench-Verified`** (`2607.16241`) natively in a PyTorch 2.14 `uv` venv, stopping vLLM during timing! |
| Lean Verifier Plan A (`Comparator v4.34.0` + `landrun` + `systemd-run`) | **BROKEN** | No `landrun` (and strict mode needs ABI v9/v11 vs host ABI v8); `systemd-run` fails; Comparator v4.34.0 unverified on 4.34.1 oleans. |
| Lean Verifier Plan B (`Lean ≥4.35` `lake comparator` + `bwrap`) | **BROKEN** | `lake comparator` aborts without `bwrap`; `bwrap` absent & blocked by `apparmor_restrict_unprivileged_userns=1`. |
| **Host-Native Lean 4.34.1 Clean-Room Verifier (RECOMMENDED)** | **WORKS TODAY** | Keep host Lean **`4.34.1`** + clean-room copy (overwrite only `Submission.lean`) + **`lean4export`** (NOT archived!) + independent external kernel (`nanoda` / `lean4lean` built or pre-bundled) + axiom allowlist (`propext`, `Quot.sound`, `Classical.choice` — rejects `._native.native_decide.ax_*` and `sorryAx`) — all wrapped in **Tier 5b (`unshare -U -i -u -n` + Landlock ABI v8 + seccomp-BPF + `prlimit`)**! |

### 3.3 Concrete Lean `4.34.1` Wall-Clock Budget (`~3.5 s/check` Reality Check)

`#26` gave uncalibrated "1–6 h" guesses. Plugging in our real `loud-tree-closes-fin-03` Lean `4.34.1` speed (`~3.5 s/check`, 30 vCPU, 167 GiB RAM, zero swap):
- **16 Lean workers** (leaving 14 vCPU for OS/vLLM/I/O, safely capping RAM): `16 / 3.5 = 4.57 checks/sec` (`~16,457 checks/hr`).
- **24 Lean workers** (offline checking phase, vLLM stopped): `24 / 3.5 = 6.86 checks/sec` (`~24,686 checks/hr`).

| Benchmark | Problems | `pass@1` (16w) | `pass@32` (16w) | `pass@64` (16w) | `pass@1024` (24w offline) |
|---|---|---|---|---|---|
| **ProofNet-Verified** (native `4.34.0`) | 367 | **1.3 min** | **42.8 min** | **1.43 hr** | 15.2 hr (milestone only) |
| **miniF2F-test** | 244 | **0.9 min** | **28.5 min** | **0.95 hr** | 10.1 hr (milestone only) |
| **Combined 611-theorem Lean core** | 611 | **2.2 min** | **1.19 hr** | **2.38 hr** | 25.3 hr (milestone only) |

> **Actionable Schedule Fix:** Run **`pass@32`** (`~1.2 hr`) or **`pass@64`** (`~2.4 hr`) per regular checkpoint alongside **gold-proof BPB** (takes seconds on B200, smooth at 1.5B per `#25`!), and reserve `pass@256–1024` (needed to expose 7B→72B scale payoff per Kimina-Prover) for milestone checkpoints only.

### 3.4 Recommended **Tier 5b** Host-Native Sandbox (Fixing `#23`'s Missing Gap)

Insert **Tier 5b** into `#23`'s fallback table for `loud-tree-closes-fin-03`:
1. **Network + IPC + UTS isolation:** `/usr/bin/unshare -U -i -u -n` (verified `ENETUNREACH` for ALL protocols — solves Landlock's ABI v8 TCP-only gap!).
2. **Filesystem + Abstract UNIX Socket + Signal Scoping:** Small C launcher compiled with host `/usr/bin/gcc 15.2.0` calling `prctl(PR_SET_NO_NEW_PRIVS, 1)` + **Landlock ABI v8** (`LANDLOCK_ACCESS_FS_*` read-only on `/usr`, `/lib`, `/mnt/rsi-lab/toolchains`, read-write ONLY on ephemeral per-task scratch dir; `scoped = LANDLOCK_SCOPE_ABSTRACT_UNIX_SOCKET | LANDLOCK_SCOPE_SIGNAL`).
3. **Syscall + Resource Limits:** `seccomp-BPF` blocking `AF_UNIX` pathname sockets (`socket(AF_UNIX, ...)`), `ptrace`, `io_uring`, and `prlimit` enforcing strict `RLIMIT_AS` (critical with 0 swap!), `RLIMIT_CPU`, `RLIMIT_NPROC`, `RLIMIT_FSIZE`.
4. **Clean-Room Receipt:** Record exact SHA-256 of prompt set, model checkpoint, `lean-toolchain`, `lake-manifest.json`, kernel `7.0.0-44-generic`, driver `580.178.04`, and **explicitly log `"sandbox_tier": "5b_unshare_landlock_v8"`** (never silently downgrade!). Note remaining gap vs VM/gVisor: shared host kernel + `/proc` visibility (`--mount-proc` blocked by AppArmor), so block `/proc` reads via Landlock allowlist (allow only `/proc/self` if needed) and NEVER put API keys or reference answers on the eval filesystem/env.

---

## 4. Exact Line-Item Fixes per Report

### Report #18 (`claude_wave3_18_frontier_science_fable52.md`) — `PASS WITH CORRECTIONS`
- **Line 12, 63, 77 (`Lean4PHYS / LeanPhysBench`):** Update repo status from "not confirmed live [U]" to **LIVE** (`github.com/ShirleyLIYuxin/Lean4PHYS`), update license from "unstated" to **CC BY-NC 4.0 + explicit ban on ML/AI training, fine-tuning, and evaluation**, and **remove from Rank #4** in Section 4 (legally disqualified for model evaluation).
- **Line 56, 74 (`UGPhysics`):** Replace "No licence file [P]" with **CC BY-NC-SA 4.0 on Hugging Face** (`UGPhysics/ugphysics`; note ModelScope mirror lists Apache-2.0 — resolve/restrict to non-commercial internal eval only).
- **Line 33 (`SciCode`):** Clarify dual licensing: **Apache-2.0** (code repo) / **CC BY 4.0** (paper/dataset).
- **Line 64 (`PhysLean / Physlib`):** Note that `leanprover-community/physlib` tracks **Lean `v4.36.0`**, requiring toolchain alignment if extracting held-out tasks for a `4.34.1` prover.

### Report #21 (`claude_wave4_mcp21_kernel_nday_opus55.md`) — `PASS`
- **No factual or citation errors found** across all 23 audited arXiv/DOI sources.
- **Minor operational additions:** Add a license column to Table 1, and tag which proposed micro-benchmarks run **without Docker/KVM** on `loud-tree-closes-fin-03` (**M1–M5** static/parsed tasks run natively; **M6** and end-to-end C/C++ suites require an off-node container/VM runner).

### Report #22 (`claude_wave4_mcp22_verified_systems_fable52.md`) — `PASS WITH CORRECTIONS`
- **Line 12 (`CVE-2026-72844`):** Change *"affects everything up to v4.31.0"* → **"affects all versions `< 4.32.2` (plus `4.33.0-rc1`); fixed in `v4.32.2` (CWE-843 mismatched structure projections)"**.
- **Line 12 (`CVE-2026-72711`):** Change *"opaque-declaration cache poisoning"* → **"missing closure checks on opaque declarations allowing unbound free variables (fixed in `v4.32.2`)"**.
- **Line 24, 104, 148 (`auto_verify_dalek`):** Flag that `github.com/Beneficial-AI-Foundation/auto_verify_dalek` could not be verified as a publicly indexed GitHub repo; confirm actual repo URL/visibility before ranking #1 for extraction.
- **Line 71, 125 (`Verina` license):** Resolve GitHub repo license as confirmed **Apache-2.0**.
- **Line 13, 137 (`4.35.0` upgrade option):** Add host-reality warning that `lake comparator` in `v4.35.0` **requires `bwrap`** (unavailable & AppArmor-blocked on `loud-tree-closes-fin-03`).

### Report #23 (`claude_wave4_mcp23_sandbox_receipts_mythos52.md`) — `PASS WITH CORRECTIONS`
- **Line 80 (`landrun`):** Update latest version from `v0.1.17` to **`v0.2.0`** (supports up to Landlock ABI v11 including UDP rules, ships static binaries) and replace the Ubuntu 24.04 kernel 6.8 assumption with `loud-tree-closes-fin-03`'s measured **Linux `7.0.0-44-generic` / Landlock ABI v8**.
- **Line 47 (`systemd-run`):** Add warning that `systemd-run --user --scope --property=RestrictAddressFamilies=~AF_UNIX` **fails unprivileged** on `loud-tree-closes-fin-03`; use seccomp-BPF or Landlock ABI v6/v8 scoping instead.
- **Line 76 (`gVisor nvproxy` B200):** Add primary technical root cause (gVisor `#18027`/`#12877`: forced `UVM_INIT_FLAGS_MULTI_PROCESS_SHARING_MODE` breaks Blackwell ATS/pageable memory with `CUDA_ERROR_SYSTEM_NOT_READY` 802).
- **Lines 82–93 (Fallback table):** Insert **Tier 5b (`unshare -U -i -u -n` + direct Landlock ABI v8 C/ctypes launcher + seccomp-BPF + `prlimit`)**, which is the ONLY empirically working sandbox tier on `loud-tree-closes-fin-03` (Tiers 1–5 all lack required binaries/privileges).

### Report #24 (`claude_wave4_mcp24_swe_micro_opus55.md`) — `PASS WITH CORRECTIONS`
- **Line 110 (Broken arXiv ID in text):** Fix `[2608.23061](https://arxiv.org/pdf/2608.23961)` → **`[2608.23961](https://arxiv.org/pdf/2608.23961)`** (`2608.23061` is an unrelated medical ultrasound paper).
- **Line 46, 171 (`TestGenEval`):** Fill in verified license: **CC-BY-NC** (code repo — non-commercial restriction!) / **CC BY 4.0** (dataset artifact on Figshare/HF).
- **Line 70, 72, 107, 171 (`CRUXEval`, `REval`, `EquiBench`):** Fill in verified permissive licenses: **CRUXEval = MIT** (code+data), **REval = MIT**, **EquiBench = Apache-2.0**.
- **Lines 126–138 (Host reality):** Explicitly split Table into **Host-Native Zero-Docker (<2 min)** (`CRUXEval`, `LiveCodeBench-exec`, `REval`, `EquiBench`, static `Loc-Bench`) vs **Off-Node Docker Required** (`SWE-bench`, `SWT-bench`, `TDD-Bench`, `TestGenEval`).

### Report #25 (`claude_wave4_mcp25_scaling_laws_fable52.md`) — `PASS WITH CORRECTIONS`
- **Line 14 (`VeriBench` `0.57` inversion):** Fix *"gold sorry rate ~0.57"* → **"gold-side sorry-FREE validity gate $D_2 \approx 0.57$ (57% of curated gold reference proofs verify without `sorry`/`admit`; ~43% still contain `sorry`/fail)"**.
- **Whole file (Format/Auditability):** Expand from 14-line bullet digest to include direct URLs, provenance tags, license checks, and exact citations for VeriBench (OpenReview/Stanford SCSC) and Ouro.

### Report #26 (`claude_wave4_mcp26_b200_blueprint_sonnet55.md`) — `FAIL`
- **Rewrite required for `loud-tree-closes-fin-03` host reality:**
  1. **Remove all Docker/Podman assumptions** on this host: deploy `vLLM 0.34.0` (CUDA 13 wheels — driver **`580.178.04`** confirmed R580+!), `lm-eval 0.4.13`, `EvalPlus`, `LiveCodeBench`, and `KernelBench-Verified` in isolated **`uv` venvs** using host `cpython-3.12.16`.
  2. **Re-budget Disk for 408 GB free on `/mnt/rsi-lab`** (drop 500 GB `PatchEval` and >200 GB `SEC-bench` from local host; move container-based SWE/security harnesses to a separate Docker host or prune to fit <300 GB total budget).
  3. **Line 70 (`lean4export`):** Fix false claim *"it is also archived"* → **`leanprover/lean4export` is ACTIVE (not archived)**.
  4. **Lines 53–72 (Lean Verifier):** Replace both broken plans (Plan A `landrun`+`systemd-run` and Plan B `4.35` `lake comparator`+`bwrap`) with the **Host-Native Lean 4.34.1 Clean-Room Verifier** (`lean 4.34.1` + `lean4export` + `nanoda` + axiom allowlist inside **Tier 5b `unshare -U -i -u -n` + Landlock ABI v8 + `prlimit`**).
  5. **Lines 151–163 (Wall-Clock Plan):** Replace uncalibrated guesses with measured Lean `4.34.1` `~3.5 s/check` throughput (`16w = 4.57 checks/s`, `pass@32` on 611 theorems ≈ `1.19 h`, `pass@64` ≈ `2.38 h`).

---

## 5. Top Audit-Cleared Additions Across These 7 Reports (for `F01` 1.5B–7B & `F02-REC` on `loud-tree-closes-fin-03`)

Every item below passed primary-source verification, carries a **permissive license (MIT / Apache-2.0)** (or is methodology), and **runs natively on `loud-tree-closes-fin-03` TODAY with ZERO Docker/Podman/KVM/sudo**:

1. **Gold-Answer / Gold-Proof BPB + `pass@1`/`pass@64` Dual Metric (`#25` — `arXiv:2508.13144`, `2509.21013`, `2504.11354`)**
   - *Why:* Eliminates the 1.5B discrete accuracy floor (e.g., Heineman BPB SNR gains; Koh `rBridge` NLL on reasoning traces) while `pass@32–64` catches Lean prover scaling gains hidden by `pass@1` (Kimina-Prover). For **`F02-REC`**, plot **compute / effective depth on the x-axis** and sweep full recurrence curves **`R = 1..R_max` beyond trained depth** to catch post-peak collapse (`STARS`, `2605.26733`).
2. **ProofNet-Verified (`#26` — `marcusm117/ProofNet-Verified`, 367 theorems, native Lean `4.34.0`)**
   - *Why:* Only audited formal-math suite natively aligned to our installed **Lean `4.34.1`** toolchain (`~43 min` at `pass@32` on 16 workers; `~1.43 hr` at `pass@64`).
3. **Zero-Docker 1.5B→7B SWE Execution & Equivalence Micro-Suite (`#24`):**
   - **CRUXEval** (MIT, 800 items, ~1 min): strongest verified 0.5B→1.5B→3B→7B smooth scaling ladder (`CRUXEval-O` jumps +9–12 pts per size tier).
   - **REval** (MIT, 3,152 items) + **EquiBench** (Apache-2.0, 2,400 balanced pairs, zero-exec, report balanced accuracy/MCC) + **LiveCodeBench execution split** (MIT code, clustered CIs).
   - **Static Localization (`Loc-Bench` / non-SWE-Verified fresh repos):** zero execution, zero Docker, isolates localization from tool-use noise.
4. **Zero-Docker Defensive Security Micro-Tasks M1–M5 + Oracle Ladder (`#21`):**
   - **M1–M3** (ASan/UBSan sanitizer report parsing & stack-trace → file/line localization from `ARVO`/`T2L-ARVO`, splitting inside-stack vs outside-stack fixes per `PatchBench`), **M4** (`PrimeVul` paired accuracy + VD-S), and **M5** (candidate patch discrimination trained/tested on execution-labeled `PVBench` / `Assay` incomplete-fix pairs — small models act as rankers/filters per `Intern-Decision-4B`, `2611.16565`).
   - Whenever off-node Docker patching is run later, enforce `#21`'s **L0–L7 Oracle Ladder** (never PoC-only grading — catches 1.83× `PatchBench` / 42.3% `PVBench` / 100% `Assay` false acceptance!).
5. **Host-Native Tier 5b Sandbox + Clean-Room DSSE Receipt (`#23` + Host Audit):**
   - Compile a ~60-line C wrapper using host `gcc 15.2.0` combining `/usr/bin/unshare -U -i -u -n` + **Landlock ABI v8** (`handled_access_fs` + `handled_access_net` + `ABSTRACT_UNIX_SOCKET | SIGNAL`) + `seccomp-BPF` + `prlimit`, paired with clean-room Lean `4.34.1` → `lean4export` → `nanoda` verification, `VLLM_BATCH_INVARIANT=1` 3-concurrency hash checks, and DSSE-signed run manifests.
6. **KernelBench-Verified (`#26` — `arXiv:2607.16241`, native PyTorch 2.14 `uv` venv on B200):**
   - Audit-cleared Blackwell kernel eval slot (hidden 4-distribution anti-reward-hacking suite; **must regenerate baselines on B200** since paper numbers are H200, and **must stop vLLM during timing phases**).
7. **SciCode-Verified (`#18` — `arXiv:2608.04975`, subproblem level, Apache-2.0 / CC BY 4.0) & ChemBench (`2404.01475`, MIT):**
   - Only audit-cleared, permissively licensed science suites with measured 7–8B non-floor signal (`SciCode` must use the Verified/repaired version; **exclude `LeanPhysBench`** due to AI-eval ban and restrict **`UGPhysics`** due to CC BY-NC-SA 4.0!).
