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

RECUR adaptation for Lean 4.36, from FormalConjecturesForMathlib/GroupTheory/PrimeDivisors.lean.
This module retains the completed declarations and omits any unfinished examples.
-/

module

public import Mathlib.Algebra.Group.Defs
public import Mathlib.Data.Nat.PrimeFin
public import Mathlib.SetTheory.Cardinal.Finite
public import FormalConjecturesForMathlib.Data.Nat.MaxPrimeFac

@[expose] public section

namespace Group

variable (G : Type*) [Group G]

open scoped Nat

noncomputable def numPrimeDivisors : ℕ := (Nat.card G).primeFactors.card

noncomputable def largestPrimeDivisor : ℕ := (Nat.card G).maxPrimeFac

@[simp]
theorem numPrimeDivisors_of_subsingleton [Subsingleton G] : numPrimeDivisors G = 0 := by
  simp [numPrimeDivisors]

@[simp]
theorem largestPrimeDivisor_of_subsingleton [Subsingleton G] : largestPrimeDivisor G = 1 := by
  simp [largestPrimeDivisor]

end Group
