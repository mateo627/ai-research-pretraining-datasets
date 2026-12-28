/-
Skyler Niedzielski · Apache-2.0
https://github.com/ChironTheCentaur/formal-conjectures-proofs/blob/552bee2e566a8321f057abaec9b8db381177a40c/FormalConjecturesProofs/CasasAlveroFC.lean
RECUR adaptation for Lean 4.36. Independent names protect the original Google definitions.
-/
module

public import Mathlib.Algebra.CharP.Lemmas
public import Mathlib.Algebra.Polynomial.HasseDeriv
public import Mathlib.Algebra.Polynomial.Splits
public import Mathlib.Algebra.Polynomial.Taylor
public import Mathlib.FieldTheory.IsAlgClosed.AlgebraicClosure
public import Mathlib.RingTheory.LocalRing.ResidueField.Basic
public import Mathlib.RingTheory.Valuation.LocalSubring

@[expose] public section

set_option autoImplicit false

namespace PalCasasPrime

open Polynomial

variable {K L : Type*} [Field K] [Field L] {f : K →+* L}

def HasPalCasasPrimeProp (P : K[X]) : Prop :=
  ∀ i ∈ Finset.range P.natDegree, ¬ IsCoprime P (P.hasseDeriv i)

section helpers

private lemma exists_X_sub_C_pow_of_map {K L : Type*} [Field K] [Field L] [CharZero K]
    (f : K →+* L) {P : K[X]} (hd : 0 < P.natDegree)
    (h : ∃ α : L, P.map f = (X - C α) ^ P.natDegree) :
    ∃ α : K, P = (X - C α) ^ P.natDegree := by
  obtain ⟨α, hα⟩ := h
  obtain ⟨n, hn⟩ := Nat.exists_eq_succ_of_ne_zero hd.ne'
  have hc : f (P.coeff n) = -α * ((n + 1 : ℕ) : L) := by
    have h1 := congr_arg (fun q : L[X] => q.coeff n) hα
    rw [coeff_map, hn, sub_eq_add_neg, ← C_neg, coeff_X_add_C_pow] at h1
    simpa [Nat.choose_succ_self_right] using h1
  have hneK : ((n + 1 : ℕ) : K) ≠ 0 := Nat.cast_ne_zero.mpr (Nat.succ_ne_zero n)
  have hneL : ((n + 1 : ℕ) : L) ≠ 0 := by
    rw [← map_natCast f]
    exact (map_ne_zero f).mpr hneK
  let α' : K := -P.coeff n / ((n + 1 : ℕ) : K)
  have hα' : f α' = α := by
    change f (-P.coeff n / ((n + 1 : ℕ) : K)) = α
    rw [map_div₀, map_neg, map_natCast, hc, neg_mul, neg_neg, mul_div_cancel_right₀ _ hneL]
  refine ⟨α', Polynomial.map_injective f f.injective ?_⟩
  rw [hα, Polynomial.map_pow, Polynomial.map_sub, map_X, map_C, hα']

private lemma exists_valuationSubring_charP (K : Type*) [Field K] [CharZero K]
    (p : ℕ) (hp : p.Prime) :
    ∃ V : ValuationSubring K, CharP (IsLocalRing.ResidueField V) p := by
  let A : Subring K := (Int.castRingHom K).range
  let pA : A := ⟨(p : K), ⟨(p : ℤ), by simp⟩⟩
  let I : Ideal A := Ideal.span {pA}
  have hI : I ≠ ⊤ := by
    intro htop
    have h1 : (1 : A) ∈ I := htop ▸ Submodule.mem_top
    rw [Ideal.mem_span_singleton] at h1
    obtain ⟨a, ha⟩ := h1
    obtain ⟨z, hz⟩ := a.2
    have hK : (1 : K) = (p : K) * (z : K) := by
      have := congr_arg Subtype.val ha
      simpa [pA, ← hz] using this
    have hZ : (1 : ℤ) = (p : ℤ) * z := by
      apply Int.cast_injective (α := K)
      simpa using hK
    have habs : 1 = p * z.natAbs := by
      have := congr_arg Int.natAbs hZ
      simpa [Int.natAbs_mul] using this
    exact hp.not_dvd_one ⟨z.natAbs, habs⟩
  obtain ⟨V, _, hIsub⟩ := Ideal.image_subset_nonunits_valuationSubring I hI
  have hp_nonunit : (p : K) ∈ V.nonunits := hIsub ⟨pA, Ideal.subset_span rfl, rfl⟩
  have hp_max : (p : V) ∈ IsLocalRing.maximalIdeal V :=
    V.coe_mem_nonunits_iff.mp (by simpa using hp_nonunit)
  have hp_zero : (p : IsLocalRing.ResidueField V) = 0 := by
    rw [← map_natCast (IsLocalRing.residue V), IsLocalRing.residue_eq_zero_iff]
    exact hp_max
  exact ⟨V, (CharP.charP_iff_prime_eq_zero hp).mpr hp_zero⟩

private lemma coeff_comp_C_mul_X {R : Type*} [CommRing R] (f : R[X]) (c : R) (k : ℕ) :
    (f.comp (C c * X)).coeff k = c ^ k * f.coeff k := by
  induction f using Polynomial.induction_on' with
  | add p q ihp ihq =>
    simp [add_comp, ihp, ihq, mul_add]
  | monomial n a =>
    rw [monomial_comp, mul_pow, ← C_pow, ← mul_assoc, ← C_mul, C_mul_X_pow_eq_monomial,
      coeff_monomial, coeff_monomial]
    simp only [Finsupp.single_apply]
    split_ifs with h
    · subst h; ring
    · simp

private lemma eval_hasseDeriv_affine {R : Type*} [CommRing R]
    (P : R[X]) (u c a s : R) (k : ℕ) :
    ((C u * P.comp (C c * X + C a)).hasseDeriv k).eval s =
      u * c ^ k * (P.hasseDeriv k).eval (c * s + a) := by
  rw [← taylor_coeff, taylor_apply, mul_comp, C_comp, comp_assoc]
  have hlin : (C c * X + C a).comp (X + C s) = (X + C (c * s + a)).comp (C c * X) := by
    simp [mul_add, add_assoc]
  rw [hlin, ← comp_assoc, ← taylor_apply, coeff_C_mul, coeff_comp_C_mul_X, taylor_coeff, mul_assoc]

private lemma exists_residue_poly {K : Type*} [Field K] [IsAlgClosed K]
    (V : ValuationSubring K) {P : K[X]} (hP : P.Monic) (hd : 0 < P.natDegree)
    (hCA : ∀ i < P.natDegree, ∃ r : K, P.IsRoot r ∧ (P.hasseDeriv i).IsRoot r)
    (hnot : ¬ ∃ α : K, P = (X - C α) ^ P.natDegree) :
    ∃ Q : (IsLocalRing.ResidueField V)[X],
      Q.Monic ∧ Q.natDegree = P.natDegree ∧ Q.IsRoot 0 ∧ Q.IsRoot 1 ∧
        ∀ i < P.natDegree, ∃ s : IsLocalRing.ResidueField V, Q.IsRoot s ∧ (Q.hasseDeriv i).IsRoot s := by
  classical
  set d := P.natDegree
  have hsplit : P.Splits := IsAlgClosed.splits P
  have hcard : P.roots.card = d := hsplit.natDegree_eq_card_roots.symm
  have hprod : P = (P.roots.map (fun r => X - C r)).prod := hsplit.eq_prod_roots_of_monic hP
  have hne0 : P.roots ≠ 0 := by
    intro h0
    rw [h0, Multiset.card_zero] at hcard
    omega
  obtain ⟨r₀, hr₀⟩ := Multiset.exists_mem_of_ne_zero hne0
  have hex2 : ∃ r₁ ∈ P.roots, r₁ ≠ r₀ := by
    by_contra hall
    push Not at hall
    have hrep : P.roots = Multiset.replicate d r₀ := by
      rw [← hcard]
      exact Multiset.eq_replicate.mpr ⟨rfl, hall⟩
    apply hnot
    refine ⟨r₀, ?_⟩
    rw [hprod, hrep, Multiset.map_replicate, Multiset.prod_replicate]
  obtain ⟨r₁, hr₁, hr₁₀⟩ := hex2
  let D : Finset (K × K) :=
    (P.roots.toFinset ×ˢ P.roots.toFinset).filter (fun q => q.1 ≠ q.2)
  have hD : D.Nonempty := by
    refine ⟨(r₀, r₁), ?_⟩
    simp [D, hr₀, hr₁, hr₁₀.symm]
  obtain ⟨⟨a, b⟩, hab, hmax⟩ := Finset.exists_max_image D (fun q => V.valuation (q.2 - q.1)) hD
  have hab' : (a ∈ P.roots ∧ b ∈ P.roots) ∧ a ≠ b := by
    simpa [D] using hab
  obtain ⟨⟨ha, hb⟩, hne⟩ := hab'
  set c : K := b - a
  have hc : c ≠ 0 := sub_ne_zero.mpr hne.symm
  have hmem : ∀ r ∈ P.roots, (r - a) / c ∈ V := by
    intro r hr
    have hle : V.valuation (r - a) ≤ V.valuation c := by
      by_cases hra : r = a
      · subst hra
        simp
      · exact hmax (a, r) (by simp [D, ha, hr, Ne.symm hra])
    obtain ⟨t, ht⟩ := (V.valuation_le_iff (r - a) c).mp hle
    have : (r - a) / c = (t : K) := (div_eq_iff hc).mpr ht.symm
    rw [this]
    exact t.2
  let toV : K → V := fun r => if h : (r - a) / c ∈ V then ⟨(r - a) / c, h⟩ else 0
  have htoV : ∀ r ∈ P.roots, (toV r : K) = (r - a) / c := fun r hr => by
    simp [toV, hmem r hr]
  let QV : V[X] := (P.roots.map (fun r => X - C (toV r))).prod
  have hQV_monic : QV.Monic :=
    monic_multiset_prod_of_monic P.roots (fun r => X - C (toV r)) (fun _ _ => monic_X_sub_C _)
  have hQV_deg : QV.natDegree = d := by
    have hrew : QV = ((P.roots.map toV).map (fun s => X - C s)).prod := by
      simp [QV, Multiset.map_map]
    rw [hrew, natDegree_multiset_prod_X_sub_C_eq_card, Multiset.card_map, hcard]
  have hQV_map : QV.map (algebraMap V K) = C (c⁻¹ ^ d) * P.comp (C c * X + C a) := by
    have hLHS : QV.map (algebraMap V K) =
        (P.roots.map (fun r => X - C ((r - a) / c))).prod := by
      rw [Polynomial.map_multiset_prod, Multiset.map_map]
      congr 1
      refine Multiset.map_congr rfl fun r hr => ?_
      simp [htoV r hr]
    have hcomp : ∀ (m : Multiset K), (m.map (fun r => X - C r)).prod.comp (C c * X + C a) =
        C (c ^ m.card) * (m.map (fun r => X - C ((r - a) / c))).prod := by
      intro m
      induction m using Multiset.induction_on with
      | empty => simp
      | cons r s ih =>
        simp only [Multiset.map_cons, Multiset.prod_cons, Multiset.card_cons, mul_comp, ih,
          sub_comp, X_comp, C_comp, pow_succ, C_mul]
        have hlin : C c * X + C a - C r = C c * (X - C ((r - a) / c)) := by
          rw [mul_sub, ← C_mul, mul_div_cancel₀ _ hc, map_sub C r a]
          ring
        rw [hlin]
        ring
    rw [hLHS]
    conv_rhs => rw [hprod]
    rw [hcomp P.roots, hcard, ← mul_assoc, ← C_mul, ← mul_pow, inv_mul_cancel₀ hc,
      one_pow, C_1, one_mul]
  have hQV_eval : ∀ s : V,
      algebraMap V K (QV.eval s) = c⁻¹ ^ d * P.eval (c * (s : K) + a) := by
    intro s
    rw [← eval_map_apply, hQV_map, eval_mul, eval_C, eval_comp]
    simp
  have hQV_root : ∀ r ∈ P.roots, QV.IsRoot (toV r) := by
    intro r hr
    apply FaithfulSMul.algebraMap_injective V K
    rw [map_zero, hQV_eval, htoV r hr, mul_div_cancel₀ _ hc, sub_add_cancel]
    have hr0 : P.IsRoot r := (mem_roots hP.ne_zero).mp hr
    rw [hr0.eq_zero, mul_zero]
  have hQV_0 : QV.IsRoot 0 := by
    have h0 : toV a = 0 := by
      apply Subtype.ext
      rw [htoV a ha]
      simp
    simpa [h0] using hQV_root a ha
  have hQV_1 : QV.IsRoot 1 := by
    have h1 : toV b = 1 := by
      apply Subtype.ext
      rw [htoV b hb]
      simp [c, div_self hc]
    simpa [h1] using hQV_root b hb
  have hQV_CA : ∀ i < d, ∃ s : V, QV.IsRoot s ∧ (QV.hasseDeriv i).IsRoot s := by
    intro i hi
    obtain ⟨r, hrP, hrD⟩ := hCA i hi
    have hrmem : r ∈ P.roots := (mem_roots hP.ne_zero).mpr hrP
    refine ⟨toV r, hQV_root r hrmem, ?_⟩
    apply FaithfulSMul.algebraMap_injective V K
    rw [map_zero, ← eval_map_apply, ← hasseDeriv_map, hQV_map,
      eval_hasseDeriv_affine, ValuationSubring.algebraMap_apply, htoV r hrmem,
      mul_div_cancel₀ _ hc, sub_add_cancel, hrD.eq_zero, mul_zero]
  let π := IsLocalRing.residue V
  refine ⟨QV.map π, hQV_monic.map π, by rw [hQV_monic.natDegree_map, hQV_deg], ?_, ?_, ?_⟩
  · rw [IsRoot.def, ← map_zero π, eval_map_apply, hQV_0.eq_zero, map_zero]
  · rw [IsRoot.def, ← map_one π, eval_map_apply, hQV_1.eq_zero, map_zero]
  · intro i hi
    obtain ⟨s, hs1, hs2⟩ := hQV_CA i hi
    refine ⟨π s, ?_, ?_⟩
    · rw [IsRoot.def, eval_map_apply, hs1.eq_zero, map_zero]
    · rw [IsRoot.def, hasseDeriv_map, eval_map_apply, hs2.eq_zero, map_zero]

private lemma choose_pow_eq_zero {𝔽 : Type*} [Field 𝔽] {p : ℕ} [CharP 𝔽 p]
    (hp : p.Prime) (k i : ℕ) (hi1 : 1 ≤ i) (hi2 : i < p ^ k) :
    ((p ^ k).choose i : 𝔽) = 0 := by
  have : Fact p.Prime := ⟨hp⟩
  have hpow : (X + 1 : 𝔽[X]) ^ (p ^ k) = X ^ (p ^ k) + 1 := by
    rw [add_pow_char_pow, one_pow]
  have hcoeff := congr_arg (fun q : 𝔽[X] => q.coeff i) hpow
  rw [coeff_X_add_one_pow, coeff_add, coeff_X_pow, coeff_one] at hcoeff
  have hi0 : i ≠ 0 := by omega
  simpa [hi2.ne, hi0] using hcoeff

private lemma choose_two_mul_pow_eq_zero {𝔽 : Type*} [Field 𝔽] {p : ℕ} [CharP 𝔽 p]
    (hp : p.Prime) (k i : ℕ) (hi1 : 1 ≤ i) (hi2 : i < 2 * p ^ k) (hine : i ≠ p ^ k) :
    ((2 * p ^ k).choose i : 𝔽) = 0 := by
  have : Fact p.Prime := ⟨hp⟩
  have hpow : (X + 1 : 𝔽[X]) ^ (2 * p ^ k) = X ^ (2 * p ^ k) + C 2 * X ^ (p ^ k) + 1 := by
    rw [mul_comm 2 (p ^ k), pow_mul, add_pow_char_pow, one_pow, pow_mul, map_ofNat]
    ring
  have hcoeff := congr_arg (fun q : 𝔽[X] => q.coeff i) hpow
  rw [coeff_X_add_one_pow, coeff_add, coeff_add, coeff_X_pow, coeff_C_mul, coeff_X_pow,
    coeff_one] at hcoeff
  have hi0 : i ≠ 0 := by omega
  simpa [hi2.ne, hine, hi0] using hcoeff

private lemma choose_two_mul_pow_self {𝔽 : Type*} [Field 𝔽] {p : ℕ} [CharP 𝔽 p]
    (hp : p.Prime) (k : ℕ) :
    ((2 * p ^ k).choose (p ^ k) : 𝔽) = 2 := by
  have : Fact p.Prime := ⟨hp⟩
  have hpk : 1 ≤ p ^ k := Nat.one_le_pow k p hp.pos
  have hpow : (X + 1 : 𝔽[X]) ^ (2 * p ^ k) = X ^ (2 * p ^ k) + C 2 * X ^ (p ^ k) + 1 := by
    rw [mul_comm 2 (p ^ k), pow_mul, add_pow_char_pow, one_pow, pow_mul, map_ofNat]
    ring
  have hcoeff := congr_arg (fun q : 𝔽[X] => q.coeff (p ^ k)) hpow
  rw [coeff_X_add_one_pow, coeff_add, coeff_add, coeff_X_pow, coeff_C_mul, coeff_X_pow,
    coeff_one] at hcoeff
  have hne1 : p ^ k ≠ 2 * p ^ k := by omega
  simpa [hne1, hp.ne_zero] using hcoeff

private lemma false_of_residue_prime_power {𝔽 : Type*} [Field 𝔽] {p : ℕ} [CharP 𝔽 p]
    (hp : p.Prime) (k : ℕ) {Q : 𝔽[X]}
    (hQm : Q.Monic) (hQd : Q.natDegree = p ^ k) (hQ0 : Q.IsRoot 0) (hQ1 : Q.IsRoot 1)
    (hQCA : ∀ i < p ^ k, ∃ s : 𝔽, Q.IsRoot s ∧ (Q.hasseDeriv i).IsRoot s) :
    False := by
  have hpk : 1 ≤ p ^ k := Nat.one_le_pow k p hp.pos
  have hind : ∀ m i, p ^ k - i ≤ m → 1 ≤ i → i < p ^ k → Q.coeff i = 0 := by
    intro m
    induction m with
    | zero =>
      intro i hm _ hi2
      omega
    | succ m ih =>
      intro i hm hi1 hi2
      have hD : Q.hasseDeriv i = C (Q.coeff i) := by
        ext n
        rw [hasseDeriv_coeff, coeff_C]
        split_ifs with hn
        · subst hn
          simp
        · by_cases hgt : p ^ k < n + i
          · rw [coeff_eq_zero_of_natDegree_lt (by omega), mul_zero]
          · by_cases heq : n + i = p ^ k
            · rw [heq, choose_pow_eq_zero hp k i hi1 hi2, zero_mul]
            · rw [ih (n + i) (by omega) (by omega) (by omega), mul_zero]
      obtain ⟨s, _, hsD⟩ := hQCA i hi2
      rw [IsRoot.def, hD, eval_C] at hsD
      exact hsD
  have hQeq : Q = X ^ (p ^ k) := by
    ext n
    rw [coeff_X_pow]
    split_ifs with hn
    · subst hn
      rw [← hQd, ← leadingCoeff, hQm.leadingCoeff]
    · by_cases h0 : n = 0
      · subst h0
        rw [coeff_zero_eq_eval_zero, hQ0.eq_zero]
      · by_cases hlt : n < p ^ k
        · exact hind (p ^ k - n) n le_rfl (by omega) hlt
        · exact coeff_eq_zero_of_natDegree_lt (by omega)
  rw [IsRoot.def, hQeq, eval_pow, eval_X, one_pow] at hQ1
  exact one_ne_zero hQ1

private lemma false_of_residue_double_prime_power {𝔽 : Type*} [Field 𝔽] {p : ℕ} [CharP 𝔽 p]
    (hp : p.Prime) (k : ℕ) {Q : 𝔽[X]}
    (hQm : Q.Monic) (hQd : Q.natDegree = 2 * p ^ k) (hQ0 : Q.IsRoot 0) (hQ1 : Q.IsRoot 1)
    (hQCA : ∀ i < 2 * p ^ k, ∃ s : 𝔽, Q.IsRoot s ∧ (Q.hasseDeriv i).IsRoot s) :
    False := by
  have hpk : 1 ≤ p ^ k := Nat.one_le_pow k p hp.pos
  have hind : ∀ m i, 2 * p ^ k - i ≤ m → 1 ≤ i → i < 2 * p ^ k → i ≠ p ^ k → Q.coeff i = 0 := by
    intro m
    induction m with
    | zero =>
      intro i hm _ hi2 _
      omega
    | succ m ih =>
      intro i hm hi1 hi2 hine
      have hD : Q.hasseDeriv i = C (Q.coeff i) := by
        ext n
        rw [hasseDeriv_coeff, coeff_C]
        split_ifs with hn
        · subst hn
          simp
        · by_cases hgt : 2 * p ^ k < n + i
          · rw [coeff_eq_zero_of_natDegree_lt (by omega), mul_zero]
          · by_cases heq2 : n + i = 2 * p ^ k
            · rw [heq2, choose_two_mul_pow_eq_zero hp k i hi1 hi2 hine, zero_mul]
            · by_cases heq1 : n + i = p ^ k
              · rw [heq1, choose_pow_eq_zero hp k i hi1 (by omega), zero_mul]
              · rw [ih (n + i) (by omega) (by omega) (by omega) heq1, mul_zero]
      obtain ⟨s, _, hsD⟩ := hQCA i hi2
      rw [IsRoot.def, hD, eval_C] at hsD
      exact hsD
  have hcoeff2 : Q.coeff (2 * p ^ k) = 1 := by
    rw [← hQd, ← leadingCoeff, hQm.leadingCoeff]
  have hQform : Q = X ^ (2 * p ^ k) + C (Q.coeff (p ^ k)) * X ^ (p ^ k) := by
    ext n
    rw [coeff_add, coeff_X_pow, coeff_C_mul, coeff_X_pow]
    by_cases h2 : n = 2 * p ^ k
    · subst h2
      have hne : 2 * p ^ k ≠ p ^ k := by omega
      simp [hne, hcoeff2]
    · by_cases h1 : n = p ^ k
      · subst h1
        have hne : p ^ k ≠ 2 * p ^ k := by omega
        simp [hne]
      · simp only [h2, h1, ↓reduceIte, mul_zero, add_zero]
        by_cases h0 : n = 0
        · subst h0
          rw [coeff_zero_eq_eval_zero, hQ0.eq_zero]
        · by_cases hlt : n < 2 * p ^ k
          · exact hind (2 * p ^ k - n) n le_rfl (by omega) hlt h1
          · exact coeff_eq_zero_of_natDegree_lt (by omega)
  have hmid : Q.coeff (p ^ k) = -1 := by
    have h1 := hQ1.eq_zero
    rw [hQform, eval_add, eval_mul, eval_C, eval_pow, eval_pow, eval_X, one_pow, one_pow,
      mul_one] at h1
    exact eq_neg_of_add_eq_zero_right h1
  have hQeq : Q = X ^ (2 * p ^ k) - X ^ (p ^ k) := by
    rw [hQform, hmid, map_neg, map_one, neg_mul, one_mul, sub_eq_add_neg]
  have hDmid : Q.hasseDeriv (p ^ k) = C 2 * X ^ (p ^ k) - 1 := by
    ext n
    rw [hasseDeriv_coeff, coeff_sub, coeff_C_mul, coeff_X_pow, coeff_one]
    by_cases h0 : n = 0
    · subst h0
      have hne : (0 : ℕ) ≠ p ^ k := by omega
      simp [hne, hmid]
    · by_cases h1 : n = p ^ k
      · subst h1
        have hadd : p ^ k + p ^ k = 2 * p ^ k := by omega
        rw [hadd, choose_two_mul_pow_self hp k, hcoeff2]
        simp [hp.ne_zero]
      · simp only [h1, h0, ↓reduceIte, mul_zero, sub_zero]
        have hq : Q.coeff (n + p ^ k) = 0 := by
          rw [hQeq, coeff_sub, coeff_X_pow, coeff_X_pow]
          have hne2 : n + p ^ k ≠ 2 * p ^ k := by omega
          simp [hne2, h0]
        rw [hq, mul_zero]
  obtain ⟨s, hsQ, hsD⟩ := hQCA (p ^ k) (by omega)
  rw [IsRoot.def, hQeq, eval_sub, eval_pow, eval_pow, eval_X] at hsQ
  rw [IsRoot.def, hDmid, eval_sub, eval_mul, eval_C, eval_pow, eval_X, eval_one] at hsD
  have hfac : s ^ (p ^ k) * (s ^ (p ^ k) - 1) = 0 := by
    have h2pow : s ^ (2 * p ^ k) = s ^ (p ^ k) * s ^ (p ^ k) := by
      rw [two_mul, pow_add]
    rw [mul_sub, mul_one, ← h2pow]
    exact hsQ
  rcases mul_eq_zero.mp hfac with hs0 | hs1
  · rw [hs0, mul_zero, zero_sub] at hsD
    exact neg_ne_zero.mpr one_ne_zero hsD
  · rw [sub_eq_zero.mp hs1, mul_one] at hsD
    have : (1 : 𝔽) = 0 := by linear_combination hsD
    exact one_ne_zero this

private lemma exists_residue_poly_of_casas_alvero {K : Type*} [Field K] [CharZero K]
    {P : K[X]} (hP : P.Monic) (hdpos : 0 < P.natDegree) (hP' : HasPalCasasPrimeProp P)
    (p : ℕ) (hp : p.Prime)
    (hnot : ¬ ∃ α : K, P = (X - C α) ^ P.natDegree) :
    ∃ (V : ValuationSubring (AlgebraicClosure K)) (_ : CharP (IsLocalRing.ResidueField V) p)
      (Q : (IsLocalRing.ResidueField V)[X]),
      Q.Monic ∧ Q.natDegree = P.natDegree ∧ Q.IsRoot 0 ∧ Q.IsRoot 1 ∧
        ∀ i < P.natDegree, ∃ s : IsLocalRing.ResidueField V, Q.IsRoot s ∧ (Q.hasseDeriv i).IsRoot s := by
  have hnotM : ¬ ∃ α : AlgebraicClosure K,
      P.map (algebraMap K (AlgebraicClosure K)) = (X - C α) ^ P.natDegree :=
    fun h => hnot (exists_X_sub_C_pow_of_map (algebraMap K (AlgebraicClosure K)) hdpos h)
  have hPM_monic : (P.map (algebraMap K (AlgebraicClosure K))).Monic := hP.map _
  have hPM_deg : (P.map (algebraMap K (AlgebraicClosure K))).natDegree = P.natDegree :=
    hP.natDegree_map _
  have : CharZero (AlgebraicClosure K) :=
    charZero_of_injective_algebraMap (algebraMap K (AlgebraicClosure K)).injective
  have hPM_CA : ∀ i < (P.map (algebraMap K (AlgebraicClosure K))).natDegree,
      ∃ r : AlgebraicClosure K,
        (P.map (algebraMap K (AlgebraicClosure K))).IsRoot r ∧
        ((P.map (algebraMap K (AlgebraicClosure K))).hasseDeriv i).IsRoot r := by
    intro i hi
    have hnc := hP' i (Finset.mem_range.mpr (hPM_deg ▸ hi))
    rw [Polynomial.isCoprime_iff_aeval_ne_zero_of_isAlgClosed K (AlgebraicClosure K)] at hnc
    push Not at hnc
    obtain ⟨r, hr1, hr2⟩ := hnc
    refine ⟨r, ?_, ?_⟩
    · rw [IsRoot.def, eval_map_algebraMap]
      exact hr1
    · rw [IsRoot.def, hasseDeriv_map, eval_map_algebraMap]
      exact hr2
  obtain ⟨V, hchar⟩ := exists_valuationSubring_charP (AlgebraicClosure K) p hp
  obtain ⟨Q, hQm, hQd, hQ0, hQ1, hQCA⟩ :=
    exists_residue_poly V hPM_monic (hPM_deg.symm ▸ hdpos) hPM_CA (by simpa [hPM_deg] using hnotM)
  exact ⟨V, hchar, Q, hQm, hQd.trans hPM_deg, hQ0, hQ1, fun i hi => hQCA i (hPM_deg.symm ▸ hi)⟩

end helpers

section conjecture

variable [CharZero K] (P : K[X]) (hP : Monic P)
include hP

theorem casas_alvero.prime_power (p k : ℕ) (hp : p.Prime) (hd : P.natDegree = p^k)
    (hP' : HasPalCasasPrimeProp P) : ∃ α : K, P = (X - C α) ^ P.natDegree := by
  by_contra hnot
  have hdpos : 0 < P.natDegree := hd ▸ pow_pos hp.pos k
  obtain ⟨V, hchar, Q, hQm, hQd, hQ0, hQ1, hQCA⟩ :=
    exists_residue_poly_of_casas_alvero hP hdpos hP' p hp hnot
  exact false_of_residue_prime_power hp k hQm (hQd.trans hd) hQ0 hQ1
    (fun i hi => hQCA i (hd.symm ▸ hi))

theorem casas_alvero.double_prime_power (p k : ℕ) (hp : p.Prime) (hd : P.natDegree = 2 * p^k)
    (hP' : HasPalCasasPrimeProp P) : ∃ α : K, P = (X - C α) ^ P.natDegree := by
  by_contra hnot
  have hdpos : 0 < P.natDegree := hd ▸ Nat.mul_pos (by norm_num) (pow_pos hp.pos k)
  obtain ⟨V, hchar, Q, hQm, hQd, hQ0, hQ1, hQCA⟩ :=
    exists_residue_poly_of_casas_alvero hP hdpos hP' p hp hnot
  exact false_of_residue_double_prime_power hp k hQm (hQd.trans hd) hQ0 hQ1
    (fun i hi => hQCA i (hd.symm ▸ hi))

end conjecture

end PalCasasPrime
