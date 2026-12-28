/-
Drew Garman, BeaconLight Research · MIT
https://github.com/BeaconLight-Research/palomar-erdos-1085/blob/8482a3e2da5a0a25f77283475a01d1fdf9fc0bf5/Erdos1085/Defs.lean
Modified by RECUR for Lean 4.36. Use the copy of Euclidean notation from Formal Conjectures.
-/
module
public import FormalConjecturesForMathlib.Geometry.Euclidean

public import Mathlib.Analysis.InnerProductSpace.PiL2
public import Mathlib.Analysis.SpecialFunctions.Log.Basic
public import Mathlib.Analysis.SpecialFunctions.Pow.Real
public import Mathlib.Data.Finset.Sym
public import Mathlib.Order.Filter.AtTopBot.Defs
public import Mathlib.Topology.MetricSpace.Defs
import Mathlib.Data.Finset.Card
import Mathlib.Order.ConditionallyCompleteLattice.Basic

/-!
# Shared Definitions for Erdős Problem 1085

Exact inlined definitions of `Erdos1085.unitDistNum` and `Erdos1085.f` matching
`Challenge.lean` and `FormalConjectures/ErdosProblems/1085.lean`, plus common
helper lemmas used by both `Erdos1085.LowerD2` and `Erdos1085.LowerD4Lenz`.
-/

@[expose] public section

open scoped Finset

namespace Erdos1085

-- The identical notation is imported from Formal Conjectures.


/-- The number of unordered pairs of points of a finite set `s` in a metric space
that are distance `1` apart. -/
noncomputable def unitDistNum {X : Type*} [MetricSpace X] (s : Finset X) : ℕ :=
  #{p ∈ s.sym2 | dist p.out.1 p.out.2 = 1}

/-- The maximal number of pairs of points which are distance `1` apart that a set of `n` points
in `ℝ^d` makes. -/
noncomputable def f (d n : ℕ) : ℕ :=
  ⨆ (s : Finset (EuclideanSpace ℝ (Fin d))) (_ : s.card = n), unitDistNum s

end Erdos1085

section Helpers

open scoped EuclideanGeometry Finset

namespace Erdos1085

public lemma unitDistNum_le_card_sym2 {X : Type*} [MetricSpace X] (s : Finset X) :
    unitDistNum s ≤ (s.card + 1).choose 2 := by
  unfold unitDistNum
  calc
    #{p ∈ s.sym2 | dist p.out.1 p.out.2 = 1} ≤ s.sym2.card := Finset.card_filter_le _ _
    _ = (s.card + 1).choose 2 := Finset.card_sym2 s

public lemma unitDistNum_le_f {d n : ℕ} (s : Finset (ℝ^ d)) (hs : s.card = n) :
    unitDistNum s ≤ f d n := by
  unfold f
  have hbdd : BddAbove (Set.range fun t : Finset (ℝ^ d) => ⨆ (_ : t.card = n), unitDistNum t) := by
    refine ⟨(n + 1).choose 2, ?_⟩
    rintro _ ⟨t, rfl⟩
    dsimp only
    by_cases ht : t.card = n
    · rw [ciSup_pos ht]
      simpa [ht] using unitDistNum_le_card_sym2 t
    · rw [ciSup_neg ht, csSup_empty]
      exact Nat.zero_le _
  have hle : (⨆ (_ : s.card = n), unitDistNum s) ≤
      ⨆ (t : Finset (ℝ^ d)) (_ : t.card = n), unitDistNum t :=
    le_ciSup hbdd s
  rwa [ciSup_pos hs] at hle

public lemma sym2_out_dist {X : Type*} [MetricSpace X] (x y : X) :
    dist (s(x, y)).out.1 (s(x, y)).out.2 = dist x y := by
  have h : s((s(x, y)).out.1, (s(x, y)).out.2) = s(x, y) := Quot.out_eq s(x, y)
  rw [Sym2.eq_iff] at h
  rcases h with ⟨h1, h2⟩ | ⟨h1, h2⟩
  · rw [h1, h2]
  · rw [h1, h2, dist_comm]

end Erdos1085

end Helpers
