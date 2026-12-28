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

namespace ConjugacyClassSizes

open ConjClasses

noncomputable def conjClassCard {G : Type*} [Monoid G] (c : ConjClasses G) : ℕ :=
  Nat.card c.carrier

def HasDistinctConjClassSizes (G : Type*) [Group G] [Fintype G] : Prop :=
  Function.Injective (conjClassCard (G := G))

theorem hasDistinctConjClassSizes_iff {G : Type*} [Group G] [Fintype G] :
    HasDistinctConjClassSizes G ↔
      ∀ (a b : ConjClasses G), conjClassCard a = conjClassCard b → a = b := by
  simp only [HasDistinctConjClassSizes, Function.Injective]

theorem hasDistinctConjClassSizes_of_subsingleton {G : Type*} [Group G] [Fintype G]
    [Subsingleton G] : HasDistinctConjClassSizes (G := G) := by
  have hsub : Subsingleton (ConjClasses G) :=
    inferInstanceAs (Subsingleton (Quotient (IsConj.setoid G)))
  rw [hasDistinctConjClassSizes_iff]
  intros a b _
  exact Subsingleton.elim a b

theorem trivial_center_of_hasDistinctConjClassSizes {G : Type*} [Group G] [Fintype G]
    (h : HasDistinctConjClassSizes G) : Subgroup.center G = ⊥ := by

  have hcard : ∀ w : G, w ∈ Subgroup.center G → conjClassCard (ConjClasses.mk w) = 1 := by
    intro w hw
    have hset : ConjClasses.carrier (ConjClasses.mk w) = {w} := by
      ext a
      rw [ConjClasses.mem_carrier_iff_mk_eq, ConjClasses.mk_eq_mk_iff_isConj,
        Set.mem_singleton_iff]
      constructor
      · rintro ⟨c, hc⟩
        rw [SemiconjBy] at hc
        have : c * a = c * w := by rw [hc]; exact (Subgroup.mem_center_iff.mp hw c).symm
        exact mul_left_cancel this
      · rintro rfl
        exact IsConj.refl a
    simp [conjClassCard, hset]

  rw [Subgroup.eq_bot_iff_forall]
  intro z hz
  have hz1 : ConjClasses.mk z = ConjClasses.mk 1 := by
    apply h
    rw [hcard z hz, hcard 1 (Subgroup.one_mem _)]
  rw [ConjClasses.mk_eq_mk_iff_isConj] at hz1
  exact isConj_one_right.mp hz1.symm

theorem hasDistinctConjClassSizes_perm_fin_three :
    HasDistinctConjClassSizes (Equiv.Perm (Fin 3)) := by
  have key : (conjClassCard (G := Equiv.Perm (Fin 3))) =
      fun c => c.carrier.toFinset.card := by
    funext c
    rw [conjClassCard, Nat.card_eq_fintype_card, ← Set.toFinset_card]
  unfold HasDistinctConjClassSizes
  rw [key]
  decide

end ConjugacyClassSizes
