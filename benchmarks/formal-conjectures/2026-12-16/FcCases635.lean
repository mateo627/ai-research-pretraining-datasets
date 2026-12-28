/-
The statement and definitions come from the Formal Conjectures Authors (2026),
FormalConjectures/ErdosProblems/635.lean, under Apache-2.0.
This file supplies Lean 4.36 proofs for three previously unfilled statements.
Both variants follow the constructions described in the source comments.
The proof of part (ii) uses the second moment of prime divisibility indicators.
-/
import Fc635

namespace Erdos635

open Finset

private def odds (N : ℕ) : Finset ℕ :=
  (range ((N + 1) / 2)).image (fun i => 2 * i + 1)

private theorem odds_card (N : ℕ) : (odds N).card = (N + 1) / 2 := by
  unfold odds
  rw [card_image_of_injective _ (by intro a b h; change 2*a+1 = 2*b+1 at h; omega), card_range]

private theorem odds_subset (N : ℕ) : odds N ⊆ Icc 1 N := by
  intro a ha
  obtain ⟨i, hi, rfl⟩ := mem_image.mp ha
  have := mem_range.mp hi
  rw [mem_Icc]
  omega

private theorem odds_admissible (N : ℕ) : IsAdmissible 1 (odds N) := by
  intro a ha b hb hab hd
  obtain ⟨i, hi, rfl⟩ := mem_image.mp ha
  obtain ⟨j, hj, rfl⟩ := mem_image.mp hb
  have even : 2 ∣ (2 * j + 1) - (2 * i + 1) := ⟨j - i, by omega⟩
  have bad := even.trans hd
  omega

/-- Each pair of consecutive integers contributes at most one point.
The odd integers realize the upper bound. -/
theorem erdos_635.variants.t_eq_one (N : ℕ) : maxCard 1 N = (N + 1) / 2 := by
  classical
  apply le_antisymm
  · apply Finset.sup_le
    intro A hA
    obtain ⟨hsub, hadm⟩ := mem_filter.mp hA
    have hbound := mem_powerset.mp hsub
    let pair (a : ℕ) := (a - 1) / 2
    have inj : Set.InjOn pair (↑A : Set ℕ) := by
      intro a ha b hb he
      have ha' := mem_Icc.mp (hbound ha)
      have hb' := mem_Icc.mp (hbound hb)
      dsimp [pair] at he
      rcases lt_trichotomy a b with hab | hab | hab
      · have eq : b - a = 1 := by omega
        exact False.elim (hadm a ha b hb (by omega) (by rw [eq]; exact one_dvd _))
      · exact hab
      · have eq : a - b = 1 := by omega
        exact False.elim (hadm b hb a ha (by omega) (by rw [eq]; exact one_dvd _))
    have cover : A.image pair ⊆ range ((N + 1) / 2) := by
      intro t ht
      obtain ⟨a, ha, rfl⟩ := mem_image.mp ht
      have := mem_Icc.mp (hbound ha)
      rw [mem_range]
      dsimp [pair]
      omega
    simpa only [card_image_iff.mpr inj, card_range] using card_le_card cover
  · rw [← odds_card N]
    exact card_le_maxCard (odds_subset N) (odds_admissible N)

/-- We use 2, 8, 32, ... alongside all odd numbers. -/
private def evenPowers (N : ℕ) : Finset ℕ :=
  (range (Nat.log 4 N)).image (fun i => 2 * 4 ^ i)

private theorem evenPowers_card (N : ℕ) : (evenPowers N).card = Nat.log 4 N := by
  have inj : Function.Injective (fun i : ℕ => 2 * 4 ^ i) := by
    intro i j e
    change 2 * 4 ^ i = 2 * 4 ^ j at e
    have h := Nat.eq_of_mul_eq_mul_left (by decide : 0 < 2) e
    exact (pow_right_strictMono₀ (by norm_num : (1 : ℕ) < 4)).injective h
  unfold evenPowers
  rw [card_image_of_injective _ inj, card_range]

private theorem power_subset {N : ℕ} (hN : 1 ≤ N) : evenPowers N ⊆ Icc 1 N := by
  intro a ha
  obtain ⟨i, hi, rfl⟩ := mem_image.mp ha
  have le : 4 ^ (i + 1) ≤ 4 ^ Nat.log 4 N :=
    Nat.pow_le_pow_right (by decide) (mem_range.mp hi)
  rw [pow_succ] at le
  have upper := Nat.pow_log_le_self 4 (by omega : N ≠ 0)
  have pos : 0 < 4 ^ i := by positivity
  rw [mem_Icc]
  omega

private theorem dvd_evenPower {d i : ℕ} (hd : 2 ≤ d) (h : d ∣ 2 * 4 ^ i) : 2 ∣ d := by
  have e : 2 * 4 ^ i = 2 ^ (2 * i + 1) := by
    rw [pow_succ, pow_mul]
    ring
  rw [e] at h
  obtain ⟨k, -, rfl⟩ := (Nat.dvd_prime_pow Nat.prime_two).mp h
  cases k with
  | zero => norm_num at hd
  | succ k => rw [pow_succ]; exact dvd_mul_left _ _

private theorem power_gap {i j : ℕ} (h : 2 * 4 ^ i < 2 * 4 ^ j) :
    2 * 4 ^ i < 2 * 4 ^ j - 2 * 4 ^ i := by
  have lt : i < j := by
    by_contra! he
    have := Nat.pow_le_pow_right (by decide : 0 < 4) he
    omega
  have le : 4 ^ (i+1) ≤ 4 ^ j := Nat.pow_le_pow_right (by decide) lt
  rw [pow_succ] at le
  have pos : 0 < 4 ^ i := by positivity
  omega

private theorem combined_admissible (N : ℕ) : IsAdmissible 2 (odds N ∪ evenPowers N) := by
  intro a ha b hb hab hd
  have da : b - a ∣ a := by
    have div := Nat.dvd_sub hd (dvd_refl (b - a))
    rwa [Nat.sub_sub_self (by omega : a ≤ b)] at div
  rcases mem_union.mp ha with hao | hae <;> rcases mem_union.mp hb with hbo | hbe
  · exact odds_admissible N a hao b hbo (by omega) hd
  · obtain ⟨i, _, rfl⟩ := mem_image.mp hao
    obtain ⟨j, _, rfl⟩ := mem_image.mp hbe
    have := (dvd_evenPower hab hd).trans da
    omega
  · obtain ⟨i, _, rfl⟩ := mem_image.mp hae
    obtain ⟨j, _, rfl⟩ := mem_image.mp hbo
    have := (dvd_evenPower hab da).trans hd
    omega
  · obtain ⟨i, _, rfl⟩ := mem_image.mp hae
    obtain ⟨j, _, rfl⟩ := mem_image.mp hbe
    exact (not_le_of_gt (power_gap (i := i) (j := j) (by omega)))
      (Nat.le_of_dvd (by positivity) da)

private theorem combined_card (N : ℕ) :
    (odds N ∪ evenPowers N).card = (N + 1) / 2 + Nat.log 4 N := by
  have disj : Disjoint (odds N) (evenPowers N) := by
    rw [disjoint_left]
    intro a ha hb
    obtain ⟨i, _, rfl⟩ := mem_image.mp ha
    obtain ⟨j, _, e⟩ := mem_image.mp hb
    change 2 * 4 ^ j = 2 * i + 1 at e
    omega
  rw [card_union_of_disjoint disj, odds_card, evenPowers_card]

private theorem log_bound {N : ℕ} (hN : 4 ≤ N) :
    (2 * Real.log 4)⁻¹ * Real.log N ≤ (Nat.log 4 N : ℝ) := by
  have logpos : 0 < Real.log 4 := Real.log_pos (by norm_num)
  have lower : 1 ≤ Nat.log 4 N := Nat.le_log_of_pow_le (by decide) (by simpa using hN)
  have upper : (N : ℝ) < 4 ^ (Nat.log 4 N + 1) := by
    exact_mod_cast Nat.lt_pow_succ_log_self (by decide : 1 < 4) N
  have step := Real.log_le_log (by positivity) upper.le
  rw [Real.log_pow, Nat.cast_add, Nat.cast_one] at step
  rw [inv_mul_le_iff₀ (by positivity)]
  have lower' : (1 : ℝ) ≤ Nat.log 4 N := by exact_mod_cast lower
  nlinarith [mul_nonneg (sub_nonneg.mpr lower') logpos.le]

/-- Adjoin powers of two with odd exponents to the odd numbers.
The estimate holds with threshold 4 and constant 1 / (2 log 4). -/
theorem erdos_635.variants.logarithmic_lower_bound :
    ∃ c : ℝ, 0 < c ∧ ∃ N₀ : ℕ, ∀ N ≥ N₀, ∃ A : Finset ℕ,
      A ⊆ Finset.Icc 1 N ∧ IsAdmissible 2 A ∧
        (N : ℝ) / 2 + c * Real.log N ≤ A.card := by
  have logpos : 0 < Real.log 4 := Real.log_pos (by norm_num)
  refine ⟨(2 * Real.log 4)⁻¹, by positivity, 4, ?_⟩
  intro N hN
  refine ⟨odds N ∪ evenPowers N, union_subset (odds_subset N) (power_subset (by omega)),
    combined_admissible N, ?_⟩
  rw [combined_card, Nat.cast_add]
  apply add_le_add _ (log_bound hN)
  rw [div_le_iff₀ (by norm_num : (0 : ℝ) < 2)]
  exact_mod_cast (show N ≤ (N + 1) / 2 * 2 by omega)

/-! ## The asymptotic upper bound for any fixed positive threshold

Choose a finite set of primes at least t whose reciprocal sum is large.
On the interval ending at a common multiple of all the doubled primes,
the number of chosen prime factors has known mean and small variance.
On A, every prime contributes at most half as much as on the interval.
-/

private noncomputable def primeMass (P : Finset ℕ) : ℝ := ∑ p ∈ P, (1 : ℝ) / p

private noncomputable def hit (p x : ℕ) : ℝ := if p ∣ x then 1 else 0

private noncomputable def weight (P : Finset ℕ) (x : ℕ) : ℝ := ∑ p ∈ P, hit p x

/-- Take disjoint prime blocks, each of reciprocal mass at least 1/2. -/
private theorem prime_blocks (r t : ℕ) :
    ∃ P : Finset ℕ, (∀ p ∈ P, p.Prime ∧ t ≤ p) ∧ (r : ℝ) / 2 ≤ primeMass P := by
  induction r generalizing t with
  | zero =>
    exact ⟨∅, by simp, by simp [primeMass]⟩
  | succ r ih =>
    let b := (4 ^ (t.primesBelow.card + 1)).succ
    let Q := b.primesBelow \ t.primesBelow
    have low : (1 : ℝ) / 2 ≤ primeMass Q := one_half_le_sum_primes_ge_one_div t
    obtain ⟨P, hP, hp⟩ := ih (max b t)
    have hQ (p : ℕ) (h : p ∈ Q) : p.Prime ∧ t ≤ p ∧ p < b := by
      obtain ⟨h₁,h₂⟩ := mem_sdiff.mp h
      obtain ⟨hb,pr⟩ := Nat.mem_primesBelow.mp h₁
      exact ⟨pr, le_of_not_gt fun ht => h₂ (Nat.mem_primesBelow.mpr ⟨ht,pr⟩), hb⟩
    have disj : Disjoint P Q := by
      rw [disjoint_left]
      intro p pa pb
      have := (hP p pa).2
      have := (hQ p pb).2.2
      omega
    refine ⟨P ∪ Q, ?_, ?_⟩
    · intro p h
      rcases mem_union.mp h with ha | hb
      · exact ⟨(hP p ha).1, (le_max_right b t).trans (hP p ha).2⟩
      · exact ⟨(hQ p hb).1,(hQ p hb).2.1⟩
    · unfold primeMass at *
      rw [sum_union disj, Nat.cast_succ]
      linarith

private theorem hit_count {p B : ℕ} (hp : 0 < p) (hd : p ∣ B) :
    ∑ x ∈ Icc 1 B, hit p x = (B : ℝ) * (1 / p) := by
  have e : (Icc 1 B).filter (fun x => p ∣ x) =
      (range B.succ).filter (fun x => x ≠ 0 ∧ p ∣ x) := by
    ext x
    simp only [mem_filter, mem_Icc, mem_range]
    omega
  unfold hit
  rw [sum_boole, e, Nat.card_multiples', Nat.cast_div hd (by positivity : (p : ℝ) ≠ 0)]
  ring

/-- Divide the p-multiples in A by p. The quotient set obeys the t = 1 rule.
If B is a multiple of 2p, at most half the multiples in the interval belong to A. -/
private theorem hit_capacity {p t B : ℕ} {A : Finset ℕ}
    (hp : 0 < p) (ht : t ≤ p) (hd : p * 2 ∣ B)
    (hA : A ⊆ Icc 1 B) (had : IsAdmissible t A) :
    2 * (∑ x ∈ A, hit p x) ≤ (B : ℝ) * (1 / p) := by
  let S := A.filter (fun x => p ∣ x)
  let f (x : ℕ) := x / p
  have recover (x : ℕ) (h : x ∈ S) : p * f x = x :=
    Nat.mul_div_cancel' (mem_filter.mp h).2
  have inj : Set.InjOn f (↑S : Set ℕ) := by
    intro a ha b hb h
    exact (recover a ha).symm.trans ((congrArg (p * ·) h).trans (recover b hb))
  have sub : S.image f ⊆ Icc 1 (B / p) := by
    intro a ha
    obtain ⟨x,hx,rfl⟩ := mem_image.mp ha
    obtain ⟨pos,le⟩ := mem_Icc.mp (hA (mem_filter.mp hx).1)
    refine mem_Icc.mpr ⟨?_, Nat.div_le_div_right le⟩
    by_contra! h
    have e := recover x hx
    rw [show f x = 0 by omega, mul_zero] at e
    omega
  have ok : IsAdmissible 1 (S.image f) := by
    intro a ha b hb hl dv
    obtain ⟨x, hx, rfl⟩ := mem_image.mp ha
    obtain ⟨y, hy, rfl⟩ := mem_image.mp hb
    have eq : p * (f y - f x) = y - x := by
      rw [Nat.mul_sub, recover y hy, recover x hx]
    apply had x (mem_filter.mp hx).1 y (mem_filter.mp hy).1
    · rw [← eq]
      exact ht.trans (Nat.le_mul_of_pos_right p hl)
    · rw [← eq]
      have d := mul_dvd_mul_left p dv
      rw [recover y hy] at d
      exact d
  have h := card_le_maxCard sub ok
  rw [erdos_635.variants.t_eq_one, card_image_iff.mpr inj] at h
  have even : 2 ∣ B / p := by
    obtain ⟨j,hj⟩ := hd
    rw [hj, mul_assoc, Nat.mul_div_cancel_left _ hp]
    exact dvd_mul_right _ _
  have cap : 2 * S.card ≤ B / p := by omega
  have hd' : p ∣ B := dvd_trans (dvd_mul_right _ _) hd
  have h' : 2 * (S.card : ℝ) ≤ ((B / p : ℕ) : ℝ) := by exact_mod_cast cap
  rw [Nat.cast_div hd' (by positivity : (p : ℝ) ≠ 0)] at h'
  unfold hit
  rw [sum_boole, mul_one_div]
  exact h'

private theorem hit_pair {p q B : ℕ} (hp : p.Prime) (hq : q.Prime)
    (hd : p ∣ B) (he : q ∣ B) :
    ∑ x ∈ Icc 1 B, hit p x * hit q x ≤
      (B : ℝ) * (1 / p) * (1 / q) + (if p = q then (B : ℝ) * (1 / p) else 0) := by
  by_cases h : p = q
  · subst q
    have sq (x : ℕ) : hit p x * hit p x = hit p x := by
      unfold hit
      split <;> simp
    simp only [sq, hit_count hp.pos hd, ite_true]
    exact le_add_of_nonneg_left (by positivity)
  · have co := (Nat.coprime_primes hp hq).mpr h
    have pair (x : ℕ) : hit p x * hit q x = hit (p * q) x := by
      have iff : p * q ∣ x ↔ p ∣ x ∧ q ∣ x :=
        ⟨fun a => ⟨dvd_trans (dvd_mul_right _ _) a, dvd_trans (dvd_mul_left _ _) a⟩,
          fun a => co.mul_dvd_of_dvd_of_dvd a.1 a.2⟩
      by_cases a : p ∣ x <;> by_cases b : q ∣ x <;> simp [hit, iff, a, b]
    simp only [pair, hit_count (Nat.mul_pos hp.pos hq.pos) (co.mul_dvd_of_dvd_of_dvd hd he),
      h, ↓reduceIte, add_zero, Nat.cast_mul]
    simp only [one_div, mul_inv_rev]
    exact le_of_eq (by ring)

private theorem weight_sum {P : Finset ℕ} {B : ℕ}
    (hP : ∀ p ∈ P, p.Prime) (hd : ∀ p ∈ P, p ∣ B) :
    ∑ x ∈ Icc 1 B, weight P x = (B : ℝ) * primeMass P := by
  unfold weight primeMass
  rw [sum_comm, mul_sum]
  exact sum_congr rfl fun p hp => hit_count (hP p hp).pos (hd p hp)

/-- Distinct prime-divisibility indicators have zero covariance on a complete period. -/
private theorem weight_sq {P : Finset ℕ} {B : ℕ}
    (hP : ∀ p ∈ P, p.Prime) (hd : ∀ p ∈ P, p ∣ B) :
    ∑ x ∈ Icc 1 B, (weight P x) ^ 2 ≤ (B : ℝ) * primeMass P * (primeMass P + 1) := by
  have row (p : ℕ) (hp : p ∈ P) :
      ∑ x ∈ Icc 1 B, hit p x * weight P x ≤ (B : ℝ) * (1 / p) * (primeMass P + 1) := by
    simp only [weight, mul_sum]
    rw [sum_comm]
    refine le_trans (sum_le_sum (fun q hq => hit_pair (hP p hp) (hP q hq) (hd p hp) (hd q hq))) ?_
    rw [sum_add_distrib, ← mul_sum]
    simp [hp, primeMass, mul_add]
  calc
    _ = ∑ p ∈ P, ∑ x ∈ Icc 1 B, hit p x * weight P x := by
      rw [sum_comm]
      apply sum_congr rfl
      intro x hx
      rw [← sum_mul, sq]
      rfl
    _ ≤ ∑ p ∈ P, (B : ℝ) * (1 / p) * (primeMass P + 1) := sum_le_sum row
    _ = _ := by rw [← sum_mul, ← mul_sum]; rfl

private theorem variance_bound {P : Finset ℕ} {B : ℕ}
    (hP : ∀ p ∈ P, p.Prime) (hd : ∀ p ∈ P, p ∣ B) :
    ∑ x ∈ Icc 1 B, (weight P x - primeMass P) ^ 2 ≤ (B : ℝ) * primeMass P := by
  simp only [sub_sq, sum_add_distrib, sum_sub_distrib, ← sum_mul, ← mul_sum, sum_const,
    nsmul_eq_mul, Nat.card_Icc, Nat.add_sub_cancel, weight_sum hP hd]
  linarith [weight_sq hP hd]

private theorem weighted_capacity {P : Finset ℕ} {t B : ℕ} {A : Finset ℕ}
    (hP : ∀ p ∈ P, p.Prime ∧ t ≤ p) (hd : ∀ p ∈ P, p * 2 ∣ B)
    (hA : A ⊆ Icc 1 B) (had : IsAdmissible t A) :
    2 * (∑ x ∈ A, weight P x) ≤ (B : ℝ) * primeMass P := by
  unfold weight primeMass
  rw [sum_comm, mul_sum, mul_sum]
  exact sum_le_sum fun p hp => hit_capacity (hP p hp).1.pos (hP p hp).2 (hd p hp) hA had

/-- A complete period bound. The square inequality avoids any independence
assumption about membership in the admissible set. -/
private theorem period_bound {P : Finset ℕ} {t B : ℕ} {A : Finset ℕ} {k : ℝ}
    (hk : 0 < k) (hm : k ^ 2 ≤ primeMass P)
    (hP : ∀ p ∈ P, p.Prime ∧ t ≤ p) (hd : ∀ p ∈ P, p * 2 ∣ B)
    (hA : A ⊆ Icc 1 B) (had : IsAdmissible t A) :
    (A.card : ℝ) ≤ (1 / 2 + k⁻¹) * B := by
  have hpos : 0 < primeMass P := lt_of_lt_of_le (by positivity) hm
  have count : (A.card : ℝ) ≤ B := by
    exact_mod_cast (show A.card ≤ B by simpa using card_le_card hA)
  have var : (∑ x ∈ A, (weight P x - primeMass P) ^ 2) ≤ (B : ℝ) * primeMass P := by
    refine le_trans (sum_le_sum_of_subset_of_nonneg hA (fun x _ _ => sq_nonneg _)) ?_
    exact variance_bound (fun p hp => (hP p hp).1)
      (fun p hp => dvd_trans (dvd_mul_right _ 2) (hd p hp))
  have bound : (A.card : ℝ) * k ^ 2 ≤ (B : ℝ) * primeMass P :=
    mul_le_mul count hm (sq_nonneg k) (by positivity)
  have weighted := mul_le_mul_of_nonneg_left (weighted_capacity hP hd hA had) hk.le
  have point (x : ℕ) :
      2 * k * (primeMass P - weight P x) ≤ (weight P x - primeMass P)^2 + k^2 := by
    nlinarith only [sq_nonneg (weight P x - primeMass P + k)]
  have young := sum_le_sum (s := A) (fun x _ => point x)
  simp only [← mul_sum, sum_add_distrib, sum_sub_distrib, sum_const, nsmul_eq_mul] at young
  apply le_of_mul_le_mul_right _ (show 0 < 2 * k * primeMass P by positivity)
  rw [show (1 / 2 + k⁻¹) * (B : ℝ) * (2 * k * primeMass P) =
        k * B * primeMass P + 2 * B * primeMass P by field_simp]
  linarith only [weighted, young, var, bound]

/-- Asymptotic upper density at most one half for every fixed positive threshold.
Round up to one full period. This adds at most a constant depending on t and ε. -/
theorem erdos_635.parts.ii : ∀ t : ℕ, 1 ≤ t → ∀ ε : ℝ, 0 < ε → ∃ N₀ : ℕ, ∀ N ≥ N₀,
      ∀ A : Finset ℕ, A ⊆ Finset.Icc 1 N → IsAdmissible t A →
        (A.card : ℝ) ≤ (1 / 2 + ε) * N := by
  intro t _ ε he
  let k : ℝ := 2 / ε
  have hk : 0 < k := by unfold k; positivity
  obtain ⟨r, hr⟩ := exists_nat_ge (2 * k ^ 2)
  obtain ⟨P,hP,hm⟩ := prime_blocks r t
  have hm' : k^2 ≤ primeMass P := by linarith
  let D := (∏ p ∈ P, p) * 2
  have pos : 0 < D :=
    Nat.mul_pos (prod_pos fun p hp => (hP p hp).1.pos) (by decide)
  obtain ⟨N₀,h₀⟩ := exists_nat_ge ((1 / 2 + ε / 2) * (D : ℝ) / (ε / 2))
  refine ⟨N₀, ?_⟩
  intro N hN A hA had
  let B := D * (N / D + 1)
  have lo : N ≤ B := (Nat.lt_mul_div_succ N pos).le
  have hi : B ≤ N + D := by
    unfold B
    rw [mul_add, mul_one, mul_comm D (N / D)]
    exact Nat.add_le_add_right (Nat.div_mul_le_self _ _) _
  have divs : ∀ p ∈ P, p * 2 ∣ B := by
    intro p hp
    have dv : p ∣ ∏ q ∈ P, q := dvd_prod_of_mem (fun q => q) hp
    exact dvd_trans (mul_dvd_mul_right dv 2) (dvd_mul_right D _)
  have sup : A ⊆ Icc 1 B := by
    intro x hx
    have m := mem_Icc.mp (hA hx)
    exact mem_Icc.mpr ⟨m.1,m.2.trans lo⟩
  have err : (1 / 2 + ε / 2) * (D : ℝ) ≤ (N : ℝ) * (ε / 2) :=
    (div_le_iff₀ (by positivity)).mp (h₀.trans (by exact_mod_cast hN))
  have h := period_bound hk hm' hP divs sup had
  rw [show k⁻¹ = ε / 2 from inv_div ..] at h
  calc
    _ ≤ (1 / 2 + ε / 2) * B := h
    _ ≤ (1 / 2 + ε / 2) * ((N : ℝ) + D) :=
      mul_le_mul_of_nonneg_left (by exact_mod_cast hi) (by positivity)
    _ ≤ _ := by linarith only [err]

end Erdos635
