module

public import Erdos1085.Defs
import Mathlib

/-!
# Erdős Problem 1085: Lenz Orthogonal-Circle Lower Bounds (`d ≥ 4`)

Proves `Erdos1085.erdos_1085.variants.lower_d4_lenz` (with explicit constant `p / 8`
where `p = ⌊d / 2⌋`), together with the exact `8 ∣ n` lower bound `f 4 n ≥ n^2 / 4 + n`
in `ℝ^4` and the `n = 8` 16-cell exact count `24`.
-/

open Filter Real
open scoped EuclideanGeometry Topology Finset

namespace Erdos1085

private lemma inv_nat_pos (k : ℕ) : (0 : ℝ) < 1 / ((k : ℝ) + 1) := by
  positivity

private lemma inv_nat_le_one (k : ℕ) : 1 / ((k : ℝ) + 1) ≤ 1 := by
  rw [div_le_one (by positivity)]
  linarith

private lemma inv_nat_lt_pi_div_two (k : ℕ) : 1 / ((k : ℝ) + 1) < π / 2 := by
  have h1 : 1 / ((k : ℝ) + 1) ≤ 1 := inv_nat_le_one k
  have hpi : (3 : ℝ) < π := Real.pi_gt_three
  linarith

private lemma cos_inv_nat_pos (k : ℕ) : 0 < Real.cos (1 / ((k : ℝ) + 1)) := by
  apply Real.cos_pos_of_mem_Ioo
  constructor
  · linarith [inv_nat_pos k, Real.pi_pos]
  · exact inv_nat_lt_pi_div_two k

private lemma sin_inv_nat_pos (k : ℕ) : 0 < Real.sin (1 / ((k : ℝ) + 1)) := by
  apply Real.sin_pos_of_pos_of_lt_pi (inv_nat_pos k)
  linarith [inv_nat_le_one k, Real.pi_gt_three]

private lemma cos_inv_nat_injective : Function.Injective (fun k : ℕ => Real.cos (1 / ((k : ℝ) + 1))) := by
  intro k₁ k₂ h
  have hmem₁ : 1 / ((k₁ : ℝ) + 1) ∈ Set.Icc (0 : ℝ) π :=
    ⟨le_of_lt (inv_nat_pos k₁), le_trans (inv_nat_le_one k₁) (by linarith [Real.pi_gt_three])⟩
  have hmem₂ : 1 / ((k₂ : ℝ) + 1) ∈ Set.Icc (0 : ℝ) π :=
    ⟨le_of_lt (inv_nat_pos k₂), le_trans (inv_nat_le_one k₂) (by linarith [Real.pi_gt_three])⟩
  have hinv : 1 / ((k₁ : ℝ) + 1) = 1 / ((k₂ : ℝ) + 1) :=
    Real.strictAntiOn_cos.injOn hmem₁ hmem₂ h
  have h1 : (k₁ : ℝ) + 1 ≠ 0 := by positivity
  have h2 : (k₂ : ℝ) + 1 ≠ 0 := by positivity
  have heq : (k₁ : ℝ) + 1 = (k₂ : ℝ) + 1 := by
    field_simp at hinv
    linarith
  exact_mod_cast (show (k₁ : ℝ) = (k₂ : ℝ) by linarith)

/-! ### Part 1: Lenz's orthogonal-circle construction for all `d ≥ 4` -/

/-- A point on the `i`-th orthogonal circle of radius `1/√2` in `ℝ^d` at angle `θ`. -/
noncomputable def lenzPoint (d : ℕ) (i : Fin (d / 2)) (θ : ℝ) : ℝ^ d :=
  WithLp.toLp 2 (fun coord : Fin d =>
    if coord.val = 2 * i.val then Real.cos θ / Real.sqrt 2
    else if coord.val = 2 * i.val + 1 then Real.sin θ / Real.sqrt 2
    else 0)

private lemma lenzPoint_dist {d : ℕ} (i j : Fin (d / 2)) (hij : i ≠ j) (θ φ : ℝ) :
    dist (lenzPoint d i θ) (lenzPoint d j φ) = 1 := by
  rw [EuclideanSpace.dist_eq]
  have hsum : (∑ coord : Fin d, dist (lenzPoint d i θ coord) (lenzPoint d j φ coord) ^ 2) = 1 := by
    have hi0 : 2 * i.val < d := by omega
    have hi1 : 2 * i.val + 1 < d := by omega
    have hj0 : 2 * j.val < d := by omega
    have hj1 : 2 * j.val + 1 < d := by omega
    have hij_val : i.val ≠ j.val := fun h => hij (Fin.ext h)
    let a0 : Fin d := ⟨2 * i.val, hi0⟩
    let a1 : Fin d := ⟨2 * i.val + 1, hi1⟩
    let b0 : Fin d := ⟨2 * j.val, hj0⟩
    let b1 : Fin d := ⟨2 * j.val + 1, hj1⟩
    have hdisj : ({a0, a1, b0, b1} : Finset (Fin d)).card = 4 := by
      have h1 : a0 ≠ a1 := by intro h; have := congrArg Fin.val h; dsimp [a0, a1] at this; omega
      have h2 : a0 ≠ b0 := by intro h; have := congrArg Fin.val h; dsimp [a0, b0] at this; omega
      have h3 : a0 ≠ b1 := by intro h; have := congrArg Fin.val h; dsimp [a0, b1] at this; omega
      have h4 : a1 ≠ b0 := by intro h; have := congrArg Fin.val h; dsimp [a1, b0] at this; omega
      have h5 : a1 ≠ b1 := by intro h; have := congrArg Fin.val h; dsimp [a1, b1] at this; omega
      have h6 : b0 ≠ b1 := by intro h; have := congrArg Fin.val h; dsimp [b0, b1] at this; omega
      simp [h1, h2, h3, h4, h5, h6]
    have hzero : ∀ c : Fin d, c ∉ ({a0, a1, b0, b1} : Finset (Fin d)) →
        dist (lenzPoint d i θ c) (lenzPoint d j φ c) ^ 2 = 0 := by
      intro c hc
      simp only [Finset.mem_insert, Finset.mem_singleton, not_or] at hc
      rcases hc with ⟨hc1, hc2, hc3, hc4⟩
      have h1 : c.val ≠ 2 * i.val := fun h => hc1 (Fin.ext h)
      have h2 : c.val ≠ 2 * i.val + 1 := fun h => hc2 (Fin.ext h)
      have h3 : c.val ≠ 2 * j.val := fun h => hc3 (Fin.ext h)
      have h4 : c.val ≠ 2 * j.val + 1 := fun h => hc4 (Fin.ext h)
      simp [lenzPoint, h1, h2, h3, h4]
    rw [← Finset.sum_subset (Finset.subset_univ ({a0, a1, b0, b1} : Finset (Fin d)))
      (fun c _ hc => hzero c hc)]
    have h1 : a0 ≠ a1 := by intro h; have := congrArg Fin.val h; dsimp [a0, a1] at this; omega
    have h2 : a0 ≠ b0 := by intro h; have := congrArg Fin.val h; dsimp [a0, b0] at this; omega
    have h3 : a0 ≠ b1 := by intro h; have := congrArg Fin.val h; dsimp [a0, b1] at this; omega
    have h4 : a1 ≠ b0 := by intro h; have := congrArg Fin.val h; dsimp [a1, b0] at this; omega
    have h5 : a1 ≠ b1 := by intro h; have := congrArg Fin.val h; dsimp [a1, b1] at this; omega
    have h6 : b0 ≠ b1 := by intro h; have := congrArg Fin.val h; dsimp [b0, b1] at this; omega
    rw [Finset.sum_insert (by simp [h1, h2, h3]),
        Finset.sum_insert (by simp [h4, h5]),
        Finset.sum_insert (by simp [h6]),
        Finset.sum_singleton]
    have ha0_j0 : 2 * i.val ≠ 2 * j.val := by omega
    have ha0_j1 : 2 * i.val ≠ 2 * j.val + 1 := by omega
    have ha1_i0 : 2 * i.val + 1 ≠ 2 * i.val := by omega
    have ha1_j0 : 2 * i.val + 1 ≠ 2 * j.val := by omega
    have ha1_j1 : 2 * i.val + 1 ≠ 2 * j.val + 1 := by omega
    have hb0_i0 : 2 * j.val ≠ 2 * i.val := by omega
    have hb0_i1 : 2 * j.val ≠ 2 * i.val + 1 := by omega
    have hb1_i0 : 2 * j.val + 1 ≠ 2 * i.val := by omega
    have hb1_i1 : 2 * j.val + 1 ≠ 2 * i.val + 1 := by omega
    have hb1_j0 : 2 * j.val + 1 ≠ 2 * j.val := by omega
    simp only [lenzPoint, a0, a1, b0, b1, WithLp.ofLp_toLp,
      ↓reduceIte, ha0_j0, ha0_j1, ha1_i0, ha1_j0, ha1_j1,
      hb0_i0, hb0_i1, hb1_i0, hb1_i1, hb1_j0,
      Real.dist_eq, sub_zero, zero_sub, abs_neg, sq_abs]
    have hsq2 : (Real.sqrt 2) ^ 2 = 2 := Real.sq_sqrt (by norm_num)
    have hcs1 : Real.cos θ ^ 2 + Real.sin θ ^ 2 = 1 := Real.cos_sq_add_sin_sq θ
    have hcs2 : Real.cos φ ^ 2 + Real.sin φ ^ 2 = 1 := Real.cos_sq_add_sin_sq φ
    field_simp [Real.sqrt_ne_zero'.mpr (by norm_num : (0 : ℝ) < 2)]
    nlinarith [hsq2, hcs1, hcs2]
  rw [hsum, Real.sqrt_one]

private lemma lenzPoint_injective (d : ℕ) :
    Function.Injective (fun x : (Σ _ : Fin (d / 2), ℕ) =>
      lenzPoint d x.1 (1 / ((x.2 : ℝ) + 1))) := by
  rintro ⟨i₁, k₁⟩ ⟨i₂, k₂⟩ h
  have hi0 : 2 * i₁.val < d := by omega
  have heval := congrArg (fun v : ℝ^ d => v ⟨2 * i₁.val, hi0⟩) h
  dsimp [lenzPoint] at heval
  simp only [↓reduceIte] at heval
  have hpos : 0 < Real.cos (1 / ((k₁ : ℝ) + 1)) / Real.sqrt 2 :=
    div_pos (cos_inv_nat_pos k₁) (Real.sqrt_pos.mpr (by norm_num))
  have hi : i₁ = i₂ := by
    by_contra hne
    have hne_val : i₁.val ≠ i₂.val := fun hv => hne (Fin.ext hv)
    have h1 : 2 * i₁.val ≠ 2 * i₂.val := by omega
    have h2 : 2 * i₁.val ≠ 2 * i₂.val + 1 := by omega
    simp only [h1, h2, ↓reduceIte] at heval
    linarith
  subst hi
  simp only [↓reduceIte] at heval
  have hsqrt : Real.sqrt 2 ≠ 0 := Real.sqrt_ne_zero'.mpr (by norm_num)
  have hcos : Real.cos (1 / ((k₁ : ℝ) + 1)) = Real.cos (1 / ((k₂ : ℝ) + 1)) := by
    exact (div_left_inj' hsqrt).mp heval
  have hk : k₁ = k₂ := cos_inv_nat_injective hcos
  subst hk
  rfl

/-- Balanced Turán partition size for circle `i` among `p` circles with `n` total points. -/
private def circleSize (p n : ℕ) (i : Fin p) : ℕ :=
  n / p + if i.val < n % p then 1 else 0

private def lenzIdx (p n : ℕ) : Finset (Σ _ : Fin p, ℕ) :=
  Finset.univ.sigma (fun i => Finset.range (circleSize p n i))

private lemma card_lenzIdx {p : ℕ} (hp : 0 < p) (n : ℕ) : (lenzIdx p n).card = n := by
  unfold lenzIdx circleSize
  rw [Finset.card_sigma]
  simp only [Finset.card_range, Finset.sum_add_distrib, Finset.sum_const, Finset.card_univ,
    Fintype.card_fin, smul_eq_mul]
  have hrem : (∑ i : Fin p, if i.val < n % p then 1 else 0) = n % p := by
    rw [Finset.sum_boole]
    have hcard : (Finset.univ.filter (fun i : Fin p => i.val < n % p)).card = n % p := by
      have hmod : n % p < p := Nat.mod_lt n hp
      let f : Fin (n % p) ↪ Fin p := ⟨fun x => ⟨x.val, lt_trans x.isLt hmod⟩,
        fun a b hab => Fin.ext (by simpa using congrArg Fin.val hab)⟩
      have heq : Finset.univ.filter (fun i : Fin p => i.val < n % p) =
          Finset.univ.map f := by
        ext x
        simp only [Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_map, f]
        constructor
        · intro hx
          exact ⟨⟨x.val, hx⟩, rfl⟩
        · rintro ⟨y, rfl⟩
          exact y.isLt
      rw [heq, Finset.card_map, Finset.card_univ, Fintype.card_fin]
    exact hcard
  rw [hrem, Nat.div_add_mod]

private lemma sum_sq_circleSize {p : ℕ} (hp : 0 < p) (n : ℕ) :
    (∑ i : Fin p, (circleSize p n i) ^ 2) =
      p * (n / p) ^ 2 + (n % p) * (2 * (n / p) + 1) := by
  have hterm : ∀ i : Fin p,
      (circleSize p n i) ^ 2 = (n / p) ^ 2 + if i.val < n % p then (2 * (n / p) + 1) else 0 := by
    intro i
    unfold circleSize
    split_ifs <;> ring
  simp_rw [hterm, Finset.sum_add_distrib, Finset.sum_const, Finset.card_univ, Fintype.card_fin,
    smul_eq_mul, Finset.sum_ite, Finset.sum_const_zero, add_zero, Finset.sum_const, smul_eq_mul]
  have hcard : (Finset.univ.filter (fun i : Fin p => i.val < n % p)).card = n % p := by
    have hmod : n % p < p := Nat.mod_lt n hp
    let f : Fin (n % p) ↪ Fin p := ⟨fun x => ⟨x.val, lt_trans x.isLt hmod⟩,
      fun a b hab => Fin.ext (by simpa using congrArg Fin.val hab)⟩
    have heq : Finset.univ.filter (fun i : Fin p => i.val < n % p) = Finset.univ.map f := by
      ext x
      simp only [Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_map, f]
      constructor
      · intro hx; exact ⟨⟨x.val, hx⟩, rfl⟩
      · rintro ⟨y, rfl⟩; exact y.isLt
    rw [heq, Finset.card_map, Finset.card_univ, Fintype.card_fin]
  rw [hcard]

private def lenzEdgeIdx (p n : ℕ) : Finset ((Σ _ : Fin p, ℕ) × (Σ _ : Fin p, ℕ)) :=
  (lenzIdx p n ×ˢ lenzIdx p n).filter (fun e => e.1.1 < e.2.1)

private lemma two_mul_card_lenzEdgeIdx {p : ℕ} (hp : 0 < p) (n : ℕ) :
    2 * (lenzEdgeIdx p n).card + ∑ i : Fin p, (circleSize p n i) ^ 2 = n ^ 2 := by
  let S := lenzIdx p n ×ˢ lenzIdx p n
  let E_lt := S.filter (fun e => e.1.1 < e.2.1)
  let E_gt := S.filter (fun e => e.2.1 < e.1.1)
  let E_eq := S.filter (fun e => e.1.1 = e.2.1)
  have hgt : E_gt.card = E_lt.card := by
    refine Finset.card_bij (fun e _ => (e.2, e.1)) ?_ ?_ ?_
    · intro e he
      simp only [E_gt, E_lt, S, Finset.mem_filter, Finset.mem_product] at he ⊢
      exact ⟨⟨he.1.2, he.1.1⟩, he.2⟩
    · intro e₁ _ e₂ _ h
      exact Prod.ext (congrArg Prod.snd h) (congrArg Prod.fst h)
    · intro e he
      simp only [E_gt, E_lt, S, Finset.mem_filter, Finset.mem_product] at he ⊢
      exact ⟨(e.2, e.1), ⟨⟨he.1.2, he.1.1⟩, he.2⟩, rfl⟩
  have heq_card : E_eq.card = ∑ i : Fin p, (circleSize p n i) ^ 2 := by
    let T := Finset.univ.sigma (fun i : Fin p =>
      Finset.range (circleSize p n i) ×ˢ Finset.range (circleSize p n i))
    have hT : T.card = ∑ i : Fin p, (circleSize p n i) ^ 2 := by
      simp only [T, Finset.card_sigma, Finset.card_product, Finset.card_range, sq]
    rw [← hT]
    refine Finset.card_bij (fun e _ => ⟨e.1.1, (e.1.2, e.2.2)⟩) ?_ ?_ ?_
    · intro e he
      simp only [E_eq, S, lenzIdx, T, Finset.mem_filter, Finset.mem_product,
        Finset.mem_sigma, Finset.mem_univ, true_and] at he ⊢
      exact ⟨he.1.1, by rw [he.2]; exact he.1.2⟩
    · intro e₁ he₁ e₂ he₂ h
      simp only [E_eq, Finset.mem_filter] at he₁ he₂
      have hi : e₁.1.1 = e₂.1.1 := by simpa using congrArg Sigma.fst h
      have hpair : (e₁.1.2, e₁.2.2) = (e₂.1.2, e₂.2.2) := by
        simpa [hi] using (Sigma.mk.inj_iff.mp h).2
      have h1 : e₁.1 = e₂.1 := Sigma.ext hi (heq_of_eq (congrArg Prod.fst hpair))
      have h2 : e₁.2 = e₂.2 := Sigma.ext (by rw [← he₁.2, ← he₂.2, hi])
        (heq_of_eq (congrArg Prod.snd hpair))
      exact Prod.ext h1 h2
    · intro x hx
      simp only [T, Finset.mem_sigma, Finset.mem_univ, true_and, Finset.mem_product] at hx
      refine ⟨(⟨x.1, x.2.1⟩, ⟨x.1, x.2.2⟩), ?_, rfl⟩
      simp only [E_eq, S, lenzIdx, Finset.mem_filter, Finset.mem_product,
        Finset.mem_sigma, Finset.mem_univ, true_and]
      exact ⟨⟨hx.1, hx.2⟩, trivial⟩
  have hunion : S = E_lt ∪ (E_gt ∪ E_eq) := by
    ext e
    simp only [E_lt, E_gt, E_eq, Finset.mem_union, Finset.mem_filter]
    constructor
    · intro he
      rcases lt_trichotomy e.1.1 e.2.1 with h | h | h
      · exact Or.inl ⟨he, h⟩
      · exact Or.inr (Or.inr ⟨he, h⟩)
      · exact Or.inr (Or.inl ⟨he, h⟩)
    · rintro (⟨he, _⟩ | ⟨he, _⟩ | ⟨he, _⟩) <;> exact he
  have hdisj1 : Disjoint E_lt (E_gt ∪ E_eq) := by
    rw [Finset.disjoint_left]
    intro e he1 he2
    simp only [E_lt, E_gt, E_eq, Finset.mem_filter, Finset.mem_union] at he1 he2
    rcases he2 with ⟨_, h⟩ | ⟨_, h⟩
    · exact lt_asymm he1.2 h
    · exact ne_of_lt he1.2 h
  have hdisj2 : Disjoint E_gt E_eq := by
    rw [Finset.disjoint_left]
    intro e he1 he2
    simp only [E_gt, E_eq, Finset.mem_filter] at he1 he2
    exact ne_of_gt he1.2 he2.2
  have hS : S.card = n ^ 2 := by
    simp only [S, Finset.card_product, card_lenzIdx hp n, sq]
  have hcard : S.card = E_lt.card + (E_gt.card + E_eq.card) := by
    rw [hunion, Finset.card_union_of_disjoint hdisj1, Finset.card_union_of_disjoint hdisj2]
  change 2 * E_lt.card + ∑ i : Fin p, (circleSize p n i) ^ 2 = n ^ 2
  omega

/-- Explicit Turán-sharp Lenz lower bound: for `d ≥ 4` and all `n : ℕ`,
`f d n ≥ ((p - 1) / (2 * p)) * n^2 - p / 8` where `p = d / 2`. -/
public theorem erdos_1085_lower_d4_lenz_explicit {d : ℕ} (hd : 4 ≤ d) (n : ℕ) :
    ↑(d / 2 - 1) / (2 * ↑(d / 2)) * (n : ℝ) ^ 2 - ↑(d / 2) / 8 ≤ f d n := by
  set p := d / 2 with hp_def
  have hp2 : 2 ≤ p := by omega
  have hp0 : 0 < p := by omega
  let pt : (Σ _ : Fin p, ℕ) → ℝ^ d := fun x => lenzPoint d x.1 (1 / ((x.2 : ℝ) + 1))
  have hpt_inj : Function.Injective pt := lenzPoint_injective d
  let s : Finset (ℝ^ d) := (lenzIdx p n).image pt
  have hs_card : s.card = n := by
    rw [Finset.card_image_of_injective _ hpt_inj, card_lenzIdx hp0 n]
  let edgeMap : (Σ _ : Fin p, ℕ) × (Σ _ : Fin p, ℕ) → Sym2 (ℝ^ d) := fun e => s(pt e.1, pt e.2)
  have hedge_inj : Set.InjOn edgeMap (lenzEdgeIdx p n) := by
    intro e₁ he₁ e₂ he₂ h
    simp only [Finset.mem_coe, lenzEdgeIdx, Finset.mem_filter] at he₁ he₂
    simp only [edgeMap, Sym2.eq_iff] at h
    rcases h with ⟨h1, h2⟩ | ⟨h1, h2⟩
    · exact Prod.ext (hpt_inj h1) (hpt_inj h2)
    · have h1' := hpt_inj h1
      have h2' := hpt_inj h2
      have := lt_trans he₁.2 (by rw [h2']; exact he₂.2)
      rw [h1'] at this
      exact absurd this (lt_irrefl _)
  have hedge_sub : (lenzEdgeIdx p n).image edgeMap ⊆
      s.sym2.filter (fun q => dist q.out.1 q.out.2 = 1) := by
    intro q hq
    rcases Finset.mem_image.mp hq with ⟨e, he, rfl⟩
    simp only [lenzEdgeIdx, Finset.mem_filter, Finset.mem_product] at he
    simp only [Finset.mem_filter, Finset.mem_sym2_iff, edgeMap]
    refine ⟨?_, ?_⟩
    · intro x hx
      rw [Sym2.mem_iff] at hx
      rcases hx with rfl | rfl
      · exact Finset.mem_image_of_mem pt he.1.1
      · exact Finset.mem_image_of_mem pt he.1.2
    · rw [sym2_out_dist]
      exact lenzPoint_dist e.1.1 e.2.1 (ne_of_lt he.2) _ _
  have hcard_le : (lenzEdgeIdx p n).card ≤ f d n := by
    calc
      (lenzEdgeIdx p n).card = ((lenzEdgeIdx p n).image edgeMap).card :=
        (Finset.card_image_of_injOn hedge_inj).symm
      _ ≤ unitDistNum s := Finset.card_le_card hedge_sub
      _ ≤ f d n := unitDistNum_le_f s hs_card
  have hident_nat := two_mul_card_lenzEdgeIdx hp0 n
  rw [sum_sq_circleSize hp0 n] at hident_nat
  have hdiv : p * (n / p) + n % p = n := Nat.div_add_mod n p
  have hident_real : (2 : ℝ) * (lenzEdgeIdx p n).card +
      ((p : ℝ) * ((n / p : ℕ) : ℝ) ^ 2 + ((n % p : ℕ) : ℝ) * (2 * ((n / p : ℕ) : ℝ) + 1)) =
      (n : ℝ) ^ 2 := by
    exact_mod_cast hident_nat
  have hdiv_real : (p : ℝ) * ((n / p : ℕ) : ℝ) + ((n % p : ℕ) : ℝ) = (n : ℝ) := by
    exact_mod_cast hdiv
  have hp_pos : (0 : ℝ) < (p : ℝ) := by exact_mod_cast hp0
  have hp_sub : ((p - 1 : ℕ) : ℝ) = (p : ℝ) - 1 := by
    rw [Nat.cast_sub (by omega : 1 ≤ p), Nat.cast_one]
  have hE_real : ((lenzEdgeIdx p n).card : ℝ) ≤ (f d n : ℝ) := by exact_mod_cast hcard_le
  have hquad : (4 : ℝ) * ((n % p : ℕ) : ℝ) * ((p : ℝ) - ((n % p : ℕ) : ℝ)) ≤ (p : ℝ) ^ 2 := by
    nlinarith [sq_nonneg ((p : ℝ) - 2 * ((n % p : ℕ) : ℝ))]
  have hmain : (2 : ℝ) * (p : ℝ) * ((lenzEdgeIdx p n).card : ℝ) +
      ((n % p : ℕ) : ℝ) * ((p : ℝ) - ((n % p : ℕ) : ℝ)) = ((p : ℝ) - 1) * (n : ℝ) ^ 2 := by
    nlinarith [hident_real, hdiv_real]
  rw [hp_sub]
  have hmul : ((p : ℝ) - 1) / (2 * (p : ℝ)) * (n : ℝ) ^ 2 - (p : ℝ) / 8 ≤
      ((lenzEdgeIdx p n).card : ℝ) := by
    have h2p : (0 : ℝ) < 2 * (p : ℝ) := by positivity
    rw [sub_le_iff_le_add]
    have h8p : (0 : ℝ) < 8 * (p : ℝ) := by positivity
    have hclear : (((p : ℝ) - 1) / (2 * (p : ℝ)) * (n : ℝ) ^ 2) * (8 * (p : ℝ)) ≤
        (((lenzEdgeIdx p n).card : ℝ) + (p : ℝ) / 8) * (8 * (p : ℝ)) := by
      have hlhs : (((p : ℝ) - 1) / (2 * (p : ℝ)) * (n : ℝ) ^ 2) * (8 * (p : ℝ)) =
          4 * (((p : ℝ) - 1) * (n : ℝ) ^ 2) := by
        field_simp
        ring
      have hrhs : (((lenzEdgeIdx p n).card : ℝ) + (p : ℝ) / 8) * (8 * (p : ℝ)) =
          4 * (2 * (p : ℝ) * ((lenzEdgeIdx p n).card : ℝ)) + (p : ℝ) ^ 2 := by
        ring
      rw [hlhs, hrhs]
      linarith [hmain, hquad]
    exact le_of_mul_le_mul_right hclear h8p
  linarith [hmul, hE_real]

/-- Exact match to `Erdos1085.erdos_1085.variants.lower_d4_lenz` in
`FormalConjectures/ErdosProblems/1085.lean`. -/
public theorem erdos_1085.variants.lower_d4_lenz {d : ℕ} (hd : 4 ≤ d) :
    ∃ C : ℝ, ∀ n : ℕ, ↑(d / 2 - 1) / (2 * ↑(d / 2)) * n ^ 2 - C ≤ f d n :=
  ⟨↑(d / 2) / 8, fun n => by simpa using erdos_1085_lower_d4_lenz_explicit hd n⟩

/-! ### Part 2: Exact `8 ∣ n` lower bound `f 4 n ≥ n^2 / 4 + n` in `ℝ^4` -/

/-- Coordinates of the `q`-th vertex of an inscribed unit square on a circle of radius `1/√2`
at base angle `α`, given `c = cos α / √2` and `s = sin α / √2`. -/
private def quadCoord (q : Fin 4) (c s : ℝ) : ℝ × ℝ :=
  match q with
  | ⟨0, _⟩ => (c, s)
  | ⟨1, _⟩ => (-s, c)
  | ⟨2, _⟩ => (-c, -s)
  | ⟨3, _⟩ => (s, -c)

/-- Point `(b, t, q)` in the `8m`-point inscribed-square Lenz configuration in `ℝ^4`:
`b : Fin 2` selects one of the two orthogonal circles of radius `1/√2`,
`t : Fin m` selects the `t`-th rotated unit square (angle `α_t = 1/(t+1) ∈ (0, π/2)`),
and `q : Fin 4` selects the vertex of that square. -/
noncomputable def sqPoint (m : ℕ) (x : Fin 2 × Fin m × Fin 4) : ℝ^ 4 :=
  let b := x.1
  let t := x.2.1
  let q := x.2.2
  let c := Real.cos (1 / ((t.val : ℝ) + 1)) / Real.sqrt 2
  let s := Real.sin (1 / ((t.val : ℝ) + 1)) / Real.sqrt 2
  let uv := quadCoord q c s
  WithLp.toLp 2 (fun k : Fin 4 =>
    if b.val = 0 then
      if k.val = 0 then uv.1 else if k.val = 1 then uv.2 else 0
    else
      if k.val = 2 then uv.1 else if k.val = 3 then uv.2 else 0)

private lemma quadCoord_norm_sq (q : Fin 4) (c s : ℝ) :
    (quadCoord q c s).1 ^ 2 + (quadCoord q c s).2 ^ 2 = c ^ 2 + s ^ 2 := by
  fin_cases q <;> dsimp [quadCoord] <;> ring

private lemma quadCoord_step_dist_sq (q : Fin 4) (c s : ℝ) :
    ((quadCoord q c s).1 - (quadCoord (q + 1) c s).1) ^ 2 +
    ((quadCoord q c s).2 - (quadCoord (q + 1) c s).2) ^ 2 = 2 * (c ^ 2 + s ^ 2) := by
  fin_cases q <;> dsimp [quadCoord] <;> ring

private lemma quadCoord_diag_dist_sq (q : Fin 4) (c s : ℝ) :
    ((quadCoord q c s).1 - (quadCoord (q + 2) c s).1) ^ 2 +
    ((quadCoord q c s).2 - (quadCoord (q + 2) c s).2) ^ 2 = 4 * (c ^ 2 + s ^ 2) := by
  fin_cases q <;> dsimp [quadCoord] <;> ring

private lemma cos_sin_half_sq (θ : ℝ) :
    (Real.cos θ / Real.sqrt 2) ^ 2 + (Real.sin θ / Real.sqrt 2) ^ 2 = 1 / 2 := by
  have hsq2 : (Real.sqrt 2) ^ 2 = 2 := Real.sq_sqrt (by norm_num)
  have hcs : Real.cos θ ^ 2 + Real.sin θ ^ 2 = 1 := Real.cos_sq_add_sin_sq θ
  field_simp [Real.sqrt_ne_zero'.mpr (by norm_num : (0 : ℝ) < 2)]
  nlinarith [hsq2, hcs]

private lemma sqPoint_injective (m : ℕ) : Function.Injective (sqPoint m) := by
  rintro ⟨b₁, t₁, q₁⟩ ⟨b₂, t₂, q₂⟩ h
  have hc₁ : 0 < Real.cos (1 / ((t₁.val : ℝ) + 1)) / Real.sqrt 2 :=
    div_pos (cos_inv_nat_pos t₁.val) (Real.sqrt_pos.mpr (by norm_num))
  have hs₁ : 0 < Real.sin (1 / ((t₁.val : ℝ) + 1)) / Real.sqrt 2 :=
    div_pos (sin_inv_nat_pos t₁.val) (Real.sqrt_pos.mpr (by norm_num))
  have hc₂ : 0 < Real.cos (1 / ((t₂.val : ℝ) + 1)) / Real.sqrt 2 :=
    div_pos (cos_inv_nat_pos t₂.val) (Real.sqrt_pos.mpr (by norm_num))
  have hs₂ : 0 < Real.sin (1 / ((t₂.val : ℝ) + 1)) / Real.sqrt 2 :=
    div_pos (sin_inv_nat_pos t₂.val) (Real.sqrt_pos.mpr (by norm_num))
  have hb : b₁ = b₂ := by
    by_contra hne
    have h0 := congrArg (fun v : ℝ^ 4 => v 0) h
    have h2 := congrArg (fun v : ℝ^ 4 => v 2) h
    fin_cases b₁ <;> fin_cases b₂
    · exact hne rfl
    · simp only [sqPoint, WithLp.ofLp_toLp, Fin.val_zero, ↓reduceIte,
        OfNat.zero_ne_ofNat] at h0
      fin_cases q₁ <;> dsimp [quadCoord] at h0 <;> linarith
    · simp only [sqPoint, WithLp.ofLp_toLp, Fin.val_zero, ↓reduceIte,
        OfNat.zero_ne_ofNat] at h0
      fin_cases q₂ <;> dsimp [quadCoord] at h0 <;> linarith
    · exact hne rfl
  subst hb
  have huv : quadCoord q₁ (Real.cos (1 / ((t₁.val : ℝ) + 1)) / Real.sqrt 2)
      (Real.sin (1 / ((t₁.val : ℝ) + 1)) / Real.sqrt 2) =
      quadCoord q₂ (Real.cos (1 / ((t₂.val : ℝ) + 1)) / Real.sqrt 2)
      (Real.sin (1 / ((t₂.val : ℝ) + 1)) / Real.sqrt 2) := by
    fin_cases b₁
    · have h0 := congrArg (fun v : ℝ^ 4 => v 0) h
      have h1 := congrArg (fun v : ℝ^ 4 => v 1) h
      simp only [sqPoint, WithLp.ofLp_toLp, Fin.val_zero, Fin.val_one, ↓reduceIte] at h0 h1
      exact Prod.ext h0 h1
    · have h2 := congrArg (fun v : ℝ^ 4 => v 2) h
      have h3 := congrArg (fun v : ℝ^ 4 => v 3) h
      simp only [sqPoint, WithLp.ofLp_toLp, Fin.val_two, ↓reduceIte] at h2 h3
      have h3val : (3 : Fin 4).val = 3 := rfl
      simp only [h3val, show (3 : ℕ) ≠ 2 by decide, ↓reduceIte] at h3
      exact Prod.ext h2 h3
  have h1 := congrArg Prod.fst huv
  have h2 := congrArg Prod.snd huv
  have hq : q₁ = q₂ := by
    fin_cases q₁ <;> fin_cases q₂ <;> dsimp [quadCoord] at h1 h2 <;>
      first | rfl | linarith
  subst hq
  have hcos_div : Real.cos (1 / ((t₁.val : ℝ) + 1)) / Real.sqrt 2 =
      Real.cos (1 / ((t₂.val : ℝ) + 1)) / Real.sqrt 2 := by
    fin_cases q₁ <;> dsimp [quadCoord] at h1 h2 <;> linarith
  have hsqrt : Real.sqrt 2 ≠ 0 := Real.sqrt_ne_zero'.mpr (by norm_num)
  have hcos : Real.cos (1 / ((t₁.val : ℝ) + 1)) = Real.cos (1 / ((t₂.val : ℝ) + 1)) :=
    (div_left_inj' hsqrt).mp hcos_div
  have ht : t₁ = t₂ := Fin.ext (cos_inv_nat_injective hcos)
  subst ht
  rfl

private lemma sqPoint_dist_inter {m : ℕ} (t₁ t₂ : Fin m) (q₁ q₂ : Fin 4) :
    dist (sqPoint m (0, t₁, q₁)) (sqPoint m (1, t₂, q₂)) = 1 := by
  rw [EuclideanSpace.dist_eq, Fin.sum_univ_four]
  simp only [sqPoint, WithLp.ofLp_toLp, Fin.val_zero, Fin.val_one, Fin.val_two,
    show (3 : Fin 4).val = 3 by rfl, ↓reduceIte,
    show (1 : ℕ) ≠ 0 by decide, show (2 : ℕ) ≠ 0 by decide, show (2 : ℕ) ≠ 1 by decide,
    show (3 : ℕ) ≠ 0 by decide, show (3 : ℕ) ≠ 1 by decide, show (3 : ℕ) ≠ 2 by decide,
    show (0 : ℕ) ≠ 2 by decide, show (0 : ℕ) ≠ 3 by decide,
    show (1 : ℕ) ≠ 2 by decide, show (1 : ℕ) ≠ 3 by decide,
    Real.dist_eq, sub_zero, zero_sub, abs_neg, sq_abs]
  rw [quadCoord_norm_sq, add_assoc, quadCoord_norm_sq, cos_sin_half_sq, cos_sin_half_sq]
  norm_num

private lemma sqPoint_dist_step {m : ℕ} (b : Fin 2) (t : Fin m) (q : Fin 4) :
    dist (sqPoint m (b, t, q)) (sqPoint m (b, t, q + 1)) = 1 := by
  rw [EuclideanSpace.dist_eq, Fin.sum_univ_four]
  fin_cases b
  · simp only [sqPoint, WithLp.ofLp_toLp, Fin.val_zero, Fin.val_one, Fin.val_two,
      show (3 : Fin 4).val = 3 by rfl, ↓reduceIte,
      show (1 : ℕ) ≠ 0 by decide, show (2 : ℕ) ≠ 0 by decide, show (2 : ℕ) ≠ 1 by decide,
      show (3 : ℕ) ≠ 0 by decide, show (3 : ℕ) ≠ 1 by decide,
      Real.dist_eq, sub_self, abs_zero, zero_pow (by norm_num : 2 ≠ 0), add_zero, sq_abs]
    rw [quadCoord_step_dist_sq, cos_sin_half_sq]
    norm_num
  · simp only [sqPoint, WithLp.ofLp_toLp, Fin.val_zero, Fin.val_one, Fin.val_two,
      show (3 : Fin 4).val = 3 by rfl, ↓reduceIte,
      show (1 : ℕ) ≠ 0 by decide, show (0 : ℕ) ≠ 2 by decide, show (0 : ℕ) ≠ 3 by decide,
      show (1 : ℕ) ≠ 2 by decide, show (1 : ℕ) ≠ 3 by decide, show (3 : ℕ) ≠ 2 by decide,
      Real.dist_eq, sub_self, abs_zero, zero_pow (by norm_num : 2 ≠ 0), zero_add, sq_abs]
    rw [quadCoord_step_dist_sq, cos_sin_half_sq]
    norm_num

private lemma sqPoint_dist_diag {m : ℕ} (b : Fin 2) (t : Fin m) (q : Fin 4) :
    dist (sqPoint m (b, t, q)) (sqPoint m (b, t, q + 2)) = Real.sqrt 2 := by
  rw [EuclideanSpace.dist_eq, Fin.sum_univ_four]
  fin_cases b
  · simp only [sqPoint, WithLp.ofLp_toLp, Fin.val_zero, Fin.val_one, Fin.val_two,
      show (3 : Fin 4).val = 3 by rfl, ↓reduceIte,
      show (1 : ℕ) ≠ 0 by decide, show (2 : ℕ) ≠ 0 by decide, show (2 : ℕ) ≠ 1 by decide,
      show (3 : ℕ) ≠ 0 by decide, show (3 : ℕ) ≠ 1 by decide,
      Real.dist_eq, sub_self, abs_zero, zero_pow (by norm_num : 2 ≠ 0), add_zero, sq_abs]
    rw [quadCoord_diag_dist_sq, cos_sin_half_sq]
    norm_num
  · simp only [sqPoint, WithLp.ofLp_toLp, Fin.val_zero, Fin.val_one, Fin.val_two,
      show (3 : Fin 4).val = 3 by rfl, ↓reduceIte,
      show (1 : ℕ) ≠ 0 by decide, show (0 : ℕ) ≠ 2 by decide, show (0 : ℕ) ≠ 3 by decide,
      show (1 : ℕ) ≠ 2 by decide, show (1 : ℕ) ≠ 3 by decide, show (3 : ℕ) ≠ 2 by decide,
      Real.dist_eq, sub_self, abs_zero, zero_pow (by norm_num : 2 ≠ 0), zero_add, sq_abs]
    rw [quadCoord_diag_dist_sq, cos_sin_half_sq]
    norm_num

/-- The `8m`-point set in `ℝ^4` consisting of `m` inscribed unit squares on each of two
orthogonal circles of radius `1/√2`. -/
noncomputable def sqConfig (m : ℕ) : Finset (ℝ^ 4) :=
  Finset.univ.image (sqPoint m)

lemma card_sqConfig (m : ℕ) : (sqConfig m).card = 8 * m := by
  unfold sqConfig
  rw [Finset.card_image_of_injective _ (sqPoint_injective m), Finset.card_univ,
    Fintype.card_prod, Fintype.card_prod, Fintype.card_fin, Fintype.card_fin, Fintype.card_fin]
  ring

theorem unitDistNum_sqConfig_ge (m : ℕ) :
    16 * m ^ 2 + 8 * m ≤ unitDistNum (sqConfig m) := by
  let interMap : (Fin m × Fin 4) × (Fin m × Fin 4) → Sym2 (ℝ^ 4) :=
    fun e => s(sqPoint m (0, e.1.1, e.1.2), sqPoint m (1, e.2.1, e.2.2))
  let intraMap : Fin 2 × Fin m × Fin 4 → Sym2 (ℝ^ 4) :=
    fun e => s(sqPoint m (e.1, e.2.1, e.2.2), sqPoint m (e.1, e.2.1, e.2.2 + 1))
  let E_inter : Finset (Sym2 (ℝ^ 4)) := Finset.univ.image interMap
  let E_intra : Finset (Sym2 (ℝ^ 4)) := Finset.univ.image intraMap
  have hinter_inj : Function.Injective interMap := by
    rintro ⟨⟨t₁, q₁⟩, ⟨t₂, q₂⟩⟩ ⟨⟨t₁', q₁'⟩, ⟨t₂', q₂'⟩⟩ h
    simp only [interMap, Sym2.eq_iff] at h
    rcases h with ⟨h1, h2⟩ | ⟨h1, _⟩
    · have h1' := sqPoint_injective m h1
      have h2' := sqPoint_injective m h2
      rcases h1' with ⟨_, rfl, rfl⟩
      rcases h2' with ⟨_, rfl, rfl⟩
      rfl
    · have h1' := sqPoint_injective m h1
      have : (0 : Fin 2) = 1 := congrArg Prod.fst h1'
      exact absurd this (by decide)
  have hintra_inj : Function.Injective intraMap := by
    rintro ⟨b₁, t₁, q₁⟩ ⟨b₂, t₂, q₂⟩ h
    simp only [intraMap, Sym2.eq_iff] at h
    rcases h with ⟨h1, _⟩ | ⟨h1, h2⟩
    · exact sqPoint_injective m h1
    · have h1' := sqPoint_injective m h1
      have h2' := sqPoint_injective m h2
      have hq1 : q₁ = q₂ + 1 := congrArg (fun x => x.2.2) h1'
      have hq2 : q₁ + 1 = q₂ := congrArg (fun x => x.2.2) h2'
      rw [hq1] at hq2
      fin_cases q₂ <;> exact absurd hq2 (by decide)
  have hdisj : Disjoint E_inter E_intra := by
    rw [Finset.disjoint_left]
    intro p hp1 hp2
    rcases Finset.mem_image.mp hp1 with ⟨⟨⟨t₁, q₁⟩, ⟨t₂, q₂⟩⟩, _, rfl⟩
    rcases Finset.mem_image.mp hp2 with ⟨⟨b, t, q⟩, _, h⟩
    simp only [interMap, intraMap, Sym2.eq_iff] at h
    rcases h with ⟨h1, h2⟩ | ⟨h1, h2⟩
    · have hb1 : b = 0 := congrArg Prod.fst (sqPoint_injective m h1)
      have hb2 : b = 1 := congrArg Prod.fst (sqPoint_injective m h2)
      rw [hb1] at hb2
      exact absurd hb2 (by decide)
    · have hb1 : b = 1 := congrArg Prod.fst (sqPoint_injective m h1)
      have hb2 : b = 0 := congrArg Prod.fst (sqPoint_injective m h2)
      rw [hb1] at hb2
      exact absurd hb2 (by decide)
  have hsub : E_inter ∪ E_intra ⊆
      (sqConfig m).sym2.filter (fun p => dist p.out.1 p.out.2 = 1) := by
    intro p hp
    simp only [Finset.mem_union] at hp
    rcases hp with hp | hp
    · rcases Finset.mem_image.mp hp with ⟨⟨⟨t₁, q₁⟩, ⟨t₂, q₂⟩⟩, _, rfl⟩
      simp only [Finset.mem_filter, Finset.mem_sym2_iff, interMap, sqConfig]
      refine ⟨?_, ?_⟩
      · intro x hx
        rw [Sym2.mem_iff] at hx
        rcases hx with rfl | rfl <;> exact Finset.mem_image_of_mem _ (Finset.mem_univ _)
      · rw [sym2_out_dist]
        exact sqPoint_dist_inter t₁ t₂ q₁ q₂
    · rcases Finset.mem_image.mp hp with ⟨⟨b, t, q⟩, _, rfl⟩
      simp only [Finset.mem_filter, Finset.mem_sym2_iff, intraMap, sqConfig]
      refine ⟨?_, ?_⟩
      · intro x hx
        rw [Sym2.mem_iff] at hx
        rcases hx with rfl | rfl <;> exact Finset.mem_image_of_mem _ (Finset.mem_univ _)
      · rw [sym2_out_dist]
        exact sqPoint_dist_step b t q
  have hcard_inter : E_inter.card = 16 * m ^ 2 := by
    rw [Finset.card_image_of_injective _ hinter_inj, Finset.card_univ]
    simp only [Fintype.card_prod, Fintype.card_fin]
    ring
  have hcard_intra : E_intra.card = 8 * m := by
    rw [Finset.card_image_of_injective _ hintra_inj, Finset.card_univ,
      Fintype.card_prod, Fintype.card_prod,
      Fintype.card_fin, Fintype.card_fin, Fintype.card_fin]
    ring
  calc
    16 * m ^ 2 + 8 * m = E_inter.card + E_intra.card := by rw [hcard_inter, hcard_intra]
    _ = (E_inter ∪ E_intra).card := (Finset.card_union_of_disjoint hdisj).symm
    _ ≤ unitDistNum (sqConfig m) := Finset.card_le_card hsub

/-- Exact `8 ∣ n` lower bound in `ℝ^4` (in `ℕ`): `f 4 n ≥ n^2 / 4 + n`. -/
public theorem erdos_1085_d4_eight_div (n : ℕ) (h8 : 8 ∣ n) :
    n ^ 2 / 4 + n ≤ f 4 n := by
  rcases h8 with ⟨m, rfl⟩
  have hcalc : (8 * m) ^ 2 / 4 + 8 * m = 16 * m ^ 2 + 8 * m := by
    have : (8 * m) ^ 2 = 4 * (16 * m ^ 2) := by ring
    rw [this, Nat.mul_div_right _ (by norm_num)]
  rw [hcalc]
  exact le_trans (unitDistNum_sqConfig_ge m) (unitDistNum_le_f (sqConfig m) (card_sqConfig m))

/-- Exact `8 ∣ n` lower bound in `ℝ^4` (in `ℝ`): `f 4 n ≥ n^2 / 4 + n`. -/
public theorem erdos_1085_d4_eight_div_real (n : ℕ) (h8 : 8 ∣ n) :
    (n : ℝ) ^ 2 / 4 + (n : ℝ) ≤ f 4 n := by
  rcases h8 with ⟨m, rfl⟩
  have hnat : 16 * m ^ 2 + 8 * m ≤ f 4 (8 * m) :=
    le_trans (unitDistNum_sqConfig_ge m) (unitDistNum_le_f (sqConfig m) (card_sqConfig m))
  have hreal : ((16 * m ^ 2 + 8 * m : ℕ) : ℝ) ≤ (f 4 (8 * m) : ℝ) := by exact_mod_cast hnat
  push_cast at hreal ⊢
  linarith

/-- The `n = 8` 16-cell (orthoplex) in `ℝ^4` has **exact** unit-distance count `24`. -/
theorem unitDistNum_16cell_exact : unitDistNum (sqConfig 1) = 24 := by
  apply le_antisymm
  · -- Upper bound: all 36 elements of `(sqConfig 1).sym2` minus the 8 self-pairs and 4 diagonals
    have hcard_sym2 : (sqConfig 1).sym2.card = 36 := by
      rw [Finset.card_sym2, card_sqConfig 1]
      decide
    let selfMap : Fin 2 × Fin 1 × Fin 4 → Sym2 (ℝ^ 4) := fun x => s(sqPoint 1 x, sqPoint 1 x)
    let diagMap : Fin 2 × Fin 2 → Sym2 (ℝ^ 4) :=
      fun e => s(sqPoint 1 (e.1, 0, ⟨e.2.val, by omega⟩),
                 sqPoint 1 (e.1, 0, ⟨e.2.val, by omega⟩ + 2))
    let E_self : Finset (Sym2 (ℝ^ 4)) := Finset.univ.image selfMap
    let E_diag : Finset (Sym2 (ℝ^ 4)) := Finset.univ.image diagMap
    have hself_inj : Function.Injective selfMap := by
      intro x y h
      simp only [selfMap, Sym2.eq_iff] at h
      rcases h with ⟨h1, _⟩ | ⟨h1, _⟩ <;> exact sqPoint_injective 1 h1
    have hdiag_inj : Function.Injective diagMap := by
      rintro ⟨b₁, j₁⟩ ⟨b₂, j₂⟩ h
      simp only [diagMap, Sym2.eq_iff] at h
      rcases h with ⟨h1, _⟩ | ⟨h1, _⟩
      · have h1' := sqPoint_injective 1 h1
        have hb : b₁ = b₂ := congrArg Prod.fst h1'
        have hj : j₁.val = j₂.val := congrArg (fun x => x.2.2.val) h1'
        exact Prod.ext hb (Fin.ext hj)
      · have h1' := sqPoint_injective 1 h1
        have hq : (⟨j₁.val, by omega⟩ : Fin 4) = (⟨j₂.val, by omega⟩ : Fin 4) + 2 :=
          congrArg (fun x => x.2.2) h1'
        fin_cases j₁ <;> fin_cases j₂ <;> exact absurd hq (by decide)
    have hdisj_sd : Disjoint E_self E_diag := by
      rw [Finset.disjoint_left]
      intro p hp1 hp2
      rcases Finset.mem_image.mp hp1 with ⟨x, _, rfl⟩
      rcases Finset.mem_image.mp hp2 with ⟨⟨b, j⟩, _, h⟩
      simp only [selfMap, diagMap, Sym2.eq_iff] at h
      rcases h with ⟨h1, h2⟩ | ⟨h1, h2⟩ <;> {
        have hx1 := sqPoint_injective 1 h1
        have hx2 := sqPoint_injective 1 h2
        rw [← hx1] at hx2
        have hq : (⟨j.val, by omega⟩ : Fin 4) + 2 = (⟨j.val, by omega⟩ : Fin 4) :=
          congrArg (fun z => z.2.2) hx2
        fin_cases j <;> exact absurd hq (by decide)
      }
    have hbad_sub : E_self ∪ E_diag ⊆
        (sqConfig 1).sym2.filter (fun p => dist p.out.1 p.out.2 ≠ 1) := by
      intro p hp
      simp only [Finset.mem_union] at hp
      rcases hp with hp | hp
      · rcases Finset.mem_image.mp hp with ⟨x, _, rfl⟩
        simp only [Finset.mem_filter, Finset.mem_sym2_iff, selfMap, sqConfig]
        refine ⟨?_, ?_⟩
        · intro y hy
          rw [Sym2.mem_iff] at hy
          rcases hy with rfl | rfl <;> exact Finset.mem_image_of_mem _ (Finset.mem_univ _)
        · rw [sym2_out_dist, dist_self]
          norm_num
      · rcases Finset.mem_image.mp hp with ⟨⟨b, j⟩, _, rfl⟩
        simp only [Finset.mem_filter, Finset.mem_sym2_iff, diagMap, sqConfig]
        refine ⟨?_, ?_⟩
        · intro y hy
          rw [Sym2.mem_iff] at hy
          rcases hy with rfl | rfl <;> exact Finset.mem_image_of_mem _ (Finset.mem_univ _)
        · rw [sym2_out_dist, sqPoint_dist_diag]
          intro hsqrt
          have h2 : (Real.sqrt 2) ^ 2 = 1 ^ 2 := congrArg (· ^ 2) hsqrt
          rw [Real.sq_sqrt (by norm_num)] at h2
          norm_num at h2
    have hbad_card : 12 ≤ ((sqConfig 1).sym2.filter (fun p => dist p.out.1 p.out.2 ≠ 1)).card := by
      have h1 : E_self.card = 8 := by
        rw [Finset.card_image_of_injective _ hself_inj, Finset.card_univ,
          Fintype.card_prod, Fintype.card_prod, Fintype.card_fin, Fintype.card_fin, Fintype.card_fin]
      have h2 : E_diag.card = 4 := by
        rw [Finset.card_image_of_injective _ hdiag_inj, Finset.card_univ]
        simp only [Fintype.card_prod, Fintype.card_fin]
      calc
        12 = E_self.card + E_diag.card := by rw [h1, h2]
        _ = (E_self ∪ E_diag).card := (Finset.card_union_of_disjoint hdisj_sd).symm
        _ ≤ _ := Finset.card_le_card hbad_sub
    have hsplit :
        ((sqConfig 1).sym2.filter (fun p => dist p.out.1 p.out.2 = 1)).card +
        ((sqConfig 1).sym2.filter (fun p => dist p.out.1 p.out.2 ≠ 1)).card =
        (sqConfig 1).sym2.card := by
      have hunion :
          (sqConfig 1).sym2.filter (fun p => dist p.out.1 p.out.2 = 1) ∪
          (sqConfig 1).sym2.filter (fun p => dist p.out.1 p.out.2 ≠ 1) =
          (sqConfig 1).sym2 := by
        ext p
        simp only [Finset.mem_union, Finset.mem_filter]
        exact ⟨fun h => h.elim And.left And.left, fun hp =>
          if h : dist p.out.1 p.out.2 = 1 then Or.inl ⟨hp, h⟩ else Or.inr ⟨hp, h⟩⟩
      have hdisj : Disjoint
          ((sqConfig 1).sym2.filter (fun p => dist p.out.1 p.out.2 = 1))
          ((sqConfig 1).sym2.filter (fun p => dist p.out.1 p.out.2 ≠ 1)) := by
        rw [Finset.disjoint_left]
        intro p hp1 hp2
        simp only [Finset.mem_filter] at hp1 hp2
        exact hp2.2 hp1.2
      rw [← Finset.card_union_of_disjoint hdisj, hunion]
    unfold unitDistNum
    omega
  · simpa using unitDistNum_sqConfig_ge 1

/-- Corollary: `f 4 8 ≥ 24` via the 16-cell. -/
public theorem erdos_1085_d4_16cell : 24 ≤ f 4 8 := by
  simpa using erdos_1085_d4_eight_div 8 ⟨1, rfl⟩

end Erdos1085
