/-
Alp Albayrak · Apache-2.0
https://github.com/alpalbayrak91-boop/gaschutz-non-inner-automorphism-palomar/blob/cd2e1b10951332cc0f533d8eee903f7e3f3f5f07/Solution.lean
Modified by RECUR for Lean 4.36. Use a distinct namespace and the Lean 4.36 set-like order lemma.
-/
module

public import Mathlib.GroupTheory.PGroup
public import Mathlib.GroupTheory.Sylow
public import Mathlib.GroupTheory.SpecificGroups.Cyclic
public import Mathlib.GroupTheory.Index
public import Mathlib.GroupTheory.QuotientGroup.Basic
public import Mathlib.GroupTheory.OrderOfElement

@[expose] public section

namespace PalGaschutz

def HasNonInnerAut (G : Type*) [Group G] : Prop :=
  ∃ φ : MulAut G, φ ∉ (MulAut.conj (G := G)).range

section GaschutzHelpers

open scoped Pointwise

variable {p : ℕ} {G : Type*} [Group G]

private local instance instCommGroupCenter (H : Type*) [Group H] : CommGroup (Subgroup.center H) where
  mul_comm a b := by
    ext
    exact (Subgroup.mem_center_iff.mp a.2 b.1).symm

private lemma not_prime_dvd_factorial_of_lt (hp : p.Prime) :
    ∀ m : ℕ, m < p → ¬ p ∣ m.factorial
  | 0, _, hd => hp.not_dvd_one hd
  | m + 1, hm, hd => by
    rw [Nat.factorial_succ] at hd
    rcases hp.dvd_mul.mp hd with h1 | h2
    · have hle := Nat.le_of_dvd (Nat.succ_pos m) h1
      omega
    · exact not_prime_dvd_factorial_of_lt hp m (by omega) h2

/-- Every nontrivial finite p-group has a normal subgroup of index p. -/
private lemma exists_normal_index_prime (hp : p.Prime) [Finite G]
    (hG : IsPGroup p G) (hcard : 1 < Nat.card G) :
    ∃ M : Subgroup G, M.Normal ∧ M.index = p := by
  classical
  have : Fact p.Prime := ⟨hp⟩
  obtain ⟨n, hn⟩ := IsPGroup.iff_card.mp hG
  have hn_pos : 1 ≤ n := by
    by_contra h0
    have hn0 : n = 0 := by omega
    subst hn0
    rw [pow_zero] at hn
    omega
  have hdvd : p ^ (n - 1) ∣ Nat.card G := by
    rw [hn]
    exact Nat.pow_dvd_pow p (Nat.sub_le n 1)
  obtain ⟨M, hMcard⟩ := Sylow.exists_subgroup_card_pow_prime p (G := G) (n := n - 1) hdvd
  have hMidx : M.index = p := by
    have hmul := M.index_mul_card
    have h1 : M.index * p ^ (n - 1) = p ^ n := by
      rw [← hMcard, hmul, hn]
    have h2 : p ^ n = p * p ^ (n - 1) := by
      conv_lhs => rw [← Nat.sub_add_cancel hn_pos, pow_succ']
    rw [h2] at h1
    exact Nat.eq_of_mul_eq_mul_right (pow_pos hp.pos _) h1
  let φ : G →* Equiv.Perm (G ⧸ M) := MulAction.toPermHom G (G ⧸ M)
  have hker_le : φ.ker ≤ M := by
    intro g hg
    have h1 : φ g (QuotientGroup.mk (1 : G)) = QuotientGroup.mk (1 : G) := by
      rw [MonoidHom.mem_ker.mp hg]; rfl
    change QuotientGroup.mk (g * 1) = QuotientGroup.mk (1 : G) at h1
    rw [mul_one] at h1
    have h2 := QuotientGroup.eq.mp h1
    simpa using h2
  have hrange_pgroup : IsPGroup p φ.range :=
    hG.of_surjective φ.rangeRestrict φ.rangeRestrict_surjective
  obtain ⟨k, hk⟩ := IsPGroup.iff_card.mp hrange_pgroup
  have hdvd_fact : p ^ k ∣ p.factorial := by
    rw [← hk]
    have h1 : Nat.card φ.range ∣ Nat.card (Equiv.Perm (G ⧸ M)) :=
      Subgroup.card_subgroup_dvd_card φ.range
    have : Fintype (G ⧸ M) := Fintype.ofFinite (G ⧸ M)
    have h2 : Nat.card (Equiv.Perm (G ⧸ M)) = (Nat.card (G ⧸ M)).factorial := by
      rw [Nat.card_eq_fintype_card, Nat.card_eq_fintype_card, Fintype.card_perm]
    rw [h2, ← Subgroup.index_eq_card, hMidx] at h1
    exact h1
  have hk_le : k ≤ 1 := by
    by_contra hk2
    have h2k : 2 ≤ k := by omega
    have hp2 : p ^ 2 ∣ p.factorial := (Nat.pow_dvd_pow p h2k).trans hdvd_fact
    rw [sq, ← Nat.mul_factorial_pred hp.ne_zero] at hp2
    have hdvd_pred : p ∣ (p - 1).factorial :=
      (Nat.mul_dvd_mul_iff_left hp.pos).mp hp2
    exact not_prime_dvd_factorial_of_lt hp (p - 1) (Nat.sub_lt hp.pos Nat.one_pos) hdvd_pred
  have hker_idx_le : φ.ker.index ≤ p := by
    have h1 : φ.ker.index = Nat.card φ.range := by
      rw [Subgroup.index_eq_card]
      exact Nat.card_congr (QuotientGroup.quotientKerEquivRange φ).toEquiv
    rw [h1, hk]
    calc p ^ k ≤ p ^ 1 := Nat.pow_le_pow_right hp.pos hk_le
      _ = p := pow_one p
  have hker_eq : φ.ker = M := by
    apply le_antisymm hker_le
    have hmul := Subgroup.relIndex_mul_index hker_le
    rw [hMidx] at hmul
    have hker_idx_pos : 0 < φ.ker.index := by
      rw [Subgroup.index_eq_card]
      exact Nat.card_pos
    have hrel_pos : 0 < φ.ker.relIndex M := by
      by_contra h0
      have h0' : φ.ker.relIndex M = 0 := by omega
      rw [h0', zero_mul] at hmul
      omega
    have hrel_eq : φ.ker.relIndex M = 1 := by
      have hp_pos : 0 < p := hp.pos
      nlinarith
    exact Subgroup.relIndex_eq_one.mp hrel_eq
  refine ⟨M, ?_, hMidx⟩
  rw [← hker_eq]
  infer_instance

/-- Every proper subgroup of a finite p-group is contained in a normal subgroup of index p. -/
private lemma exists_normal_index_prime_ge (hp : p.Prime) :
    ∀ n : ℕ, ∀ (G : Type*) [Group G] [Finite G],
      Nat.card G = n → IsPGroup p G →
      ∀ H : Subgroup G, H < ⊤ → ∃ M : Subgroup G, M.Normal ∧ M.index = p ∧ H ≤ M := by
  intro n
  induction n using Nat.strong_induction_on with
  | ind n ih =>
    intro G _ _ hcard hG H hHlt
    have : Fact p.Prime := ⟨hp⟩
    have hG_nontriv : Nontrivial G := by
      obtain ⟨g, _, hgH⟩ := IsConcreteLE.exists_of_lt hHlt
      exact ⟨⟨g, 1, fun h => hgH (h ▸ H.one_mem)⟩⟩
    have hZ_gt : ⊥ < Subgroup.center G := hG.bot_lt_center
    have hlift : ∀ K : Subgroup G, Subgroup.center G ≤ K → K < ⊤ →
        ∃ M : Subgroup G, M.Normal ∧ M.index = p ∧ K ≤ M := by
      intro K hZK hKlt
      let q := QuotientGroup.mk' (Subgroup.center G)
      have hq_surj : Function.Surjective q := QuotientGroup.mk'_surjective _
      have hQ_pgroup : IsPGroup p (G ⧸ Subgroup.center G) := hG.of_surjective q hq_surj
      have hZ_card_gt : 1 < Nat.card (Subgroup.center G) := by
        obtain ⟨z, hz, hz1⟩ := IsConcreteLE.exists_of_lt hZ_gt
        have : Nontrivial (Subgroup.center G) :=
          ⟨⟨⟨z, hz⟩, 1, fun h => hz1 (congrArg Subtype.val h)⟩⟩
        exact Finite.one_lt_card
      have hQ_card_lt : Nat.card (G ⧸ Subgroup.center G) < n := by
        rw [← hcard, ← Subgroup.index_eq_card]
        have hmul := (Subgroup.center G).index_mul_card
        have hidx_pos : 0 < (Subgroup.center G).index := by
          rw [Subgroup.index_eq_card]; exact Nat.card_pos
        nlinarith
      have hK'_lt : K.map q < ⊤ := by
        refine lt_of_le_of_ne le_top ?_
        intro htop
        apply hKlt.ne
        rw [eq_top_iff]
        intro g _
        have hmem : q g ∈ K.map q := by rw [htop]; trivial
        obtain ⟨k, hk, hqk⟩ := hmem
        have hdiff : k⁻¹ * g ∈ Subgroup.center G := by
          have : q (k⁻¹ * g) = 1 := by rw [map_mul, map_inv, hqk, inv_mul_cancel]
          exact (QuotientGroup.eq_one_iff _).mp this
        have : g = k * (k⁻¹ * g) := by group
        rw [this]
        exact K.mul_mem hk (hZK hdiff)
      obtain ⟨M', hM'norm, hM'idx, hK'le⟩ :=
        ih (Nat.card (G ⧸ Subgroup.center G)) hQ_card_lt (G ⧸ Subgroup.center G) rfl hQ_pgroup
          (K.map q) hK'_lt
      refine ⟨M'.comap q, Subgroup.Normal.comap hM'norm q, ?_, ?_⟩
      · rw [Subgroup.index_comap_of_surjective M' hq_surj, hM'idx]
      · intro k hk
        exact hK'le ⟨k, hk, rfl⟩
    by_cases hZH : Subgroup.center G ≤ H
    · exact hlift H hZH hHlt
    · by_cases hHZ_top : H ⊔ Subgroup.center G = ⊤
      · have hHnorm : H.Normal := by
          constructor
          intro h hh g
          have hg : g ∈ H ⊔ Subgroup.center G := by rw [hHZ_top]; trivial
          have hconj : ∀ x ∈ H ⊔ Subgroup.center G, ∀ h' ∈ H, x * h' * x⁻¹ ∈ H ∧ x⁻¹ * h' * x ∈ H := by
            intro x hx
            rw [Subgroup.sup_eq_closure] at hx
            refine Subgroup.closure_induction (p := fun x _ => ∀ h' ∈ H, x * h' * x⁻¹ ∈ H ∧ x⁻¹ * h' * x ∈ H)
              ?_ ?_ ?_ ?_ hx
            · intro x hx h' hh'
              rcases hx with hxH | hxZ
              · exact ⟨H.mul_mem (H.mul_mem hxH hh') (H.inv_mem hxH),
                  H.mul_mem (H.mul_mem (H.inv_mem hxH) hh') hxH⟩
              · have hcomm : x * h' = h' * x := (Subgroup.mem_center_iff.mp hxZ h').symm
                have hcomm2 : x⁻¹ * h' = h' * x⁻¹ := (Subgroup.mem_center_iff.mp ((Subgroup.center G).inv_mem hxZ) h').symm
                exact ⟨by simpa [hcomm] using hh', by simpa [hcomm2] using hh'⟩
            · intro h' hh'; exact ⟨by simpa using hh', by simpa using hh'⟩
            · intro x y _ _ ihx ihy h' hh'
              constructor
              · have : x * y * h' * (x * y)⁻¹ = x * (y * h' * y⁻¹) * x⁻¹ := by group
                rw [this]; exact (ihx _ (ihy h' hh').1).1
              · have : (x * y)⁻¹ * h' * (x * y) = y⁻¹ * (x⁻¹ * h' * x) * y := by group
                rw [this]; exact (ihy _ (ihx h' hh').2).2
            · intro x _ ihx h' hh'
              exact ⟨by simpa using (ihx h' hh').2, by simpa using (ihx h' hh').1⟩
          exact (hconj g hg h hh).1
        let qH := QuotientGroup.mk' H
        have hqH_surj : Function.Surjective qH := QuotientGroup.mk'_surjective H
        have hQH_pgroup : IsPGroup p (G ⧸ H) := hG.of_surjective qH hqH_surj
        have hQH_card_gt : 1 < Nat.card (G ⧸ H) := by
          obtain ⟨g, _, hgH⟩ := IsConcreteLE.exists_of_lt hHlt
          have : Nontrivial (G ⧸ H) :=
            ⟨⟨qH g, 1, fun h => hgH ((QuotientGroup.eq_one_iff g).mp h)⟩⟩
          exact Finite.one_lt_card
        obtain ⟨M', hM'norm, hM'idx⟩ := exists_normal_index_prime hp hQH_pgroup hQH_card_gt
        refine ⟨M'.comap qH, Subgroup.Normal.comap hM'norm qH, ?_, ?_⟩
        · rw [Subgroup.index_comap_of_surjective M' hqH_surj, hM'idx]
        · intro h hh
          change qH h ∈ M'
          have : qH h = 1 := (QuotientGroup.eq_one_iff h).mpr hh
          rw [this]
          exact M'.one_mem
      · have hHZ_lt : H ⊔ Subgroup.center G < ⊤ := lt_of_le_of_ne le_top hHZ_top
        obtain ⟨M, hMn, hMi, hle⟩ := hlift (H ⊔ Subgroup.center G) le_sup_right hHZ_lt
        exact ⟨M, hMn, hMi, le_sup_left.trans hle⟩

private lemma pow_mem_of_index_prime [Finite G]
    (M : Subgroup G) [M.Normal] (hidx : M.index = p) (x : G) :
    x ^ p ∈ M := by
  have hcard : Nat.card (G ⧸ M) = p := by
    rw [← Subgroup.index_eq_card, hidx]
  have hdvd : orderOf (QuotientGroup.mk x : G ⧸ M) ∣ p := by
    rw [← hcard]
    exact orderOf_dvd_natCard _
  have hpow : (QuotientGroup.mk x : G ⧸ M) ^ p = 1 :=
    orderOf_dvd_iff_pow_eq_one.mp hdvd
  rwa [← QuotientGroup.mk_pow, QuotientGroup.eq_one_iff] at hpow

private lemma orderOf_mk_of_index_prime (hp : p.Prime) [Finite G]
    (M : Subgroup G) [M.Normal] (hidx : M.index = p) {x : G} (hx : x ∉ M) :
    orderOf (QuotientGroup.mk x : G ⧸ M) = p := by
  have hcard : Nat.card (G ⧸ M) = p := by
    rw [← Subgroup.index_eq_card, hidx]
  have hdvd : orderOf (QuotientGroup.mk x : G ⧸ M) ∣ p := by
    rw [← hcard]
    exact orderOf_dvd_natCard _
  rcases hp.eq_one_or_self_of_dvd _ hdvd with h1 | hp'
  · exfalso
    rw [orderOf_eq_one_iff, QuotientGroup.eq_one_iff] at h1
    exact hx h1
  · exact hp'

private lemma existsUnique_mul_pow_of_index_prime (hp : p.Prime) [Finite G]
    (M : Subgroup G) [M.Normal] (hidx : M.index = p) {x : G} (hx : x ∉ M) (g : G) :
    ∃! p_pair : M × Fin p, g = (p_pair.1 : G) * x ^ (p_pair.2 : ℕ) := by
  have hord : orderOf (QuotientGroup.mk x : G ⧸ M) = p :=
    orderOf_mk_of_index_prime hp M hidx hx
  have hcard : Nat.card (G ⧸ M) = p := by
    rw [← Subgroup.index_eq_card, hidx]
  have hztop : Subgroup.zpowers (QuotientGroup.mk x : G ⧸ M) = ⊤ := by
    apply Subgroup.eq_top_of_card_eq
    rw [Nat.card_zpowers, hord, hcard]
  have hmem : (QuotientGroup.mk g : G ⧸ M) ∈ Subgroup.zpowers (QuotientGroup.mk x : G ⧸ M) := by
    rw [hztop]; trivial
  obtain ⟨k, hk⟩ := Subgroup.mem_zpowers_iff.mp hmem
  let i : ℕ := (k % (p : ℤ)).toNat
  have hi_lt : i < p := by
    have h0 : 0 ≤ k % (p : ℤ) := Int.emod_nonneg k (Nat.cast_ne_zero.mpr hp.ne_zero)
    have hlt : k % (p : ℤ) < (p : ℤ) := Int.emod_lt_of_pos k (Nat.cast_pos.mpr hp.pos)
    omega
  have hk_eq : (QuotientGroup.mk x : G ⧸ M) ^ i = QuotientGroup.mk g := by
    have hpow : (QuotientGroup.mk x : G ⧸ M) ^ (k % (p : ℤ)) = (QuotientGroup.mk x : G ⧸ M) ^ k := by
      rw [← hord, zpow_mod_orderOf]
    rw [← hk, ← hpow]
    have hi_cast : (i : ℤ) = k % (p : ℤ) :=
      Int.toNat_of_nonneg (Int.emod_nonneg k (Nat.cast_ne_zero.mpr hp.ne_zero))
    rw [← hi_cast, zpow_natCast]
  have hm_mem : g * (x ^ i)⁻¹ ∈ M := by
    rw [← QuotientGroup.eq_one_iff, QuotientGroup.mk_mul, QuotientGroup.mk_inv,
        QuotientGroup.mk_pow, hk_eq, mul_inv_cancel]
  refine ⟨(⟨g * (x ^ i)⁻¹, hm_mem⟩, ⟨i, hi_lt⟩), ?_, ?_⟩
  · simp [mul_assoc]
  · rintro ⟨m, j⟩ hgj
    have hq : (QuotientGroup.mk x : G ⧸ M) ^ (j : ℕ) = (QuotientGroup.mk x : G ⧸ M) ^ i := by
      have h1 : QuotientGroup.mk g = (QuotientGroup.mk x : G ⧸ M) ^ (j : ℕ) := by
        rw [hgj, QuotientGroup.mk_mul, QuotientGroup.mk_pow]
        have hm1 : (QuotientGroup.mk (m : G) : G ⧸ M) = 1 :=
          (QuotientGroup.eq_one_iff (m : G)).mpr m.2
        rw [hm1, one_mul]
      rw [← h1, hk_eq]
    have hj_eq : (j : ℕ) = i := by
      by_contra hne
      rcases lt_or_gt_of_ne hne with hlt | hgt
      · have hpow1 : (QuotientGroup.mk x : G ⧸ M) ^ (i - (j : ℕ)) = 1 := by
          have : (QuotientGroup.mk x : G ⧸ M) ^ (j : ℕ) *
              (QuotientGroup.mk x : G ⧸ M) ^ (i - (j : ℕ)) =
              (QuotientGroup.mk x : G ⧸ M) ^ (j : ℕ) * 1 := by
            rw [← pow_add, Nat.add_sub_of_le hlt.le, mul_one, hq]
          exact mul_left_cancel this
        have hdvd := orderOf_dvd_iff_pow_eq_one.mpr hpow1
        rw [hord] at hdvd
        have hle := Nat.le_of_dvd (Nat.sub_pos_of_lt hlt) hdvd
        omega
      · have hpow1 : (QuotientGroup.mk x : G ⧸ M) ^ ((j : ℕ) - i) = 1 := by
          have : (QuotientGroup.mk x : G ⧸ M) ^ i *
              (QuotientGroup.mk x : G ⧸ M) ^ ((j : ℕ) - i) =
              (QuotientGroup.mk x : G ⧸ M) ^ i * 1 := by
            rw [← pow_add, Nat.add_sub_of_le hgt.le, mul_one, ← hq]
          exact mul_left_cancel this
        have hdvd := orderOf_dvd_iff_pow_eq_one.mpr hpow1
        rw [hord] at hdvd
        have hle := Nat.le_of_dvd (Nat.sub_pos_of_lt hgt) hdvd
        have hjlt := j.2
        omega
    ext
    · have hmul : (m : G) * x ^ i = g * (x ^ i)⁻¹ * x ^ i := by
        rw [← hj_eq, ← hgj, inv_mul_cancel_right]
      exact mul_right_cancel hmul
    · exact hj_eq

/-- Extending an automorphism of a normal index-p subgroup M to G. -/
private lemma extendAut_of_index_prime (hp : p.Prime) [Finite G]
    (M : Subgroup G) [hMnorm : M.Normal] (hidx : M.index = p)
    {x y : G} (hx : x ∉ M) (hy : y ∉ M)
    (α : MulAut M)
    (hconj : ∀ m : M, (α ⟨x * (m : G) * x⁻¹, hMnorm.conj_mem _ m.2 x⟩ : G) =
      y * (α m : G) * y⁻¹)
    (hpow : y ^ p = (α ⟨x ^ p, pow_mem_of_index_prime M hidx x⟩ : G)) :
    ∃ φ : MulAut G, (∀ m : M, φ m = α m) ∧ φ x = y := by
  have hbij_x : Function.Bijective (fun q : M × Fin p => (q.1 : G) * x ^ (q.2 : ℕ)) := by
    rw [Function.bijective_iff_existsUnique]
    intro g
    obtain ⟨q, hq, huniq⟩ := existsUnique_mul_pow_of_index_prime hp M hidx hx g
    exact ⟨q, hq.symm, fun q' hq' => huniq q' hq'.symm⟩
  have hbij_y : Function.Bijective (fun q : M × Fin p => (q.1 : G) * y ^ (q.2 : ℕ)) := by
    rw [Function.bijective_iff_existsUnique]
    intro g
    obtain ⟨q, hq, huniq⟩ := existsUnique_mul_pow_of_index_prime hp M hidx hy g
    exact ⟨q, hq.symm, fun q' hq' => huniq q' hq'.symm⟩
  let ex : M × Fin p ≃ G := Equiv.ofBijective _ hbij_x
  let ey : M × Fin p ≃ G := Equiv.ofBijective _ hbij_y
  let e : G ≃ G := ex.symm.trans ((α.toEquiv.prodCongr (Equiv.refl (Fin p))).trans ey)
  have he_formula : ∀ (m : M) (i : Fin p), e ((m : G) * x ^ (i : ℕ)) = (α m : G) * y ^ (i : ℕ) := by
    intro m i
    change ey (α (ex.symm ((m : G) * x ^ (i : ℕ))).1, (ex.symm ((m : G) * x ^ (i : ℕ))).2) = _
    have h1 : ex.symm ((m : G) * x ^ (i : ℕ)) = (m, i) := ex.symm_apply_apply (m, i)
    rw [h1]
    rfl
  have hconj_pow : ∀ (k : ℕ) (m : M),
      (α ⟨x ^ k * (m : G) * (x ^ k)⁻¹, hMnorm.conj_mem _ m.2 (x ^ k)⟩ : G) =
      y ^ k * (α m : G) * (y ^ k)⁻¹ := by
    intro k
    induction k with
    | zero => intro m; simp
    | succ k ih =>
      intro m
      have h1 : x ^ (k + 1) * (m : G) * (x ^ (k + 1))⁻¹ =
          x * (x ^ k * (m : G) * (x ^ k)⁻¹) * x⁻¹ := by
        rw [pow_succ', mul_inv_rev]; group
      have h2 : (⟨x ^ (k + 1) * (m : G) * (x ^ (k + 1))⁻¹,
          hMnorm.conj_mem _ m.2 (x ^ (k + 1))⟩ : M) =
          ⟨x * (⟨x ^ k * (m : G) * (x ^ k)⁻¹, hMnorm.conj_mem _ m.2 (x ^ k)⟩ : M) * x⁻¹,
            hMnorm.conj_mem _ (hMnorm.conj_mem _ m.2 (x ^ k)) x⟩ := by
        ext; exact h1
      rw [h2, hconj, ih, pow_succ', mul_inv_rev]; group
  have hmap_mul : ∀ g₁ g₂ : G, e (g₁ * g₂) = e g₁ * e g₂ := by
    intro g₁ g₂
    obtain ⟨⟨m₁, i⟩, rfl⟩ := ex.surjective g₁
    obtain ⟨⟨m₂, j⟩, rfl⟩ := ex.surjective g₂
    change e (((m₁ : G) * x ^ (i : ℕ)) * ((m₂ : G) * x ^ (j : ℕ))) =
      e ((m₁ : G) * x ^ (i : ℕ)) * e ((m₂ : G) * x ^ (j : ℕ))
    rw [he_formula m₁ i, he_formula m₂ j]
    let m₂' : M := ⟨x ^ (i : ℕ) * (m₂ : G) * (x ^ (i : ℕ))⁻¹,
      hMnorm.conj_mem _ m₂.2 (x ^ (i : ℕ))⟩
    have hm₂' : (α m₂' : G) = y ^ (i : ℕ) * (α m₂ : G) * (y ^ (i : ℕ))⁻¹ :=
      hconj_pow (i : ℕ) m₂
    have hprod : ((m₁ : G) * x ^ (i : ℕ)) * ((m₂ : G) * x ^ (j : ℕ)) =
        ((m₁ * m₂' : M) : G) * x ^ ((i : ℕ) + (j : ℕ)) := by
      simp only [Subgroup.coe_mul, m₂', pow_add]; group
    rw [hprod]
    by_cases hij : (i : ℕ) + (j : ℕ) < p
    · rw [he_formula (m₁ * m₂') ⟨(i : ℕ) + (j : ℕ), hij⟩]
      simp only [map_mul, Subgroup.coe_mul, pow_add]
      rw [hm₂']; group
    · have hk_lt : (i : ℕ) + (j : ℕ) - p < p := by
        have hi := i.2; have hj := j.2; omega
      have hadd : (i : ℕ) + (j : ℕ) = p + ((i : ℕ) + (j : ℕ) - p) := by omega
      let xp : M := ⟨x ^ p, pow_mem_of_index_prime M hidx x⟩
      have hprod2 : ((m₁ * m₂' : M) : G) * x ^ ((i : ℕ) + (j : ℕ)) =
          ((m₁ * m₂' * xp : M) : G) * x ^ ((i : ℕ) + (j : ℕ) - p) := by
        conv_lhs => rw [hadd, pow_add]
        simp only [Subgroup.coe_mul, xp, mul_assoc]
      rw [hprod2, he_formula (m₁ * m₂' * xp) ⟨(i : ℕ) + (j : ℕ) - p, hk_lt⟩]
      simp only [map_mul, Subgroup.coe_mul]
      rw [hm₂', ← hpow]
      have hyadd : y ^ p * y ^ ((i : ℕ) + (j : ℕ) - p) = y ^ (i : ℕ) * y ^ (j : ℕ) := by
        rw [← pow_add, ← hadd, pow_add]
      calc (α m₁ : G) * (y ^ (i : ℕ) * (α m₂ : G) * (y ^ (i : ℕ))⁻¹) * y ^ p *
            y ^ ((i : ℕ) + (j : ℕ) - p)
          = (α m₁ : G) * (y ^ (i : ℕ) * (α m₂ : G) * (y ^ (i : ℕ))⁻¹) *
            (y ^ p * y ^ ((i : ℕ) + (j : ℕ) - p)) := by group
        _ = (α m₁ : G) * (y ^ (i : ℕ) * (α m₂ : G) * (y ^ (i : ℕ))⁻¹) *
            (y ^ (i : ℕ) * y ^ (j : ℕ)) := by rw [hyadd]
        _ = (α m₁ : G) * y ^ (i : ℕ) * ((α m₂ : G) * y ^ (j : ℕ)) := by group
  let φ : MulAut G := { e with map_mul' := hmap_mul }
  refine ⟨φ, ?_, ?_⟩
  · intro m
    have h := he_formula m ⟨0, hp.pos⟩
    simpa [φ] using h
  · have h := he_formula 1 ⟨1, hp.one_lt⟩
    simpa [φ] using h

/-- Conjugation by x⁻¹ on Z(M) for a normal subgroup M. -/
private noncomputable def conjInvOnCenter (M : Subgroup G) [hMnorm : M.Normal] (x : G) :
    Subgroup.center M →* Subgroup.center M where
  toFun a :=
    ⟨⟨x⁻¹ * (a : G) * x, by
        simpa using hMnorm.conj_mem _ a.1.2 x⁻¹⟩, by
      rw [Subgroup.mem_center_iff]
      intro m
      have hm' : x * (m : G) * x⁻¹ ∈ M := hMnorm.conj_mem _ m.2 x
      have hcomm := Subgroup.mem_center_iff.mp a.2 ⟨x * (m : G) * x⁻¹, hm'⟩
      have hcommG : x * (m : G) * x⁻¹ * (a : G) = (a : G) * (x * (m : G) * x⁻¹) :=
        congrArg Subtype.val hcomm
      ext
      change (m : G) * (x⁻¹ * (a : G) * x) = x⁻¹ * (a : G) * x * (m : G)
      calc (m : G) * (x⁻¹ * (a : G) * x)
          = x⁻¹ * ((x * (m : G) * x⁻¹) * (a : G)) * x := by group
        _ = x⁻¹ * ((a : G) * (x * (m : G) * x⁻¹)) * x := by rw [hcommG]
        _ = x⁻¹ * (a : G) * x * (m : G) := by group⟩
  map_one' := by ext; simp
  map_mul' a b := by
    ext
    change x⁻¹ * ((a : G) * (b : G)) * x = (x⁻¹ * (a : G) * x) * (x⁻¹ * (b : G) * x)
    group

private noncomputable def diffMap (M : Subgroup G) [M.Normal] (x : G) :
    Subgroup.center M →* Subgroup.center M where
  toFun a := conjInvOnCenter M x a * a⁻¹
  map_one' := by simp
  map_mul' a b := by
    rw [map_mul, mul_inv]
    ac_rfl

private noncomputable def normMap (p : ℕ) (M : Subgroup G) [M.Normal] (x : G) :
    Subgroup.center M →* Subgroup.center M where
  toFun a := ∏ j : Fin p, ((conjInvOnCenter M x)^[j.val]) a
  map_one' := by
    apply Finset.prod_eq_one
    intro j _
    induction j.val with
    | zero => rfl
    | succ k ih => simp [Function.iterate_succ_apply', ih]
  map_mul' a b := by
    rw [← Finset.prod_mul_distrib]
    apply Finset.prod_congr rfl
    intro j _
    induction j.val with
    | zero => rfl
    | succ k ih => simp [Function.iterate_succ_apply', ih]

private lemma conjInvOnCenter_iter_coe (M : Subgroup G) [M.Normal] (x : G)
    (k : ℕ) (a : Subgroup.center M) :
    ((((conjInvOnCenter M x)^[k]) a : Subgroup.center M) : G) = x⁻¹ ^ k * (a : G) * x ^ k := by
  induction k with
  | zero => simp
  | succ k ih =>
    rw [Function.iterate_succ_apply']
    change x⁻¹ * ((((conjInvOnCenter M x)^[k]) a : Subgroup.center M) : G) * x = _
    rw [ih, pow_succ', pow_succ]
    group

private lemma conjInvOnCenter_iter_p [Finite G] (M : Subgroup G) [M.Normal]
    (hidx : M.index = p) (x : G) (a : Subgroup.center M) :
    ((conjInvOnCenter M x)^[p]) a = a := by
  have hxp : x ^ p ∈ M := pow_mem_of_index_prime M hidx x
  have hcomm := Subgroup.mem_center_iff.mp a.2 ⟨x ^ p, hxp⟩
  have hcommG : x ^ p * (a : G) = (a : G) * x ^ p := congrArg Subtype.val hcomm
  ext
  rw [conjInvOnCenter_iter_coe, inv_pow]
  calc (x ^ p)⁻¹ * (a : G) * x ^ p = (x ^ p)⁻¹ * ((a : G) * x ^ p) := by group
    _ = (x ^ p)⁻¹ * (x ^ p * (a : G)) := by rw [← hcommG]
    _ = (a : G) := by group

private lemma conjInvOnCenter_normMap [Finite G] (M : Subgroup G) [M.Normal]
    (hidx : M.index = p) (x : G) (a : Subgroup.center M) :
    conjInvOnCenter M x (normMap p M x a) = normMap p M x a := by
  unfold normMap
  simp only [MonoidHom.coe_mk, OneHom.coe_mk, map_prod]
  cases p with
  | zero => simp
  | succ n =>
    rw [Fin.prod_univ_castSucc, Fin.prod_univ_succ]
    simp only [Fin.val_last, Fin.val_zero, Fin.val_castSucc, Fin.val_succ,
      Function.iterate_zero, id_eq]
    have hlast : conjInvOnCenter M x (((conjInvOnCenter M x)^[n]) a) = a := by
      rw [← Function.iterate_succ_apply' (conjInvOnCenter M x) n a]
      exact conjInvOnCenter_iter_p M hidx x a
    rw [hlast, mul_comm]
    congr 1
    apply Finset.prod_congr rfl
    intro j _
    exact (Function.iterate_succ_apply' (conjInvOnCenter M x) j.val a).symm

private lemma diffMap_range_le_normMap_ker [Finite G] (M : Subgroup G) [M.Normal]
    (hidx : M.index = p) (x : G) :
    (diffMap M x).range ≤ (normMap p M x).ker := by
  rintro _ ⟨a, rfl⟩
  rw [MonoidHom.mem_ker]
  change normMap p M x (conjInvOnCenter M x a * a⁻¹) = 1
  rw [map_mul, map_inv]
  have hcomm_norm : normMap p M x (conjInvOnCenter M x a) = conjInvOnCenter M x (normMap p M x a) := by
    unfold normMap
    simp only [MonoidHom.coe_mk, OneHom.coe_mk, map_prod]
    apply Finset.prod_congr rfl
    intro j _
    rw [← Function.iterate_succ_apply, Function.iterate_succ_apply']
  rw [hcomm_norm, conjInvOnCenter_normMap M hidx x a, mul_inv_cancel]

private lemma mul_pow_eq_pow_mul_norm (M : Subgroup G) [M.Normal]
    (x : G) (c : Subgroup.center M) :
    (x * (c : G)) ^ p = x ^ p * ((normMap p M x c : Subgroup.center M) : G) := by
  have hgen : ∀ k : ℕ, (x * (c : G)) ^ k =
      x ^ k * ((∏ j ∈ Finset.range k, ((conjInvOnCenter M x)^[j]) c : Subgroup.center M) : G) := by
    intro k
    induction k with
    | zero => simp
    | succ k ih =>
      rw [pow_succ, ih]
      let P : Subgroup.center M := ∏ j ∈ Finset.range k, ((conjInvOnCenter M x)^[j]) c
      have hconjP : (conjInvOnCenter M x P : G) = x⁻¹ * (P : G) * x := rfl
      have hP1 : x ^ k * (P : G) * (x * (c : G)) =
          x ^ (k + 1) * ((conjInvOnCenter M x P * c : Subgroup.center M) : G) := by
        simp only [Subgroup.coe_mul, hconjP, pow_succ]
        group
      rw [hP1]
      have hprod : conjInvOnCenter M x P * c =
          ∏ j ∈ Finset.range (k + 1), ((conjInvOnCenter M x)^[j]) c := by
        rw [Finset.prod_range_succ']
        simp only [P, map_prod, Function.iterate_zero, id_eq]
        congr 1
        apply Finset.prod_congr rfl
        intro j _
        exact (Function.iterate_succ_apply' (conjInvOnCenter M x) j c).symm
      rw [hprod]
  rw [hgen p]
  have hfin : ∏ j ∈ Finset.range p, ((conjInvOnCenter M x)^[j]) c = normMap p M x c :=
    (Fin.prod_univ_eq_prod_range (fun j => ((conjInvOnCenter M x)^[j]) c) p).symm
  rw [hfin]

private lemma natCard_lt_of_lt_subgroup {H : Type*} [Group H] [Finite H] {A B : Subgroup H}
    (hlt : A < B) : Nat.card A < Nat.card B := by
  have : Fintype A := Fintype.ofFinite A
  have : Fintype B := Fintype.ofFinite B
  rw [Nat.card_eq_fintype_card, Nat.card_eq_fintype_card]
  obtain ⟨b, hbB, hbA⟩ := IsConcreteLE.exists_of_lt hlt
  refine Fintype.card_lt_of_injective_not_surjective
    (fun a : A => (⟨a.1, hlt.le a.2⟩ : B))
    (fun a₁ a₂ h => Subtype.ext (congrArg (Subtype.val : B → H) h)) ?_
  intro hsurj
  obtain ⟨a, ha⟩ := hsurj ⟨b, hbB⟩
  have heq : (a : H) = b := congrArg Subtype.val ha
  exact hbA (heq ▸ a.2)

/-- If N_x(Z(M)) ≠ Z(G) for a normal index-p subgroup M containing Z(G),
then G admits a non-inner p-power-order automorphism fixing M (hence Z(G)) pointwise. -/
private lemma nonInner_of_norm_ne_center (hp : p.Prime) [Finite G] (hG : IsPGroup p G)
    (M : Subgroup G) [hMnorm : M.Normal] (hidx : M.index = p)
    {x : G} (hx : x ∉ M) (hZle : Subgroup.center G ≤ M)
    (hnot_surj : ∃ z ∈ Subgroup.center G, ∀ a : Subgroup.center M,
      ((normMap p M x a : Subgroup.center M) : G) ≠ z) :
    ∃ φ : MulAut G, φ ∉ (MulAut.conj (G := G)).range ∧
      (∃ k : ℕ, orderOf φ = p ^ k) ∧ (∀ z ∈ Subgroup.center G, φ z = z) := by
  have hker_iff : ∀ a : Subgroup.center M,
      a ∈ (diffMap M x).ker ↔ ((a : M) : G) ∈ Subgroup.center G := by
    intro a
    rw [MonoidHom.mem_ker]
    change conjInvOnCenter M x a * a⁻¹ = 1 ↔ _
    rw [mul_inv_eq_one]
    constructor
    · intro hfix
      have hcomm_x : (a : G) * x = x * (a : G) := by
        have h1 : x⁻¹ * (a : G) * x = (a : G) := congrArg (fun b : Subgroup.center M => (b : G)) hfix
        calc (a : G) * x = x * (x⁻¹ * (a : G) * x) := by group
          _ = x * (a : G) := by rw [h1]
      have hcomm_xpow : ∀ k : ℕ, (a : G) * x ^ k = x ^ k * (a : G) := by
        intro k; induction k with
        | zero => simp
        | succ k ih => rw [pow_succ, ← mul_assoc, ih, mul_assoc, hcomm_x, mul_assoc]
      rw [Subgroup.mem_center_iff]
      intro g
      obtain ⟨⟨m, i⟩, rfl, _⟩ := existsUnique_mul_pow_of_index_prime hp M hidx hx g
      have hcomm_m : (m : G) * (a : G) = (a : G) * (m : G) :=
        congrArg Subtype.val (Subgroup.mem_center_iff.mp a.2 m)
      calc (m : G) * x ^ (i : ℕ) * (a : G)
          = (m : G) * ((a : G) * x ^ (i : ℕ)) := by rw [mul_assoc, hcomm_xpow]
        _ = (a : G) * ((m : G) * x ^ (i : ℕ)) := by rw [← mul_assoc, hcomm_m, mul_assoc]
    · intro hZG
      ext
      change x⁻¹ * (a : G) * x = (a : G)
      have hcomm_x : x * (a : G) = (a : G) * x := Subgroup.mem_center_iff.mp hZG x
      calc x⁻¹ * (a : G) * x = x⁻¹ * ((a : G) * x) := by group
        _ = x⁻¹ * (x * (a : G)) := by rw [← hcomm_x]
        _ = (a : G) := by group
  have hnorm_le_ker : (normMap p M x).range ≤ (diffMap M x).ker := by
    rintro _ ⟨a, rfl⟩
    rw [MonoidHom.mem_ker]
    change conjInvOnCenter M x (normMap p M x a) * (normMap p M x a)⁻¹ = 1
    rw [conjInvOnCenter_normMap M hidx x a, mul_inv_cancel]
  have hnorm_lt_ker : (normMap p M x).range < (diffMap M x).ker := by
    refine lt_of_le_of_ne hnorm_le_ker ?_
    intro heq
    obtain ⟨z, hz, hnot⟩ := hnot_surj
    have hzM : z ∈ M := hZle hz
    have hzZM : (⟨z, hzM⟩ : M) ∈ Subgroup.center M := by
      rw [Subgroup.mem_center_iff]
      intro m
      ext
      exact Subgroup.mem_center_iff.mp hz (m : G)
    let z' : Subgroup.center M := ⟨⟨z, hzM⟩, hzZM⟩
    have hz'_ker : z' ∈ (diffMap M x).ker := (hker_iff z').mpr hz
    rw [← heq] at hz'_ker
    obtain ⟨a, ha⟩ := hz'_ker
    exact hnot a (congrArg (fun b : Subgroup.center M => (b : G)) ha)
  have hcard_norm_lt : Nat.card (normMap p M x).range < Nat.card (diffMap M x).ker :=
    natCard_lt_of_lt_subgroup hnorm_lt_ker
  have hfit_diff : Nat.card (diffMap M x).ker * Nat.card (diffMap M x).range =
      Nat.card (Subgroup.center M) := by
    have h1 := Subgroup.index_mul_card (diffMap M x).ker
    have h2 : (diffMap M x).ker.index = Nat.card (diffMap M x).range := by
      rw [Subgroup.index_eq_card]
      exact Nat.card_congr (QuotientGroup.quotientKerEquivRange (diffMap M x)).toEquiv
    rw [h2, mul_comm] at h1
    exact h1
  have hfit_norm : Nat.card (normMap p M x).ker * Nat.card (normMap p M x).range =
      Nat.card (Subgroup.center M) := by
    have h1 := Subgroup.index_mul_card (normMap p M x).ker
    have h2 : (normMap p M x).ker.index = Nat.card (normMap p M x).range := by
      rw [Subgroup.index_eq_card]
      exact Nat.card_congr (QuotientGroup.quotientKerEquivRange (normMap p M x)).toEquiv
    rw [h2, mul_comm] at h1
    exact h1
  have hcard_diff_lt : Nat.card (diffMap M x).range < Nat.card (normMap p M x).ker := by
    by_contra hle
    have hge : Nat.card (normMap p M x).ker ≤ Nat.card (diffMap M x).range := by omega
    have hpos_ker : 0 < Nat.card (normMap p M x).ker := Nat.card_pos
    have hlt_prod : Nat.card (normMap p M x).ker * Nat.card (normMap p M x).range <
        Nat.card (diffMap M x).ker * Nat.card (diffMap M x).range := by
      calc Nat.card (normMap p M x).ker * Nat.card (normMap p M x).range
          < Nat.card (normMap p M x).ker * Nat.card (diffMap M x).ker :=
            Nat.mul_lt_mul_of_pos_left hcard_norm_lt hpos_ker
        _ = Nat.card (diffMap M x).ker * Nat.card (normMap p M x).ker := mul_comm _ _
        _ ≤ Nat.card (diffMap M x).ker * Nat.card (diffMap M x).range :=
            Nat.mul_le_mul_left _ hge
    rw [hfit_norm, hfit_diff] at hlt_prod
    exact lt_irrefl _ hlt_prod
  have hne_sub : (diffMap M x).range ≠ (normMap p M x).ker := by
    intro heq
    rw [heq] at hcard_diff_lt
    exact lt_irrefl _ hcard_diff_lt
  have hlt_sub : (diffMap M x).range < (normMap p M x).ker :=
    lt_of_le_of_ne (diffMap_range_le_normMap_ker M hidx x) hne_sub
  obtain ⟨c, hc_ker, hc_not_diff⟩ := IsConcreteLE.exists_of_lt hlt_sub
  have hbuild : ∀ d : (normMap p M x).ker,
      ∃ φ : MulAut G, (∀ m : M, φ m = m) ∧ φ x = x * (d.1 : G) := by
    intro d
    have hy : x * (d.1 : G) ∉ M := by
      intro hmem
      have : x = (x * (d.1 : G)) * (d.1 : G)⁻¹ := by group
      rw [this] at hx
      exact hx (M.mul_mem hmem (M.inv_mem d.1.1.2))
    have hconj : ∀ m : M,
        (((1 : MulAut M) ⟨x * (m : G) * x⁻¹, hMnorm.conj_mem _ m.2 x⟩) : G) =
        (x * (d.1 : G)) * (((1 : MulAut M) m) : G) * (x * (d.1 : G))⁻¹ := by
      intro m
      simp only [MulAut.one_apply]
      have hcomm : (m : G) * (d.1 : G) = (d.1 : G) * (m : G) :=
        congrArg Subtype.val (Subgroup.mem_center_iff.mp d.1.2 m)
      calc x * (m : G) * x⁻¹ = x * ((m : G) * (d.1 : G)) * (d.1 : G)⁻¹ * x⁻¹ := by group
        _ = x * ((d.1 : G) * (m : G)) * (d.1 : G)⁻¹ * x⁻¹ := by rw [hcomm]
        _ = x * (d.1 : G) * (m : G) * (x * (d.1 : G))⁻¹ := by group
    have hpow : (x * (d.1 : G)) ^ p =
        (((1 : MulAut M) ⟨x ^ p, pow_mem_of_index_prime M hidx x⟩) : G) := by
      simp only [MulAut.one_apply]
      rw [mul_pow_eq_pow_mul_norm M x d.1, MonoidHom.mem_ker.mp d.2]
      simp
    obtain ⟨φ, hφM, hφx⟩ := extendAut_of_index_prime hp M hidx hx hy 1 hconj hpow
    exact ⟨φ, fun m => by simpa using hφM m, hφx⟩
  choose Φ hΦM hΦx using hbuild
  have hΦ_mul : ∀ d₁ d₂ : (normMap p M x).ker, Φ (d₁ * d₂) = Φ d₁ * Φ d₂ := by
    intro d₁ d₂
    ext g
    obtain ⟨⟨m, i⟩, rfl, _⟩ := existsUnique_mul_pow_of_index_prime hp M hidx hx g
    simp only [map_mul, map_pow, MulAut.mul_apply, hΦM, hΦx, Subgroup.coe_mul, mul_assoc]
  let Φhom : (normMap p M x).ker →* MulAut G :=
    { toFun := Φ
      map_one' := by
        ext g
        obtain ⟨⟨m, i⟩, rfl, _⟩ := existsUnique_mul_pow_of_index_prime hp M hidx hx g
        simp [map_mul, map_pow, hΦM, hΦx]
      map_mul' := hΦ_mul }
  let c' : (normMap p M x).ker := ⟨c, hc_ker⟩
  refine ⟨Φ c', ?_, ?_, ?_⟩
  · rintro ⟨g, hg⟩
    have hg_comm_M : ∀ m : M, g * (m : G) * g⁻¹ = m := by
      intro m
      have h1 := congrArg (fun ψ : MulAut G => ψ m) hg
      simpa [MulAut.conj_apply, hΦM c' m] using h1
    have hgM : g ∈ M := by
      by_contra hg_notM
      have hgZ : g ∈ Subgroup.center G := by
        rw [Subgroup.mem_center_iff]
        intro h
        obtain ⟨⟨m, i⟩, rfl, _⟩ := existsUnique_mul_pow_of_index_prime hp M hidx hg_notM h
        have hcomm_m : (m : G) * g = g * (m : G) := by
          have := hg_comm_M m
          calc (m : G) * g = (g * (m : G) * g⁻¹) * g := by rw [this]
            _ = g * (m : G) := by group
        have hcomm_gpow : g ^ (i : ℕ) * g = g * g ^ (i : ℕ) := by
          rw [← pow_succ, ← pow_succ']
        calc (m : G) * g ^ (i : ℕ) * g = (m : G) * (g * g ^ (i : ℕ)) := by rw [mul_assoc, hcomm_gpow]
          _ = g * ((m : G) * g ^ (i : ℕ)) := by rw [← mul_assoc, hcomm_m, mul_assoc]
      exact hg_notM (hZle hgZ)
    have hgZM : (⟨g, hgM⟩ : M) ∈ Subgroup.center M := by
      rw [Subgroup.mem_center_iff]
      intro m
      ext
      have := hg_comm_M m
      calc (m : G) * g = (g * (m : G) * g⁻¹) * g := by rw [this]
        _ = g * (m : G) := by group
    let g' : Subgroup.center M := ⟨⟨g, hgM⟩, hgZM⟩
    have hgx : g * x * g⁻¹ = x * (c : G) := by
      have h1 := congrArg (fun ψ : MulAut G => ψ x) hg
      simpa [MulAut.conj_apply, hΦx c'] using h1
    have hdiff_eq : diffMap M x g' = c := by
      ext
      change x⁻¹ * g * x * g⁻¹ = (c : G)
      calc x⁻¹ * g * x * g⁻¹ = x⁻¹ * (g * x * g⁻¹) := by group
        _ = x⁻¹ * (x * (c : G)) := by rw [hgx]
        _ = (c : G) := by group
    exact hc_not_diff ⟨g', hdiff_eq⟩
  · have hker_pgroup : IsPGroup p (normMap p M x).ker := by
      intro d
      obtain ⟨k, hk⟩ := hG (d.1 : G)
      refine ⟨k, ?_⟩
      ext
      simpa using hk
    have hdvd : orderOf (Φhom c') ∣ orderOf c' := orderOf_map_dvd Φhom c'
    obtain ⟨m, hm⟩ := hker_pgroup c'
    have hord_dvd : orderOf c' ∣ p ^ m := orderOf_dvd_iff_pow_eq_one.mpr hm
    obtain ⟨k, _, hk⟩ := (Nat.dvd_prime_pow hp).mp (hdvd.trans hord_dvd)
    exact ⟨k, hk⟩
  · intro z hz
    exact hΦM c' ⟨z, hZle hz⟩

/-- For a nontrivial finite p-group A, the p-th power map is not surjective onto A. -/
private lemma exists_not_pow_of_pgroup (hp : p.Prime) {A : Type*} [CommGroup A] [Finite A]
    (hA : IsPGroup p A) (hcard : 1 < Nat.card A) :
    ∃ w : A, ∀ a : A, a ^ p ≠ w := by
  have : Fact p.Prime := ⟨hp⟩
  obtain ⟨n, hn⟩ := IsPGroup.iff_card.mp hA
  have hn_pos : 1 ≤ n := by
    by_contra h0
    have hn0 : n = 0 := by omega
    subst hn0; rw [pow_zero] at hn; omega
  have hdvd : p ^ 1 ∣ Nat.card A := by
    rw [hn]; exact Nat.pow_dvd_pow p hn_pos
  obtain ⟨K, hKcard⟩ := Sylow.exists_subgroup_card_pow_prime p (G := A) (n := 1) hdvd
  have hK_nontriv : 1 < Nat.card K := by rw [hKcard, pow_one]; exact hp.one_lt
  have : Nontrivial K := Finite.one_lt_card_iff_nontrivial.mp hK_nontriv
  obtain ⟨a, ha1⟩ := exists_ne (1 : K)
  have hap : (a : A) ^ p = 1 := by
    have hd : orderOf a ∣ Nat.card K := orderOf_dvd_natCard a
    rw [hKcard, pow_one] at hd
    have h1 : a ^ p = 1 := orderOf_dvd_iff_pow_eq_one.mp hd
    exact congrArg Subtype.val h1
  have hnot_inj : ¬ Function.Injective (fun x : A => x ^ p) := by
    intro hinj
    have heq : (a : A) = 1 := hinj (by simp [hap])
    exact ha1 (Subtype.ext heq)
  have hnot_surj : ¬ Function.Surjective (fun x : A => x ^ p) := by
    intro hsurj
    exact hnot_inj ((Finite.injective_iff_surjective).mpr hsurj)
  rw [Function.Surjective] at hnot_surj
  push Not at hnot_surj
  exact hnot_surj

/-- Taking the p-part of an element of finite order in a group. -/
private lemma exists_p_part_pow (hp : p.Prime) {H : Type*} [Group H] [Finite H] (g : H) :
    ∃ r k : ℕ, ¬ p ∣ r ∧ orderOf (g ^ r) = p ^ k := by
  have hpos : 0 < orderOf g := orderOf_pos g
  let k := (orderOf g).factorization p
  let r := orderOf g / p ^ k
  have hdvd : p ^ k ∣ orderOf g := Nat.ordProj_dvd (orderOf g) p
  have hmul : p ^ k * r = orderOf g := Nat.mul_div_cancel' hdvd
  have hr_pos : 0 < r := Nat.pos_of_ne_zero fun hr0 => by
    rw [hr0, mul_zero] at hmul
    exact hpos.ne' hmul.symm
  have hnot_dvd : ¬ p ∣ r := by
    intro hpr
    have hpk1 : p ^ (k + 1) ∣ orderOf g := by
      rw [← hmul, pow_succ]
      exact mul_dvd_mul_left (p ^ k) hpr
    have hle : k + 1 ≤ k := (hp.pow_dvd_iff_le_factorization hpos.ne').mp hpk1
    omega
  refine ⟨r, k, hnot_dvd, ?_⟩
  rw [orderOf_pow]
  have hgcd : Nat.gcd (orderOf g) r = r := Nat.gcd_eq_right ⟨p ^ k, mul_comm (p ^ k) r ▸ hmul.symm⟩
  rw [hgcd, ← hmul, Nat.mul_div_cancel _ hr_pos]

/-- Strong induction form of Gaschütz's theorem (Schmid 1976):
every finite non-abelian p-group has a non-inner p-power-order automorphism fixing Z(G) pointwise. -/
private lemma gaschutz_strong (hp : p.Prime) :
    ∀ n : ℕ, ∀ (G : Type*) [Group G] [Finite G],
      Nat.card G = n → IsPGroup p G → (¬ ∀ a b : G, a * b = b * a) →
      ∃ φ : MulAut G, φ ∉ (MulAut.conj (G := G)).range ∧
        (∃ k : ℕ, orderOf φ = p ^ k) ∧ (∀ z ∈ Subgroup.center G, φ z = z) := by
  intro n
  induction n using Nat.strong_induction_on with
  | ind n ih =>
    intro G _ _ hcard hG hnonab
    have : Fact p.Prime := ⟨hp⟩
    have hG_nontriv : Nontrivial G := by
      by_contra hsub
      rw [not_nontrivial_iff_subsingleton] at hsub
      exact hnonab (fun a b => Subsingleton.elim _ _)
    have hcard_gt1 : 1 < Nat.card G := Finite.one_lt_card
    -- Split into Case 1 (∃ normal index-p M with ¬ Z(G) ≤ M) vs Z(G) ≤ M for all such M
    by_cases hCase1 : ∃ M : Subgroup G, M.Normal ∧ M.index = p ∧ ¬ Subgroup.center G ≤ M
    · -- CASE 1: G = M * Z(G) with M normal of index p
      obtain ⟨M, hMnorm, hMidx, hnotZ⟩ := hCase1
      have ⟨z, hzZ, hznotM⟩ : ∃ z ∈ Subgroup.center G, z ∉ M := by
        by_contra hall
        push Not at hall
        exact hnotZ hall
      have hM_pgroup : IsPGroup p M := hG.to_subgroup M
      have hM_card_lt : Nat.card M < n := by
        have hmul := M.index_mul_card
        rw [hMidx, hcard] at hmul
        have hpos : 0 < Nat.card M := Nat.card_pos
        have hp2 : 2 ≤ p := hp.two_le
        nlinarith
      have hM_nonab : ¬ ∀ a b : M, a * b = b * a := by
        intro hMab
        apply hnonab
        intro g₁ g₂
        obtain ⟨⟨m₁, i₁⟩, rfl, _⟩ := existsUnique_mul_pow_of_index_prime hp M hMidx hznotM g₁
        obtain ⟨⟨m₂, i₂⟩, rfl, _⟩ := existsUnique_mul_pow_of_index_prime hp M hMidx hznotM g₂
        have hm : (m₁ : G) * (m₂ : G) = (m₂ : G) * (m₁ : G) :=
          congrArg Subtype.val (hMab m₁ m₂)
        have hzp : ∀ (k : ℕ) (g : G), z ^ k * g = g * z ^ k := by
          intro k g
          have hzk : z ^ k ∈ Subgroup.center G := (Subgroup.center G).pow_mem hzZ k
          exact (Subgroup.mem_center_iff.mp hzk g).symm
        calc (m₁ : G) * z ^ (i₁ : ℕ) * ((m₂ : G) * z ^ (i₂ : ℕ))
            = (m₁ : G) * (z ^ (i₁ : ℕ) * (m₂ : G)) * z ^ (i₂ : ℕ) := by group
          _ = (m₁ : G) * ((m₂ : G) * z ^ (i₁ : ℕ)) * z ^ (i₂ : ℕ) := by rw [hzp]
          _ = ((m₁ : G) * (m₂ : G)) * (z ^ (i₁ : ℕ) * z ^ (i₂ : ℕ)) := by group
          _ = ((m₂ : G) * (m₁ : G)) * (z ^ (i₂ : ℕ) * z ^ (i₁ : ℕ)) := by
                rw [hm, ← pow_add, add_comm, pow_add]
          _ = (m₂ : G) * ((m₁ : G) * z ^ (i₂ : ℕ)) * z ^ (i₁ : ℕ) := by group
          _ = (m₂ : G) * z ^ (i₂ : ℕ) * ((m₁ : G) * z ^ (i₁ : ℕ)) := by
                rw [← hzp (i₂ : ℕ) (m₁ : G)]; group
      obtain ⟨ψ, hψ_not_inn, ⟨k, hψ_ord⟩, hψ_fixZ⟩ :=
        ih (Nat.card M) hM_card_lt M rfl hM_pgroup hM_nonab
      have hzp_mem : z ^ p ∈ M := pow_mem_of_index_prime M hMidx z
      have hzp_ZM : (⟨z ^ p, hzp_mem⟩ : M) ∈ Subgroup.center M := by
        rw [Subgroup.mem_center_iff]
        intro m; ext
        exact Subgroup.mem_center_iff.mp ((Subgroup.center G).pow_mem hzZ p) (m : G)
      have hconj : ∀ m : M, (ψ ⟨z * (m : G) * z⁻¹, hMnorm.conj_mem _ m.2 z⟩ : G) =
          z * (ψ m : G) * z⁻¹ := by
        intro m
        have h1 : (⟨z * (m : G) * z⁻¹, hMnorm.conj_mem _ m.2 z⟩ : M) = m := by
          ext; change z * (m : G) * z⁻¹ = (m : G)
          have := Subgroup.mem_center_iff.mp hzZ (m : G); rw [← this]; group
        rw [h1]
        have h2 := Subgroup.mem_center_iff.mp hzZ (ψ m : G)
        rw [← h2]; group
      have hpow : z ^ p = (ψ ⟨z ^ p, hzp_mem⟩ : G) := by
        rw [hψ_fixZ _ hzp_ZM]
      obtain ⟨φ, hφM, hφz⟩ := extendAut_of_index_prime hp M hMidx hznotM hznotM ψ hconj hpow
      refine ⟨φ, ?_, ?_, ?_⟩
      · rintro ⟨g, hg⟩
        obtain ⟨⟨m, i⟩, rfl, _⟩ := existsUnique_mul_pow_of_index_prime hp M hMidx hznotM g
        apply hψ_not_inn
        refine ⟨m, ?_⟩
        ext m'
        have h1 := congrArg (fun α : MulAut G => α (m' : G)) hg
        simp only [MulAut.conj_apply, hφM] at h1
        have hzi : z ^ (i : ℕ) ∈ Subgroup.center G := (Subgroup.center G).pow_mem hzZ (i : ℕ)
        have hcomm : z ^ (i : ℕ) * (m' : G) = (m' : G) * z ^ (i : ℕ) :=
          (Subgroup.mem_center_iff.mp hzi (m' : G)).symm
        change (m : G) * (m' : G) * (m : G)⁻¹ = (ψ m' : G)
        calc (m : G) * (m' : G) * (m : G)⁻¹
            = (m : G) * ((m' : G) * z ^ (i : ℕ)) * (z ^ (i : ℕ))⁻¹ * (m : G)⁻¹ := by group
          _ = (m : G) * (z ^ (i : ℕ) * (m' : G)) * (z ^ (i : ℕ))⁻¹ * (m : G)⁻¹ := by rw [← hcomm]
          _ = (m : G) * z ^ (i : ℕ) * (m' : G) * ((m : G) * z ^ (i : ℕ))⁻¹ := by
                rw [mul_inv_rev]; group
          _ = (ψ m' : G) := h1
      · have hφ_pow : ∀ r : ℕ, (∀ m : M, (φ ^ r) m = (ψ ^ r) m) ∧ (φ ^ r) z = z := by
          intro r
          induction r with
          | zero => simp
          | succ r ihr =>
            constructor
            · intro m
              rw [pow_succ', pow_succ', MulAut.mul_apply, MulAut.mul_apply, ihr.1 m, hφM]
            · rw [pow_succ', MulAut.mul_apply, ihr.2, hφz]
        have hφ_pk : φ ^ (p ^ k) = 1 := by
          ext g
          obtain ⟨⟨m, i⟩, rfl, _⟩ := existsUnique_mul_pow_of_index_prime hp M hMidx hznotM g
          rw [map_mul, map_pow, (hφ_pow (p ^ k)).1 m, (hφ_pow (p ^ k)).2]
          have hψ1 : ψ ^ (p ^ k) = 1 := by rw [← hψ_ord, pow_orderOf_eq_one]
          simp [hψ1]
        have hdvd : orderOf φ ∣ p ^ k := orderOf_dvd_iff_pow_eq_one.mpr hφ_pk
        obtain ⟨j, _, hj⟩ := (Nat.dvd_prime_pow hp).mp hdvd
        exact ⟨j, hj⟩
      · intro w hwZ
        obtain ⟨⟨m, i⟩, rfl, _⟩ := existsUnique_mul_pow_of_index_prime hp M hMidx hznotM w
        have hmZ : (m : G) ∈ Subgroup.center G := by
          have : (m : G) = ((m : G) * z ^ (i : ℕ)) * (z ^ (i : ℕ))⁻¹ := by group
          rw [this]
          exact (Subgroup.center G).mul_mem hwZ
            ((Subgroup.center G).inv_mem ((Subgroup.center G).pow_mem hzZ (i : ℕ)))
        have hmZM : m ∈ Subgroup.center M := by
          rw [Subgroup.mem_center_iff]
          intro m'; ext
          exact Subgroup.mem_center_iff.mp hmZ (m' : G)
        rw [map_mul, map_pow, hφM m, hφz, hψ_fixZ m hmZM]
    · -- Now Z(G) ≤ M for every normal index-p subgroup M
      have hZle_all : ∀ M : Subgroup G, M.Normal → M.index = p → Subgroup.center G ≤ M := by
        intro M hMn hMi
        by_contra hnot
        exact hCase1 ⟨M, hMn, hMi, hnot⟩
      -- Split into Case 2 (∃ non-abelian normal index-p M) vs Case 3 (all normal index-p M abelian)
      by_cases hCase2 : ∃ M : Subgroup G, M.Normal ∧ M.index = p ∧ ¬ (∀ a b : M, a * b = b * a)
      · -- CASE 2: M is non-abelian, normal of index p, Z(G) ≤ M
        obtain ⟨M, hMnorm, hMidx, hM_nonab⟩ := hCase2
        have hM_ne_top : M ≠ ⊤ := by
          intro htop; rw [htop, Subgroup.index_top] at hMidx; exact hp.ne_one hMidx.symm
        obtain ⟨x, _, hx⟩ := IsConcreteLE.exists_of_lt (lt_of_le_of_ne le_top hM_ne_top)
        have hZle : Subgroup.center G ≤ M := hZle_all M hMnorm hMidx
        by_cases hnot_surj : ∃ z ∈ Subgroup.center G, ∀ a : Subgroup.center M,
            ((normMap p M x a : Subgroup.center M) : G) ≠ z
        · exact nonInner_of_norm_ne_center hp hG M hMidx hx hZle hnot_surj
        · push Not at hnot_surj
          -- hnot_surj : ∀ z ∈ Z(G), ∃ a : Z(M), (normMap p M x a : G) = z
          -- Step 2a: Show Z(G) < Z(M) strictly
          have hZ_lt : ∃ a : Subgroup.center M, ((a : M) : G) ∉ Subgroup.center G := by
            by_contra hall
            push Not at hall
            have hnorm_pow : ∀ a : Subgroup.center M, normMap p M x a = a ^ p := by
              intro a
              have hfix : conjInvOnCenter M x a = a := by
                ext
                change x⁻¹ * (a : G) * x = (a : G)
                have hcomm := Subgroup.mem_center_iff.mp (hall a) x
                calc x⁻¹ * (a : G) * x = x⁻¹ * ((a : G) * x) := by group
                  _ = x⁻¹ * (x * (a : G)) := by rw [← hcomm]
                  _ = (a : G) := by group
              have hiter : ∀ k : ℕ, ((conjInvOnCenter M x)^[k]) a = a := by
                intro k; induction k with
                | zero => rfl
                | succ k ih => rw [Function.iterate_succ_apply', ih, hfix]
              unfold normMap
              simp only [MonoidHom.coe_mk, OneHom.coe_mk]
              have : ∏ j : Fin p, ((conjInvOnCenter M x)^[j.val]) a = ∏ _j : Fin p, a :=
                Finset.prod_congr rfl (fun j _ => hiter j.val)
              rw [this, Finset.prod_const, Finset.card_univ, Fintype.card_fin]
            have hZM_pgroup : IsPGroup p (Subgroup.center M) := by
              intro a
              obtain ⟨k, hk⟩ := hG (a : G)
              refine ⟨k, ?_⟩
              ext; simpa using hk
            have hZM_card_gt1 : 1 < Nat.card (Subgroup.center M) := by
              obtain ⟨z, hz, hz1⟩ := IsConcreteLE.exists_of_lt hG.bot_lt_center
              have hzZM : (⟨z, hZle hz⟩ : M) ∈ Subgroup.center M := by
                rw [Subgroup.mem_center_iff]; intro m; ext
                exact Subgroup.mem_center_iff.mp hz (m : G)
              have : Nontrivial (Subgroup.center M) :=
                ⟨⟨⟨⟨z, hZle hz⟩, hzZM⟩, 1, fun h => hz1 (congrArg (fun b : Subgroup.center M => (b : G)) h)⟩⟩
              exact Finite.one_lt_card
            obtain ⟨w, hw⟩ := exists_not_pow_of_pgroup hp hZM_pgroup hZM_card_gt1
            obtain ⟨a, ha⟩ := hnot_surj (w : G) (hall w)
            rw [hnorm_pow a] at ha
            exact hw a (by ext; simpa using ha)
          -- Step 2b: Define C, InnM, conjM, D ≤ MulAut M
          let C : Subgroup (MulAut M) :=
            { carrier := {α | ∀ z ∈ Subgroup.center M, α z = z}
              mul_mem' := fun {α β} hα hβ z hz => by simp [hα z hz, hβ z hz]
              one_mem' := fun _ _ => rfl
              inv_mem' := fun {α} hα z hz => by
                have h1 : α⁻¹ (α z) = α⁻¹ z := congrArg (fun x => (α⁻¹ : MulAut M) x) (hα z hz)
                rw [MulAut.inv_apply_self] at h1
                exact h1.symm }
          have hC_norm : C.Normal := by
            constructor
            intro α hα β z hz
            have hβinv_z : β⁻¹ z ∈ Subgroup.center M := by
              rw [Subgroup.mem_center_iff]
              intro m
              have hcomm := Subgroup.mem_center_iff.mp hz (β m)
              have h1 : β⁻¹ (β m * z) = β⁻¹ (z * β m) := congrArg (fun x => (β⁻¹ : MulAut M) x) hcomm
              simpa [map_mul, MulAut.inv_apply_self] using h1
            change β (α (β⁻¹ z)) = z
            rw [hα _ hβinv_z, MulAut.apply_inv_self]
          let InnM : Subgroup (MulAut M) := (MulAut.conj (G := M)).range
          have hInnM_le_C : InnM ≤ C := by
            rintro _ ⟨m, rfl⟩ z hz
            simp only [MulAut.conj_apply]
            have hcomm := Subgroup.mem_center_iff.mp hz m
            rw [hcomm]; group
          have hInnM_norm : InnM.Normal := by
            constructor
            rintro _ ⟨m, rfl⟩ β
            refine ⟨β m, ?_⟩
            ext x'
            simp only [MulAut.conj_apply, MulAut.mul_apply, MulAut.inv_apply]
            simp [mul_assoc]
          let conjM : G →* MulAut M :=
            { toFun := fun g =>
                { toFun := fun m => ⟨g * (m : G) * g⁻¹, hMnorm.conj_mem _ m.2 g⟩
                  invFun := fun m => ⟨g⁻¹ * (m : G) * g, by simpa using hMnorm.conj_mem _ m.2 g⁻¹⟩
                  left_inv := fun m => by ext; group
                  right_inv := fun m => by ext; group
                  map_mul' := fun m₁ m₂ => by ext; simp only [Subgroup.coe_mul]; group }
              map_one' := by ext m; simp
              map_mul' := fun g₁ g₂ => by
                ext m; simp only [MulAut.mul_apply]
                change (g₁ * g₂) * (m : G) * (g₁ * g₂)⁻¹ = g₁ * (g₂ * (m : G) * g₂⁻¹) * g₁⁻¹; group }
          let D : Subgroup (MulAut M) := conjM.range
          have hInnM_le_D : InnM ≤ D := by
            rintro _ ⟨m, rfl⟩
            exact ⟨(m : G), by ext m'; rfl⟩
          have hD_pgroup : IsPGroup p D :=
            hG.of_surjective conjM.rangeRestrict conjM.rangeRestrict_surjective
          -- C ⊓ D = InnM
          have hCD_eq : C ⊓ D = InnM := by
            apply le_antisymm _ (le_inf hInnM_le_C hInnM_le_D)
            rintro α ⟨hαC, ⟨g, rfl⟩⟩
            obtain ⟨⟨m, i⟩, rfl, _⟩ := existsUnique_mul_pow_of_index_prime hp M hMidx hx g
            by_cases hi0 : (i : ℕ) = 0
            · refine ⟨m, ?_⟩
              ext m'
              simp [hi0, conjM, MulAut.conj_apply]
            · exfalso
              -- x^i centralizes Z(M) with 0 < i < p, hence x centralizes Z(M), contradicting hZ_lt
              have hi_pos : 0 < (i : ℕ) := Nat.pos_of_ne_zero hi0
              have hi_lt : (i : ℕ) < p := i.2
              have hcop : Nat.Coprime (i : ℕ) p :=
                (hp.coprime_iff_not_dvd.mpr (Nat.not_dvd_of_pos_of_lt hi_pos hi_lt)).symm
              -- x^i commutes with every a ∈ Z(M)
              have hxi_comm : ∀ a : Subgroup.center M,
                  x ^ (i : ℕ) * (a : G) * (x ^ (i : ℕ))⁻¹ = (a : G) := by
                intro a
                have hga : ((m : G) * x ^ (i : ℕ)) * (a : G) * ((m : G) * x ^ (i : ℕ))⁻¹ = (a : G) :=
                  congrArg Subtype.val (hαC a.1 a.2)
                have hma : (m : G) * (a : G) = (a : G) * (m : G) :=
                  congrArg Subtype.val (Subgroup.mem_center_iff.mp a.2 m)
                calc x ^ (i : ℕ) * (a : G) * (x ^ (i : ℕ))⁻¹
                    = (m : G)⁻¹ * (((m : G) * x ^ (i : ℕ)) * (a : G) * ((m : G) * x ^ (i : ℕ))⁻¹) * (m : G) := by
                        rw [mul_inv_rev]; group
                  _ = (m : G)⁻¹ * ((a : G) * (m : G)) := by rw [hga, mul_assoc]
                  _ = (m : G)⁻¹ * ((m : G) * (a : G)) := by rw [← hma]
                  _ = (a : G) := by group
              have hiter_i : ∀ a : Subgroup.center M, ((conjInvOnCenter M x)^[(i : ℕ)]) a = a := by
                intro a
                ext
                rw [conjInvOnCenter_iter_coe, inv_pow]
                have := hxi_comm a
                calc (x ^ (i : ℕ))⁻¹ * (a : G) * x ^ (i : ℕ)
                    = (x ^ (i : ℕ))⁻¹ * (x ^ (i : ℕ) * (a : G) * (x ^ (i : ℕ))⁻¹) * x ^ (i : ℕ) := by rw [this]
                  _ = (a : G) := by group
              -- Since gcd(i, p) = 1, ∃ u v : ℕ with u * i = v * p + 1
              -- Actually easier: orderOf (conjInvOnCenter M x a) under the cyclic action divides both i and p, hence 1!
              have hx_fix : ∀ a : Subgroup.center M, conjInvOnCenter M x a = a := by
                intro a
                -- Use Bezout: (i : ℤ) * u + (p : ℤ) * v = 1
                have hbez := Nat.gcd_eq_gcd_ab (i : ℕ) p
                rw [hcop.gcd_eq_one] at hbez
                let u := Nat.gcdA (i : ℕ) p
                let v := Nat.gcdB (i : ℕ) p
                -- Represent conjInvOnCenter M x as a MulAut (Subgroup.center M) so zpow works
                let τ : MulAut (Subgroup.center M) :=
                  { toFun := conjInvOnCenter M x
                    invFun := conjInvOnCenter M x⁻¹
                    left_inv := fun b => by ext; change (x⁻¹)⁻¹ * (x⁻¹ * (b : G) * x) * x⁻¹ = (b : G); group
                    right_inv := fun b => by ext; change x⁻¹ * ((x⁻¹)⁻¹ * (b : G) * x⁻¹) * x = (b : G); group
                    map_mul' := map_mul (conjInvOnCenter M x) }
                have hτ_pow : ∀ k : ℕ, ∀ b : Subgroup.center M, (τ ^ k) b = ((conjInvOnCenter M x)^[k]) b := by
                  intro k; induction k with
                  | zero => intro b; rfl
                  | succ k ihk =>
                    intro b
                    rw [pow_succ', MulAut.mul_apply, ihk, Function.iterate_succ_apply']
                    rfl
                have hτi : τ ^ (i : ℕ) = 1 := by
                  ext b; rw [hτ_pow, hiter_i b]; rfl
                have hτp : τ ^ p = 1 := by
                  ext b; rw [hτ_pow, conjInvOnCenter_iter_p M hMidx x b]; rfl
                have hτ1 : τ = 1 := by
                  have h1 : τ ^ (1 : ℤ) = (τ ^ (i : ℤ)) ^ u * (τ ^ (p : ℤ)) ^ v := by
                    rw [← zpow_mul, ← zpow_mul, ← zpow_add, ← hbez]
                    norm_cast
                  rw [zpow_one, zpow_natCast, zpow_natCast, hτi, hτp, one_zpow, one_zpow, mul_one] at h1
                  exact h1
                exact congrArg (fun φ : MulAut (Subgroup.center M) => φ a) hτ1
              obtain ⟨a, ha_notZ⟩ := hZ_lt
              apply ha_notZ
              rw [Subgroup.mem_center_iff]
              intro h
              obtain ⟨⟨m', j⟩, rfl, _⟩ := existsUnique_mul_pow_of_index_prime hp M hMidx hx h
              have hcomm_x : (a : G) * x = x * (a : G) := by
                have h1 : x⁻¹ * (a : G) * x = (a : G) :=
                  congrArg (fun b : Subgroup.center M => (b : G)) (hx_fix a)
                calc (a : G) * x = x * (x⁻¹ * (a : G) * x) := by group
                  _ = x * (a : G) := by rw [h1]
              have hcomm_xpow : ∀ k : ℕ, (a : G) * x ^ k = x ^ k * (a : G) := by
                intro k; induction k with
                | zero => simp
                | succ k ihk => rw [pow_succ, ← mul_assoc, ihk, mul_assoc, hcomm_x, mul_assoc]
              have hcomm_m' : (m' : G) * (a : G) = (a : G) * (m' : G) :=
                congrArg Subtype.val (Subgroup.mem_center_iff.mp a.2 m')
              calc (m' : G) * x ^ (j : ℕ) * (a : G)
                  = (m' : G) * ((a : G) * x ^ (j : ℕ)) := by rw [mul_assoc, hcomm_xpow]
                _ = (a : G) * ((m' : G) * x ^ (j : ℕ)) := by rw [← mul_assoc, hcomm_m', mul_assoc]
          -- Step 2c: Apply IH to M to get a p-subgroup P₀ ≤ C strictly containing InnM
          have hM_pgroup : IsPGroup p M := hG.to_subgroup M
          have hM_card_lt : Nat.card M < n := by
            have hmul := M.index_mul_card
            rw [hMidx, hcard] at hmul
            have hpos : 0 < Nat.card M := Nat.card_pos
            have hp2 : 2 ≤ p := hp.two_le
            nlinarith
          obtain ⟨ψ₀, hψ₀_not_inn, ⟨k₀, hψ₀_ord⟩, hψ₀_fixZ⟩ :=
            ih (Nat.card M) hM_card_lt M rfl hM_pgroup hM_nonab
          have hψ₀_C : ψ₀ ∈ C := hψ₀_fixZ
          let P₀ : Subgroup (MulAut M) := Subgroup.zpowers ψ₀ ⊔ InnM
          have hP₀_le_C : P₀ ≤ C := sup_le (Subgroup.zpowers_le.mpr hψ₀_C) hInnM_le_C
          have hInnM_lt_P₀ : InnM < P₀ :=
            lt_of_le_of_ne le_sup_right (fun heq => hψ₀_not_inn (by
              change ψ₀ ∈ InnM; rw [heq]; exact (le_sup_left : Subgroup.zpowers ψ₀ ≤ P₀) (Subgroup.mem_zpowers ψ₀)))
          have hP₀_pgroup : IsPGroup p P₀ := by
            -- P₀ = zpowers ψ₀ ⊔ InnM, InnM is normal, so |P₀| = |InnM| * |P₀ / InnM|
            -- and P₀ / InnM is a surjective image of zpowers ψ₀ (a p-group).
            have hInnM_pgroup : IsPGroup p InnM :=
              hM_pgroup.of_surjective (MulAut.conj (G := M)).rangeRestrict
                (MulAut.conj (G := M)).rangeRestrict_surjective
            have hzp_pgroup : IsPGroup p (Subgroup.zpowers ψ₀) := by
              rw [IsPGroup.iff_card, Nat.card_zpowers, hψ₀_ord]
              exact ⟨k₀, rfl⟩
            let InnM_P₀ : Subgroup P₀ := InnM.subgroupOf P₀
            have : InnM_P₀.Normal := Subgroup.Normal.subgroupOf hInnM_norm P₀
            let qP₀ : Subgroup.zpowers ψ₀ →* P₀ ⧸ InnM_P₀ :=
              (QuotientGroup.mk' InnM_P₀).comp (Subgroup.inclusion le_sup_left)
            have hqP₀_surj : Function.Surjective qP₀ := by
              intro y
              obtain ⟨⟨α, hα⟩, rfl⟩ := QuotientGroup.mk'_surjective InnM_P₀ y
              -- Since InnM is normal, P₀ = zpowers ψ₀ * InnM
              have hmul_mem : α ∈ (Subgroup.zpowers ψ₀ : Set (MulAut M)) * (InnM : Set (MulAut M)) := by
                rw [← Subgroup.mul_normal (Subgroup.zpowers ψ₀) InnM]
                exact hα
              obtain ⟨a, ha, b, hb, rfl⟩ := Set.mem_mul.mp hmul_mem
              refine ⟨⟨a, ha⟩, ?_⟩
              change QuotientGroup.mk (⟨a, (le_sup_left : Subgroup.zpowers ψ₀ ≤ P₀) ha⟩ : P₀) = QuotientGroup.mk (⟨a * b, hα⟩ : P₀)
              rw [QuotientGroup.eq]
              show (⟨a, (le_sup_left : Subgroup.zpowers ψ₀ ≤ P₀) ha⟩ : P₀)⁻¹ * ⟨a * b, hα⟩ ∈ InnM_P₀
              change a⁻¹ * (a * b) ∈ InnM
              simpa using hb
            have hQ_pgroup : IsPGroup p (P₀ ⧸ InnM_P₀) := hzp_pgroup.of_surjective qP₀ hqP₀_surj
            obtain ⟨a₁, ha₁⟩ := IsPGroup.iff_card.mp hInnM_pgroup
            obtain ⟨a₂, ha₂⟩ := IsPGroup.iff_card.mp hQ_pgroup
            rw [IsPGroup.iff_card]
            refine ⟨a₂ + a₁, ?_⟩
            have hmul := InnM_P₀.index_mul_card
            rw [Subgroup.index_eq_card, ha₂] at hmul
            have hcard_InnM : Nat.card InnM_P₀ = Nat.card InnM := by
              refine Nat.card_congr ⟨fun x => ⟨x.1.1, x.2⟩, fun y => ⟨⟨y.1, (le_sup_right : InnM ≤ P₀) y.2⟩, y.2⟩,
                fun _ => rfl, fun _ => rfl⟩
            rw [hcard_InnM, ha₁, ← pow_add] at hmul
            exact hmul.symm
          -- Step 2d: Take Sylow p-subgroup S of H = C ⊔ D containing D, set P_C = S ⊓ C
          let H : Subgroup (MulAut M) := C ⊔ D
          have hD_sub_pgroup : IsPGroup p (D.subgroupOf H) := by
            intro d
            obtain ⟨k, hk⟩ := hD_pgroup ⟨d.1.1, d.2⟩
            refine ⟨k, ?_⟩
            apply Subtype.ext; apply Subtype.ext; simpa using congrArg Subtype.val hk
          obtain ⟨S, hDS⟩ := hD_sub_pgroup.exists_le_sylow
          let S_aut : Subgroup (MulAut M) := S.toSubgroup.map H.subtype
          have hD_le_S : D ≤ S_aut := by
            intro d hd
            exact ⟨⟨d, (le_sup_right : D ≤ H) hd⟩, hDS hd, rfl⟩
          have hS_pgroup : IsPGroup p S_aut := by
            intro x
            obtain ⟨s, hs, hse⟩ := x.2
            obtain ⟨k, hk⟩ := S.isPGroup ⟨s, hs⟩
            refine ⟨k, ?_⟩
            apply Subtype.ext
            change (x : MulAut M) ^ p ^ k = 1
            rw [← hse]
            have h1 : (s ^ p ^ k : H) = 1 := congrArg Subtype.val hk
            exact congrArg Subtype.val h1
          let P_C : Subgroup (MulAut M) := S_aut ⊓ C
          have hInnM_le_PC : InnM ≤ P_C := le_inf (hInnM_le_D.trans hD_le_S) hInnM_le_C
          have hPC_pgroup : IsPGroup p P_C := hS_pgroup.to_subgroup (P_C.subgroupOf S_aut) |>.of_equiv
            { toFun := fun x => ⟨x.1.1, x.2⟩
              invFun := fun x => ⟨⟨x.1, x.2.1⟩, x.2⟩
              left_inv := fun _ => rfl
              right_inv := fun _ => rfl
              map_mul' := fun _ _ => rfl }
          -- Index [C : P_C] = [H : S], which is coprime to p
          have hidx_eq : (P_C.subgroupOf C).index = S.toSubgroup.index := by
            rw [Subgroup.index_eq_card, Subgroup.index_eq_card]
            let f : C ⧸ (P_C.subgroupOf C) → H ⧸ S.toSubgroup :=
              Quotient.lift (fun c : C => QuotientGroup.mk (⟨c.1, (le_sup_left : C ≤ H) c.2⟩ : H)) (by
                intro c₁ c₂ hrel
                have hrel' := QuotientGroup.leftRel_apply.mp hrel
                rw [QuotientGroup.eq]
                have hmem : (c₁⁻¹ * c₂ : C).1 ∈ S_aut := hrel'.1
                obtain ⟨h, hhS, hheq⟩ := hmem
                have h_eq : h = (⟨c₁.1, (le_sup_left : C ≤ H) c₁.2⟩ : H)⁻¹ * ⟨c₂.1, (le_sup_left : C ≤ H) c₂.2⟩ := by
                  apply Subtype.ext; exact hheq
                rwa [← h_eq])
            have hf_inj : Function.Injective f := by
              intro q₁ q₂ hq
              obtain ⟨c₁, rfl⟩ := Quotient.exists_rep q₁
              obtain ⟨c₂, rfl⟩ := Quotient.exists_rep q₂
              have hrel := QuotientGroup.eq.mp hq
              change QuotientGroup.mk c₁ = QuotientGroup.mk c₂
              rw [QuotientGroup.eq]
              refine ⟨⟨(⟨c₁.1, (le_sup_left : C ≤ H) c₁.2⟩ : H)⁻¹ * ⟨c₂.1, (le_sup_left : C ≤ H) c₂.2⟩, hrel, rfl⟩, ?_⟩
              exact (c₁⁻¹ * c₂).2
            have hf_surj : Function.Surjective f := by
              intro q
              obtain ⟨⟨h, hhH⟩, rfl⟩ := Quotient.exists_rep q
              have hmul_mem : h ∈ (C : Set (MulAut M)) * (D : Set (MulAut M)) := by
                rw [← Subgroup.normal_mul C D]
                exact hhH
              obtain ⟨c, hcC, d, hdD, rfl⟩ := Set.mem_mul.mp hmul_mem
              refine ⟨QuotientGroup.mk ⟨c, hcC⟩, ?_⟩
              change QuotientGroup.mk (⟨c, (le_sup_left : C ≤ H) hcC⟩ : H) = QuotientGroup.mk (⟨c * d, hhH⟩ : H)
              rw [QuotientGroup.eq]
              have hdS : (⟨d, (le_sup_right : D ≤ H) hdD⟩ : H) ∈ S.toSubgroup := hDS hdD
              have heq : (⟨c, (le_sup_left : C ≤ H) hcC⟩ : H)⁻¹ * ⟨c * d, hhH⟩ = ⟨d, (le_sup_right : D ≤ H) hdD⟩ := by
                apply Subtype.ext; simp only [Subgroup.coe_mul, Subgroup.coe_inv]; group
              rw [heq]; exact hdS
            exact Nat.card_congr (Equiv.ofBijective f ⟨hf_inj, hf_surj⟩)
          have hnot_dvd_idx : ¬ p ∣ S.toSubgroup.index := by
            have hcop := S.not_dvd_index
            exact hcop
          have hInnM_lt_PC : InnM < P_C := by
            refine lt_of_le_of_ne hInnM_le_PC ?_
            intro heq
            have hcard_P₀_dvd_C : Nat.card P₀ ∣ Nat.card C := by
              have h1 := Subgroup.card_subgroup_dvd_card (P₀.subgroupOf C)
              have h2 : Nat.card (P₀.subgroupOf C) = Nat.card P₀ :=
                Nat.card_congr ⟨fun x => ⟨x.1.1, x.2⟩, fun y => ⟨⟨y.1, hP₀_le_C y.2⟩, y.2⟩,
                  fun _ => rfl, fun _ => rfl⟩
              rwa [h2] at h1
            have hmulC := (P_C.subgroupOf C).index_mul_card
            have hcard_PC : Nat.card (P_C.subgroupOf C) = Nat.card P_C :=
              Nat.card_congr ⟨fun x => ⟨x.1.1, x.2⟩, fun y => ⟨⟨y.1, y.2.2⟩, y.2⟩,
                fun _ => rfl, fun _ => rfl⟩
            rw [hidx_eq, hcard_PC] at hmulC
            rw [← hmulC] at hcard_P₀_dvd_C
            obtain ⟨a₀, ha₀⟩ := IsPGroup.iff_card.mp hP₀_pgroup
            have hcop : Nat.Coprime (Nat.card P₀) S.toSubgroup.index := by
              rw [ha₀]
              exact (hp.coprime_iff_not_dvd.mpr hnot_dvd_idx).pow_left a₀
            have hdvd_PC : Nat.card P₀ ∣ Nat.card P_C := hcop.dvd_of_dvd_mul_left hcard_P₀_dvd_C
            have hle_card : Nat.card P₀ ≤ Nat.card P_C := Nat.le_of_dvd Nat.card_pos hdvd_PC
            have hlt_card : Nat.card InnM < Nat.card P₀ := natCard_lt_of_lt_subgroup hInnM_lt_P₀
            rw [← heq] at hle_card
            omega
          -- Step 2e: Conjugation action of D on Q = P_C ⧸ InnM has a nontrivial fixed point
          let InnM_PC : Subgroup P_C := InnM.subgroupOf P_C
          have : InnM_PC.Normal := Subgroup.Normal.subgroupOf hInnM_norm P_C
          let Q := P_C ⧸ InnM_PC
          have hQ_card_gt1 : 1 < Nat.card Q := by
            obtain ⟨α, hαPC, hαnotInn⟩ := IsConcreteLE.exists_of_lt hInnM_lt_PC
            have : Nontrivial Q :=
              ⟨⟨QuotientGroup.mk ⟨α, hαPC⟩, 1,
                fun h => hαnotInn ((QuotientGroup.eq_one_iff (⟨α, hαPC⟩ : P_C)).mp h)⟩⟩
            exact Finite.one_lt_card
          have hQ_pgroup : IsPGroup p Q :=
            hPC_pgroup.of_surjective (QuotientGroup.mk' InnM_PC) (QuotientGroup.mk'_surjective _)
          have hp_dvd_Q : p ∣ Nat.card Q := by
            obtain ⟨m, hm⟩ := IsPGroup.iff_card.mp hQ_pgroup
            have hm_pos : 1 ≤ m := by
              by_contra h0; have : m = 0 := by omega
              subst this; rw [pow_zero] at hm; omega
            rw [hm]
            exact dvd_pow_self p (by omega)
          -- D normalizes P_C (since D ≤ S_aut and C is normal)
          have hD_norm_PC : ∀ (d : D) (α : P_C), d.1 * α.1 * d.1⁻¹ ∈ P_C := by
            intro d α
            refine ⟨?_, hC_norm.conj_mem _ α.2.2 d.1⟩
            exact S_aut.mul_mem (S_aut.mul_mem (hD_le_S d.2) α.2.1) (S_aut.inv_mem (hD_le_S d.2))
          let : MulAction D Q :=
            { smul := fun d => Quotient.lift (fun α : P_C =>
                QuotientGroup.mk (⟨d.1 * α.1 * d.1⁻¹, hD_norm_PC d α⟩ : P_C)) (by
                intro α₁ α₂ hrel
                have hrel' := QuotientGroup.leftRel_apply.mp hrel
                rw [QuotientGroup.eq]
                change (d.1 * α₁.1 * d.1⁻¹)⁻¹ * (d.1 * α₂.1 * d.1⁻¹) ∈ InnM
                have : (d.1 * α₁.1 * d.1⁻¹)⁻¹ * (d.1 * α₂.1 * d.1⁻¹) =
                    d.1 * (α₁.1⁻¹ * α₂.1) * d.1⁻¹ := by group
                rw [this]
                exact hInnM_norm.conj_mem _ hrel' d.1)
              one_smul := fun q => by
                obtain ⟨α, rfl⟩ := Quotient.exists_rep q
                apply congrArg QuotientGroup.mk
                apply Subtype.ext; simp
              mul_smul := fun d₁ d₂ q => by
                obtain ⟨α, rfl⟩ := Quotient.exists_rep q
                apply congrArg QuotientGroup.mk
                apply Subtype.ext
                change (d₁.1 * d₂.1) * α.1 * (d₁.1 * d₂.1)⁻¹ = d₁.1 * (d₂.1 * α.1 * d₂.1⁻¹) * d₁.1⁻¹
                group }
          have hmod := hD_pgroup.card_modEq_card_fixedPoints Q
          have hp_dvd_fix : p ∣ Nat.card (MulAction.fixedPoints D Q) :=
            Nat.dvd_iff_mod_eq_zero.mpr (Eq.trans hmod.symm (Nat.dvd_iff_mod_eq_zero.mp hp_dvd_Q))
          have h1_fix : (1 : Q) ∈ MulAction.fixedPoints D Q := by
            intro d
            change QuotientGroup.mk (⟨d.1 * 1 * d.1⁻¹, hD_norm_PC d 1⟩ : P_C) = QuotientGroup.mk (1 : P_C)
            apply congrArg QuotientGroup.mk
            ext; simp
          have hfix_pos : 0 < Nat.card (MulAction.fixedPoints D Q) := by
            have : Nonempty (MulAction.fixedPoints D Q) := ⟨⟨1, h1_fix⟩⟩
            exact Nat.card_pos
          have hfix_gt1 : 1 < Nat.card (MulAction.fixedPoints D Q) := by
            have hle := Nat.le_of_dvd hfix_pos hp_dvd_fix
            have hp2 := hp.two_le
            omega
          have : Nontrivial (MulAction.fixedPoints D Q) :=
            Finite.one_lt_card_iff_nontrivial.mp hfix_gt1
          obtain ⟨⟨q_fix, hq_fix⟩, hq_ne1⟩ := exists_ne (⟨1, h1_fix⟩ : MulAction.fixedPoints D Q)
          obtain ⟨α, rfl⟩ := Quotient.exists_rep q_fix
          have hα_not_inn : α.1 ∉ InnM := by
            intro hmem
            apply hq_ne1
            ext
            exact (QuotientGroup.eq_one_iff α).mpr hmem
          have hα_not_D : α.1 ∉ D := by
            intro hD
            exact hα_not_inn (hCD_eq ▸ ⟨α.2.2, hD⟩)
          -- Fixed by σ = conjM x ∈ D
          let σ : D := ⟨conjM x, ⟨x, rfl⟩⟩
          have hσ_fix : σ • QuotientGroup.mk α = QuotientGroup.mk α := hq_fix σ
          have hcomm_inn : α.1 * σ.1 * α.1⁻¹ * σ.1⁻¹ ∈ InnM := by
            have h1 : (⟨σ.1 * α.1 * σ.1⁻¹, hD_norm_PC σ α⟩ : P_C)⁻¹ * α ∈ InnM_PC :=
              QuotientGroup.eq.mp hσ_fix
            change (σ.1 * α.1 * σ.1⁻¹)⁻¹ * α.1 ∈ InnM at h1
            -- Conjugate h1 by α.1 directly:
            have h3 := hInnM_norm.conj_mem _ h1 α.1
            have heq3 : α.1 * ((σ.1 * α.1 * σ.1⁻¹)⁻¹ * α.1) * α.1⁻¹ =
                α.1 * σ.1 * α.1⁻¹ * σ.1⁻¹ := by group
            rwa [heq3] at h3
          obtain ⟨m₀, hm₀⟩ := hcomm_inn
          -- hm₀ : MulAut.conj m₀ = α.1 * σ.1 * α.1⁻¹ * σ.1⁻¹
          let y₀ : G := (m₀ : G) * x
          have hy₀_notM : y₀ ∉ M := by
            intro hmem
            have : x = (m₀ : G)⁻¹ * y₀ := by simp [y₀]
            rw [this] at hx
            exact hx (M.mul_mem (M.inv_mem m₀.2) hmem)
          have hconj_y₀ : ∀ m : M, (α.1 ⟨x * (m : G) * x⁻¹, hMnorm.conj_mem _ m.2 x⟩ : G) =
              y₀ * (α.1 m : G) * y₀⁻¹ := by
            intro m
            have hmul_eq : α.1 * σ.1 * α.1⁻¹ = MulAut.conj m₀ * σ.1 := by
              calc α.1 * σ.1 * α.1⁻¹ = (α.1 * σ.1 * α.1⁻¹ * σ.1⁻¹) * σ.1 := by group
                _ = MulAut.conj m₀ * σ.1 := by rw [← hm₀]
            have happ := congrArg (fun β : MulAut M => (β (α.1 m) : G)) hmul_eq
            change (α.1 (σ.1 (α.1⁻¹ (α.1 m))) : G) = (MulAut.conj m₀ (σ.1 (α.1 m)) : G) at happ
            rw [MulAut.inv_apply_self] at happ
            simpa [σ, conjM, MulAut.conj_apply, y₀, mul_inv_rev, mul_assoc] using happ
          -- Step 2f: Show z := (y₀^p)⁻¹ * α(x^p) ∈ Z(G), lift via hnot_surj, extend α to G
          have hconj_y₀_pow : ∀ (k : ℕ) (m : M),
              (α.1 ⟨x ^ k * (m : G) * (x ^ k)⁻¹, hMnorm.conj_mem _ m.2 (x ^ k)⟩ : G) =
              y₀ ^ k * (α.1 m : G) * (y₀ ^ k)⁻¹ := by
            intro k; induction k with
            | zero =>
              intro m
              have hm : (⟨x ^ 0 * (m : G) * (x ^ 0)⁻¹, hMnorm.conj_mem _ m.2 (x ^ 0)⟩ : M) = m := by
                apply Subtype.ext; simp
              rw [hm]; simp
            | succ k ihk =>
              intro m
              have h1 : x ^ (k + 1) * (m : G) * (x ^ (k + 1))⁻¹ =
                  x * (x ^ k * (m : G) * (x ^ k)⁻¹) * x⁻¹ := by rw [pow_succ', mul_inv_rev]; group
              have h2 : (⟨x ^ (k + 1) * (m : G) * (x ^ (k + 1))⁻¹,
                  hMnorm.conj_mem _ m.2 (x ^ (k + 1))⟩ : M) =
                  ⟨x * (⟨x ^ k * (m : G) * (x ^ k)⁻¹, hMnorm.conj_mem _ m.2 (x ^ k)⟩ : M) * x⁻¹,
                    hMnorm.conj_mem _ (hMnorm.conj_mem _ m.2 (x ^ k)) x⟩ := by ext; exact h1
              rw [h2, hconj_y₀, ihk, pow_succ' y₀ k, mul_inv_rev y₀ (y₀ ^ k)]; simp only [mul_assoc]
          let xp : M := ⟨x ^ p, pow_mem_of_index_prime M hMidx x⟩
          let z : G := (y₀ ^ p)⁻¹ * (α.1 xp : G)
          have hz_mem_ZG : z ∈ Subgroup.center G := by
            have hz_comm_M : ∀ m : M, (m : G) * z = z * (m : G) := by
              intro m
              obtain ⟨m', rfl⟩ := α.1.surjective m
              have h1 := hconj_y₀_pow p m'
              have h2 : (α.1 ⟨x ^ p * (m' : G) * (x ^ p)⁻¹, hMnorm.conj_mem _ m'.2 (x ^ p)⟩ : G) =
                  (α.1 xp : G) * (α.1 m' : G) * (α.1 xp : G)⁻¹ := by
                have heq : (⟨x ^ p * (m' : G) * (x ^ p)⁻¹, hMnorm.conj_mem _ m'.2 (x ^ p)⟩ : M) =
                    xp * m' * xp⁻¹ := by ext; rfl
                rw [heq, map_mul, map_mul, map_inv]; rfl
              have h3 : y₀ ^ p * (α.1 m' : G) * (y₀ ^ p)⁻¹ =
                  (α.1 xp : G) * (α.1 m' : G) * (α.1 xp : G)⁻¹ := h1.symm.trans h2
              calc (α.1 m' : G) * z
                  = (y₀ ^ p)⁻¹ * (y₀ ^ p * (α.1 m' : G) * (y₀ ^ p)⁻¹) * (α.1 xp : G) := by
                      simp only [z]; group
                _ = (y₀ ^ p)⁻¹ * ((α.1 xp : G) * (α.1 m' : G) * (α.1 xp : G)⁻¹) * (α.1 xp : G) := by
                      rw [h3]
                _ = z * (α.1 m' : G) := by simp only [z]; group
            have hz_comm_y₀ : y₀ * z = z * y₀ := by
              have h1 := hconj_y₀ xp
              have hxp_fix : (⟨x * (xp : G) * x⁻¹, hMnorm.conj_mem _ xp.2 x⟩ : M) = xp := by
                ext; change x * x ^ p * x⁻¹ = x ^ p
                rw [← pow_succ', pow_succ]; group
              rw [hxp_fix] at h1
              have hcomm_axp : y₀ * (α.1 xp : G) = (α.1 xp : G) * y₀ := by
                calc y₀ * (α.1 xp : G) = (y₀ * (α.1 xp : G) * y₀⁻¹) * y₀ := by group
                  _ = (α.1 xp : G) * y₀ := by rw [← h1]
              have hcomm_yp : y₀ * (y₀ ^ p)⁻¹ = (y₀ ^ p)⁻¹ * y₀ := by
                calc y₀ * (y₀ ^ p)⁻¹ = (y₀ ^ p)⁻¹ * (y₀ ^ p * y₀) * (y₀ ^ p)⁻¹ := by group
                  _ = (y₀ ^ p)⁻¹ * (y₀ * y₀ ^ p) * (y₀ ^ p)⁻¹ := by rw [← pow_succ, ← pow_succ']
                  _ = (y₀ ^ p)⁻¹ * y₀ := by group
              calc y₀ * z = (y₀ * (y₀ ^ p)⁻¹) * (α.1 xp : G) := by simp only [z, mul_assoc]
                _ = (y₀ ^ p)⁻¹ * (y₀ * (α.1 xp : G)) := by rw [hcomm_yp, mul_assoc]
                _ = (y₀ ^ p)⁻¹ * ((α.1 xp : G) * y₀) := by rw [hcomm_axp]
                _ = z * y₀ := by simp only [z, mul_assoc]
            have hz_comm_y₀pow : ∀ k : ℕ, y₀ ^ k * z = z * y₀ ^ k := by
              intro k; induction k with
              | zero => simp
              | succ k ihk => rw [pow_succ, mul_assoc, hz_comm_y₀, ← mul_assoc, ihk, mul_assoc]
            rw [Subgroup.mem_center_iff]
            intro g
            obtain ⟨⟨m, i⟩, rfl, _⟩ := existsUnique_mul_pow_of_index_prime hp M hMidx hy₀_notM g
            calc (m : G) * y₀ ^ (i : ℕ) * z
                = (m : G) * (y₀ ^ (i : ℕ) * z) := by rw [mul_assoc]
              _ = (m : G) * (z * y₀ ^ (i : ℕ)) := by rw [hz_comm_y₀pow]
              _ = z * ((m : G) * y₀ ^ (i : ℕ)) := by rw [← mul_assoc, hz_comm_M, mul_assoc]
          obtain ⟨c, hc_norm⟩ := hnot_surj z hz_mem_ZG
          -- Note normMap p M y₀ c = normMap p M x c since m₀ ∈ M acts trivially on Z(M)
          have hconj_y₀_eq_x : conjInvOnCenter M y₀ = conjInvOnCenter M x := by
            ext a
            change y₀⁻¹ * (a : G) * y₀ = x⁻¹ * (a : G) * x
            have hcomm : (m₀ : G) * (a : G) = (a : G) * (m₀ : G) :=
              congrArg Subtype.val (Subgroup.mem_center_iff.mp a.2 m₀)
            calc y₀⁻¹ * (a : G) * y₀ = x⁻¹ * ((m₀ : G)⁻¹ * ((a : G) * (m₀ : G))) * x := by
                  simp only [y₀, mul_inv_rev]; group
              _ = x⁻¹ * ((m₀ : G)⁻¹ * ((m₀ : G) * (a : G))) * x := by rw [← hcomm]
              _ = x⁻¹ * (a : G) * x := by group
          have hnorm_y₀_eq_x : normMap p M y₀ c = normMap p M x c := by
            unfold normMap; simp only [MonoidHom.coe_mk, OneHom.coe_mk, hconj_y₀_eq_x]
          let y : G := y₀ * (c : G)
          have hy_notM : y ∉ M := by
            intro hmem
            have : y₀ = y * (c : G)⁻¹ := by simp [y]
            rw [this] at hy₀_notM
            exact hy₀_notM (M.mul_mem hmem (M.inv_mem c.1.2))
          have hconj_y : ∀ m : M, (α.1 ⟨x * (m : G) * x⁻¹, hMnorm.conj_mem _ m.2 x⟩ : G) =
              y * (α.1 m : G) * y⁻¹ := by
            intro m
            rw [hconj_y₀ m]
            have hcomm : (α.1 m : G) * (c : G) = (c : G) * (α.1 m : G) :=
              congrArg Subtype.val (Subgroup.mem_center_iff.mp c.2 (α.1 m))
            calc y₀ * (α.1 m : G) * y₀⁻¹
                = y₀ * ((α.1 m : G) * (c : G)) * (c : G)⁻¹ * y₀⁻¹ := by group
              _ = y₀ * ((c : G) * (α.1 m : G)) * (c : G)⁻¹ * y₀⁻¹ := by rw [hcomm]
              _ = y * (α.1 m : G) * y⁻¹ := by simp only [y, mul_inv_rev]; group
          have hpow_y : y ^ p = (α.1 xp : G) := by
            change (y₀ * (c : G)) ^ p = (α.1 xp : G)
            rw [mul_pow_eq_pow_mul_norm M y₀ c, hnorm_y₀_eq_x, hc_norm]
            simp only [z]; group
          obtain ⟨φ_raw, hφ_rawM, _⟩ := extendAut_of_index_prime hp M hMidx hx hy_notM α.1 hconj_y hpow_y
          obtain ⟨r, k, hnot_dvd_r, hord_r⟩ := exists_p_part_pow hp φ_raw
          let φ := φ_raw ^ r
          have hφ_on_M : ∀ m : M, φ m = (α.1 ^ r) m := by
            have hpowM : ∀ t : ℕ, ∀ m : M, (φ_raw ^ t) m = (α.1 ^ t) m := by
              intro t; induction t with
              | zero => intro m; rfl
              | succ t iht =>
                intro m
                rw [pow_succ', pow_succ', MulAut.mul_apply, MulAut.mul_apply, iht m, hφ_rawM]
            exact hpowM r
          refine ⟨φ, ?_, ⟨k, hord_r⟩, ?_⟩
          · rintro ⟨g, hg⟩
            have hαr_D : α.1 ^ r ∈ D := by
              refine ⟨g, ?_⟩
              ext m
              have h1 := congrArg (fun β : MulAut G => β (m : G)) hg
              simpa [MulAut.conj_apply, conjM, hφ_on_M m] using h1
            -- Since α ∈ P_C (a p-group), orderOf α.1 is a power of p, coprime to r, so α.1 ∈ D
            obtain ⟨m_ord, hm_ord⟩ := hPC_pgroup α
            have hord_α_dvd : orderOf α.1 ∣ p ^ m_ord := by
              have : α.1 ^ (p ^ m_ord) = 1 := congrArg Subtype.val hm_ord
              exact orderOf_dvd_iff_pow_eq_one.mpr this
            have hcop : Nat.Coprime (orderOf α.1) r :=
              ((hp.coprime_iff_not_dvd.mpr hnot_dvd_r).pow_left m_ord).coprime_dvd_left hord_α_dvd
            have hbez := Nat.gcd_eq_gcd_ab (orderOf α.1) r
            rw [hcop.gcd_eq_one] at hbez
            have hα_pow : α.1 = (α.1 ^ r) ^ (Nat.gcdB (orderOf α.1) r) := by
              have h1 : α.1 ^ (1 : ℤ) = (α.1 ^ (orderOf α.1 : ℤ)) ^ (Nat.gcdA (orderOf α.1) r) *
                  (α.1 ^ (r : ℤ)) ^ (Nat.gcdB (orderOf α.1) r) := by
                rw [← zpow_mul, ← zpow_mul, ← zpow_add, ← hbez]
                norm_cast
              rw [zpow_one, zpow_natCast, pow_orderOf_eq_one, one_zpow, one_mul, zpow_natCast] at h1
              exact h1
            rw [hα_pow] at hα_not_D
            exact hα_not_D (D.zpow_mem hαr_D _)
          · intro w hwZ
            have hwM : w ∈ M := hZle hwZ
            have hwZM : (⟨w, hwM⟩ : M) ∈ Subgroup.center M := by
              rw [Subgroup.mem_center_iff]; intro m; ext
              exact Subgroup.mem_center_iff.mp hwZ (m : G)
            have hαr_fix : (α.1 ^ r) ⟨w, hwM⟩ = ⟨w, hwM⟩ := by
              have h1 : α.1 ^ r ∈ C := C.pow_mem α.2.2 r
              exact h1 ⟨w, hwM⟩ hwZM
            have := hφ_on_M ⟨w, hwM⟩
            rw [hαr_fix] at this
            exact this
      · -- CASE 3: Every normal index-p subgroup M is abelian and contains Z(G)
        have hab_all : ∀ M : Subgroup G, M.Normal → M.index = p → ∀ a b : M, a * b = b * a := by
          intro M hMn hMi
          by_contra hnot
          exact hCase2 ⟨M, hMn, hMi, hnot⟩
        -- Step 3a: Find two distinct normal index-p subgroups M₁, M₂ with M₁ ⊓ M₂ = Z(G)
        obtain ⟨M₁, hM₁norm, hM₁idx⟩ := exists_normal_index_prime hp hG hcard_gt1
        have hM₁_ne_top : M₁ ≠ ⊤ := by
          intro htop; rw [htop, Subgroup.index_top] at hM₁idx; exact hp.ne_one hM₁idx.symm
        obtain ⟨b, _, hb_notM₁⟩ := IsConcreteLE.exists_of_lt (lt_of_le_of_ne le_top hM₁_ne_top)
        let K := Subgroup.closure ({b} ∪ (Subgroup.center G : Set G))
        have hK_ab : ∀ x y : K, x * y = y * x := by
          have hgen_comm : ∀ x ∈ ({b} ∪ (Subgroup.center G : Set G)),
              ∀ y ∈ ({b} ∪ (Subgroup.center G : Set G)), x * y = y * x := by
            intro x hx y hy
            rcases hx with rfl | hxZ
            · rcases hy with rfl | hyZ
              · rfl
              · exact Subgroup.mem_center_iff.mp hyZ x
            · exact (Subgroup.mem_center_iff.mp hxZ y).symm
          have h1 : ∀ x ∈ K, ∀ y ∈ ({b} ∪ (Subgroup.center G : Set G)), x * y = y * x := by
            intro x hx
            refine Subgroup.closure_induction ?_ ?_ ?_ ?_ hx
            · intro x hx y hy; exact hgen_comm x hx y hy
            · intro y _; simp
            · intro x₁ x₂ _ _ ih₁ ih₂ y hy
              rw [mul_assoc, ih₂ y hy, ← mul_assoc, ih₁ y hy, mul_assoc]
            · intro x _ ih y hy
              have := ih y hy
              calc x⁻¹ * y = x⁻¹ * (y * x) * x⁻¹ := by group
                _ = x⁻¹ * (x * y) * x⁻¹ := by rw [← this]
                _ = y * x⁻¹ := by group
          intro ⟨x, hx⟩ ⟨y, hy⟩
          ext
          refine Subgroup.closure_induction (p := fun y _ => x * y = y * x) ?_ ?_ ?_ ?_ hy
          · intro y hy; exact h1 x hx y hy
          · simp
          · intro y₁ y₂ _ _ ih₁ ih₂
            rw [← mul_assoc, ih₁, mul_assoc, ih₂, ← mul_assoc]
          · intro y _ ih
            calc x * y⁻¹ = y⁻¹ * (y * x) * y⁻¹ := by group
              _ = y⁻¹ * (x * y) * y⁻¹ := by rw [← ih]
              _ = y⁻¹ * x := by group
        have hK_lt_top : K < ⊤ := by
          refine lt_of_le_of_ne le_top ?_
          intro htop
          apply hnonab
          intro g₁ g₂
          have h1 : g₁ ∈ K := by rw [htop]; trivial
          have h2 : g₂ ∈ K := by rw [htop]; trivial
          exact congrArg Subtype.val (hK_ab ⟨g₁, h1⟩ ⟨g₂, h2⟩)
        obtain ⟨M₂, hM₂norm, hM₂idx, hK_le_M₂⟩ :=
          exists_normal_index_prime_ge hp n G hcard hG K hK_lt_top
        have hb_M₂ : b ∈ M₂ := hK_le_M₂ (Subgroup.subset_closure (Or.inl rfl))
        have hM₁_ne_M₂ : M₁ ≠ M₂ := fun heq => hb_notM₁ (heq ▸ hb_M₂)
        have hM₁_sup_M₂ : M₁ ⊔ M₂ = ⊤ := by
          have hlt : M₁ < M₁ ⊔ M₂ := lt_of_le_of_ne le_sup_left (fun heq => by
            have hle : M₂ ≤ M₁ := heq ▸ le_sup_right
            exact hb_notM₁ (hle hb_M₂))
          have hmul := Subgroup.relIndex_mul_index (le_sup_left : M₁ ≤ M₁ ⊔ M₂)
          rw [hM₁idx] at hmul
          have hdiv : (M₁ ⊔ M₂).index ∣ p := ⟨M₁.relIndex (M₁ ⊔ M₂), hmul.symm.trans (mul_comm _ _)⟩
          rcases hp.eq_one_or_self_of_dvd _ hdiv with h1 | hp'
          · exact Subgroup.index_eq_one.mp h1
          · exfalso
            rw [hp'] at hmul
            have hrel : M₁.relIndex (M₁ ⊔ M₂) = 1 :=
              Nat.eq_of_mul_eq_mul_right hp.pos (by simpa using hmul)
            have heq : M₁ = M₁ ⊔ M₂ := le_antisymm le_sup_left (Subgroup.relIndex_eq_one.mp hrel)
            exact hlt.ne heq
        have hM₁_inf_M₂ : M₁ ⊓ M₂ = Subgroup.center G := by
          apply le_antisymm
          · intro z ⟨hz₁, hz₂⟩
            rw [Subgroup.mem_center_iff]
            intro g
            have hg : g ∈ M₁ ⊔ M₂ := by rw [hM₁_sup_M₂]; trivial
            rw [Subgroup.sup_eq_closure] at hg
            refine Subgroup.closure_induction (p := fun x _ => x * z = z * x) ?_ ?_ ?_ ?_ hg
            · intro x hx
              rcases hx with hx₁ | hx₂
              · exact congrArg Subtype.val (hab_all M₁ hM₁norm hM₁idx ⟨x, hx₁⟩ ⟨z, hz₁⟩)
              · exact congrArg Subtype.val (hab_all M₂ hM₂norm hM₂idx ⟨x, hx₂⟩ ⟨z, hz₂⟩)
            · simp
            · intro x y _ _ ihx ihy; rw [mul_assoc, ihy, ← mul_assoc, ihx, mul_assoc]
            · intro x _ ihx
              calc x⁻¹ * z = x⁻¹ * (z * x) * x⁻¹ := by group
                _ = x⁻¹ * (x * z) * x⁻¹ := by rw [← ihx]
                _ = z * x⁻¹ := by group
          · exact le_inf (hZle_all M₁ hM₁norm hM₁idx) (hZle_all M₂ hM₂norm hM₂idx)
        -- Pick a ∈ M₁ \ M₂
        have hnot_M₁_le_M₂ : ¬ M₁ ≤ M₂ := by
          intro hle
          have hcard₁ : Nat.card M₁ = Nat.card M₂ := by
            have h1 := M₁.index_mul_card
            have h2 := M₂.index_mul_card
            rw [hM₁idx] at h1; rw [hM₂idx] at h2
            exact Nat.eq_of_mul_eq_mul_left hp.pos (h1.trans h2.symm)
          have hlt : M₁ < M₂ := lt_of_le_of_ne hle hM₁_ne_M₂
          have := natCard_lt_of_lt_subgroup hlt
          omega
        obtain ⟨a, ha_M₁, ha_notM₂⟩ : ∃ a ∈ M₁, a ∉ M₂ := by
          by_contra hall; push Not at hall; exact hnot_M₁_le_M₂ hall
        -- Define commutator c = a⁻¹ * b⁻¹ * a * b ∈ Z(G)
        let c : G := a⁻¹ * b⁻¹ * a * b
        have hc_ZG : c ∈ Subgroup.center G := by
          rw [← hM₁_inf_M₂]
          refine ⟨?_, ?_⟩
          · have h1 : b⁻¹ * a * b ∈ M₁ := by simpa using hM₁norm.conj_mem a ha_M₁ b⁻¹
            have h2 : a⁻¹ * (b⁻¹ * a * b) ∈ M₁ := M₁.mul_mem (M₁.inv_mem ha_M₁) h1
            simpa [c, mul_assoc] using h2
          · have h1 : a⁻¹ * b⁻¹ * a ∈ M₂ := by
              simpa using hM₂norm.conj_mem b⁻¹ (M₂.inv_mem hb_M₂) a⁻¹
            exact M₂.mul_mem h1 hb_M₂
        have hba : b⁻¹ * a * b = a * c := by simp [c]; group
        have hc_pow_p : c ^ p = 1 := by
          have hiter : ∀ k : ℕ, b⁻¹ ^ k * a * b ^ k = a * c ^ k := by
            intro k; induction k with
            | zero => simp
            | succ k ihk =>
              have hcomm : b⁻¹ * c ^ k = c ^ k * b⁻¹ :=
                Subgroup.mem_center_iff.mp ((Subgroup.center G).pow_mem hc_ZG k) b⁻¹
              have hcomm2 : c ^ k * b = b * c ^ k :=
                (Subgroup.mem_center_iff.mp ((Subgroup.center G).pow_mem hc_ZG k) b).symm
              calc b⁻¹ ^ (k + 1) * a * b ^ (k + 1)
                  = b⁻¹ * (b⁻¹ ^ k * a * b ^ k) * b := by rw [pow_succ', pow_succ]; group
                _ = b⁻¹ * (a * c ^ k) * b := by rw [ihk]
                _ = b⁻¹ * a * (c ^ k * b) := by group
                _ = b⁻¹ * a * (b * c ^ k) := by rw [hcomm2]
                _ = (b⁻¹ * a * b) * c ^ k := by group
                _ = (a * c) * c ^ k := by rw [hba]
                _ = a * c ^ (k + 1) := by rw [pow_succ', mul_assoc]
          have hbp_M₁ : b ^ p ∈ M₁ := pow_mem_of_index_prime M₁ hM₁idx b
          have hcomm_bp : b ^ p * a = a * b ^ p :=
            congrArg Subtype.val (hab_all M₁ hM₁norm hM₁idx ⟨b ^ p, hbp_M₁⟩ ⟨a, ha_M₁⟩)
          have h1 : b⁻¹ ^ p * a * b ^ p = a := by
            rw [inv_pow]; calc (b ^ p)⁻¹ * a * b ^ p = (b ^ p)⁻¹ * (a * b ^ p) := by group
              _ = (b ^ p)⁻¹ * (b ^ p * a) := by rw [← hcomm_bp]
              _ = a := by group
          have h2 : a * c ^ p = a * 1 := by rw [← hiter p, h1, mul_one]
          exact mul_left_cancel h2
        -- Step 3b: Every commutator [g, h] lies in Z(G) (in fact in ⟨c⟩), and every normal index-p M
        -- has [M : Z(G)] = p, and every M = ⟨Z(G), u⟩ for any u ∈ M \ Z(G)
        have hZ_idx_M : ∀ (M : Subgroup G), M.Normal → M.index = p →
            ((Subgroup.center G).subgroupOf M).index = p := by
          intro M hMn hMi
          have hZ_idx_G : (Subgroup.center G).index = p * p := by
            rw [← hM₁_inf_M₂]
            have h1 := Subgroup.relIndex_mul_index (inf_le_left : M₁ ⊓ M₂ ≤ M₁)
            rw [hM₁idx] at h1
            -- M₁.relIndex (M₁ ⊓ M₂) = [M₁ : M₁ ⊓ M₂] = [M₁ ⊔ M₂ : M₂] = M₂.index = p
            have hrel : (M₁ ⊓ M₂).relIndex M₁ = p := by
              rw [Subgroup.relIndex, Subgroup.index_eq_card]
              -- bijection M₁ ⧸ (M₁ ⊓ M₂) ≃ G ⧸ M₂
              let f : M₁ ⧸ ((M₁ ⊓ M₂).subgroupOf M₁) → G ⧸ M₂ :=
                Quotient.lift (fun m : M₁ => QuotientGroup.mk (m : G)) (by
                  intro m₁ m₂ hrel
                  have hrel' := QuotientGroup.leftRel_apply.mp hrel
                  rw [QuotientGroup.eq]
                  exact hrel'.2)
              have hfinj : Function.Injective f := by
                intro q₁ q₂ hq
                obtain ⟨m₁, rfl⟩ := Quotient.exists_rep q₁
                obtain ⟨m₂, rfl⟩ := Quotient.exists_rep q₂
                have h2 := QuotientGroup.eq.mp hq
                change QuotientGroup.mk m₁ = QuotientGroup.mk m₂
                rw [QuotientGroup.eq]
                exact ⟨(m₁⁻¹ * m₂).2, h2⟩
              have hfsurj : Function.Surjective f := by
                intro q
                obtain ⟨g, rfl⟩ := Quotient.exists_rep q
                have hg : g ∈ M₁ ⊔ M₂ := by rw [hM₁_sup_M₂]; trivial
                have hmul_mem : g ∈ (M₁ : Set G) * (M₂ : Set G) := by
                  rw [← Subgroup.normal_mul M₁ M₂]; exact hg
                obtain ⟨m₁, hm₁, m₂, hm₂, rfl⟩ := Set.mem_mul.mp hmul_mem
                refine ⟨QuotientGroup.mk ⟨m₁, hm₁⟩, ?_⟩
                change QuotientGroup.mk m₁ = QuotientGroup.mk (m₁ * m₂)
                rw [QuotientGroup.eq]
                simpa [mul_assoc] using hm₂
              rw [Nat.card_congr (Equiv.ofBijective f ⟨hfinj, hfsurj⟩), ← Subgroup.index_eq_card, hM₂idx]
            rw [hrel] at h1
            exact h1.symm
          have hmul := Subgroup.relIndex_mul_index (hZle_all M hMn hMi)
          rw [hMi, hZ_idx_G] at hmul
          have hrel := Nat.eq_of_mul_eq_mul_right hp.pos hmul
          rwa [Subgroup.relIndex] at hrel
        -- Every commutator in G lies in Z(G)
        have hcomm_in_ZG : ∀ g h : G, g⁻¹ * h⁻¹ * g * h ∈ Subgroup.center G := by
          -- G ⧸ Z(G) is generated by a and b which commute mod Z(G), so G ⧸ Z(G) is abelian!
          let qZ := QuotientGroup.mk' (Subgroup.center G)
          have hqZ_ab : ∀ x y : G ⧸ Subgroup.center G, x * y = y * x := by
            have hM₁_rep : ∀ m : M₁, ∃ (z : Subgroup.center G) (i : Fin p), (m : G) = (z : G) * a ^ (i : ℕ) := by
              intro m
              have ha_notZ : (⟨a, ha_M₁⟩ : M₁) ∉ (Subgroup.center G).subgroupOf M₁ := by
                intro hmem; exact ha_notM₂ (hZle_all M₂ hM₂norm hM₂idx hmem)
              have : ((Subgroup.center G).subgroupOf M₁).Normal :=
                Subgroup.Normal.subgroupOf inferInstance M₁
              obtain ⟨⟨z, i⟩, hm, _⟩ := existsUnique_mul_pow_of_index_prime hp
                ((Subgroup.center G).subgroupOf M₁) (hZ_idx_M M₁ hM₁norm hM₁idx) ha_notZ m
              exact ⟨⟨z.1, z.2⟩, i, congrArg Subtype.val hm⟩
            have hqZ_rep : ∀ x : G ⧸ Subgroup.center G, ∃ i j : ℕ, x = qZ a ^ i * qZ b ^ j := by
              intro x
              obtain ⟨g, rfl⟩ := QuotientGroup.mk'_surjective _ x
              obtain ⟨⟨m, j⟩, rfl, _⟩ := existsUnique_mul_pow_of_index_prime hp M₁ hM₁idx hb_notM₁ g
              obtain ⟨z, i, hm⟩ := hM₁_rep m
              refine ⟨i.val, j.val, ?_⟩
              rw [hm, map_mul, map_mul, map_pow, map_pow]
              have hz1 : qZ (z : G) = 1 := (QuotientGroup.eq_one_iff (z : G)).mpr z.2
              rw [hz1, one_mul]
            have hqab : qZ a * qZ b = qZ b * qZ a := by
              have h1 : qZ c = 1 := (QuotientGroup.eq_one_iff c).mpr hc_ZG
              have h2 : (qZ a)⁻¹ * (qZ b)⁻¹ * qZ a * qZ b = 1 := by
                simpa [c, map_mul, map_inv] using h1
              calc qZ a * qZ b = (qZ b * qZ a) * ((qZ a)⁻¹ * (qZ b)⁻¹ * qZ a * qZ b) := by group
                _ = qZ b * qZ a := by rw [h2, mul_one]
            have hqab_pow : ∀ i j : ℕ, qZ a ^ i * qZ b ^ j = qZ b ^ j * qZ a ^ i := by
              intro i j
              have h1 : ∀ k : ℕ, qZ a ^ k * qZ b = qZ b * qZ a ^ k := by
                intro k; induction k with
                | zero => simp
                | succ k ihk => rw [pow_succ, mul_assoc, hqab, ← mul_assoc, ihk, mul_assoc]
              induction j with
              | zero => simp
              | succ j ihj => rw [pow_succ, ← mul_assoc, ihj, mul_assoc, h1, ← mul_assoc]
            intro x y
            obtain ⟨i₁, j₁, rfl⟩ := hqZ_rep x
            obtain ⟨i₂, j₂, rfl⟩ := hqZ_rep y
            calc qZ a ^ i₁ * qZ b ^ j₁ * (qZ a ^ i₂ * qZ b ^ j₂)
                = qZ a ^ i₁ * (qZ b ^ j₁ * qZ a ^ i₂) * qZ b ^ j₂ := by group
              _ = qZ a ^ i₁ * (qZ a ^ i₂ * qZ b ^ j₁) * qZ b ^ j₂ := by rw [hqab_pow]
              _ = (qZ a ^ i₁ * qZ a ^ i₂) * (qZ b ^ j₁ * qZ b ^ j₂) := by group
              _ = (qZ a ^ i₂ * qZ a ^ i₁) * (qZ b ^ j₂ * qZ b ^ j₁) := by
                    congr 1
                    · rw [← pow_add, add_comm i₁ i₂, pow_add]
                    · rw [← pow_add, add_comm j₁ j₂, pow_add]
              _ = qZ a ^ i₂ * (qZ a ^ i₁ * qZ b ^ j₂) * qZ b ^ j₁ := by group
              _ = qZ a ^ i₂ * (qZ b ^ j₂ * qZ a ^ i₁) * qZ b ^ j₁ := by rw [hqab_pow]
              _ = qZ a ^ i₂ * qZ b ^ j₂ * (qZ a ^ i₁ * qZ b ^ j₁) := by group
          intro g h
          rw [← QuotientGroup.eq_one_iff]
          change qZ (g⁻¹ * h⁻¹ * g * h) = 1
          rw [map_mul, map_mul, map_mul, map_inv, map_inv]
          have := hqZ_ab (qZ g) (qZ h)
          calc (qZ g)⁻¹ * (qZ h)⁻¹ * qZ g * qZ h
              = (qZ g)⁻¹ * (qZ h)⁻¹ * (qZ h * qZ g) := by rw [mul_assoc _ (qZ g), this]
            _ = 1 := by group
        -- Helper: for any normal index-p M, x ∉ M, and m : Z(M),
        -- normMap p M x m = m^p * [m, x]^(p*(p-1)/2) and [m, x]^p = 1
        have hnorm_formula : ∀ (M : Subgroup G) [M.Normal] (hMi : M.index = p) (x : G)
            (m : Subgroup.center M),
            ((normMap p M x m : Subgroup.center M) : G) =
              (m : G) ^ p * ((m : G)⁻¹ * x⁻¹ * (m : G) * x) ^ (p * (p - 1) / 2) := by
          intro M hMn hMi x m
          let d : G := (m : G)⁻¹ * x⁻¹ * (m : G) * x
          have hd_ZG : d ∈ Subgroup.center G := hcomm_in_ZG (m : G) x
          have hiter : ∀ k : ℕ, ((((conjInvOnCenter M x)^[k]) m : Subgroup.center M) : G) =
              (m : G) * d ^ k := by
            intro k; induction k with
            | zero => simp
            | succ k ihk =>
              rw [Function.iterate_succ_apply']
              change x⁻¹ * ((((conjInvOnCenter M x)^[k]) m : Subgroup.center M) : G) * x = _
              rw [ihk]
              have hcomm_d : x⁻¹ * d ^ k * x = d ^ k := by
                have hc := Subgroup.mem_center_iff.mp ((Subgroup.center G).pow_mem hd_ZG k) x
                calc x⁻¹ * d ^ k * x = x⁻¹ * (d ^ k * x) := by group
                  _ = x⁻¹ * (x * d ^ k) := by rw [← hc]
                  _ = d ^ k := by group
              have hxm : x⁻¹ * (m : G) * x = (m : G) * d := by simp [d]; group
              calc x⁻¹ * ((m : G) * d ^ k) * x = (x⁻¹ * (m : G) * x) * (x⁻¹ * d ^ k * x) := by group
                _ = ((m : G) * d) * d ^ k := by rw [hxm, hcomm_d]
                _ = (m : G) * d ^ (k + 1) := by rw [pow_succ', mul_assoc]
          have hprod_gen : ∀ k : ℕ,
              ((∏ j ∈ Finset.range k, ((conjInvOnCenter M x)^[j]) m : Subgroup.center M) : G) =
              (m : G) ^ k * d ^ (k * (k - 1) / 2) := by
            intro k; induction k with
            | zero => simp
            | succ k ihk =>
              rw [Finset.prod_range_succ, Subgroup.coe_mul, Subgroup.coe_mul, ihk, hiter k]
              have hcomm_d : d ^ (k * (k - 1) / 2) * (m : G) = (m : G) * d ^ (k * (k - 1) / 2) :=
                (Subgroup.mem_center_iff.mp ((Subgroup.center G).pow_mem hd_ZG _) (m : G)).symm
              have harith : k * (k - 1) / 2 + k = (k + 1) * k / 2 := by
                have h2 : 2 ∣ k * (k - 1) := by
                  rcases Nat.even_or_odd k with ⟨t, rfl⟩ | ⟨t, rfl⟩
                  · exact ⟨t * (t + t - 1), by ring⟩
                  · exact ⟨(2 * t + 1) * t, by simp; ring⟩
                obtain ⟨t, ht⟩ := h2
                have h3 : (k + 1) * k = 2 * (t + k) := by
                  cases k with
                  | zero => simp at ht; omega
                  | succ m => simp only [Nat.add_sub_cancel] at ht; linarith
                rw [ht, h3, Nat.mul_div_cancel_left _ (by decide), Nat.mul_div_cancel_left _ (by decide)]
              calc (m : G) ^ k * d ^ (k * (k - 1) / 2) * ((m : G) * d ^ k)
                  = (m : G) ^ k * (d ^ (k * (k - 1) / 2) * (m : G)) * d ^ k := by group
                _ = (m : G) ^ k * ((m : G) * d ^ (k * (k - 1) / 2)) * d ^ k := by rw [hcomm_d]
                _ = (m : G) ^ (k + 1) * d ^ (k * (k - 1) / 2 + k) := by rw [pow_succ, pow_add]; group
                _ = (m : G) ^ (k + 1) * d ^ ((k + 1) * k / 2) := by rw [harith]
          have hfin : (normMap p M x m : Subgroup.center M) =
              ∏ j ∈ Finset.range p, ((conjInvOnCenter M x)^[j]) m :=
            Fin.prod_univ_eq_prod_range (fun j => ((conjInvOnCenter M x)^[j]) m) p
          rw [hfin, hprod_gen p]
        -- Helper: [g, h]^p = 1 for all g, h ∈ G (since g^p ∈ Z(G) for all g ∈ G!)
        have hcomm_pow_p : ∀ g h : G, (g⁻¹ * h⁻¹ * g * h) ^ p = 1 := by
          intro g h
          let d := g⁻¹ * h⁻¹ * g * h
          have hd_ZG : d ∈ Subgroup.center G := hcomm_in_ZG g h
          have hiter : ∀ k : ℕ, h⁻¹ ^ k * g * h ^ k = g * d ^ k := by
            intro k; induction k with
            | zero => simp
            | succ k ihk =>
              have hc := Subgroup.mem_center_iff.mp ((Subgroup.center G).pow_mem hd_ZG k) h
              calc h⁻¹ ^ (k + 1) * g * h ^ (k + 1)
                  = h⁻¹ * (h⁻¹ ^ k * g * h ^ k) * h := by rw [pow_succ', pow_succ]; group
                _ = h⁻¹ * (g * d ^ k) * h := by rw [ihk]
                _ = (h⁻¹ * g * h) * (h⁻¹ * d ^ k * h) := by group
                _ = (g * d) * d ^ k := by
                      have h1 : h⁻¹ * g * h = g * d := by simp [d]; group
                      have h2 : h⁻¹ * d ^ k * h = d ^ k := by
                        calc h⁻¹ * d ^ k * h = h⁻¹ * (d ^ k * h) := by group
                          _ = h⁻¹ * (h * d ^ k) := by rw [← hc]
                          _ = d ^ k := by group
                      rw [h1, h2]
                _ = g * d ^ (k + 1) := by rw [pow_succ', mul_assoc]
          have hhp_ZG : h ^ p ∈ Subgroup.center G := by
            rw [← hM₁_inf_M₂]
            exact ⟨pow_mem_of_index_prime M₁ hM₁idx h, pow_mem_of_index_prime M₂ hM₂idx h⟩
          have hcomm_hp := Subgroup.mem_center_iff.mp hhp_ZG g
          have h1 : h⁻¹ ^ p * g * h ^ p = g := by
            rw [inv_pow]
            calc (h ^ p)⁻¹ * g * h ^ p = (h ^ p)⁻¹ * (g * h ^ p) := by group
              _ = (h ^ p)⁻¹ * (h ^ p * g) := by rw [← hcomm_hp]
              _ = g := by group
          have h2 : g * d ^ p = g * 1 := by rw [← hiter p, h1, mul_one]
          exact mul_left_cancel h2
        -- Helper: (u * v)^p = u^p * v^p * [v, u]^(p*(p-1)/2) (actually [u, v]^(p*(p-1)/2) with u⁻¹ v⁻¹ u v)
        have hmul_pow_comm : ∀ u v : G,
            (u * v) ^ p = u ^ p * v ^ p * (v⁻¹ * u⁻¹ * v * u) ^ (p * (p - 1) / 2) := by
          intro u v
          let d := v⁻¹ * u⁻¹ * v * u
          have hd_ZG : d ∈ Subgroup.center G := hcomm_in_ZG v u
          have hvu : v * u = u * v * d := by simp [d]; group
          have hgen : ∀ k : ℕ, (u * v) ^ k = u ^ k * v ^ k * d ^ (k * (k - 1) / 2) := by
            intro k; induction k with
            | zero => simp
            | succ k ihk =>
              rw [pow_succ, ihk]
              have hvk_u : v ^ k * u = u * v ^ k * d ^ k := by
                clear ihk
                induction k with
                | zero => simp
                | succ k ih =>
                  have hc : d ^ k * v = v * d ^ k :=
                    (Subgroup.mem_center_iff.mp ((Subgroup.center G).pow_mem hd_ZG k) v).symm
                  calc v ^ (k + 1) * u = v * (v ^ k * u) := by rw [pow_succ', mul_assoc]
                    _ = v * (u * v ^ k * d ^ k) := by rw [ih]
                    _ = (v * u) * v ^ k * d ^ k := by group
                    _ = (u * v * d) * v ^ k * d ^ k := by rw [hvu]
                    _ = u * v * (d * v ^ k) * d ^ k := by group
                    _ = u * v * (v ^ k * d) * d ^ k := by
                          have hdv : d * v ^ k = v ^ k * d :=
                            (Subgroup.mem_center_iff.mp hd_ZG (v ^ k)).symm
                          rw [hdv]
                    _ = u * v ^ (k + 1) * d ^ (k + 1) := by rw [pow_succ', pow_succ']; group
              have hc1 : d ^ (k * (k - 1) / 2) * (u * v) = (u * v) * d ^ (k * (k - 1) / 2) :=
                (Subgroup.mem_center_iff.mp ((Subgroup.center G).pow_mem hd_ZG _) (u * v)).symm
              have hc2 : d ^ k * v = v * d ^ k :=
                (Subgroup.mem_center_iff.mp ((Subgroup.center G).pow_mem hd_ZG k) v).symm
              have harith : k * (k - 1) / 2 + k = (k + 1) * k / 2 := by
                have h2 : 2 ∣ k * (k - 1) := by
                  rcases Nat.even_or_odd k with ⟨t, rfl⟩ | ⟨t, rfl⟩
                  · exact ⟨t * (t + t - 1), by ring⟩
                  · exact ⟨(2 * t + 1) * t, by simp; ring⟩
                obtain ⟨t, ht⟩ := h2
                have h3 : (k + 1) * k = 2 * (t + k) := by
                  cases k with
                  | zero => simp at ht; omega
                  | succ m => simp only [Nat.add_sub_cancel] at ht; linarith
                rw [ht, h3, Nat.mul_div_cancel_left _ (by decide), Nat.mul_div_cancel_left _ (by decide)]
              calc u ^ k * v ^ k * d ^ (k * (k - 1) / 2) * (u * v)
                  = u ^ k * v ^ k * ((u * v) * d ^ (k * (k - 1) / 2)) := by rw [mul_assoc, hc1]
                _ = u ^ k * (v ^ k * u) * v * d ^ (k * (k - 1) / 2) := by group
                _ = u ^ k * (u * v ^ k * d ^ k) * v * d ^ (k * (k - 1) / 2) := by rw [hvk_u]
                _ = u ^ (k + 1) * v ^ k * (d ^ k * v) * d ^ (k * (k - 1) / 2) := by rw [pow_succ]; group
                _ = u ^ (k + 1) * v ^ k * (v * d ^ k) * d ^ (k * (k - 1) / 2) := by rw [hc2]
                _ = u ^ (k + 1) * (v ^ k * v) * (d ^ k * d ^ (k * (k - 1) / 2)) := by group
                _ = u ^ (k + 1) * v ^ (k + 1) * (d ^ (k * (k - 1) / 2) * d ^ k) := by
                      rw [← pow_succ v k]; congr 1; rw [← pow_add, add_comm, pow_add]
                _ = u ^ (k + 1) * v ^ (k + 1) * d ^ ((k + 1) * k / 2) := by
                      rw [← pow_add, harith]
          exact hgen p
        -- Step 3c: Define Z^p ≤ Z(G) and finish using index [Z(G) : Z^p]
        let powP : Subgroup.center G →* Subgroup.center G :=
          { toFun := fun z => z ^ p
            map_one' := one_pow p
            map_mul' := fun z₁ z₂ => mul_pow z₁ z₂ p }
        let Zp : Subgroup (Subgroup.center G) := powP.range
        have hZG_pgroup : IsPGroup p (Subgroup.center G) := hG.to_subgroup (Subgroup.center G)
        have hZG_card_gt1 : 1 < Nat.card (Subgroup.center G) := by
          obtain ⟨z, hz, hz1⟩ := IsConcreteLE.exists_of_lt hG.bot_lt_center
          have : Nontrivial (Subgroup.center G) := ⟨⟨⟨z, hz⟩, 1, fun h => hz1 (congrArg Subtype.val h)⟩⟩
          exact Finite.one_lt_card
        have hZp_lt_top : Zp < ⊤ := by
          refine lt_of_le_of_ne le_top ?_
          intro htop
          obtain ⟨w, hw⟩ := exists_not_pow_of_pgroup hp hZG_pgroup hZG_card_gt1
          have hw_mem : w ∈ Zp := by rw [htop]; trivial
          obtain ⟨z, hz⟩ := hw_mem
          exact hw z hz
        -- Helper: if for some normal index-p M and x ∉ M and u ∈ M \ Z(G),
        -- normMap p M x u ∈ Zp, then normMap p M x lands in Zp < Z(G), done!
        have hfinish_in_Zp : ∀ (M : Subgroup G) [M.Normal] (hMi : M.index = p)
            (x : G) (hx : x ∉ M) (u : M) (hu_notZ : (u : G) ∉ Subgroup.center G),
            (∃ w ∈ Zp, (w : G) = ((normMap p M x ⟨u, by
              rw [Subgroup.mem_center_iff]; intro m; exact hab_all M ‹_› hMi m u⟩ : Subgroup.center M) : G)) →
            ∃ φ : MulAut G, φ ∉ (MulAut.conj (G := G)).range ∧
              (∃ k : ℕ, orderOf φ = p ^ k) ∧ (∀ z ∈ Subgroup.center G, φ z = z) := by
          intro M hMn hMi x hx u hu_notZ ⟨w₀, hw₀_Zp, hw₀_eq⟩
          obtain ⟨z_miss, _, hz_miss_notZp⟩ := IsConcreteLE.exists_of_lt hZp_lt_top
          refine nonInner_of_norm_ne_center hp hG M hMi hx (hZle_all M hMn hMi) ⟨z_miss.1, z_miss.2, ?_⟩
          intro m hmeq
          have : ((Subgroup.center G).subgroupOf M).Normal :=
            Subgroup.Normal.subgroupOf inferInstance M
          obtain ⟨⟨zM, i⟩, hm_rep, _⟩ := existsUnique_mul_pow_of_index_prime hp
            ((Subgroup.center G).subgroupOf M) (hZ_idx_M M hMn hMi) hu_notZ m.1
          have hzM_ZM : zM.1 ∈ Subgroup.center M := by
            rw [Subgroup.mem_center_iff]; intro m'; exact hab_all M hMn hMi m' zM.1
          have hu_ZM : u ∈ Subgroup.center M := by
            rw [Subgroup.mem_center_iff]; intro m'; exact hab_all M hMn hMi m' u
          have hm_eq_ZM : m = ⟨zM.1, hzM_ZM⟩ * ⟨u, hu_ZM⟩ ^ (i : ℕ) := by
            ext; exact congrArg Subtype.val hm_rep
          rw [hm_eq_ZM, map_mul, map_pow] at hmeq
          have hzM_norm : ((normMap p M x ⟨zM.1, hzM_ZM⟩ : Subgroup.center M) : G) = (zM.1 : G) ^ p := by
            rw [hnorm_formula M hMi x ⟨zM.1, hzM_ZM⟩]
            have hc1 : (zM.1 : G)⁻¹ * x⁻¹ * (zM.1 : G) * x = 1 := by
              have hcm : (zM.1 : G) * x = x * (zM.1 : G) := (Subgroup.mem_center_iff.mp zM.2 x).symm
              calc (zM.1 : G)⁻¹ * x⁻¹ * (zM.1 : G) * x = (zM.1 : G)⁻¹ * (x⁻¹ * (zM.1 : G) * x) := by group
                _ = (zM.1 : G)⁻¹ * (zM.1 : G) := by
                      have : x⁻¹ * (zM.1 : G) * x = (zM.1 : G) := by
                        calc x⁻¹ * (zM.1 : G) * x = x⁻¹ * ((zM.1 : G) * x) := by group
                          _ = x⁻¹ * (x * (zM.1 : G)) := by rw [hcm]
                          _ = (zM.1 : G) := by group
                      rw [this]
                _ = 1 := by group
            rw [hc1, one_pow, mul_one]
          have hz_miss_in : z_miss ∈ Zp := by
            have h1 : (⟨zM.1, zM.2⟩ : Subgroup.center G) ^ p * w₀ ^ (i : ℕ) = z_miss := by
              ext
              simp only [Subgroup.coe_mul, Subgroup.coe_pow]
              rw [← hzM_norm, hw₀_eq]
              simpa using hmeq
            rw [← h1]
            exact Zp.mul_mem ⟨⟨zM.1, zM.2⟩, rfl⟩ (Zp.pow_mem hw₀_Zp (i : ℕ))
          exact hz_miss_notZp hz_miss_in
        -- Helper: construct normal index-p subgroup ⟨Z(G), u⟩ for any u ∉ Z(G)
        have hmk_M : ∀ u : G, u ∉ Subgroup.center G →
            ∃ M : Subgroup G, M.Normal ∧ M.index = p ∧ u ∈ M := by
          intro u hu_notZ
          let M := Subgroup.closure ({u} ∪ (Subgroup.center G : Set G))
          have hZ_le_M : Subgroup.center G ≤ M :=
            fun z hz => Subgroup.subset_closure (Or.inr hz)
          have hM_norm : M.Normal := by
            constructor
            intro m hm g
            have hcomm : m⁻¹ * g * m * g⁻¹ ∈ Subgroup.center G := by
              simpa using hcomm_in_ZG m g⁻¹
            have : g * m * g⁻¹ = m * (m⁻¹ * g * m * g⁻¹) := by group
            rw [this]
            exact M.mul_mem hm (hZ_le_M hcomm)
          -- Show M < ⊤ (since M is abelian) and [M : Z(G)] = p, hence M.index = p
          have hM_ab : ∀ x y : M, x * y = y * x := by
            have hgen_comm : ∀ x ∈ ({u} ∪ (Subgroup.center G : Set G)),
                ∀ y ∈ ({u} ∪ (Subgroup.center G : Set G)), x * y = y * x := by
              intro x hx y hy
              rcases hx with rfl | hxZ
              · rcases hy with rfl | hyZ
                · rfl
                · exact Subgroup.mem_center_iff.mp hyZ x
              · exact (Subgroup.mem_center_iff.mp hxZ y).symm
            have h1 : ∀ x ∈ M, ∀ y ∈ ({u} ∪ (Subgroup.center G : Set G)), x * y = y * x := by
              intro x hx
              refine Subgroup.closure_induction ?_ ?_ ?_ ?_ hx
              · intro x hx y hy; exact hgen_comm x hx y hy
              · intro y _; simp
              · intro x₁ x₂ _ _ ih₁ ih₂ y hy
                rw [mul_assoc, ih₂ y hy, ← mul_assoc, ih₁ y hy, mul_assoc]
              · intro x _ ih y hy
                have := ih y hy
                calc x⁻¹ * y = x⁻¹ * (y * x) * x⁻¹ := by group
                  _ = x⁻¹ * (x * y) * x⁻¹ := by rw [← this]
                  _ = y * x⁻¹ := by group
            intro ⟨x, hx⟩ ⟨y, hy⟩; ext
            refine Subgroup.closure_induction (p := fun y _ => x * y = y * x) ?_ ?_ ?_ ?_ hy
            · intro y hy; exact h1 x hx y hy
            · simp
            · intro y₁ y₂ _ _ ih₁ ih₂; rw [← mul_assoc, ih₁, mul_assoc, ih₂, ← mul_assoc]
            · intro y _ ih
              calc x * y⁻¹ = y⁻¹ * (y * x) * y⁻¹ := by group
                _ = y⁻¹ * (x * y) * y⁻¹ := by rw [← ih]
                _ = y⁻¹ * x := by group
          have hM_lt_top : M < ⊤ := lt_of_le_of_ne le_top (fun htop => hnonab (fun g₁ g₂ =>
            congrArg Subtype.val (hM_ab ⟨g₁, htop ▸ trivial⟩ ⟨g₂, htop ▸ trivial⟩)))
          have hZ_lt_M : Subgroup.center G < M :=
            lt_of_le_of_ne hZ_le_M (fun heq => hu_notZ (heq ▸ Subgroup.subset_closure (Or.inl rfl)))
          have hZ_idx_G : (Subgroup.center G).index = p * p := by
            have h1 := Subgroup.relIndex_mul_index (hZle_all M₁ hM₁norm hM₁idx)
            rw [hM₁idx] at h1
            have h2 := hZ_idx_M M₁ hM₁norm hM₁idx
            rw [Subgroup.relIndex] at h1
            rw [h2] at h1
            exact h1.symm
          have hmul := Subgroup.relIndex_mul_index hZ_le_M
          rw [hZ_idx_G] at hmul
          have hM_idx_ne1 : M.index ≠ 1 := fun h1 => hM_lt_top.ne (Subgroup.index_eq_one.mp h1)
          have hrel_ne1 : (Subgroup.center G).relIndex M ≠ 1 := fun h1 =>
            hZ_lt_M.ne (le_antisymm hZ_le_M (Subgroup.relIndex_eq_one.mp h1))
          have hM_idx_dvd : M.index ∣ p ^ 2 := by
            rw [sq]; exact ⟨(Subgroup.center G).relIndex M, hmul.symm.trans (mul_comm _ _)⟩
          obtain ⟨j, hjle, hj⟩ := (Nat.dvd_prime_pow hp).mp hM_idx_dvd
          have hj1 : j = 1 := by
            rcases (show j = 0 ∨ j = 1 ∨ j = 2 by omega) with rfl | rfl | rfl
            · exfalso; rw [pow_zero] at hj; exact hM_idx_ne1 hj
            · rfl
            · exfalso
              rw [hj, sq] at hmul
              have hrel1 : (Subgroup.center G).relIndex M = 1 :=
                Nat.eq_of_mul_eq_mul_right (mul_pos hp.pos hp.pos) (by simpa using hmul)
              exact hrel_ne1 hrel1
          rw [hj1, pow_one] at hj
          exact ⟨M, hM_norm, hj, Subgroup.subset_closure (Or.inl rfl)⟩
        -- Now split on [Z(G) : Zp] > p vs [Z(G) : Zp] = p
        have hZp_idx_pgroup : IsPGroup p (Subgroup.center G ⧸ Zp) :=
          hZG_pgroup.of_surjective (QuotientGroup.mk' Zp) (QuotientGroup.mk'_surjective Zp)
        obtain ⟨e, he⟩ := IsPGroup.iff_card.mp hZp_idx_pgroup
        have he_pos : 1 ≤ e := by
          by_contra h0; have : e = 0 := by omega
          subst this; rw [pow_zero] at he
          have : Zp.index = 1 := by rw [Subgroup.index_eq_card, he]
          exact hZp_lt_top.ne (Subgroup.index_eq_one.mp this)
        by_cases he_gt1 : 1 < e
        · -- [Z(G) : Zp] ≥ p²: normMap p M₁ b cannot surject onto Z(G)!
          have ha_ZM₁ : (⟨a, ha_M₁⟩ : M₁) ∈ Subgroup.center M₁ := by
            rw [Subgroup.mem_center_iff]; intro m; exact hab_all M₁ hM₁norm hM₁idx m ⟨a, ha_M₁⟩
          let img := (normMap p M₁ b ⟨⟨a, ha_M₁⟩, ha_ZM₁⟩ : Subgroup.center M₁)
          have himg_ZG : (img : G) ∈ Subgroup.center G := by
            rw [hnorm_formula M₁ hM₁idx b ⟨⟨a, ha_M₁⟩, ha_ZM₁⟩]
            have hap_ZG : a ^ p ∈ Subgroup.center G := by
              rw [← hM₁_inf_M₂]
              exact ⟨M₁.pow_mem ha_M₁ p, pow_mem_of_index_prime M₂ hM₂idx a⟩
            exact (Subgroup.center G).mul_mem hap_ZG
              ((Subgroup.center G).pow_mem (hcomm_in_ZG a b) _)
          let imgZ : Subgroup.center G := ⟨(img : G), himg_ZG⟩
          let S_img : Subgroup (Subgroup.center G) := Zp ⊔ Subgroup.zpowers imgZ
          -- |S_img / Zp| ≤ p < p^e = |Z(G) / Zp|, so S_img < ⊤
          have hS_lt_top : S_img < ⊤ := by
            refine lt_of_le_of_ne le_top ?_
            intro htop
            have hsurj : Function.Surjective
                (fun i : Fin p => (QuotientGroup.mk' Zp imgZ) ^ (i : ℕ)) := by
              intro q
              obtain ⟨z, rfl⟩ := QuotientGroup.mk'_surjective Zp q
              have hzS : z ∈ S_img := by rw [htop]; trivial
              have hmul_mem : z ∈ (Zp : Set (Subgroup.center G)) *
                  (Subgroup.zpowers imgZ : Set (Subgroup.center G)) := by
                rw [← Subgroup.normal_mul Zp (Subgroup.zpowers imgZ)]
                exact hzS
              obtain ⟨z₁, hz₁, z₂, ⟨k, rfl⟩, rfl⟩ := Set.mem_mul.mp hmul_mem
              have hq1 : QuotientGroup.mk' Zp z₁ = 1 := (QuotientGroup.eq_one_iff z₁).mpr hz₁
              have hpowp : (QuotientGroup.mk' Zp imgZ) ^ p = 1 := by
                rw [← map_pow]
                exact (QuotientGroup.eq_one_iff _).mpr ⟨imgZ, rfl⟩
              let i : ℕ := (k % (p : ℤ)).toNat
              have hi_lt : i < p := by
                have h0 := Int.emod_nonneg k (Nat.cast_ne_zero.mpr hp.ne_zero)
                have hlt := Int.emod_lt_of_pos k (Nat.cast_pos.mpr hp.pos)
                omega
              refine ⟨⟨i, hi_lt⟩, ?_⟩
              rw [map_mul, hq1, one_mul, map_zpow]
              have hord_dvd : orderOf (QuotientGroup.mk' Zp imgZ) ∣ p :=
                orderOf_dvd_iff_pow_eq_one.mpr hpowp
              have hi_cast : (i : ℤ) = k % (p : ℤ) :=
                Int.toNat_of_nonneg (Int.emod_nonneg k (Nat.cast_ne_zero.mpr hp.ne_zero))
              dsimp only
              rw [← zpow_natCast, hi_cast]
              have hmod_eq : (QuotientGroup.mk' Zp imgZ) ^ (k % (p : ℤ)) =
                  (QuotientGroup.mk' Zp imgZ) ^ k := by
                have hd : (orderOf (QuotientGroup.mk' Zp imgZ) : ℤ) ∣ (p : ℤ) := Int.ofNat_dvd.mpr hord_dvd
                have hrem : (k % (p : ℤ)) % (orderOf (QuotientGroup.mk' Zp imgZ) : ℤ) =
                    k % (orderOf (QuotientGroup.mk' Zp imgZ) : ℤ) := Int.emod_emod_of_dvd k hd
                rw [← zpow_mod_orderOf, hrem, zpow_mod_orderOf]
              exact hmod_eq
            have hle_card : Nat.card (Subgroup.center G ⧸ Zp) ≤ Nat.card (Fin p) :=
              Nat.card_le_card_of_surjective _ hsurj
            rw [he, Nat.card_fin] at hle_card
            have hlt : p ^ 1 < p ^ e := Nat.pow_lt_pow_right hp.one_lt he_gt1
            rw [pow_one] at hlt
            omega
          obtain ⟨z_miss, _, hz_miss_notS⟩ := IsConcreteLE.exists_of_lt hS_lt_top
          refine nonInner_of_norm_ne_center hp hG M₁ hM₁idx hb_notM₁ (hZle_all M₁ hM₁norm hM₁idx)
            ⟨z_miss.1, z_miss.2, ?_⟩
          intro m hmeq
          have : ((Subgroup.center G).subgroupOf M₁).Normal :=
            Subgroup.Normal.subgroupOf inferInstance M₁
          have ha_notZ : (⟨a, ha_M₁⟩ : M₁) ∉ (Subgroup.center G).subgroupOf M₁ :=
            fun hmem => ha_notM₂ (hZle_all M₂ hM₂norm hM₂idx hmem)
          obtain ⟨⟨zM, i⟩, hm_rep, _⟩ := existsUnique_mul_pow_of_index_prime hp
            ((Subgroup.center G).subgroupOf M₁) (hZ_idx_M M₁ hM₁norm hM₁idx) ha_notZ m.1
          have hzM_ZM : zM.1 ∈ Subgroup.center M₁ := by
            rw [Subgroup.mem_center_iff]; intro m'; exact hab_all M₁ hM₁norm hM₁idx m' zM.1
          have hm_eq_ZM : m = ⟨zM.1, hzM_ZM⟩ * ⟨⟨a, ha_M₁⟩, ha_ZM₁⟩ ^ (i : ℕ) := by
            ext; exact congrArg Subtype.val hm_rep
          rw [hm_eq_ZM, map_mul, map_pow] at hmeq
          have hzM_norm : ((normMap p M₁ b ⟨zM.1, hzM_ZM⟩ : Subgroup.center M₁) : G) = (zM.1 : G) ^ p := by
            rw [hnorm_formula M₁ hM₁idx b ⟨zM.1, hzM_ZM⟩]
            have hc1 : (zM.1 : G)⁻¹ * b⁻¹ * (zM.1 : G) * b = 1 := by
              have hcm : (zM.1 : G) * b = b * (zM.1 : G) := (Subgroup.mem_center_iff.mp zM.2 b).symm
              calc (zM.1 : G)⁻¹ * b⁻¹ * (zM.1 : G) * b = (zM.1 : G)⁻¹ * (b⁻¹ * ((zM.1 : G) * b)) := by group
                _ = (zM.1 : G)⁻¹ * (b⁻¹ * (b * (zM.1 : G))) := by rw [hcm]
                _ = 1 := by group
            rw [hc1, one_pow, mul_one]
          have hz_miss_in : z_miss ∈ S_img := by
            have h1 : (⟨zM.1, zM.2⟩ : Subgroup.center G) ^ p * imgZ ^ (i : ℕ) = z_miss := by
              ext; simp only [Subgroup.coe_mul, Subgroup.coe_pow]
              rw [← hzM_norm]; simpa [imgZ, img] using hmeq
            rw [← h1]
            exact S_img.mul_mem ((le_sup_left : Zp ≤ S_img) ⟨⟨zM.1, zM.2⟩, rfl⟩)
              ((le_sup_right : Subgroup.zpowers imgZ ≤ S_img) (Subgroup.pow_mem _ (Subgroup.mem_zpowers imgZ) _))
          exact hz_miss_notS hz_miss_in
        · -- [Z(G) : Zp] = p (e = 1)
          have he1 : e = 1 := by omega
          have hZp_idx : Zp.index = p := by rw [Subgroup.index_eq_card, he, he1, pow_one]
          have hap_ZG : a ^ p ∈ Subgroup.center G := by
            rw [← hM₁_inf_M₂]; exact ⟨M₁.pow_mem ha_M₁ p, pow_mem_of_index_prime M₂ hM₂idx a⟩
          have hbp_ZG : b ^ p ∈ Subgroup.center G := by
            rw [← hM₁_inf_M₂]; exact ⟨pow_mem_of_index_prime M₁ hM₁idx b, M₂.pow_mem hb_M₂ p⟩
          let apZ : Subgroup.center G := ⟨a ^ p, hap_ZG⟩
          let bpZ : Subgroup.center G := ⟨b ^ p, hbp_ZG⟩
          have ha_notZ : a ∉ Subgroup.center G := fun h => ha_notM₂ (hZle_all M₂ hM₂norm hM₂idx h)
          have hb_notZ : b ∉ Subgroup.center G := fun h => hb_notM₁ (hZle_all M₁ hM₁norm hM₁idx h)
          by_cases hp2 : p = 2
          · -- Subcase 3.2: p = 2
            let cZ : Subgroup.center G := ⟨c, hc_ZG⟩
            have hc_sq : c ^ 2 = 1 := by simpa [hp2] using hc_pow_p
            have hnorm2 : ∀ (M : Subgroup G) [M.Normal] (hMi : M.index = p) (x : G)
                (m : Subgroup.center M),
                ((normMap p M x m : Subgroup.center M) : G) =
                  (m : G) ^ 2 * ((m : G)⁻¹ * x⁻¹ * (m : G) * x) := by
              intro M hMn hMi x m
              rw [hnorm_formula M hMi x m, hp2]
              simp
            by_cases hc_in_Zp : cZ ∈ Zp
            · -- c ∈ Zp
              by_cases ha_in : apZ ∈ Zp
              · refine hfinish_in_Zp M₁ hM₁idx b hb_notM₁ ⟨a, ha_M₁⟩ ha_notZ ⟨apZ * cZ, Zp.mul_mem ha_in hc_in_Zp, ?_⟩
                rw [hnorm2 M₁ hM₁idx b]; simp [apZ, cZ, c, hp2]
              · by_cases hb_in : bpZ ∈ Zp
                · refine hfinish_in_Zp M₂ hM₂idx a ha_notM₂ ⟨b, hb_M₂⟩ hb_notZ
                    ⟨bpZ * cZ⁻¹, Zp.mul_mem hb_in (Zp.inv_mem hc_in_Zp), ?_⟩
                  rw [hnorm2 M₂ hM₂idx a]
                  have hba_comm : b⁻¹ * a⁻¹ * b * a = c⁻¹ := by
                    have h1 : (b⁻¹ * a⁻¹ * b * a) * c = 1 := by
                      simp only [c]; group
                    exact eq_inv_of_mul_eq_one_left h1
                  simp [bpZ, cZ, hba_comm, hp2]
                · -- Neither apZ nor bpZ in Zp; since [Z(G) : Zp] = 2, apZ * bpZ ∈ Zp!
                  have habp_in : apZ * bpZ ∈ Zp := by
                    have hq_card : Nat.card (Subgroup.center G ⧸ Zp) = 2 := by
                      rw [← Subgroup.index_eq_card, hZp_idx, hp2]
                    have hq_a : QuotientGroup.mk' Zp apZ ≠ 1 := fun h => ha_in ((QuotientGroup.eq_one_iff _).mp h)
                    have hq_b : QuotientGroup.mk' Zp bpZ ≠ 1 := fun h => hb_in ((QuotientGroup.eq_one_iff _).mp h)
                    have hord : orderOf (QuotientGroup.mk' Zp bpZ) = 2 := by
                      rw [← hp2]; exact orderOf_mk_of_index_prime hp Zp hZp_idx hb_in
                    have hq_eq : QuotientGroup.mk' Zp apZ = QuotientGroup.mk' Zp bpZ := by
                      obtain ⟨⟨z, i⟩, hrep, _⟩ := existsUnique_mul_pow_of_index_prime hp Zp hZp_idx hb_in apZ
                      have hi1 : (i : ℕ) = 1 := by
                        have hi_lt : (i : ℕ) < 2 := hp2 ▸ i.2
                        by_contra hne
                        have hi0 : (i : ℕ) = 0 := by omega
                        rw [hi0, pow_zero, mul_one] at hrep
                        exact ha_in (hrep ▸ z.2)
                      rw [hrep, hi1, pow_one, map_mul]
                      have hz1 : QuotientGroup.mk' Zp (z : Subgroup.center G) = 1 :=
                        (QuotientGroup.eq_one_iff _).mpr z.2
                      rw [hz1, one_mul]
                    rw [← QuotientGroup.eq_one_iff]
                    change QuotientGroup.mk' Zp (apZ * bpZ) = 1
                    rw [map_mul, hq_eq, ← sq, ← hord, pow_orderOf_eq_one]
                  let u : G := a * b
                  have hu_notZ : u ∉ Subgroup.center G := by
                    intro huZ
                    have huM₂ : u ∈ M₂ := hZle_all M₂ hM₂norm hM₂idx huZ
                    have : a = u * b⁻¹ := by simp [u]
                    rw [this] at ha_notM₂
                    exact ha_notM₂ (M₂.mul_mem huM₂ (M₂.inv_mem hb_M₂))
                  obtain ⟨M₃, hM₃norm, hM₃idx, hu_M₃⟩ := hmk_M u hu_notZ
                  have hb_notM₃ : b ∉ M₃ := by
                    intro hbM₃
                    have haM₃ : a ∈ M₃ := by
                      have : a = u * b⁻¹ := by simp [u]
                      rw [this]; exact M₃.mul_mem hu_M₃ (M₃.inv_mem hbM₃)
                    exact hM₁_ne_M₂ (by
                      -- Wait: if both a and b are in M₃, then M₃ is abelian so a and b commute, contradiction!
                      exfalso
                      have hcomm : a * b = b * a :=
                        congrArg Subtype.val (hab_all M₃ hM₃norm hM₃idx ⟨a, haM₃⟩ ⟨b, hbM₃⟩)
                      have haZ : a ∈ Subgroup.center G := by
                        rw [Subgroup.mem_center_iff]
                        intro g
                        obtain ⟨⟨m, i⟩, rfl, _⟩ := existsUnique_mul_pow_of_index_prime hp M₁ hM₁idx hb_notM₁ g
                        have hma : (m : G) * a = a * (m : G) :=
                          congrArg Subtype.val (hab_all M₁ hM₁norm hM₁idx m ⟨a, ha_M₁⟩)
                        have hbi : b ^ (i : ℕ) * a = a * b ^ (i : ℕ) := by
                          induction (i : ℕ) with
                          | zero => simp
                          | succ k ihk => rw [pow_succ, mul_assoc, ← hcomm, ← mul_assoc, ihk, mul_assoc]
                        rw [mul_assoc, hbi, ← mul_assoc, hma, mul_assoc]
                      exact ha_notZ haZ)
                  -- Compute normMap 2 M₃ b u = u^2 * [u, b] = (a^2 * b^2 * c⁻¹) * c = a^2 * b^2 ∈ Zp!
                  have hu_sq : u ^ 2 = a ^ 2 * b ^ 2 * c⁻¹ := by
                    have h1 := hmul_pow_comm a b
                    rw [hp2] at h1
                    have hba_comm : b⁻¹ * a⁻¹ * b * a = c⁻¹ := by
                      have : (b⁻¹ * a⁻¹ * b * a) * c = 1 := by simp only [c]; group
                      exact eq_inv_of_mul_eq_one_left this
                    simpa [u, hba_comm] using h1
                  have hub_comm : u⁻¹ * b⁻¹ * u * b = c := by
                    have h1 : b⁻¹ * (a⁻¹ * b⁻¹ * a * b) * b = c := by
                      have hc := Subgroup.mem_center_iff.mp hc_ZG b
                      calc b⁻¹ * c * b = b⁻¹ * (c * b) := by group
                        _ = b⁻¹ * (b * c) := by rw [← hc]
                        _ = c := by group
                    simpa [u, mul_inv_rev, mul_assoc] using h1
                  refine hfinish_in_Zp M₃ hM₃idx b hb_notM₃ ⟨u, hu_M₃⟩ hu_notZ ⟨apZ * bpZ, habp_in, ?_⟩
                  rw [hnorm2 M₃ hM₃idx b, hu_sq, hub_comm]
                  simp [apZ, bpZ, hp2, mul_assoc]
            · -- c ∉ Zp (p = 2, [Z(G) : Zp] = 2)
              have hq_c : ∀ z : Subgroup.center G, z ∉ Zp → z * cZ ∈ Zp := by
                intro z hz_not
                obtain ⟨⟨w, i⟩, hrep, _⟩ := existsUnique_mul_pow_of_index_prime hp Zp hZp_idx hc_in_Zp z
                have hi1 : (i : ℕ) = 1 := by
                  have hi_lt : (i : ℕ) < 2 := hp2 ▸ i.2
                  by_contra hne
                  have hi0 : (i : ℕ) = 0 := by omega
                  rw [hi0, pow_zero, mul_one] at hrep
                  exact hz_not (hrep ▸ w.2)
                rw [hrep, hi1, pow_one, mul_assoc]
                have hcZ2 : cZ * cZ = 1 := by ext; simpa [sq] using hc_sq
                rw [hcZ2, mul_one]
                exact w.2
              by_cases ha_in : apZ ∈ Zp
              · by_cases hb_in : bpZ ∈ Zp
                · -- Both a^2 ∈ Zp and b^2 ∈ Zp: take u = a * b, M₃ = ⟨Z(G), u⟩, x = b!
                  let u : G := a * b
                  have hu_notZ : u ∉ Subgroup.center G := by
                    intro huZ
                    have huM₂ : u ∈ M₂ := hZle_all M₂ hM₂norm hM₂idx huZ
                    have : a = u * b⁻¹ := by simp [u]
                    rw [this] at ha_notM₂
                    exact ha_notM₂ (M₂.mul_mem huM₂ (M₂.inv_mem hb_M₂))
                  obtain ⟨M₃, hM₃norm, hM₃idx, hu_M₃⟩ := hmk_M u hu_notZ
                  have hb_notM₃ : b ∉ M₃ := by
                    intro hbM₃
                    have haM₃ : a ∈ M₃ := by
                      have : a = u * b⁻¹ := by simp [u]
                      rw [this]; exact M₃.mul_mem hu_M₃ (M₃.inv_mem hbM₃)
                    have hcomm : a * b = b * a :=
                      congrArg Subtype.val (hab_all M₃ hM₃norm hM₃idx ⟨a, haM₃⟩ ⟨b, hbM₃⟩)
                    have haZ : a ∈ Subgroup.center G := by
                      rw [Subgroup.mem_center_iff]
                      intro g
                      obtain ⟨⟨m, i⟩, rfl, _⟩ := existsUnique_mul_pow_of_index_prime hp M₁ hM₁idx hb_notM₁ g
                      have hma : (m : G) * a = a * (m : G) :=
                        congrArg Subtype.val (hab_all M₁ hM₁norm hM₁idx m ⟨a, ha_M₁⟩)
                      have hbi : b ^ (i : ℕ) * a = a * b ^ (i : ℕ) := by
                        induction (i : ℕ) with
                        | zero => simp
                        | succ k ihk => rw [pow_succ, mul_assoc, ← hcomm, ← mul_assoc, ihk, mul_assoc]
                      rw [mul_assoc, hbi, ← mul_assoc, hma, mul_assoc]
                    exact ha_notZ haZ
                  have hu_sq : u ^ 2 = a ^ 2 * b ^ 2 * c⁻¹ := by
                    have h1 := hmul_pow_comm a b
                    rw [hp2] at h1
                    have hba_comm : b⁻¹ * a⁻¹ * b * a = c⁻¹ := by
                      have : (b⁻¹ * a⁻¹ * b * a) * c = 1 := by simp only [c]; group
                      exact eq_inv_of_mul_eq_one_left this
                    simpa [u, hba_comm] using h1
                  have hub_comm : u⁻¹ * b⁻¹ * u * b = c := by
                    have h1 : b⁻¹ * (a⁻¹ * b⁻¹ * a * b) * b = c := by
                      have hc := Subgroup.mem_center_iff.mp hc_ZG b
                      calc b⁻¹ * c * b = b⁻¹ * (c * b) := by group
                        _ = b⁻¹ * (b * c) := by rw [← hc]
                        _ = c := by group
                    simpa [u, mul_inv_rev, mul_assoc] using h1
                  refine hfinish_in_Zp M₃ hM₃idx b hb_notM₃ ⟨u, hu_M₃⟩ hu_notZ
                    ⟨apZ * bpZ, Zp.mul_mem ha_in hb_in, ?_⟩
                  rw [hnorm2 M₃ hM₃idx b, hu_sq, hub_comm]
                  simp [apZ, bpZ, hp2, mul_assoc]
                · -- b^2 ∉ Zp, so b^2 * c ∈ Zp (and c⁻¹ = c)
                  have hc_inv : c⁻¹ = c := by
                    have : c * c = 1 := by simpa [sq] using hc_sq
                    exact eq_inv_of_mul_eq_one_left this |>.symm
                  refine hfinish_in_Zp M₂ hM₂idx a ha_notM₂ ⟨b, hb_M₂⟩ hb_notZ
                    ⟨bpZ * cZ, hq_c bpZ hb_in, ?_⟩
                  rw [hnorm2 M₂ hM₂idx a]
                  have hba_comm : b⁻¹ * a⁻¹ * b * a = c := by
                    have : (b⁻¹ * a⁻¹ * b * a) * c = 1 := by simp only [c]; group
                    rw [eq_inv_of_mul_eq_one_left this, hc_inv]
                  simp [bpZ, cZ, hba_comm, hp2]
              · -- a^2 ∉ Zp, so a^2 * c ∈ Zp!
                refine hfinish_in_Zp M₁ hM₁idx b hb_notM₁ ⟨a, ha_M₁⟩ ha_notZ
                  ⟨apZ * cZ, hq_c apZ ha_in, ?_⟩
                rw [hnorm2 M₁ hM₁idx b]; simp [apZ, cZ, c, hp2]
          · -- Subcase 3.1: p is odd (p ≠ 2), so p ∣ p*(p-1)/2, hence normMap p M x m = m^p!
            have hp_odd : p % 2 = 1 := by
              rcases hp.eq_two_or_odd with h2 | hodd
              · exact absurd h2 hp2
              · exact hodd
            have hp_dvd_tri : p ∣ p * (p - 1) / 2 := by
              have h2 : 2 ∣ p - 1 := by omega
              obtain ⟨t, ht⟩ := h2
              refine ⟨t, ?_⟩
              rw [ht, ← mul_assoc, mul_comm p 2, mul_assoc, Nat.mul_div_cancel_left _ (by decide), mul_comm]
            have hnorm_odd : ∀ (M : Subgroup G) [M.Normal] (hMi : M.index = p) (x : G)
                (m : Subgroup.center M),
                ((normMap p M x m : Subgroup.center M) : G) = (m : G) ^ p := by
              intro M hMn hMi x m
              rw [hnorm_formula M hMi x m]
              obtain ⟨t, ht⟩ := hp_dvd_tri
              rw [ht, pow_mul, hcomm_pow_p, one_pow, mul_one]
            by_cases ha_in : apZ ∈ Zp
            · refine hfinish_in_Zp M₁ hM₁idx b hb_notM₁ ⟨a, ha_M₁⟩ ha_notZ ⟨apZ, ha_in, ?_⟩
              rw [hnorm_odd M₁ hM₁idx b]
            · by_cases hb_in : bpZ ∈ Zp
              · refine hfinish_in_Zp M₂ hM₂idx a ha_notM₂ ⟨b, hb_M₂⟩ hb_notZ ⟨bpZ, hb_in, ?_⟩
                rw [hnorm_odd M₂ hM₂idx a]
              · -- Neither apZ nor bpZ in Zp; since [Z(G) : Zp] = p, ∃ k : Fin p with apZ * bpZ^k ∈ Zp!
                obtain ⟨⟨w, i⟩, hrep, _⟩ := existsUnique_mul_pow_of_index_prime hp Zp hZp_idx hb_in apZ⁻¹
                have hprod_in : apZ * bpZ ^ (i : ℕ) ∈ Zp := by
                  have h1 : apZ * bpZ ^ (i : ℕ) = w.1⁻¹ := by
                    have h2 := congrArg (fun z : Subgroup.center G => apZ * z * w.1⁻¹) hrep
                    -- Wait: hrep is apZ⁻¹ = w.1 * bpZ^i, so apZ * (w.1 * bpZ^i) = 1
                    calc apZ * bpZ ^ (i : ℕ) = apZ * (w.1 * bpZ ^ (i : ℕ)) * w.1⁻¹ := by
                          rw [mul_comm w.1]; group
                      _ = apZ * apZ⁻¹ * w.1⁻¹ := by rw [← hrep]
                      _ = w.1⁻¹ := by group
                  rw [h1]; exact Zp.inv_mem w.2
                let u : G := a * b ^ (i : ℕ)
                have hu_notZ : u ∉ Subgroup.center G := by
                  intro huZ
                  have huM₂ : u ∈ M₂ := hZle_all M₂ hM₂norm hM₂idx huZ
                  have : a = u * (b ^ (i : ℕ))⁻¹ := by simp [u]
                  rw [this] at ha_notM₂
                  exact ha_notM₂ (M₂.mul_mem huM₂ (M₂.inv_mem (M₂.pow_mem hb_M₂ _)))
                obtain ⟨M₃, hM₃norm, hM₃idx, hu_M₃⟩ := hmk_M u hu_notZ
                have hM₃_ne_top : M₃ ≠ ⊤ := by
                  intro htop; rw [htop, Subgroup.index_top] at hM₃idx; exact hp.ne_one hM₃idx.symm
                obtain ⟨x₃, _, hx₃⟩ := IsConcreteLE.exists_of_lt (lt_of_le_of_ne le_top hM₃_ne_top)
                have hu_pow : u ^ p = a ^ p * (b ^ p) ^ (i : ℕ) := by
                  have h1 := hmul_pow_comm a (b ^ (i : ℕ))
                  obtain ⟨t, ht⟩ := hp_dvd_tri
                  rw [ht, pow_mul, hcomm_pow_p, one_pow, mul_one] at h1
                  rw [h1, ← pow_mul, mul_comm (i : ℕ) p, pow_mul]
                refine hfinish_in_Zp M₃ hM₃idx x₃ hx₃ ⟨u, hu_M₃⟩ hu_notZ
                  ⟨apZ * bpZ ^ (i : ℕ), hprod_in, ?_⟩
                rw [hnorm_odd M₃ hM₃idx x₃, hu_pow]
                simp [apZ, bpZ]

end GaschutzHelpers

/-- Gaschütz's theorem (1966): every finite non-abelian p-group admits a non-inner
automorphism of p-power order. -/
theorem gaschutz_non_inner_p_power_automorphism
    (p : ℕ) (hp : p.Prime) (G : Type*) [Group G] [Finite G]
    (hG : IsPGroup p G) (hnonab : ¬ ∀ a b : G, a * b = b * a) :
    ∃ φ : MulAut G, φ ∉ (MulAut.conj (G := G)).range ∧ ∃ k : ℕ, orderOf φ = p ^ k := by
  obtain ⟨φ, hnot, hord, _⟩ := gaschutz_strong hp (Nat.card G) G rfl hG hnonab
  exact ⟨φ, hnot, hord⟩

/-- Gaschütz's theorem (1966): every finite p-group of order strictly greater than p
admits a non-inner automorphism. -/
theorem gaschutz_hasNonInnerAut_of_card_gt_prime
    (p : ℕ) (hp : p.Prime) (G : Type*) [Group G] [Finite G]
    (hG : IsPGroup p G) (hcard : p < Nat.card G) :
    HasNonInnerAut G := by
  by_cases hnonab : ¬ ∀ a b : G, a * b = b * a
  · obtain ⟨φ, hnot, _⟩ := gaschutz_non_inner_p_power_automorphism p hp G hG hnonab
    exact ⟨φ, hnot⟩
  · push Not at hnonab
    -- G is abelian, so every inner automorphism is 1; we just need φ : MulAut G with φ ≠ 1
    have hinn_eq_one : ∀ φ ∈ (MulAut.conj (G := G)).range, φ = 1 := by
      rintro _ ⟨g, rfl⟩
      ext x
      simp only [MulAut.conj_apply, MulAut.one_apply]
      rw [hnonab g x]; group
    by_cases hexp2 : ∃ g : G, g ^ 2 ≠ 1
    · obtain ⟨g, hg2⟩ := hexp2
      let invAut : MulAut G :=
        { toFun := fun x => x⁻¹
          invFun := fun x => x⁻¹
          left_inv := inv_inv
          right_inv := inv_inv
          map_mul' := fun x y => by rw [mul_inv_rev, hnonab y⁻¹ x⁻¹] }
      refine ⟨invAut, ?_⟩
      intro hinn
      have h1 : g⁻¹ = g := congrArg (fun φ : MulAut G => φ g) (hinn_eq_one invAut hinn)
      apply hg2
      calc g ^ 2 = g * g := sq g
        _ = g * g⁻¹ := by rw [h1]
        _ = 1 := mul_inv_cancel g
    · push Not at hexp2
      -- Every element has g^2 = 1, so p = 2 and |G| ≥ 4
      have hcard_gt1 : 1 < Nat.card G := lt_trans hp.one_lt hcard
      have hp2 : p = 2 := by
        have : Nontrivial G := Finite.one_lt_card_iff_nontrivial.mp hcard_gt1
        obtain ⟨g, hg1⟩ := exists_ne (1 : G)
        obtain ⟨k, hk⟩ := hG g
        have hd1 : orderOf g ∣ p ^ k := orderOf_dvd_iff_pow_eq_one.mpr hk
        have hd2 : orderOf g ∣ 2 := orderOf_dvd_iff_pow_eq_one.mpr (hexp2 g)
        have hne1 : orderOf g ≠ 1 := fun h => hg1 (orderOf_eq_one_iff.mp h)
        have hord2 : orderOf g = 2 := by
          rcases Nat.Prime.eq_one_or_self_of_dvd Nat.prime_two _ hd2 with h1 | h2
          · exact absurd h1 hne1
          · exact h2
        rw [hord2] at hd1
        have h2p : 2 ∣ p := Nat.Prime.dvd_of_dvd_pow Nat.prime_two hd1
        exact ((hp.eq_one_or_self_of_dvd 2 h2p).resolve_left (by decide)).symm
      subst hp2
      -- Decompose G = M₁ × ⟨a⟩ and M₁ = K × ⟨b⟩, then swap a ↔ b
      obtain ⟨M₁, hM₁norm, hM₁idx⟩ := exists_normal_index_prime Nat.prime_two hG hcard_gt1
      have hM₁_ne_top : M₁ ≠ ⊤ := by
        intro htop; rw [htop, Subgroup.index_top] at hM₁idx; omega
      obtain ⟨a, _, ha_notM₁⟩ := IsConcreteLE.exists_of_lt (lt_of_le_of_ne le_top hM₁_ne_top)
      have hM₁_card_gt1 : 1 < Nat.card M₁ := by
        have hmul := M₁.index_mul_card
        rw [hM₁idx] at hmul
        omega
      obtain ⟨K, hKnorm, hKidx⟩ :=
        exists_normal_index_prime Nat.prime_two (hG.to_subgroup M₁) hM₁_card_gt1
      have hK_ne_top : K ≠ ⊤ := by
        intro htop; rw [htop, Subgroup.index_top] at hKidx; omega
      obtain ⟨b, _, hb_notK⟩ := IsConcreteLE.exists_of_lt (lt_of_le_of_ne le_top hK_ne_top)
      -- Bijection (K × Fin 2) × Fin 2 ≃ G via ((k, j), i) ↦ k * b^j * a^i
      have hbij1 : Function.Bijective (fun q : M₁ × Fin 2 => (q.1 : G) * a ^ (q.2 : ℕ)) := by
        rw [Function.bijective_iff_existsUnique]
        intro g
        obtain ⟨q, hq, huniq⟩ := existsUnique_mul_pow_of_index_prime Nat.prime_two M₁ hM₁idx ha_notM₁ g
        exact ⟨q, hq.symm, fun q' hq' => huniq q' hq'.symm⟩
      have hbij2 : Function.Bijective (fun q : K × Fin 2 => (q.1 : M₁) * b ^ (q.2 : ℕ)) := by
        rw [Function.bijective_iff_existsUnique]
        intro m
        obtain ⟨q, hq, huniq⟩ := existsUnique_mul_pow_of_index_prime Nat.prime_two K hKidx hb_notK m
        exact ⟨q, hq.symm, fun q' hq' => huniq q' hq'.symm⟩
      let e1 : M₁ × Fin 2 ≃ G := Equiv.ofBijective _ hbij1
      let e2 : K × Fin 2 ≃ M₁ := Equiv.ofBijective _ hbij2
      let e : (K × Fin 2) × Fin 2 ≃ G := (e2.prodCongr (Equiv.refl (Fin 2))).trans e1
      let swap : (K × Fin 2) × Fin 2 ≃ (K × Fin 2) × Fin 2 :=
        { toFun := fun ⟨⟨k, j⟩, i⟩ => ⟨⟨k, i⟩, j⟩
          invFun := fun ⟨⟨k, j⟩, i⟩ => ⟨⟨k, i⟩, j⟩
          left_inv := fun ⟨⟨_, _⟩, _⟩ => rfl
          right_inv := fun ⟨⟨_, _⟩, _⟩ => rfl }
      let f : G ≃ G := e.symm.trans (swap.trans e)
      have hf_formula : ∀ (k : K) (j i : Fin 2),
          f (((k : M₁) : G) * (b : G) ^ (j : ℕ) * a ^ (i : ℕ)) =
            ((k : M₁) : G) * (b : G) ^ (i : ℕ) * a ^ (j : ℕ) := by
        intro k j i
        have he_app : e ((k, j), i) = ((k : M₁) : G) * (b : G) ^ (j : ℕ) * a ^ (i : ℕ) := rfl
        have he_app2 : e ((k, i), j) = ((k : M₁) : G) * (b : G) ^ (i : ℕ) * a ^ (j : ℕ) := rfl
        change e (swap (e.symm (((k : M₁) : G) * (b : G) ^ (j : ℕ) * a ^ (i : ℕ)))) = _
        rw [← he_app, e.symm_apply_apply]
        exact he_app2
      have hpow2_mod : ∀ (x : G) (n : ℕ), x ^ n = x ^ (n % 2) := by
        intro x n
        conv_lhs => rw [← Nat.div_add_mod n 2, pow_add, pow_mul, hexp2 x, one_pow, one_mul]
      have hf_mul : ∀ g₁ g₂ : G, f (g₁ * g₂) = f g₁ * f g₂ := by
        intro g₁ g₂
        obtain ⟨⟨⟨k₁, j₁⟩, i₁⟩, rfl⟩ := e.surjective g₁
        obtain ⟨⟨⟨k₂, j₂⟩, i₂⟩, rfl⟩ := e.surjective g₂
        change f ((((k₁ : M₁) : G) * (b : G) ^ (j₁ : ℕ) * a ^ (i₁ : ℕ)) *
            (((k₂ : M₁) : G) * (b : G) ^ (j₂ : ℕ) * a ^ (i₂ : ℕ))) =
          f (((k₁ : M₁) : G) * (b : G) ^ (j₁ : ℕ) * a ^ (i₁ : ℕ)) *
          f (((k₂ : M₁) : G) * (b : G) ^ (j₂ : ℕ) * a ^ (i₂ : ℕ))
        rw [hf_formula k₁ j₁ i₁, hf_formula k₂ j₂ i₂]
        have hcommG : ∀ x y z : G, x * y * z = x * z * y := fun x y z => by
          rw [mul_assoc, hnonab y z, ← mul_assoc]
        have hrearr : ∀ u₁ v₁ w₁ u₂ v₂ w₂ : G,
            (u₁ * v₁ * w₁) * (u₂ * v₂ * w₂) = (u₁ * u₂) * (v₁ * v₂) * (w₁ * w₂) := by
          intro u₁ v₁ w₁ u₂ v₂ w₂
          calc (u₁ * v₁ * w₁) * (u₂ * v₂ * w₂)
              = u₁ * v₁ * (w₁ * u₂) * v₂ * w₂ := by simp only [mul_assoc]
            _ = u₁ * v₁ * (u₂ * w₁) * v₂ * w₂ := by rw [hnonab w₁ u₂]
            _ = u₁ * (v₁ * u₂) * (w₁ * v₂) * w₂ := by simp only [mul_assoc]
            _ = u₁ * (u₂ * v₁) * (v₂ * w₁) * w₂ := by rw [hnonab v₁ u₂, hnonab w₁ v₂]
            _ = (u₁ * u₂) * (v₁ * v₂) * (w₁ * w₂) := by simp only [mul_assoc]
        have hprod_lhs : (((k₁ : M₁) : G) * (b : G) ^ (j₁ : ℕ) * a ^ (i₁ : ℕ)) *
            (((k₂ : M₁) : G) * (b : G) ^ (j₂ : ℕ) * a ^ (i₂ : ℕ)) =
            (((k₁ * k₂ : K) : M₁) : G) * (b : G) ^ (((j₁ : ℕ) + (j₂ : ℕ)) % 2) *
              a ^ (((i₁ : ℕ) + (i₂ : ℕ)) % 2) := by
          rw [← hpow2_mod (b : G), ← hpow2_mod a, pow_add, pow_add]
          simp only [Subgroup.coe_mul]
          exact hrearr _ _ _ _ _ _
        rw [hprod_lhs, hf_formula (k₁ * k₂)
          ⟨((j₁ : ℕ) + (j₂ : ℕ)) % 2, Nat.mod_lt _ (by decide)⟩
          ⟨((i₁ : ℕ) + (i₂ : ℕ)) % 2, Nat.mod_lt _ (by decide)⟩]
        simp only [← hpow2_mod (b : G), ← hpow2_mod a, pow_add, Subgroup.coe_mul]
        exact (hrearr _ _ _ _ _ _).symm
      let φ : MulAut G := { f with map_mul' := hf_mul }
      refine ⟨φ, ?_⟩
      intro hinn
      have h1 : φ a = a := congrArg (fun ψ : MulAut G => ψ a) (hinn_eq_one φ hinn)
      have hfa : φ a = (b : G) := by
        have := hf_formula 1 ⟨0, by decide⟩ ⟨1, by decide⟩
        simpa [φ] using this
      rw [hfa] at h1
      exact ha_notM₁ (h1 ▸ b.2)

end PalGaschutz
