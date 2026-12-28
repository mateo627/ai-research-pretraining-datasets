/-
nyapicom · Apache-2.0
https://github.com/nyapicom/erdos80-books/blob/183e09574ef78698bcb6ebf122024bab07c2e0cb/Erdos80Books/Counting.lean
RECUR adaptation for Lean 4.36. Independent names protect the original Google definitions.
-/
module

public import Mathlib

/-!
# Counting lemmas

A second-moment identity for sums over a finite power (used for concentration by counting) and
a count of integer points of small Euclidean norm, used in `Erdos80Books/Proof.lean`.
-/

@[expose] public section

open Finset

namespace Erdos80Books.Lemmas

/-- **Integrating out one coordinate.** A sum over `ι → Ω` of (a function of the `i`-th
coordinate) times (a function of the other coordinates) is the product of the two sums. Use it
for moments of sums of independent uniform coordinates on a finite power. -/
theorem sum_pi_eval_mul {ι Ω : Type*} [Fintype ι] [DecidableEq ι] [Fintype Ω] (i : ι)
    (g : Ω → ℤ) (h : ({j // j ≠ i} → Ω) → ℤ) :
    ∑ p : ι → Ω, g (p i) * h (fun j => p j) = (∑ x, g x) * ∑ q, h q := by
  rw [Finset.sum_mul_sum, ← Fintype.sum_prod_type']
  exact Fintype.sum_equiv (Equiv.funSplitAt i Ω) _ _ (fun p => rfl)

/-- **Second moment of a sum of independent copies.** For a centred `f : Ω → ℤ` (`∑ f = 0`),
`∑_{p : Fin d → Ω} (∑_i f (p i))² = d |Ω|^(d-1) ∑ f²`: the variance of a sum of `d` independent
uniform copies, without probability. Use it with Chebyshev to show that most points of a
power `Ω^d` have a sum near its mean (concentration by counting). -/
theorem sum_sq_sum_eq {Ω : Type*} [Fintype Ω] (d : ℕ) (f : Ω → ℤ) (hf : ∑ x, f x = 0) :
    ∑ p : Fin d → Ω, (∑ i, f (p i)) ^ 2 = d * Fintype.card Ω ^ (d - 1) * ∑ x, f x ^ 2 := by
  have hdiag : ∀ i : Fin d, ∑ p : Fin d → Ω, f (p i) * f (p i) =
      Fintype.card Ω ^ (d - 1) * ∑ x, f x ^ 2 := by
    intro i
    have := sum_pi_eval_mul i (fun x => f x * f x) (fun _ => (1 : ℤ))
    simp only [mul_one] at this
    rw [this, Finset.sum_const, Finset.card_univ, Fintype.card_fun]
    simp [sq, mul_comm]
  have hoff : ∀ i j : Fin d, j ≠ i → ∑ p : Fin d → Ω, f (p i) * f (p j) = 0 := by
    intro i j hji
    rw [sum_pi_eval_mul i f (fun q => f (q ⟨j, hji⟩)), hf, zero_mul]
  calc ∑ p : Fin d → Ω, (∑ i, f (p i)) ^ 2 = ∑ p : Fin d → Ω, ∑ i, ∑ j, f (p i) * f (p j) := by
        simp only [sq, Finset.sum_mul_sum]
    _ = ∑ i, ∑ j, ∑ p : Fin d → Ω, f (p i) * f (p j) := by
        rw [Finset.sum_comm]; exact Finset.sum_congr rfl fun i _ => Finset.sum_comm
    _ = ∑ i : Fin d, ∑ p : Fin d → Ω, f (p i) * f (p i) := by
        refine Finset.sum_congr rfl fun i _ => ?_
        rw [Finset.sum_eq_single i (fun j _ hji => hoff i j hji) (by simp)]
    _ = _ := by simp [hdiag]; ring

/-- `∑_{|k| ≤ M} 2 ^ (-|k|) = 3 - 2 · 2 ^ (-M)`: the two-sided geometric sum over a symmetric
integer interval. -/
theorem sum_Icc_half_pow_natAbs (M : ℕ) :
    ∑ k ∈ Icc (-(M : ℤ)) M, (1 / 2 : ℝ) ^ k.natAbs = 3 - 2 * (1 / 2) ^ M := by
  induction M with
  | zero => norm_num
  | succ M ih =>
    have e : Icc (-((M + 1 : ℕ) : ℤ)) ((M + 1 : ℕ) : ℤ) =
        insert (-((M : ℤ) + 1)) (insert ((M : ℤ) + 1) (Icc (-(M : ℤ)) M)) := by
      ext k; simp only [mem_Icc, mem_insert]; push_cast; omega
    have h1 : (-((M : ℤ) + 1)).natAbs = M + 1 := by omega
    have h2 : ((M : ℤ) + 1).natAbs = M + 1 := by omega
    rw [e, sum_insert (by simp only [mem_insert, mem_Icc]; omega),
      sum_insert (by simp only [mem_Icc]; omega), ih, h1, h2, pow_succ]
    ring

/-- **Lattice points in a ball.** Integer vectors in the box `[-M, M]^d` with `∑ w_i² ≤ R` number
at most `2^R 3^d` (generating function `∑ 2^(-k²) ≤ 3` per coordinate). A crude count of
integer points of small Euclidean norm, independent of `M`. -/
theorem card_lattice_le (d M R : ℕ) :
    #{w ∈ Fintype.piFinset (fun _ : Fin d => Icc (-(M : ℤ)) M) | ∑ i, w i ^ 2 ≤ (R : ℤ)} ≤
      2 ^ R * 3 ^ d := by
  classical
  set box := Fintype.piFinset (fun _ : Fin d => Icc (-(M : ℤ)) M)
  let g : ℤ → ℝ := fun k => (1 / 2 : ℝ) ^ (k.natAbs ^ 2)
  have hnsq : ∀ w : Fin d → ℤ, ∑ i, w i ^ 2 = ((∑ i, (w i).natAbs ^ 2 : ℕ) : ℤ) := by
    intro w; simp
  have h1 : ∀ w ∈ box.filter (fun w => ∑ i, w i ^ 2 ≤ (R : ℤ)),
      (1 : ℝ) ≤ 2 ^ R * ∏ i, g (w i) := by
    intro w hw
    have hle : ∑ i, (w i).natAbs ^ 2 ≤ R := by
      have := (mem_filter.1 hw).2; rw [hnsq] at this; exact_mod_cast this
    simp only [g, Finset.prod_pow_eq_pow_sum]
    calc (1 : ℝ) = 2 ^ R * (1 / 2) ^ R := by rw [← mul_pow]; norm_num
      _ ≤ 2 ^ R * (1 / 2) ^ (∑ i, (w i).natAbs ^ 2) :=
        mul_le_mul_of_nonneg_left (pow_le_pow_of_le_one (by norm_num) (by norm_num) hle)
          (by positivity)
  have h2 : ∑ k ∈ Icc (-(M : ℤ)) M, g k ≤ 3 := by
    calc ∑ k ∈ Icc (-(M : ℤ)) M, g k ≤ ∑ k ∈ Icc (-(M : ℤ)) M, (1 / 2 : ℝ) ^ k.natAbs := by
          refine sum_le_sum fun k _ => pow_le_pow_of_le_one (by norm_num) (by norm_num) ?_
          exact Nat.le_self_pow two_ne_zero _
      _ ≤ 3 := by rw [sum_Icc_half_pow_natAbs]; have : (0 : ℝ) ≤ (1 / 2) ^ M := by positivity
                  linarith
  have : (#(box.filter (fun w => ∑ i, w i ^ 2 ≤ (R : ℤ))) : ℝ) ≤ 2 ^ R * 3 ^ d := by
    calc (#(box.filter (fun w => ∑ i, w i ^ 2 ≤ (R : ℤ))) : ℝ)
          = ∑ w ∈ box.filter (fun w => ∑ i, w i ^ 2 ≤ (R : ℤ)), 1 := by simp
      _ ≤ ∑ w ∈ box.filter (fun w => ∑ i, w i ^ 2 ≤ (R : ℤ)), 2 ^ R * ∏ i, g (w i) :=
          sum_le_sum h1
      _ ≤ ∑ w ∈ box, 2 ^ R * ∏ i, g (w i) :=
          sum_le_sum_of_subset_of_nonneg (filter_subset _ _) fun _ _ _ => by positivity
      _ = 2 ^ R * ∏ _i : Fin d, ∑ k ∈ Icc (-(M : ℤ)) M, g k := by
          rw [← mul_sum, Finset.prod_univ_sum]
      _ ≤ 2 ^ R * ∏ _i : Fin d, (3 : ℝ) := by
          gcongr with i
      _ = 2 ^ R * 3 ^ d := by simp
  exact_mod_cast this

end Erdos80Books.Lemmas
