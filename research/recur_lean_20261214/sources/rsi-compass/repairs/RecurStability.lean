import Mathlib

/-!
A bound on writes, not on predictions. The abstract state is the weighted
numerator and the positive denominator of the small model in blocks.py.
Arithmetic is over the reals. No claim about rounding or training is made.
-/

set_option autoImplicit false
set_option linter.all false
namespace RecurStability

variable {V : Type*} [NormedAddCommGroup V] [NormedSpace ℝ V]

structure Write (V : Type*) where
  value : V
  mass : ℝ
  keep : ℝ

def write (s : V × ℝ) (u : Write V) : V × ℝ :=
  (u.keep • s.1 + u.mass • u.value, u.keep * s.2 + u.mass)

noncomputable def read (s : V × ℝ) : V := s.2⁻¹ • s.1

def Admissible (R : ℝ) (u : Write V) : Prop :=
  0 ≤ u.keep ∧ 0 < u.mass ∧ ‖u.value‖ ≤ R

def Bounded (R : ℝ) (s : V × ℝ) : Prop :=
  0 < s.2 ∧ ‖s.1‖ ≤ s.2 * R

variable {R : ℝ} {s : V × ℝ} {u : Write V}

theorem initial_bound (h : Admissible R u) : Bounded R (u.mass • u.value,u.mass) := by
  refine ⟨h.2.1,?_⟩
  change ‖u.mass • u.value‖ ≤ u.mass * R
  rw [norm_smul, Real.norm_eq_abs, abs_of_pos h.2.1]
  exact mul_le_mul_of_nonneg_left h.2.2 h.2.1.le

theorem write_bounded (initial : Bounded R s) (incoming : Admissible R u) :
    Bounded R (write s u) := by
  rcases initial with ⟨positive,bound⟩
  rcases incoming with ⟨decay,weight,val⟩
  constructor
  · exact add_pos_of_nonneg_of_pos (mul_nonneg decay positive.le) weight
  · change ‖u.keep • s.1 + u.mass • u.value‖ ≤ (u.keep * s.2 + u.mass)*R
    refine (norm_add_le _ _).trans ?_
    rw [norm_smul, norm_smul, Real.norm_eq_abs, Real.norm_eq_abs,
        abs_of_nonneg decay, abs_of_pos weight, add_mul, mul_assoc]
    exact add_le_add (mul_le_mul_of_nonneg_left bound decay)
      (mul_le_mul_of_nonneg_left val weight.le)

theorem after_writes (us : List (Write V)) (initial : Bounded R s)
    (incoming : ∀ u ∈ us, Admissible R u) :
    Bounded R (us.foldl write s) := by
  induction us generalizing s with
  | nil => exact initial
  | cons u us ih =>
    rw [List.foldl_cons]
    exact ih (write_bounded initial (incoming _ (List.mem_cons_self ..)))
       (fun w h => incoming w (List.mem_cons_of_mem _ h))

theorem read_bounded (h : Bounded R s) : ‖read s‖ ≤ R := by
  rw [read,norm_smul,Real.norm_eq_abs, abs_of_pos (inv_pos.mpr h.1)]
  exact (inv_mul_le_iff₀ h.1).mpr h.2

theorem uniform_bound (us : List (Write V)) (initial : Admissible R u)
    (incoming : ∀ w ∈ us, Admissible R w) :
    ‖read (us.foldl write (u.mass • u.value,u.mass))‖ ≤ R :=
  read_bounded (after_writes us (initial_bound initial) incoming)

/-- The cache interpolation is a different update, with a gate in [0,1]. -/
theorem gate_bounded (a b : V) (ga : ‖a‖ ≤ R) (gb : ‖b‖ ≤ R)
    {g : ℝ} (lo : 0 ≤ g) (hi : g ≤ 1) :
    ‖(1-g) • a + g • b‖ ≤ R := by
  refine (norm_add_le _ _).trans ?_
  rw [norm_smul, norm_smul, Real.norm_eq_abs, Real.norm_eq_abs, abs_of_nonneg lo,
      abs_of_nonneg (sub_nonneg.mpr hi)]
  have t := add_le_add (mul_le_mul_of_nonneg_left ga (sub_nonneg.mpr hi))
    (mul_le_mul_of_nonneg_left gb lo)
  linarith

/-- The mean square q after scaling the vector by the reciprocal RMS with a positive stabilizer. -/
theorem rms_scaled_sq (q eps : ℝ) (hq : 0 ≤ q) (he : 0 < eps) :
    q / Real.sqrt (q + eps) ^ 2 < 1 := by
  have h : 0 < q + eps := add_pos_of_nonneg_of_pos hq he
  rw [Real.sq_sqrt h.le, div_lt_one h]
  linarith

/-- An admissible update may flip the class predicted by the sign of a logit. -/
theorem sign_can_flip :
    ∃ s : ℝ × ℝ, ∃ u : Write ℝ, Bounded 1 s ∧ Admissible 1 u ∧
      u.keep < 1 ∧ read s > 0 ∧ read (write s u) < 0 := by
  refine ⟨(1,1),⟨-1,1,1/2⟩,?_⟩
  norm_num [Bounded, Admissible, read, write, Real.norm_eq_abs, smul_eq_mul]

end RecurStability
