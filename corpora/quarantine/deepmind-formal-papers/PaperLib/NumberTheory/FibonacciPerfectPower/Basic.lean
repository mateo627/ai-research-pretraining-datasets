module

public import PaperLib.Algebra.LinearRecurrence.Lucas
public import TauCeti.NumberTheory.AbcConjecture

import Mathlib.Tactic.Positivity

/-!
# Companion Lucas Numbers, Norm Identity, and Conditional Finiteness of Powerful Terms

This module develops the foundational arithmetic theory of the companion Lucas sequence
$(L_n)_{n \in \mathbb{N}}$ (`Nat.lucasNum`) alongside $(F_n)_{n \in \mathbb{N}}$ (`Nat.fib`),
proves the norm identity $L_n^2 - 5 F_n^2 = 4 (-1)^n$, and establishes the Ribenboim–Walsh (1999) /
Yabuta (2007) theorem under standard Lean axioms that the `abc` conjecture
(`TauCeti.AbcConjecture`) implies only finitely many indices $n \in \mathbb{N}$ yield powerful
Fibonacci or Lucas numbers.

## Main declarations

- `Nat.lucasNum`, `Nat.lucasNum_def`, `Nat.lucasNum_zero`, `Nat.lucasNum_one`,
  `Nat.lucasNum_add_two`, `Nat.lucasNum_two`, `Nat.lucasNum_three`, `Nat.lucasNum_four`,
  `Nat.lucasNum_five`, `Nat.lucasNum_six`: the companion Lucas sequence $L_0 = 2$, $L_1 = 1$,
  $L_{n+2} = L_{n+1} + L_n$ with recursive unfolding and small evaluations.
- `Nat.lucasNum_pos`, `Nat.lucasNum_lt_lucasNum_succ`, `Nat.lucasNum_strictMonoOn`: positivity
  and strict monotonicity on $\{n \in \mathbb{N} : 1 \le n\}$.
- `Nat.intCast_lucasNum_eq_lucasV`, `Nat.two_mul_fib_succ_eq_fib_add_lucasNum`,
  `Nat.fib_le_lucasNum`, `Nat.lucasNum_le_three_mul_fib`, `Nat.lucasNum_sq_sub_five_mul_fib_sq`:
  bridge to `LinearRecurrence.lucasV (1 : ℤ) (-1)`, linear comparisons between `Nat.fib` and
  `Nat.lucasNum`, and the norm identity $L_n^2 - 5 F_n^2 = 4 (-1)^n$.
- `Nat.radical_sq_dvd_of_forall_prime_sq_dvd`: $\mathrm{rad}(m)^2 \mid m$ for every nonzero
  powerful natural number $m$.
- `Nat.finite_setOf_powerful_fib`, `Nat.finite_setOf_powerful_lucasNum`: conditional finiteness of
  indices of powerful Fibonacci and Lucas numbers under `TauCeti.AbcConjecture`.
-/

@[expose] public section

open UniqueFactorizationMonoid

namespace Nat

/-! ### Companion Lucas sequence and elementary properties -/

/-- The companion Lucas sequence `(L_n)_{n ∈ ℕ}` (`OEIS A000032`), defined by `lucasNum 0 = 2`,
`lucasNum 1 = 1`, and `lucasNum (n + 2) = lucasNum (n + 1) + lucasNum n`. -/
@[oeis A000032]
def lucasNum (n : ℕ) : ℕ :=
  ((fun p : ℕ × ℕ ↦ (p.2, p.1 + p.2))^[n] (2, 1)).1

/-- Base value `lucasNum 0 = 2`. -/
@[simp, grind =]
theorem lucasNum_zero : lucasNum 0 = 2 :=
  rfl

/-- Base value `lucasNum 1 = 1`. -/
@[simp, grind =]
theorem lucasNum_one : lucasNum 1 = 1 :=
  rfl

/-- Second-order recurrence `lucasNum (n + 2) = lucasNum (n + 1) + lucasNum n`. -/
@[simp, grind =]
theorem lucasNum_add_two (n : ℕ) :
    lucasNum (n + 2) = lucasNum (n + 1) + lucasNum n := by
  simp only [lucasNum, Function.iterate_succ_apply']
  omega

/-- Recursive unfolding equation for `Nat.lucasNum`. -/
theorem lucasNum_def (n : ℕ) :
    lucasNum n = match n with
      | 0 => 2
      | 1 => 1
      | k + 2 => lucasNum (k + 1) + lucasNum k := by
  cases n with
  | zero => rfl
  | succ m =>
    cases m with
    | zero => rfl
    | succ k => exact lucasNum_add_two k

/-- Small evaluation `lucasNum 2 = 3`. -/
@[grind =]
theorem lucasNum_two : lucasNum 2 = 3 :=
  rfl

/-- Small evaluation `lucasNum 3 = 4`. -/
@[grind =]
theorem lucasNum_three : lucasNum 3 = 4 :=
  rfl

/-- Small evaluation `lucasNum 4 = 7`. -/
@[grind =]
theorem lucasNum_four : lucasNum 4 = 7 :=
  rfl

/-- Small evaluation `lucasNum 5 = 11`. -/
@[grind =]
theorem lucasNum_five : lucasNum 5 = 11 :=
  rfl

/-- Small evaluation `lucasNum 6 = 18`. -/
@[grind =]
theorem lucasNum_six : lucasNum 6 = 18 :=
  rfl

/-- Every companion Lucas number is strictly positive: `0 < lucasNum n` for all `n : ℕ`. -/
theorem lucasNum_pos (n : ℕ) : 0 < lucasNum n := by
  induction n using Nat.twoStepInduction with
  | zero => decide
  | one => decide
  | more n ih0 ih1 =>
    rw [lucasNum_add_two]
    omega

/-- For `1 ≤ n`, the companion Lucas sequence strictly increases from `n` to `n + 1`. -/
theorem lucasNum_lt_lucasNum_succ {n : ℕ} (hn : 1 ≤ n) : lucasNum n < lucasNum (n + 1) := by
  obtain ⟨k, rfl⟩ := Nat.exists_eq_add_of_le' hn
  have hk := lucasNum_pos k
  rw [show k + 1 + 1 = k + 2 from rfl, lucasNum_add_two]
  omega

/-- The companion Lucas sequence `Nat.lucasNum` is strictly increasing on `{n : ℕ | 1 ≤ n}`. -/
theorem lucasNum_strictMonoOn : StrictMonoOn lucasNum (Set.Ici 1) := by
  intro m hm n hn hmn
  have hmono : StrictMono fun k ↦ lucasNum (k + 1) :=
    strictMono_nat_of_lt_succ fun k ↦ lucasNum_lt_lucasNum_succ (Nat.le_add_left 1 k)
  obtain ⟨m', rfl⟩ := Nat.exists_eq_add_of_le' hm
  obtain ⟨n', rfl⟩ := Nat.exists_eq_add_of_le' hn
  exact hmono (by omega)

/-! ### Bridges to `LinearRecurrence.lucasV`, Fibonacci comparisons, and norm identity -/

/-- Identification of `(Nat.lucasNum n : ℤ)` with the Lucas sequence of the second kind
`LinearRecurrence.lucasV (1 : ℤ) (-1) n`. -/
theorem intCast_lucasNum_eq_lucasV (n : ℕ) :
    (lucasNum n : ℤ) = LinearRecurrence.lucasV (1 : ℤ) (-1) n := by
  induction n using Nat.twoStepInduction with
  | zero => simp
  | one => simp
  | more n ih0 ih1 =>
    rw [lucasNum_add_two, LinearRecurrence.lucasV_add_two]
    push_cast
    rw [ih0, ih1]
    ring

/-- Linear relation `2 * fib (n + 1) = fib n + lucasNum n` for all `n : ℕ`. -/
theorem two_mul_fib_succ_eq_fib_add_lucasNum (n : ℕ) :
    2 * fib (n + 1) = fib n + lucasNum n := by
  have hZ : (2 * fib (n + 1) : ℤ) = (fib n : ℤ) + (lucasNum n : ℤ) := by
    have h := LinearRecurrence.two_mul_lucasU_succ (1 : ℤ) (-1) n
    rwa [LinearRecurrence.lucasU_one_neg_one_eq_fib, LinearRecurrence.lucasU_one_neg_one_eq_fib,
      one_mul, ← intCast_lucasNum_eq_lucasV] at h
  exact_mod_cast hZ

/-- Pointwise dominance `fib n ≤ lucasNum n` for all `n : ℕ`. -/
theorem fib_le_lucasNum (n : ℕ) : fib n ≤ lucasNum n := by
  have hlin := two_mul_fib_succ_eq_fib_add_lucasNum n
  have hmono := fib_le_fib_succ (n := n)
  omega

/-- Upper comparison `lucasNum n ≤ 3 * fib n` for every positive index `1 ≤ n`. -/
theorem lucasNum_le_three_mul_fib {n : ℕ} (hn : 1 ≤ n) : lucasNum n ≤ 3 * fib n := by
  obtain ⟨k, rfl⟩ := Nat.exists_eq_add_of_le' hn
  have hlin := two_mul_fib_succ_eq_fib_add_lucasNum (k + 1)
  have hadd : fib (k + 1 + 1) = fib k + fib (k + 1) := fib_add_two
  have hmono : fib k ≤ fib (k + 1) := fib_le_fib_succ
  omega

/-- **Fibonacci–Lucas norm identity** in `ℤ`:
`(lucasNum n : ℤ) ^ 2 - 5 * (fib n : ℤ) ^ 2 = 4 * (-1) ^ n` for every `n : ℕ`. -/
theorem lucasNum_sq_sub_five_mul_fib_sq (n : ℕ) :
    (lucasNum n : ℤ) ^ 2 - 5 * (fib n : ℤ) ^ 2 = 4 * (-1 : ℤ) ^ n := by
  have h := LinearRecurrence.lucasV_sq_sub_discriminant_mul_lucasU_sq (1 : ℤ) (-1) n
  rw [← intCast_lucasNum_eq_lucasV, LinearRecurrence.lucasU_one_neg_one_eq_fib] at h
  norm_num at h
  exact h

/-! ### Conditional finiteness of powerful Fibonacci and Lucas numbers under `abc` -/

/-- For any nonzero powerful natural number `m` (meaning `p ^ 2 ∣ m` for every prime `p ∣ m`),
the square of the radical divides `m`: `radical m ^ 2 ∣ m`. -/
theorem radical_sq_dvd_of_forall_prime_sq_dvd {m : ℕ} (hm : m ≠ 0)
    (hpow : ∀ p : ℕ, p.Prime → p ∣ m → p ^ 2 ∣ m) :
    radical m ^ 2 ∣ m := by
  rw [Nat.radical_eq_prod_primeFactors, ← Finset.prod_pow]
  calc
    ∏ p ∈ m.primeFactors, p ^ 2
      ∣ ∏ p ∈ m.primeFactors, p ^ m.factorization p := by
        refine Finset.prod_dvd_prod_of_dvd _ _ fun p hp ↦ ?_
        have hp_prime : p.Prime := (Nat.mem_primeFactors.mp hp).1
        have hp_dvd : p ∣ m := (Nat.mem_primeFactors.mp hp).2.1
        exact Nat.pow_dvd_pow p
          ((hp_prime.pow_dvd_iff_le_factorization hm).mp (hpow p hp_prime hp_dvd))
    _ = m := (Nat.prod_primeFactors_pow_factorization hm).symm

private lemma abc_sum_four_bound {a₀ c₀ : ℕ} (ha₀ : 0 < a₀) (hsum : a₀ + 4 = c₀)
    {K' : ℝ} (hK' : 0 ≤ K')
    (hK : ∀ A B C : ℕ, 0 < A → 0 < B → A.Coprime B → A + B = C →
      (C : ℝ) ≤ K' * ((radical (A * B * C) : ℕ) : ℝ) ^ ((6 : ℝ) / 5)) :
    (c₀ : ℝ) ≤ 4 * K' * ((radical (4 * a₀ * c₀) : ℕ) : ℝ) ^ ((6 : ℝ) / 5) := by
  set g : ℕ := Nat.gcd a₀ 4
  have hg_pos : 0 < g := Nat.gcd_pos_of_pos_right a₀ (by decide)
  have hg_dvd_a : g ∣ a₀ := Nat.gcd_dvd_left a₀ 4
  have hg_dvd_4 : g ∣ 4 := Nat.gcd_dvd_right a₀ 4
  have hg_le : g ≤ 4 := Nat.le_of_dvd (by decide) hg_dvd_4
  have hg_dvd_c : g ∣ c₀ := hsum ▸ dvd_add hg_dvd_a hg_dvd_4
  set A : ℕ := a₀ / g
  set B : ℕ := 4 / g
  set C : ℕ := c₀ / g
  have hA_pos : 0 < A := Nat.div_pos (Nat.le_of_dvd ha₀ hg_dvd_a) hg_pos
  have hB_pos : 0 < B := Nat.div_pos hg_le hg_pos
  have hcop : A.Coprime B := Nat.coprime_div_gcd_div_gcd hg_pos
  have hABC : A + B = C := by
    have hmul : g * (A + B) = g * C := by
      rw [mul_add, Nat.mul_div_cancel' hg_dvd_a, Nat.mul_div_cancel' hg_dvd_4,
        Nat.mul_div_cancel' hg_dvd_c, hsum]
    exact Nat.eq_of_mul_eq_mul_left hg_pos hmul
  have habc := hK A B C hA_pos hB_pos hcop hABC
  have hc_le : c₀ ≤ 4 * C := by
    have h1 : c₀ = g * C := (Nat.mul_div_cancel' hg_dvd_c).symm
    exact h1 ▸ Nat.mul_le_mul_right C hg_le
  have hdvd_prod : A * B * C ∣ 4 * a₀ * c₀ := by
    have h4 : A * B * C ∣ a₀ * 4 * c₀ :=
      mul_dvd_mul (mul_dvd_mul (Nat.div_dvd_of_dvd hg_dvd_a) (Nat.div_dvd_of_dvd hg_dvd_4))
        (Nat.div_dvd_of_dvd hg_dvd_c)
    simpa [mul_comm, mul_left_comm, mul_assoc] using h4
  have hc₀_pos : 0 < c₀ := by omega
  have hne_prod : 4 * a₀ * c₀ ≠ 0 := by positivity
  have hrad_le : radical (A * B * C) ≤ radical (4 * a₀ * c₀) :=
    Nat.le_of_dvd (Nat.radical_pos _) (radical_dvd_radical hdvd_prod hne_prod)
  have hc_leR : (c₀ : ℝ) ≤ 4 * (C : ℝ) := by exact_mod_cast hc_le
  have hrad_leR : ((radical (A * B * C) : ℕ) : ℝ) ≤ ((radical (4 * a₀ * c₀) : ℕ) : ℝ) := by
    exact_mod_cast hrad_le
  calc
    (c₀ : ℝ) ≤ 4 * (C : ℝ) := hc_leR
    _ ≤ 4 * (K' * ((radical (A * B * C) : ℕ) : ℝ) ^ ((6 : ℝ) / 5)) := by gcongr
    _ ≤ 4 * (K' * ((radical (4 * a₀ * c₀) : ℕ) : ℝ) ^ ((6 : ℝ) / 5)) := by gcongr
    _ = 4 * K' * ((radical (4 * a₀ * c₀) : ℕ) : ℝ) ^ ((6 : ℝ) / 5) := by ring

private lemma abc_fib_lucasNum_bound {n : ℕ} (hn : 1 ≤ n) {K' : ℝ} (hK' : 0 ≤ K')
    (hK : ∀ A B C : ℕ, 0 < A → 0 < B → A.Coprime B → A + B = C →
      (C : ℝ) ≤ K' * ((radical (A * B * C) : ℕ) : ℝ) ^ ((6 : ℝ) / 5)) :
    (fib n : ℝ) ^ 10 ≤
        (4 * K') ^ 5 * ((20 * radical (fib n) * radical (lucasNum n) : ℕ) : ℝ) ^ 6 ∧
      (lucasNum n : ℝ) ^ 10 ≤
        (4 * K') ^ 5 * ((20 * radical (fib n) * radical (lucasNum n) : ℕ) : ℝ) ^ 6 := by
  set F : ℕ := fib n
  set L : ℕ := lucasNum n
  have hF_pos : 0 < F := fib_pos.mpr hn
  have hL_pos : 0 < L := lucasNum_pos n
  have hrad_bound : radical (20 * F ^ 2 * L ^ 2) ≤ 20 * radical F * radical L := by
    have h20 : radical 20 ≤ 20 := Nat.radical_le_self_iff.mpr (by decide)
    calc
      radical (20 * F ^ 2 * L ^ 2)
        ≤ radical (20 * F ^ 2) * radical (L ^ 2) :=
          Nat.le_of_dvd (mul_pos (Nat.radical_pos _) (Nat.radical_pos _)) radical_mul_dvd
      _ ≤ (radical 20 * radical (F ^ 2)) * radical (L ^ 2) :=
          Nat.mul_le_mul_right _
            (Nat.le_of_dvd (mul_pos (Nat.radical_pos _) (Nat.radical_pos _)) radical_mul_dvd)
      _ = radical 20 * radical F * radical L := by
          rw [radical_pow F two_ne_zero, radical_pow L two_ne_zero]
      _ ≤ 20 * radical F * radical L :=
          Nat.mul_le_mul_right _ (Nat.mul_le_mul_right _ h20)
  have hnorm := lucasNum_sq_sub_five_mul_fib_sq n
  have hsq_le :
      (F : ℝ) ^ 2 ≤ 4 * K' * ((20 * radical F * radical L : ℕ) : ℝ) ^ ((6 : ℝ) / 5) ∧
      (L : ℝ) ^ 2 ≤ 4 * K' * ((20 * radical F * radical L : ℕ) : ℝ) ^ ((6 : ℝ) / 5) := by
    rcases Nat.even_or_odd n with hev | hod
    · have hpow : (-1 : ℤ) ^ n = 1 := hev.neg_one_pow
      rw [hpow, mul_one] at hnorm
      have hsum : 5 * F ^ 2 + 4 = L ^ 2 := by
        have hZ : (5 * F ^ 2 + 4 : ℤ) = (L : ℤ) ^ 2 := by linarith
        exact_mod_cast hZ
      have habc : (L : ℝ) ^ 2 ≤
          4 * K' * ((radical (4 * (5 * F ^ 2) * L ^ 2) : ℕ) : ℝ) ^ ((6 : ℝ) / 5) := by
        simpa [Nat.cast_pow] using abc_sum_four_bound (by positivity : 0 < 5 * F ^ 2) hsum hK' hK
      have hprod : 4 * (5 * F ^ 2) * L ^ 2 = 20 * F ^ 2 * L ^ 2 := by ring
      rw [hprod] at habc
      have hradR : ((radical (20 * F ^ 2 * L ^ 2) : ℕ) : ℝ) ≤
          ((20 * radical F * radical L : ℕ) : ℝ) := by exact_mod_cast hrad_bound
      have hL2 : (L : ℝ) ^ 2 ≤ 4 * K' * ((20 * radical F * radical L : ℕ) : ℝ) ^ ((6 : ℝ) / 5) :=
        habc.trans (by gcongr)
      have hFL : (F : ℝ) ^ 2 ≤ (L : ℝ) ^ 2 := by
        have hnat : F ^ 2 ≤ L ^ 2 := by nlinarith
        exact_mod_cast hnat
      exact ⟨hFL.trans hL2, hL2⟩
    · have hpow : (-1 : ℤ) ^ n = -1 := hod.neg_one_pow
      rw [hpow, mul_neg_one] at hnorm
      have hsum : L ^ 2 + 4 = 5 * F ^ 2 := by
        have hZ : (L ^ 2 + 4 : ℤ) = 5 * (F : ℤ) ^ 2 := by linarith
        exact_mod_cast hZ
      have habc : 5 * (F : ℝ) ^ 2 ≤
          4 * K' * ((radical (4 * L ^ 2 * (5 * F ^ 2)) : ℕ) : ℝ) ^ ((6 : ℝ) / 5) := by
        simpa [Nat.cast_mul, Nat.cast_pow] using
          abc_sum_four_bound (by positivity : 0 < L ^ 2) hsum hK' hK
      have hprod : 4 * L ^ 2 * (5 * F ^ 2) = 20 * F ^ 2 * L ^ 2 := by ring
      rw [hprod] at habc
      have hradR : ((radical (20 * F ^ 2 * L ^ 2) : ℕ) : ℝ) ≤
          ((20 * radical F * radical L : ℕ) : ℝ) := by exact_mod_cast hrad_bound
      have h5F2 : 5 * (F : ℝ) ^ 2 ≤
          4 * K' * ((20 * radical F * radical L : ℕ) : ℝ) ^ ((6 : ℝ) / 5) :=
        habc.trans (by gcongr)
      have hF2 : (F : ℝ) ^ 2 ≤ 4 * K' * ((20 * radical F * radical L : ℕ) : ℝ) ^ ((6 : ℝ) / 5) :=
        (by nlinarith : (F : ℝ) ^ 2 ≤ 5 * (F : ℝ) ^ 2).trans h5F2
      have hL2 : (L : ℝ) ^ 2 ≤ 4 * K' * ((20 * radical F * radical L : ℕ) : ℝ) ^ ((6 : ℝ) / 5) := by
        have hnat : L ^ 2 ≤ 5 * F ^ 2 := by omega
        have hR : (L : ℝ) ^ 2 ≤ 5 * (F : ℝ) ^ 2 := by exact_mod_cast hnat
        exact hR.trans h5F2
      exact ⟨hF2, hL2⟩
  set R : ℝ := ((20 * radical F * radical L : ℕ) : ℝ)
  have hrhs_pow : (4 * K' * R ^ ((6 : ℝ) / 5)) ^ 5 = (4 * K') ^ 5 * R ^ 6 := by
    rw [mul_pow, ← Real.rpow_natCast (R ^ ((6 : ℝ) / 5)), ← Real.rpow_mul (Nat.cast_nonneg _)]
    have h6 : (6 : ℝ) / 5 * (5 : ℕ) = (6 : ℕ) := by norm_num
    rw [h6, Real.rpow_natCast]
  have hF10 : (F : ℝ) ^ 10 ≤ (4 * K') ^ 5 * R ^ 6 := by
    have h1 := pow_le_pow_left₀ (by positivity) hsq_le.1 5
    rw [← pow_mul, hrhs_pow] at h1
    exact h1
  have hL10 : (L : ℝ) ^ 10 ≤ (4 * K') ^ 5 * R ^ 6 := by
    have h1 := pow_le_pow_left₀ (by positivity) hsq_le.2 5
    rw [← pow_mul, hrhs_pow] at h1
    exact h1
  exact ⟨hF10, hL10⟩

/-- **Ribenboim–Walsh (1999) / Yabuta (2007) theorem for Fibonacci numbers**: assuming the `abc`
conjecture (`TauCeti.AbcConjecture`), only finitely many indices `n : ℕ` have a nonzero powerful
Fibonacci number `Nat.fib n`. -/
theorem finite_setOf_powerful_fib (h_abc : TauCeti.AbcConjecture) :
    {n : ℕ | fib n ≠ 0 ∧ ∀ p : ℕ, p.Prime → p ∣ fib n → p ^ 2 ∣ fib n}.Finite := by
  obtain ⟨K, hK⟩ := (TauCeti.abcConjecture_iff_nat.mp h_abc) (1 / 5) (by norm_num)
  set K' : ℝ := max K 1
  have hK'_nn : 0 ≤ K' := le_trans zero_le_one (le_max_right K 1)
  have hK' : ∀ A B C : ℕ, 0 < A → 0 < B → A.Coprime B → A + B = C →
      (C : ℝ) ≤ K' * ((radical (A * B * C) : ℕ) : ℝ) ^ ((6 : ℝ) / 5) := fun A B C hA hB hc hS ↦ by
    have h1 := hK A B C hA hB hc hS
    have hexp : (1 : ℝ) + 1 / 5 = 6 / 5 := by norm_num
    rw [hexp] at h1
    exact h1.trans (mul_le_mul_of_nonneg_right (le_max_left K 1) (by positivity))
  set B : ℕ := Nat.ceil ((4 * K') ^ 5 * (3600 : ℝ) ^ 3)
  refine (Set.finite_Iic (B + 1)).subset ?_
  rintro n ⟨hne, hpow⟩
  have hn : 1 ≤ n := by
    by_contra hlt
    have hn0 : n = 0 := by omega
    subst hn0
    exact hne fib_zero
  set F : ℕ := fib n
  set L : ℕ := lucasNum n
  have hF_pos : 0 < F := fib_pos.mpr hn
  have hradF_sq : radical F ^ 2 ≤ F :=
    Nat.le_of_dvd hF_pos (radical_sq_dvd_of_forall_prime_sq_dvd hne hpow)
  have hradL_le : radical L ≤ 3 * F :=
    (Nat.radical_le_self_iff.mpr (lucasNum_pos n).ne').trans (lucasNum_le_three_mul_fib hn)
  have hR_sq : (20 * radical F * radical L) ^ 2 ≤ 3600 * F ^ 3 := by
    calc
      (20 * radical F * radical L) ^ 2 = 400 * radical F ^ 2 * radical L ^ 2 := by ring
      _ ≤ 400 * F * (3 * F) ^ 2 :=
          Nat.mul_le_mul (Nat.mul_le_mul_left 400 hradF_sq) (Nat.pow_le_pow_left hradL_le 2)
      _ = 3600 * F ^ 3 := by ring
  have hR_pow6 : ((20 * radical F * radical L : ℕ) : ℝ) ^ 6 ≤ (3600 : ℝ) ^ 3 * (F : ℝ) ^ 9 := by
    have hnat : (20 * radical F * radical L) ^ 6 ≤ 3600 ^ 3 * F ^ 9 := by
      calc
        (20 * radical F * radical L) ^ 6 = ((20 * radical F * radical L) ^ 2) ^ 3 := by ring
        _ ≤ (3600 * F ^ 3) ^ 3 := Nat.pow_le_pow_left hR_sq 3
        _ = 3600 ^ 3 * F ^ 9 := by ring
    exact_mod_cast hnat
  have hF10 := (abc_fib_lucasNum_bound hn hK'_nn hK').1
  have hbound : (F : ℝ) ^ 10 ≤ ((4 * K') ^ 5 * (3600 : ℝ) ^ 3) * (F : ℝ) ^ 9 := by
    calc
      (F : ℝ) ^ 10 ≤ (4 * K') ^ 5 * ((20 * radical F * radical L : ℕ) : ℝ) ^ 6 := hF10
      _ ≤ (4 * K') ^ 5 * ((3600 : ℝ) ^ 3 * (F : ℝ) ^ 9) := by gcongr
      _ = ((4 * K') ^ 5 * (3600 : ℝ) ^ 3) * (F : ℝ) ^ 9 := by ring
  have hF9_pos : (0 : ℝ) < (F : ℝ) ^ 9 := by positivity
  rw [show (F : ℝ) ^ 10 = (F : ℝ) * (F : ℝ) ^ 9 by ring] at hbound
  have hF_leR : (F : ℝ) ≤ (4 * K') ^ 5 * (3600 : ℝ) ^ 3 :=
    le_of_mul_le_mul_right hbound hF9_pos
  have hF_le_B : F ≤ B := by
    rw [← Nat.cast_le (α := ℝ)]
    exact hF_leR.trans (Nat.le_ceil _)
  have hn_le : n ≤ F + 1 := le_fib_add_one n
  simp only [Set.mem_Iic]
  omega

/-- **Ribenboim–Walsh (1999) / Yabuta (2007) theorem for companion Lucas numbers**: assuming the
`abc` conjecture (`TauCeti.AbcConjecture`), only finitely many indices `n : ℕ` yield a powerful
companion Lucas number `Nat.lucasNum n`. -/
theorem finite_setOf_powerful_lucasNum (h_abc : TauCeti.AbcConjecture) :
    {n : ℕ | ∀ p : ℕ, p.Prime → p ∣ lucasNum n → p ^ 2 ∣ lucasNum n}.Finite := by
  obtain ⟨K, hK⟩ := (TauCeti.abcConjecture_iff_nat.mp h_abc) (1 / 5) (by norm_num)
  set K' : ℝ := max K 1
  have hK'_nn : 0 ≤ K' := le_trans zero_le_one (le_max_right K 1)
  have hK' : ∀ A B C : ℕ, 0 < A → 0 < B → A.Coprime B → A + B = C →
      (C : ℝ) ≤ K' * ((radical (A * B * C) : ℕ) : ℝ) ^ ((6 : ℝ) / 5) := fun A B C hA hB hc hS ↦ by
    have h1 := hK A B C hA hB hc hS
    have hexp : (1 : ℝ) + 1 / 5 = 6 / 5 := by norm_num
    rw [hexp] at h1
    exact h1.trans (mul_le_mul_of_nonneg_right (le_max_left K 1) (by positivity))
  set B : ℕ := Nat.ceil ((4 * K') ^ 5 * (400 : ℝ) ^ 3)
  refine (Set.finite_Iic (B + 1)).subset ?_
  intro n hpow
  rcases eq_or_ne n 0 with rfl | hn0
  · simp only [Set.mem_Iic]
    omega
  have hn : 1 ≤ n := Nat.pos_of_ne_zero hn0
  set F : ℕ := fib n
  set L : ℕ := lucasNum n
  have hL_pos : 0 < L := lucasNum_pos n
  have hradL_sq : radical L ^ 2 ≤ L :=
    Nat.le_of_dvd hL_pos (radical_sq_dvd_of_forall_prime_sq_dvd hL_pos.ne' hpow)
  have hradF_le : radical F ≤ L :=
    (Nat.radical_le_self_iff.mpr (fib_pos.mpr hn).ne').trans (fib_le_lucasNum n)
  have hR_sq : (20 * radical F * radical L) ^ 2 ≤ 400 * L ^ 3 := by
    calc
      (20 * radical F * radical L) ^ 2 = 400 * radical F ^ 2 * radical L ^ 2 := by ring
      _ ≤ 400 * L ^ 2 * L :=
          Nat.mul_le_mul (Nat.mul_le_mul_left 400 (Nat.pow_le_pow_left hradF_le 2)) hradL_sq
      _ = 400 * L ^ 3 := by ring
  have hR_pow6 : ((20 * radical F * radical L : ℕ) : ℝ) ^ 6 ≤ (400 : ℝ) ^ 3 * (L : ℝ) ^ 9 := by
    have hnat : (20 * radical F * radical L) ^ 6 ≤ 400 ^ 3 * L ^ 9 := by
      calc
        (20 * radical F * radical L) ^ 6 = ((20 * radical F * radical L) ^ 2) ^ 3 := by ring
        _ ≤ (400 * L ^ 3) ^ 3 := Nat.pow_le_pow_left hR_sq 3
        _ = 400 ^ 3 * L ^ 9 := by ring
    exact_mod_cast hnat
  have hL10 := (abc_fib_lucasNum_bound hn hK'_nn hK').2
  have hbound : (L : ℝ) ^ 10 ≤ ((4 * K') ^ 5 * (400 : ℝ) ^ 3) * (L : ℝ) ^ 9 := by
    calc
      (L : ℝ) ^ 10 ≤ (4 * K') ^ 5 * ((20 * radical F * radical L : ℕ) : ℝ) ^ 6 := hL10
      _ ≤ (4 * K') ^ 5 * ((400 : ℝ) ^ 3 * (L : ℝ) ^ 9) := by gcongr
      _ = ((4 * K') ^ 5 * (400 : ℝ) ^ 3) * (L : ℝ) ^ 9 := by ring
  have hL9_pos : (0 : ℝ) < (L : ℝ) ^ 9 := by positivity
  rw [show (L : ℝ) ^ 10 = (L : ℝ) * (L : ℝ) ^ 9 by ring] at hbound
  have hL_leR : (L : ℝ) ≤ (4 * K') ^ 5 * (400 : ℝ) ^ 3 :=
    le_of_mul_le_mul_right hbound hL9_pos
  have hL_le_B : L ≤ B := by
    rw [← Nat.cast_le (α := ℝ)]
    exact hL_leR.trans (Nat.le_ceil _)
  have hn_le : n ≤ L + 1 := (le_fib_add_one n).trans (Nat.add_le_add_right (fib_le_lucasNum n) 1)
  simp only [Set.mem_Iic]
  omega

end Nat
