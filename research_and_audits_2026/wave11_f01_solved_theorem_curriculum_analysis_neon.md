# Wave 11 — Forensic Analysis of F01 Solved Theorems, Near-Misses, and Optimal 3-Tier Difficulty Curriculum for 1.5B Lean 4.34.1 Provers (`F01` & `F02-REC`)

**Date (UTC):** 2026-12-09  
**Mode:** Strictly Read-Only Forensic Analysis (0 GPU, 0 mutations to checkpoints/scripts/splits)  
**Pinned Verifier Environment:** Lean `4.34.1` (`lean` SHA-256 `e8baaa71855a616dc351028f3ad2200051b0671f423a1696a100e809302d5550`, `Basic.olean` SHA-256 `3401cd026447514de8b674e9fde2d1f5d88e50a78ea7a763f398ad923f4bfbb2`), double-fresh replay, strict axiom allowlist `{Classical.choice, Quot.sound, propext}`  
**Primary Sources Audited:**
- `/mnt/rsi-lab/logs/cpu_async_lean_verifier_wave1.log`
- `/mnt/rsi-lab/checkpoints/f01_qwen25_15b_lean4_heavy/decoupled_lean_all327/` (`f01_decoupled_summary.json`, all 5 `*_all327_k16_verified.json` & `*_all327_k16_candidates.jsonl`, 26,160 total candidates)
- `/mnt/rsi-lab/logs/cpu_wave15_lean_verify.log` (verified through `Base`, `F01_CPT_6h`, and `F01_SFT_5p5h` at snapshot time; `F01_SFT_CTRL` Wave 1.5 CPU verification still in flight, candidate JSONLs analyzed read-only)
- `/mnt/rsi-lab/checkpoints/f01_qwen25_15b_lean4_heavy/external_eval_w15/` (`*_minif2f_v2s_test.jsonl`, `*_proofnet_verified.jsonl`, `*_wave15_dump.json`, `f01_wave15_extended_scorecard.json`)
- `/mnt/rsi-lab/checkpoints/f01_qwen25_15b_lean4_heavy/{cpt,sft,sft_5p5h,sft_ctrl,ei1}_training_summary.json` & `external_eval*/f01_*_scorecard.json`
- `/mnt/rsi-lab/work/f01_heavy_train/{dataset_manifest.json,hf_mixture_manifest.json,dump_f01_lean_candidates.py,score_f01_extended_wave15_cpu.py,ei1_data/ei1_harvest_summary.json}`
- `/mnt/rsi-lab/work/f02_rec_artifacts/{f02_experiment_registry.json,f02_architecture_and_eval_spec_v01.md}`

---

## Executive Summary

1. **Exact Verified Solve Census Across Three Lean 4.34.1 Benchmarks (39 Distinct Theorems Solved Across the F01 Ladder):**
   - **Unseen Research `all327` (`k=16`: 1 greedy + 15 sampled @ $T=0.7, p=0.95$, non-baseline-solvable targets):**
     `Base` **0/327 (0.00%)** → `F01-CPT-6h` **3/327 (0.92%, 1 greedy)** → `F01-SFT-3.5h` **5/327 (1.53%, 1 greedy)** → `F01-SFT-5.5h` **4/327 (1.22%, 0 greedy)** → `F01-SFT-CTRL` **6/327 (1.83%, 2 greedy; exact McNemar vs Base $p = 0.0312$)**. The **4-checkpoint union solves 10/327 (3.06%)** across 18 total verified proof wins — **67% higher than the best single checkpoint**, exposing severe borderline checkpoint churn.
   - **`miniF2F-v2s test` (`k=4`: 1 greedy + 3 sampled):**
     `Base` **2/244 (0.82%, 1 greedy)** → `F01-CPT-6h` **20/244 (8.20%, 9 greedy; 10× jump, exact McNemar vs Base $p = 4.01 \times 10^{-5}$)** → `F01-SFT-5.5h` **21/244 (8.61%, 12 greedy)** (newly verified in `cpu_wave15_lean_verify.log`, unlocking our first `induction_*` solve `induction_sum_odd` on greedy#0). Union across `Base ∪ CPT ∪ SFT-5.5h`: **25 distinct theorems (10.25%)**.
   - **`ProofNet-Verified` (`k=4`: 1 greedy + 3 sampled):**
     `Base` **1/364 (0.27%, 1 greedy)** → `F01-CPT-6h` **2/364 (0.55%, 0 greedy)** → `F01-SFT-5.5h` **3/364 (0.82%, 0 greedy)**. Union across `Base ∪ CPT ∪ SFT-5.5h`: **4 distinct theorems (1.10%)** — all 4 in undergraduate algebra (`Dummit & Foote` 3/87, `Herstein` 1/47; 0/230 across topology/analysis/linear algebra/Putnam).

2. **The 1.5B Capability Envelope — Hard Quantitative Ceilings:**
   - Every solved theorem on `all327` sits inside a sharp complexity envelope: **statement length 26–106 chars** (median **47.5** vs 74.0 unsolved), **0 typeclass `[...]` binders**, **0 existential `∃` quantifiers**, **0–2 implication arrows** (mean **0.70** vs 1.65 unsolved), and **winning proofs of 1–7 lines (1–8 tactic steps, 41–232 chars)**.
   - On `miniF2F-v2s`, **80.0% (16/20)** of `F01-CPT-6h` solves have **zero hypothesis binders** (vs 28.1% of unsolved); on `ProofNet-Verified`, **100% (4/4)** of union solves have **zero hypothesis binders**.
   - **Five Complete Zero-Solve Deserts on `all327`**: `nat_int_discrete_other` (0/47), `finite_sums_finset` (0/40), `measure_integral_ae` (0/28), `existential_construction` (0/23), and `polynomial_matrix_algebra` (0/14).

3. **Six High-Leverage Diagnosed Failure Modes & Tactic Blind Spots:**
   - **Complete Tactic Blind Spots:** `aesop` (**0.00%** across all 26,160 `all327` candidates), `push_neg` (**0.00%** across all 3 benchmarks), `interval_cases` (**0.00%**), `fin_cases` (**0.07–0.20%**), `norm_cast` (**0.00–0.31%**), and `gcongr` (**1.66–1.89%** on `all327` despite **65.4% (214/327)** of targets being inequalities!).
   - **SFT Over-Scaffolding & Phantom Local-Def Hallucination:** Because `lean4_proof_sft` is 76.1% multi-theorem `OAI` proofs (~183 supervised tokens/proof), `F01-SFT-CTRL` launches **3+ `have` chains on 39.85% (2,085/5,232)** of `all327` attempts while emitting bare `norm_num`/`decide`/`ring`/`linarith` closers on only **2/5,232 (0.04%)**! Worse, it hallucinates non-existent local definitions (`norm_num [coercivityConstant]` failing `1 / 1000 < 1661507 / 1521000000`; `simp [gradient, Real.norm_eq_abs, abs_fderiv]` breaking CPT's winning `simp [gradient]`; `ZMod.mul_assoc` breaking Base's `mul_assoc`).
   - **Trailing-Tactic Overshoot (CPT) vs Clean EOS Termination (SFT):** CPT fails solved-in-spirit goals by appending extra tactics after goal closure (`proofnet-28`, `mathd_algebra_55`, `mathd_algebra_48`), which SFT's proof-masked EOS training directly fixes — driving `miniF2F` greedy@1 from `9 → 12`!
   - **Final-Step Conclusion Drop ("99% Solved"):** On `TriangleRemoval::cube_ge_self` (`1 ≤ C → C ≤ C ^ 3`), `F01-SFT-CTRL` greedy#0 proves `hC2 : C ≤ C ^ 2` and `hC3 : C ^ 2 ≤ C ^ 3` cleanly, then ends with `exact hC3` instead of `exact hC2.trans hC3` / `linarith`!
   - **Hypothesis-Clearing & Shifted-Induction Paralysis:** Infinite tautological `have` loops on implicit equations (`mathd_algebra_181`, `mathd_algebra_251` — never uses `field_simp at h₁; linarith`), and base-0 `induction` instead of `Nat.le_induction` / `Fin.induction`.

4. **Root-Cause Verdict on the Two Headline Jumps:**
   - **`F01-CPT-6h` 10× Jump on `miniF2F-v2s` (`2 → 20/244`):** Genuine **Lean 4.34.1 syntax & decision-procedure phase transition**. 571.1M Lean 4.34.1 CPT tokens crushed Lean 3 syntax (`11.07% → 0.20%`), `rw`-loops (`10.55% → 2.15%`), and `sorry` (`2.05% → 0.00%`), while turning `decide`/`decide +kernel`/`norm_num`/`omega`/`ring`/`linarith`/`nlinarith`/`positivity` from **~0% to 5–20%+**.
   - **`F01-SFT-CTRL` Jump to `6/327` (`2` greedy@1):** **Two-part phenomenon.** The macro jump `Base (0/327) → SFT_CTRL (6/327)` is statistically real ($p = 0.0312$), enabled by SFT's multi-step `intro`/`rw`/`nlinarith`/`constructor` fluency. However, the micro step `SFT-5.5h (4/327, 0 greedy) → SFT-CTRL (6/327, 2 greedy)` ($p = 0.6875$; vs `SFT-3.5h` 5/327, $p = 1.0000$) comes from just **200 ultra-low-LR annealing steps** (`3e-7 → 1e-7`, 52.4M tokens, `val_sft_proof` flat at `1.0779 → 1.0784`, 47.1% greedy#0 byte-identical to `SFT-5.5h`), which **recovered 3 borderline proofs** lost by `SFT-5.5h` (`phase_norm`, `orliczDensity_nonneg`, `abs_planar_second_flux`), cleaner-solved `threshold_bounds`, added 1 new solve (`data_zero_iff`), and dropped 2 (`complex_linear_axis_smooth`, `ratio_le_exp`).

5. **Actionable 3-Tier Stepping-Stone Curriculum for `F01` & `F02-REC`:**
   - Designed to lift `pass@16` EI harvest yield from **0% (EI-1 v1 header-bug failure)** / **~1.8% (raw research statements)** to **35–60% on Tier 1**, **8–20% on Tier 2**, and **2–6% on premise-guided Tier 3**, while mapping Tier 2/3 multi-step goal-state tracking directly onto `F02-REC`'s depth-indexed recurrent passes ($R = 2, 4$) and adding a **22% structured replay mix** (math CoT + Python execution + binary/instruction logic) to eliminate the `NetConfEval` (83%→50%) and `GSM8K`/`MATH-500` cross-domain regressions.

---

## 1. Complete Verified Solve Census Across the F01 Ladder

### 1.1 Headline Ladder Scorecard (`all327`, `miniF2F-v2s`, `ProofNet-Verified`)

| Model Checkpoint | Training Provenance (Incremental) | `all327` (`k=16`) | `all327` Greedy@1 | `all327` 95% Wilson CI | `miniF2F-v2s` (`k=4`) | `miniF2F` Greedy@1 | `ProofNet-Verified` (`k=4`) | `val_sft_proof` BPB | `val_lean_oai` BPB |
|---|---|---:|---:|---|---:|---:|---:|---:|---:|
| `Base` (`Qwen2.5-1.5B`) | Pretrained baseline | **0 / 327** (0.00%) | 0 | [0.00%, 1.16%] | **2 / 244** (0.82%) | 1 | **1 / 364** (0.27%, g=1) | 0.8384 | 0.8537 |
| `F01-CPT-6h` | 5,483 steps, 1.437B tok (571M Lean 4.34.1 + 693M Fine/InfiMath + 173M Edu), LR `3e-5→3e-6` | **3 / 327** (0.92%) | 1 | [0.31%, 2.66%] | **20 / 244** (8.20%) | 9 | **2 / 364** (0.55%, g=0) | 0.5517 | 0.5434 |
| `F01-SFT-3.5h` | +3,244 steps, 850M tok (722M proof-masked SFT [1.35 ep] + 128M replay), LR `1.2e-5→1.2e-6` | **5 / 327** (1.53%) | 1 | [0.65%, 3.53%] | *not in w15* | — | *not in w15* | 0.5173 | 0.5585 |
| `F01-SFT-5.5h` | +1,858 steps, 487M tok (cum. 2.13 ep SFT), LR `1.2e-6→2e-7` | **4 / 327** (1.22%) | 0 | [0.48%, 3.10%] | **21 / 244** (8.61%) | **12** | **3 / 364** (0.82%, g=0) | 0.5172 | 0.5584 |
| `F01-SFT-CTRL` | +200 steps, 52.4M tok (cum. 2.21 ep SFT, seed=44), LR `3e-7→1e-7` | **6 / 327** (1.83%) | **2** | [0.84%, 3.94%] | *verifying* (17/20 CPT cands shared) | *pending* | *verifying* | 0.5172 | 0.5584 |
| **Union (Ensemble)** | All verified checkpoints | **10 / 327** (3.06%) | 3 | — | **25 / 244** (10.25%) | 13 | **4 / 364** (1.10%) | — | — |

> **Important Eval Context on `all327`:** Per `/mnt/rsi-lab/work/f02_rec_artifacts/f02_experiment_registry.json`, the 327 targets are derived from a 427-theorem unseen dev roster **after removing all 49 trivially baseline-solvable theorems**, 2 baseline timeouts, 18 exclusions, and elaboration failures. Thus `all327` contains **strictly non-baseline-solvable unseen research lemmas**, all posed standalone under bare `import Mathlib` with zero local module imports or retrieved premises (`dump_f01_lean_candidates.py`).

### 1.2 Every Solved Theorem on `all327` (10 Distinct Targets, 18 Total Verified Wins)

| # | Challenge :: Theorem (`OAI` Domain) | Chars | Statement (`target_type_str`) | Models Solved (Mode#Idx) | Winning Proof Lines / Tactic Steps | Core Tactic Pattern |
|---:|---|---:|---|---|---:|---|
| 1 | `AtomicGaussian::phase_norm` (`Analysis`) | 70 | `∀ (n : ℕ) (t : ℝ), ‖Complex.exp (-Complex.I * ↑Real.pi * ↑t * ↑n)‖ = 1` | `SFT-3.5h` (`g#0`), `SFT-CTRL` (`g#0`) | 1 / 1 | `simp [Complex.norm_exp, Real.norm_eq_abs, abs_of_pos (Real.pi_pos)]` |
| 2 | `BernoulliNonflatInSeven::norm_positivePart` (`Analysis`) | 26 | `∀ (t : ℝ), ‖max t 0‖ ≤ ‖t‖` | `CPT-6h` (`s#11`), `SFT-3.5h` (`s#11`), `SFT-5.5h` (`s#11`), `SFT-CTRL` (`s#11`) | 4 / 4 | `intro t; by_cases ht : 0 ≤ t; simp [max_eq_left ht]; simp [max_eq_right (le_of_not_ge ht)]` |
| 3 | `Brenier::threshold_bounds` (`Analysis`) | 80 | `∀ (a t : ℝ), 0 ≤ a → \|t\| ≤ 1 → a / 2 ≤ a + a / 2 * t ∧ a + a / 2 * t ≤ 3 * a / 2` | `SFT-3.5h` (`s#7`), `SFT-CTRL` (`s#1`) | 6 / 6 | `intro; constructor; have (abs_le.mp ht); nlinarith` or `linarith [mul_le_mul_of_nonneg_right ...]` |
| 4 | `Conductivity::complex_linear_axis_smooth` (`Analysis`) | 41 | `∀ (r : ℝ), ContDiff ℝ ↑⊤ fun t => ↑r * ↑t` | `SFT-5.5h` (`s#14`) | 3 / 4 | `intro r; have h : ... := by funext t; ring; simpa only [h, contDiff_smul_const] using contDiff_smul_const r` |
| 5 | `CubicTorus::abs_planar_second_flux` (`Geometry`) | 40 | `∀ {x y : ℝ}, x ^ 2 + y ^ 2 ≤ 1 → \|y\| ≤ 1` | `SFT-3.5h` (`s#15`), `SFT-CTRL` (`s#15`) | 3 / 3 | `intro x y hx; have hx' := mul_le_mul_of_nonneg_left hx (sq_nonneg y); nlinarith [sq_abs y, sq_abs x, abs_nonneg y]` |
| 6 | `FourierLLogL::orliczDensity_nonneg` (`Analysis`) | 39 | `∀ (z : ℂ), 0 ≤ ‖z‖ * Real.log (2 + ‖z‖)` | `CPT-6h` (`g#0`), `SFT-5.5h` (`s#4`), `SFT-CTRL` (`g#0` & `s`) | 4 / 4 | `intro z; have hz := norm_nonneg z; have hlog := Real.log_nonneg (by linarith); exact mul_nonneg hz hlog` |
| 7 | `PeriodicGroup::data_zero_iff` (`GroupTheory`) | 55 | `∀ (f : Bool → ZMod 2), f = 0 ↔ f false = 0 ∧ f true = 0` | `SFT-CTRL` (`s#6`) | 7 / 8 | `intro f; constructor; (intro h; simp [h]); (rintro ⟨hfalse, htrue⟩; funext x; cases x <;> simp [hfalse, htrue])` |
| 8 | `SLELowerPositivity::norm_real_gradient` (`Probability`) | 54 | `∀ (u : ℂ → ℝ) (z : ℂ), ‖gradient u z‖ = ‖fderiv ℝ u z‖` | `CPT-6h` (`s#13`) | 3 / 3 | `classical; intro u z; simp [gradient]` |
| 9 | `SwitchChain::fin_eq_zero_value_of_adjacent_eq` (`Probability`) | 106 | `∀ {m : ℕ} (b : Fin (m + 1) → ℝ), (∀ (t : Fin m), b t.succ = b t.castSucc) → ∀ (t : Fin (m + 1)), b t = b 0` | `SFT-3.5h` (`s#5`) | 6 / 6 | `intro m b hb t; induction t using Fin.induction with \| zero => simp \| succ t ih => change b t.succ = b 0; rw [hb, ih]` |
| 10 | `TorsionFreeZeroDivisors::ratio_le_exp` (`Algebra`) | 31 | `149 / 150 ≤ Real.exp (-1 / 150)` | `SFT-5.5h` (`s#14`) | 3 / 3 | `have := Real.add_one_le_exp (-1 / 150); have := Real.add_one_le_exp (-1 / 100); linarith` |

**Cross-Checkpoint Solve Stability Matrix on `all327`:**

| Target | `Base` | `CPT-6h` | `SFT-3.5h` | `SFT-5.5h` | `SFT-CTRL` | Stability Diagnosis |
|---|:---:|:---:|:---:|:---:|:---:|---|
| `norm_positivePart` | ✗ | ✓ (`s#11`) | ✓ (`s#11`) | ✓ (`s#11`) | ✓ (`s#11`) | Rock-solid (`proof_sha256` identical across all 4!) |
| `orliczDensity_nonneg` | ✗ | ✓ (`g#0`) | ✗ | ✓ (`s#4`) | ✓ (`g#0+s`) | Oscillating greedy (`SFT-3.5h` added wrong `mul_comm`; `5.5h` hallucinated `Real.log_add`) |
| `phase_norm` | ✗ | ✗ | ✓ (`g#0`) | ✗ | ✓ (`g#0`) | Oscillating greedy (`5.5h` drifted to `rw` + spurious `.trans_le`) |
| `threshold_bounds` | ✗ | ✗ | ✓ (`s#7`) | ✗ | ✓ (`s#1`) | SFT-unlocked; `5.5h` dropped, `CTRL` improved to `s#1` |
| `abs_planar_second_flux` | ✗ | ✗ | ✓ (`s#15`) | ✗ | ✓ (`s#15`) | Identical `s#15` proof recovered by `CTRL` |
| `norm_real_gradient` | ✗ | ✓ (`s#13`) | ✗ | ✗ | ✗ | **SFT regression:** all 3 SFT models broke `simp [gradient]` by adding hallucinated `abs_fderiv`! |
| `fin_eq_zero_value_of_adjacent_eq` | ✗ | ✗ | ✓ (`s#5`) | ✗ | ✗ | **Fragile induction:** only `3.5h` sampled `induction t using Fin.induction` |
| `complex_linear_axis_smooth` | ✗ | ✗ | ✗ | ✓ (`s#14`) | ✗ | Borderline `s#14` (`CTRL` drifted to `convert! ... .ofReal`) |
| `ratio_le_exp` | ✗ | ✗ | ✗ | ✓ (`s#14`) | ✗ | Borderline `s#14` (`CTRL` drifted to `Real.log_le_iff_le_exp`) |
| `data_zero_iff` | ✗ | ✗ | ✗ | ✗ | ✓ (`s#6`) | Newly unlocked by `CTRL` (`funext x; cases x <;> simp`) |

### 1.3 Every Solved Theorem on `ProofNet-Verified` (4 Distinct) & `miniF2F-v2s` (25 Distinct)

#### `ProofNet-Verified` (`k=4`, verified through `F01-SFT-5.5h`)

| ID | Textbook Exercise | Statement | Solved By | Winning Mechanism / Regression Cause |
|---|---|---|---|---|
| `proofnet-212` | `Dummit_Foote_exercise_1_1_4` | `(n : ℕ) (a b c : ZMod n) : (a * b) * c = a * (b * c)` | `Base` (`g#0`) | `Base` won via `rw [← mul_assoc, mul_assoc]`; CPT & SFT regressed by hallucinating `ZMod.mul_assoc`! |
| `proofnet-211` | `Dummit_Foote_exercise_1_1_2a` | `∃ a b : ℤ, a - b ≠ b - a` | `CPT-6h` (`s#3`), `SFT-5.5h` (`s#3`) | `refine ⟨1, 2, by decide⟩` (also identical on `SFT-CTRL` `s#3`) |
| `proofnet-87` | `Herstein_exercise_4_3_25` | `(I : TwoSidedIdeal (Matrix (Fin 2) (Fin 2) ℝ)) : I = ⊥ ∨ I = ⊤` | `CPT-6h` (`s#1`), `SFT-5.5h` (`s#1`) | `rcases eq_bot_or_eq_top I with h \| h; · rw [h, eq_bot_iff]; simp; · rw [h, eq_top_iff]; simp` |
| `proofnet-28` | `Dummit_Foote_exercise_1_1_3` | `(n : ℕ) : ∀ (x y z : ZMod n), (x + y) + z = x + (y + z)` | `SFT-5.5h` (`s#1`) | `classical; intro x y z; rw [add_assoc]` — **CPT failed via trailing-tactic overshoot** (`apply Polynomial.add_injective ...` after closing goal!) |

#### `miniF2F-v2s test` (`k=4`, 25 distinct solved across `Base [2]`, `CPT-6h [20]`, `SFT-5.5h [21]`)

| Family (Count / Total in Bench) | Solved IDs (`Base` / `CPT` / `SFT-5.5h`) | Dominant Winning Tactic Pattern |
|---|---|---|
| `mathd_numbertheory` (**13 / 60**, 21.7%) | `132` (B,C,S), `81` (C,S), `961` (C,S), `188` (C,S), `45` (C,S), `37` (C,S), `739` (C,S), `202` (C,S), `236` (**S only**), `252` (**C only**), `466` (C,S), `458` (C,S), `301` (**C only**) | **8/13** closed by 1-token `decide` / `decide +kernel` (`236` unlocked by `SFT-5.5h` upgrading `decide` → `decide +kernel` on `1999^2000 % 5 = 1`!); `252` via `norm_num [Nat.factorial]`; `466` via `norm_num [Finset.sum_range_succ, Finset.sum_range]`; `458` & `301` via `omega`. |
| `mathd_algebra` (**7 / 70**, 10.0%) | `616` (**B only**), `182` (C,S), `568` (C,S), `67` (C,S), `247` (C,S), `48` (**S only**), `55` (**S only**) | `ring` / `ring_nf` (`182`, `568`), `rw [h₀, h₁, ...] ; norm_num`/`ring` (`247`, `48`, `67`), `norm_num [h₀, h₁]` (`55` — **CPT failed via trailing `ring`!**), `simp [h₀, h₁]` (`616` — Base only). |
| `custom_algebra` (**3 / 18**, 16.7%) | `algebra_2rootsintpoly_am10tap11eqasqpam110` (C,S), `algebra_3rootspoly_...` (C,S), `algebra_2rootspoly_apatapbeq2asqp2ab` (**C only**) | Pure polynomial identities over `ℂ` closed by `ring` / `ring_nf`. |
| `amc12` (**1 / 45**, 2.2%) | `amc12a_2009_p2` (C,S) | Closed rational arithmetic (`1 + 1/(1 + 1/(1 + 1)) = 5/3`) via `norm_num`. |
| `custom_induction` (**1 / 8**, 12.5%) | `induction_sum_odd` (**S only**, `g#0`!) | `induction n with \| zero => simp \| succ n ih => rw [Finset.sum_range_succ, ih, pow_succ]; ring` (**CPT hallucinated `Nat.succ_sq`!**). |
| `imo` (0/20), `aime` (0/15), `custom_numbertheory` (0/8) | **0 / 43 (0.0%)** | Multi-step competition reasoning (>10 steps, clever substitutions, case analysis, `Nat.le_induction`). |

---

## 2. Structural, Domain, Binder & Tactic Anatomy (Succeeds vs Fails & Near-Misses)

### 2.1 Quantitative Comparison: Solved vs Unsolved Statements

| Structural Dimension | `all327` Solved (10) | `all327` Unsolved (317) | `miniF2F` CPT-Solved (20) | `miniF2F` Unsolved (224) | `ProofNet` Union-Solved (4) | `ProofNet` Unsolved (360) |
|---|---:|---:|---:|---:|---:|---:|
| **Stmt Char Length** (mean / med / max) | **54.2 / 47.5 / 106** | 91.9 / 74.0 / 347 | **82.3 / 70.5 / 199** | 139.4 / 126.5 / 625 | **~68 / 65 / 93** | ~195 / 168 / 900+ |
| **Explicit Var Binders** (mean) | 1.00 | 0.94 | **0.55** | 1.40 | **1.00** | 2.61 |
| **Implicit `{...}` Binders** (mean) | **0.20** | 0.56 | 0.00 | — | 0.00 | — |
| **Typeclass `[...]` Binders** (mean) | **0.00** (max 0) | 0.06 (max 2) | 0.00 | — | 0.00 | high (topological/algebraic) |
| **Hypothesis Binders / `→` Arrows** | **0.70** (max 2) | 1.65 (p90=4, max 8) | **0.35** (**80.0%** zero-hyp) | 1.72 (28.1% zero-hyp) | **0.00** (**100%** zero-hyp) | 0.22 (complex predicates) |
| **Existential `∃` Present** | **0 / 10 (0%)** | 34 / 317 (10.7%) | 0 / 20 (0%) | present | 1 / 4 (concrete witness `1, 2`) | frequent |
| **Finite Sums `∑` / Integrals `∫`** | **0 / 10 (0%)** | 43 sums (13.6%), 23 integrals (7.3%) | 1 (`range 11` literal) + `induction_sum_odd` in SFT | frequent | 0 / 4 | frequent |

### 2.2 Mathematical Structure Buckets on `all327` (Where F01 Succeeds vs Zero-Solve Deserts)

| Mathematical Structure Bucket | Solved / Total | Solve Rate | Shortest Unsolved Target (Diagnostic Example) |
|---|---:|---:|---|
| `finite_types_fin_bool_zmod` | 2 / 14 | **14.3%** | `¬Countable (ℕ → Bool)` |
| `calculus_regularity_deriv` | 2 / 15 | **13.3%** | `LipschitzWith 1 fun t => max t 0` |
| `transcendental_numeric_ineq` | 3 / 60 | **5.0%** | `Real.log 132 < 8` / `Real.pi < 22 / 7` |
| `real_complex_algebra_ineq` | 3 / 84 | **3.6%** | `∀ (x : ℝ), \|x.sign\| ≤ 1` / `∀ {C : ℝ}, 1 ≤ C → C ≤ C ^ 3` |
| `nat_int_discrete_other` | **0 / 47** | **0.0%** | `∀ (x : ℤ) {n : ℤ}, 0 < n → x / n * n ≤ x` |
| `finite_sums_finset` | **0 / 40** | **0.0%** | `∀ (n : ℕ), ∑ j ∈ Finset.range n, 2 ^ j = 2 ^ n - 1` |
| `measure_integral_ae` | **0 / 28** | **0.0%** | `Measurable Real.sign` / `∫ (t : ℝ) in -1..1, \|t\| = 1` |
| `existential_construction` | **0 / 23** | **0.0%** | `∀ (a b : Fin 3), ∃ i, i ≠ a ∧ i ≠ b` |
| `polynomial_matrix_algebra` | **0 / 14** | **0.0%** | `∀ (f : Polynomial ℤ) (q : ℕ), Function.Periodic ...` |
| `pure_closed_numeric` | **0 / 2** | **0.0%** | `1 / 1000 < 1661507 / 1521000000` (literally `norm_num`!) |

*(By `OAI` domain: `Analysis` 5/86 [5.8%], `Probability` 2/54 [3.7%], `Geometry` 1/57 [1.8%], `GroupTheory` 1/17 [5.9%], `Algebra` 1/8 [12.5%]; **0% across** `Combinatorics` 0/45, `MeasureTheory` 0/25, `NumberTheory` 0/24, `Topology` 0/4, `InformationTheory` 0/3, `RingTheory` 0/3, `CategoryTheory` 0/1.)*

### 2.3 Tactic Presence & Generation Health Across All Models

#### A. `all327` (5,232 candidates/model across 327 targets × $k=16$)

| Metric / Tactic | `Base` | `F01-CPT-6h` | `F01-SFT-3.5h` | `F01-SFT-5.5h` | `F01-SFT-CTRL` | Diagnostic Signal |
|---|---:|---:|---:|---:|---:|---|
| Lean 3 syntax pollution | **17.74%** | **0.42%** | 0.42% | 0.65% | 0.57% | 42× drop from CPT |
| `rw` / lemma repetition loop | **8.20%** | **0.61%** | 0.34% | 0.44% | 0.50% | 13–24× drop from CPT |
| Truncated / rambling (>750 ch) | **19.97%** | **4.11%** | 2.92% | 3.02% | 2.94% | Clean length control |
| `sorry` / `admit` | 0.63% | **0.00%** | **0.00%** | **0.00%** | **0.00%** | 100% eliminated |
| `intro` | 38.97% | 79.20% | 83.68% | 83.89% | **83.94%** | Pre-intro `∀` format match |
| `have` | 20.20% | 68.27% | 69.04% | 69.00% | **69.19%** | **39.85% have 3+ `have` chains!** |
| `linarith` | 2.77% | 26.53% | 27.01% | 27.24% | 26.61% | Primary inequality closer |
| `nlinarith` | **0.00%** | 14.79% | **17.62%** | 16.82% | 17.34% | SFT +2.8pp boost |
| `omega` | **0.00%** | 15.46% | 16.28% | 15.90% | 15.44% | Unlocked by CPT |
| `norm_num` | 0.76% | 18.00% | 16.88% | 17.09% | 17.14% | Unlocked by CPT (but only 1 bare!) |
| `positivity` | **0.00%** | 14.64% | 14.77% | 14.91% | **15.73%** | Unlocked by CPT |
| `simpa` | 1.34% | 14.58% | 15.10% | 14.72% | 14.87% | Unlocked by CPT |
| `ring` | 1.26% | 10.76% | 11.77% | 11.33% | 11.28% | Unlocked by CPT |
| `calc` | 2.39% | 8.49% | 10.19% | 9.17% | 9.59% | Unlocked by CPT/SFT |
| `decide` / `decide +kernel` | **0.00%** | 3.80% / 0.04% | 3.57% / 0.02% | 3.71% / 0.04% | 3.77% / 0.02% | Severely under-triggered bare |
| `gcongr` / `field_simp` / `bound` | **0.00%** | 1.89% / 2.35% / 0.46% | 1.70% / 1.78% / 0.48% | 1.66% / 1.78% / 0.29% | 1.72% / 1.87% / 0.31% | **Severely underused on 214 ineqs** |
| **`aesop` / `push_neg`** | **0.00% / 0.00%** | **0.00% / 0.00%** | **0.00% / 0.00%** | **0.00% / 0.00%** | **0.00% / 0.00%** | **TOTAL BLIND SPOT** |

#### B. `miniF2F-v2s` (976 candidates/model) & `ProofNet-Verified` (1,456 candidates/model)

| Tactic / Artifact | `miniF2F` `Base` | `miniF2F` `CPT` | `miniF2F` `SFT-5.5h` | `miniF2F` `CTRL` | `ProofNet` `Base` | `ProofNet` `CPT` | `ProofNet` `SFT-5.5h` | `ProofNet` `CTRL` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Lean 3 syntax / `rw`-loop | 11.07% / 10.55% | **0.20% / 2.15%** | 0.31% / 2.36% | 0.10% / 2.46% | 22.87% / 9.13% | **1.51% / 1.30%** | 0.76% / 0.89% | 0.76% / 0.76% |
| `norm_num` | 0.20% | **19.57%** | 21.11% | **22.54%** | 0.21% | 5.36% | 5.56% | 5.08% |
| `omega` | 0.00% | **18.55%** | 17.62% | 17.21% | 0.07% | 6.18% | 6.80% | 6.46% |
| `ring` / `ring_nf` | 0.92% / 0.10% | **15.88% / 1.84%** | 14.04% / 1.13% | 12.91% / 1.02% | 0.55% / 0.00% | 3.16% / 0.00% | 3.09% / 0.27% | 2.61% / 0.21% |
| `decide` / `decide +kernel` | 0.00% / 0.00% | **8.20% / 1.43%** | **10.55% / 1.95%** | 8.09% / 1.74% | 0.00% / 0.00% | 2.40% / 0.00% | 2.88% / 0.00% | 2.40% / 0.00% |
| `linarith` / `nlinarith` | 1.23% / 0.00% | **11.17% / 6.45%** | 11.37% / 7.27% | 10.55% / **9.32%** | 0.69% / 0.00% | 2.20% / 1.17% | 2.20% / 1.58% | 2.40% / 0.96% |
| `field_simp` | 0.00% | 4.71% | 5.94% | **6.86%** | 0.00% | 0.34% | 0.48% | 0.55% |
| `aesop` / `push_neg` / `interval_cases` | 0 / 0 / 0% | 0.10 / 0 / 0% | 0 / 0 / 0% | 0 / 0 / 0% | 0 / 0 / 0% | 0.07 / 0 / 0% | 0 / 0 / 0% | 0.07 / 0 / 0% |

### 2.4 Six Forensic Near-Miss Failure Archetypes (With Exact Candidate Evidence)

1. **Phantom Local-Definition & Self-Reference Hallucination (SFT Context-Mismatch Artifact):**
   - On `SKFullSupport::coercivity_constant` (`1 / 1000 < 1661507 / 1521000000` — closed by 1-token `norm_num`!), `F01-SFT-CTRL` emitted `norm_num [coercivityConstant]` (`c#0`, `c#1`) and `norm_num [coercivity]` (`c#3`). Across `all327`, **1.38% (72/5,232)** of `CTRL` proofs pass arguments to `norm_num [...]`, and **4.24% (222/5,232)** reference the theorem's own `theorem_name`!
   - On `SLELowerPositivity::norm_real_gradient`, `CPT-6h` won with `classical; intro u z; simp [gradient]`, whereas **all 3 SFT models** appended hallucinated `, Real.norm_eq_abs, abs_fderiv`.
   - On `proofnet-212` (`ZMod n` associativity), CPT & SFT replaced generic `mul_assoc` with non-existent `ZMod.mul_assoc`.
   - **Root Cause:** `lean4_proof_sft` is 76.1% OAI file-extracted proofs where `theorem foo_bound` unfolded a local `def fooBound`, but standalone eval prompts strip local file context (`import Mathlib` only).

2. **Final-Step Conclusion Drop ("99% Solved" Working-Memory Failure):**
   - On `TriangleRemoval::cube_ge_self` (`∀ {C : ℝ}, 1 ≤ C → C ≤ C ^ 3`), `F01-SFT-CTRL` greedy#0 emitted:
     ```lean
     intro C hC
     have hC0 : 0 ≤ C := by linarith
     have hC1 : 1 ≤ C := hC
     have hC2 : C ≤ C ^ 2 := by nlinarith
     have hC3 : C ^ 2 ≤ C ^ 3 := by nlinarith
     exact hC3
     ```
     Both `hC2` and `hC3` are valid! Replacing `exact hC3` with `exact hC2.trans hC3` or `linarith` immediately solves it. A textbook 1.5B shallow-depth goal-tracking slip (and an ideal target for `F02-REC` $R=2,4$!).

3. **Trailing-Tactic Overshoot (CPT Without Proof-Boundary Masking):**
   - `F01-CPT-6h` failed `mathd_algebra_55` (`norm_num [h₀, h₁]\n ring`), `proofnet-28` (`classical; intro x y z; rw [add_assoc]; apply Polynomial.add_injective ...`), and `mathd_algebra_48` (5× `sub_eq_add_neg` when only 2 `-` existed). Proof-masked SFT (`F01-SFT-5.5h`) cleanly terminated all 3 and won all 3!

4. **Over-Scaffolding Trivial Finite / Arithmetic Goals:**
   - On `all327`, `F01-SFT-CTRL` emitted bare 1-line closers (`norm_num`, `decide`, `ring`, `linarith`) on only **2 of 5,232 candidates (0.04%)**, while launching **3+ `have` chains on 39.85%**. Consequently, it missed `SwitchChain::exists_unused_color` (`∀ (a b : Fin 3), ∃ i, i ≠ a ∧ i ≠ b` — closed by bare `decide`), `mathd_numbertheory_101` (`17 * 18 % 4 = 2` — looped on `Nat.mul_comm`), and `mathd_numbertheory_102` (`2 ^ 8 % 5 = 1`).

5. **Hypothesis-Clearing & Implicit Equation Paralysis:**
   - On `mathd_algebra_181` (`(n + 5) / (n - 3) = 2 → n = 11`) and `mathd_algebra_251` (`3 + 1 / x = 7 / x → x = 2`), both CPT and SFT enter an infinite `have h₂ : <same hyp> := by rw [h₁]; field_simp` loop instead of `have hn : n - 3 ≠ 0 := ...; field_simp at h₁; linarith`.

6. **Wrong Induction Principle & Missing Mathlib Numerical Anchors:**
   - **Induction:** `induction_ineq_nsqlefactn` (`4 ≤ n → n ^ 2 ≤ n !`) uses base-0 `induction n` instead of `induction n, h₀ using Nat.le_induction`; `SwitchChain::fin_eq_zero_value_of_adjacent_eq` uses `induction t` on `g#0` instead of `induction t using Fin.induction`.
   - **Numerical Anchors:** Model recalls `Real.add_one_le_exp` (winning `ratio_le_exp`), yet fails `Real.pi < 22 / 7`, `157 / 50 < Real.pi`, `1 / 4 < Real.exp (-1)`, and `Real.log 132 < 8` because it does not recall `Real.pi_lt_d2`, `Real.pi_gt_d2`, `Real.exp_one_lt_d9`, `Real.exp_one_gt_d9`, hallucinating `Real.pi_lt_two_pi` and `pi_le_22_7_div_7`.

---

## 3. Mechanistic Explanation of the Two Headline Jumps

### 3.1 Why `F01-CPT-6h` Jumped 10× on `miniF2F-v2s` (`2 → 20/244`, Greedy `1 → 9`)

This jump is **overwhelmingly statistically significant** (gained 19, lost 1 [`mathd_algebra_616`]; exact two-sided McNemar $p = 4.01 \times 10^{-5}$) and represents a true **Lean 4.34.1 language-and-tactic phase transition**:

1. **Elimination of Base's Lean-3 / Non-Tactic Degeneration:** `Qwen2.5-1.5B` (`Base`) had near-zero fluency in Lean 4.34.1 tactics (`0.00%` `decide`, `omega`, `nlinarith`, `positivity`, `field_simp`; `0.20%` `norm_num`; `0.92%` `ring` on `miniF2F`). It emitted Lean 3 lowercase names (`nat.mod_mul`, `refine'`, `ring_hom.mp` in 11.07% of `miniF2F` and 22.87% of `ProofNet` outputs), circular `rw` loops (10.55%), and `sorry` (2.05%). It solved only 2 trivial `simp` problems (`mathd_numbertheory_132`, `mathd_algebra_616`).
2. **Massive Token-Level Compression on Lean 4.34.1:** 571.1M decontaminated Lean 4.34.1 tokens (`89.5%` OAI modules + `2×` upsampled Mathlib 4.34.1 = 1.67 epochs) co-trained with 693M FineMath-4+/InfiWebMath-4+ tokens dropped `val_lean_oai` BPB from **0.8537 → 0.5434** (-36.4%) and `val_sft_proof` BPB from **0.8384 → 0.5517** (-34.2%), while *improving* `val_finemath4` (0.5917 → 0.5731) and `val_finewebedu` (0.7250 → 0.7193).
3. **Unlocking 4 Decision Procedures That Dominate 0-Hypothesis `miniF2F`:** CPT instantaneously raised `norm_num` (`0.2% → 19.6%`), `omega` (`0% → 18.6%`), `ring`/`ring_nf` (`1.0% → 17.7%`), and `decide`/`decide +kernel` (`0% → 9.6%`). Because **16 of CPT's 20 solved `miniF2F` theorems have 0 hypotheses** (12 `mathd_numbertheory` + 7 `algebra` + 1 `amc12a_2009_p2`), acquiring those 4 automation tactics converted a 0.8% random-`simp` model into an 8.2% (`k=4`) theorem prover overnight.
4. **Why Subsequent SFT (`F01-SFT-5.5h`) Added +3 Greedy@1 (`9 → 12`) & +1 Total (`20 → 21/244`, `ProofNet 2 → 3/364`):** Proof-masked SFT fixed CPT's **trailing-tactic overshoot** (`mathd_algebra_48`, `mathd_algebra_55`, `proofnet-28`), upgraded `decide → decide +kernel` (`mathd_numbertheory_236`), and taught clean `induction + Finset.sum_range_succ + ring` (`induction_sum_odd` on greedy#0!), while losing 3 CPT solves (`301`, `252`, `algebra_2rootspoly_...`) to mild SFT over-specialization (`val_lean_mathlib` loss 0.934 → 0.975).

### 3.2 Why `F01-SFT-CTRL` Jumped to `6/327` (`2` Greedy@1) on `all327`

We must cleanly separate the **statistically real macro gain** from the **low-LR micro oscillation**:

1. **Macro Gain (`Base 0/327 → F01-SFT-CTRL 6/327`, McNemar $p = 0.0312$; `CPT 3/327 → SFT 4–6/327`):** Genuine SFT capability gain. Unlike `miniF2F`, `all327` removes all 49 baseline 1-line solves and formats targets as pre-intro `∀` research lemmas. SFT increased `intro` (`79.2% → 83.9%`), `rw` (`44.4% → 48.8%`), `nlinarith` (`14.8% → 17.3%`), `constructor` (`4.1% → 5.0%`), and `positivity` (`14.6% → 15.7%`), unlocking multi-step analysis/geometry/algebra proofs (`phase_norm`, `threshold_bounds`, `abs_planar_second_flux`, `fin_eq_zero_value_of_adjacent_eq`, `data_zero_iff`, `complex_linear_axis_smooth`, `ratio_le_exp`).
2. **Micro Jump (`SFT-5.5h 4/327 [0 greedy] → SFT-CTRL 6/327 [2 greedy]`):** **NOT statistically significant on its own** (lost=2, gained=4, exact McNemar **$p = 0.6875$**; vs `SFT-3.5h` 5/327: lost=1, gained=2, **$p = 1.0000$**). Look at the exact mechanics:
   - `F01-SFT-CTRL` resumed `sft_5p5h_final` for only **200 steps** (52.4M tokens, LR `3e-7 → 1e-7`, `seed=44`), changing `val_sft_proof` from `1.07788 → 1.07835` (+0.00047 nats; BPB identical at `0.5172`).
   - Across all 327 targets, **47.1% (154/327)** of `greedy#0` outputs and **30.7% (1,506/4,905)** of `sampled#1–15` outputs are **byte-for-byte identical** to `F01-SFT-5.5h`!
   - What those 200 ultra-low-LR annealing steps did was nudge borderline token probabilities back across the verification cliff on **3 previously solved theorems** that `SFT-5.5h` had drifted off during epoch 1.35→2.13 (`AtomicGaussian::phase_norm` greedy#0 from `SFT-3.5h`, `FourierLLogL::orliczDensity_nonneg` greedy#0 from `CPT-6h`, `CubicTorus::abs_planar_second_flux` sampled#15 from `SFT-3.5h`), re-solve `Brenier::threshold_bounds` earlier (`s#1` vs `s#7`), and unlock 1 new theorem (`PeriodicGroup::data_zero_iff` `s#6`), while dropping 2 (`complex_linear_axis_smooth`, `ratio_le_exp`).
3. **Strategic Consequence for EI & `F02-REC`:**
   - **Single-checkpoint evaluation understates true 1.5B capacity by 40% (`6/327` vs `10/327` union)** and **single-checkpoint SFT past ~1.35 epochs (`SFT-3.5h`) is flat on perplexity while churning solved sets**.
   - Therefore, **EI harvesting MUST harvest across a multi-checkpoint / EMA-soup ensemble (`CPT` + `SFT-3.5h` + `SFT-CTRL`)** and train on **curriculum-calibrated on-policy verified proofs**, rather than continuing static offline SFT epochs!

### 3.3 Cross-Domain Transfer & Forgetting Audit (Waves 1.5–1.7)

| External Benchmark | `Base` | `F01-CPT-6h` | `F01-SFT-5.5h` | `F01-SFT-CTRL` | Transfer Verdict |
|---|---:|---:|---:|---:|---|
| `Slopsquat-PyPI300` (AST valid %) | 76.67% | **89.33%** | 89.00% | **90.33%** | **+13.7 pp strong positive transfer** (syntactic discipline) |
| `BigOBench-Static` (%) | 42.34% | **50.62%** | **51.25%** | 50.62% | **+8.9 pp strong positive transfer** (algorithmic/formal analysis) |
| `LiveCodeBench-test6` (%) | 12.50% | **14.29%** | 13.39% | **14.29%** | **+1.8 pp positive transfer** |
| `CASTLE-C250` (F1 %) | 73.68% | 73.49% | 73.54% | 73.54% | Neutral (preserved) |
| `HumanEval+` (pass@1 %) | 31.10% | 29.27% | 26.22% | 27.44% | -3.7 pp mild code-instruction drift |
| `MBPP+` (%) | 62.96% | 51.59% | 57.67% | 57.94% | -5.0 pp (partially recovered in SFT) |
| `MATH-500` / `GSM8K-500` (%) | 30.2% / 62.4% | 26.8% / 52.8% | 27.8% / 54.8% | 26.2% / 52.4% | -4 to -10 pp informal math CoT drift |
| `NetConfEval-Conflict` (Acc / F1 %) | **83.0% / 82.6%** | **50.0% / 0.8%** | **49.8% / 0.0%** | **49.8% / 0.0%** | **Severe binary-decision collapse** (always abstains/predicts negative!) |

**Takeaway:** Formal Lean 4 training **positively transfers** to code syntactic rigor (`Slopsquat` +13.7pp), algorithmic complexity reasoning (`BigOBench` +8.9pp), and competitive code (`LiveCodeBench` +1.8pp), **but** CPT/SFT with only pure prose/math replay (`FineMath4` + `FineWeb-Edu`, 0% short-answer classification/instruction or Python execution replay) collapses binary yes/no instruction calibration (`NetConfEval`) and erodes informal math CoT formatting (`GSM8K`, `MATH-500`).

---

## 4. Optimal 3-Tier Stepping-Stone Theorem Difficulty Curriculum (Calibrated for 1.5B Lean 4.34.1 `F01` & `F02-REC`)

### 4.1 Core Design Principles Derived Directly From Forensics

1. **100% Standalone Lean 4.34.1 Preflight Gate (Fixes EI-1 v1 `0/500` Yield):** Every candidate theorem MUST pass `lean` compilation with `:= by sorry` under bare `import Mathlib` (plus allowed `open` / `universe` lines, zero local `OAI` defs) *before* GPU sampling. Hard-assert zero overlap against `all327`, `f02_dev_preflight_manifest.json`, `miniF2F-v2s`, `ProofNet-Verified`, and sealed test closures.
2. **Dual-Format Normalization (Bridges `all327` ↔ `miniF2F`/`ProofNet`):** Format every tier **50% in pre-intro quantifier form** (`theorem t : ∀ (x : ℝ), P x := by`, matching `all327`) and **50% in binder-before-colon form** (`theorem t (x : ℝ) : P x := by`, matching `miniF2F`/`ProofNet`). This eliminates binder-style mismatch and prevents `intro` reflex errors.
3. **Shortest-Verified-Proof Selection & Anti-Bloat Filter (Cures 39.85% `have`-Chain Over-Scaffolding):** During EI harvesting (`k=16`), when multiple candidates verify, **select the shortest verified proof** (by token count, breaking ties by lowest line count) and **reject** any proof containing unused `have` bindings, tautological `have h := h` loops, or redundant rewrites.
4. **Hard Negative Filters Against Phantom Local-Def Arguments:** Scrub or rewrite training pairs where `norm_num [localDef]` or `simp [localDef]` relies on a file-local constant not present in standalone `import Mathlib` prompts. Never include self-referential theorem names.

### 4.2 The 3-Tier Curriculum Specification

| Dimension | **Tier 1: 1–3 Tactic Warmups** ("Zero-Overthinking Automation & Primitives") | **Tier 2: 4–8 Tactic Core Frontier** ("1.5B High-Yield Algebra, Analysis & Induction") | **Tier 3: Research Lemma Decomposition & Premise-Guided Proofs** ("Breaking the 8-Tactic / 106-Char Wall") |
|---|---|---|---|
| **Statement Length** | **20–90 chars** | **60–160 chars** | **100–280 chars** |
| **Binders & Hypotheses** | 0–2 vars, **0–1 hyps**, 0 `[...]` instances | 1–3 vars, **1–3 hyps**, 0–1 simple `[...]` | 2–5 vars, **2–5 hyps**, arbitrary Mathlib typeclasses |
| **Target Proof Budget** | **1–3 lines / 1–3 tactic steps** ($\le 50$ proof tokens) | **4–8 lines / 4–8 tactic steps** ($50\text{--}160$ proof tokens) | **8–20 lines / 8–20 tactic steps** ($150\text{--}384$ proof tokens; bump `max_new_tokens` 256→384!) |
| **Prompt Context** | Bare `import Mathlib` (no hints) | Bare `import Mathlib` (75%) + Top-4 retrieved Mathlib signatures (25%) | **Premise-guided header**: `-- Relevant Mathlib lemmas:` with **Top-$K$ ($K=4\text{--}8$)** BM25/dense-retrieved Mathlib 4.34.1 signatures (50% with premises, 50% premise-dropout for standalone generalization!) |
| **Target Tactic Skills (Directly Closing Every Blind Spot)** | • Bare 1-line closers: `norm_num`, `decide`, `decide +kernel`, `ring`, `ring_nf`, `omega`, `linarith`, `positivity`, `aesop`, `rfl`<br>• Missing tactics: `push_neg`, `fin_cases`, `interval_cases`, `norm_cast`, `gcongr`<br>• Exact Mathlib numeric anchors: `Real.pi_lt_d2`, `Real.pi_gt_d2`, `Real.exp_one_lt_d9`, `Real.add_one_le_exp`, `Real.log_nonneg`<br>• `max`/`abs`/`Real.sign`/`Fin n` 2-step case splits | **6 Zero-Solve Desert Modules:**<br>1. *Hypothesis-clearing algebra:* `field_simp at h; linarith`, `nlinarith [sq_nonneg ...]`, `abs_le`, `mul_le_mul_of_nonneg_*`, transitive `h1.trans h2` (fixes `cube_ge_self`, `mathd_algebra_181/251`)<br>2. *Typed & shifted induction:* `Fin.induction`, `Nat.le_induction`, `Finset.sum_range_succ` + `ring`/`omega` (fixes `0/40` sums & `0/8` miniF2F induction)<br>3. *Transcendental chains:* `calc` + `exp`/`log`/`pi`/`tanh`/`sin` + `gcongr`/`linarith`<br>4. *Constructive `∃` & extensionality:* `refine ⟨w, ?_⟩`, `funext`, `ext`, `cases x <;> simp` (fixes `0/23` existentials)<br>5. *Regularity/measurability:* `ContDiff.*`, `Continuous.*`, `Measurable.*`, `LipschitzWith` (fixes `0/28` measure/calc)<br>6. *Discrete `ℕ`/`ℤ`/`ZMod`:* `Int.ediv_mul_le`, `Nat.mod_eq_of_lt`, `dvd_trans`, `omega` (fixes `0/47` discrete) | • **Bounded `have` subgoal decomposition**: 2–4 *essential* intermediate `have` milestones (explicitly teaching how to chain `h1` → `h2` → `exact h1.trans h2` / `linarith [h1, h2]`)<br>• **Multi-lemma Mathlib composition**: `MeasureTheory.integral_*`, `Filter.Tendsto`, `Polynomial.eval`, `Finset.sum_le_sum`, `Matrix` / `TwoSidedIdeal` / `Subgroup` algebra<br>• **Subgoal-level hindsight relabeling (STP / Subgoal-EI)**: Every failed `all327`-like train proof whose intermediate `have h_k : T_k := by ...` compiles cleanly in Lean 4.34.1 gets extracted as a standalone verified Tier 1/2 stepping-stone theorem! |
| **Verified Clean Data Sources (Train-Only, Strictly Decontaminated)** | • Filtered Mathlib 4.34.1 short lemmas ($\le 3$ tactics, stripped of local context)<br>• Clean OAI train allowlist standalone lemmas ($\le 90$ chars, preflighted)<br>• **Lean Workbook** / **NuminaMath-Lean** / **Goedel-Pset** filtered to Lean 4.34.1 preflighted 1–3 step problems<br>• Synthetic parameter-perturbed numeric/finite drills (`Fin k`, `ZMod m`, `Real.pi`/`exp` bounds) | • Preflighted **Lean Workbook** & **NuminaMath-Lean** algebra/inequality/induction subset (4–8 tactics)<br>• Clean OAI train allowlist standalone lemmas (60–160 chars, preflighted)<br>• Mathlib 4.34.1 medium proofs (4–8 tactics) across `Analysis`, `MeasureTheory`, `Finset`, `Polynomial`, `NumberTheory`<br>• **Hindsight subgoal lemmas** extracted from Tier 3 train traces | • Clean OAI train allowlist standalone research lemmas (100–280 chars, preflighted, with retrieved Mathlib signatures)<br>• Mathlib 4.34.1 multi-step lemmas (8–20 tactics)<br>• **PutnamBench-train / Olympiad-train / STP-style decomposed subgoal chains** (zero overlap with `miniF2F-v2s`, `ProofNet-Verified`, `all327`, sealed tests) |
| **Target 1.5B `pass@16` EI Yield** | **35% – 60%** (high-volume reflex calibration) | **8% – 20%** (maximum RL/EI gradient-variance efficiency!) | **2% – 6%** (frontier pushing; **5–12%** with Top-$K$ premise hints!) |
| **Optimal Sampling Budget** | `k = 4` (1 greedy + 3 sampled) | **`k = 16`** (1 greedy + 15 sampled @ $T=0.7\text{--}0.85$) | **`k = 16–32`** + **multi-checkpoint ensemble harvesting** (`CPT` + `SFT-3.5h` + `SFT-CTRL`) |

### 4.3 Dynamic Curriculum Schedule Across EI Rounds & `F02-REC` Depth Calibration

#### A. Phased Mixture Ratios Across Training / EI Cycles (78% Formal Lean + 22% Cross-Domain Replay)

| Phase / Stage | Tier 1 (1–3 tac) | Tier 2 (4–8 tac) | Tier 3 (Decomp + Premise) | Replay: Math CoT (`FineMath4` + Competition) | Replay: Code/Exec (`Python` AST + IO) | Replay: Short-Format Logic / Binary Decision |
|---|---:|---:|---:|---:|---:|---:|
| **EI-1 (Warmup & Reflex Reset)** | **32%** | **36%** | **10%** | 10% | 6% | 6% |
| **EI-2 (Frontier Expansion)** | **20%** | **40%** | **18%** | 10% | 6% | 6% |
| **EI-3 / RL (Research & Premise)** | **14%** | **34%** | **30%** | 10% | 6% | 6% |

- **Why the 22% Structured Replay Mix Matters:**
  - `10%` Math CoT + **paired informal-formal proof sketches** (10–15% of Tier 2/3 proofs preceded by a 2–4 line `/- Proof plan: ... -/` comment) reverses the `MATH-500` (-4pp) & `GSM8K` (-10pp) drift while improving multi-step formal planning.
  - `6%` Verified Python/algorithmic replay preserves `Slopsquat` (+13.7pp) and `BigOBench` (+8.9pp) while recovering `HumanEval+` (+3.7pp) and `MBPP+` (+5.0pp).
  - `6%` Short-format binary/MCQ/conflict-detection logic replay specifically cures the **`NetConfEval-Conflict` collapse (`83.0% → 49.8%`, F1 `82.6% → 0.0%`)** caused by monotonic long-proof generation priors.

#### B. Specific Calibration for `F02-REC` (Tied 4-Layer Latent Recurrence at Depth $R \in \{1, 2, 4\}$)

Per `/mnt/rsi-lab/work/f02_rec_artifacts/f02_architecture_and_eval_spec_v01.md`, `F02-REC` executes a tied 4-layer block $R$ times with depth-indexed KV slots `cache[(i, r)]` ($R=1$ reproduces `F01` exactly; $R=2, 4$ trade 1.14× / 1.43× KV cache for deeper per-token latent computation). Our forensics directly dictate how to calibrate the 3-tier curriculum for `F02-REC`:

1. **Depth-Matched Curriculum Routing (Maximize Marginal Value of Extra Recurrent Passes):**
   - **Tier 1 → Train predominantly at $R=1$ (70% $R=1$, 30% $R=2$):** 1–3 tactic closers (`decide +kernel`, `ring`, `norm_num`, `omega`) are pure pattern-recognition reflexes where `F01` already achieves high accuracy once trained; running $R=4$ wastes FLOPs and risks over-thinking (analogous to `F01-SFT`'s `have`-chain bloat). Keeping Tier 1 anchored at $R=1$ preserves exact $R=1$ parity and fast greedy reflexes.
   - **Tier 2 → Train balanced across $R \in \{1, 2, 4\}$ (20% $R=1$, 45% $R=2$, 35% $R=4$):** Tier 2 targets the **exact working-memory failures** observed in `F01` — chaining `hC2` and `hC3` into `hC2.trans hC3` (`cube_ge_self`), maintaining the inductive hypothesis across `Fin.induction` / `Nat.le_induction`, and checking denominator non-zeroness before `field_simp at h₁; linarith`. This is where latent recurrence $R=2$ provides maximal pass@16 lift per FLOP!
   - **Tier 3 → Prioritize $R=2$ and $R=4$ (10% $R=1$, 35% $R=2$, 55% $R=4$):** Premise selection over Top-$K$ retrieved Mathlib signatures and 2–4 milestone `have` decomposition require multi-hop symbolic binding inside a single forward pass before committing to the next tactic token — the exact regime where `F02-REC` at $R=2, 4$ should separate from iso-parameter `F01` at matched inference compute!
2. **Equal-Compute Inference Calibration (`k` vs `R` Frontier):**
   - Because `all327` showed **88% of `F01` wins come from sampled candidates (`#1–15`) rather than greedy (`#0`)**, `F02-REC` evaluation and EI harvesting should pair **$R=2$ with $k=12\text{--}16$** (not greedy-only $R=4, k=1$!) and allocate **higher temperature diversity ($T \in \{0.6, 0.8\}$ split)** across the $k-1$ samples alongside **shortest-verified-proof EI filtering**.
3. **Hyperparameter Guardrails From F01 Ladder Ablations:**
   - **Cap per-round SFT/EI exposure to $\le 1.0\text{--}1.35$ epochs** (`F01-SFT-3.5h` at 1.35 epochs hit the knee of `val_sft_proof` at `1.0788`; pushing to 2.13–2.21 epochs yielded `0.0009` nats gain while inducing checkpoint churn).
   - **Use fresh on-policy EI tokens at $\ge 20\text{--}30\%$ of the batch** (matching `run_f01_ei1_harvest_v2.py`'s fail-closed 20% EI + 80% base SFT ratio, upgraded to our 3-tier mix with shortest-proof deduplication) and **moderate peak LR (`3e-6 → 3e-7`)** per EI round (avoiding `F01-SFT-CTRL`'s ultra-tiny `3e-7 → 1e-7` 200-step regime which mostly oscillates weights without learning new tactic families).
   - **Increase `max_new_tokens` from `256` to `384`** for Tier 3 harvesting and evaluation so 8–15 tactic proofs never clip at the final closing line.

---

## 5. Immediate Verification Checklist & Quantitative Success Targets

Before launching EI-1 v2 (`F01`) or P3/P4 `F02-REC` training under this 3-tier curriculum, gate the pipeline on 5 measurable KPIs:

1. **Preflight Elaboration Yield:** **100%** of sampled EI targets compile with `:= by sorry` under bare `import Mathlib` (eliminating EI-1 v1's `0/500` failure).
2. **EI-1 Harvest Throughput (`k=16`):** **$\ge 40\%$** unique theorem solve rate on Tier 1, **$\ge 10\%$** on Tier 2, **$\ge 3\%$** on premise-guided Tier 3 → targeting **$\ge 1,500\text{--}3,000$ distinct verified on-policy proofs** per harvest wave.
3. **Tactic Diversity Health Check (Post-EI-1 on `all327`):**
   - `aesop` usage rises from `0.00%` → **2–6%**; `push_neg` from `0.00%` → **1–3%**; `gcongr` from `1.7%` → **5–10%**.
   - Bare 1-line closers on short goals rise from `0.04%` → **$\ge 3\%$**; `3+ have`-chain bloat drops from `39.9%` → **$\le 25\%$**; phantom `norm_num [localDef]` & self-ref theorem calls drop from `5.6%` → **$< 1.0\%$**.
4. **Formal Eval Targets (Strictly Unseen Held-Out Benchmarks):**
   - `all327` (`k=16`): **`6/327` (1.83%) → `14–22/327` (4.3–6.7%)** (converting the 10-theorem union + near-misses like `coercivity_constant`, `cube_ge_self`, `exists_unused_color`, `pi_upper`, `one_quarter_lt_exp_neg_one`, `abs_real_sign_le_one`, `sum_range_two_pow` into reliable single-checkpoint solves).
   - `miniF2F-v2s` (`k=4`): **`21/244` (8.61%) → `35–50/244` (14–20%)** (clearing the easy `mathd_numbertheory`, `mathd_algebra` equation-clearing, and `induction_*` tiers).
   - `ProofNet-Verified` (`k=4`): **`3/364` (0.82%) → `8–15/364` (2.2–4.1%)** (breaking out of 0% on `Rudin`/`Munkres`/`Axler`).
5. **Cross-Domain Non-Regression Gate:** Restore `NetConfEval-Conflict` F1 from `0.0%` → **$\ge 75\%$**, recover `GSM8K-500` $\ge 58\%$ and `MATH-500` $\ge 29\%$, while preserving `Slopsquat` $\ge 89\%$ and `BigOBench` $\ge 50\%$.
