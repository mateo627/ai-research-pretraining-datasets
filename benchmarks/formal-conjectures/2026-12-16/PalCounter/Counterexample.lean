/-
Eonwoo Yoo (yooeonwoo) · Apache-2.0
https://github.com/yooeonwoo/casas-alvero-lean/blob/f73d9ed237c4411922628a9a533c1895023e2e69/CasasAlvero/Counterexample.lean
RECUR adaptation for Lean 4.36. Independent names protect the original Google definitions.
-/
module

public import PalCounter.Defs
public import Mathlib.Algebra.Polynomial.Taylor
public import Mathlib.Algebra.CharP.Lemmas
public import Mathlib.Algebra.Field.ZMod
public import Mathlib.Algebra.Field.ULift
public import Mathlib.Algebra.CharP.Algebra

@[expose] public section

namespace PalCounter
open Polynomial

variable {K L : Type*} [Field K] [Field L] {f : K →+* L}

theorem casas_alvero.positive_char_counterexample {p : ℕ} (hp : p.Prime) :
    ∃ (K : Type*) (_ : Field K) (_ : CharP K p),
      let P := X ^ (p + 1) - X ^ p
      Monic P ∧ HasPalCounterProp P ∧
      ¬∃ α : K, P = (X - C α) ^ P.natDegree := by
  let : Fact p.Prime := ⟨hp⟩
  let K := ULift (ZMod p)
  refine ⟨K, inferInstance, inferInstance, ?_⟩
  let P : K[X] := X ^ (p + 1) - X ^ p
  change P.Monic ∧ HasPalCounterProp P ∧ _
  have hdeg : (X ^ p : K[X]).degree < (X ^ (p+1) : K[X]).degree := by
    rw [degree_X_pow, degree_X_pow]
    exact WithBot.coe_lt_coe.mpr (Nat.lt_succ_self p)
  have hmon : P.Monic := (monic_X_pow _).sub_of_left hdeg
  have hd : P.natDegree = p + 1 := by
    simp [P, natDegree_sub_eq_left_of_natDegree_lt]
  have h0 : P.eval 0 = 0 := by simp [P, hp.ne_zero]
  have h1 : P.eval 1 = 0 := by simp [P]
  refine ⟨hmon, ?_, ?_⟩
  · intro i hi cop
    have hi' : i < p+1 := hd ▸ Finset.mem_range.mp hi
    suffices ∃ b, P.eval b = 0 ∧ (taylor b P).coeff i = 0 by
      obtain ⟨b, hb, hb'⟩ := this
      obtain ⟨f, g, eq⟩ := cop
      have := congrArg (eval b) eq
      rw [taylor_coeff] at hb'
      simp [hb, hb'] at this
    by_cases hip : i = p
    · subst i
      refine ⟨1, h1, ?_⟩
      have ht : taylor 1 P = X^(p+1) + X := by
        change taylor 1 (X ^ (p+1) - X^p) = _
        rw [map_sub, taylor_X_pow, taylor_X_pow, C_1, pow_succ, add_pow_char _ _ p, one_pow, pow_succ]
        ring
      rw [ht, coeff_add, coeff_X_pow, coeff_X]
      simp [Ne.symm hp.ne_one]
    · exact ⟨0, h0, by simp [P, coeff_X_pow, hip, Nat.ne_of_lt hi']⟩
  · rintro ⟨a, ha⟩
    change P = _ at ha
    rw [ha, eval_pow, eval_sub, eval_X, eval_C, pow_eq_zero_iff (by omega : P.natDegree ≠ 0)] at h0 h1
    simp [show a = 0 by simpa using h0] at h1

end PalCounter
