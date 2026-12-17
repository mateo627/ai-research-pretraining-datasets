/-
Copyright 2026 The Formal Conjectures Authors.

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    https://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.

RECUR adaptation for Lean 4.36, from FormalConjectures/Wikipedia/NonInnerAutomorphism.lean.
This module retains the completed declarations and omits any unfinished examples.
-/

module

public import Mathlib

@[expose] public section

namespace NonInnerAutomorphism

def HasNonInnerAut (G : Type*) [Group G] : Prop :=
  ∃ φ : MulAut G, φ ∉ (MulAut.conj (G := G)).range

theorem hasNonInnerAut_commGroup_iff (G : Type*) [CommGroup G] :
    HasNonInnerAut G ↔ ∃ φ : MulAut G, φ ≠ 1 := by
  unfold HasNonInnerAut
  constructor
  · rintro ⟨φ, hφ⟩
    refine ⟨φ, fun h1 => hφ ⟨1, ?_⟩⟩
    rw [h1, map_one]
  · rintro ⟨φ, hφ⟩
    refine ⟨φ, ?_⟩
    rintro ⟨g, rfl⟩
    apply hφ
    ext x
    simp [MulAut.conj_apply]

theorem nonInner_orderOf_eq_prime_iff {G : Type*} [Group G] {p : ℕ} (hp : p.Prime)
    {φ : MulAut G} (hφ : φ ∉ (MulAut.conj (G := G)).range) :
    orderOf φ = p ↔ φ ^ p = 1 := by
  refine ⟨fun h => h ▸ pow_orderOf_eq_one φ, fun hpow => ?_⟩
  rcases hp.eq_one_or_self_of_dvd _ (orderOf_dvd_of_pow_eq_one hpow) with h1 | hp'
  · exact False.elim (hφ ⟨1, by rw [orderOf_eq_one_iff.mp h1, map_one]⟩)
  · exact hp'

theorem hasNonInnerAut_klein_four :
    HasNonInnerAut (Multiplicative (ZMod 2) × Multiplicative (ZMod 2)) := by
  rw [hasNonInnerAut_commGroup_iff]
  refine ⟨MulEquiv.prodComm, ?_⟩
  intro h
  have h1 := MulEquiv.ext_iff.mp h (Multiplicative.ofAdd 1, 1)
  revert h1
  decide

end NonInnerAutomorphism
