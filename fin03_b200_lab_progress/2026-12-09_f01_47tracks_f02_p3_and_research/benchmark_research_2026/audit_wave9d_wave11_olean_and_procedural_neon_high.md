# Independent Forensic Audit — Wave 11 Local `.olean` Theorem Extractor & Procedural Depth-Controlled Lean 4.34.1 Theorem Families

**Auditor:** Gemini 4 Neon (High) — Independent Read-Only CPU Forensic Audit  
**Date:** 2026-12-09  
**Execution Constraints Verified:** Zero GPU used · Zero mutation of input files · Zero access to protected confirmation splits  
**Environment Verified:** Lean `4.34.1` (`commit 5045d0056413266e57c625dcd7c365b10e377c52`), `/opt/research_cache/oai_kernel_v4341` (`mathlib @ d13f23b723b8a846827a245b89c10fc7d3f11612`, `aesop @ 355695d523e41d0554926416cba2a2b3544fbbc9`)

---

## 0. Cryptographic Integrity & Overall Verdicts

### Input File SHA-256 Verification (Before & After Audit)

| Input Artifact | Expected SHA-256 | Verified Before & After SHA-256 | Mutation Status |
|---|---|---|---|
| `wave11_local_olean_theorem_extractor_design_neon.md` | `8f3342e9c154c6d43d2caa68b02252450a899e4db1a76350fc00d5253198029a` | `8f3342e9c154c6d43d2caa68b02252450a899e4db1a76350fc00d5253198029a` | **INTACT (0 bytes changed)** |
| `wave11_procedural_depth_lean4341_theorems_astra_xhigh.md` | `500f54cc54f64b15ad52f40d793d8bd76da50a3f04d46b295f8f787680056284` | `500f54cc54f64b15ad52f40d793d8bd76da50a3f04d46b295f8f787680056284` | **INTACT (0 bytes changed)** |

### Executive Verdicts

| Audited Report | Overall Verdict | Sub-Verdict Breakdown |
|---|---|---|
| **Report 1:** `wave11_local_olean_theorem_extractor_design_neon.md` | **PASS WITH CORRECTIONS** *(Blocked for EI2/GRPO rollout until 3 blocking gates land)* | • Local `.olean` inventory & allowlist disjointness: **PASS**<br>• Core `.olean` metaprogramming & throughput architecture: **PASS**<br>• Typeclass-instance preservation (`checkElab` soundness): **FAIL** (`1.2%–3.0%` silent corruption, emitting **provably FALSE** & tautological statements)<br>• Anti-reward-hacking (`import Mathlib` self-lookup & name leak): **FAIL** (`5/5` showcase one-shot by `exact <leaked_name>`; `35.8%` are `@[simp]` lemmas)<br>• Cross-benchmark overlap claim (`"0 overlap"` vs `ProofNet-Verified`/`miniF2F-v2s`/`PutnamBench`/`all327`): **FAIL** (16 verified 1-line Mathlib overlaps across `ProofNet-Verified`, `all327`, `miniF2F-v2s`) |
| **Report 2:** `wave11_procedural_depth_lean4341_theorems_astra_xhigh.md` | **PASS WITH CORRECTIONS** *(Blocked for Sealed C0 & `F02-REC` `R=1/2/4` attribution until C0 families & 12-state panel are hardened)* | • Lean 4.34.1 formal soundness (`#print axioms`), 24 canonical proofs, 7 positive & 6 negative controls: **PASS** (`rc=0`, standard axioms only)<br>• Bare-tactic resistance (12 bare tactics incl. `decide`, `bv_decide`, `tauto`, `aesop`, `grind`, `group`, `abel`): **PASS** (`0/24` solved)<br>• Compound / depth-collapsing shortcut resistance: **FAIL on ALL THREE Sealed C0 families (3, 4, 6)** and **Family 2 (`d=1,2,4`)**; **PASS on Family 1 (`d=1..8`) & Family 5 (`d=2..8`)**<br>• 12-state machine isolation of latent depth `R=1/2/4` on `F02-REC`: **FAIL** (collapsed by identical 10-line `Nat.rec 12` + `decide +revert` kernel-offload boilerplate across `d=1,2,4,8`; 1-to-1 reachable-cardinality & base-rate confound `16.7%→75.0%`; non-uniform `.state` BPE tokenization) |

---

## 1. Forensic Audit of Report 1: `wave11_local_olean_theorem_extractor_design_neon.md`

### 1.1 Independently Confirmed Claims (PASS)

1. **Local `.olean` inventory & pinned commits:** Independently verified `/opt/research_cache/oai_kernel_v4341` contains exactly **8,929 `.olean` files**, including **8,530 `Mathlib.*`** modules and **0 `OAI.*`** modules, pinned to `mathlib @ d13f23b723b8a846827a245b89c10fc7d3f11612` and `aesop @ 355695d523e41d0554926416cba2a2b3544fbbc9` under Lean `4.34.1` (`5045d0056413266e57c625dcd7c365b10e377c52`).
2. **Allowlist counts & strict disjointness (read-only count/set check):** Confirmed `clean_oai_modules_allowlist.json` has **84,887** `OAI.*` modules, `exclusive_dev_module_allowlist.json` has **8,231** exclusive dev modules (`139,618` total indexed), and `|clean_oai ∩ exclusive_dev| = 0`.
3. **Blueprint throughput reproduction:** Running Report 1's exact `stripHead`, `isResearchMod`, `isCleanThm`, `renderThm`, and `checkElab` logic on `SHARD_IDX=7 / NUM_SHARDS=17 / LIMIT=500` exactly reproduced `TRIED=547, PASSED=500 (91.4%)`.

### 1.2 Blocking Defect #1 — Silent Typeclass-Instance Corruption Emits Provably FALSE & Tautological Statements (`FAIL`)

Report 1's `checkElab` gate (lines 177–182) **only verifies that the pretty-printed declaration parses and elaborates without errors (`!st.messages.hasErrors`)**. It **never checks kernel type equivalence** between the original kernel `TheoremVal.type` and the re-elaborated declaration's kernel type.

Because `opts` (lines 196–198) leaves `pp.explicit = false` to preserve idiomatic notation, **every implicit typeclass instance argument is omitted in the printed theorem body**. When a theorem binds multiple or non-canonical instances of the same typeclass (e.g., `{A B : Preorder α}`, `{t₁ t₂ : TopologicalSpace X}`, `(h : DecidablePred p) [DecidablePred p]`, or explicit `OfNat`/`SemilinearMapClass` instances), re-elaboration silently synthesizes the **last local or canonical global instance for every occurrence** — passing `checkElab` with **zero errors (`rc=0`)** while silently corrupting the mathematical statement into a **false (unprovable) proposition or a trivial tautology**.

#### Independent Kernel-Equivalence Measurement (`Lean.addDecl` with `mkConst origName`)

We instrumented Report 1's exact 56-line extractor with a kernel verification step attempting to add `origName.{lvls}` as a proof term of the re-elaborated theorem `newVal.type`:

| Audit Slice | Tried | Passed `checkElab` | Exact Kernel Match | Silent `TYPE_MISMATCH` | Other Kernel Fail | `@[simp]` Lemmas | `False`/`Empty` Mentions |
|---|---:|---:|---:|---:|---:|---:|---:|
| Report 1's own `SHARD_IDX=7/17` (`LIMIT=500`) | 547 | 500 | 494 (98.8%) | **5 (1.0%)** | **1 (0.2%)** (`List.get_insertIdx_of_lt` auto-param `:= by grind`) | **179 (35.8%)** | 1 |
| 14-module stress suite (`Order`, `Topology`, `Module`, `Small`, `Cardinal`, `ULift`, `Equiv`, etc.) | 1,419 | 1,176 | 1,141 (97.0%) | **35 (3.0%)** | 0 | **317 (27.0%)** | 21 |

#### Concrete Smoking-Gun Corruptions That Passed `checkElab` (`rc=0`)

1. **Provably FALSE statements admitted as valid training targets:**
   - `Mathlib.Order.Basic :: Preorder.ext` emitted as:
     ```lean
     theorem thm_Preorder_ext.{u_2} {α : Type u_2} {A B : Preorder α}
         (H : ∀ (x y : α), x ≤ y ↔ x ≤ y) : A = B := by sorry
     ```
     Both sides of `x ≤ y ↔ x ≤ y` synthesize instance `B`, making `H` identically `Iff.rfl` and claiming **every two preorders `A, B` on `α` are equal**.
   - `Mathlib.Topology.Basic :: TopologicalSpace.ext_iff` emitted as:
     ```lean
     theorem thm_TopologicalSpace_ext_iff.{u} {X : Type u} {t t' : TopologicalSpace X} :
         t = t' ↔ ∀ (s : Set X), IsOpen s ↔ IsOpen s := by sorry
     ```
     Both `IsOpen s` calls synthesize `t'`, claiming **every two topologies `t, t'` on `X` are equal**.
   - Same silent falsification hit `PartialOrder.ext`, `LinearOrder.ext`, `PartialOrder.ext_lt`, `LinearOrder.ext_lt`, `TopologicalSpace.ext_iff_isClosed`, `TopologicalSpace.ext_isClosed`, `isOpen_implies_isOpen_iff`, `generateFrom_union_isOpen`, `generateFrom_inter`.
   - **Formal Lean 4.34.1 Disproof Verified (`BOTH_FALSE_RC=0`, zero `sorry`):** We proved the exact negations `emitted_Preorder_ext_is_FALSE` (`[propext]`) and `emitted_TopologicalSpace_ext_iff_is_FALSE` (`[propext, Classical.choice, Quot.sound]`) in Lean 4.34.1 using counterexamples on `Bool`.
2. **Trivialized tautologies admitted as valid training targets:**
   - `Mathlib.Data.Finset.Filter :: Finset.filter_congr_decidable` (from Report 1's own `shard7` benchmark!):
     ```lean
     theorem thm_Finset_filter_congr_decidable.{u_1} {α : Type u_1} (s : Finset α)
         (p : α → Prop) (h : DecidablePred p) [DecidablePred p] :
         Finset.filter p s = Finset.filter p s := by sorry
     ```
     Silently drops `h` and collapses to `rfl`!
   - `Finset.filter_true`, `Finset.filter_false`, `Nat.ceil_ofNat`, `Nat.floor_ofNat` (all in Report 1's own `shard7` 500-theorem run!).
   - `continuous_sup_dom` (`Continuous f ↔ Continuous f ∧ Continuous f`), `IsOpen.mono` (`IsOpen s → t₁ ≤ t₂ → IsOpen s`), `nhds_mono` (`nhds a ≤ nhds a`), `closure.mono` (`closure s ⊆ closure s`), `continuous_sup_rng_right` (`Continuous f → Continuous f`).

### 1.3 Universe-Level Preservation, `⋯` Omissions, & Non-Vacuity Audit

- **Universe levels (Mostly PASS with minor `pp.universes = false` drop):** Across **326** multi-universe (`≥ 2` level params) theorems in universe-heavy modules (`Small`, `Cardinal`, `Ordinal`, `CategoryTheory`, `ULift`, `Equiv`), `285/285` theorems that passed `checkElab` had exact `levelParams` match and exact kernel equivalence (`kernelOk = 285, lvlFail = 0`), because Lean 4.34.1's delaborator automatically prints required universe annotations (`Small.{u, w}`, `Cardinal.lift.{v, u}`, `PUnit.{u_1}`, `ULift.{v, u}`). However, because `pp.universes` is not set to `true`, theorems whose universe parameter only appears inside a hidden structure constructor fail unnecessarily (verified: `ULift.down_up.{u, v}` prints `ULift.down { down := a } = a` and fails `checkElab` with `error: unused universe parameter 'v'`).
- **`pp.proofs false` (`⋯` omission):** Across 1,000 passing `shard7` theorems, `hasCdot = 0` (omitted proof terms `⋯` generally fail elaboration in theorem headers, e.g. `Equiv.bijectiveEquiv_apply`, `Equiv.ofBijective_coe`, `Equiv.sumIsLeft_apply`, though checking `!st.messages.hasErrors` alone would not reject a warning-only `⋯` if `_` were inferable).
- **Non-vacuity & triviality (FAIL):** Report 1 implements **zero vacuity filtering** and **zero triviality filtering**:
  - `1/500` (`shard7`) and `21/1,176` (`stress`) passing statements reference `False`/`IsEmpty`/`Empty` (no check excluding vacuous elimination rules or contradictory-premise helpers).
  - **179/500 (35.8%)** of `shard7` extracted theorems are registered `@[simp]` lemmas in Mathlib (one-shot by bare `simp`).
- **`stripHead` edge case (Minor):** `stripHead` (lines 163–167) only splits on ASCII space `' '`, not `'\n'` (if `fmt.pretty` ever wraps) or guillemet names `«...»` containing spaces/braces.

### 1.4 Blocking Defect #2 — Self-Trivialization & Exact-Name Leakage Under `import Mathlib` (`FAIL`)

Report 1 extracts Mathlib theorems to be proved standalone under `import Mathlib` (Section 2.2 & Section 3), while:
1. Embedding the **exact original Mathlib constant name** in the emitted theorem identifier (`let id := "thm_" ++ ...`, e.g., `thm_ZMod_factorial_eq_neg_one_pow_mul_half_factorial_sq`), AND
2. Leaving the **exact target theorem in scope** inside `import Mathlib`.

**Empirical Verification (`SELF_TRIV_RC=0`):** All **5/5 (100%)** of Report 1's own showcase theorems (lines 98–133) are closed in **1 line** under `import Mathlib` by directly invoking the leaked original constant (`exact ZMod.factorial_eq_neg_one_pow_mul_half_factorial_sq hp`, `exact norm_image_sub_le_of_norm_deriv_right_le_segment hf hf' bound x`, `exact AddMonoidHom.range_prodMap f g`, `exact Metric.isUniformEmbedding_iff' (f := f)`, `exact MeasureTheory.integral_smul_nnreal_measure f c`).

Using this corpus in EI2/GRPO without **anonymizing theorem names** AND **enforcing a kernel proof-dependency ban** (rejecting any submitted proof whose `Expr.getUsedConstants` references the target theorem, any constant declared at/after the target in the same module, or any module transitively importing the target module) guarantees severe RL reward hacking.

### 1.5 Blocking Defect #3 — Cross-Benchmark Overlap with `ProofNet-Verified`, `miniF2F-v2s`, `PutnamBench`, and `all327` (`FAIL`)

Report 1's Section 4 table (lines 235–241) claims **`Dev/Confirm Overlap: 0 (100% Mathlib)`**. That check **only compared `Mathlib.*` module names against `OAI.*` allowlists** and performed **zero statement-level or mathematical overlap auditing** against public/dev evaluation suites.

We independently audited `ProofNet-Verified` (367 Lean files locally in `external_eval_cache/repos/ProofNet-Verified`), `miniF2F-v2s` (488 rows: 244 valid + 244 test in `external_eval_cache/repos/miniF2F_v2`), `all327` (`f02_dev_preflight_manifest.json`, 327 dev targets), and `PutnamBench` (not cached locally; audited structurally):

| Eval Benchmark | Overlap Risk with Unfiltered Mathlib `.olean` Extraction | Independently Lean 4.34.1-Verified Exact / 1-Line Mathlib `.olean` Witnesses (`ALL_OVERLAPS_RC=0`) |
|---|---|---|
| **`ProofNet-Verified`** (367 undergraduate textbook problems) | **HIGH (Severe direct overlap)** — dozens of textbook theorems across Munkres, Rudin, Dummit & Foote, and Axler exist verbatim in Mathlib `.olean`s. | **12 verified 1-line exact hits:** `Munkres_13_1` (`isOpen_iff_forall_mem_open`), `Munkres_16_4` (`isOpenMap_fst` & `isOpenMap_snd`), `Munkres_17_4` (`IsOpen.sdiff` & `IsClosed.sdiff`), `Munkres_18_8b` (`Continuous.min`), `Munkres_19_6a` (`tendsto_pi_nhds`), `Munkres_25_4` (`IsOpen.isConnected_iff_isPathConnected`), `Rudin_1_1a` (`Irrational.add_ratCast`), `Rudin_1_13` (`abs_norm_sub_norm_le`), `Dummit_Foote_1_1_4` (`mul_assoc`), `Dummit_Foote_1_1_15` (`List.prod_inv_reverse`), `Dummit_Foote_1_1_20` (`orderOf_inv`), `Axler_1_3` (`neg_neg`). |
| **`all327`** (327 exclusive dev OAI targets) | **MODERATE (Direct sub-lemma / specialization overlap)** — even after baseline-tactic filtering, several `all327` lemmas directly specialize or restate Mathlib `.olean` theorems. | **2 verified 1-line Mathlib proofs + 2 exact short-name matches:** `OAI.RingTheory.Multiplicity.SymmetricAffine :: cons_update_zero` (`Fin.update_cons_zero` + `Fin.cons_self_tail`), `OAI.MeasureTheory.Falconer.Angular.AngularDifferentialExpr :: iteratedDeriv_iterated` (`iteratedDeriv_eq_iterate` + `Function.iterate_add_apply`), plus exact short-name collisions `pow_dvd_pow_iff` and `exists_nonneg`. |
| **`miniF2F-v2s`** (244 valid + 244 test Olympiad problems) | **LOW-TO-MODERATE (Theorem-style problems)** — arithmetic problems rarely appear in Mathlib, but classic number-theory/algebra theorems are directly backed by Mathlib `.olean`s. | **2 verified direct hits:** `induction_pprime_pdvdapowpma` (Fermat's Little Theorem via `ZMod.pow_card`), `numbertheory_prmdvsneqnsqmodpeq0` (test split, via `Prime.dvd_pow_iff_dvd` + `Int.modEq_zero_iff_dvd`), alongside AM-GM / irrationality theorems. |
| **`PutnamBench`** *(not cached locally)* | **LOW verbatim / MODERATE sub-lemma overlap** — competition statements are rarely verbatim Mathlib theorems, but classic Putnam results and helper lemmas (Wilson variants, polynomial irreducibility, inequality/matrix identities) intersect Mathlib `.olean`s. | Mandatory statement-AST + normalized-goal decontamination against `PutnamBench` required before training if `PutnamBench` is scored as an external benchmark. |

---

## 2. Forensic Audit of Report 2: `wave11_procedural_depth_lean4341_theorems_astra_xhigh.md`

### 2.1 Independently Verified Soundness, Axioms, Controls, & Bare-Tactic Audit (PASS)

1. **Full 24-theorem generator replay (`grid24.lean`):** Extracted the embedded Python generator (lines 454–610), generated all 24 canonical theorems (`d ∈ {1, 2, 4, 8}` × 6 families, 861 lines), and compiled under Lean 4.34.1 (`maxHeartbeats 200000`, `maxRecDepth 1024`). **Result: 24/24 compiled (`rc=0`).**
2. **All printed blocks & controls (`report2_printed_blocks.lean`):** Verified all 6 printed `d=2` canonical theorems (`W1D2`–`W6D2`), all 7 tactic positive controls (`omega`, `ring`, `norm_num`, `simp`, `grind`, `aesop`, `decide`), and all 6 broken-premise / two-edge-swap negative controls. **Result: `PRINTED_BLOCKS_RC=0` (6.85s wall).**
3. **Strict `#print axioms` audit (24/24 PASS):** Zero `sorryAx`, zero `Lean.ofReduceBool`, zero `Lean.trustCompiler`, zero custom axioms:
   - Family 1 (`subgroup`): `[propext]`
   - Family 2 (`section`): `[Classical.choice]`
   - Family 3 (`transport`): *(no axioms)*
   - Family 4 (`machine`): `[propext]`
   - Family 5 (`deflation`): `[propext, Classical.choice, Quot.sound]`
   - Family 6 (`adjoints`): `[propext]`
4. **Extended 12-tactic bare-shortcut audit (`bare_extended.lean`, PASS):** Independently verified that **0/24** canonical theorems are closed by bare `decide`, `bv_decide`, `tauto`, `aesop`, `grind`, `simp`, `simp_all`, `omega`, `ring`, `norm_num`, `group`, `abel`, `solve_by_elim`, `rfl`, `assumption`, or `trivial` (`BARE_RC=0`).

### 2.2 Blocking Defect #1 — Hidden Depth-Collapsing Shortcuts Across ALL 6 Families (ALL 3 Sealed C0 Families Collapse!)

Report 2's shortcut audit only tested **single bare tactics** (`decide`, `grind`, `aesop`, `simp`, etc.) directly on the untouched goal. When we tested realistic **1-to-10-line compound tactics and boilerplate patterns** that a 1.5B prover can easily learn (or retrieve) via EI/GRPO — with **zero scaling in reasoning depth `d`** — **four of the six families collapsed, including ALL THREE families reserved for Sealed C0 (Families 3, 4, and 6)!**

#### Comprehensive Lean 4.34.1 Shortcut Audit Matrix (`d = 1, 2, 4, 8`)

| Family (Proposed Split) | Bare 12 Tactics | Hidden Compound / Depth-Collapsing Shortcut Discovered & Verified in Lean 4.34.1 | Depths Collapsed | Axioms | Assessment |
|---|---:|---|---:|---|---|
| **1. Subgroup paths** *(Train/Dev)* | 0/4 | Tested `grind [H.mul_mem, H.inv_mem, Subgroup.inv_mem_iff, mul_assoc, ...]`, `aesop (add safe H.mul_mem, safe H.inv_mem)`, `simp_all [Subgroup.inv_mem_iff]`, `group` — **all failed at every `d`**. | **None (0/4)** | — | **STRONG (PASS)** |
| **2. Uniform sections** *(Train/Dev)* | 0/4 | **Unwrapped-existential `grind` + 1-line `Classical.choose` lift:** `have h : ∀ y, P0 y → ∃ x, P{d} x ∧ f0 (... x) = y := by grind; exact ⟨fun z => ⟨(h z.1 z.2).choose, (h z.1 z.2).choose_spec.1⟩, fun z => (h z.1 z.2).choose_spec.2⟩` *(also `aesop` at `d=1`)*. Directly defeats Report 2's subtype-wrapper claim (line 95)! *(At `d=8`, `grind` still derived all 8 witnesses `w..w_7` and `P8 w_7`, stopping only at default case-split/ematch limits.)* | **`d = 1, 2, 4` (3/4)** | `[propext, Classical.choice, Quot.sound]` | **VULNERABLE (NEEDS HARDENING)** |
| **3. Structural predicate transport** *(Sealed C0)* | 0/4 | **45-char depth-independent 1-liner:** `induction t generalizing x <;> grind [exec]` AND `induction t generalizing x <;> (simp only [exec]; aesop)` *(also `induction t generalizing x <;> (simp only [exec]; solve_by_elim)` at `d=1,2,4` with zero axioms!)*. Completely independent of `d`! | **`d = 1, 2, 4, 8` (4/4 — COMPLETE COLLAPSE)** | `[propext, ...]` / `[propext]` | **FAIL FOR C0** |
| **4. Finite-state safety** *(Sealed C0)* & **12-State Panel** | 0/4 | **Byte-for-byte identical 10-line kernel-offload boilerplate** (`Nat.rec (fun _ => true) (fun _ => step) 12` + `decide +revert` + `rfl` + `induction w`, `LIN_EXPLOIT_RC=0`). Zero transition-table inspection; offloads full reachability traversal to Lean's kernel reducer! | **`d = 1, 2, 4, 8` on 12-state panel (4/4 — COMPLETE COLLAPSE)** | `[propext]` | **FAIL FOR C0 / F02-REC** |
| **5. Newton deflation** *(Train/Dev)* | 0/4 | At `d=1`, 1-line `simp_all [Polynomial.dvd_iff_isRoot, Polynomial.IsRoot]` solves it. At **`d = 2, 4, 8`**, resisted all `grind [modByMonic_add_div, ...]`, `aesop`, `ring`, `simp_all` probes. | **`d = 1` only (1/4)**; **`d = 2, 4, 8` robust** | `[propext, Classical.choice, Quot.sound]` | **STRONG for `d ≥ 2` (PASS)** |
| **6. Adjoint universal properties** *(Sealed C0)* | 0/4 | **1-line order-blind `simp only` / `grind`:** `simp only [IsGreatest, upperBounds, Set.mem_setOf_eq, AdjointLaw.law (l := l0) (u := u0), ..., le_rfl, imp_self, implies_true, and_self]` solved `d=8` (works at all `d`, any order, no cut lemma!); `simp only [IsGreatest, upperBounds, Set.mem_setOf_eq]; grind (ematch := 20) (gen := 20) [AdjointLaw.law ...]` solved `d=1,2,4,8` (default `grind [...]` solved `d=1,2`). | **`d = 1, 2, 4, 8` (4/4 — COMPLETE COLLAPSE)** | `[propext, Quot.sound]` | **FAIL FOR C0** |

**Exact Verified 10-Line Kernel-Offload Exploit That Collapses ALL FOUR 12-State Machines (`M12LinD1`, `M12LinD2`, `M12LinD4`, `M12LinD8`; `LIN_EXPLOIT_RC=0`, `5.05s` CPU time total, `[propext]` only):**

```lean
  let step : (Phase → Bool) → (Phase → Bool) := fun f s =>
    match s with | .ve => false | _ => f (move true s)
  let ok : Phase → Bool := Nat.rec (fun _ => true) (fun _ => step) 12
  have hstep : ∀ a s, ok s = true → ok (move a s) = true := by
    intro a s; cases a <;> cases s <;> decide +revert
  have hreach : ok (run w) = true := by
    induction w with
    | nil => rfl
    | cons a w ih => exact hstep a _ ih
  have hsafe : ∀ s, ok s = true → safe s := by
    intro s hs; cases s <;> first | exact True.intro | exact Bool.noConfusion hs
  exact hsafe (run w) hreach
```

Notice that **not a single token changes between `d=1`, `d=2`, `d=4`, and `d=8`**, and the proof never mentions a single cycle or decoy state (`ro`, `zi`, `mu`, `ge`, `pa`, `xa`, `ni`, `bu`, `lo`, `ki`, `ta`).

### 2.3 Forensic Assessment: Does the 12-State Machine Family Truly Isolate Latent Depth `R=1/2/4` on `F02-REC`? (`FAIL`)

**No.** Even though the fixed-size 12-state panel is a thoughtful step toward separating prompt length from graph radius, **five distinct confounds prevent it from isolating latent recurrent depth `R=1/2/4` on `F02-REC`:**

1. **Kernel-Offload Degeneracy (Whole-Proof Proving):** As empirically demonstrated above (`LIN_EXPLOIT_RC=0`), a single depth-independent 10-line `Nat.rec 12` + `decide +revert` boilerplate solves all four depths identically with `[propext]` only, completely bypassing neural graph traversal and latent depth `R`.
2. **Reachable-Set Cardinality Covariance (`|Reach| = d + 1`) & Base-Rate Confound:** In the verified stuttering panel (`d = 1, 2, 4, 8`), reachable cardinality covaries 1-to-1 with depth (`2, 3, 5, 9` reachable states; `9, 8, 6, 2` safe decoys) — a confound Report 2 explicitly acknowledges (line 306) but did not fix in the measured construction. This creates two severe distortions:
   - **Inverted reference-proof complexity:** Using Report 2's exclusion-list template (`| .j0 | ... | .bad => False`), the `d=8` proof lists only **3** states whereas `d=1` lists **10** (making deeper `d` syntactically *shorter*!). Conversely, an inclusion-list invariant makes proof length scale linearly with `d`.
   - **Severe prior/base-rate shift on single-decision probes:** Even if whole-proof generation is replaced by a no-CoT single-decision reachability hole ("is state `X` reachable from `ro`?"), the ground-truth positive rate shifts from **`16.7%` (`2/12`) at `d=1`** to **`75.0%` (`9/12`) at `d=8`**, confounding any accuracy-vs-depth curve with class-balance bias.
3. **Autoregressive Token-Depth Confound:** In unscaffolded whole-proof generation, a recurrent model at `R=1` can still unroll `ro → mu → ge → ...` sequentially across output tokens (Chain-of-Thought / step-by-step pattern enumeration), substituting token-generation depth for latent recurrent-block depth `R`.
4. **Non-Uniform Qwen2.5 BPE Tokenization of `.state` Labels:** Direct audit of `F01`'s Qwen2.5 BPE vocabulary (`151,643` tokens, `/mnt/rsi-lab/checkpoints/f01_qwen25_15b_lean4_heavy/sft_5p5h_final/tokenizer.json`) verified:
   - Bare (`ki`..`bu`) and space-prefixed (`Ġki`..`Ġbu`) forms are all single tokens (`12/12`).
   - **Dot-prefixed forms (`.ki`..`.bu`) are NOT uniform:** 6 states (`.lo`, `.mu`, `.ta`, `.ro`, `.pa`, `.ge`) merge into **1 token**, while 6 states (`.ki`, `.xa`, `.ve`, `.zi`, `.ni`, `.bu`) split into **2 tokens**. While total prompt length happens to match across the 4 rows because `.zi` and `.ve` are both 2-token, individual candidate state labels in single-decision holes or invariant match arms have **unequal token lengths** across states.
5. **Trivial 1-Cycle + 1-Chain Permutation Topology:** Because `false` always stutters (`| false, s => s`), the transition system has effective out-degree 1 everywhere (one disjoint cycle + one linear tail into `.ve`), which is structurally far weaker than a true 2-letter branching graph and invites simple cycle-vs-tail heuristics.

---

## 3. Top 3 Engineering Recommendations (Prioritized & Actionable)

1. **Add a Mandatory 3-Stage Soundness & Anti-Hacking Gate to the `.olean` Extractor (Report 1, P0 — Before Any EI2/GRPO Export):**
   - **Kernel Equivalence Gate:** Inside `checkElab`, extract `newVal` from `st.env.find? newName`, assert `newVal.levelParams == origVal.levelParams`, and verify `Lean.addDecl` accepts `mkConst origName (newVal.levelParams.map Level.param)` as a kernel proof of `newVal.type` (with `pp.universes true` enabled as fallback). This eliminates **100%** of silent typeclass-instance corruptions (`thm_Preorder_ext`, `thm_TopologicalSpace_ext_iff`, `Finset.filter_congr_decidable`).
   - **Anti-Self-Lookup & Triviality Verifier Rules:** Anonymize exported theorem names (`thm_00001`), drop registered `@[simp]` lemmas (`simpExt.lemmaNames.contains (.decl n)`), drop `False`/`IsEmpty`-vacuous lemmas and 1-tactic (`simp`/`rfl`/`omega`/`decide`) trivialities, and enforce a **kernel constant-dependency ban** in the RL verifier rejecting any candidate proof whose `getUsedConstants` references the target theorem, any subsequent declaration in the same module, or any module transitively importing it.
   - **4-Layer Cross-Benchmark Decontamination:** Explicitly fingerprint and exclude normalized statements, canonical goal ASTs, and 1-step Mathlib-equivalent theorems overlapping **`ProofNet-Verified`**, **`miniF2F-v2s`**, **`PutnamBench`**, and **`all327`** (plus any sealed C0 families) before writing train JSONLs.

2. **Redesign & Re-Gate Sealed C0 Procedural Families Against Compound Tactics & Kernel Offloading (Report 2, P0 — Before Freezing C0):**
   - **Upgrade the Admission Gate:** Replace the bare 7-tactic panel with a **compound-tactic & boilerplate gate** that explicitly tests `induction ... <;> grind [...]`, `induction ... <;> (simp only [...]; aesop)`, unwrapped-existential `have ... := by grind`, `simp only [..., AdjointLaw.law ...]`, and bounded `Nat.rec`+`decide` kernel-offload templates.
   - **Promote Robust Families & Harden/Replace Weak C0 Families:**
     - **Keep Family 1 (Subgroup paths)** and **Family 5 (Newton deflation, `d ≥ 2`)** as verified robust backbones (consider moving a variant of Family 5 or non-abelian group-word/coset composition into C0).
     - **Harden Family 3 (Transport):** Require a genuinely *non-local* tree invariant (e.g., an intermediate predicate `Q` not present in the goal, or dependent state coupling across `left`/`right` branches) so `induction t generalizing x <;> grind [exec]` cannot close leaf obligations automatically.
     - **Harden Family 6 (Adjoints):** Hide intermediate maps behind opaque definitions/compositions or require synthesizing an unknown intermediate object/morphism (rather than merely unfolding `IsGreatest` + rewriting explicit `AdjointLaw.law` instances).
     - **Harden Family 2 (Sections):** Require dependent/non-first-order witnesses (e.g., constructing an algebraic homomorphism or order-preserving section, not just an unstructured `Classical.choose` lift from a first-order `grind`-solvable chain).

3. **Replace the 12-State Stuttering Panel with a Cardinality-Matched, Anti-Offload, Single-Decision Latent-Depth Probe for `F02-REC` (`R=1/2/4`, P1):**
   - **Fix Reachable Cardinality & Base Rate:** Use a **2-letter non-stuttering 16-state (or 12-state) automaton** where **every cell (`d = 2, 4, 6, 8`) has the EXACT same reachable-set size** (e.g., `|Reach| = 6` out of `12`, exact `50.0%` reachability base rate!) while varying shortest-path distance `d` from start to target state via branching on both `false` and `true` inputs.
   - **Eliminate CoT & Kernel-Offload Confounds:**
     - For **primary `R=1/2/4` latent-depth attribution**, score **zero-CoT single-token / single-decision probes** (fixed-prefix Lean hole or forced-choice target-state / next-hop / reachability query with equal-token-length labels verified against the exact deployed Qwen2.5 BPE vocab — e.g., bare 1-token identifiers or verified uniform `.state` tokens).
     - For **whole-proof safety evaluation**, ban computable `Nat.rec`/`decide` kernel-offload invariants in the diagnostic verifier (or require explicit constructor-pattern `inv` declarations) AND scale state count/symbolic parameters so fixed-depth BFS reduction exceeds `maxHeartbeats`, ensuring genuine reasoning headroom across `R=1, 2, 4`.
