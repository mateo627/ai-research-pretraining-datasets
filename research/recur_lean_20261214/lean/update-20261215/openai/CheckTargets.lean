import OAI.NumberTheory.Beal.FermatLastTheorem

/- Compare the public theorems with explicit arithmetic. No proof stubs are imported. -/
namespace CheckTargets

theorem commonPrime :
    ∀ a b c i j k : ℕ, 0 < a → 0 < b → 0 < c →
    3 ≤ i → 3 ≤ j → 3 ≤ k → a ^ i + b ^ j = c ^ k →
    ∃ p : ℕ, Nat.Prime p ∧ p ∣ a ∧ p ∣ b ∧ p ∣ c :=
  OAI.NumberTheory.Beal.conjecture

theorem gcd :
    ∀ {a b c i j k : ℕ}, a ≠ 0 → b ≠ 0 → c ≠ 0 →
    2 < i → 2 < j → 2 < k → a ^ i + b ^ j = c ^ k →
    1 < Finset.gcd {a, b, c} id :=
  @BealConjecture.beal_conjecture

theorem fermat :
    ∀ n : ℕ, n ≥ 3 → ∀ a b c : ℕ, a ≠ 0 → b ≠ 0 → c ≠ 0 →
    a ^ n + b ^ n ≠ c ^ n :=
  OAI.NumberTheory.Beal.fermatLastTheorem

#print axioms OAI.NumberTheory.Beal.conjecture
#print axioms BealConjecture.beal_conjecture
#print axioms OAI.NumberTheory.Beal.fermatLastTheorem
#print axioms CheckTargets.commonPrime
#print axioms CheckTargets.gcd
#print axioms CheckTargets.fermat

end CheckTargets
