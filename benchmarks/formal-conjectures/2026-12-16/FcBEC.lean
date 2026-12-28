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

Adapted by RECUR. This Lean 4.36 module omits unfinished theorems and catalog annotations.
-/

module

public import Mathlib

@[expose] public section

open SimpleGraph

namespace BollobasEldridgeCatlinConjecture

variable {V : Type*}

def Packs (G₁ G₂ : SimpleGraph V) : Prop :=
  ∃ σ : Equiv.Perm V, ∀ u v, G₁.Adj u v → ¬ G₂.Adj (σ u) (σ v)

lemma Packs.symm {G₁ G₂ : SimpleGraph V} (h : Packs G₁ G₂) : Packs G₂ G₁ := by
  obtain ⟨σ, hσ⟩ := h
  refine ⟨σ.symm, fun u v huv h₁ => hσ (σ.symm u) (σ.symm v) h₁ ?_⟩
  simpa using huv

lemma packs_bot (G : SimpleGraph V) : Packs G ⊥ :=
  ⟨1, fun _ _ _ h => h⟩

theorem bollobas_eldridge_catlin_conjecture.variants.edgeless
    {V : Type} [Fintype V] [DecidableEq V] (G₁ G₂ : SimpleGraph V)
    [DecidableRel G₁.Adj] [DecidableRel G₂.Adj] (h : G₂.maxDegree = 0) : Packs G₁ G₂ := by
  refine ⟨1, fun u v _ huv => ?_⟩
  have : G₂.degree (u) ≠ 0 := by
    rw [← card_neighborFinset_eq_degree]
    exact Finset.card_ne_zero.mpr ⟨v, by simpa using huv⟩
  exact this (Nat.le_zero.mp (h ▸ G₂.degree_le_maxDegree u))

end BollobasEldridgeCatlinConjecture
