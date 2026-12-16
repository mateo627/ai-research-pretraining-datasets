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

RECUR adaptation for Lean 4.36, from FormalConjectures/ErdosProblems/635.lean.
This module retains the completed declarations and omits any unfinished examples.
-/

module

public import Mathlib

@[expose] public section

namespace Erdos635

open Finset

def IsAdmissible (t : ℕ) (A : Finset ℕ) : Prop :=
  ∀ a ∈ A, ∀ b ∈ A, t ≤ b - a → ¬ (b - a) ∣ b

open scoped Classical in

noncomputable def maxCard (t N : ℕ) : ℕ :=
  ((Finset.Icc 1 N).powerset.filter (IsAdmissible t)).sup Finset.card

theorem card_le_maxCard {t N : ℕ} {A : Finset ℕ}
    (hA : A ⊆ Finset.Icc 1 N) (h : IsAdmissible t A) : A.card ≤ maxCard t N := by
  classical
  exact Finset.le_sup (f := Finset.card) (Finset.mem_filter.mpr
    ⟨Finset.mem_powerset.mpr hA, h⟩)

theorem maxCard_le (t N : ℕ) : maxCard t N ≤ N := by
  classical
  apply Finset.sup_le
  intro A hA
  have h := Finset.card_le_card (Finset.mem_powerset.mp (Finset.mem_filter.mp hA).1)
  simpa using h

end Erdos635
