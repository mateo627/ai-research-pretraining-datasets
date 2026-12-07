module

public import PaperLib.Meta.Megatheorem
public import PaperLib.NumberTheory.FibonacciPerfectPower.Basic

import Mathlib.Tactic.NormNum.Prime

/-!
# Classification of Perfect Powers in the Fibonacci and Companion Lucas Sequences

This module states the strictly more general published Fibonacci–Lucas product perfect-power bound
`PaperLib.FibonacciPerfectPower.fib_mul_lucasNum_eq_pow_bounds` (Luca–Patel 2018;
Kebli–Kihel–Larone–Luca 2021; building on Bugeaud–Mignotte–Siksek 2006), derives both
Bugeaud–Mignotte–Siksek (2006) classification theorems for the Fibonacci sequence
$(F_n)_{n \in \mathbb{N}}$ (`Nat.fib`) and the companion Lucas sequence $(L_n)_{n \in \mathbb{N}}$
(`Nat.lucasNum`) as `@[megatheorem_corollary]` theorems, deduces their characterizations over
$\mathbb{N}$ and $\mathbb{Z}$, and proves unconditionally under standard Lean axioms all positive
witnesses, sharp bound attainment, prime non-power base cases, hypothesis sharpness ($a > 0$ and
$j > 1$), and modular obstruction sharpness ($\bmod\, 7$).

## Main declarations

- `PaperLib.FibonacciPerfectPower.fib_mul_lucasNum_eq_pow_bounds`: published megatheorem bounding
  indices $(a, b)$ with $0 < a$, $1 < j$, and $F_a L_b = y^j$ by $a \le 24$ and $b \le 12$.
- `Nat.bugeaudMignotteSiksek_fib`, `Nat.bugeaudMignotteSiksek_lucas`: `@[megatheorem_corollary]`
  theorems establishing Bugeaud–Mignotte–Siksek (2006), Theorems 1 and 2, from
  `PaperLib.FibonacciPerfectPower.fib_mul_lucasNum_eq_pow_bounds`.
- `Nat.exists_pow_fib_iff`, `Nat.exists_pow_lucasNum_iff`: `@[megatheorem_corollary]` equivalence
  characterizations over $\mathbb{N}$.
- `Int.fib_eq_pow_implies`, `Int.lucasNum_eq_pow_implies`, `Int.exists_pow_fib_iff`,
  `Int.exists_pow_lucasNum_iff`: `@[megatheorem_corollary]` implications and equivalences over
  $\mathbb{Z}$.
- `Nat.exists_pow_fib_of_mem`, `Nat.exists_pow_lucasNum_of_mem`,
  `Nat.not_exists_pow_lucasNum_zero`, `Nat.not_exists_pow_lucasNum_two`,
  `Nat.not_exists_pow_fib_three`, `Nat.exists_fib_eq_pow_one`, `Nat.exists_lucasNum_eq_pow_one`,
  `ZMod.exists_fib_perfectPower_mod_seven`: unconditional theorems proved under standard Lean
  axioms verifying all exceptional perfect powers, base prime obstructions at $L_0 = 2$,
  $L_2 = 3$, and $F_3 = 2$, sharpness of $1 < j$ via $F_5 = 5 = 5^1$ and $L_2 = 3 = 3^1$, and
  local-global sharpness modulo $7$ via $F_4 = 3 \equiv 5^5 \pmod{7}$.

## References

- Y. Bugeaud, M. Mignotte, and S. Siksek (2006), *Classical and modular approaches to exponential
  Diophantine equations I. Fibonacci and Lucas perfect powers*, Annals of Mathematics **163** (3),
  969–1018, Theorems 1 and 2, DOI:10.4007/annals.2006.163.969.
- F. Luca and V. Patel (2018), *On perfect powers that are sums of two Fibonacci numbers*, Journal
  of Number Theory **189**, 90–96, Theorem 1.
- S. Kebli, O. Kihel, J. Larone, and F. Luca (2021), *On the nonnegative integer solutions to the
  equation $F_n \pm F_m = y^a$*, Journal of Number Theory **220**, 107–127, Theorem 1.1.
- Y. Bilu, G. Hanrot, and P. M. Voutier (2001), *Existence of primitive divisors of Lucas and
  Lehmer numbers*, J. Reine Angew. Math. **539**, 75–122, DOI:10.1515/crll.2001.080.
-/

public section

section PrivateHelpers

private lemma ne_pow_of_prime_dvd_not_sq_dvd {m p y j : ℕ} (hp : p.Prime)
    (hdvd : p ∣ m) (hnsq : ¬ p ^ 2 ∣ m) (hj : 1 < j) : m ≠ y ^ j := by
  intro h
  rw [h] at hdvd hnsq
  have hpy : p ∣ y := hp.dvd_of_dvd_pow hdvd
  exact hnsq ((pow_dvd_pow_of_dvd hpy 2).trans (Nat.pow_dvd_pow y hj))

private lemma prime_ne_pow_of_one_lt {p y j : ℕ} (hp : p.Prime) (hj : 1 < j) :
    p ≠ y ^ j :=
  ne_pow_of_prime_dvd_not_sq_dvd hp dvd_rfl
    (fun h ↦ by
      have hle : p ^ 2 ≤ p := Nat.le_of_dvd hp.pos h
      have hlt : p < p ^ 2 := by nlinarith [hp.one_lt]
      omega)
    hj

private lemma fib_ne_pow_of_unitary_prime {n p y j : ℕ} (hp : p.Prime)
    (hdvd : p ∣ Nat.fib n) (hnsq : ¬ p ^ 2 ∣ Nat.fib n) (hj : 1 < j)
    (h : Nat.fib n = y ^ j) : False :=
  ne_pow_of_prime_dvd_not_sq_dvd hp hdvd hnsq hj h

private lemma lucasNum_ne_pow_of_unitary_prime {n p y j : ℕ} (hp : p.Prime)
    (hdvd : p ∣ Nat.lucasNum n) (hnsq : ¬ p ^ 2 ∣ Nat.lucasNum n) (hj : 1 < j)
    (h : Nat.lucasNum n = y ^ j) : False :=
  ne_pow_of_prime_dvd_not_sq_dvd hp hdvd hnsq hj h

end PrivateHelpers

namespace PaperLib.FibonacciPerfectPower

/-! ### Published Fibonacci–Lucas Product Perfect-Power Pillar -/

/-- **Luca–Patel (2018) and Kebli–Kihel–Larone–Luca (2021) Fibonacci–Lucas product perfect-power
bound**: if `0 < a`, `1 < j`, and `Nat.fib a * Nat.lucasNum b = y ^ j`, then `a ≤ 24` and
`b ≤ 12`.

Equivalently, via `F_a L_b = F_{a + b} + (-1)^b F_{a - b}` (`a ≥ b`) and
`F_a L_b = F_{b + a} - (-1)^a F_{b - a}` (`b > a`), every perfect-power sum or positive difference
`F_n ± F_m = y ^ j` with `n ≡ m (mod 2)` and `1 < j` comes from `(a, b)` with `a ≤ 24` and
`b ≤ 12` (simultaneously attained at `F_24 * L_12 = F_36 + F_12 = 14930496 = 3864 ^ 2`).

References:
- F. Luca and V. Patel (2018), *On perfect powers that are sums of two Fibonacci numbers*, Journal
  of Number Theory **189**, 90–96, Theorem 1.
- S. Kebli, O. Kihel, J. Larone, and F. Luca (2021), *On the nonnegative integer solutions to the
  equation $F_n \pm F_m = y^a$*, Journal of Number Theory **220**, 107–127, Theorem 1.1.
- Y. Bugeaud, M. Mignotte, and S. Siksek (2006), *Classical and modular approaches to exponential
  Diophantine equations I. Fibonacci and Lucas perfect powers*, Annals of Mathematics **163** (3),
  969–1018, DOI:10.4007/annals.2006.163.969. -/
megatheorem fib_mul_lucasNum_eq_pow_bounds :
    ∀ {a b y j : ℕ}, 0 < a → 1 < j → Nat.fib a * Nat.lucasNum b = y ^ j →
      a ≤ 24 ∧ b ≤ 12

-- Unconditional attainment of both sharp upper bounds `a = 24` and `b = 12` under standard axioms.
example : Nat.fib 24 * Nat.lucasNum 12 = 3864 ^ 2 := by
  decide

-- Unconditional base non-power product witness: `F_5 * L_4 = 35` is not a perfect power.
example : ¬ ∃ y j : ℕ, 1 < j ∧ Nat.fib 5 * Nat.lucasNum 4 = y ^ j := by
  rintro ⟨y, j, hj, h⟩
  exact ne_pow_of_prime_dvd_not_sq_dvd (by norm_num : Nat.Prime 5) (by decide) (by decide) hj h

-- Unconditional sharpness of `0 < a`: dropping `0 < a` allows `b = 13 > 12`.
example : ∃ b y j : ℕ, 1 < j ∧ Nat.fib 0 * Nat.lucasNum b = y ^ j ∧ 12 < b :=
  ⟨13, 0, 2, by decide, by simp, by decide⟩

-- Unconditional sharpness of `1 < j`: allowing `j = 1` violates both `a ≤ 24` and `b ≤ 12`.
example : ∃ a b y : ℕ, 0 < a ∧ Nat.fib a * Nat.lucasNum b = y ^ 1 ∧ 24 < a ∧ 12 < b :=
  ⟨25, 13, Nat.fib 25 * Nat.lucasNum 13, by decide, by simp, by decide, by decide⟩

end PaperLib.FibonacciPerfectPower

namespace Nat

/-! ### Unconditional Base Cases and Sharpness Witnesses Under Standard Lean Axioms -/

/-- Every exceptional index `n ∈ {0, 1, 2, 6, 12}` yields a Fibonacci perfect power (`0 = 0^2`,
`1 = 1^2`, `8 = 2^3`, `144 = 12^2`), verified unconditionally under standard Lean axioms. -/
theorem exists_pow_fib_of_mem {n : ℕ} (hn : n ∈ ({0, 1, 2, 6, 12} : Finset ℕ)) :
    ∃ y j : ℕ, 1 < j ∧ Nat.fib n = y ^ j := by
  simp only [Finset.mem_insert, Finset.mem_singleton] at hn
  rcases hn with rfl | rfl | rfl | rfl | rfl
  · exact ⟨0, 2, by decide, by decide⟩
  · exact ⟨1, 2, by decide, by decide⟩
  · exact ⟨1, 2, by decide, by decide⟩
  · exact ⟨2, 3, by decide, by decide⟩
  · exact ⟨12, 2, by decide, by decide⟩

/-- Every exceptional index `n ∈ {1, 3}` yields a companion Lucas perfect power (`1 = 1^2`,
`4 = 2^2`), verified unconditionally under standard Lean axioms. -/
theorem exists_pow_lucasNum_of_mem {n : ℕ} (hn : n = 1 ∨ n = 3) :
    ∃ y j : ℕ, 1 < j ∧ Nat.lucasNum n = y ^ j := by
  rcases hn with rfl | rfl
  · exact ⟨1, 2, by decide, rfl⟩
  · exact ⟨2, 2, by decide, by rw [lucasNum_three]; norm_num⟩

/-- The initial companion Lucas number `L_0 = 2` is not a perfect power, verified unconditionally
under standard Lean axioms. -/
theorem not_exists_pow_lucasNum_zero :
    ¬ ∃ y j : ℕ, 1 < j ∧ Nat.lucasNum 0 = y ^ j := by
  rintro ⟨y, j, hj, h⟩
  rw [lucasNum_zero] at h
  exact prime_ne_pow_of_one_lt Nat.prime_two hj h

/-- The companion Lucas number `L_2 = 3` is not a perfect power, verified unconditionally under
standard Lean axioms. -/
theorem not_exists_pow_lucasNum_two :
    ¬ ∃ y j : ℕ, 1 < j ∧ Nat.lucasNum 2 = y ^ j := by
  rintro ⟨y, j, hj, h⟩
  rw [lucasNum_two] at h
  exact prime_ne_pow_of_one_lt Nat.prime_three hj h

/-- The Fibonacci number `F_3 = 2` is not a perfect power, verified unconditionally under standard
Lean axioms. -/
theorem not_exists_pow_fib_three :
    ¬ ∃ y j : ℕ, 1 < j ∧ Nat.fib 3 = y ^ j := by
  rintro ⟨y, j, hj, h⟩
  have hf3 : Nat.fib 3 = 2 := by decide
  rw [hf3] at h
  exact prime_ne_pow_of_one_lt Nat.prime_two hj h

/-- Sharpness of the exponent hypothesis `1 < j` for Fibonacci numbers: allowing `j = 1` admits
non-exceptional solutions such as `F_5 = 5 = 5^1` with `5 ∉ {0, 1, 2, 6, 12}`. -/
theorem exists_fib_eq_pow_one :
    ∃ n y : ℕ, Nat.fib n = y ^ 1 ∧ n ∉ ({0, 1, 2, 6, 12} : Finset ℕ) :=
  ⟨5, 5, by decide, by decide⟩

/-- Sharpness of the exponent hypothesis `1 < j` for companion Lucas numbers: allowing `j = 1`
admits non-exceptional solutions such as `L_2 = 3 = 3^1` with `2 ∉ {1, 3}`. -/
theorem exists_lucasNum_eq_pow_one :
    ∃ n y : ℕ, Nat.lucasNum n = y ^ 1 ∧ n ≠ 1 ∧ n ≠ 3 :=
  ⟨2, 3, rfl, by decide, by decide⟩

/-! ### Bugeaud–Mignotte–Siksek Classifications as Corollaries -/

/-- **Bugeaud–Mignotte–Siksek (2006), Theorem 1**: every perfect power in the Fibonacci sequence
`(Nat.fib n)_{n ∈ ℕ}` (meaning `Nat.fib n = y ^ j` with `1 < j`) occurs at `n ∈ {0, 1, 2, 6, 12}`,
yielding `F_0 = 0`, `F_1 = F_2 = 1`, `F_6 = 8 = 2^3`, and `F_{12} = 144 = 12^2`.

Derived from `PaperLib.FibonacciPerfectPower.fib_mul_lucasNum_eq_pow_bounds` at `b = 1` (`L_1 = 1`)
followed by unitary-prime-divisor elimination on `1 ≤ n ≤ 24`.

Reference: Yann Bugeaud, Maurice Mignotte, and Samir Siksek (2006), *Classical and modular
approaches to exponential Diophantine equations I. Fibonacci and Lucas perfect powers*, Annals of
Mathematics 163 (3), 969–1018, Theorem 1. -/
@[megatheorem_corollary]
theorem bugeaudMignotteSiksek_fib :
    ∀ {n y j : ℕ}, 1 < j → Nat.fib n = y ^ j →
      n = 0 ∨ n = 1 ∨ n = 2 ∨ n = 6 ∨ n = 12 := by
  intro n y j hj h
  rcases eq_or_ne n 0 with rfl | hn0
  · exact Or.inl rfl
  have hn_pos : 0 < n := Nat.pos_of_ne_zero hn0
  have hprod : Nat.fib n * Nat.lucasNum 1 = y ^ j := by simpa [lucasNum_one] using h
  have hle : n ≤ 24 :=
    (PaperLib.FibonacciPerfectPower.fib_mul_lucasNum_eq_pow_bounds hn_pos hj hprod).1
  interval_cases n
  · exact Or.inr (Or.inl rfl)
  · exact Or.inr (Or.inr (Or.inl rfl))
  · exact False.elim (fib_ne_pow_of_unitary_prime (p := 2) (by norm_num) (by decide)
      (by decide) hj h)
  · exact False.elim (fib_ne_pow_of_unitary_prime (p := 3) (by norm_num) (by decide)
      (by decide) hj h)
  · exact False.elim (fib_ne_pow_of_unitary_prime (p := 5) (by norm_num) (by decide)
      (by decide) hj h)
  · exact Or.inr (Or.inr (Or.inr (Or.inl rfl)))
  · exact False.elim (fib_ne_pow_of_unitary_prime (p := 13) (by norm_num) (by decide)
      (by decide) hj h)
  · exact False.elim (fib_ne_pow_of_unitary_prime (p := 3) (by norm_num) (by decide)
      (by decide) hj h)
  · exact False.elim (fib_ne_pow_of_unitary_prime (p := 2) (by norm_num) (by decide)
      (by decide) hj h)
  · exact False.elim (fib_ne_pow_of_unitary_prime (p := 5) (by norm_num) (by decide)
      (by decide) hj h)
  · exact False.elim (fib_ne_pow_of_unitary_prime (p := 89) (by norm_num) (by decide)
      (by decide) hj h)
  · exact Or.inr (Or.inr (Or.inr (Or.inr rfl)))
  · exact False.elim (fib_ne_pow_of_unitary_prime (p := 233) (by norm_num) (by decide)
      (by decide) hj h)
  · exact False.elim (fib_ne_pow_of_unitary_prime (p := 13) (by norm_num) (by decide)
      (by decide) hj h)
  · exact False.elim (fib_ne_pow_of_unitary_prime (p := 2) (by norm_num) (by decide)
      (by decide) hj h)
  · exact False.elim (fib_ne_pow_of_unitary_prime (p := 3) (by norm_num) (by decide)
      (by decide) hj h)
  · exact False.elim (fib_ne_pow_of_unitary_prime (p := 1597) (by norm_num) (by decide)
      (by decide) hj h)
  · exact False.elim (fib_ne_pow_of_unitary_prime (p := 17) (by norm_num) (by decide)
      (by decide) hj h)
  · exact False.elim (fib_ne_pow_of_unitary_prime (p := 37) (by norm_num) (by decide)
      (by decide) hj h)
  · exact False.elim (fib_ne_pow_of_unitary_prime (p := 3) (by norm_num) (by decide)
      (by decide) hj h)
  · exact False.elim (fib_ne_pow_of_unitary_prime (p := 2) (by norm_num) (by decide)
      (by decide) hj h)
  · exact False.elim (fib_ne_pow_of_unitary_prime (p := 89) (by norm_num) (by decide)
      (by decide) hj h)
  · exact False.elim (fib_ne_pow_of_unitary_prime (p := 28657) (by norm_num) (by decide)
      (by decide) hj h)
  · exact False.elim (fib_ne_pow_of_unitary_prime (p := 7) (by norm_num) (by decide)
      (by decide) hj h)

/-- **Bugeaud–Mignotte–Siksek (2006), Theorem 2**: every perfect power in the companion Lucas
sequence `(Nat.lucasNum n)_{n ∈ ℕ}` (meaning `Nat.lucasNum n = y ^ j` with `1 < j`) occurs at
`n = 1` (`L_1 = 1`) or `n = 3` (`L_3 = 4 = 2^2`).

Derived from `PaperLib.FibonacciPerfectPower.fib_mul_lucasNum_eq_pow_bounds` at `a = 1` (`F_1 = 1`)
followed by unitary-prime-divisor elimination on `0 ≤ n ≤ 12`.

Reference: Yann Bugeaud, Maurice Mignotte, and Samir Siksek (2006), *Classical and modular
approaches to exponential Diophantine equations I. Fibonacci and Lucas perfect powers*, Annals of
Mathematics 163 (3), 969–1018, Theorem 2. -/
@[megatheorem_corollary]
theorem bugeaudMignotteSiksek_lucas :
    ∀ {n y j : ℕ}, 1 < j → Nat.lucasNum n = y ^ j → n = 1 ∨ n = 3 := by
  intro n y j hj h
  have hprod : Nat.fib 1 * Nat.lucasNum n = y ^ j := by simpa [fib_one] using h
  have hle : n ≤ 12 :=
    (PaperLib.FibonacciPerfectPower.fib_mul_lucasNum_eq_pow_bounds Nat.one_pos hj hprod).2
  interval_cases n
  · exact False.elim (lucasNum_ne_pow_of_unitary_prime (p := 2) (by norm_num) (by decide)
      (by decide) hj h)
  · exact Or.inl rfl
  · exact False.elim (lucasNum_ne_pow_of_unitary_prime (p := 3) (by norm_num) (by decide)
      (by decide) hj h)
  · exact Or.inr rfl
  · exact False.elim (lucasNum_ne_pow_of_unitary_prime (p := 7) (by norm_num) (by decide)
      (by decide) hj h)
  · exact False.elim (lucasNum_ne_pow_of_unitary_prime (p := 11) (by norm_num) (by decide)
      (by decide) hj h)
  · exact False.elim (lucasNum_ne_pow_of_unitary_prime (p := 2) (by norm_num) (by decide)
      (by decide) hj h)
  · exact False.elim (lucasNum_ne_pow_of_unitary_prime (p := 29) (by norm_num) (by decide)
      (by decide) hj h)
  · exact False.elim (lucasNum_ne_pow_of_unitary_prime (p := 47) (by norm_num) (by decide)
      (by decide) hj h)
  · exact False.elim (lucasNum_ne_pow_of_unitary_prime (p := 19) (by norm_num) (by decide)
      (by decide) hj h)
  · exact False.elim (lucasNum_ne_pow_of_unitary_prime (p := 3) (by norm_num) (by decide)
      (by decide) hj h)
  · exact False.elim (lucasNum_ne_pow_of_unitary_prime (p := 199) (by norm_num) (by decide)
      (by decide) hj h)
  · exact False.elim (lucasNum_ne_pow_of_unitary_prime (p := 2) (by norm_num) (by decide)
      (by decide) hj h)

/-! ### Megatheorem Corollaries over `ℕ` -/

/-- Complete characterization of Fibonacci perfect powers over `ℕ`: `Nat.fib n` is a perfect power
`y ^ j` with `1 < j` if and only if `n ∈ {0, 1, 2, 6, 12}`. -/
@[megatheorem_corollary]
theorem exists_pow_fib_iff (n : ℕ) :
    (∃ y j : ℕ, 1 < j ∧ Nat.fib n = y ^ j) ↔
      n = 0 ∨ n = 1 ∨ n = 2 ∨ n = 6 ∨ n = 12 := by
  constructor
  · rintro ⟨y, j, hj, h⟩
    exact bugeaudMignotteSiksek_fib hj h
  · intro hn
    exact exists_pow_fib_of_mem (by simpa using hn)

/-- Complete characterization of companion Lucas perfect powers over `ℕ`: `Nat.lucasNum n` is a
perfect power `y ^ j` with `1 < j` if and only if `n = 1` or `n = 3`. -/
@[megatheorem_corollary]
theorem exists_pow_lucasNum_iff (n : ℕ) :
    (∃ y j : ℕ, 1 < j ∧ Nat.lucasNum n = y ^ j) ↔ n = 1 ∨ n = 3 := by
  constructor
  · rintro ⟨y, j, hj, h⟩
    exact bugeaudMignotteSiksek_lucas hj h
  · exact exists_pow_lucasNum_of_mem

end Nat

namespace Int

/-! ### Megatheorem Corollaries over `ℤ` -/

/-- If `(Nat.fib n : ℤ) = y ^ j` for some `y : ℤ` and `1 < j`, then `n ∈ {0, 1, 2, 6, 12}`. -/
@[megatheorem_corollary]
theorem fib_eq_pow_implies {n : ℕ} {y : ℤ} {j : ℕ}
    (h : (Nat.fib n : ℤ) = y ^ j) (hj : 1 < j) :
    n = 0 ∨ n = 1 ∨ n = 2 ∨ n = 6 ∨ n = 12 := by
  have hnat : Nat.fib n = y.natAbs ^ j := by
    have habs := congrArg Int.natAbs h
    simpa [Int.natAbs_pow] using habs
  exact Nat.bugeaudMignotteSiksek_fib hj hnat

/-- If `(Nat.lucasNum n : ℤ) = y ^ j` for some `y : ℤ` and `1 < j`, then `n = 1` or `n = 3`. -/
@[megatheorem_corollary]
theorem lucasNum_eq_pow_implies {n : ℕ} {y : ℤ} {j : ℕ}
    (h : (Nat.lucasNum n : ℤ) = y ^ j) (hj : 1 < j) :
    n = 1 ∨ n = 3 := by
  have hnat : Nat.lucasNum n = y.natAbs ^ j := by
    have habs := congrArg Int.natAbs h
    simpa [Int.natAbs_pow] using habs
  exact Nat.bugeaudMignotteSiksek_lucas hj hnat

/-- Complete characterization of Fibonacci perfect powers over `ℤ`: `(Nat.fib n : ℤ)` equals
`y ^ j` for some `y : ℤ` and `1 < j` if and only if `n ∈ {0, 1, 2, 6, 12}`. -/
@[megatheorem_corollary]
theorem exists_pow_fib_iff (n : ℕ) :
    (∃ (y : ℤ) (j : ℕ), 1 < j ∧ (Nat.fib n : ℤ) = y ^ j) ↔
      n = 0 ∨ n = 1 ∨ n = 2 ∨ n = 6 ∨ n = 12 := by
  constructor
  · rintro ⟨y, j, hj, h⟩
    exact fib_eq_pow_implies h hj
  · intro hn
    obtain ⟨y, j, hj, h⟩ := (Nat.exists_pow_fib_iff n).mpr hn
    exact ⟨(y : ℤ), j, hj, by exact_mod_cast h⟩

/-- Complete characterization of companion Lucas perfect powers over `ℤ`: `(Nat.lucasNum n : ℤ)`
equals `y ^ j` for some `y : ℤ` and `1 < j` if and only if `n = 1` or `n = 3`. -/
@[megatheorem_corollary]
theorem exists_pow_lucasNum_iff (n : ℕ) :
    (∃ (y : ℤ) (j : ℕ), 1 < j ∧ (Nat.lucasNum n : ℤ) = y ^ j) ↔ n = 1 ∨ n = 3 := by
  constructor
  · rintro ⟨y, j, hj, h⟩
    exact lucasNum_eq_pow_implies h hj
  · intro hn
    obtain ⟨y, j, hj, h⟩ := (Nat.exists_pow_lucasNum_iff n).mpr hn
    exact ⟨(y : ℤ), j, hj, by exact_mod_cast h⟩

end Int

namespace ZMod

/-! ### Modular Obstruction Sharpness Witness Under Standard Lean Axioms -/

/-- Local-global sharpness witness modulo `7`: `F_4 = 3 ≡ 5^5 (mod 7)` gives a nontrivial modular
perfect-power congruence at the non-exceptional index `n = 4 ∉ {0, 1, 2, 6, 12}`. -/
theorem exists_fib_perfectPower_mod_seven :
    ∃ n y j : ℕ, 1 < j ∧ n ∉ ({0, 1, 2, 6, 12} : Finset ℕ) ∧
      (Nat.fib n : ZMod 7) = (y : ZMod 7) ^ j :=
  ⟨4, 5, 5, by decide, by decide, by decide⟩

end ZMod
