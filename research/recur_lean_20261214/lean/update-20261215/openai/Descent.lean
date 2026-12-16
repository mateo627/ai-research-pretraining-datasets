/-
An independent conditional check using only Lean's standard Init imports.
The common-divisor premise is an explicit argument. This file proves no
unconditional form of Beal's conjecture or Fermat's Last Theorem.
-/
namespace DescentCheck

/-- A common divisor greater than one suffices. A common prime would give one. -/
def CommonDivisor : Prop :=
  ∀ a b c i j k : Nat,
    0 < a → 0 < b → 0 < c → 2 < i → 2 < j → 2 < k →
    a^i + b^j = c^k → ∃ d : Nat, 1 < d ∧ d ∣ a ∧ d ∣ b ∧ d ∣ c

/-- No positive integer triple satisfies the equation for equal exponents. -/
def Fermat : Prop :=
  ∀ n : Nat, 2 < n → ∀ a b c : Nat, 0 < a → 0 < b → 0 < c →
    a^n + b^n ≠ c^n

private theorem positive_factor {d u : Nat} (h : 0 < d * u) : 0 < u := by
  apply Nat.pos_of_ne_zero
  intro e
  rw [e, Nat.mul_zero] at h
  exact Nat.lt_irrefl 0 h

/-- Divide out one common factor, then descend on the first base. -/
theorem equal_exponents (common : CommonDivisor) : Fermat := by
  intro n hn a
  induction a using Nat.strongRecOn with
  | ind a ih =>
    intro b c ha hb hc eq
    obtain ⟨d, hd, ⟨x,hx⟩, ⟨y,hy⟩, ⟨z,hz⟩⟩ := common a b c n n n ha hb hc hn hn hn eq
    rw [hx] at ha
    rw [hy] at hb
    rw [hz] at hc
    have x_pos := positive_factor ha
    have y_pos := positive_factor hb
    have z_pos := positive_factor hc
    have smaller : x < a := by
      rw [hx]
      have step := Nat.mul_lt_mul_of_pos_right hd x_pos
      rw [Nat.one_mul] at step
      exact step
    rw [hx, hy, hz, Nat.mul_pow, Nat.mul_pow, Nat.mul_pow, ← Nat.mul_add] at eq
    have reduced : x^n + y^n = z^n :=
      Nat.eq_of_mul_eq_mul_left (Nat.pow_pos (Nat.zero_lt_of_lt hd)) eq
    exact ih x smaller y z x_pos y_pos z_pos reduced

#print axioms equal_exponents

end DescentCheck
