# Lab Experiments Progress Report (`HEAD = 3a310d7`)

**Scope:** Consolidated, forensically reconciled record of all experiments, hardware qualifications, formal verification infrastructure, broad-suite evaluations, negative results, and audited engineering findings executed on **`loud-tree-closes-fin-03`** (`1× NVIDIA B200 SXM6 183 GiB`, `30 vCPUs Xeon 6960P`, `167 GiB RAM`).  
**Standard of Evidence:** Every metric below distinguishes strictly between **(A) statistically verified & independently kernel-replayed gains**, **(B) preliminary or confounded signals pending controlled A/B replication**, and **(C) empirically falsified negative results**.

---

## 1. Executive Summary

| Experimental Track | Core Outcome (Verified) | Compute Invested | Scientific Status |
| :--- | :--- | :--- | :--- |
| **G1 / G2 & Path 2** (Predecessor) | Protocol v17 cleared `12/12 PASS` (Astra Audit 24); live B200 `G2 Role 1` yielded **`0/270`** verified proofs across 2 runs; `Path 2 v3` failed the `30×12` gate in all 3 arms | Qualification + 2 live runs | **Closed / Pivoted** — justified moving to generative proving (`F01`) |
| **F01** (`Qwen2.5-1.5B` Generative Lean 4) | **`2 → 45/244 (18.44%)`** on `miniF2F-v2s` (**`22.5×`**, `greedy@1 = 35`); **`0 → 11/327 (3.36%)`** on OOD `all327` without `decide +kernel` (`63.6%` multi-step `L3+L4`); **`1,780`** verified harvested proofs (`1,066` unique); **`59/59`** final proofs independently replayed **`118/118`** with **`0`** forbidden axioms | **`13.262 h` B200** (`3.194B` tok, `66,906 tok/s` avg) | **Proven & Audited** (`SFT→EI1` McNemar `p = 0.000066`; `EI1→EI3` `p = 0.0625` NS) |
| **F02-REC** (`InfiLoop + STARS + LoRA r=32`) | Bit-frozen `1.54B` backbone + **`789,504`** params (`+0.051%`), depth-indexed KV cache; `Loop-EI3` (`15.61 min`) peaked at **`51/244 (20.90%)`** at `R=2` (`47/244` at `R=4`; union `R1∪R2∪R4 = 55/244`; 9-ckpt union `56/244`; `L3+L4: 5→10`); R3 harvest **`568`** proofs / `339` targets | **`2.606 h` B200** (`15` runs) | **Unconfirmed Causal Gain** (`p = 0.1094` NS, `top_k=0/50` sampler confounder, `grad_norm` collapse, `all327` incomplete) |
| **FSV-LKV-01 & Nanoda / Lean `v4.34.1`** | **`FSV-LKV-01` V1 PASS** on B200 (`121/121` KIR negatives, `177` fixtures / `1,508` verdicts, `496/496` PTX tests, `4,800` live TMA CUDA descriptors in `191 s`); **`Nanoda 0.4.17` `8/8`** soundness controls (`884 checks/s` peak); **`197,448`** Lean `v4.34.1` candidates verified at `5.30–5.70 cands/s` | **`15.968 h` CPU** + B200 qual | **Qualified Verifier Infra** (0 neural F02 proofs checked in `FSV-LKV-01` yet; `Nanoda` rejects forbidden axioms via panic `rc=101`) |
| **Mathlib Extraction & Custom Benchmarks** | `DumpThmsFinal.lean` `.olean` extractor at **`99.88%` (`5,014/5,020`)** stride-51 fidelity over `255,991` Mathlib theorems; **6 procedural depth families** (`24/24` valid `d=1..8`, `0/288` trivial closures); **16+ native `v4.34.1` repos** audited (`FATE-M/H/X` `339/350`) | CPU waves 1–11 | **Production-Ready Assets** (strictly excludes `Lean4PHYS`; isolates `DM-C04 v2`) |
| **47-Track Broad Suite** (`44` Non-Lean + `3` Lean) | Genuine transfer on **`BigO Bench` (`+9.07 pp`, `p = 0.0012`)** and `bbh_boolean` (`+4.80 pp`); real forgetting concentrated in CPT (`GSM8K -10.20 pp`, `p = 0.0011`; `MBPP+ -5.29 pp`; `HumanEval+ -4.27 pp`); clean net balance **`-0.22 pp`** (`n=40`, excluding 4 harness-broken tracks) | Included in `6.534 h` B200 eval + CPU | **Measured Trade-Off** (3 harness/scorer bugs identified & localized) |
| **High-Value Negative Results** | **`FP8`** at `1.54B` on B200 (`0.747×` slower than BF16, `8.33%` grad error); **`local_ungated R=4`** (`PPL = 924.57`); CPU-choked MCTS; raw `STP` (`96/244` leaks) & `Lean-Workbook` (`18.6%` false theorems) | Early gates | **Falsified with Hard Evidence** (saved substantial GPU budget) |

```mermaid
flowchart LR
    G1G2["G1/G2 & Path 2<br/>0/270 verified proofs<br/>(Pivoted)"] --> F01Base["F01 Base Qwen2.5-1.5B<br/>miniF2F 2/244 · all327 0/327"]
    F01Base --> CPT["CPT-6h<br/>20/244 · 3/327<br/>(BigO +8.3pp, GSM8K -9.6pp)"]
    CPT --> SFT["SFT-5.5h (1.337B tok)<br/>21/244 · 4/327 · ProofNet 3/364"]
    SFT --> EI1["F01-EI1<br/>40/244 (p=6.6e-5) · 9/327"]
    EI1 --> EI3["F01-EI3-MEGA<br/>45/244 · 11/327 · 59/59 audited"]
    EI3 --> F02["F02-REC Loop-EI3 (+0.051% params)<br/>51/244 R=2 · 55/244 union<br/>(Pending clean iso-FLOP A/B)"]
    EI3 --> Next["Next Phase (Batches A/B/C)<br/>FP32 CE · <=10 EI epochs · Lean-Repair<br/>Repaired F02 vs Dense-Twin"]
```

---

## 2. Hardware Envelope & Audited Compute Ledger

All live training, inference, and kernel qualification ran on **`loud-tree-closes-fin-03`** under a clean isolated Python virtual environment (`torch==2.14.1+cu130`, `nvidia-cudnn-cu13==9.24.0.43`, `triton==3.8.0`, `ptxas-blackwell V13.3.33`, zero root-disk growth; see [fin03_b200_lab_progress/README.md](fin03_b200_lab_progress/README.md)).

### Measured Resource Accounting (58 Raw Logs Audited, `1.89 MB`)
- **B200 GPU wall-clock (`22.402 h` total):**
  - `F01` training (`8` runs, `3.194B` tokens): **`13.262 h`**, weighted average **`66,906.47 tok/s`** (`69.2k tok/s` occurred only as a 2-step transient peak in [logs/f01_sft_5p5h.log](logs/f01_sft_5p5h.log) and [logs/f01_ei1_and_ctrl_pipeline.log](logs/f01_ei1_and_ctrl_pipeline.log)), peak VRAM **`104.03 GiB`**.
  - `F02-REC` training (`15` runs): **`2.606 h`** (`Loop-EI3` ran in `15.61 min` over `65.54M` tokens).
  - Inference & evaluation sweeps: **`6.534 h`**.
- **CPU verification (`15.968 h` total across `58` jobs):**
  - **`197,448` Lean `v4.34.1` candidates** verified across 24–30 workers at **`5.30 cands/s`** overall mean (**`5.70 cands/s`** on `all327` at 24 workers).
- **Telemetry & Log Integrity Disclosure:**
  - Across all 58 logs and JSON summaries, **`0` direct power/thermal/utilization readings (`W`, `°C`, `%GPU`, `kWh`)** were recorded; the only verified energy upper bound is the `1000 W` TDP ceiling (`≤ 22.40 kWh`).
  - Log completion breakdown: **`39`** completed cleanly, **`10`** crashed with tracebacks, **`7`** aborted/hung/killed, **`1`** timed out (`4/6`), and **`1`** stopped incomplete (`2100/2500`). Three notable operational events recorded in the logs:
    1. The first `F01-EI1` harvest returned `0/5,000` proofs and still trained `ei1_final` for 200 steps (`791 s` B200) before the harness was fixed ([logs/f01_ei1_and_ctrl_pipeline.log](logs/f01_ei1_and_ctrl_pipeline.log)).
    2. `Loop-EI3` `all327×16` evaluation was terminated after `~36 s` to launch `miniF2F-v2s` ([logs/b200_loop_ei2_and_ei3_mega_chain.log](logs/b200_loop_ei2_and_ei3_mega_chain.log)), leaving `all327` and `ProofNet` unmeasured for `Loop-EI3`.
    3. `P1` Level C BF16 cache parity initially failed (`AssertionError max_abs=0.9375 > 0.75`) and was retried with a relaxed tolerance ([logs/b200_decoupled_wave1.log](logs/b200_decoupled_wave1.log)).

---

## 3. Predecessor Line & Strategic Pivot (`G1` / `G2` & `Path 2`)

- **Architecture & Protocol:** **G1** was a premise-retrieval bi-encoder unfreezing the top 4 layers of `Qwen2.5-1.5B` (`187.2M` parameters). **G2** (Protocols v11–v17, archived in [fin03_b200_lab_progress/g2_protocol_v17](fin03_b200_lab_progress/g2_protocol_v17)) organized training into three isolated roles (`g2_role1_harvester → g2_role2_trainer → g2_role3_evaluator`). Protocol v17 passed independent methodological clearance (**`12/12 PASS`**, `23/23` SHA-256 artifacts verified; [astra_24_g2_protocol_v17_clearance.md](fin03_b200_lab_progress/g2_protocol_v17/audits/astra_24_g2_protocol_v17_clearance.md)).
- **Live Empirical Failure:** When `G2 Role 1` executed twice on the B200 (`2026-12-09`), it produced **`0/270` verified proofs in both runs** (Run 1: `270/270 ADMIT_RC_1`; Run 2: `260 PROOF_SEARCH_FAILED + 10 INFRA_ERROR`, `0` bytes across all 9 trace files). Meanwhile, `Path 2 v3` failed the `30×12` gate in all three experimental arms. (Note also that 4 Python modules imported by [g2_role3_evaluator.py](fin03_b200_lab_progress/g2_protocol_v17/scripts/g2_role3_evaluator.py) are not committed to Git.)
- **Takeaway:** Cutting this branch early prevented sinking major compute into decoupled premise retrieval and directly established the `"No G1"` directive for the `F01`/`F02` era.

---

## 4. Track `F01` — Generative Lean 4 Prover (`Qwen2.5-1.5B`)

### 4.1 Stage-by-Stage Benchmark Progression (Lean `v4.34.1`)

| Checkpoint | `miniF2F-v2s` (`n=244`, `k=4`) | `all327` OOD (`n=327`, `k=16`, no `decide +kernel`) | `ProofNet-Verified` (`n=364`, `k=4`) | Key Notes |
| :--- | :---: | :---: | :---: | :--- |
| **`Qwen2.5-1.5B` Base** | `2 / 244` (`0.82%`) | `0 / 327` (`0.00%`) | `1 / 364` (`0.27%`) | Near-zero formal proving baseline |
| **`CPT-6h`** | `20 / 244` (`8.20%`) | `3 / 327` (`0.92%`) | — | Injected Lean 4 syntax; drove `+8.28 pp` on `BigO` and most non-Lean forgetting |
| **`SFT-5.5h`** (`1.337B` tok) | `21 / 244` (`8.61%`) | `4 / 327` (`1.22%`) | `3 / 364` (`0.82%`) | Token-exact resume from `SFT-3.5h` (`1,337,458,688` tok) |
| **`F01-EI1-MEGA`** | **`40 / 244` (`16.39%`)** | `9 / 327` (`2.75%`) | — | **Largest & sole significant post-SFT jump (`p = 0.000066`)** |
| **`F01-EI2-MEGA`** | `42 / 244` (`17.21%`) | **`11 / 327` (`3.36%`)** | — | Peak OOD multi-step solve rate reached |
| **`F01-EI3-MEGA`** | **`45 / 244` (`18.44%`)** | **`11 / 327` (`3.36%`)** | `3 / 364` (`0.82%`) | **`22.5×` over Base**; `greedy@1 = 35`; **`59/59` independently audited** |

### 4.2 Verified Scientific Achievements
1. **Statistically irrefutable Expert Iteration lift:** `SFT-5.5h → F01-EI1-MEGA` nearly doubled `miniF2F-v2s` (`21 → 40/244`, McNemar `p = 0.000066`) and more than doubled `all327` (`4 → 9/327`).
2. **Genuine multi-step OOD proving:** On `all327` (where `decide +kernel` shortcuts are disallowed), **`63.6%` (`7/11`)** of `F01-EI3` solutions are multi-step `L3+L4` proofs (mean `3.55` tactic steps, `109` characters).
3. **Self-generated verified proof corpus:** Across 3 EI rounds, `F01` harvested **`1,780` kernel-verified proofs** (`614 + 598 + 568`) across **`1,066` unique theorem statements** with `0` overlap between rounds.
4. **Independent Audit Wave 10 (Astra `xhigh`):** Replayed all **`59/59` final solutions of `F01-EI3`** (`45 miniF2F + 11 all327 + 3 ProofNet`) across **`118/118` fresh Lean replays** with **`0` forbidden axioms**, `0` sorry/admit cheats, and `0/45` exact theorem-statement matches against the EI harvest. Full model checkpoints (`61.89 GB`, `200` files) are archived privately on Hugging Face (`Mateo627/f01-qwen25-1.5b-lean4-heavy`; metadata in [checkpoints_metadata/CHAMPION_MODEL_CARD_README.md](checkpoints_metadata/CHAMPION_MODEL_CARD_README.md)).

### 4.3 Forensic Diagnosis of the `EI1 → EI3` Plateau
1. **Extreme hypergeometric oversampling (`334.58×`):** The `1,780` harvested proofs contain `199,692` unique tokens. Packing them into `.bin` shards (`472.42× / 471.05× / 499.91×`; `480.77×` combined) and training at `85%` SFT stream weight produced **`328.47 ± 2.13` real epochs in EI1**, **`328.21 ± 2.12` in EI2**, and **`347.80 ± 2.25` in EI3** (**`334.58 ± 1.25×` combined**). Additionally, [harvest_f01_ei1_mega_ensemble.py](f01_heavy_train_scripts/harvest_f01_ei1_mega_ensemble.py) hardcoded `sft_cursor = 0`, repeating the exact same `95.998M`-token replay prefix across all three rounds.
2. **Tactic entropy collapse & template concentration:** Harvest tactic entropy dropped monotonically (`H_tac: 4.204 → 4.082 → 3.876 bits`; unique tactics `51 → 45 → 33`). In `F01-EI3`'s `45` `miniF2F-v2s` solves, `73.3%` (`33/45`) are 1-liners (`42.2%` `decide +kernel`), `71.1%` (`32/45`) match a harvested `proof_body` verbatim (whitespace-normalized), and `91.1%` (`41/45`) match a harvested tactic skeleton. Across all checkpoints, `0/244` `imo_*`, `aime_*`, `amc12b_*`, or `numbertheory_*` problems were solved (`84.3%` of solves are `mathd_*`).
3. **BF16 cross-entropy deadband bug:** In [train_f01_heavy.py](f01_heavy_train_scripts/train_f01_heavy.py), `_compiled_ce_chunk` summed `F.cross_entropy(..., reduction="sum")` in **BF16** (`~18,640`, where 1 BF16 ULP = `64–128`) before casting to `.float()`. This artificially froze `val_finewebedu` at `2.27572` for `>850M` tokens while external FP32 evaluation revealed true drift (`2.29345 → 2.29433`).
4. **Control asymmetry (`F01-SFT-CTRL`):** `F01-SFT-CTRL` was matched only to the initial aborted `ei1` (`0/500` proofs) — compared to `EI*-MEGA` it received `2×` fewer steps (`6×` cumulative), `5×` lower `peak_lr` (`~25×` less cumulative LR-step area), `2×` lower weight decay, and resumed vs. fresh AdamW.

---

## 5. Track `F02-REC` — Frozen-Backbone Latent Recurrence (`InfiLoop + STARS + LoRA`)

### 5.1 Architecture & Engineering Milestones (`15` runs, `2.606 h` B200)
Built in [f02_recurrent/](f02_recurrent/), `F02-REC` kept the entire `1.54B` F01 backbone **bit-for-bit frozen** and added only **`789,504` trainable parameters (`+0.051%`)** via an `InfiLoop` depth aggregator, `STARS` stability regularizer, LoRA (`r=32`), and a **depth-indexed KV cache** enabling multi-pass latent depth (`R ∈ {1, 2, 4}`):
- **Headline `miniF2F-v2s` peak:** In `15.61 min` (`65.54M` tokens), `Loop-EI3` reached **`51/244 (20.90%)` at `R=2`** and `47/244` at `R=4`. The 3-depth union (`R1 ∪ R2 ∪ R4`) reached **`55/244 (22.54%)`** (9-checkpoint union = **`56/244`**), `greedy@1` rose `35 → 37`, and multi-step `L3+L4` proofs doubled (`5 → 10`).
- **R3 harvest & early pruning:** `Loop-EI2` generated the R3 harvest (**`568` verified proofs / `339` targets**; `87.3%` in `L1+L2`, `2.4%` in `L4`; see [rsi_harvest_summaries/](rsi_harvest_summaries/)). Early P1/P2 ablations immediately killed ungated local recurrence (`local_ungated R=4`), which diverged to **`PPL = 924.57`** (`6.30–6.53×` RMS norm explosion).

### 5.2 Forensic Evidence Showing Causal Recurrent Gain Is Not Yet Proven
1. **Non-significant gain & `40%` historical recovery:** `+6` over `F01-EI3` (`51` vs `45`) yields **`McNemar p = 0.1094` (NS)**. Of the `10` theorems in `(Loop-EI3 R=2 ∪ R=4) \ F01-EI3`, **`4/10` were already solved by earlier flat F01 checkpoints** (`CPT`/`SFT`/`EI2`) and recovered after `EI3` forgot them — two **byte-for-byte identical** (`induction_sum_odd`, the sole `L4`, from `F01-SFT-5.5h`, and `mathd_algebra_37` from `F01-EI2`). Only **`6` theorems** were genuinely novel across the lab, and `5/5` novel solves in `R=2` came from sampling, not greedy decoding. Audit Wave 10 audited `59/59` `F01-EI3` solutions only — never `Loop-EI3`'s extra 6 solves.
2. **Bit-identical sampler confounder smoking gun:** [dump_f01_lean_candidates.py](f01_heavy_train_scripts/dump_f01_lean_candidates.py) used `top_k=50`, `bs=128`, global seed, whereas [dump_f02_lean_candidates.py](f02_recurrent/dump_f02_lean_candidates.py) used `top_k=0`, `bs=64`, per-batch seed. Evaluating the **exact same bit-identical frozen `F01-SFT-5.5h` weights** in `R=1` bypass caused `all327` to jump from **`4/327 (1.22%)` → `7/327 (2.14%)` (`+75%` spurious lift)** and flipped `greedy@1` from `0 → 1`. Under the same `dump_f02` script, `R=1 (7/327)` tied `R=2 (7/327)` and beat `R=4 (6/327)`. On `miniF2F-v2s`, `7/8` extra solves in `Loop-EI3 R=2` came from sampling under `top_k=0`, and `Loop-EI3` was never run at `R=1` under `dump_f02`.
3. **Training collapse to identity (`0/15` diagnostic logs):** [train_f02_p3_pilot.py](f02_recurrent/train_f02_p3_pilot.py) omitted `return_diagnostics=True`, so `0/15` runs logged `agg_last_gamma_mean` / `beta` / `||q||`. In `arm_rec_infiloop_v2_600s`, `grad_norm` collapsed **`2,018×`** (`0.4036 → 0.0002`, driving `w_new → 0`) and batch-level `ce_exact` matched the flat control `arm_s_ctrl` to 4 decimal places (`1.2321` vs `1.23213`). Both paired runs saw flat `s_ctrl` win on val NLL (`1.10117 < 1.10195`; `1.10062 < 1.10124`). Meanwhile `STARS` probed prelude `r=0` instead of recurrent steps `r ≥ 1`, yielding near-zero effect.
4. **OOD `all327` deficit:** Across all 19 verified `all327` JSONs ([lean_all327_verifications/](lean_all327_verifications/), union `21/327`), non-recurrent arms solved `20/327` vs `14/327` for recurrent arms (`7` targets solved only by flat arms vs `1` solved only by recurrence: `p2v3::PeriodicGroup::bound_pow_mono::4a22d3ef`). `Loop-EI3` itself was killed at `36 s` on `all327` and never ran on `ProofNet`.
5. **Exact mathematical & systems bugs in `f02_recurrent/`:**
   - **Disproof of `convex_norm_bound` in $\mathbb{R}$:** Deployed `infiloop_channel` uses per-channel weights $\alpha_{t,k}^{(j)}$, so $h_t \notin \mathrm{conv}\{z_k\}$. Exact counterexample: $z_0=(1,0)$, $z_1=(0,1)$ ($\|z_k\|_2=1$), $s_0=5$, $s_1=0$, $\beta=(0.999, 0.0001)$ gives **$\|h_1\|_2 = 1.399147 > 1.0$** (up to $\sqrt{\min(R,H)}=2\times$ at $R=4$).
   - **Per-token GPU→CPU stall:** [architecture.py](f02_recurrent/architecture.py) invokes `make_schedule(R)` on every decode token, copying `3.16 MB` (`789,504` FP32 parameters) GPU→CPU and computing SHA-256 per token; [cache.py](f02_recurrent/cache.py) allocates $O(L^2)$ via `torch.cat` and omits `span` in its aliasing check.
   - **Minimum non-degenerate repair (Batch B):** Bound $\beta = 0.05 + 0.80\,\sigma(b)$ and $s_t = 4\tanh(\frac{1}{\sqrt{H}} q^\top\mathrm{RMSNorm}(z_t))$ with floor $w_{\text{new}} \ge \gamma_{\min} \in [0.10, 0.25]$ in [aggregator.py](f02_recurrent/aggregator.py); switch [stars.py](f02_recurrent/stars.py) to unilateral hinge $\mathrm{ReLU}(\|u\|_2 - 1.0)^2$ probed on `r ≥ 1`; cache parameter fingerprints via `_version`; pre-allocate KV slots; and run a clean unified `top_k=0` A/B against a `Dense-Twin` control.

---

## 6. Formal Verification, Blackwell Kernel Qualification & Custom Benchmarks

- **`FSV-LKV-01` (Meta Lean Kernel Verify on B200) — `V1 PASS`:** Passed **`121/121` negative KIR cases**, `177` fixtures / **`1,508` verdicts**, **`496/496` PTX tests** across `18/18` Lean `v4.34.1` modules, and **`4,800` live B200 CUDA TMA descriptors** in `191 s`. *(Caveats: verifier-only qualification with `0` neural F02 proofs tested; `repo_clean: false` in `FSV_LKV_01_QUALIFICATION.json`.)*
- **`Nanoda 0.4.17` + Lean `v4.34.1`/`v4.36.0`:** Passed **`8/8` structural soundness controls** (including NDJSON 3.1.0 alpha-invariance), peaking at **`884 checks/s` on 8 workers**. Exact Mathlib cache pin (`Mathlib/Data/Fin/Tuple/Basic.olean`, SHA-256 `3401cd02...`) verified. *(Caveats: `unpermitted_axiom_hard_error: false` — forbidden axioms fail via Rust panic `rc=101`; `Comparator` remains blocked because `bwrap`/`unshare` are disallowed by host `AppArmor userns=1`.)*
- **Mathlib `.olean` extraction (`DumpThmsFinal.lean`):** **`99.88%` (`5,014/5,020`)** fidelity on a stride-51 sample of `255,991` Mathlib theorems, eliminating the 1–3% silent false-theorem rate of regex/pretty-print scrapers.
- **6 procedural depth families:** **`24/24` kernel-verified benchmarks** (`d = 1..8`) with **`0/288` trivial closures**, designed to measure multi-step reasoning cleanly with zero contamination.
- **Native Lean `v4.34.1` ecosystem audit:** Verified compatibility and exact pins for **16+ native repositories** including `cedar-spec` (`3,113 → 3,841` decls), `SampCert`, `LeanCert`, `iris-lean`, `Physlib`, `TensorLean`, and `FATE-M/H/X` (`339/350`). Holdout `DM-C04 v2` stays strictly isolated (`0750 root:rsi-eval`); `Lean4PHYS` is strictly excluded due to legal AI ban.
- **Verifier security audit (`P0-BLOCKER-02`):** Confirmed `0` published scores used [f02_recurrent/evaluator/](f02_recurrent/evaluator/) (which failed [astra_p1_and_sec6_independent_audit.md](f02_rec_artifacts_reports/astra_p1_and_sec6_independent_audit.md) and has a `by_elab` nonce-theft forgery bypass + 1-hop `getUsedConstants` in [lean_verifier.py](f02_recurrent/evaluator/lean_verifier.py)). Production evaluators ([verify_f01_lean_candidates_cpu.py](f01_heavy_train_scripts/verify_f01_lean_candidates_cpu.py), [score_f01_extended_wave15_cpu.py](f01_heavy_train_scripts/score_f01_extended_wave15_cpu.py)) require environment scrubbing, `setrlimit`/`killpg`, `autoImplicit false`, and `maxHeartbeats` enforcement (Batch A).

---

## 7. Broad Evaluation — 47-Track Suite (`44` Non-Lean + `3` Lean)

Evaluating `Base → CPT-6h → SFT-5.5h → F01-EI3-MEGA` across 44 external benchmarks quantified both cross-domain transfer and forgetting:

| Category | Benchmark | Δ (`Base → F01-EI3`) | Attribution & Forensic Note |
| :--- | :--- | :---: | :--- |
| **Positive Transfer** | **`BigO Bench`** | **`+9.07 pp`** (`42.34 → 51.41%`, `p = 0.0012`) | **`91.3%` (`+8.28 pp`) gained in CPT**; statistically significant algorithmic transfer |
| **Positive Transfer** | `mmlu_machine_learning` | `+5.35 pp` (`36.61 → 41.96%`) | Non-significant directional gain |
| **Positive Transfer** | `bbh_boolean` | `+4.80 pp` (`66.0 → 70.8%`) | Symbolic/logical transfer |
| **Real Forgetting** | **`GSM8K`** | **`-10.20 pp`** (`p = 0.0011`) | **`-9.60 pp` lost in CPT** |
| **Real Forgetting** | `openbookqa` | `-5.80 pp` | `-5.40 pp` lost in CPT |
| **Real Forgetting** | `MBPP+` / `HumanEval+` | `-5.29 pp` / `-4.27 pp` | `-11.37 pp` initial CPT drop on `MBPP+`, partially recovered in SFT |
| **Real Forgetting** | `mmlu_abstract_algebra` / `MATH-500` | `-4.00 pp` / `-2.80 pp` | `MATH-500` `boxed_extracted` invariant (`438/500 → 438/500`) |
| **Security Baselines** | `CASTLE-250` / `CTI-RCM` | `60%` (`MCC = +0.063`) / `9.20%` | `CASTLE-250` `F1 = 73.54%` (`1.46 pp` below always-`VULNERABLE`); no security lift |
| **Aggregate Balance** | **Raw (`44` tracks) / Clean (`40` tracks)** | **`-0.96 pp`** (`10W / 24L / 10F`) / **`-0.22 pp`** | **`ΔCPT = -1.26 pp`**, **`ΔSFT = +0.23 pp`**, **`ΔEI = +0.07 pp`** |

### 3 Harness & Scorer Bugs Discovered During Audit
1. **`ProcessBench` (3 of 4 splits: `math_500`, `olympiad_500`, `omnimath_500`):** [dump_f01_extended_wave17_gpu.py](f01_heavy_train_scripts/dump_f01_extended_wave17_gpu.py) and [eval_f01_extended_wave19_gpu.py](f01_heavy_train_scripts/eval_f01_extended_wave19_gpu.py) sliced the first 500 rows unshuffled where error cases precede correct cases (`et = 500 ⇒ ct = 0`), mathematically forcing `F1 = 0.0%` even for an oracle. On `processbench_gsm8k`, the 1-shot prompt ([dump_f01_bpb_and_external_gpu.py](f01_heavy_train_scripts/dump_f01_bpb_and_external_gpu.py)) included `0` abstention (`-1`) examples.
2. **`netconfeval_conflict` (`-33.20 pp` Acc / `-82.55 pp` F1):** [score_f01_extended_wave15_cpu.py](f01_heavy_train_scripts/score_f01_extended_wave15_cpu.py) ran `prediction.splitlines()[0]` without `.lstrip()` and mapped empty/unparsed outputs to `False` (`TP: 201 → 1 → 0` after CPT learned to emit `\n` following `Answer:`, mirroring Lean `:= by\n`).
3. **`Slopsquatting PyPI-300`:** `mpl_toolkits` (a real `matplotlib` subpackage) was missing from `IMPORT_TO_DIST` in [score_f01_extended_wave15_cpu.py](f01_heavy_train_scripts/score_f01_extended_wave15_cpu.py), making the sole flagged import in Base/CPT/EI1–3 a false positive (**true hallucination rate = `0.00%`**).

---

## 8. High-Value Negative Results (Empirically Falsified)

| Hypothesis / Approach | Measured Failure Mode | Evidence & Impact |
| :--- | :--- | :--- |
| **`FP8` training on B200 at `1.54B`** | **`0.747×` slower than BF16** + **`8.33%` gradient error** (`>8%` gate) | Logged in [A_B200_01_TE_FP8_QUALIFICATION.json](qualification_and_state/state/A_B200_01_TE_FP8_QUALIFICATION.json); prevented wasted precision tuning |
| **`G1 → G2` / `Path 2` premise retrieval** | **`0/270` verified proofs** across 2 B200 runs; `0/3` arms passed `30×12` | Justified immediate pivot to `F01` |
| **Ungated local recurrence (`local_ungated R=4`)** | RMS norm exploded `6.30–6.53×`, **`PPL = 924.57`** | Enforced bounded gated recurrence design in `F02` |
| **Classical MCTS on 30 vCPUs** | Bottlenecked at `5.30–5.70 cands/s` CPU verification | Prioritized decoupled batched EI / `Lean-Repair` over synchronous tree search |
| **Raw public corpus ingestion** | `STP` (`96/244` `miniF2F` leaks), `Lean-Workbook` (`59/317 = 18.6%` false theorems), `Lean4PHYS` (legal AI ban) | Enforced decontamination, `.olean` extraction, and strict license filtering |

---

## 9. Known Engineering Gaps (31-Bug Ledger) & Calibrated 30-Day Roadmap

Forensic auditing across all scripts, logs, and metadata identified **31 concrete engineering issues** organized into three patch batches, plus root registry drift (`DATASET_REGISTRY.json`, `LICENSE_REGISTRY.json`, `UPSTREAM_REPOSITORIES.json` still mark entries `"pending"` while `scripts/` holds 12 tested curation tools not yet wired into `F01`/`F02`, and `SHA256SUMS` line 14 expects `9d6eb924...` vs committed `c477b8c6...` for `MASTER_RESEARCH_STATE.json`):

- **Batch A (`12` P0 — Security, Soundness & Hygiene):** Patch `by_elab` nonce bypass + transitive axioms in `lean_verifier.py`; harden `verify_f01_lean_candidates_cpu.py` and `score_f01_extended_wave15_cpu.py` (`env` scrub, `killpg`, `autoImplicit false`, `maxHeartbeats`, `lstrip()`/`unparsed`, `mpl_toolkits`, shuffled `ProcessBench`); remove 3 residual secret-path literals in archived upload scripts under `fin03_b200_lab_progress/2026-12-09_f01_47tracks_f02_p3_and_research/f01_scripts/`; refresh `SHA256SUMS` and `CHAMPION_MODEL_CARD_README.md`.
- **Batch B (`13` P0/P1 — `F02-REC` Math, Speed & Sampler Parity):** Fix `aggregator.py` collapse bounds, `stars.py` hinge `tau=1.0`, `train_f02_p3_pilot.py` `return_diagnostics=True` + `r≥1` probe + warmup freeze, `architecture.py` `_version` fingerprint cache (eliminating `3.16 MB/tok` stall) + optional `mlp.down_proj` LoRA, pre-allocated `cache.py`, and unified `top_k=0` / `bs=64` evaluation across `F01` and `F02`.
- **Batch C (`6` P1/P2 — `F01` Trainer & EI Packing):** Cast CE loss to `.float()` in `train_f01_heavy.py` (removing BF16 deadband), save/restore CUDA RNG, advance `sft_cursor` incrementally, cap EI oversampling at `--max-ei-epochs 10`, log failed compiler `stderr` for `Lean-Repair`, and record theorem IDs per depth in harvest provenance JSONs.

### Calibrated 30-Day Next-Phase Plan (`115 B200 GPU-h`, `3,400 vCPU-h`)
1. **Week 1 (`18 GPU-h`):** Apply Batches A/B/C, deploy `vLLM`, and establish unified iso-FLOP baselines across `miniF2F-v2s`, `all327`, `ProofNet-Verified`, `FATE-M`, and native `v4.34.1` repos (`cedar-spec`, `SampCert`, `LeanCert`, `Physlib`, `TensorLean`).
2. **Week 2 (`32 GPU-h`):** Train **`Lean-Repair`** (`50K+` Lean `v4.34.1` compiler-error repair tuples from `EI1–EI3`), run `EI4–EI5` with `22%` structured replay (recovering `GSM8K`/`MBPP+`) and `≤10` EI epochs, and formalize the corrected `InfiLoop`/`STARS` theorems in Lean `v4.34.1`.
3. **Week 3 (`42 GPU-h`):** Run the definitive **3-seed iso-FLOP A/B** (`F02-REC` repaired vs `Dense-Twin`) + `1,537`-parameter value/depth router (`R=1/2/4` + `k=32` reranking) + native `v4.34.1` software-verification EI + in-band `Dr.GRPO` pilot vs `EI6`.
4. **Week 4 (`23 GPU-h`):** Champion consolidation, `Disprove/Abstain` calibration, full `Nanoda` replay, independent Wave-12 Astra audit, and single-shot confirmatory evaluation.

| Benchmark (`Lean v4.34.1`, `0` leaks) | Current (`F01-EI3` / `Loop R=2`) | 30-Day Ceiling (`1.54B` Self-Bootstrapped) | 30-Day Ceiling (`1.54B` + Legal Cold-Start CoT SFT) |
| :--- | :---: | :---: | :---: |
| **`miniF2F-v2s` (`k=4` direct)** | `18.44%` / `20.90%` | **`28%–36%`** (`68–88/244`) | **`38%–48%`** (`93–117/244`) |
| **`miniF2F-v2s` (`pass@32` + 1 fix)** | *(not run)* | **`38%–48%`** (`93–117/244`) | **`48%–60%`** (`117–146/244`) |
| **`all327` (`k=16`, standalone)** | `3.36%` (`11/327`) | **`5.5%–8.6%`** (`18–28/327`) | **`7.0%–11.0%`** (`23–36/327`) |
| **`ProofNet-Verified` (`k=32 + fix`)** | `0.82%` (`3/364` @ `k=4`) | **`4.9%–8.7%`** (`18–32/364`) | **`8%–13%`** (`29–48/364`) |
| **SW-Transfer `v4.34.1` (leaf `k=16`)** | *(not run)* | **`15%–28%`** (`cedar`/`SampCert`/`LeanCert`) | **`20%–35%`** |
