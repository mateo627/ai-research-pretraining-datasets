/-
nyapicom · Apache-2.0
https://github.com/nyapicom/erdos80-books/blob/183e09574ef78698bcb6ebf122024bab07c2e0cb/Solution.lean
RECUR adaptation for Lean 4.36. Independent names protect the original Google definitions.
-/
module

public import Pal80Imports

/-!
# Proof of the statement in `Challenge.lean`
-/

public section

open Finset Filter

namespace Erdos80Books

/-- Erdős Problem 80 (i): the answer is no. With `c = 1/12`, for each `ε > 0` fix `r` with
`(2r) ^ ε ≥ 12`; for every `d ≥ 64 r⁴` the graph `G r d` on `n = 3 (2r) ^ d` vertices gives
`f (1/12) n ≤ 12 ^ d ≤ n ^ ε` (`f_le_twelve_pow`), for arbitrarily large `n`. -/
theorem erdos_80_parts_i : ¬ ∀ c : ℝ, 0 < c → c < 1 / 2 → ∃ ε > (0 : ℝ),
    ∀ᶠ n : ℕ in atTop, (n : ℝ) ^ ε < PalErdos80.f c n := by
  intro h
  obtain ⟨ε, hε, hev⟩ := h (1 / 12) (by norm_num) (by norm_num)
  obtain ⟨N, hN⟩ := eventually_atTop.1 hev
  -- an alphabet with `(2r) ^ ε ≥ 12`
  set r : ℕ := max 2 ⌈(12 : ℝ) ^ (1 / ε)⌉₊ with hr_def
  have hr : 2 ≤ r := le_max_left _ _
  have hr12 : (12 : ℝ) ≤ (2 * r : ℝ) ^ ε := by
    have h1 : (12 : ℝ) ^ (1 / ε) ≤ r := by
      calc (12 : ℝ) ^ (1 / ε) ≤ ⌈(12 : ℝ) ^ (1 / ε)⌉₊ := Nat.le_ceil _
        _ ≤ r := by exact_mod_cast le_max_right _ _
    have h2 : (12 : ℝ) ^ (1 / ε) ≤ 2 * r := by
      have : (0 : ℝ) ≤ r := by positivity
      linarith
    calc (12 : ℝ) = ((12 : ℝ) ^ (1 / ε)) ^ ε := by
          rw [← Real.rpow_mul (by norm_num), one_div_mul_cancel hε.ne', Real.rpow_one]
      _ ≤ (2 * r : ℝ) ^ ε := Real.rpow_le_rpow (by positivity) h2 hε.le
  set d := max N (64 * r ^ 4) with hd_def
  have hd : 64 * r ^ 4 ≤ d := le_max_right _ _
  have hdN : N ≤ 3 * (2 * r) ^ d := by
    have : d < 2 ^ d := Nat.lt_two_pow_self
    have : 2 ^ d ≤ (2 * r) ^ d := Nat.pow_le_pow_left (by omega) d
    have : N ≤ d := le_max_left _ _
    omega
  have hlt := hN _ hdN
  have hf := f_le_twelve_pow hr hd
  have hlow : (12 : ℝ) ^ d ≤ ((3 * (2 * r) ^ d : ℕ) : ℝ) ^ ε := by
    push_cast
    calc (12 : ℝ) ^ d ≤ ((2 * r : ℝ) ^ ε) ^ d := pow_le_pow_left₀ (by norm_num) hr12 d
      _ = ((2 * r : ℝ) ^ d) ^ ε := by
          rw [← Real.rpow_natCast, ← Real.rpow_natCast, ← Real.rpow_mul (by positivity),
            ← Real.rpow_mul (by positivity), mul_comm ε (d : ℝ)]
      _ ≤ (3 * (2 * r : ℝ) ^ d) ^ ε :=
          Real.rpow_le_rpow (by positivity) (by nlinarith [pow_pos (by positivity : (0 : ℝ) < 2 * r) d]) hε.le
  have : (PalErdos80.f (1 / 12) (3 * (2 * r) ^ d) : ℝ) ≤ (12 : ℝ) ^ d := by exact_mod_cast hf
  linarith

end Erdos80Books
