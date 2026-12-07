module

public import PaperLib.NumberTheory.Beatty.Basic

import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-!
# Hofstadter's G-Sequence and the Gault–Clint / Granville–Rasson Theorem

This module defines Hofstadter's nested recursive sequence $G(0) = 0$,
$G(n + 1) = n + 1 - G(G(n))$ (OEIS A005206) as a well-founded total function on $\mathbb{N}$
together with its invariant $G(n) \le n$, proves the closed-form Beatty representation
$G(n) = \lfloor (n + 1) / \varphi \rfloor_+ = \lfloor (n + 1)(\varphi - 1) \rfloor_+$ due to
Gault–Clint (1988) and Granville–Rasson (1988), deduces monotonicity and unit-step increments
$G(n + 1) - G(n) \le 1$, and establishes the initial values for $n = 0, \dots, 8$.

## Main declarations

* `Beatty.hofstadterG`: Hofstadter's recursive sequence $G : \mathbb{N} \to \mathbb{N}$.
* `Beatty.hofstadterG_zero`, `Beatty.hofstadterG_succ`, `Beatty.hofstadterG_le`: base value,
  defining nested recurrence, and upper bound $G(n) \le n$.
* `Beatty.hofstadterG_eq_floor`, `Beatty.hofstadterG_eq_natSeq`: Gault–Clint / Granville–Rasson
  closed-form theorem $G(n) = \lfloor (n + 1) / \varphi \rfloor_+ = B_{\varphi - 1}^+(n + 1)$.
* `Beatty.hofstadterG_monotone`, `Beatty.hofstadterG_succ_sub_le_one`: monotonicity and
  consecutive-difference bound $G(n + 1) - G(n) \le 1$.
* `Beatty.hofstadterG_values`: explicit evaluations for $n = 0, \dots, 8$.
-/

public section

namespace Beatty

section Definition

private def hofstadterGAux : (n : ℕ) → { k : ℕ // k ≤ n }
  | 0 => ⟨0, le_rfl⟩
  | n + 1 =>
    let a := hofstadterGAux n
    let b := hofstadterGAux a.1
    ⟨n + 1 - b.1, Nat.sub_le _ _⟩
termination_by n => n
decreasing_by
  · exact Nat.lt_succ_self n
  · exact Nat.lt_succ_of_le a.2

/-- Hofstadter's G-sequence (OEIS A005206), defined recursively by $G(0) = 0$ and
$G(n + 1) = n + 1 - G(G(n))$. -/
def hofstadterG (n : ℕ) : ℕ :=
  (hofstadterGAux n).1

/-- Base case $G(0) = 0$ of Hofstadter's G-sequence. -/
@[simp, grind =]
theorem hofstadterG_zero : hofstadterG 0 = 0 := by
  unfold hofstadterG hofstadterGAux
  rfl

/-- Defining nested recurrence $G(n + 1) = n + 1 - G(G(n))$ of Hofstadter's G-sequence. -/
theorem hofstadterG_succ (n : ℕ) :
    hofstadterG (n + 1) = n + 1 - hofstadterG (hofstadterG n) := by
  conv_lhs => unfold hofstadterG hofstadterGAux
  rfl

/-- Invariant upper bound $G(n) \le n$ for all $n \in \mathbb{N}$. -/
theorem hofstadterG_le (n : ℕ) : hofstadterG n ≤ n :=
  (hofstadterGAux n).2

end Definition

section ClosedForm

private lemma natCast_mul_goldenRatio_ne_natCast {a b : ℕ} (ha : a ≠ 0) :
    (a : ℝ) * Real.goldenRatio ≠ (b : ℝ) := by
  intro h
  have ha0 : (a : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr ha
  have hrat : Real.goldenRatio = (((b : ℚ) / (a : ℚ) : ℚ) : ℝ) := by
    push_cast
    rw [eq_div_iff ha0]
    linarith
  exact Real.goldenRatio_irrational ⟨(b : ℚ) / (a : ℚ), hrat.symm⟩

private lemma floor_div_goldenRatio_bounds {r : ℕ} (hr : 0 < r) :
    (⌊(r : ℝ) / Real.goldenRatio⌋₊ : ℝ) * Real.goldenRatio < (r : ℝ) ∧
      (r : ℝ) < ((⌊(r : ℝ) / Real.goldenRatio⌋₊ : ℝ) + 1) * Real.goldenRatio := by
  have hφ_pos : 0 < Real.goldenRatio := zero_lt_one.trans Real.one_lt_goldenRatio
  have hnn : 0 ≤ (r : ℝ) / Real.goldenRatio := div_nonneg (Nat.cast_nonneg r) hφ_pos.le
  have hle : (⌊(r : ℝ) / Real.goldenRatio⌋₊ : ℝ) * Real.goldenRatio ≤ (r : ℝ) :=
    (le_div_iff₀ hφ_pos).mp (Nat.floor_le hnn)
  have hlt : (r : ℝ) < ((⌊(r : ℝ) / Real.goldenRatio⌋₊ : ℝ) + 1) * Real.goldenRatio :=
    (div_lt_iff₀ hφ_pos).mp (Nat.lt_floor_add_one _)
  refine ⟨lt_of_le_of_ne hle ?_, hlt⟩
  intro heq
  by_cases hf0 : ⌊(r : ℝ) / Real.goldenRatio⌋₊ = 0
  · rw [hf0, Nat.cast_zero, zero_mul] at heq
    have hr0 : (0 : ℝ) < (r : ℝ) := Nat.cast_pos.mpr hr
    linarith
  · exact natCast_mul_goldenRatio_ne_natCast hf0 heq

/-- **Gault–Clint / Granville–Rasson closed-form theorem**: for every $n \in \mathbb{N}$,
Hofstadter's G-sequence satisfies $G(n) = \lfloor (n + 1) / \varphi \rfloor_+$, where
$\varphi = (1 + \sqrt{5}) / 2$ is the golden ratio. -/
theorem hofstadterG_eq_floor (n : ℕ) :
    hofstadterG n = ⌊((n : ℝ) + 1) / Real.goldenRatio⌋₊ := by
  have hφ_gt : 1 < Real.goldenRatio := Real.one_lt_goldenRatio
  have hφ_pos : 0 < Real.goldenRatio := zero_lt_one.trans hφ_gt
  have hφ_sq : Real.goldenRatio ^ 2 = Real.goldenRatio + 1 := Real.goldenRatio_sq
  induction n using Nat.strong_induction_on with
  | ind n ih =>
    cases n with
    | zero =>
      rw [hofstadterG_zero]
      symm
      rw [Nat.floor_eq_zero]
      simpa using (div_lt_one hφ_pos).mpr hφ_gt
    | succ s =>
      set k := hofstadterG s
      have hks : k ≤ s := hofstadterG_le s
      have hk_lt : k < s + 1 := Nat.lt_succ_of_le hks
      have hk_eq : k = ⌊((s + 1 : ℕ) : ℝ) / Real.goldenRatio⌋₊ := by
        simpa [Nat.cast_add, Nat.cast_one] using ih s (Nat.lt_succ_self s)
      set m := hofstadterG k
      have hmk : m ≤ k := hofstadterG_le k
      have hm_eq : m = ⌊((k + 1 : ℕ) : ℝ) / Real.goldenRatio⌋₊ := by
        simpa [Nat.cast_add, Nat.cast_one] using ih k hk_lt
      have hms : m ≤ s := hmk.trans hks
      have hms1 : m ≤ s + 1 := hms.trans (Nat.le_succ s)
      have hk_bnds := floor_div_goldenRatio_bounds (Nat.succ_pos s)
      rw [← hk_eq] at hk_bnds
      obtain ⟨hs_lo, hs_hi⟩ := hk_bnds
      have hm_bnds := floor_div_goldenRatio_bounds (Nat.succ_pos k)
      rw [← hm_eq] at hm_bnds
      obtain ⟨hk_lo, hk_hi⟩ := hm_bnds
      push_cast at hs_lo hs_hi hk_lo hk_hi
      set A : ℕ := ⌊((m : ℝ) + 1) * Real.goldenRatio⌋₊
      have hk1_le_A : k + 1 ≤ A := by
        refine Nat.le_floor ?_
        push_cast
        exact hk_hi.le
      have hA_lt : (A : ℝ) < ((m : ℝ) + 1) * Real.goldenRatio := by
        refine lt_of_le_of_ne (Nat.floor_le (by positivity)) ?_
        have hne := natCast_mul_goldenRatio_ne_natCast (b := A) (Nat.succ_ne_zero m)
        push_cast at hne
        exact hne.symm
      have hs1_lt_Aφ : (s : ℝ) + 1 < (A : ℝ) * Real.goldenRatio := by
        have hk1_le_A_real : (k : ℝ) + 1 ≤ (A : ℝ) := by exact_mod_cast hk1_le_A
        have hmul : ((k : ℝ) + 1) * Real.goldenRatio ≤ (A : ℝ) * Real.goldenRatio :=
          mul_le_mul_of_nonneg_right hk1_le_A_real hφ_pos.le
        exact hs_hi.trans_le hmul
      have hA_mul_id :
          ((A : ℝ) + (m : ℝ) + 1 - (A : ℝ) * Real.goldenRatio) * Real.goldenRatio =
            ((m : ℝ) + 1) * Real.goldenRatio - (A : ℝ) := by
        calc
          ((A : ℝ) + (m : ℝ) + 1 - (A : ℝ) * Real.goldenRatio) * Real.goldenRatio
              = (A : ℝ) * Real.goldenRatio + ((m : ℝ) + 1) * Real.goldenRatio -
                  (A : ℝ) * (Real.goldenRatio ^ 2) := by ring
          _ = (A : ℝ) * Real.goldenRatio + ((m : ℝ) + 1) * Real.goldenRatio -
                  (A : ℝ) * (Real.goldenRatio + 1) := by rw [hφ_sq]
          _ = ((m : ℝ) + 1) * Real.goldenRatio - (A : ℝ) := by ring
      have hAφ_lt : (A : ℝ) * Real.goldenRatio < (A : ℝ) + (m : ℝ) + 1 := by
        have hpos :
            0 < ((A : ℝ) + (m : ℝ) + 1 - (A : ℝ) * Real.goldenRatio) * Real.goldenRatio := by
          rw [hA_mul_id]
          linarith
        linarith [pos_of_mul_pos_left hpos hφ_pos.le]
      have hs1_le_Am : s + 1 ≤ A + m := by
        have hlt_nat : ((s + 1 : ℕ) : ℝ) < ((A + m + 1 : ℕ) : ℝ) := by
          push_cast
          exact hs1_lt_Aφ.trans hAφ_lt
        exact Nat.lt_succ_iff.mp (Nat.cast_lt.mp hlt_nat)
      have hs1_lt_mφ : (s : ℝ) + 1 < ((m : ℝ) + 1) * Real.goldenRatio + (m : ℝ) := by
        have hs1_le_real : (s : ℝ) + 1 ≤ (A : ℝ) + (m : ℝ) := by exact_mod_cast hs1_le_Am
        linarith
      have hdiff1_id :
          (((s : ℝ) + 2) - ((s : ℝ) + 1 - (m : ℝ)) * Real.goldenRatio) * Real.goldenRatio =
            ((m : ℝ) + 1) * Real.goldenRatio + (m : ℝ) - ((s : ℝ) + 1) := by
        calc
          (((s : ℝ) + 2) - ((s : ℝ) + 1 - (m : ℝ)) * Real.goldenRatio) * Real.goldenRatio
              = ((s : ℝ) + 2) * Real.goldenRatio -
                  ((s : ℝ) + 1 - (m : ℝ)) * (Real.goldenRatio ^ 2) := by ring
          _ = ((s : ℝ) + 2) * Real.goldenRatio -
                  ((s : ℝ) + 1 - (m : ℝ)) * (Real.goldenRatio + 1) := by rw [hφ_sq]
          _ = ((m : ℝ) + 1) * Real.goldenRatio + (m : ℝ) - ((s : ℝ) + 1) := by ring
      have h1_bound : ((s : ℝ) + 1 - (m : ℝ)) * Real.goldenRatio ≤ (s : ℝ) + 2 := by
        have hpos :
            0 < (((s : ℝ) + 2) - ((s : ℝ) + 1 - (m : ℝ)) * Real.goldenRatio) *
              Real.goldenRatio := by
          rw [hdiff1_id]
          linarith
        linarith [pos_of_mul_pos_left hpos hφ_pos.le]
      set B : ℕ := ⌊(m : ℝ) * Real.goldenRatio⌋₊
      have hB_le_k : B ≤ k := by
        have hB_lt_k1 : ((B : ℕ) : ℝ) < ((k + 1 : ℕ) : ℝ) := by
          push_cast
          exact (Nat.floor_le (by positivity)).trans_lt hk_lo
        exact Nat.lt_succ_iff.mp (Nat.cast_lt.mp hB_lt_k1)
      have hBφ_lt_s1 : (B : ℝ) * Real.goldenRatio < (s : ℝ) + 1 := by
        have hB_le_k_real : (B : ℝ) ≤ (k : ℝ) := by exact_mod_cast hB_le_k
        have hmul : (B : ℝ) * Real.goldenRatio ≤ (k : ℝ) * Real.goldenRatio :=
          mul_le_mul_of_nonneg_right hB_le_k_real hφ_pos.le
        exact hmul.trans_lt hs_lo
      have hm_lt_B1 : (m : ℝ) * Real.goldenRatio < (B : ℝ) + 1 :=
        Nat.lt_floor_add_one _
      have hB_id :
          ((s : ℝ) + 2 - ((B : ℝ) + (m : ℝ))) * Real.goldenRatio =
            (((s : ℝ) + 1) - (B : ℝ) * Real.goldenRatio) * Real.goldenRatio +
              (Real.goldenRatio - 1) + ((B : ℝ) + 1 - (m : ℝ) * Real.goldenRatio) := by
        calc
          ((s : ℝ) + 2 - ((B : ℝ) + (m : ℝ))) * Real.goldenRatio
              = ((s : ℝ) + 1) * Real.goldenRatio + Real.goldenRatio -
                  (B : ℝ) * Real.goldenRatio - (m : ℝ) * Real.goldenRatio := by ring
          _ = (((s : ℝ) + 1) - (B : ℝ) * Real.goldenRatio) * Real.goldenRatio +
                  (B : ℝ) * (Real.goldenRatio ^ 2 - Real.goldenRatio) + Real.goldenRatio -
                  (m : ℝ) * Real.goldenRatio := by ring
          _ = (((s : ℝ) + 1) - (B : ℝ) * Real.goldenRatio) * Real.goldenRatio + (B : ℝ) +
                  Real.goldenRatio - (m : ℝ) * Real.goldenRatio := by
              rw [hφ_sq]
              ring
          _ = (((s : ℝ) + 1) - (B : ℝ) * Real.goldenRatio) * Real.goldenRatio +
                  (Real.goldenRatio - 1) + ((B : ℝ) + 1 - (m : ℝ) * Real.goldenRatio) := by ring
      have hBm_lt_s2 : (B : ℝ) + (m : ℝ) < (s : ℝ) + 2 := by
        have hterm1 : 0 < (((s : ℝ) + 1) - (B : ℝ) * Real.goldenRatio) * Real.goldenRatio :=
          mul_pos (sub_pos.mpr hBφ_lt_s1) hφ_pos
        have hpos : 0 < ((s : ℝ) + 2 - ((B : ℝ) + (m : ℝ))) * Real.goldenRatio := by
          rw [hB_id]
          linarith
        linarith [pos_of_mul_pos_left hpos hφ_pos.le]
      have hBm1_le_s2 : (B : ℝ) + 1 + (m : ℝ) ≤ (s : ℝ) + 2 := by
        have hlt_nat : ((B + m : ℕ) : ℝ) < ((s + 2 : ℕ) : ℝ) := by
          push_cast
          exact hBm_lt_s2
        have hle_nat : B + m + 1 ≤ s + 2 := Nat.cast_lt.mp hlt_nat
        have hle_real : ((B + m + 1 : ℕ) : ℝ) ≤ ((s + 2 : ℕ) : ℝ) := by exact_mod_cast hle_nat
        push_cast at hle_real
        linarith
      have hmφ_m_lt_s2 : (m : ℝ) * Real.goldenRatio + (m : ℝ) < (s : ℝ) + 2 := by
        linarith
      have hdiff2_id :
          (((s : ℝ) + 2 - (m : ℝ)) * Real.goldenRatio - ((s : ℝ) + 2)) * Real.goldenRatio =
            ((s : ℝ) + 2) - ((m : ℝ) * Real.goldenRatio + (m : ℝ)) := by
        calc
          (((s : ℝ) + 2 - (m : ℝ)) * Real.goldenRatio - ((s : ℝ) + 2)) * Real.goldenRatio
              = ((s : ℝ) + 2 - (m : ℝ)) * (Real.goldenRatio ^ 2) -
                  ((s : ℝ) + 2) * Real.goldenRatio := by ring
          _ = ((s : ℝ) + 2 - (m : ℝ)) * (Real.goldenRatio + 1) -
                  ((s : ℝ) + 2) * Real.goldenRatio := by rw [hφ_sq]
          _ = ((s : ℝ) + 2) - ((m : ℝ) * Real.goldenRatio + (m : ℝ)) := by ring
      have h2_bound : (s : ℝ) + 2 < ((s : ℝ) + 2 - (m : ℝ)) * Real.goldenRatio := by
        have hpos :
            0 < (((s : ℝ) + 2 - (m : ℝ)) * Real.goldenRatio - ((s : ℝ) + 2)) *
              Real.goldenRatio := by
          rw [hdiff2_id]
          linarith
        linarith [pos_of_mul_pos_left hpos hφ_pos.le]
      rw [hofstadterG_succ s]
      symm
      rw [Nat.floor_eq_iff (div_nonneg (by positivity) hφ_pos.le)]
      have hsub_cast : ((s + 1 - m : ℕ) : ℝ) = (s : ℝ) + 1 - (m : ℝ) := by
        rw [Nat.cast_sub hms1]
        push_cast
        ring
      have hs2_cast : ((s + 1 : ℕ) : ℝ) + 1 = (s : ℝ) + 2 := by
        push_cast
        ring
      rw [hsub_cast, hs2_cast]
      refine ⟨(le_div_iff₀ hφ_pos).mpr h1_bound, (div_lt_iff₀ hφ_pos).mpr ?_⟩
      linarith

/-- Equivalence of Hofstadter's G-sequence with the shifted Beatty sequence
$B_{\varphi - 1}^+(n + 1) = \lfloor (n + 1)(\varphi - 1) \rfloor_+$. -/
theorem hofstadterG_eq_natSeq (n : ℕ) :
    hofstadterG n = natSeq (Real.goldenRatio - 1) (n + 1) := by
  rw [hofstadterG_eq_floor, natSeq_def]
  have hφ_pos : 0 < Real.goldenRatio := zero_lt_one.trans Real.one_lt_goldenRatio
  have hsq : Real.goldenRatio ^ 2 = Real.goldenRatio + 1 := Real.goldenRatio_sq
  have harg :
      ((n : ℝ) + 1) / Real.goldenRatio = ((n + 1 : ℕ) : ℝ) * (Real.goldenRatio - 1) := by
    rw [div_eq_iff hφ_pos.ne']
    push_cast
    calc
      (n : ℝ) + 1 = ((n : ℝ) + 1) * (Real.goldenRatio ^ 2 - Real.goldenRatio) := by
        rw [hsq]
        ring
      _ = ((n : ℝ) + 1) * (Real.goldenRatio - 1) * Real.goldenRatio := by ring
  rw [harg]

/-- Hofstadter's G-sequence is monotone (nondecreasing) on $\mathbb{N}$. -/
theorem hofstadterG_monotone : Monotone hofstadterG := by
  intro a b hab
  rw [hofstadterG_eq_floor, hofstadterG_eq_floor]
  have hφ_pos : 0 < Real.goldenRatio := zero_lt_one.trans Real.one_lt_goldenRatio
  refine Nat.floor_mono (div_le_div_of_nonneg_right ?_ hφ_pos.le)
  have hab' : (a : ℝ) ≤ (b : ℝ) := Nat.cast_le.mpr hab
  linarith

/-- Consecutive terms of Hofstadter's G-sequence increase by at most $1$:
$G(n + 1) - G(n) \le 1$. -/
theorem hofstadterG_succ_sub_le_one (n : ℕ) :
    hofstadterG (n + 1) - hofstadterG n ≤ 1 := by
  rw [hofstadterG_eq_floor, hofstadterG_eq_floor]
  have hφ_gt : 1 < Real.goldenRatio := Real.one_lt_goldenRatio
  have hφ_pos : 0 < Real.goldenRatio := zero_lt_one.trans hφ_gt
  have hinv_lt : 1 / Real.goldenRatio < 1 := (div_lt_one hφ_pos).mpr hφ_gt
  have hnn : 0 ≤ (((n + 1 : ℕ) : ℝ) + 1) / Real.goldenRatio := by positivity
  have hfl_lt :
      ⌊(((n + 1 : ℕ) : ℝ) + 1) / Real.goldenRatio⌋₊ <
        ⌊((n : ℝ) + 1) / Real.goldenRatio⌋₊ + 2 := by
    rw [Nat.floor_lt hnn]
    have hlt1 : ((n : ℝ) + 1) / Real.goldenRatio <
        (⌊((n : ℝ) + 1) / Real.goldenRatio⌋₊ : ℝ) + 1 :=
      Nat.lt_floor_add_one _
    have hstep :
        (((n + 1 : ℕ) : ℝ) + 1) / Real.goldenRatio =
          ((n : ℝ) + 1) / Real.goldenRatio + 1 / Real.goldenRatio := by
      push_cast
      ring
    rw [hstep]
    push_cast
    linarith
  omega

end ClosedForm

section Examples

/-- Initial values of Hofstadter's G-sequence for $n = 0, \dots, 8$:
$0, 1, 1, 2, 3, 3, 4, 4, 5$. -/
theorem hofstadterG_values :
    hofstadterG 0 = 0 ∧
      hofstadterG 1 = 1 ∧
      hofstadterG 2 = 1 ∧
      hofstadterG 3 = 2 ∧
      hofstadterG 4 = 3 ∧
      hofstadterG 5 = 3 ∧
      hofstadterG 6 = 4 ∧
      hofstadterG 7 = 4 ∧
      hofstadterG 8 = 5 := by
  have h0 : hofstadterG 0 = 0 := hofstadterG_zero
  have h1 : hofstadterG 1 = 1 := by rw [hofstadterG_succ 0, h0, h0]
  have h2 : hofstadterG 2 = 1 := by rw [hofstadterG_succ 1, h1, h1]
  have h3 : hofstadterG 3 = 2 := by rw [hofstadterG_succ 2, h2, h1]
  have h4 : hofstadterG 4 = 3 := by rw [hofstadterG_succ 3, h3, h2]
  have h5 : hofstadterG 5 = 3 := by rw [hofstadterG_succ 4, h4, h3]
  have h6 : hofstadterG 6 = 4 := by rw [hofstadterG_succ 5, h5, h3]
  have h7 : hofstadterG 7 = 4 := by rw [hofstadterG_succ 6, h6, h4]
  have h8 : hofstadterG 8 = 5 := by rw [hofstadterG_succ 7, h7, h4]
  exact ⟨h0, h1, h2, h3, h4, h5, h6, h7, h8⟩

end Examples

end Beatty
