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

RECUR adaptation for Lean 4.36, from FormalConjectures/ErdosProblems/117.lean.
This module retains the completed declarations and omits any unfinished examples.
-/

module

public import Mathlib

@[expose] public section

namespace Erdos117

def HasNoPairwiseNoncommutingGt (G : Type*) [Group G] (n : ℕ) : Prop :=
  ∀ s : Finset G, n < s.card → ∃ x ∈ s, ∃ y ∈ s, x ≠ y ∧ Commute x y

def IsPairwiseNoncommuting {G : Type*} [Group G] (S : Finset G) : Prop :=
  ∀ x ∈ S, ∀ y ∈ S, x ≠ y → ¬ Commute x y

def IsAbelianSubgroup {G : Type*} [Group G] (H : Subgroup G) : Prop :=
  ∀ x ∈ H, ∀ y ∈ H, Commute x y

def IsAbelianCover (G : Type*) [Group G] (C : Finset (Subgroup G)) : Prop :=
  (∀ H ∈ C, IsAbelianSubgroup H) ∧ ∀ g : G, ∃ H ∈ C, g ∈ H

def HasAbelianCoverOfCardLe (G : Type*) [Group G] (m : ℕ) : Prop :=
  ∃ C : Finset (Subgroup G), IsAbelianCover G C ∧ C.card ≤ m

noncomputable def erdos117H (n : ℕ) : ℕ :=
  sInf {m : ℕ | ∀ (G : Type) [Group G], HasNoPairwiseNoncommutingGt G n →
    HasAbelianCoverOfCardLe G m}

theorem one_le_card_of_isAbelianCover {G : Type*} [Group G] {C : Finset (Subgroup G)}
    (hC : IsAbelianCover G C) : 1 ≤ C.card := by
  rcases hC.2 (1 : G) with ⟨H, hHC, _⟩
  exact Finset.one_le_card.mpr ⟨H, hHC⟩

theorem hasAbelianCover_one_of_commute {G : Type*} [Group G]
    (hcomm : ∀ x y : G, Commute x y) : HasAbelianCoverOfCardLe G 1 := by
  refine ⟨{⊤}, ⟨?_, ?_⟩, by simp⟩
  · intro H _ x _ y _
    exact hcomm x y
  · intro g
    exact ⟨⊤, by simp, trivial⟩

theorem commute_all_of_no_noncommuting_gt_one {G : Type*} [Group G]
    (h1 : HasNoPairwiseNoncommutingGt G 1) : ∀ x y : G, Commute x y := by
  classical
  intro x y
  by_cases hxy : x = y
  · subst hxy; exact Commute.refl x
  · have hcard : 1 < ({x, y} : Finset G).card := by rw [Finset.card_pair hxy]; omega
    rcases h1 {x, y} hcard with ⟨a, ha, b, hb, hab, hcab⟩
    simp only [Finset.mem_insert, Finset.mem_singleton] at ha hb
    rcases ha with rfl | rfl <;> rcases hb with rfl | rfl
    · exact (hab rfl).elim
    · exact hcab
    · exact hcab.symm
    · exact (hab rfl).elim

theorem commute_all_of_no_noncommuting_gt_two {G : Type*} [Group G]
    (h2 : HasNoPairwiseNoncommutingGt G 2) : ∀ x y : G, Commute x y := by
  classical
  intro x y
  by_contra hxy
  have hleft : ¬ Commute x (x * y) := by
    intro h
    apply hxy
    have h1 : x * (x * y) = x * (y * x) := by
      calc
        x * (x * y) = (x * y) * x := h
        _ = x * (y * x) := by rw [mul_assoc]
    exact mul_left_cancel h1
  have hright : ¬ Commute y (x * y) := by
    intro h
    apply hxy
    have h1 : (y * x) * y = (x * y) * y := by
      calc
        (y * x) * y = y * (x * y) := by rw [mul_assoc]
        _ = (x * y) * y := h
    exact (mul_right_cancel h1).symm
  have hxne : x ≠ y := fun h => hxy (h ▸ Commute.refl x)
  have hxmul : x ≠ x * y := fun h =>
    hxy ((mul_left_cancel (by simpa using h.symm : x * y = x * 1)) ▸ Commute.one_right x)
  have hymul : y ≠ x * y := fun h =>
    hxy ((mul_right_cancel (by simpa using h.symm : x * y = 1 * y)) ▸ Commute.one_left y)
  let s : Finset G := {x, y, x * y}
  have hcard : 2 < s.card := by
    have h1 : x ∉ ({y, x * y} : Finset G) := by simp [hxne, hxmul]
    have h2' : y ∉ ({x * y} : Finset G) := by simp [hymul]
    have hs : s.card = 3 := by simp [s, Finset.card_insert_of_notMem, h1, h2']
    omega
  rcases h2 s hcard with ⟨a, ha, b, hb, hab, hcab⟩
  simp only [s, Finset.mem_insert, Finset.mem_singleton] at ha hb
  rcases ha with rfl | rfl | rfl <;> rcases hb with rfl | rfl | rfl
  · exact hab rfl
  · exact hxy hcab
  · exact hleft hcab
  · exact hxy hcab.symm
  · exact hab rfl
  · exact hright hcab
  · exact hleft hcab.symm
  · exact hright hcab.symm
  · exact hab rfl

theorem card_noncommuting_le_abelianCover {G : Type*} [Group G]
    {S : Finset G} {C : Finset (Subgroup G)}
    (hS : IsPairwiseNoncommuting S) (hC : IsAbelianCover G C) :
    S.card ≤ C.card := by
  classical
  choose f hfC hfmem using hC.2
  refine Finset.card_le_card_of_injOn f (fun x _ => hfC x) ?_
  intro x hx y hy hfeq
  by_contra hxy
  exact hS x hx y hy hxy (hC.1 (f x) (hfC x) x (hfmem x) y (hfeq ▸ hfmem y))

theorem erdos117H_one : erdos117H 1 = 1 := by
  have hmem : (1 : ℕ) ∈ {m : ℕ | ∀ (G : Type) [Group G], HasNoPairwiseNoncommutingGt G 1 →
      HasAbelianCoverOfCardLe G m} := fun G _ h1 =>
    hasAbelianCover_one_of_commute (commute_all_of_no_noncommuting_gt_one h1)
  refine le_antisymm (Nat.sInf_le hmem) (le_csInf ⟨1, hmem⟩ ?_)
  intro m hm
  have htriv : HasNoPairwiseNoncommutingGt Unit 1 := by
    intro s hs
    have hle : s.card ≤ 1 := by
      calc
        s.card ≤ Fintype.card Unit := Finset.card_le_univ s
        _ = 1 := Fintype.card_unit
    omega
  rcases hm Unit htriv with ⟨C, hC, hCcard⟩
  exact le_trans (one_le_card_of_isAbelianCover hC) hCcard

theorem erdos117H_two : erdos117H 2 = 1 := by
  have hmem : (1 : ℕ) ∈ {m : ℕ | ∀ (G : Type) [Group G], HasNoPairwiseNoncommutingGt G 2 →
      HasAbelianCoverOfCardLe G m} := fun G _ h2 =>
    hasAbelianCover_one_of_commute (commute_all_of_no_noncommuting_gt_two h2)
  refine le_antisymm (Nat.sInf_le hmem) (le_csInf ⟨1, hmem⟩ ?_)
  intro m hm
  have htriv : HasNoPairwiseNoncommutingGt Unit 2 := by
    intro s hs
    have hle : s.card ≤ 1 := by
      calc
        s.card ≤ Fintype.card Unit := Finset.card_le_univ s
        _ = 1 := Fintype.card_unit
    omega
  rcases hm Unit htriv with ⟨C, hC, hCcard⟩
  exact le_trans (one_le_card_of_isAbelianCover hC) hCcard

end Erdos117
