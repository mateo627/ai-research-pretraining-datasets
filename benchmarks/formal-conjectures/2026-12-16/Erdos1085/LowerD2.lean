/-
Drew Garman, BeaconLight Research · MIT
https://github.com/BeaconLight-Research/palomar-erdos-1085/blob/8482a3e2da5a0a25f77283475a01d1fdf9fc0bf5/Erdos1085/LowerD2.lean
Modified by RECUR for Lean 4.36. Use the Lean 4.36 natural number multiplicity API.
-/
module

public import Erdos1085.Defs
import Mathlib

/-!
# Erdős Problem 1085: Planar Unit-Distance Lower Bound (`d = 2`)

Proves `Erdos1085.erdos_1085.variants.lower_d2`:
$$\exists c > 0,\ \forall^\infty n,\ n^{1 + c / \log\log n} < f_2(n).$$
Uses Gaussian-integer prime splitting for primes `p ≡ 1 (mod 4)`, an elementary
Gauss circle lattice-point count via Lebesgue measure on `ℂ`, Mertens' theorem
for `p ≡ 1 (mod 4)`, and a scaled integer-lattice unit-distance construction.
-/

open Filter Real
open scoped EuclideanGeometry Topology Finset GaussianInt

namespace Erdos1085

/-! ### Section 2: Gaussian Integer Arithmetic and Prime-Product Representations -/

/-- Natural-number norm of a Gaussian integer `z ∈ GaussianInt`. -/
def normNat (z : GaussianInt) : ℕ := z.norm.natAbs

lemma normNat_cast_int (z : GaussianInt) : (normNat z : ℤ) = z.norm := by
  unfold normNat
  exact Int.natAbs_of_nonneg (GaussianInt.norm_nonneg z)

lemma normNat_eq_sq_add_sq (z : GaussianInt) : (normNat z : ℤ) = z.re ^ 2 + z.im ^ 2 := by
  rw [normNat_cast_int]
  simp [Zsqrtd.norm_def, sq]

lemma normNat_mul (z w : GaussianInt) : normNat (z * w) = normNat z * normNat w := by
  unfold normNat
  rw [Zsqrtd.norm_mul, Int.natAbs_mul]

lemma normNat_pow (z : GaussianInt) (k : ℕ) : normNat (z ^ k) = normNat z ^ k := by
  induction k with
  | zero => simp [normNat]
  | succ k ih => rw [pow_succ, pow_succ, normNat_mul, ih]

lemma normNat_star (z : GaussianInt) : normNat (star z) = normNat z := by
  unfold normNat
  simp [Zsqrtd.norm_def]

lemma normNat_one : normNat 1 = 1 := by
  simp [normNat]

lemma normNat_zero : normNat 0 = 0 := by
  simp [normNat]

lemma normNat_natCast (n : ℕ) : normNat (n : GaussianInt) = n ^ 2 := by
  have h : ((n : GaussianInt).norm : ℤ) = (n : ℤ) ^ 2 := by
    simp [Zsqrtd.norm_def, sq]
  unfold normNat
  rw [h]
  norm_cast

lemma normNat_eq_zero {z : GaussianInt} : normNat z = 0 ↔ z = 0 := by
  unfold normNat
  rw [Int.natAbs_eq_zero, GaussianInt.norm_eq_zero]

lemma normNat_pos {z : GaussianInt} : 0 < normNat z ↔ z ≠ 0 := by
  rw [Nat.pos_iff_ne_zero, ne_eq, normNat_eq_zero]

lemma mul_star_eq_normNat (z : GaussianInt) : z * star z = (normNat z : GaussianInt) := by
  have hz : z * star z = ((z.norm : ℤ) : GaussianInt) := (Zsqrtd.norm_eq_mul_conj z).symm
  rw [← normNat_cast_int z] at hz
  simpa using hz

lemma isUnit_iff_normNat_eq_one {z : GaussianInt} : IsUnit z ↔ normNat z = 1 := by
  constructor
  · rintro ⟨u, rfl⟩
    have h : normNat (u : GaussianInt) * normNat ((u⁻¹ : GaussianIntˣ) : GaussianInt) = 1 := by
      rw [← normNat_mul, Units.mul_inv, normNat_one]
    exact Nat.eq_one_of_mul_eq_one_right h
  · intro h
    refine isUnit_iff_exists_inv.mpr ⟨star z, ?_⟩
    rw [mul_star_eq_normNat, h, Nat.cast_one]

lemma prime_of_normNat_prime {g : GaussianInt} (h : (normNat g).Prime) : Prime g := by
  rw [← UniqueFactorizationMonoid.irreducible_iff_prime]
  refine ⟨?_, ?_⟩
  · intro hu
    rw [isUnit_iff_normNat_eq_one] at hu
    exact h.ne_one hu
  · intro a b hab
    have hmul : normNat a * normNat b = normNat g := by
      rw [← normNat_mul, ← hab]
    rcases (Nat.dvd_prime h).mp ⟨normNat b, hmul.symm⟩ with ha | ha
    · left; exact isUnit_iff_normNat_eq_one.mpr ha
    · right
      rw [ha] at hmul
      have hb : normNat b = 1 := by
        have hpos : 0 < normNat g := h.pos
        nlinarith
      exact isUnit_iff_normNat_eq_one.mpr hb

lemma prime_natCast_of_mod_four_eq_three {q : ℕ} (hq : q.Prime) (hq3 : q % 4 = 3) :
    Prime (q : GaussianInt) := by
  rw [← UniqueFactorizationMonoid.irreducible_iff_prime]
  refine ⟨?_, ?_⟩
  · intro hu
    rw [isUnit_iff_normNat_eq_one, normNat_natCast] at hu
    have : q = 1 := by nlinarith
    exact hq.ne_one this
  · intro a b hab
    have hmul : normNat a * normNat b = q ^ 2 := by
      rw [← normNat_mul, ← hab, normNat_natCast]
    have hdvd : normNat a ∣ q ^ 2 := ⟨normNat b, hmul.symm⟩
    rw [Nat.dvd_prime_pow hq] at hdvd
    rcases hdvd with ⟨i, hi, hai⟩
    have hi_cases : i = 0 ∨ i = 1 ∨ i = 2 := by omega
    rcases hi_cases with rfl | rfl | rfl
    · left; exact isUnit_iff_normNat_eq_one.mpr (by simpa using hai)
    · exfalso
      have hsq : (q : ℤ) = a.re ^ 2 + a.im ^ 2 := by
        rw [← normNat_eq_sq_add_sq a, hai, pow_one]
      have hmod : (a.re ^ 2 + a.im ^ 2) % 4 ≠ 3 := by
        have h1 : a.re ^ 2 % 4 = 0 ∨ a.re ^ 2 % 4 = 1 := by
          have := Int.emod_nonneg a.re (by norm_num : (4 : ℤ) ≠ 0)
          have := Int.emod_lt_of_pos a.re (by norm_num : (0 : ℤ) < 4)
          have hr : a.re % 4 = 0 ∨ a.re % 4 = 1 ∨ a.re % 4 = 2 ∨ a.re % 4 = 3 := by omega
          rcases hr with h | h | h | h <;>
            simp [sq, Int.mul_emod, h]
        have h2 : a.im ^ 2 % 4 = 0 ∨ a.im ^ 2 % 4 = 1 := by
          have := Int.emod_nonneg a.im (by norm_num : (4 : ℤ) ≠ 0)
          have := Int.emod_lt_of_pos a.im (by norm_num : (0 : ℤ) < 4)
          have hr : a.im % 4 = 0 ∨ a.im % 4 = 1 ∨ a.im % 4 = 2 ∨ a.im % 4 = 3 := by omega
          rcases hr with h | h | h | h <;>
            simp [sq, Int.mul_emod, h]
        omega
      have hqmod : (q : ℤ) % 4 = 3 := by omega
      omega
    · right
      rw [hai] at hmul
      have hb : normNat b = 1 := by
        have hpos : 0 < q ^ 2 := pow_pos hq.pos 2
        nlinarith
      exact isUnit_iff_normNat_eq_one.mpr hb

lemma not_dvd_star_of_normNat_prime_mod_four_eq_one {g : GaussianInt}
    (hp : (normNat g).Prime) (hp1 : normNat g % 4 = 1) : ¬ (g ∣ star g) := by
  rintro ⟨u, hu⟩
  have hnorm : normNat (star g) = normNat g * normNat u := by
    rw [hu, normNat_mul]
  rw [normNat_star] at hnorm
  have hu1 : normNat u = 1 := by
    have hpos : 0 < normNat g := hp.pos
    nlinarith
  have husq : u.re ^ 2 + u.im ^ 2 = 1 := by
    rw [← normNat_eq_sq_add_sq, hu1]; rfl
  have hu_cases : (u.re = 1 ∧ u.im = 0) ∨ (u.re = -1 ∧ u.im = 0) ∨
      (u.re = 0 ∧ u.im = 1) ∨ (u.re = 0 ∧ u.im = -1) := by
    have hre_lo : -1 ≤ u.re := by nlinarith [sq_nonneg u.im]
    have hre_hi : u.re ≤ 1 := by nlinarith [sq_nonneg u.im]
    have him_lo : -1 ≤ u.im := by nlinarith [sq_nonneg u.re]
    have him_hi : u.im ≤ 1 := by nlinarith [sq_nonneg u.re]
    have hre : u.re = -1 ∨ u.re = 0 ∨ u.re = 1 := by omega
    have him : u.im = -1 ∨ u.im = 0 ∨ u.im = 1 := by omega
    rcases hre with h | h | h <;> rcases him with k | k | k <;>
      (rw [h, k] at husq; omega)
  have hre_eq : g.re = g.re * u.re - g.im * u.im := by
    have := congr_arg Zsqrtd.re hu
    change g.re = g.re * u.re + (-1) * g.im * u.im at this
    linarith
  have him_eq : -g.im = g.re * u.im + g.im * u.re := by
    have := congr_arg Zsqrtd.im hu
    change -g.im = g.re * u.im + g.im * u.re at this
    exact this
  have hp_sq : (normNat g : ℤ) = g.re ^ 2 + g.im ^ 2 := normNat_eq_sq_add_sq g
  rcases hu_cases with ⟨hr, hi⟩ | ⟨hr, hi⟩ | ⟨hr, hi⟩ | ⟨hr, hi⟩
  · -- u = 1 => g.im = 0 => normNat g = g.re^2
    have him0 : g.im = 0 := by rw [hr, hi] at him_eq; linarith
    have hsq : normNat g = g.re.natAbs ^ 2 := by
      zify; rw [hp_sq, him0]; simp [sq_abs]
    rw [hsq] at hp
    exact hp.not_isSquare ⟨g.re.natAbs, by ring⟩
  · -- u = -1 => g.re = 0 => normNat g = g.im^2
    have hre0 : g.re = 0 := by rw [hr, hi] at hre_eq; linarith
    have hsq : normNat g = g.im.natAbs ^ 2 := by
      zify; rw [hp_sq, hre0]; simp [sq_abs]
    rw [hsq] at hp
    exact hp.not_isSquare ⟨g.im.natAbs, by ring⟩
  · -- u = i => g.re = -g.im => normNat g = 2 * g.im^2 (even, contradicts % 4 = 1)
    have heq : g.re = -g.im := by rw [hr, hi] at hre_eq; linarith
    have heven : (normNat g : ℤ) = 2 * g.im ^ 2 := by rw [hp_sq, heq]; ring
    omega
  · -- u = -i => g.re = g.im => normNat g = 2 * g.im^2 (even, contradicts % 4 = 1)
    have heq : g.re = g.im := by rw [hr, hi] at hre_eq; linarith
    have heven : (normNat g : ℤ) = 2 * g.im ^ 2 := by rw [hp_sq, heq]; ring
    omega

/-- Choose a Gaussian prime `g` of norm `p` for any prime `p ≡ 1 (mod 4)`. -/
noncomputable def splitPrime (p : ℕ) : GaussianInt :=
  if h : p.Prime ∧ p % 4 = 1 then
    letI : Fact p.Prime := ⟨h.1⟩
    let hex := Nat.Prime.sq_add_sq (p := p) (by omega)
    ⟨(hex.choose : ℤ), (hex.choose_spec.choose : ℤ)⟩
  else 1

lemma normNat_splitPrime {p : ℕ} (hp : p.Prime) (hp1 : p % 4 = 1) :
    normNat (splitPrime p) = p := by
  have h : p.Prime ∧ p % 4 = 1 := ⟨hp, hp1⟩
  rw [splitPrime, dite_eq_left_of_eq_true (eq_true h)]
  let : Fact p.Prime := ⟨hp⟩
  have hspec := (Nat.Prime.sq_add_sq (p := p) (by omega)).choose_spec.choose_spec
  zify
  rw [normNat_eq_sq_add_sq]
  dsimp only
  exact_mod_cast hspec

lemma prime_splitPrime {p : ℕ} (hp : p.Prime) (hp1 : p % 4 = 1) :
    Prime (splitPrime p) := by
  apply prime_of_normNat_prime
  rwa [normNat_splitPrime hp hp1]

lemma prime_star_splitPrime {p : ℕ} (hp : p.Prime) (hp1 : p % 4 = 1) :
    Prime (star (splitPrime p)) := by
  apply prime_of_normNat_prime
  rw [normNat_star, normNat_splitPrime hp hp1]
  exact hp

lemma splitPrime_not_dvd_star {p : ℕ} (hp : p.Prime) (hp1 : p % 4 = 1) :
    ¬ (splitPrime p ∣ star (splitPrime p)) := by
  apply not_dvd_star_of_normNat_prime_mod_four_eq_one
  · rwa [normNat_splitPrime hp hp1]
  · rwa [normNat_splitPrime hp hp1]

lemma splitPrime_mul_star {p : ℕ} (hp : p.Prime) (hp1 : p % 4 = 1) :
    splitPrime p * star (splitPrime p) = (p : GaussianInt) := by
  rw [mul_star_eq_normNat, normNat_splitPrime hp hp1]

/-- For any finite set `S` of primes `p ≡ 1 (mod 4)`, the product `M = ∏ p ∈ S, p`
has at least `2 ^ S.card` distinct representations `a^2 + b^2 = M` with `(a, b) ∈ ℤ × ℤ`. -/
theorem representations_of_prod_primes_mod_four_eq_one (S : Finset ℕ)
    (hS : ∀ p ∈ S, p.Prime ∧ p % 4 = 1) :
    ∃ V : Finset (ℤ × ℤ), V.card = 2 ^ S.card ∧
      ∀ v ∈ V, v.1 ^ 2 + v.2 ^ 2 = ((∏ p ∈ S, p : ℕ) : ℤ) := by
  let repG : Finset ℕ → GaussianInt := fun T =>
    (∏ p ∈ T, splitPrime p) * (∏ p ∈ S \ T, star (splitPrime p))
  let repPair : Finset ℕ → ℤ × ℤ := fun T => ((repG T).re, (repG T).im)
  have hnorm : ∀ T ∈ S.powerset, normNat (repG T) = ∏ p ∈ S, p := by
    intro T hT
    have hTsub : T ⊆ S := Finset.mem_powerset.mp hT
    have hnorm_prod : ∀ A : Finset ℕ, ∀ f : ℕ → GaussianInt,
        normNat (∏ p ∈ A, f p) = ∏ p ∈ A, normNat (f p) := by
      intro A f
      induction A using Finset.cons_induction with
      | empty => simp [normNat_one]
      | cons a s ha ih => rw [Finset.prod_cons, Finset.prod_cons, normNat_mul, ih]
    calc
      normNat (repG T)
          = (∏ p ∈ T, normNat (splitPrime p)) * (∏ p ∈ S \ T, normNat (star (splitPrime p))) := by
            rw [normNat_mul, hnorm_prod, hnorm_prod]
      _ = (∏ p ∈ T, p) * (∏ p ∈ S \ T, p) := by
            congr 1
            · apply Finset.prod_congr rfl
              intro p hp
              exact normNat_splitPrime (hS p (hTsub hp)).1 (hS p (hTsub hp)).2
            · apply Finset.prod_congr rfl
              intro p hp
              rw [normNat_star]
              exact normNat_splitPrime (hS p (Finset.sdiff_subset hp)).1
                (hS p (Finset.sdiff_subset hp)).2
      _ = ∏ p ∈ S, p := by rw [mul_comm, Finset.prod_sdiff hTsub]
  have hinj : Set.InjOn repPair (S.powerset : Set (Finset ℕ)) := by
    intro T₁ hT₁ T₂ hT₂ heq
    have hT₁sub : T₁ ⊆ S := Finset.mem_powerset.mp (Finset.mem_coe.mp hT₁)
    have hT₂sub : T₂ ⊆ S := Finset.mem_powerset.mp (Finset.mem_coe.mp hT₂)
    have hG : repG T₁ = repG T₂ := by
      apply Zsqrtd.ext
      · exact congr_arg Prod.fst heq
      · exact congr_arg Prod.snd heq
    have hsub : ∀ {A B : Finset ℕ}, A ⊆ S → B ⊆ S → repG A = repG B → A ⊆ B := by
      intro A B hA hB hAB p hpA
      by_contra hpB
      have hpS : p ∈ S := hA hpA
      have hp_prime : Prime (splitPrime p) := prime_splitPrime (hS p hpS).1 (hS p hpS).2
      have hdvdA : splitPrime p ∣ repG A :=
        dvd_mul_of_dvd_left (Finset.dvd_prod_of_mem _ hpA) _
      rw [hAB] at hdvdA
      rcases hp_prime.dvd_or_dvd hdvdA with h1 | h2
      · rw [hp_prime.dvd_finsetProd_iff] at h1
        rcases h1 with ⟨q, hqB, hqp⟩
        have hqS : q ∈ S := hB hqB
        have hndvd : p ∣ q := by
          rcases hqp with ⟨w, hw⟩
          refine ⟨normNat w, ?_⟩
          have := congr_arg normNat hw
          rw [normNat_mul, normNat_splitPrime (hS q hqS).1 (hS q hqS).2,
              normNat_splitPrime (hS p hpS).1 (hS p hpS).2] at this
          exact this
        have hpq : p = q := ((Nat.dvd_prime (hS q hqS).1).mp hndvd).resolve_left (hS p hpS).1.ne_one
        exact hpB (hpq ▸ hqB)
      · rw [hp_prime.dvd_finsetProd_iff] at h2
        rcases h2 with ⟨q, hqB, hqp⟩
        have hqS : q ∈ S := Finset.sdiff_subset hqB
        have hndvd : p ∣ q := by
          rcases hqp with ⟨w, hw⟩
          refine ⟨normNat w, ?_⟩
          have := congr_arg normNat hw
          rw [normNat_mul, normNat_star, normNat_splitPrime (hS q hqS).1 (hS q hqS).2,
              normNat_splitPrime (hS p hpS).1 (hS p hpS).2] at this
          exact this
        have hpq : p = q := ((Nat.dvd_prime (hS q hqS).1).mp hndvd).resolve_left (hS p hpS).1.ne_one
        rw [← hpq] at hqp
        exact splitPrime_not_dvd_star (hS p hpS).1 (hS p hpS).2 hqp
    exact Finset.Subset.antisymm (hsub hT₁sub hT₂sub hG) (hsub hT₂sub hT₁sub hG.symm)
  refine ⟨S.powerset.image repPair, ?_, ?_⟩
  · rw [Finset.card_image_of_injOn hinj, Finset.card_powerset]
  · intro v hv
    rcases Finset.mem_image.mp hv with ⟨T, hT, rfl⟩
    dsimp only [repPair]
    rw [← normNat_eq_sq_add_sq (repG T), hnorm T hT]

/-! ### Section 3: Scaled Lattice Construction in `ℝ^2` (Finite-Prime-Product Engine) -/

/-- The lattice point `(a / √M, b / √M)` in `ℝ^2`. -/
noncomputable def gridPt (M : ℕ) (a b : ℤ) : ℝ^ 2 :=
  WithLp.toLp 2 ![(a : ℝ) / Real.sqrt M, (b : ℝ) / Real.sqrt M]

lemma gridPt_injective {M : ℕ} (hM : 0 < M) :
    Function.Injective (fun p : ℤ × ℤ => gridPt M p.1 p.2) := by
  intro p q hpq
  have hsqrt : (0 : ℝ) < Real.sqrt M := Real.sqrt_pos.mpr (by exact_mod_cast hM)
  have h0 : (gridPt M p.1 p.2).ofLp 0 = (gridPt M q.1 q.2).ofLp 0 :=
    congr_fun (congr_arg WithLp.ofLp hpq) 0
  have h1 : (gridPt M p.1 p.2).ofLp 1 = (gridPt M q.1 q.2).ofLp 1 :=
    congr_fun (congr_arg WithLp.ofLp hpq) 1
  simp only [gridPt, WithLp.ofLp_toLp, Matrix.cons_val_zero, Matrix.cons_val_one] at h0 h1
  have ha : (p.1 : ℝ) = (q.1 : ℝ) := (div_left_inj' hsqrt.ne').mp h0
  have hb : (p.2 : ℝ) = (q.2 : ℝ) := (div_left_inj' hsqrt.ne').mp h1
  exact Prod.ext (by exact_mod_cast ha) (by exact_mod_cast hb)

lemma dist_gridPt_eq_one {M : ℕ} (hM : 0 < M) {a₁ b₁ a₂ b₂ : ℤ}
    (h : (a₂ - a₁) ^ 2 + (b₂ - b₁) ^ 2 = (M : ℤ)) :
    dist (gridPt M a₁ b₁) (gridPt M a₂ b₂) = 1 := by
  have hMpos : (0 : ℝ) < (M : ℝ) := by exact_mod_cast hM
  have hsqrt_ne : Real.sqrt M ≠ 0 := (Real.sqrt_pos.mpr hMpos).ne'
  rw [EuclideanSpace.dist_eq]
  simp only [Fin.sum_univ_two, gridPt, WithLp.ofLp_toLp,
    Matrix.cons_val_zero, Matrix.cons_val_one, Real.dist_eq, sq_abs]
  have hR : ((a₁ : ℝ) - (a₂ : ℝ)) ^ 2 + ((b₁ : ℝ) - (b₂ : ℝ)) ^ 2 = (M : ℝ) := by
    have h' : ((a₂ - a₁ : ℤ) : ℝ) ^ 2 + ((b₂ - b₁ : ℤ) : ℝ) ^ 2 = (M : ℝ) := by
      exact_mod_cast h
    push_cast at h'
    linarith
  have hsum : ((a₁ : ℝ) / Real.sqrt M - (a₂ : ℝ) / Real.sqrt M) ^ 2 +
      ((b₁ : ℝ) / Real.sqrt M - (b₂ : ℝ) / Real.sqrt M) ^ 2 = 1 := by
    have hsq : Real.sqrt M ^ 2 = (M : ℝ) := Real.sq_sqrt hMpos.le
    field_simp [hsqrt_ne]
    rw [hsq]
    linarith
  rw [hsum, Real.sqrt_one]

/-- Scaled lattice lower bound: if `M ≥ 1` has a set `V` of integer representations
`u^2 + v^2 = M` and `n ≥ 64 * M`, then `f 2 n ≥ (n / 8) * V.card`. -/
theorem scaled_lattice_lower_bound {M n : ℕ} (hM : 1 ≤ M) (hn : 64 * M ≤ n)
    (V : Finset (ℤ × ℤ)) (hV : ∀ v ∈ V, v.1 ^ 2 + v.2 ^ 2 = (M : ℤ)) :
    ((n : ℝ) / 8) * (V.card : ℝ) ≤ (f 2 n : ℝ) := by
  have hMpos : 0 < M := by omega
  let L : ℕ := Nat.sqrt n
  let R : ℕ := Nat.sqrt M
  have hLsq : L ^ 2 ≤ n := Nat.sqrt_le' n
  have hRsq : R ^ 2 ≤ M := Nat.sqrt_le' M
  have h8R_le_L : 8 * R ≤ L := by
    rw [Nat.le_sqrt]
    calc
      (8 * R) * (8 * R) = 64 * R ^ 2 := by ring
      _ ≤ 64 * M := Nat.mul_le_mul_left 64 hRsq
      _ ≤ n := hn
  have hL_ge_8 : 8 ≤ L := by
    have hR1 : 1 ≤ R := Nat.le_sqrt.mpr (by omega)
    omega
  -- Construct the n-point set: L×L grid plus n - L^2 padding points.
  let gridIdx : Finset (ℤ × ℤ) :=
    ((Finset.range L) ×ˢ (Finset.range L)).image (fun p => ((p.1 : ℤ), (p.2 : ℤ)))
  let padIdx : Finset (ℤ × ℤ) :=
    (Finset.range (n - L ^ 2)).image (fun j => (((L + 1 + j : ℕ) : ℤ), (0 : ℤ)))
  have hdisj : Disjoint gridIdx padIdx := by
    rw [Finset.disjoint_left]
    intro p hp1 hp2
    rcases Finset.mem_image.mp hp1 with ⟨q, hq, rfl⟩
    rcases Finset.mem_image.mp hp2 with ⟨j, _, hj⟩
    have hq1 : q.1 < L := Finset.mem_range.mp (Finset.mem_product.mp hq).1
    have hfst : (q.1 : ℤ) = ((L + 1 + j : ℕ) : ℤ) := (congr_arg Prod.fst hj).symm
    omega
  let allIdx : Finset (ℤ × ℤ) := gridIdx ∪ padIdx
  let s : Finset (ℝ^ 2) := allIdx.image (fun p => gridPt M p.1 p.2)
  have hgrid_card : gridIdx.card = L ^ 2 := by
    rw [Finset.card_image_of_injective]
    · simp [sq]
    · intro p q hpq
      have h1 : (p.1 : ℤ) = (q.1 : ℤ) := congr_arg Prod.fst hpq
      have h2 : (p.2 : ℤ) = (q.2 : ℤ) := congr_arg Prod.snd hpq
      exact Prod.ext (by exact_mod_cast h1) (by exact_mod_cast h2)
  have hpad_card : padIdx.card = n - L ^ 2 := by
    rw [Finset.card_image_of_injective]
    · simp
    · intro i j hij
      have hfst : ((L + 1 + i : ℕ) : ℤ) = ((L + 1 + j : ℕ) : ℤ) := congr_arg Prod.fst hij
      omega
  have hs_card : s.card = n := by
    rw [Finset.card_image_of_injective _ (gridPt_injective hMpos),
      Finset.card_union_of_disjoint hdisj, hgrid_card, hpad_card]
    omega
  -- Count unit-distance pairs generated by inner grid points and vectors in V.
  let innerGrid : Finset (ℕ × ℕ) := Finset.Ico R (L - R) ×ˢ Finset.Ico R (L - R)
  let pairs : Finset ((ℕ × ℕ) × (ℤ × ℤ)) := innerGrid ×ˢ V
  let toEdge : (ℕ × ℕ) × (ℤ × ℤ) → Sym2 (ℝ^ 2) := fun x =>
    s(gridPt M (x.1.1 : ℤ) (x.1.2 : ℤ),
      gridPt M ((x.1.1 : ℤ) + x.2.1) ((x.1.2 : ℤ) + x.2.2))
  let unitPairs : Finset (Sym2 (ℝ^ 2)) := {p ∈ s.sym2 | dist p.out.1 p.out.2 = 1}
  have hmaps : ∀ x ∈ pairs, toEdge x ∈ unitPairs := by
    intro ⟨⟨a, b⟩, ⟨u, v⟩⟩ hx
    rcases Finset.mem_product.mp hx with ⟨hab, huv⟩
    rcases Finset.mem_product.mp hab with ⟨ha, hb⟩
    dsimp only at ha hb huv
    rw [Finset.mem_Ico] at ha hb
    have huv_eq : u ^ 2 + v ^ 2 = (M : ℤ) := hV (u, v) huv
    have hu_abs : u.natAbs ≤ R := by
      rw [Nat.le_sqrt]
      zify; rw [← sq, sq_abs]; nlinarith [sq_nonneg v]
    have hv_abs : v.natAbs ≤ R := by
      rw [Nat.le_sqrt]
      zify; rw [← sq, sq_abs]; nlinarith [sq_nonneg u]
    have hmem1 : gridPt M (a : ℤ) (b : ℤ) ∈ s := by
      refine Finset.mem_image.mpr ⟨((a : ℤ), (b : ℤ)), Finset.mem_union_left _ ?_, rfl⟩
      refine Finset.mem_image.mpr ⟨(a, b), Finset.mem_product.mpr ⟨?_, ?_⟩, rfl⟩
      · exact Finset.mem_range.mpr (by omega)
      · exact Finset.mem_range.mpr (by omega)
    have hmem2 : gridPt M ((a : ℤ) + u) ((b : ℤ) + v) ∈ s := by
      have ha'0 : 0 ≤ (a : ℤ) + u := by omega
      have hb'0 : 0 ≤ (b : ℤ) + v := by omega
      have ha'L : ((a : ℤ) + u).toNat < L := by omega
      have hb'L : ((b : ℤ) + v).toNat < L := by omega
      refine Finset.mem_image.mpr ⟨((a : ℤ) + u, (b : ℤ) + v), Finset.mem_union_left _ ?_, rfl⟩
      refine Finset.mem_image.mpr ⟨(((a : ℤ) + u).toNat, ((b : ℤ) + v).toNat),
        Finset.mem_product.mpr ⟨Finset.mem_range.mpr ha'L, Finset.mem_range.mpr hb'L⟩, ?_⟩
      ext <;> simp [ha'0, hb'0]
    refine Finset.mem_filter.mpr ⟨Finset.mk_mem_sym2_iff.mpr ⟨hmem1, hmem2⟩, ?_⟩
    rw [sym2_out_dist]
    apply dist_gridPt_eq_one hMpos
    ring_nf
    linarith
  have hfiber : ∀ e ∈ unitPairs, (#{x ∈ pairs | toEdge x = e}) ≤ 2 := by
    intro e _
    induction e using Sym2.ind with
    | _ p q =>
      have hsub : {x ∈ pairs | toEdge x = s(p, q)} ⊆
          ({x ∈ pairs | gridPt M (x.1.1 : ℤ) (x.1.2 : ℤ) = p ∧
            gridPt M ((x.1.1 : ℤ) + x.2.1) ((x.1.2 : ℤ) + x.2.2) = q}) ∪
          ({x ∈ pairs | gridPt M (x.1.1 : ℤ) (x.1.2 : ℤ) = q ∧
            gridPt M ((x.1.1 : ℤ) + x.2.1) ((x.1.2 : ℤ) + x.2.2) = p}) := by
        intro x hx
        rw [Finset.mem_filter] at hx
        rw [Sym2.eq_iff] at hx
        rcases hx.2 with h1 | h2
        · exact Finset.mem_union_left _ (Finset.mem_filter.mpr ⟨hx.1, h1⟩)
        · exact Finset.mem_union_right _ (Finset.mem_filter.mpr ⟨hx.1, h2⟩)
      have hcard_one : ∀ a b : ℝ^ 2,
          (#{x ∈ pairs | gridPt M (x.1.1 : ℤ) (x.1.2 : ℤ) = a ∧
            gridPt M ((x.1.1 : ℤ) + x.2.1) ((x.1.2 : ℤ) + x.2.2) = b}) ≤ 1 := by
        intro a b
        rw [Finset.card_le_one]
        intro x hx y hy
        rw [Finset.mem_filter] at hx hy
        have h1 := @gridPt_injective M hMpos ((x.1.1 : ℤ), (x.1.2 : ℤ)) ((y.1.1 : ℤ), (y.1.2 : ℤ))
          (hx.2.1.trans hy.2.1.symm)
        have h2 := @gridPt_injective M hMpos
          (((x.1.1 : ℤ) + x.2.1), ((x.1.2 : ℤ) + x.2.2))
          (((y.1.1 : ℤ) + y.2.1), ((y.1.2 : ℤ) + y.2.2))
          (hx.2.2.trans hy.2.2.symm)
        have hx1 : x.1.1 = y.1.1 := by
          have := congr_arg Prod.fst h1; dsimp only at this; exact_mod_cast this
        have hx2 : x.1.2 = y.1.2 := by
          have := congr_arg Prod.snd h1; dsimp only at this; exact_mod_cast this
        have hu : x.2.1 = y.2.1 := by
          have := congr_arg Prod.fst h2; dsimp only at this; omega
        have hv : x.2.2 = y.2.2 := by
          have := congr_arg Prod.snd h2; dsimp only at this; omega
        exact Prod.ext (Prod.ext hx1 hx2) (Prod.ext hu hv)
      calc
        (#{x ∈ pairs | toEdge x = s(p, q)})
            ≤ (#(({x ∈ pairs | gridPt M (x.1.1 : ℤ) (x.1.2 : ℤ) = p ∧
                gridPt M ((x.1.1 : ℤ) + x.2.1) ((x.1.2 : ℤ) + x.2.2) = q}) ∪
              ({x ∈ pairs | gridPt M (x.1.1 : ℤ) (x.1.2 : ℤ) = q ∧
                gridPt M ((x.1.1 : ℤ) + x.2.1) ((x.1.2 : ℤ) + x.2.2) = p}))) :=
              Finset.card_le_card hsub
        _ ≤ _ + _ := Finset.card_union_le _ _
        _ ≤ 1 + 1 := Nat.add_le_add (hcard_one p q) (hcard_one q p)
        _ = 2 := rfl
  have hcount : pairs.card ≤ 2 * unitDistNum s := by
    have hcard := Finset.card_le_mul_card_image pairs (2 : ℕ) (f := toEdge) (fun e he => ?_)
    · calc
        pairs.card ≤ 2 * (pairs.image toEdge).card := hcard
        _ ≤ 2 * unitPairs.card := by
            apply Nat.mul_le_mul_left 2
            apply Finset.card_le_card
            intro e he
            rcases Finset.mem_image.mp he with ⟨x, hx, rfl⟩
            exact hmaps x hx
        _ = 2 * unitDistNum s := rfl
    · rcases Finset.mem_image.mp he with ⟨x, hx, rfl⟩
      exact hfiber (toEdge x) (hmaps x hx)
  have hpairs_card : pairs.card = (L - 2 * R) ^ 2 * V.card := by
    simp only [pairs, innerGrid, Finset.card_product, Nat.card_Ico]
    have hsub : L - R - R = L - 2 * R := by omega
    rw [hsub, sq]
  -- Bound (L - 2 * R)^2 ≥ n / 4.
  have hbound : n ≤ 4 * (L - 2 * R) ^ 2 := by
    have hn_lt : n < (L + 1) ^ 2 := by
      have := Nat.lt_succ_sqrt n
      nlinarith
    have h1 : 4 * (L - 2 * R) ≥ 3 * L := by omega
    have h2 : 8 * (L + 1) ≤ 9 * L := by omega
    nlinarith
  have hnat_bound : n * V.card ≤ 8 * unitDistNum s := by
    calc
      n * V.card ≤ (4 * (L - 2 * R) ^ 2) * V.card := Nat.mul_le_mul_right _ hbound
      _ = 4 * pairs.card := by rw [hpairs_card]; ring
      _ ≤ 4 * (2 * unitDistNum s) := Nat.mul_le_mul_left 4 hcount
      _ = 8 * unitDistNum s := by ring
  have hle_f : unitDistNum s ≤ f 2 n := unitDistNum_le_f s hs_card
  have hreal : (n : ℝ) * (V.card : ℝ) ≤ 8 * (f 2 n : ℝ) := by
    exact_mod_cast le_trans hnat_bound (Nat.mul_le_mul_left 8 hle_f)
  linarith

/-- **Exact Finite-Prime-Product Engine**: for any finite set `S` of primes `p ≡ 1 (mod 4)`
with `M = ∏ p ∈ S, p` and every `n ≥ 64 * M`,
$$\frac{n}{8} \cdot 2^{|S|} \le f_2(n).$$ -/
public theorem erdos_1085_finite_prime_product (S : Finset ℕ)
    (hS : ∀ p ∈ S, p.Prime ∧ p % 4 = 1) {n : ℕ} (hn : 64 * (∏ p ∈ S, p) ≤ n) :
    ((n : ℝ) / 8) * (2 : ℝ) ^ S.card ≤ (f 2 n : ℝ) := by
  rcases representations_of_prod_primes_mod_four_eq_one S hS with ⟨V, hVcard, hVsq⟩
  have hM : 1 ≤ ∏ p ∈ S, p := by
    apply Nat.succ_le_of_lt
    exact Finset.prod_pos (fun p hp => (hS p hp).1.pos)
  have h := scaled_lattice_lower_bound hM hn V hVsq
  rw [hVcard] at h
  simpa using h

/-! ### Section 4: Gauss Circle Estimate via Lebesgue Measure on `ℂ` -/

/-- The finite set of nonzero Gaussian integers of norm at most `N`. -/
noncomputable def gaussBall (N : ℕ) : Finset GaussianInt :=
  let R : ℤ := (Nat.sqrt N : ℤ)
  (((Finset.Icc (-R) R) ×ˢ (Finset.Icc (-R) R)).image
    (fun p : ℤ × ℤ => (⟨p.1, p.2⟩ : GaussianInt))).filter
    (fun z => 0 < normNat z ∧ normNat z ≤ N)

lemma mem_gaussBall {N : ℕ} {z : GaussianInt} :
    z ∈ gaussBall N ↔ 0 < normNat z ∧ normNat z ≤ N := by
  unfold gaussBall
  simp only [Finset.mem_filter, Finset.mem_image, Finset.mem_product, Finset.mem_Icc,
    and_iff_right_iff_imp]
  rintro ⟨_, hle⟩
  refine ⟨(z.re, z.im), ⟨?_, ?_⟩, ?_⟩
  · have hre : z.re.natAbs ≤ Nat.sqrt N := by
      rw [Nat.le_sqrt]
      zify; rw [← sq, sq_abs]
      have hsq := normNat_eq_sq_add_sq z
      nlinarith [sq_nonneg z.im]
    omega
  · have him : z.im.natAbs ≤ Nat.sqrt N := by
      rw [Nat.le_sqrt]
      zify; rw [← sq, sq_abs]
      have hsq := normNat_eq_sq_add_sq z
      nlinarith [sq_nonneg z.re]
    omega
  · cases z; rfl

lemma gaussBall_zero : gaussBall 0 = ∅ := by
  ext z
  simp only [mem_gaussBall, Finset.notMem_empty, iff_false]
  omega

/-- The unit square `[z.re, z.re + 1) × [z.im, z.im + 1)` in `ℂ`. -/
private noncomputable def unitSq (z : GaussianInt) : Set ℂ :=
  Complex.measurableEquivRealProd ⁻¹'
    (Set.Ico (z.re : ℝ) ((z.re : ℝ) + 1) ×ˢ Set.Ico (z.im : ℝ) ((z.im : ℝ) + 1))

private lemma unitSq_measurable (z : GaussianInt) : MeasurableSet (unitSq z) :=
  Complex.measurableEquivRealProd.measurable (measurableSet_Ico.prod measurableSet_Ico)

private lemma volume_unitSq (z : GaussianInt) : MeasureTheory.volume (unitSq z) = 1 := by
  unfold unitSq
  rw [Complex.volume_preserving_equiv_real_prod.measure_preimage_equiv]
  rw [MeasureTheory.Measure.volume_eq_prod, MeasureTheory.Measure.prod_prod]
  simp [Real.volume_Ico]

private lemma unitSq_pairwiseDisjoint :
    (Set.univ : Set GaussianInt).PairwiseDisjoint unitSq := by
  intro z₁ _ z₂ _ hne
  rw [Function.onFun, Set.disjoint_left]
  intro w hw₁ hw₂
  simp only [unitSq, Set.mem_preimage, Complex.measurableEquivRealProd_apply,
    Set.mem_prod, Set.mem_Ico] at hw₁ hw₂
  have hre : z₁.re = z₂.re := by
    have h1 : (z₁.re : ℝ) < (z₂.re : ℝ) + 1 := lt_of_le_of_lt hw₁.1.1 hw₂.1.2
    have h2 : (z₂.re : ℝ) < (z₁.re : ℝ) + 1 := lt_of_le_of_lt hw₂.1.1 hw₁.1.2
    have h1' : z₁.re < z₂.re + 1 := by exact_mod_cast h1
    have h2' : z₂.re < z₁.re + 1 := by exact_mod_cast h2
    omega
  have him : z₁.im = z₂.im := by
    have h1 : (z₁.im : ℝ) < (z₂.im : ℝ) + 1 := lt_of_le_of_lt hw₁.2.1 hw₂.2.2
    have h2 : (z₂.im : ℝ) < (z₁.im : ℝ) + 1 := lt_of_le_of_lt hw₂.2.1 hw₁.2.2
    have h1' : z₁.im < z₂.im + 1 := by exact_mod_cast h1
    have h2' : z₂.im < z₁.im + 1 := by exact_mod_cast h2
    omega
  exact hne (Zsqrtd.ext hre him)

private lemma complex_norm_sub_le_two_of_mem_unitSq {z : GaussianInt} {w : ℂ}
    (hw : w ∈ unitSq z) : ‖w - (z : ℂ)‖ ≤ 2 := by
  simp only [unitSq, Set.mem_preimage, Complex.measurableEquivRealProd_apply,
    Set.mem_prod, Set.mem_Ico] at hw
  have hre : |(w - (z : ℂ)).re| ≤ 1 := by
    rw [Complex.sub_re, ← GaussianInt.intCast_re, abs_le]
    constructor <;> linarith
  have him : |(w - (z : ℂ)).im| ≤ 1 := by
    rw [Complex.sub_im, ← GaussianInt.intCast_im, abs_le]
    constructor <;> linarith
  have hnsq : Complex.normSq (w - (z : ℂ)) ≤ 4 := by
    rw [Complex.normSq_apply]
    have h1 : (w - (z : ℂ)).re ^ 2 ≤ 1 := by
      nlinarith [sq_abs (w - (z : ℂ)).re, abs_nonneg (w - (z : ℂ)).re]
    have h2 : (w - (z : ℂ)).im ^ 2 ≤ 1 := by
      nlinarith [sq_abs (w - (z : ℂ)).im, abs_nonneg (w - (z : ℂ)).im]
    nlinarith [sq (w - (z : ℂ)).re, sq (w - (z : ℂ)).im]
  rw [Complex.norm_def]
  calc
    Real.sqrt (Complex.normSq (w - (z : ℂ))) ≤ Real.sqrt 4 := Real.sqrt_le_sqrt hnsq
    _ = 2 := by norm_num

private lemma complex_norm_gauss (z : GaussianInt) :
    ‖(z : ℂ)‖ = Real.sqrt (normNat z : ℝ) := by
  rw [Complex.norm_def, ← GaussianInt.intCast_real_norm, ← normNat_cast_int]
  norm_cast

/-- Elementary Gauss circle bound: for every `N ≥ 1`,
$$||B(N)| - \pi N| \le 32 \sqrt{N}.$$ -/
theorem gaussBall_card_error {N : ℕ} (hN : 1 ≤ N) :
    |((gaussBall N).card : ℝ) - π * (N : ℝ)| ≤ 32 * Real.sqrt N := by
  have hNpos : (0 : ℝ) < (N : ℝ) := by exact_mod_cast (by omega : 0 < N)
  have hsqrtN_ge_one : 1 ≤ Real.sqrt N := by
    rw [Real.le_sqrt (by norm_num) hNpos.le]
    norm_cast
  -- Upper bound: ⋃_{z ∈ gaussBall N} unitSq z ⊆ closedBall 0 (√N + 2).
  have hupper : ((gaussBall N).card : ℝ) ≤ π * (N : ℝ) + 32 * Real.sqrt N := by
    have hsub : (⋃ z ∈ gaussBall N, unitSq z) ⊆ Metric.closedBall (0 : ℂ) (Real.sqrt N + 2) := by
      intro w hw
      simp only [Set.mem_iUnion] at hw
      rcases hw with ⟨z, hz, hwz⟩
      rw [Metric.mem_closedBall, dist_zero_right]
      have hzN : normNat z ≤ N := (mem_gaussBall.mp hz).2
      have hz_norm : ‖(z : ℂ)‖ ≤ Real.sqrt N := by
        rw [complex_norm_gauss]
        exact Real.sqrt_le_sqrt (by exact_mod_cast hzN)
      have hdiff : ‖w - (z : ℂ)‖ ≤ 2 := complex_norm_sub_le_two_of_mem_unitSq hwz
      have htri : ‖w‖ ≤ ‖(z : ℂ)‖ + ‖w - (z : ℂ)‖ := by
        simpa [add_sub_cancel] using norm_add_le (z : ℂ) (w - (z : ℂ))
      linarith
    have hvol : MeasureTheory.volume (⋃ z ∈ gaussBall N, unitSq z) ≤
        MeasureTheory.volume (Metric.closedBall (0 : ℂ) (Real.sqrt N + 2)) :=
      MeasureTheory.measure_mono hsub
    have hbi : MeasureTheory.volume (⋃ z ∈ gaussBall N, unitSq z) = ((gaussBall N).card : ENNReal) := by
      rw [MeasureTheory.measure_biUnion_finset
        (fun z₁ _ z₂ _ hne => unitSq_pairwiseDisjoint (Set.mem_univ z₁) (Set.mem_univ z₂) hne)
        (fun z _ => unitSq_measurable z)]
      simp [volume_unitSq]
    rw [hbi, Complex.volume_closedBall] at hvol
    have hvol_real : ((gaussBall N).card : ℝ) ≤ (Real.sqrt N + 2) ^ 2 * π := by
      have hr : 0 ≤ Real.sqrt N + 2 := by positivity
      have h1 : ENNReal.ofReal ((gaussBall N).card : ℝ) ≤
          ENNReal.ofReal ((Real.sqrt N + 2) ^ 2 * π) := by
        rw [ENNReal.ofReal_natCast, ENNReal.ofReal_mul (sq_nonneg _), ENNReal.ofReal_pow hr,
          ← NNReal.coe_real_pi, ENNReal.ofReal_coe_nnreal]
        exact hvol
      exact (ENNReal.ofReal_le_ofReal_iff (by positivity)).mp h1
    have hsq : Real.sqrt N ^ 2 = (N : ℝ) := Real.sq_sqrt hNpos.le
    have hpi : π < 4 := Real.pi_lt_four
    nlinarith [Real.pi_pos]
  -- Lower bound: for N ≥ 4, closedBall 0 (√N - 2) ⊆ ⋃_{z ∈ insert 0 (gaussBall N)} unitSq z.
  have hlower : π * (N : ℝ) - 32 * Real.sqrt N ≤ ((gaussBall N).card : ℝ) := by
    by_cases hN4 : N < 4
    · have hN3 : (N : ℝ) ≤ 3 := by exact_mod_cast (by omega : N ≤ 3)
      have hpi : π < 4 := Real.pi_lt_four
      have hcard0 : (0 : ℝ) ≤ ((gaussBall N).card : ℝ) := Nat.cast_nonneg _
      nlinarith [Real.pi_pos]
    · have hN4' : (4 : ℝ) ≤ (N : ℝ) := by exact_mod_cast (by omega : 4 ≤ N)
      have hsqrt2 : 2 ≤ Real.sqrt N := by
        rw [Real.le_sqrt (by norm_num) hNpos.le]
        linarith
      have hsub : Metric.closedBall (0 : ℂ) (Real.sqrt N - 2) ⊆
          ⋃ z ∈ insert (0 : GaussianInt) (gaussBall N), unitSq z := by
        intro w hw
        rw [Metric.mem_closedBall, dist_zero_right] at hw
        let z : GaussianInt := ⟨⌊w.re⌋, ⌊w.im⌋⟩
        have hwz : w ∈ unitSq z := by
          simp only [unitSq, Set.mem_preimage, Complex.measurableEquivRealProd_apply,
            Set.mem_prod, Set.mem_Ico, z]
          exact ⟨⟨Int.floor_le w.re, Int.lt_floor_add_one w.re⟩,
                 ⟨Int.floor_le w.im, Int.lt_floor_add_one w.im⟩⟩
        have hz_norm : ‖(z : ℂ)‖ ≤ Real.sqrt N := by
          have hdiff : ‖w - (z : ℂ)‖ ≤ 2 := complex_norm_sub_le_two_of_mem_unitSq hwz
          have htri : ‖(z : ℂ)‖ ≤ ‖w‖ + ‖w - (z : ℂ)‖ := by
            have := norm_sub_le w (w - (z : ℂ))
            simpa using this
          linarith
        have hzN : normNat z ≤ N := by
          rw [complex_norm_gauss] at hz_norm
          have hsq := mul_self_le_mul_self (Real.sqrt_nonneg _) hz_norm
          rw [Real.mul_self_sqrt (Nat.cast_nonneg _), Real.mul_self_sqrt hNpos.le] at hsq
          exact_mod_cast hsq
        simp only [Set.mem_iUnion]
        refine ⟨z, ?_, hwz⟩
        by_cases hz0 : z = 0
        · rw [hz0]; exact Finset.mem_insert_self 0 _
        · exact Finset.mem_insert_of_mem (mem_gaussBall.mpr ⟨normNat_pos.mpr hz0, hzN⟩)
      have hvol : MeasureTheory.volume (Metric.closedBall (0 : ℂ) (Real.sqrt N - 2)) ≤
          MeasureTheory.volume (⋃ z ∈ insert (0 : GaussianInt) (gaussBall N), unitSq z) :=
        MeasureTheory.measure_mono hsub
      have hbi : MeasureTheory.volume (⋃ z ∈ insert (0 : GaussianInt) (gaussBall N), unitSq z) =
          ((insert (0 : GaussianInt) (gaussBall N)).card : ENNReal) := by
        rw [MeasureTheory.measure_biUnion_finset
          (fun z₁ _ z₂ _ hne => unitSq_pairwiseDisjoint (Set.mem_univ z₁) (Set.mem_univ z₂) hne)
          (fun z _ => unitSq_measurable z)]
        simp [volume_unitSq]
      rw [hbi, Complex.volume_closedBall] at hvol
      have hr : 0 ≤ Real.sqrt N - 2 := by linarith
      have hvol_real : (Real.sqrt N - 2) ^ 2 * π ≤
          ((insert (0 : GaussianInt) (gaussBall N)).card : ℝ) := by
        have h1 : ENNReal.ofReal ((Real.sqrt N - 2) ^ 2 * π) ≤
            ENNReal.ofReal ((insert (0 : GaussianInt) (gaussBall N)).card : ℝ) := by
          rw [ENNReal.ofReal_natCast, ENNReal.ofReal_mul (sq_nonneg _), ENNReal.ofReal_pow hr,
            ← NNReal.coe_real_pi, ENNReal.ofReal_coe_nnreal]
          exact hvol
        exact (ENNReal.ofReal_le_ofReal_iff (Nat.cast_nonneg _)).mp h1
      have hcard_ins : ((insert (0 : GaussianInt) (gaussBall N)).card : ℝ) ≤
          ((gaussBall N).card : ℝ) + 1 := by
        exact_mod_cast Finset.card_insert_le 0 (gaussBall N)
      have hsq : Real.sqrt N ^ 2 = (N : ℝ) := Real.sq_sqrt hNpos.le
      have hpi : π < 4 := Real.pi_lt_four
      nlinarith [Real.pi_pos]
  rw [abs_le]
  constructor <;> linarith

lemma gaussBall_card_le (N : ℕ) : ((gaussBall N).card : ℝ) ≤ 36 * (N : ℝ) := by
  by_cases hN : N = 0
  · subst hN; simp [gaussBall_zero]
  · have hN1 : 1 ≤ N := Nat.pos_of_ne_zero hN
    have herr := (abs_le.mp (gaussBall_card_error hN1)).2
    have hsqrt : Real.sqrt N ≤ (N : ℝ) := by
      have hNpos : (1 : ℝ) ≤ (N : ℝ) := by exact_mod_cast hN1
      nlinarith [Real.sq_sqrt (by linarith : (0 : ℝ) ≤ (N : ℝ)), Real.sqrt_nonneg (N : ℝ)]
    have hpi : π < 4 := Real.pi_lt_four
    nlinarith [Real.pi_pos]

/-! ### Section 5: Gaussian Valuations, Mertens' Theorem, and Chebyshev for `p ≡ 1 (mod 4)` -/

section Valuations
open scoped Classical

/-- The Gaussian integer `1 + i` of norm `2`. -/
def pi2 : GaussianInt := ⟨1, 1⟩

lemma normNat_pi2 : normNat pi2 = 2 := by
  unfold normNat pi2
  decide

lemma prime_pi2 : Prime pi2 :=
  prime_of_normNat_prime (by rw [normNat_pi2]; exact Nat.prime_two)

lemma pi2_mul_star : pi2 * star pi2 = (2 : GaussianInt) := by
  rw [mul_star_eq_normNat, normNat_pi2]
  norm_num

lemma pi2_dvd_star_iff (z : GaussianInt) : pi2 ∣ star z ↔ pi2 ∣ z := by
  have hunit : star pi2 = ⟨0, -1⟩ * pi2 := by decide
  constructor
  · rintro ⟨w, hw⟩
    refine ⟨⟨0, -1⟩ * star w, ?_⟩
    have h1 := congr_arg star hw
    simp only [star_star, star_mul'] at h1
    rw [h1, hunit]
    ring
  · rintro ⟨w, hw⟩
    refine ⟨⟨0, -1⟩ * star w, ?_⟩
    have h1 := congr_arg star hw
    simp only [star_mul'] at h1
    rw [h1, hunit]
    ring

/-- The valuation of `z : GaussianInt` at a Gaussian prime `g`, defined combinatorially as the
number of powers `k ∈ [1, normNat z]` with `g ^ k ∣ z`. -/
noncomputable def valG (g z : GaussianInt) : ℕ :=
  ((Finset.Icc 1 (normNat z)).filter (fun k => g ^ k ∣ z)).card

lemma dvd_pow_le_normNat {g z : GaussianInt} {k : ℕ}
    (hg : 2 ≤ normNat g) (hz : z ≠ 0) (hdvd : g ^ k ∣ z) : k ≤ normNat z := by
  rcases hdvd with ⟨w, hw⟩
  have hw0 : w ≠ 0 := by
    rintro rfl; simp at hw; exact hz hw
  have hw1 : 1 ≤ normNat w := normNat_pos.mpr hw0
  have hpow : 2 ^ k ≤ normNat z := by
    calc
      2 ^ k ≤ normNat g ^ k := Nat.pow_le_pow_left hg k
      _ = normNat (g ^ k) := (normNat_pow g k).symm
      _ ≤ normNat (g ^ k) * normNat w := Nat.le_mul_of_pos_right _ hw1
      _ = normNat z := by rw [← normNat_mul, ← hw]
  exact le_trans (Nat.lt_two_pow_self.le) hpow

lemma valG_eq_card_Icc {g z : GaussianInt} {M : ℕ}
    (hg : 2 ≤ normNat g) (hz : z ≠ 0) (hM : normNat z ≤ M) :
    valG g z = ((Finset.Icc 1 M).filter (fun k => g ^ k ∣ z)).card := by
  unfold valG
  congr 1
  ext k
  simp only [Finset.mem_filter, Finset.mem_Icc]
  constructor
  · rintro ⟨⟨h1, h2⟩, hd⟩
    exact ⟨⟨h1, le_trans h2 hM⟩, hd⟩
  · rintro ⟨⟨h1, _⟩, hd⟩
    exact ⟨⟨h1, dvd_pow_le_normNat hg hz hd⟩, hd⟩

lemma valG_of_not_dvd {g z : GaussianInt} (h : ¬ g ∣ z) : valG g z = 0 := by
  unfold valG
  rw [Finset.card_eq_zero, Finset.filter_eq_empty_iff]
  intro k hk hdvd
  rw [Finset.mem_Icc] at hk
  exact h (dvd_trans (dvd_pow_self g (by omega)) hdvd)

lemma valG_mul_self {g w : GaussianInt} (hg : 2 ≤ normNat g) (hw : w ≠ 0) :
    valG g (g * w) = valG g w + 1 := by
  have hg0 : g ≠ 0 := normNat_pos.mp (by omega)
  have hgw0 : g * w ≠ 0 := mul_ne_zero hg0 hw
  have hnorm_le : normNat w ≤ normNat (g * w) := by
    rw [normNat_mul]
    exact Nat.le_mul_of_pos_left _ (by omega)
  let A := (Finset.Icc 1 (normNat w)).filter (fun j => g ^ j ∣ w)
  let B := (Finset.Icc 1 (normNat (g * w))).filter (fun k => g ^ k ∣ g * w)
  have hB : B = insert 1 (A.image (· + 1)) := by
    ext k
    simp only [B, A, Finset.mem_filter, Finset.mem_Icc, Finset.mem_insert, Finset.mem_image]
    constructor
    · rintro ⟨⟨hk1, _⟩, hd⟩
      by_cases hkeq : k = 1
      · left; exact hkeq
      · right
        refine ⟨k - 1, ⟨⟨by omega, ?_⟩, ?_⟩, by omega⟩
        · have hd' : g ^ (k - 1) ∣ w := by
            have hk_eq : k = (k - 1) + 1 := by omega
            rw [hk_eq, pow_succ'] at hd
            exact (mul_dvd_mul_iff_left hg0).mp hd
          exact dvd_pow_le_normNat hg hw hd'
        · have hk_eq : k = (k - 1) + 1 := by omega
          rw [hk_eq, pow_succ'] at hd
          exact (mul_dvd_mul_iff_left hg0).mp hd
    · rintro (rfl | ⟨j, ⟨⟨hj1, _⟩, hjd⟩, rfl⟩)
      · exact ⟨⟨le_rfl, normNat_pos.mpr hgw0⟩, by simp⟩
      · have hd' : g ^ (j + 1) ∣ g * w := by
          rw [pow_succ']
          exact mul_dvd_mul_left g hjd
        exact ⟨⟨by omega, dvd_pow_le_normNat hg hgw0 hd'⟩, hd'⟩
  have h1not : 1 ∉ A.image (· + 1) := by
    simp only [Finset.mem_image, A, Finset.mem_filter, Finset.mem_Icc]
    rintro ⟨j, ⟨⟨hj1, _⟩, _⟩, hj2⟩
    omega
  change B.card = A.card + 1
  rw [hB, Finset.card_insert_of_notMem h1not, Finset.card_image_of_injective _ Nat.succ_injective]

lemma prime_pow_dvd_mul_of_not_dvd {g c w : GaussianInt} (hgp : Prime g)
    (hnc : ¬ g ∣ c) (k : ℕ) : g ^ k ∣ c * w ↔ g ^ k ∣ w := by
  constructor
  · induction k generalizing w with
    | zero => intro _; exact one_dvd w
    | succ k ih =>
      intro hdvd
      have hg_dvd : g ∣ c * w := dvd_trans (dvd_pow_self g (Nat.succ_ne_zero k)) hdvd
      have hg_w : g ∣ w := (hgp.dvd_or_dvd hg_dvd).resolve_left hnc
      rcases hg_w with ⟨w', rfl⟩
      rw [pow_succ'] at hdvd
      have hdvd' : g ^ k ∣ c * w' := by
        have hmul : g * g ^ k ∣ g * (c * w') := by
          simpa [mul_left_comm] using hdvd
        exact (mul_dvd_mul_iff_left hgp.ne_zero).mp hmul
      rw [pow_succ']
      exact mul_dvd_mul_left g (ih hdvd')
  · intro hdvd
    exact dvd_mul_of_dvd_right hdvd c

lemma valG_mul_of_not_dvd {g c w : GaussianInt} (hgp : Prime g) (hg : 2 ≤ normNat g)
    (hnc : ¬ g ∣ c) (hc : c ≠ 0) (hw : w ≠ 0) : valG g (c * w) = valG g w := by
  have hnorm_le : normNat w ≤ normNat (c * w) := by
    rw [normNat_mul]
    exact Nat.le_mul_of_pos_left _ (normNat_pos.mpr hc)
  rw [valG_eq_card_Icc hg hw hnorm_le]
  unfold valG
  congr 1
  ext k
  simp only [Finset.mem_filter, Finset.mem_Icc]
  exact and_congr_right fun _ => prime_pow_dvd_mul_of_not_dvd hgp hnc k

lemma padicValNat_two_normNat (z : GaussianInt) (hz : z ≠ 0) :
    multiplicity 2 (normNat z) = valG pi2 z := by
  have : Fact (Nat.Prime 2) := ⟨Nat.prime_two⟩
  induction hN : normNat z using Nat.strong_induction_on generalizing z with
  | _ n ih =>
    subst hN
    by_cases hdvd : pi2 ∣ z
    · rcases hdvd with ⟨w, rfl⟩
      have hw0 : w ≠ 0 := by rintro rfl; simp at hz
      have hnw : normNat w < normNat (pi2 * w) := by
        rw [normNat_mul, normNat_pi2]
        have := normNat_pos.mpr hw0
        omega
      rw [normNat_mul, normNat_pi2, Nat.multiplicity_mul (by norm_num) (normNat_pos.mpr hw0).ne',
        Nat.multiplicity_self (by norm_num), valG_mul_self (by rw [normNat_pi2]) hw0,
        ih (normNat w) hnw w hw0 rfl, add_comm]
    · rw [valG_of_not_dvd hdvd]
      apply multiplicity_eq_zero_of_not_dvd
      intro h2
      have h2G : ((2 : ℕ) : GaussianInt) ∣ (normNat z : GaussianInt) := Nat.cast_dvd_cast h2
      norm_num at h2G
      rw [← mul_star_eq_normNat, ← pi2_mul_star] at h2G
      have hpi2_dvd : pi2 ∣ z * star z := dvd_trans (dvd_mul_right pi2 (star pi2)) h2G
      rcases prime_pi2.dvd_or_dvd hpi2_dvd with h1 | h2'
      · exact hdvd h1
      · exact hdvd ((pi2_dvd_star_iff z).mp h2')

lemma padicValNat_mod_three_normNat {q : ℕ} (hq : q.Prime) (hq3 : q % 4 = 3)
    (z : GaussianInt) (hz : z ≠ 0) :
    multiplicity q (normNat z) = 2 * valG (q : GaussianInt) z := by
  have : Fact q.Prime := ⟨hq⟩
  have hqp : Prime (q : GaussianInt) := prime_natCast_of_mod_four_eq_three hq hq3
  have hqnorm : 2 ≤ normNat (q : GaussianInt) := by
    rw [normNat_natCast]; nlinarith [hq.two_le]
  induction hN : normNat z using Nat.strong_induction_on generalizing z with
  | _ n ih =>
    subst hN
    by_cases hdvd : (q : GaussianInt) ∣ z
    · rcases hdvd with ⟨w, rfl⟩
      have hw0 : w ≠ 0 := by rintro rfl; simp at hz
      have hnw : normNat w < normNat ((q : GaussianInt) * w) := by
        rw [normNat_mul, normNat_natCast]
        have := normNat_pos.mpr hw0
        have hq4 : 4 ≤ q ^ 2 := by nlinarith [hq.two_le]
        nlinarith
      rw [normNat_mul, normNat_natCast,
        Nat.multiplicity_mul (pow_ne_zero 2 hq.ne_zero) (normNat_pos.mpr hw0).ne',
        Nat.multiplicity_prime_pow, valG_mul_self hqnorm hw0, ih (normNat w) hnw w hw0 rfl]
      ring
    · rw [valG_of_not_dvd hdvd, mul_zero]
      apply multiplicity_eq_zero_of_not_dvd
      intro hqd
      have hqG : (q : GaussianInt) ∣ (normNat z : GaussianInt) := Nat.cast_dvd_cast hqd
      rw [← mul_star_eq_normNat] at hqG
      rcases hqp.dvd_or_dvd hqG with h1 | h2
      · exact hdvd h1
      · rcases h2 with ⟨w, hw⟩
        apply hdvd
        refine ⟨star w, ?_⟩
        have h1 := congr_arg star hw
        simp only [star_star, star_mul', star_natCast] at h1
        rw [h1, mul_comm]

lemma padicValNat_mod_one_normNat {p : ℕ} (hp : p.Prime) (hp1 : p % 4 = 1)
    (z : GaussianInt) (hz : z ≠ 0) :
    multiplicity p (normNat z) = valG (splitPrime p) z + valG (star (splitPrime p)) z := by
  have : Fact p.Prime := ⟨hp⟩
  let g := splitPrime p
  have hgn : normNat g = p := normNat_splitPrime hp hp1
  have hgp : Prime g := prime_splitPrime hp hp1
  have hgsp : Prime (star g) := prime_star_splitPrime hp hp1
  have hg2 : 2 ≤ normNat g := by rw [hgn]; exact hp.two_le
  have hgs2 : 2 ≤ normNat (star g) := by rw [normNat_star, hgn]; exact hp.two_le
  have hndvd1 : ¬ g ∣ star g := splitPrime_not_dvd_star hp hp1
  have hndvd2 : ¬ star g ∣ g := by
    rintro ⟨w, hw⟩
    apply hndvd1
    refine ⟨star w, ?_⟩
    have h1 := congr_arg star hw
    simp only [star_star, star_mul'] at h1
    rw [h1, mul_comm]
  induction hN : normNat z using Nat.strong_induction_on generalizing z with
  | _ n ih =>
    subst hN
    by_cases h1 : g ∣ z
    · rcases h1 with ⟨w, rfl⟩
      have hw0 : w ≠ 0 := by rintro rfl; simp at hz
      have hnw : normNat w < normNat (g * w) := by
        rw [normNat_mul, hgn]
        have := normNat_pos.mpr hw0
        nlinarith [hp.two_le]
      rw [normNat_mul, hgn, Nat.multiplicity_mul hp.ne_zero (normNat_pos.mpr hw0).ne',
        Nat.multiplicity_self hp.one_lt, valG_mul_self hg2 hw0,
        valG_mul_of_not_dvd hgsp hgs2 hndvd2 hgp.ne_zero hw0, ih (normNat w) hnw w hw0 rfl]
      ring
    · by_cases h2 : star g ∣ z
      · rcases h2 with ⟨w, rfl⟩
        have hw0 : w ≠ 0 := by rintro rfl; simp at hz
        have hnw : normNat w < normNat (star g * w) := by
          rw [normNat_mul, normNat_star, hgn]
          have := normNat_pos.mpr hw0
          nlinarith [hp.two_le]
        rw [normNat_mul, normNat_star, hgn,
          Nat.multiplicity_mul hp.ne_zero (normNat_pos.mpr hw0).ne',
          Nat.multiplicity_self hp.one_lt, valG_mul_self hgs2 hw0,
          valG_mul_of_not_dvd hgp hg2 hndvd1 hgsp.ne_zero hw0, ih (normNat w) hnw w hw0 rfl]
        ring
      · rw [valG_of_not_dvd h1, valG_of_not_dvd h2, add_zero]
        apply multiplicity_eq_zero_of_not_dvd
        intro hpd
        have hpG : (p : GaussianInt) ∣ (normNat z : GaussianInt) := Nat.cast_dvd_cast hpd
        rw [← mul_star_eq_normNat, ← splitPrime_mul_star hp hp1] at hpG
        have hg_dvd : g ∣ z * star z := dvd_trans (dvd_mul_right g (star g)) hpG
        rcases hgp.dvd_or_dvd hg_dvd with ha | hb
        · exact h1 ha
        · rcases hb with ⟨w, hw⟩
          apply h2
          refine ⟨star w, ?_⟩
          have h1' := congr_arg star hw
          simp only [star_star, star_mul'] at h1'
          rw [h1', mul_comm]

/-- Summing `valG g z` over `z ∈ gaussBall N` equals `∑_{k=1}^N |gaussBall (N / normNat g ^ k)|`. -/
lemma sum_valG_gaussBall {g : GaussianInt} (hg : 2 ≤ normNat g) (N : ℕ) :
    ∑ z ∈ gaussBall N, valG g z =
      ∑ k ∈ Finset.Icc 1 N, (gaussBall (N / normNat g ^ k)).card := by
  have h1 : ∑ z ∈ gaussBall N, valG g z =
      ∑ z ∈ gaussBall N, ∑ k ∈ Finset.Icc 1 N, if g ^ k ∣ z then 1 else 0 := by
    apply Finset.sum_congr rfl
    intro z hz
    rcases mem_gaussBall.mp hz with ⟨hzpos, hzN⟩
    rw [valG_eq_card_Icc hg (normNat_pos.mp hzpos) hzN, Finset.card_filter]
  rw [h1, Finset.sum_comm]
  apply Finset.sum_congr rfl
  intro k _
  rw [← Finset.card_filter]
  have hgk_pos : 0 < normNat g ^ k := pow_pos (by omega) k
  have hgk0 : g ^ k ≠ 0 := pow_ne_zero k (normNat_pos.mp (by omega))
  symm
  refine Finset.card_bij (fun w _ => g ^ k * w) ?_ ?_ ?_
  · intro w hw
    rcases mem_gaussBall.mp hw with ⟨hwpos, hwle⟩
    rw [Finset.mem_filter, mem_gaussBall]
    refine ⟨⟨?_, ?_⟩, dvd_mul_right _ _⟩
    · rw [normNat_mul, normNat_pow]
      exact Nat.mul_pos hgk_pos hwpos
    · rw [normNat_mul, normNat_pow]
      exact le_trans (Nat.mul_le_mul_left _ hwle) (Nat.mul_div_le N (normNat g ^ k))
  · intro w₁ _ w₂ _ heq
    exact mul_left_cancel₀ hgk0 heq
  · intro z hz
    rw [Finset.mem_filter, mem_gaussBall] at hz
    rcases hz.2 with ⟨w, rfl⟩
    refine ⟨w, ?_, rfl⟩
    rw [mem_gaussBall]
    have hnorm := hz.1
    rw [normNat_mul, normNat_pow] at hnorm
    refine ⟨Nat.pos_of_mul_pos_left hnorm.1, ?_⟩
    exact (Nat.le_div_iff_mul_le hgk_pos).mpr (by rw [mul_comm]; exact hnorm.2)

/-- Primes `p ≤ N` with `p ≡ 1 (mod 4)`. -/
def primesMod1 (N : ℕ) : Finset ℕ :=
  (Finset.Icc 1 N).filter (fun p => p.Prime ∧ p % 4 = 1)

/-- Primes `q ≤ N` with `q ≡ 3 (mod 4)`. -/
def primesMod3 (N : ℕ) : Finset ℕ :=
  (Finset.Icc 1 N).filter (fun q => q.Prime ∧ q % 4 = 3)

lemma log_normNat_eq_sum_padicValNat {N : ℕ} {z : GaussianInt} (hz : z ∈ gaussBall N) :
    Real.log (normNat z : ℝ) =
      ∑ p ∈ (Finset.Icc 1 N).filter Nat.Prime,
        (multiplicity p (normNat z) : ℝ) * Real.log (p : ℝ) := by
  rcases mem_gaussBall.mp hz with ⟨hzpos, hzN⟩
  have hne : normNat z ≠ 0 := hzpos.ne'
  have hprod : (normNat z : ℝ) =
      ∏ p ∈ (normNat z).primeFactors, ((p : ℝ) ^ multiplicity p (normNat z)) := by
    have hnat : ∏ p ∈ (normNat z).primeFactors, p ^ multiplicity p (normNat z) = normNat z := by
      have hfac := Nat.prod_factorization_pow_eq_self hne
      rw [Finsupp.prod, Nat.support_factorization] at hfac
      trans (∏ p ∈ (normNat z).primeFactors, p ^ (normNat z).factorization p)
      · apply Finset.prod_congr rfl
        intro p hp
        have hpp : p.Prime := (Nat.mem_primeFactors.mp hp).1
        have : Fact p.Prime := ⟨hpp⟩
        rw [Nat.factorization_def _ hpp]
      · exact hfac
    exact_mod_cast hnat.symm
  rw [hprod, Real.log_prod (fun p hp => by
    have hpp : p.Prime := (Nat.mem_primeFactors.mp hp).1
    exact pow_ne_zero _ (Nat.cast_ne_zero.mpr hpp.ne_zero))]
  have hsub : (normNat z).primeFactors ⊆ (Finset.Icc 1 N).filter Nat.Prime := by
    intro p hp
    rcases Nat.mem_primeFactors.mp hp with ⟨hpp, hdvd, _⟩
    rw [Finset.mem_filter, Finset.mem_Icc]
    exact ⟨⟨hpp.one_le, le_trans (Nat.le_of_dvd hzpos hdvd) hzN⟩, hpp⟩
  rw [← Finset.sum_subset hsub]
  · apply Finset.sum_congr rfl
    intro p _
    rw [Real.log_pow]
  · intro p hp hnot
    have hpp : p.Prime := (Finset.mem_filter.mp hp).2
    have hndvd : ¬ p ∣ normNat z := by
      intro hd
      exact hnot (Nat.mem_primeFactors.mpr ⟨hpp, hd, hne⟩)
    rw [multiplicity_eq_zero_of_not_dvd hndvd]
    simp

/-- Exact Gaussian log-norm identity for all `N ≥ 2`. -/
theorem sum_log_normNat_gaussBall {N : ℕ} (hN : 2 ≤ N) :
    ∑ z ∈ gaussBall N, Real.log (normNat z : ℝ) =
      Real.log 2 * (∑ k ∈ Finset.Icc 1 N, ((gaussBall (N / 2 ^ k)).card : ℝ)) +
      2 * (∑ q ∈ primesMod3 N, Real.log (q : ℝ) *
            ∑ k ∈ Finset.Icc 1 N, ((gaussBall (N / q ^ (2 * k))).card : ℝ)) +
      2 * (∑ p ∈ primesMod1 N, Real.log (p : ℝ) *
            ∑ k ∈ Finset.Icc 1 N, ((gaussBall (N / p ^ k)).card : ℝ)) := by
  have h1 : ∑ z ∈ gaussBall N, Real.log (normNat z : ℝ) =
      ∑ p ∈ (Finset.Icc 1 N).filter Nat.Prime,
        Real.log (p : ℝ) * ∑ z ∈ gaussBall N, (multiplicity p (normNat z) : ℝ) := by
    calc
      ∑ z ∈ gaussBall N, Real.log (normNat z : ℝ)
          = ∑ z ∈ gaussBall N, ∑ p ∈ (Finset.Icc 1 N).filter Nat.Prime,
              (multiplicity p (normNat z) : ℝ) * Real.log (p : ℝ) :=
            Finset.sum_congr rfl fun z hz => log_normNat_eq_sum_padicValNat hz
      _ = ∑ p ∈ (Finset.Icc 1 N).filter Nat.Prime,
            ∑ z ∈ gaussBall N, (multiplicity p (normNat z) : ℝ) * Real.log (p : ℝ) :=
            Finset.sum_comm
      _ = _ := by
            apply Finset.sum_congr rfl
            intro p _
            rw [Finset.mul_sum]
            apply Finset.sum_congr rfl
            intro z _
            ring
  rw [h1]
  -- Partition primes ≤ N into {2}, primesMod3 N, and primesMod1 N.
  have hpart : (Finset.Icc 1 N).filter Nat.Prime =
      ({2} ∪ primesMod3 N) ∪ primesMod1 N := by
    ext p
    simp only [Finset.mem_filter, Finset.mem_Icc, Finset.mem_union, Finset.mem_singleton,
      primesMod3, primesMod1]
    constructor
    · rintro ⟨⟨hp1, hpN⟩, hpp⟩
      by_cases hp2 : p = 2
      · left; left; exact hp2
      · rcases hpp.odd_of_ne_two hp2 with ⟨k, hk⟩
        have hmod : p % 4 = 1 ∨ p % 4 = 3 := by omega
        rcases hmod with h | h
        · right; exact ⟨⟨hp1, hpN⟩, hpp, h⟩
        · left; right; exact ⟨⟨hp1, hpN⟩, hpp, h⟩
    · rintro ((rfl | ⟨⟨h1, h2⟩, hpp, _⟩) | ⟨⟨h1, h2⟩, hpp, _⟩)
      · exact ⟨⟨by omega, hN⟩, Nat.prime_two⟩
      · exact ⟨⟨h1, h2⟩, hpp⟩
      · exact ⟨⟨h1, h2⟩, hpp⟩
  have hdisj1 : Disjoint ({2} : Finset ℕ) (primesMod3 N) := by
    rw [Finset.disjoint_singleton_left]
    simp [primesMod3]
  have hdisj2 : Disjoint ({2} ∪ primesMod3 N) (primesMod1 N) := by
    rw [Finset.disjoint_left]
    intro p hp1 hp2
    simp only [Finset.mem_union, Finset.mem_singleton, primesMod3, primesMod1,
      Finset.mem_filter] at hp1 hp2
    rcases hp1 with rfl | ⟨_, _, h3⟩
    · omega
    · omega
  rw [hpart, Finset.sum_union hdisj2, Finset.sum_union hdisj1, Finset.sum_singleton]
  have hterm2 : Real.log (2 : ℝ) * ∑ z ∈ gaussBall N, (multiplicity 2 (normNat z) : ℝ) =
      Real.log 2 * ∑ k ∈ Finset.Icc 1 N, ((gaussBall (N / 2 ^ k)).card : ℝ) := by
    congr 1
    have hnat : ∑ z ∈ gaussBall N, multiplicity 2 (normNat z) =
        ∑ k ∈ Finset.Icc 1 N, (gaussBall (N / 2 ^ k)).card := by
      calc
        ∑ z ∈ gaussBall N, multiplicity 2 (normNat z)
            = ∑ z ∈ gaussBall N, valG pi2 z :=
              Finset.sum_congr rfl fun z hz =>
                padicValNat_two_normNat z (normNat_pos.mp (mem_gaussBall.mp hz).1)
        _ = ∑ k ∈ Finset.Icc 1 N, (gaussBall (N / normNat pi2 ^ k)).card :=
              sum_valG_gaussBall (by rw [normNat_pi2]) N
        _ = _ := by simp [normNat_pi2]
    exact_mod_cast hnat
  have hterm3 : ∑ q ∈ primesMod3 N, Real.log (q : ℝ) *
        ∑ z ∈ gaussBall N, (multiplicity q (normNat z) : ℝ) =
      2 * ∑ q ∈ primesMod3 N, Real.log (q : ℝ) *
        ∑ k ∈ Finset.Icc 1 N, ((gaussBall (N / q ^ (2 * k))).card : ℝ) := by
    rw [Finset.mul_sum]
    apply Finset.sum_congr rfl
    intro q hq
    rcases (Finset.mem_filter.mp hq).2 with ⟨hqp, hq3⟩
    have hnat : ∑ z ∈ gaussBall N, multiplicity q (normNat z) =
        2 * ∑ k ∈ Finset.Icc 1 N, (gaussBall (N / q ^ (2 * k))).card := by
      calc
        ∑ z ∈ gaussBall N, multiplicity q (normNat z)
            = ∑ z ∈ gaussBall N, 2 * valG (q : GaussianInt) z :=
              Finset.sum_congr rfl fun z hz =>
                padicValNat_mod_three_normNat hqp hq3 z (normNat_pos.mp (mem_gaussBall.mp hz).1)
        _ = 2 * ∑ z ∈ gaussBall N, valG (q : GaussianInt) z := (Finset.mul_sum _ _ _).symm
        _ = 2 * ∑ k ∈ Finset.Icc 1 N, (gaussBall (N / normNat (q : GaussianInt) ^ k)).card := by
              rw [sum_valG_gaussBall (by rw [normNat_natCast]; nlinarith [hqp.two_le]) N]
        _ = _ := by
              congr 1; apply Finset.sum_congr rfl; intro k _
              rw [normNat_natCast, ← pow_mul]
    have hreal : ∑ z ∈ gaussBall N, (multiplicity q (normNat z) : ℝ) =
        2 * ∑ k ∈ Finset.Icc 1 N, ((gaussBall (N / q ^ (2 * k))).card : ℝ) := by
      exact_mod_cast hnat
    rw [hreal]; ring
  have hterm1 : ∑ p ∈ primesMod1 N, Real.log (p : ℝ) *
        ∑ z ∈ gaussBall N, (multiplicity p (normNat z) : ℝ) =
      2 * ∑ p ∈ primesMod1 N, Real.log (p : ℝ) *
        ∑ k ∈ Finset.Icc 1 N, ((gaussBall (N / p ^ k)).card : ℝ) := by
    rw [Finset.mul_sum]
    apply Finset.sum_congr rfl
    intro p hp
    rcases (Finset.mem_filter.mp hp).2 with ⟨hpp, hp1⟩
    have hnat : ∑ z ∈ gaussBall N, multiplicity p (normNat z) =
        2 * ∑ k ∈ Finset.Icc 1 N, (gaussBall (N / p ^ k)).card := by
      calc
        ∑ z ∈ gaussBall N, multiplicity p (normNat z)
            = ∑ z ∈ gaussBall N, (valG (splitPrime p) z + valG (star (splitPrime p)) z) :=
              Finset.sum_congr rfl fun z hz =>
                padicValNat_mod_one_normNat hpp hp1 z (normNat_pos.mp (mem_gaussBall.mp hz).1)
        _ = (∑ z ∈ gaussBall N, valG (splitPrime p) z) +
              (∑ z ∈ gaussBall N, valG (star (splitPrime p)) z) := Finset.sum_add_distrib
        _ = (∑ k ∈ Finset.Icc 1 N, (gaussBall (N / normNat (splitPrime p) ^ k)).card) +
              (∑ k ∈ Finset.Icc 1 N, (gaussBall (N / normNat (star (splitPrime p)) ^ k)).card) := by
              rw [sum_valG_gaussBall (by rw [normNat_splitPrime hpp hp1]; exact hpp.two_le) N,
                sum_valG_gaussBall (by rw [normNat_star, normNat_splitPrime hpp hp1]; exact hpp.two_le) N]
        _ = 2 * ∑ k ∈ Finset.Icc 1 N, (gaussBall (N / p ^ k)).card := by
              simp only [normNat_star, normNat_splitPrime hpp hp1, two_mul]
    have hreal : ∑ z ∈ gaussBall N, (multiplicity p (normNat z) : ℝ) =
        2 * ∑ k ∈ Finset.Icc 1 N, ((gaussBall (N / p ^ k)).card : ℝ) := by
      exact_mod_cast hnat
    rw [hreal]; ring
  rw [Nat.cast_ofNat, hterm2, hterm3, hterm1]

end Valuations

/-! ### Section 5B: Dyadic Error Bounds, Mertens' Theorem, and Chebyshev for `p ≡ 1 (mod 4)` -/

private lemma sum_succ_div_two_pow_eq (m : ℕ) :
    ∑ j ∈ Finset.range m, ((j : ℝ) + 1) / (2 : ℝ) ^ j =
      4 - (2 * (m : ℝ) + 4) / (2 : ℝ) ^ m := by
  induction m with
  | zero => simp
  | succ m ih =>
    rw [Finset.sum_range_succ, ih, pow_succ]
    push_cast
    have h2 : (2 : ℝ) ^ m ≠ 0 := pow_ne_zero m (by norm_num)
    field_simp [h2]
    ring

private lemma sum_succ_div_two_pow_le (m : ℕ) :
    ∑ j ∈ Finset.range m, ((j : ℝ) + 1) / (2 : ℝ) ^ j ≤ 4 := by
  rw [sum_succ_div_two_pow_eq]
  have hnonneg : (0 : ℝ) ≤ (2 * (m : ℝ) + 4) / (2 : ℝ) ^ m := by positivity
  linarith

private lemma sum_inv_two_pow_Icc_le (m : ℕ) :
    ∑ k ∈ Finset.Icc 1 m, (1 : ℝ) / (2 : ℝ) ^ k ≤ 1 := by
  have h : ∀ n : ℕ, ∑ k ∈ Finset.Icc 1 n, (1 : ℝ) / (2 : ℝ) ^ k = 1 - 1 / (2 : ℝ) ^ n := by
    intro n
    induction n with
    | zero => simp
    | succ n ih =>
      have hIcc : Finset.Icc 1 (n + 1) = insert (n + 1) (Finset.Icc 1 n) := by
        ext x; simp only [Finset.mem_Icc, Finset.mem_insert]; omega
      have hnot : n + 1 ∉ Finset.Icc 1 n := by simp
      rw [hIcc, Finset.sum_insert hnot, ih, pow_succ]
      have h2 : (2 : ℝ) ^ n ≠ 0 := pow_ne_zero n (by norm_num)
      field_simp [h2]
      ring
  rw [h]
  have : (0 : ℝ) ≤ 1 / (2 : ℝ) ^ m := by positivity
  linarith

private lemma sum_inv_two_pow_range_le (m : ℕ) :
    ∑ j ∈ Finset.range m, (1 : ℝ) / (2 : ℝ) ^ j ≤ 2 := by
  have h : ∀ n : ℕ, ∑ j ∈ Finset.range n, (1 : ℝ) / (2 : ℝ) ^ j = 2 - 2 / (2 : ℝ) ^ n := by
    intro n
    induction n with
    | zero => simp
    | succ n ih =>
      rw [Finset.sum_range_succ, ih, pow_succ]
      have h2 : (2 : ℝ) ^ n ≠ 0 := pow_ne_zero n (by norm_num)
      field_simp [h2]
      ring
  rw [h]
  have : (0 : ℝ) ≤ 2 / (2 : ℝ) ^ m := by positivity
  linarith

private lemma sum_inv_pow_ge_two_le {p : ℕ} (hp : 2 ≤ p) (m : ℕ) :
    ∑ k ∈ Finset.Icc 2 m, (1 : ℝ) / (p : ℝ) ^ k ≤ 2 / (p : ℝ) ^ 2 := by
  have hpR : (2 : ℝ) ≤ (p : ℝ) := by exact_mod_cast hp
  have hp_pos : (0 : ℝ) < (p : ℝ) := by linarith
  calc
    ∑ k ∈ Finset.Icc 2 m, (1 : ℝ) / (p : ℝ) ^ k
        ≤ ∑ k ∈ Finset.Icc 2 m, (1 / (p : ℝ) ^ 2) * (1 / (2 : ℝ) ^ (k - 2)) := by
          apply Finset.sum_le_sum
          intro k hk
          rw [Finset.mem_Icc] at hk
          have hk_eq : k = 2 + (k - 2) := by omega
          have hpow : (2 : ℝ) ^ (k - 2) ≤ (p : ℝ) ^ (k - 2) := by gcongr
          have hmul : (p : ℝ) ^ 2 * (2 : ℝ) ^ (k - 2) ≤ (p : ℝ) ^ k := by
            conv_rhs => rw [hk_eq, pow_add]
            gcongr
          rw [one_div_mul_one_div]
          exact one_div_le_one_div_of_le (by positivity) hmul
    _ = (1 / (p : ℝ) ^ 2) * ∑ k ∈ Finset.Icc 2 m, (1 : ℝ) / (2 : ℝ) ^ (k - 2) :=
          (Finset.mul_sum _ _ _).symm
    _ ≤ (1 / (p : ℝ) ^ 2) * ∑ j ∈ Finset.range m, (1 : ℝ) / (2 : ℝ) ^ j := by
          gcongr
          have hinj : Set.InjOn (fun k : ℕ => k - 2) (Finset.Icc 2 m : Set ℕ) := by
            intro a ha b hb hab
            rw [Finset.mem_coe, Finset.mem_Icc] at ha hb
            dsimp only at hab
            omega
          have hsub : (Finset.Icc 2 m).image (fun k => k - 2) ⊆ Finset.range m := by
            intro j hj
            rcases Finset.mem_image.mp hj with ⟨k, hk, rfl⟩
            rw [Finset.mem_Icc] at hk
            exact Finset.mem_range.mpr (by omega)
          rw [← Finset.sum_image (f := fun j => (1 : ℝ) / (2 : ℝ) ^ j) hinj]
          exact Finset.sum_le_sum_of_subset_of_nonneg hsub (fun _ _ _ => by positivity)
    _ ≤ (1 / (p : ℝ) ^ 2) * 2 := by
          gcongr; exact sum_inv_two_pow_range_le m
    _ = 2 / (p : ℝ) ^ 2 := by ring

private lemma sum_inv_pow_two_mul_le {q : ℕ} (hq : 2 ≤ q) (m : ℕ) :
    ∑ k ∈ Finset.Icc 1 m, (1 : ℝ) / (q : ℝ) ^ (2 * k) ≤ 2 / (q : ℝ) ^ 2 := by
  have hqR : (2 : ℝ) ≤ (q : ℝ) := by exact_mod_cast hq
  have hq_pos : (0 : ℝ) < (q : ℝ) := by linarith
  calc
    ∑ k ∈ Finset.Icc 1 m, (1 : ℝ) / (q : ℝ) ^ (2 * k)
        ≤ ∑ k ∈ Finset.Icc 1 m, (1 / (q : ℝ) ^ 2) * (1 / (2 : ℝ) ^ (k - 1)) := by
          apply Finset.sum_le_sum
          intro k hk
          rw [Finset.mem_Icc] at hk
          have hk_eq : 2 * k = 2 + 2 * (k - 1) := by omega
          have h2le : (2 : ℝ) ≤ (q : ℝ) ^ 2 := by nlinarith
          have hpow : (2 : ℝ) ^ (k - 1) ≤ ((q : ℝ) ^ 2) ^ (k - 1) := by gcongr
          rw [← pow_mul] at hpow
          have hmul : (q : ℝ) ^ 2 * (2 : ℝ) ^ (k - 1) ≤ (q : ℝ) ^ (2 * k) := by
            conv_rhs => rw [hk_eq, pow_add]
            gcongr
          rw [one_div_mul_one_div]
          exact one_div_le_one_div_of_le (by positivity) hmul
    _ = (1 / (q : ℝ) ^ 2) * ∑ k ∈ Finset.Icc 1 m, (1 : ℝ) / (2 : ℝ) ^ (k - 1) :=
          (Finset.mul_sum _ _ _).symm
    _ ≤ (1 / (q : ℝ) ^ 2) * ∑ j ∈ Finset.range m, (1 : ℝ) / (2 : ℝ) ^ j := by
          gcongr
          have hinj : Set.InjOn (fun k : ℕ => k - 1) (Finset.Icc 1 m : Set ℕ) := by
            intro a ha b hb hab
            rw [Finset.mem_coe, Finset.mem_Icc] at ha hb
            dsimp only at hab
            omega
          have hsub : (Finset.Icc 1 m).image (fun k => k - 1) ⊆ Finset.range m := by
            intro j hj
            rcases Finset.mem_image.mp hj with ⟨k, hk, rfl⟩
            rw [Finset.mem_Icc] at hk
            exact Finset.mem_range.mpr (by omega)
          rw [← Finset.sum_image (f := fun j => (1 : ℝ) / (2 : ℝ) ^ j) hinj]
          exact Finset.sum_le_sum_of_subset_of_nonneg hsub (fun _ _ _ => by positivity)
    _ ≤ (1 / (q : ℝ) ^ 2) * 2 := by
          gcongr; exact sum_inv_two_pow_range_le m
    _ = 2 / (q : ℝ) ^ 2 := by ring

private lemma log_two_le_one : Real.log 2 ≤ 1 := by
  have := Real.log_two_lt_d9
  linarith

private lemma log_le_two_mul_sqrt (x : ℝ) (hx : 0 < x) : Real.log x ≤ 2 * Real.sqrt x := by
  have h1 : Real.log (Real.sqrt x) ≤ Real.sqrt x :=
    le_trans (Real.log_le_sub_one_of_pos (Real.sqrt_pos.mpr hx)) (by linarith)
  rw [Real.log_sqrt hx.le] at h1
  linarith

private lemma sum_log_div_sq_le (N : ℕ) :
    ∑ n ∈ Finset.Icc 2 N, Real.log (n : ℝ) / (n : ℝ) ^ 2 ≤ 4 := by
  have hfiber : ∑ n ∈ Finset.Icc 2 N, Real.log (n : ℝ) / (n : ℝ) ^ 2 =
      ∑ j ∈ Finset.range (N + 1),
        ∑ n ∈ (Finset.Icc 2 N).filter (fun n => Nat.log 2 n = j),
          Real.log (n : ℝ) / (n : ℝ) ^ 2 := by
    rw [← Finset.sum_fiberwise_of_maps_to (g := fun n => Nat.log 2 n)]
    intro n hn
    rw [Finset.mem_Icc] at hn
    exact Finset.mem_range.mpr (lt_of_le_of_lt (Nat.log_le_self 2 n) (by omega))
  rw [hfiber]
  calc
    ∑ j ∈ Finset.range (N + 1),
        ∑ n ∈ (Finset.Icc 2 N).filter (fun n => Nat.log 2 n = j),
          Real.log (n : ℝ) / (n : ℝ) ^ 2
        ≤ ∑ j ∈ Finset.range (N + 1), ((j : ℝ) + 1) / (2 : ℝ) ^ j := by
          apply Finset.sum_le_sum
          intro j _
          have hsub : (Finset.Icc 2 N).filter (fun n => Nat.log 2 n = j) ⊆
              Finset.Ico (2 ^ j) (2 ^ (j + 1)) := by
            intro n hn
            rw [Finset.mem_filter, Finset.mem_Icc] at hn
            rw [Finset.mem_Ico]
            refine ⟨?_, ?_⟩
            · rw [← hn.2]; exact Nat.pow_log_le_self 2 (by omega)
            · rw [← hn.2]; exact Nat.lt_pow_succ_log_self (by norm_num) n
          have hcard : ((Finset.Icc 2 N).filter (fun n => Nat.log 2 n = j)).card ≤ 2 ^ j := by
            calc
              ((Finset.Icc 2 N).filter (fun n => Nat.log 2 n = j)).card
                  ≤ (Finset.Ico (2 ^ j) (2 ^ (j + 1))).card := Finset.card_le_card hsub
              _ = 2 ^ (j + 1) - 2 ^ j := Nat.card_Ico _ _
              _ = 2 ^ j := by rw [pow_succ]; omega
          have hterm : ∀ n ∈ (Finset.Icc 2 N).filter (fun n => Nat.log 2 n = j),
              Real.log (n : ℝ) / (n : ℝ) ^ 2 ≤ ((j : ℝ) + 1) / ((2 : ℝ) ^ j) ^ 2 := by
            intro n hn
            have hnIco := Finset.mem_Ico.mp (hsub hn)
            have hn_lo : (2 : ℝ) ^ j ≤ (n : ℝ) := by exact_mod_cast hnIco.1
            have hn_hi : (n : ℝ) ≤ (2 : ℝ) ^ (j + 1) := by exact_mod_cast hnIco.2.le
            have hlog : Real.log (n : ℝ) ≤ (j : ℝ) + 1 := by
              have hn_pos : (0 : ℝ) < (n : ℝ) := lt_of_lt_of_le (by positivity) hn_lo
              calc
                Real.log (n : ℝ) ≤ Real.log ((2 : ℝ) ^ (j + 1)) :=
                  Real.log_le_log hn_pos hn_hi
                _ = ((j : ℝ) + 1) * Real.log 2 := by rw [Real.log_pow]; push_cast; ring
                _ ≤ ((j : ℝ) + 1) * 1 := by gcongr; exact log_two_le_one
                _ = (j : ℝ) + 1 := mul_one _
            have hsq : ((2 : ℝ) ^ j) ^ 2 ≤ (n : ℝ) ^ 2 := by gcongr
            exact div_le_div₀ (by positivity) hlog (by positivity) hsq
          calc
            ∑ n ∈ (Finset.Icc 2 N).filter (fun n => Nat.log 2 n = j),
                Real.log (n : ℝ) / (n : ℝ) ^ 2
                ≤ ∑ _n ∈ (Finset.Icc 2 N).filter (fun n => Nat.log 2 n = j),
                    ((j : ℝ) + 1) / ((2 : ℝ) ^ j) ^ 2 := Finset.sum_le_sum hterm
            _ = (((Finset.Icc 2 N).filter (fun n => Nat.log 2 n = j)).card : ℝ) *
                  (((j : ℝ) + 1) / ((2 : ℝ) ^ j) ^ 2) := by rw [Finset.sum_const, nsmul_eq_mul]
            _ ≤ ((2 : ℝ) ^ j) * (((j : ℝ) + 1) / ((2 : ℝ) ^ j) ^ 2) := by
                  gcongr; exact_mod_cast hcard
            _ = ((j : ℝ) + 1) / (2 : ℝ) ^ j := by
                  have h2 : (2 : ℝ) ^ j ≠ 0 := pow_ne_zero j (by norm_num)
                  field_simp [h2]
    _ ≤ 4 := sum_succ_div_two_pow_le (N + 1)

private lemma sum_inv_sqrt_two_pow_le (m : ℕ) :
    ∑ j ∈ Finset.range m, (1 / Real.sqrt 2) ^ j ≤ 4 := by
  have hr_pos : (0 : ℝ) < 1 / Real.sqrt 2 := by positivity
  have hr_lt : 1 / Real.sqrt 2 < 1 := by
    rw [div_lt_one (Real.sqrt_pos.mpr (by norm_num))]
    have : (1 : ℝ) < Real.sqrt 2 := by
      rw [Real.lt_sqrt (by norm_num)]; norm_num
    exact this
  have hgeom : ∑ j ∈ Finset.range m, (1 / Real.sqrt 2) ^ j =
      (1 - (1 / Real.sqrt 2) ^ m) / (1 - 1 / Real.sqrt 2) := by
    rw [geom_sum_eq hr_lt.ne]
    rw [← neg_div_neg_eq]; ring
  rw [hgeom]
  have hden : (1 : ℝ) / 4 ≤ 1 - 1 / Real.sqrt 2 := by
    have h43 : (4 : ℝ) / 3 ≤ Real.sqrt 2 := by
      rw [Real.le_sqrt (by norm_num) (by norm_num)]; norm_num
    have hinv : 1 / Real.sqrt 2 ≤ 3 / 4 := by
      rw [div_le_iff₀ (Real.sqrt_pos.mpr (by norm_num))]; linarith
    linarith
  have hnum : 1 - (1 / Real.sqrt 2) ^ m ≤ 1 := by
    have : (0 : ℝ) ≤ (1 / Real.sqrt 2) ^ m := by positivity
    linarith
  calc
    (1 - (1 / Real.sqrt 2) ^ m) / (1 - 1 / Real.sqrt 2)
        ≤ 1 / (1 / 4) := div_le_div₀ (by norm_num) hnum (by norm_num) hden
    _ = 4 := by norm_num

private lemma sum_log_div_sqrt_le (N : ℕ) :
    ∑ p ∈ (Finset.Icc 1 N).filter Nat.Prime, Real.log (p : ℝ) / Real.sqrt (p : ℝ) ≤
      16 * Real.sqrt N := by
  by_cases hN0 : N = 0
  · subst hN0; simp
  have hN1 : 1 ≤ N := Nat.pos_of_ne_zero hN0
  have hNpos : (0 : ℝ) < (N : ℝ) := by exact_mod_cast hN1
  have hfiber : ∑ p ∈ (Finset.Icc 1 N).filter Nat.Prime, Real.log (p : ℝ) / Real.sqrt (p : ℝ) =
      ∑ j ∈ Finset.range (N + 1),
        ∑ p ∈ ((Finset.Icc 1 N).filter Nat.Prime).filter (fun p => Nat.log 2 (N / p) = j),
          Real.log (p : ℝ) / Real.sqrt (p : ℝ) := by
    rw [← Finset.sum_fiberwise_of_maps_to (g := fun p => Nat.log 2 (N / p))]
    intro p hp
    have hdiv : N / p ≤ N := Nat.div_le_self N p
    exact Finset.mem_range.mpr (lt_of_le_of_lt (Nat.log_le_self 2 (N / p)) (by omega))
  rw [hfiber]
  calc
    ∑ j ∈ Finset.range (N + 1),
        ∑ p ∈ ((Finset.Icc 1 N).filter Nat.Prime).filter (fun p => Nat.log 2 (N / p) = j),
          Real.log (p : ℝ) / Real.sqrt (p : ℝ)
        ≤ ∑ j ∈ Finset.range (N + 1), (4 * Real.sqrt N) * (1 / Real.sqrt 2) ^ j := by
          apply Finset.sum_le_sum
          intro j _
          let S := ((Finset.Icc 1 N).filter Nat.Prime).filter (fun p => Nat.log 2 (N / p) = j)
          have hS_le : ∀ p ∈ S, p ≤ N / 2 ^ j := by
            intro p hp
            have h1 := Finset.mem_filter.mp hp
            have h2 := Finset.mem_filter.mp h1.1
            have hIcc := Finset.mem_Icc.mp h2.1
            have hqpos : 1 ≤ N / p := Nat.div_pos hIcc.2 hIcc.1
            have hpow : 2 ^ j ≤ N / p := by
              rw [← h1.2]; exact Nat.pow_log_le_self 2 (by omega)
            exact (Nat.le_div_iff_mul_le (pow_pos (by norm_num) j)).mpr
              (le_trans (Nat.mul_le_mul_left p hpow) (Nat.mul_div_le N p))
          have hS_gt : ∀ p ∈ S, (N : ℝ) ≤ (2 : ℝ) ^ (j + 1) * (p : ℝ) := by
            intro p hp
            have h1 := Finset.mem_filter.mp hp
            have h2 := Finset.mem_filter.mp h1.1
            have hIcc := Finset.mem_Icc.mp h2.1
            have hlt : N / p < 2 ^ (j + 1) := by
              rw [← h1.2]; exact Nat.lt_pow_succ_log_self (by norm_num) (N / p)
            have hnat : N < 2 ^ (j + 1) * p := (Nat.div_lt_iff_lt_mul hIcc.1).mp hlt
            exact_mod_cast hnat.le
          have hsqrt_bound : ∀ p ∈ S,
              1 / Real.sqrt (p : ℝ) ≤ (Real.sqrt 2 * (Real.sqrt 2) ^ j) / Real.sqrt N := by
            intro p hp
            have hp_pos : (0 : ℝ) < (p : ℝ) := by
              have := (Finset.mem_Icc.mp (Finset.mem_filter.mp (Finset.mem_filter.mp hp).1).1).1
              exact_mod_cast this
            have hle := Real.sqrt_le_sqrt (hS_gt p hp)
            have hsq2pow : Real.sqrt ((2 : ℝ) ^ (j + 1)) = Real.sqrt 2 * (Real.sqrt 2) ^ j := by
              have h2j : (2 : ℝ) ^ (j + 1) = (Real.sqrt 2 * (Real.sqrt 2) ^ j) ^ 2 := by
                rw [mul_pow, Real.sq_sqrt (by norm_num), ← pow_mul, mul_comm j 2, pow_mul,
                  Real.sq_sqrt (by norm_num), pow_succ']
              rw [h2j, Real.sqrt_sq (by positivity)]
            rw [Real.sqrt_mul (by positivity), hsq2pow] at hle
            rw [div_le_div_iff₀ (Real.sqrt_pos.mpr hp_pos) (Real.sqrt_pos.mpr hNpos)]
            linarith
          have hsum_log : ∑ p ∈ S, Real.log (p : ℝ) ≤ 2 * ((N : ℝ) / (2 : ℝ) ^ j) := by
            have hsub : S ⊆ Nat.primesBelow (N / 2 ^ j + 1) := by
              intro p hp
              have hpp : p.Prime := (Finset.mem_filter.mp (Finset.mem_filter.mp hp).1).2
              exact Nat.mem_primesBelow.mpr ⟨Nat.lt_succ_of_le (hS_le p hp), hpp⟩
            have htheta : ∑ p ∈ Nat.primesBelow (N / 2 ^ j + 1), Real.log (p : ℝ) =
                Chebyshev.theta (N / 2 ^ j : ℕ) := by
              rw [Chebyshev.theta_eq_sum_primesLE_log]
              rfl
            calc
              ∑ p ∈ S, Real.log (p : ℝ)
                  ≤ ∑ p ∈ Nat.primesBelow (N / 2 ^ j + 1), Real.log (p : ℝ) :=
                    Finset.sum_le_sum_of_subset_of_nonneg hsub (fun p hp _ =>
                      Real.log_nonneg (by exact_mod_cast (Nat.mem_primesBelow.mp hp).2.one_le))
              _ = Chebyshev.theta (N / 2 ^ j : ℕ) := htheta
              _ ≤ Real.log 4 * ((N / 2 ^ j : ℕ) : ℝ) :=
                    Chebyshev.theta_le_log4_mul_x (Nat.cast_nonneg _)
              _ ≤ 2 * ((N : ℝ) / (2 : ℝ) ^ j) := by
                    have hlog4 : Real.log 4 ≤ 2 := by
                      have h4 : (4 : ℝ) = 2 ^ 2 := by norm_num
                      rw [h4, Real.log_pow]; norm_num; linarith [log_two_le_one]
                    have hdiv : ((N / 2 ^ j : ℕ) : ℝ) ≤ (N : ℝ) / (2 : ℝ) ^ j := by
                      rw [le_div_iff₀ (by positivity)]
                      exact_mod_cast Nat.div_mul_le_self N (2 ^ j)
                    have hlog4_pos : 0 ≤ Real.log 4 := Real.log_nonneg (by norm_num)
                    nlinarith
          calc
            ∑ p ∈ S, Real.log (p : ℝ) / Real.sqrt (p : ℝ)
                ≤ ∑ p ∈ S, Real.log (p : ℝ) *
                    ((Real.sqrt 2 * (Real.sqrt 2) ^ j) / Real.sqrt N) := by
                  apply Finset.sum_le_sum
                  intro p hp
                  have hpp : p.Prime := (Finset.mem_filter.mp (Finset.mem_filter.mp hp).1).2
                  have hlog0 : 0 ≤ Real.log (p : ℝ) := Real.log_nonneg (by exact_mod_cast hpp.one_le)
                  rw [div_eq_mul_one_div]
                  exact mul_le_mul_of_nonneg_left (hsqrt_bound p hp) hlog0
            _ = (∑ p ∈ S, Real.log (p : ℝ)) *
                  ((Real.sqrt 2 * (Real.sqrt 2) ^ j) / Real.sqrt N) :=
                  (Finset.sum_mul _ _ _).symm
            _ ≤ (2 * ((N : ℝ) / (2 : ℝ) ^ j)) *
                  ((Real.sqrt 2 * (Real.sqrt 2) ^ j) / Real.sqrt N) := by
                  gcongr
            _ = (2 * Real.sqrt 2 * Real.sqrt N) * (1 / Real.sqrt 2) ^ j := by
                  have hsqN : Real.sqrt N * Real.sqrt N = (N : ℝ) := Real.mul_self_sqrt hNpos.le
                  have hsq2 : Real.sqrt 2 * Real.sqrt 2 = (2 : ℝ) := Real.mul_self_sqrt (by norm_num)
                  have h2pow : (2 : ℝ) ^ j = (Real.sqrt 2) ^ j * (Real.sqrt 2) ^ j := by
                    rw [← mul_pow, hsq2]
                  have hneN : Real.sqrt N ≠ 0 := (Real.sqrt_pos.mpr hNpos).ne'
                  have hne2 : (Real.sqrt 2) ^ j ≠ 0 := pow_ne_zero j (Real.sqrt_pos.mpr (by norm_num)).ne'
                  rw [one_div_pow, h2pow]
                  field_simp [hneN, hne2]
                  nlinarith
            _ ≤ (4 * Real.sqrt N) * (1 / Real.sqrt 2) ^ j := by
                  have hsq2_le : Real.sqrt 2 ≤ 2 := by
                    rw [Real.sqrt_le_left (by norm_num)]; norm_num
                  gcongr
                  linarith
    _ = (4 * Real.sqrt N) * ∑ j ∈ Finset.range (N + 1), (1 / Real.sqrt 2) ^ j :=
          (Finset.mul_sum _ _ _).symm
    _ ≤ (4 * Real.sqrt N) * 4 := by
          gcongr; exact sum_inv_sqrt_two_pow_le (N + 1)
    _ = 16 * Real.sqrt N := by ring

private lemma sum_log_normNat_gaussBall_upper {N : ℕ} (hN : 1 ≤ N) :
    ∑ z ∈ gaussBall N, Real.log (normNat z : ℝ) ≤ π * (N : ℝ) * Real.log N + 64 * (N : ℝ) := by
  have hNpos : (0 : ℝ) < (N : ℝ) := by exact_mod_cast (by omega : 0 < N)
  have hcard : ((gaussBall N).card : ℝ) ≤ π * (N : ℝ) + 32 * Real.sqrt N :=
    by linarith [(abs_le.mp (gaussBall_card_error hN)).2]
  have hlog_nonneg : 0 ≤ Real.log (N : ℝ) := Real.log_nonneg (by exact_mod_cast hN)
  have hsqrt_log : Real.sqrt N * Real.log N ≤ 2 * (N : ℝ) := by
    have h1 := log_le_two_mul_sqrt (N : ℝ) hNpos
    have hsq : Real.sqrt N * Real.sqrt N = (N : ℝ) := Real.mul_self_sqrt hNpos.le
    nlinarith [Real.sqrt_nonneg (N : ℝ)]
  calc
    ∑ z ∈ gaussBall N, Real.log (normNat z : ℝ)
        ≤ ∑ _z ∈ gaussBall N, Real.log (N : ℝ) := by
          apply Finset.sum_le_sum
          intro z hz
          rcases mem_gaussBall.mp hz with ⟨hzpos, hzN⟩
          exact Real.log_le_log (by exact_mod_cast hzpos) (by exact_mod_cast hzN)
    _ = ((gaussBall N).card : ℝ) * Real.log N := by rw [Finset.sum_const, nsmul_eq_mul]
    _ ≤ (π * (N : ℝ) + 32 * Real.sqrt N) * Real.log N := by gcongr
    _ ≤ π * (N : ℝ) * Real.log N + 64 * (N : ℝ) := by nlinarith

private lemma sum_log_normNat_gaussBall_lower {N : ℕ} (hN : 1 ≤ N) :
    π * (N : ℝ) * Real.log N - 256 * (N : ℝ) ≤ ∑ z ∈ gaussBall N, Real.log (normNat z : ℝ) := by
  have hNpos : (0 : ℝ) < (N : ℝ) := by exact_mod_cast (by omega : 0 < N)
  have hcard : π * (N : ℝ) - 32 * Real.sqrt N ≤ ((gaussBall N).card : ℝ) :=
    by linarith [(abs_le.mp (gaussBall_card_error hN)).1]
  have hlog_nonneg : 0 ≤ Real.log (N : ℝ) := Real.log_nonneg (by exact_mod_cast hN)
  have hsqrt_log : Real.sqrt N * Real.log N ≤ 2 * (N : ℝ) := by
    have h1 := log_le_two_mul_sqrt (N : ℝ) hNpos
    have hsq : Real.sqrt N * Real.sqrt N = (N : ℝ) := Real.mul_self_sqrt hNpos.le
    nlinarith [Real.sqrt_nonneg (N : ℝ)]
  -- Bound ∑_{z ∈ gaussBall N} (log N - log (normNat z)) ≤ 144 * N via dyadic shells.
  have hdiff : ∑ z ∈ gaussBall N, (Real.log (N : ℝ) - Real.log (normNat z : ℝ)) ≤ 144 * (N : ℝ) := by
    have hfiber : ∑ z ∈ gaussBall N, (Real.log (N : ℝ) - Real.log (normNat z : ℝ)) =
        ∑ j ∈ Finset.range (N + 1),
          ∑ z ∈ (gaussBall N).filter (fun z => Nat.log 2 (N / normNat z) = j),
            (Real.log (N : ℝ) - Real.log (normNat z : ℝ)) := by
      rw [← Finset.sum_fiberwise_of_maps_to (g := fun z => Nat.log 2 (N / normNat z))]
      intro z _
      exact Finset.mem_range.mpr
        (lt_of_le_of_lt (Nat.log_le_self 2 (N / normNat z))
          (Nat.lt_succ_of_le (Nat.div_le_self N (normNat z))))
    rw [hfiber]
    calc
      ∑ j ∈ Finset.range (N + 1),
          ∑ z ∈ (gaussBall N).filter (fun z => Nat.log 2 (N / normNat z) = j),
            (Real.log (N : ℝ) - Real.log (normNat z : ℝ))
          ≤ ∑ j ∈ Finset.range (N + 1), (36 * (N : ℝ)) * (((j : ℝ) + 1) / (2 : ℝ) ^ j) := by
            apply Finset.sum_le_sum
            intro j _
            let S := (gaussBall N).filter (fun z => Nat.log 2 (N / normNat z) = j)
            have hS_sub : S ⊆ gaussBall (N / 2 ^ j) := by
              intro z hz
              have h1 := Finset.mem_filter.mp hz
              rcases mem_gaussBall.mp h1.1 with ⟨hzpos, hzN⟩
              have hqpos : 1 ≤ N / normNat z := Nat.div_pos hzN hzpos
              have hpow : 2 ^ j ≤ N / normNat z := by
                rw [← h1.2]; exact Nat.pow_log_le_self 2 (by omega)
              rw [mem_gaussBall]
              refine ⟨hzpos, (Nat.le_div_iff_mul_le (pow_pos (by norm_num) j)).mpr ?_⟩
              exact le_trans (Nat.mul_le_mul_left (normNat z) hpow) (Nat.mul_div_le N (normNat z))
            have hterm : ∀ z ∈ S, Real.log (N : ℝ) - Real.log (normNat z : ℝ) ≤ (j : ℝ) + 1 := by
              intro z hz
              have h1 := Finset.mem_filter.mp hz
              rcases mem_gaussBall.mp h1.1 with ⟨hzpos, _⟩
              have hlt : N / normNat z < 2 ^ (j + 1) := by
                rw [← h1.2]; exact Nat.lt_pow_succ_log_self (by norm_num) (N / normNat z)
              have hnat : N < 2 ^ (j + 1) * normNat z := (Nat.div_lt_iff_lt_mul hzpos).mp hlt
              have hR : (N : ℝ) / (normNat z : ℝ) ≤ (2 : ℝ) ^ (j + 1) := by
                rw [div_le_iff₀ (by exact_mod_cast hzpos)]
                exact_mod_cast hnat.le
              rw [← Real.log_div hNpos.ne' (by exact_mod_cast hzpos.ne')]
              calc
                Real.log ((N : ℝ) / (normNat z : ℝ)) ≤ Real.log ((2 : ℝ) ^ (j + 1)) :=
                  Real.log_le_log (by positivity) hR
                _ = ((j : ℝ) + 1) * Real.log 2 := by rw [Real.log_pow]; push_cast; ring
                _ ≤ ((j : ℝ) + 1) * 1 := by gcongr; exact log_two_le_one
                _ = (j : ℝ) + 1 := mul_one _
            calc
              ∑ z ∈ S, (Real.log (N : ℝ) - Real.log (normNat z : ℝ))
                  ≤ ∑ _z ∈ S, ((j : ℝ) + 1) := Finset.sum_le_sum hterm
              _ = (S.card : ℝ) * ((j : ℝ) + 1) := by rw [Finset.sum_const, nsmul_eq_mul]
              _ ≤ ((gaussBall (N / 2 ^ j)).card : ℝ) * ((j : ℝ) + 1) := by
                    gcongr
              _ ≤ (36 * ((N / 2 ^ j : ℕ) : ℝ)) * ((j : ℝ) + 1) := by
                    gcongr; exact gaussBall_card_le (N / 2 ^ j)
              _ ≤ (36 * ((N : ℝ) / (2 : ℝ) ^ j)) * ((j : ℝ) + 1) := by
                    gcongr
                    rw [le_div_iff₀ (by positivity)]
                    exact_mod_cast Nat.div_mul_le_self N (2 ^ j)
              _ = (36 * (N : ℝ)) * (((j : ℝ) + 1) / (2 : ℝ) ^ j) := by ring
      _ = (36 * (N : ℝ)) * ∑ j ∈ Finset.range (N + 1), ((j : ℝ) + 1) / (2 : ℝ) ^ j :=
            (Finset.mul_sum _ _ _).symm
      _ ≤ (36 * (N : ℝ)) * 4 := by gcongr; exact sum_succ_div_two_pow_le (N + 1)
      _ = 144 * (N : ℝ) := by ring
  have hsum_split : ∑ z ∈ gaussBall N, (Real.log (N : ℝ) - Real.log (normNat z : ℝ)) =
      ((gaussBall N).card : ℝ) * Real.log N - ∑ z ∈ gaussBall N, Real.log (normNat z : ℝ) := by
    rw [Finset.sum_sub_distrib, Finset.sum_const, nsmul_eq_mul]
  nlinarith

/-- **Mertens' theorem for primes `p ≡ 1 (mod 4)`**:
$$\left|\sum_{\substack{p \le N \\ p \equiv 1 \pmod 4}} \frac{\log p}{p} - \frac{1}{2}\log N\right| \le 500$$
for every `N ≥ 1`. -/
theorem mertens_primesMod1 {N : ℕ} (hN : 1 ≤ N) :
    |(∑ p ∈ primesMod1 N, Real.log (p : ℝ) / (p : ℝ)) - (1 / 2) * Real.log N| ≤ 500 := by
  by_cases hN1 : N = 1
  · subst hN1
    have hemp : primesMod1 1 = ∅ := by
      ext p; simp only [primesMod1, Finset.mem_filter, Finset.mem_Icc, Finset.notMem_empty,
        iff_false, not_and]
      rintro ⟨h1, h2⟩ hp _
      have := hp.two_le
      omega
    rw [hemp]; simp
  have hN2 : 2 ≤ N := by omega
  have hNpos : (0 : ℝ) < (N : ℝ) := by exact_mod_cast (by omega : 0 < N)
  have hident := sum_log_normNat_gaussBall hN2
  -- Bound the p = 2 term: 0 ≤ term2 ≤ 36 * N.
  have hterm2_nonneg : 0 ≤ Real.log 2 * ∑ k ∈ Finset.Icc 1 N, ((gaussBall (N / 2 ^ k)).card : ℝ) :=
    mul_nonneg (Real.log_nonneg (by norm_num)) (Finset.sum_nonneg fun _ _ => Nat.cast_nonneg _)
  have hterm2_le : Real.log 2 * ∑ k ∈ Finset.Icc 1 N, ((gaussBall (N / 2 ^ k)).card : ℝ) ≤
      36 * (N : ℝ) := by
    have hsum : ∑ k ∈ Finset.Icc 1 N, ((gaussBall (N / 2 ^ k)).card : ℝ) ≤ 36 * (N : ℝ) := by
      calc
        ∑ k ∈ Finset.Icc 1 N, ((gaussBall (N / 2 ^ k)).card : ℝ)
            ≤ ∑ k ∈ Finset.Icc 1 N, 36 * ((N / 2 ^ k : ℕ) : ℝ) :=
              Finset.sum_le_sum fun k _ => gaussBall_card_le _
        _ ≤ ∑ k ∈ Finset.Icc 1 N, (36 * (N : ℝ)) * (1 / (2 : ℝ) ^ k) := by
              apply Finset.sum_le_sum
              intro k _
              have hdiv : ((N / 2 ^ k : ℕ) : ℝ) ≤ (N : ℝ) / (2 : ℝ) ^ k := by
                rw [le_div_iff₀ (by positivity)]
                exact_mod_cast Nat.div_mul_le_self N (2 ^ k)
              linarith [show (36 * (N : ℝ)) * (1 / (2 : ℝ) ^ k) = 36 * ((N : ℝ) / (2 : ℝ) ^ k) by ring]
        _ = (36 * (N : ℝ)) * ∑ k ∈ Finset.Icc 1 N, (1 : ℝ) / (2 : ℝ) ^ k :=
              (Finset.mul_sum _ _ _).symm
        _ ≤ (36 * (N : ℝ)) * 1 := by gcongr; exact sum_inv_two_pow_Icc_le N
        _ = 36 * (N : ℝ) := mul_one _
    calc
      Real.log 2 * ∑ k ∈ Finset.Icc 1 N, ((gaussBall (N / 2 ^ k)).card : ℝ)
          ≤ 1 * (36 * (N : ℝ)) :=
            mul_le_mul log_two_le_one hsum (Finset.sum_nonneg fun _ _ => Nat.cast_nonneg _) (by norm_num)
      _ = 36 * (N : ℝ) := one_mul _
  -- Bound the q ≡ 3 (mod 4) term: 0 ≤ term3 ≤ 576 * N.
  have hterm3_nonneg : 0 ≤ 2 * ∑ q ∈ primesMod3 N, Real.log (q : ℝ) *
      ∑ k ∈ Finset.Icc 1 N, ((gaussBall (N / q ^ (2 * k))).card : ℝ) := by
    apply mul_nonneg (by norm_num)
    apply Finset.sum_nonneg
    intro q hq
    have hqp : q.Prime := (Finset.mem_filter.mp hq).2.1
    exact mul_nonneg (Real.log_nonneg (by exact_mod_cast hqp.one_le))
      (Finset.sum_nonneg fun _ _ => Nat.cast_nonneg _)
  have hterm3_le : 2 * ∑ q ∈ primesMod3 N, Real.log (q : ℝ) *
      ∑ k ∈ Finset.Icc 1 N, ((gaussBall (N / q ^ (2 * k))).card : ℝ) ≤ 576 * (N : ℝ) := by
    have hsub3 : primesMod3 N ⊆ Finset.Icc 2 N := by
      intro q hq
      have h := Finset.mem_filter.mp hq
      exact Finset.mem_Icc.mpr ⟨h.2.1.two_le, (Finset.mem_Icc.mp h.1).2⟩
    calc
      2 * ∑ q ∈ primesMod3 N, Real.log (q : ℝ) *
            ∑ k ∈ Finset.Icc 1 N, ((gaussBall (N / q ^ (2 * k))).card : ℝ)
          ≤ 2 * ∑ q ∈ primesMod3 N, Real.log (q : ℝ) * (72 * (N : ℝ) / (q : ℝ) ^ 2) := by
            apply mul_le_mul_of_nonneg_left _ (by norm_num)
            apply Finset.sum_le_sum
            intro q hq
            have hqp : q.Prime := (Finset.mem_filter.mp hq).2.1
            have hlog0 : 0 ≤ Real.log (q : ℝ) := Real.log_nonneg (by exact_mod_cast hqp.one_le)
            apply mul_le_mul_of_nonneg_left _ hlog0
            calc
              ∑ k ∈ Finset.Icc 1 N, ((gaussBall (N / q ^ (2 * k))).card : ℝ)
                  ≤ ∑ k ∈ Finset.Icc 1 N, (36 * (N : ℝ)) * (1 / (q : ℝ) ^ (2 * k)) := by
                    apply Finset.sum_le_sum
                    intro k _
                    have h1 := gaussBall_card_le (N / q ^ (2 * k))
                    have hdiv : ((N / q ^ (2 * k) : ℕ) : ℝ) ≤ (N : ℝ) / (q : ℝ) ^ (2 * k) := by
                      rw [le_div_iff₀ (by have := hqp.pos; positivity)]
                      exact_mod_cast Nat.div_mul_le_self N (q ^ (2 * k))
                    linarith [show (36 * (N : ℝ)) * (1 / (q : ℝ) ^ (2 * k)) =
                      36 * ((N : ℝ) / (q : ℝ) ^ (2 * k)) by ring]
              _ = (36 * (N : ℝ)) * ∑ k ∈ Finset.Icc 1 N, (1 : ℝ) / (q : ℝ) ^ (2 * k) :=
                    (Finset.mul_sum _ _ _).symm
              _ ≤ (36 * (N : ℝ)) * (2 / (q : ℝ) ^ 2) := by
                    gcongr; exact sum_inv_pow_two_mul_le hqp.two_le N
              _ = 72 * (N : ℝ) / (q : ℝ) ^ 2 := by ring
      _ = (144 * (N : ℝ)) * ∑ q ∈ primesMod3 N, Real.log (q : ℝ) / (q : ℝ) ^ 2 := by
            rw [Finset.mul_sum, Finset.mul_sum]
            apply Finset.sum_congr rfl; intro q _; ring
      _ ≤ (144 * (N : ℝ)) * ∑ n ∈ Finset.Icc 2 N, Real.log (n : ℝ) / (n : ℝ) ^ 2 := by
            apply mul_le_mul_of_nonneg_left _ (by positivity)
            exact Finset.sum_le_sum_of_subset_of_nonneg hsub3 fun n hn _ => by
              have hn2 : 2 ≤ n := (Finset.mem_Icc.mp hn).1
              exact div_nonneg (Real.log_nonneg (by exact_mod_cast (by omega : 1 ≤ n))) (sq_nonneg _)
      _ ≤ (144 * (N : ℝ)) * 4 := by gcongr; exact sum_log_div_sq_le N
      _ = 576 * (N : ℝ) := by ring
  -- Split the p ≡ 1 (mod 4) sum into k = 1 and k ≥ 2.
  have hsplit1 : ∀ p ∈ primesMod1 N,
      ∑ k ∈ Finset.Icc 1 N, ((gaussBall (N / p ^ k)).card : ℝ) =
        ((gaussBall (N / p)).card : ℝ) +
        ∑ k ∈ Finset.Icc 2 N, ((gaussBall (N / p ^ k)).card : ℝ) := by
    intro p _
    have hIcc : Finset.Icc 1 N = insert 1 (Finset.Icc 2 N) := by
      ext k; simp only [Finset.mem_Icc, Finset.mem_insert]; omega
    have hnot : 1 ∉ Finset.Icc 2 N := by simp
    rw [hIcc, Finset.sum_insert hnot, pow_one]
  -- Bound the p ≡ 1 (mod 4), k ≥ 2 term: 0 ≤ term1_ge2 ≤ 576 * N.
  have hterm1_ge2_nonneg : 0 ≤ 2 * ∑ p ∈ primesMod1 N, Real.log (p : ℝ) *
      ∑ k ∈ Finset.Icc 2 N, ((gaussBall (N / p ^ k)).card : ℝ) := by
    apply mul_nonneg (by norm_num)
    apply Finset.sum_nonneg
    intro p hp
    have hpp : p.Prime := (Finset.mem_filter.mp hp).2.1
    exact mul_nonneg (Real.log_nonneg (by exact_mod_cast hpp.one_le))
      (Finset.sum_nonneg fun _ _ => Nat.cast_nonneg _)
  have hterm1_ge2_le : 2 * ∑ p ∈ primesMod1 N, Real.log (p : ℝ) *
      ∑ k ∈ Finset.Icc 2 N, ((gaussBall (N / p ^ k)).card : ℝ) ≤ 576 * (N : ℝ) := by
    have hsub1 : primesMod1 N ⊆ Finset.Icc 2 N := by
      intro p hp
      have h := Finset.mem_filter.mp hp
      exact Finset.mem_Icc.mpr ⟨h.2.1.two_le, (Finset.mem_Icc.mp h.1).2⟩
    calc
      2 * ∑ p ∈ primesMod1 N, Real.log (p : ℝ) *
            ∑ k ∈ Finset.Icc 2 N, ((gaussBall (N / p ^ k)).card : ℝ)
          ≤ 2 * ∑ p ∈ primesMod1 N, Real.log (p : ℝ) * (72 * (N : ℝ) / (p : ℝ) ^ 2) := by
            apply mul_le_mul_of_nonneg_left _ (by norm_num)
            apply Finset.sum_le_sum
            intro p hp
            have hpp : p.Prime := (Finset.mem_filter.mp hp).2.1
            have hlog0 : 0 ≤ Real.log (p : ℝ) := Real.log_nonneg (by exact_mod_cast hpp.one_le)
            apply mul_le_mul_of_nonneg_left _ hlog0
            calc
              ∑ k ∈ Finset.Icc 2 N, ((gaussBall (N / p ^ k)).card : ℝ)
                  ≤ ∑ k ∈ Finset.Icc 2 N, (36 * (N : ℝ)) * (1 / (p : ℝ) ^ k) := by
                    apply Finset.sum_le_sum
                    intro k _
                    have h1 := gaussBall_card_le (N / p ^ k)
                    have hdiv : ((N / p ^ k : ℕ) : ℝ) ≤ (N : ℝ) / (p : ℝ) ^ k := by
                      rw [le_div_iff₀ (by have := hpp.pos; positivity)]
                      exact_mod_cast Nat.div_mul_le_self N (p ^ k)
                    linarith [show (36 * (N : ℝ)) * (1 / (p : ℝ) ^ k) =
                      36 * ((N : ℝ) / (p : ℝ) ^ k) by ring]
              _ = (36 * (N : ℝ)) * ∑ k ∈ Finset.Icc 2 N, (1 : ℝ) / (p : ℝ) ^ k :=
                    (Finset.mul_sum _ _ _).symm
              _ ≤ (36 * (N : ℝ)) * (2 / (p : ℝ) ^ 2) := by
                    gcongr; exact sum_inv_pow_ge_two_le hpp.two_le N
              _ = 72 * (N : ℝ) / (p : ℝ) ^ 2 := by ring
      _ = (144 * (N : ℝ)) * ∑ p ∈ primesMod1 N, Real.log (p : ℝ) / (p : ℝ) ^ 2 := by
            rw [Finset.mul_sum, Finset.mul_sum]
            apply Finset.sum_congr rfl; intro p _; ring
      _ ≤ (144 * (N : ℝ)) * ∑ n ∈ Finset.Icc 2 N, Real.log (n : ℝ) / (n : ℝ) ^ 2 := by
            apply mul_le_mul_of_nonneg_left _ (by positivity)
            exact Finset.sum_le_sum_of_subset_of_nonneg hsub1 fun n hn _ => by
              have hn2 : 2 ≤ n := (Finset.mem_Icc.mp hn).1
              exact div_nonneg (Real.log_nonneg (by exact_mod_cast (by omega : 1 ≤ n))) (sq_nonneg _)
      _ ≤ (144 * (N : ℝ)) * 4 := by gcongr; exact sum_log_div_sq_le N
      _ = 576 * (N : ℝ) := by ring
  -- Bound the error in the main k = 1 term:
  -- |2 * ∑_{p ∈ primesMod1 N} log p * |B(N/p)| - 2 * π * N * ∑_{p ∈ primesMod1 N} log p / p| ≤ 1040 * N.
  have hmain_err :
      |(2 * ∑ p ∈ primesMod1 N, Real.log (p : ℝ) * ((gaussBall (N / p)).card : ℝ)) -
        2 * π * (N : ℝ) * ∑ p ∈ primesMod1 N, Real.log (p : ℝ) / (p : ℝ)| ≤ 1040 * (N : ℝ) := by
    have hrew : (2 * ∑ p ∈ primesMod1 N, Real.log (p : ℝ) * ((gaussBall (N / p)).card : ℝ)) -
        2 * π * (N : ℝ) * ∑ p ∈ primesMod1 N, Real.log (p : ℝ) / (p : ℝ) =
        ∑ p ∈ primesMod1 N, 2 * Real.log (p : ℝ) *
          (((gaussBall (N / p)).card : ℝ) - π * ((N : ℝ) / (p : ℝ))) := by
      rw [Finset.mul_sum, Finset.mul_sum, ← Finset.sum_sub_distrib]
      apply Finset.sum_congr rfl; intro p _; ring
    rw [hrew]
    have hsub_primes : primesMod1 N ⊆ (Finset.Icc 1 N).filter Nat.Prime := by
      intro p hp
      have h := Finset.mem_filter.mp hp
      exact Finset.mem_filter.mpr ⟨h.1, h.2.1⟩
    calc
      |∑ p ∈ primesMod1 N, 2 * Real.log (p : ℝ) *
            (((gaussBall (N / p)).card : ℝ) - π * ((N : ℝ) / (p : ℝ)))|
          ≤ ∑ p ∈ primesMod1 N, |2 * Real.log (p : ℝ) *
              (((gaussBall (N / p)).card : ℝ) - π * ((N : ℝ) / (p : ℝ)))| :=
            Finset.abs_sum_le_sum_abs _ _
      _ ≤ ∑ p ∈ primesMod1 N, (64 * Real.sqrt N * (Real.log (p : ℝ) / Real.sqrt (p : ℝ)) +
            8 * Real.log (p : ℝ)) := by
            apply Finset.sum_le_sum
            intro p hp
            have hIcc := Finset.mem_Icc.mp (Finset.mem_filter.mp hp).1
            have hpp : p.Prime := (Finset.mem_filter.mp hp).2.1
            have hlog0 : 0 ≤ Real.log (p : ℝ) := Real.log_nonneg (by exact_mod_cast hpp.one_le)
            have hNp1 : 1 ≤ N / p := Nat.div_pos hIcc.2 hpp.pos
            have herr1 := gaussBall_card_error hNp1
            have hdiv_le : ((N / p : ℕ) : ℝ) ≤ (N : ℝ) / (p : ℝ) := by
              rw [le_div_iff₀ (by exact_mod_cast hpp.pos)]
              exact_mod_cast Nat.div_mul_le_self N p
            have hdiv_ge : (N : ℝ) / (p : ℝ) - 1 ≤ ((N / p : ℕ) : ℝ) := by
              have hlt : N < p * (N / p + 1) := Nat.lt_mul_div_succ N hpp.pos
              have hltR : (N : ℝ) ≤ (p : ℝ) * (((N / p : ℕ) : ℝ) + 1) := by exact_mod_cast hlt.le
              have hp_pos : (0 : ℝ) < (p : ℝ) := by exact_mod_cast hpp.pos
              rw [sub_le_iff_le_add, div_le_iff₀ hp_pos]
              linarith
            have hsqrt_div : Real.sqrt (N / p : ℕ) ≤ Real.sqrt N / Real.sqrt (p : ℝ) := by
              rw [← Real.sqrt_div hNpos.le]
              exact Real.sqrt_le_sqrt hdiv_le
            have hpi4 : π < 4 := Real.pi_lt_four
            have hinner : |((gaussBall (N / p)).card : ℝ) - π * ((N : ℝ) / (p : ℝ))| ≤
                32 * (Real.sqrt N / Real.sqrt (p : ℝ)) + 4 := by
              have htri : |((gaussBall (N / p)).card : ℝ) - π * ((N : ℝ) / (p : ℝ))| ≤
                  |((gaussBall (N / p)).card : ℝ) - π * ((N / p : ℕ) : ℝ)| +
                  |π * ((N / p : ℕ) : ℝ) - π * ((N : ℝ) / (p : ℝ))| := by
                simpa [sub_add_sub_cancel] using abs_add_le
                  (((gaussBall (N / p)).card : ℝ) - π * ((N / p : ℕ) : ℝ))
                  (π * ((N / p : ℕ) : ℝ) - π * ((N : ℝ) / (p : ℝ)))
              have hpi_err : |π * ((N / p : ℕ) : ℝ) - π * ((N : ℝ) / (p : ℝ))| ≤ 4 := by
                rw [← mul_sub, abs_mul, abs_of_pos Real.pi_pos]
                have habs : |((N / p : ℕ) : ℝ) - (N : ℝ) / (p : ℝ)| ≤ 1 := by
                  rw [abs_le]; constructor <;> linarith
                nlinarith [Real.pi_pos]
              linarith
            rw [abs_mul, abs_of_nonneg (by linarith)]
            have hmul := mul_le_mul_of_nonneg_left hinner (by linarith : (0 : ℝ) ≤ 2 * Real.log (p : ℝ))
            linarith [show 2 * Real.log (p : ℝ) * (32 * (Real.sqrt N / Real.sqrt (p : ℝ)) + 4) =
              64 * Real.sqrt N * (Real.log (p : ℝ) / Real.sqrt (p : ℝ)) + 8 * Real.log (p : ℝ) by ring]
      _ = 64 * Real.sqrt N * (∑ p ∈ primesMod1 N, Real.log (p : ℝ) / Real.sqrt (p : ℝ)) +
            8 * ∑ p ∈ primesMod1 N, Real.log (p : ℝ) := by
            rw [Finset.sum_add_distrib, ← Finset.mul_sum, ← Finset.mul_sum]
      _ ≤ 64 * Real.sqrt N * (∑ p ∈ (Finset.Icc 1 N).filter Nat.Prime,
              Real.log (p : ℝ) / Real.sqrt (p : ℝ)) +
            8 * ∑ p ∈ (Finset.Icc 1 N).filter Nat.Prime, Real.log (p : ℝ) := by
            apply add_le_add
            · apply mul_le_mul_of_nonneg_left _ (by positivity)
              exact Finset.sum_le_sum_of_subset_of_nonneg hsub_primes fun p hp _ =>
                div_nonneg (Real.log_nonneg (by exact_mod_cast (Finset.mem_filter.mp hp).2.one_le))
                  (Real.sqrt_nonneg _)
            · apply mul_le_mul_of_nonneg_left _ (by norm_num)
              exact Finset.sum_le_sum_of_subset_of_nonneg hsub_primes fun p hp _ =>
                Real.log_nonneg (by exact_mod_cast (Finset.mem_filter.mp hp).2.one_le)
      _ ≤ 64 * Real.sqrt N * (16 * Real.sqrt N) + 8 * (2 * (N : ℝ)) := by
            gcongr
            · exact sum_log_div_sqrt_le N
            · have htheta : ∑ p ∈ (Finset.Icc 1 N).filter Nat.Prime, Real.log (p : ℝ) =
                  Chebyshev.theta (N : ℝ) := by
                rw [Chebyshev.theta_eq_sum_primesLE_log]
                apply Finset.sum_congr _ (fun _ _ => rfl)
                ext p
                change p ∈ (Finset.Icc 1 N).filter Nat.Prime ↔ p ∈ Nat.primesBelow (N + 1)
                rw [Finset.mem_filter, Finset.mem_Icc, Nat.mem_primesBelow]
                constructor
                · rintro ⟨⟨_, h2⟩, hp⟩; exact ⟨by omega, hp⟩
                · rintro ⟨h2, hp⟩; exact ⟨⟨hp.one_le, by omega⟩, hp⟩
              rw [htheta]
              have hlog4 : Real.log 4 ≤ 2 := by
                have h4 : (4 : ℝ) = 2 ^ 2 := by norm_num
                rw [h4, Real.log_pow]; norm_num; linarith [log_two_le_one]
              exact le_trans (Chebyshev.theta_le_log4_mul_x hNpos.le) (by nlinarith)
      _ = 1040 * (N : ℝ) := by
            have hsq : Real.sqrt N * Real.sqrt N = (N : ℝ) := Real.mul_self_sqrt hNpos.le
            nlinarith
  -- Combine all bounds!
  have h1_split : 2 * ∑ p ∈ primesMod1 N, Real.log (p : ℝ) *
        ∑ k ∈ Finset.Icc 1 N, ((gaussBall (N / p ^ k)).card : ℝ) =
      (2 * ∑ p ∈ primesMod1 N, Real.log (p : ℝ) * ((gaussBall (N / p)).card : ℝ)) +
      (2 * ∑ p ∈ primesMod1 N, Real.log (p : ℝ) *
        ∑ k ∈ Finset.Icc 2 N, ((gaussBall (N / p ^ k)).card : ℝ)) := by
    have hsum : ∑ p ∈ primesMod1 N, Real.log (p : ℝ) *
          ∑ k ∈ Finset.Icc 1 N, ((gaussBall (N / p ^ k)).card : ℝ) =
        (∑ p ∈ primesMod1 N, Real.log (p : ℝ) * ((gaussBall (N / p)).card : ℝ)) +
        (∑ p ∈ primesMod1 N, Real.log (p : ℝ) *
          ∑ k ∈ Finset.Icc 2 N, ((gaussBall (N / p ^ k)).card : ℝ)) := by
      rw [← Finset.sum_add_distrib]
      apply Finset.sum_congr rfl
      intro p hp
      rw [hsplit1 p hp, mul_add]
    linarith
  have hlhs_hi := sum_log_normNat_gaussBall_upper hN
  have hlhs_lo := sum_log_normNat_gaussBall_lower hN
  have hmain_lo := (abs_le.mp hmain_err).1
  have hmain_hi := (abs_le.mp hmain_err).2
  have hcomb : |2 * π * (N : ℝ) * (∑ p ∈ primesMod1 N, Real.log (p : ℝ) / (p : ℝ)) -
      π * (N : ℝ) * Real.log N| ≤ 2500 * (N : ℝ) := by
    rw [abs_le]
    constructor <;> linarith
  have hpi3 : (3 : ℝ) < π := Real.pi_gt_three
  have hden_pos : (0 : ℝ) < 2 * π * (N : ℝ) := by positivity
  rw [abs_le] at hcomb ⊢
  constructor <;> nlinarith

/-- **Chebyshev-type lower bound for primes `p ≡ 1 (mod 4)`**:
there exist `c₁ > 0` and `N₀` such that for all `N ≥ N₀`,
$$c_1 \frac{N}{\log N} \le \pi(N; 4, 1).$$ -/
theorem primesMod1_card_lower_bound :
    ∃ c₁ > (0 : ℝ), ∃ N₀ : ℕ, ∀ N ≥ N₀,
      c₁ * (N : ℝ) / Real.log N ≤ ((primesMod1 N).card : ℝ) := by
  let K : ℕ := Nat.ceil (Real.exp 3000) + 1
  have hK_pos : 0 < K := Nat.succ_pos _
  have hK_ge : Real.exp 3000 ≤ (K : ℝ) := by
    have := Nat.le_ceil (Real.exp 3000)
    have h1 : (Nat.ceil (Real.exp 3000) : ℝ) ≤ (K : ℝ) := by exact_mod_cast Nat.le_succ _
    linarith
  have hlogK : (3000 : ℝ) ≤ Real.log (K : ℝ) := by
    have := Real.log_le_log (Real.exp_pos 3000) hK_ge
    rwa [Real.log_exp] at this
  refine ⟨500 / (K : ℝ), by positivity, max K 2, ?_⟩
  intro N hN
  have hNK : K ≤ N := le_trans (le_max_left K 2) hN
  have hN2 : 2 ≤ N := le_trans (le_max_right K 2) hN
  have hNpos : (0 : ℝ) < (N : ℝ) := by exact_mod_cast (by omega : 0 < N)
  have hlogN_pos : (0 : ℝ) < Real.log (N : ℝ) :=
    Real.log_pos (by exact_mod_cast (by omega : 1 < N))
  have hNK1 : 1 ≤ N / K := Nat.div_pos hNK hK_pos
  have hmN := abs_le.mp (mertens_primesMod1 (by omega : 1 ≤ N))
  have hmNK := abs_le.mp (mertens_primesMod1 hNK1)
  have hratio : (K : ℝ) ≤ (N : ℝ) / ((N / K : ℕ) : ℝ) := by
    rw [le_div_iff₀ (by exact_mod_cast hNK1)]
    have := Nat.div_mul_le_self N K
    exact_mod_cast (by rw [mul_comm]; exact this : K * (N / K) ≤ N)
  have hlog_diff : (3000 : ℝ) ≤ Real.log (N : ℝ) - Real.log ((N / K : ℕ) : ℝ) := by
    rw [← Real.log_div hNpos.ne' (by exact_mod_cast (by omega : N / K ≠ 0))]
    exact le_trans hlogK (Real.log_le_log (by positivity) hratio)
  have hdiff_ge : (500 : ℝ) ≤
      (∑ p ∈ primesMod1 N, Real.log (p : ℝ) / (p : ℝ)) -
      (∑ p ∈ primesMod1 (N / K), Real.log (p : ℝ) / (p : ℝ)) := by
    linarith
  have hsub : primesMod1 (N / K) ⊆ primesMod1 N := by
    intro p hp
    rw [primesMod1, Finset.mem_filter, Finset.mem_Icc] at hp ⊢
    exact ⟨⟨hp.1.1, le_trans hp.1.2 (Nat.div_le_self N K)⟩, hp.2⟩
  rw [← Finset.sum_sdiff hsub, add_sub_cancel_right] at hdiff_ge
  have hsdiff_le : ∑ p ∈ primesMod1 N \ primesMod1 (N / K), Real.log (p : ℝ) / (p : ℝ) ≤
      ((primesMod1 N).card : ℝ) * ((K : ℝ) * Real.log N / (N : ℝ)) := by
    calc
      ∑ p ∈ primesMod1 N \ primesMod1 (N / K), Real.log (p : ℝ) / (p : ℝ)
          ≤ ∑ _p ∈ primesMod1 N \ primesMod1 (N / K), (K : ℝ) * Real.log N / (N : ℝ) := by
            apply Finset.sum_le_sum
            intro p hp
            rcases Finset.mem_sdiff.mp hp with ⟨hpN, hpnot⟩
            have hIcc := Finset.mem_Icc.mp (Finset.mem_filter.mp hpN).1
            have hpp := (Finset.mem_filter.mp hpN).2
            have hpgt : N / K < p := by
              by_contra hle
              push Not at hle
              exact hpnot (Finset.mem_filter.mpr ⟨Finset.mem_Icc.mpr ⟨hIcc.1, hle⟩, hpp⟩)
            have hp_ge : (N : ℝ) / (K : ℝ) ≤ (p : ℝ) := by
              rw [div_le_iff₀ (by positivity)]
              have hlt : N < K * (N / K + 1) := Nat.lt_mul_div_succ N hK_pos
              have hnat : N ≤ p * K := by nlinarith
              exact_mod_cast hnat
            have hlog_le : Real.log (p : ℝ) ≤ Real.log (N : ℝ) :=
              Real.log_le_log (by exact_mod_cast hpp.1.pos) (by exact_mod_cast hIcc.2)
            calc
              Real.log (p : ℝ) / (p : ℝ) ≤ Real.log (N : ℝ) / ((N : ℝ) / (K : ℝ)) :=
                div_le_div₀ hlogN_pos.le hlog_le (by positivity) hp_ge
              _ = (K : ℝ) * Real.log N / (N : ℝ) := by
                have hK_ne : (K : ℝ) ≠ 0 := by positivity
                field_simp [hK_ne, hNpos.ne']
      _ = ((primesMod1 N \ primesMod1 (N / K)).card : ℝ) * ((K : ℝ) * Real.log N / (N : ℝ)) := by
            rw [Finset.sum_const, nsmul_eq_mul]
      _ ≤ ((primesMod1 N).card : ℝ) * ((K : ℝ) * Real.log N / (N : ℝ)) := by
            gcongr
            exact Finset.sdiff_subset
  have h500 : (500 : ℝ) ≤ ((primesMod1 N).card : ℝ) * ((K : ℝ) * Real.log N / (N : ℝ)) :=
    le_trans hdiff_ge hsdiff_le
  have hK_ne : (K : ℝ) ≠ 0 := by positivity
  rw [div_mul_eq_mul_div, div_div, div_le_iff₀ (by positivity)]
  have h500' := (le_div_iff₀ hNpos).mp (by
    calc
      (500 : ℝ) ≤ ((primesMod1 N).card : ℝ) * ((K : ℝ) * Real.log N / (N : ℝ)) := h500
      _ = (((primesMod1 N).card : ℝ) * ((K : ℝ) * Real.log N)) / (N : ℝ) := by ring)
  linarith

/-! ### Section 6: Exact Proof of `erdos_1085.variants.lower_d2` -/

private lemma prod_primesMod1_le_four_pow (N : ℕ) :
    (∏ p ∈ primesMod1 N, p) ≤ 4 ^ N := by
  have hsub : primesMod1 N ⊆ (Finset.range (N + 1)).filter Nat.Prime := by
    intro p hp
    have h := Finset.mem_filter.mp hp
    have hIcc := Finset.mem_Icc.mp h.1
    exact Finset.mem_filter.mpr ⟨Finset.mem_range.mpr (by omega), h.2.1⟩
  calc
    ∏ p ∈ primesMod1 N, p
        ≤ ∏ p ∈ (Finset.range (N + 1)).filter Nat.Prime, p :=
          Finset.prod_le_prod_of_subset_of_one_le hsub (fun p hp _ => (Finset.mem_filter.mp hp).2.one_le)
    _ = primorial N := rfl
    _ ≤ 4 ^ N := primorial_le_four_pow N

/-- **Erdős (1946) planar unit-distance lower bound** (`erdos_1085.variants.lower_d2`):
there exists `c > 0` such that for all sufficiently large `n`,
$$n^{1 + c / \log\log n} < f_2(n).$$ -/
public theorem erdos_1085.variants.lower_d2 :
    ∃ c > (0 : ℝ), ∀ᶠ n : ℕ in atTop, (n : ℝ) ^ (1 + c / log (log n)) < f 2 n := by
  rcases primesMod1_card_lower_bound with ⟨c₁, hc₁_pos, N₀, hN₀⟩
  let c : ℝ := c₁ * Real.log 2 / 16
  have hlog2_pos : 0 < Real.log 2 := Real.log_pos (by norm_num)
  have hc_pos : 0 < c := by positivity
  refine ⟨c, hc_pos, ?_⟩
  rw [Filter.eventually_atTop]
  -- Choose a single explicit threshold n₀ large enough for all asymptotic inequalities.
  let B : ℝ := max (max (2 * Real.log 64 + 2 * (max N₀ 2 + 1)) 16) ((2 * Real.log 8 / c + 1) ^ 2)
  let n₀ : ℕ := Nat.ceil (Real.exp B) + 1
  refine ⟨n₀, ?_⟩
  intro n hn
  have hlog_ge_B : B ≤ Real.log (n : ℝ) := by
    have hexp_le : Real.exp B ≤ (n : ℝ) := by
      have h1 : Real.exp B ≤ (Nat.ceil (Real.exp B) : ℝ) := Nat.le_ceil _
      have h2 : (Nat.ceil (Real.exp B) : ℝ) ≤ (n₀ : ℝ) := by exact_mod_cast Nat.le_succ _
      have h3 : (n₀ : ℝ) ≤ (n : ℝ) := by exact_mod_cast hn
      linarith
    have := Real.log_le_log (Real.exp_pos B) hexp_le
    rwa [Real.log_exp] at this
  have hlog_ge_16 : (16 : ℝ) ≤ Real.log (n : ℝ) :=
    le_trans (le_trans (le_max_right _ _) (le_max_left _ _)) hlog_ge_B
  have hlog_ge_64 : 2 * Real.log 64 + 2 * ((max N₀ 2 : ℕ) + 1 : ℝ) ≤ Real.log (n : ℝ) :=
    le_trans (le_trans (le_max_left _ _) (le_max_left _ _)) hlog_ge_B
  have hlog_ge_c : (2 * Real.log 8 / c + 1) ^ 2 ≤ Real.log (n : ℝ) :=
    le_trans (le_max_right _ _) hlog_ge_B
  have hn_pos : (0 : ℝ) < (n : ℝ) := by
    have : (1 : ℝ) < (n : ℝ) := by
      by_contra hle
      push Not at hle
      have : Real.log (n : ℝ) ≤ 0 := Real.log_nonpos (Nat.cast_nonneg n) hle
      linarith
    linarith
  have hlog4_gt_one : (1 : ℝ) < Real.log 4 := by
    have h4 : (4 : ℝ) = 2 ^ 2 := by norm_num
    rw [h4, Real.log_pow]
    have := Real.log_two_gt_d9
    norm_num at *
    linarith
  have hlog4_le_two : Real.log 4 ≤ 2 := by
    have h4 : (4 : ℝ) = 2 ^ 2 := by norm_num
    rw [h4, Real.log_pow]
    norm_num
    linarith [log_two_le_one]
  have hlog64_pos : 0 < Real.log 64 := Real.log_pos (by norm_num)
  have hlog_n64 : Real.log ((n : ℝ) / 64) = Real.log (n : ℝ) - Real.log 64 :=
    Real.log_div hn_pos.ne' (by norm_num)
  have hlog_n64_ge : (1 / 2) * Real.log (n : ℝ) ≤ Real.log ((n : ℝ) / 64) := by
    rw [hlog_n64]
    have : 2 * Real.log 64 ≤ Real.log (n : ℝ) := by
      have h0 : (0 : ℝ) ≤ ((max N₀ 2 : ℕ) : ℝ) := Nat.cast_nonneg _
      linarith
    linarith
  let N : ℕ := Nat.floor (Real.log ((n : ℝ) / 64) / Real.log 4)
  have hratio_nonneg : 0 ≤ Real.log ((n : ℝ) / 64) / Real.log 4 := by
    exact div_nonneg (by linarith) (by linarith)
  have hN_le_ratio : (N : ℝ) ≤ Real.log ((n : ℝ) / 64) / Real.log 4 :=
    Nat.floor_le hratio_nonneg
  have hratio_lt_N : Real.log ((n : ℝ) / 64) / Real.log 4 - 1 < (N : ℝ) := by
    have := Nat.lt_floor_add_one (Real.log ((n : ℝ) / 64) / Real.log 4)
    linarith
  -- Show N ≥ max N₀ 2.
  have hN_ge_max : max N₀ 2 ≤ N := by
    have h1 : ((max N₀ 2 : ℕ) : ℝ) < (N : ℝ) := by
      have hdiv : ((max N₀ 2 : ℕ) + 1 : ℝ) ≤ Real.log ((n : ℝ) / 64) / Real.log 4 := by
        rw [le_div_iff₀ (by linarith)]
        have : Real.log ((n : ℝ) / 64) ≥ 2 * ((max N₀ 2 : ℕ) + 1 : ℝ) := by
          rw [hlog_n64]; linarith
        nlinarith
      linarith
    exact_mod_cast h1.le
  have hN_ge_N0 : N₀ ≤ N := le_trans (le_max_left _ _) hN_ge_max
  have hN_ge_2 : 2 ≤ N := le_trans (le_max_right _ _) hN_ge_max
  -- Show 64 * (∏ p ∈ primesMod1 N, p) ≤ n.
  have h64M_le : 64 * (∏ p ∈ primesMod1 N, p) ≤ n := by
    have h4N_le : (4 : ℝ) ^ N ≤ (n : ℝ) / 64 := by
      have hmul : (N : ℝ) * Real.log 4 ≤ Real.log ((n : ℝ) / 64) :=
        (le_div_iff₀ (by linarith)).mp hN_le_ratio
      have hexp := Real.exp_le_exp.mpr hmul
      rw [Real.exp_log (by positivity)] at hexp
      have h4pow : Real.exp ((N : ℝ) * Real.log 4) = (4 : ℝ) ^ N := by
        rw [Real.exp_nat_mul, Real.exp_log (by norm_num)]
      rwa [h4pow] at hexp
    have h4N_nat : 64 * 4 ^ N ≤ n := by
      have hR : (64 : ℝ) * (4 : ℝ) ^ N ≤ (n : ℝ) := by linarith
      exact_mod_cast hR
    exact le_trans (Nat.mul_le_mul_left 64 (prod_primesMod1_le_four_pow N)) h4N_nat
  -- Apply the exact finite-prime-product engine!
  have hS : ∀ p ∈ primesMod1 N, p.Prime ∧ p % 4 = 1 :=
    fun p hp => (Finset.mem_filter.mp hp).2
  have hf_ge : ((n : ℝ) / 8) * (2 : ℝ) ^ (primesMod1 N).card ≤ (f 2 n : ℝ) :=
    erdos_1085_finite_prime_product (primesMod1 N) hS h64M_le
  -- Bound (primesMod1 N).card from below in terms of log n / log (log n).
  have hN_ge_log : (1 / 8) * Real.log (n : ℝ) ≤ (N : ℝ) := by
    have h1 : (1 / 4) * Real.log (n : ℝ) ≤ Real.log ((n : ℝ) / 64) / Real.log 4 := by
      rw [le_div_iff₀ (by linarith)]
      nlinarith
    linarith
  have hN_le_log : (N : ℝ) ≤ Real.log (n : ℝ) := by
    have h1 : Real.log ((n : ℝ) / 64) ≤ Real.log (n : ℝ) := by
      rw [hlog_n64]; linarith
    have h2 : Real.log ((n : ℝ) / 64) / Real.log 4 ≤ Real.log ((n : ℝ) / 64) :=
      div_le_self (by linarith) hlog4_gt_one.le
    linarith
  have hlogN_pos : 0 < Real.log (N : ℝ) := Real.log_pos (by exact_mod_cast (by omega : 1 < N))
  have hlogN_le : Real.log (N : ℝ) ≤ Real.log (Real.log (n : ℝ)) :=
    Real.log_le_log (by exact_mod_cast (by omega : 0 < N)) hN_le_log
  have hloglog_pos : 0 < Real.log (Real.log (n : ℝ)) := lt_of_lt_of_le hlogN_pos hlogN_le
  have hk_ge : (c₁ / 8) * (Real.log (n : ℝ) / Real.log (Real.log (n : ℝ))) ≤
      ((primesMod1 N).card : ℝ) := by
    calc
      (c₁ / 8) * (Real.log (n : ℝ) / Real.log (Real.log (n : ℝ)))
          = c₁ * ((1 / 8) * Real.log (n : ℝ)) / Real.log (Real.log (n : ℝ)) := by ring
      _ ≤ c₁ * (N : ℝ) / Real.log (N : ℝ) :=
            div_le_div₀ (by positivity) (by gcongr) hlogN_pos hlogN_le
      _ ≤ ((primesMod1 N).card : ℝ) := hN₀ N hN_ge_N0
  -- Show c * (log n / log (log n)) > log 8 so that 2 * c * (log n / log (log n)) - log 8 > c * (log n / log (log n)).
  have hclog_gt : Real.log 8 < c * (Real.log (n : ℝ) / Real.log (Real.log (n : ℝ))) := by
    have hloglog_le : Real.log (Real.log (n : ℝ)) ≤ 2 * Real.sqrt (Real.log (n : ℝ)) :=
      log_le_two_mul_sqrt (Real.log (n : ℝ)) (by linarith)
    have hsqrt_gt : 2 * Real.log 8 / c < Real.sqrt (Real.log (n : ℝ)) := by
      have h1 : 2 * Real.log 8 / c + 1 ≤ Real.sqrt (Real.log (n : ℝ)) := by
        rw [Real.le_sqrt (by have := Real.log_pos (by norm_num : (1 : ℝ) < 8); positivity) (by linarith)]
        exact hlog_ge_c
      linarith
    have hdiv_ge : Real.sqrt (Real.log (n : ℝ)) / 2 ≤
        Real.log (n : ℝ) / Real.log (Real.log (n : ℝ)) := by
      rw [div_le_div_iff₀ (by norm_num) hloglog_pos]
      have hsq : Real.sqrt (Real.log (n : ℝ)) * Real.sqrt (Real.log (n : ℝ)) = Real.log (n : ℝ) :=
        Real.mul_self_sqrt (by linarith)
      nlinarith [Real.sqrt_nonneg (Real.log (n : ℝ))]
    have hmul := mul_lt_mul_of_pos_left hsqrt_gt hc_pos
    have hsimp : c * (2 * Real.log 8 / c) = 2 * Real.log 8 := by field_simp [hc_pos.ne']
    rw [hsimp] at hmul
    nlinarith
  -- Final exponential comparison: n^(1 + c / log (log n)) < (n / 8) * 2^k ≤ f 2 n.
  have hexp_lt : (n : ℝ) ^ (1 + c / Real.log (Real.log (n : ℝ))) <
      ((n : ℝ) / 8) * (2 : ℝ) ^ (primesMod1 N).card := by
    rw [Real.rpow_def_of_pos hn_pos]
    have hrhs : ((n : ℝ) / 8) * (2 : ℝ) ^ (primesMod1 N).card =
        Real.exp (Real.log (n : ℝ) - Real.log 8 +
          ((primesMod1 N).card : ℝ) * Real.log 2) := by
      rw [Real.exp_add, Real.exp_sub, Real.exp_log hn_pos, Real.exp_log (by norm_num),
        Real.exp_nat_mul, Real.exp_log (by norm_num)]
    rw [hrhs]
    apply Real.exp_lt_exp.mpr
    have h2c : 2 * c * (Real.log (n : ℝ) / Real.log (Real.log (n : ℝ))) ≤
        ((primesMod1 N).card : ℝ) * Real.log 2 := by
      have := mul_le_mul_of_nonneg_right hk_ge hlog2_pos.le
      calc
        2 * c * (Real.log (n : ℝ) / Real.log (Real.log (n : ℝ)))
            = (c₁ / 8) * (Real.log (n : ℝ) / Real.log (Real.log (n : ℝ))) * Real.log 2 := by
              dsimp only [c]; ring
        _ ≤ ((primesMod1 N).card : ℝ) * Real.log 2 := this
    have hgoal_eq : Real.log (n : ℝ) * (1 + c / Real.log (Real.log (n : ℝ))) =
        Real.log (n : ℝ) + c * (Real.log (n : ℝ) / Real.log (Real.log (n : ℝ))) := by ring
    linarith
  exact lt_of_lt_of_le hexp_lt hf_ge

end Erdos1085
