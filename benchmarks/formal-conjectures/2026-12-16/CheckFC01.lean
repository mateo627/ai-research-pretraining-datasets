import Fc117
import Fc635
import FcQuantum18
import FcNonInner
import FormalConjecturesForMathlib.GroupTheory.PrimeDivisors
import FcCases635
import Lean

namespace Erdos117
theorem referenceFC0 {G : Type*} [Group G] {C : Finset (Subgroup G)}
    (hC : IsAbelianCover G C) : 1 ≤ C.card :=
  _root_.Erdos117.one_le_card_of_isAbelianCover hC
end Erdos117

namespace Erdos117
theorem referenceFC1 {G : Type*} [Group G]
    (hcomm : ∀ x y : G, Commute x y) : HasAbelianCoverOfCardLe G 1 :=
  _root_.Erdos117.hasAbelianCover_one_of_commute hcomm
end Erdos117

namespace Erdos117
theorem referenceFC2 {G : Type*} [Group G]
    (h1 : HasNoPairwiseNoncommutingGt G 1) : ∀ x y : G, Commute x y :=
  _root_.Erdos117.commute_all_of_no_noncommuting_gt_one h1
end Erdos117

namespace Erdos117
theorem referenceFC3 {G : Type*} [Group G]
    (h2 : HasNoPairwiseNoncommutingGt G 2) : ∀ x y : G, Commute x y :=
  _root_.Erdos117.commute_all_of_no_noncommuting_gt_two h2
end Erdos117

namespace Erdos117
theorem referenceFC4 {G : Type*} [Group G]
    {S : Finset G} {C : Finset (Subgroup G)}
    (hS : IsPairwiseNoncommuting S) (hC : IsAbelianCover G C) :
    S.card ≤ C.card :=
  _root_.Erdos117.card_noncommuting_le_abelianCover hS hC
end Erdos117

namespace Erdos117
theorem referenceFC5 : erdos117H 1 = 1 :=
  _root_.Erdos117.erdos117H_one
end Erdos117

namespace Erdos117
theorem referenceFC6 : erdos117H 2 = 1 :=
  _root_.Erdos117.erdos117H_two
end Erdos117

namespace Erdos635
open Finset
theorem referenceFC7 {t N : ℕ} {A : Finset ℕ}
    (hA : A ⊆ Finset.Icc 1 N) (h : IsAdmissible t A) : A.card ≤ maxCard t N :=
  _root_.Erdos635.card_le_maxCard hA h
end Erdos635

namespace Erdos635
open Finset
theorem referenceFC8 (t N : ℕ) : maxCard t N ≤ N :=
  _root_.Erdos635.maxCard_le t N
end Erdos635

namespace Erdos635
open Finset
theorem referenceFC9 : ∀ t : ℕ, 1 ≤ t → ∀ ε : ℝ, 0 < ε → ∃ N₀ : ℕ, ∀ N ≥ N₀,
      ∀ A : Finset ℕ, A ⊆ Finset.Icc 1 N → IsAdmissible t A →
        (A.card : ℝ) ≤ (1 / 2 + ε) * N :=
  _root_.Erdos635.erdos_635.parts.ii
end Erdos635

namespace Erdos635
open Finset
theorem referenceFC10 (N : ℕ) : maxCard 1 N = (N + 1) / 2 :=
  _root_.Erdos635.erdos_635.variants.t_eq_one N
end Erdos635

namespace Erdos635
open Finset
theorem referenceFC11 :
    ∃ c : ℝ, 0 < c ∧ ∃ N₀ : ℕ, ∀ N ≥ N₀, ∃ A : Finset ℕ,
      A ⊆ Finset.Icc 1 N ∧ IsAdmissible 2 A ∧
        (N : ℝ) / 2 + c * Real.log N ≤ A.card :=
  _root_.Erdos635.erdos_635.variants.logarithmic_lower_bound
end Erdos635

namespace OpenQuantumProblem18
open scoped Matrix ComplexOrder
variable {n m : Type*}
theorem referenceFC12 (X : Matrix (n × m) (n × m) ℂ) :
    partialTranspose (partialTranspose X) = X :=
  _root_.OpenQuantumProblem18.partialTranspose_partialTranspose X
end OpenQuantumProblem18

namespace OpenQuantumProblem18
open scoped Matrix ComplexOrder
variable {n m : Type*}
theorem referenceFC13 {X : Matrix (n × m) (n × m) ℂ} (hX : X.IsHermitian) :
    (partialTranspose X).IsHermitian :=
  _root_.OpenQuantumProblem18.IsHermitian.partialTranspose hX
end OpenQuantumProblem18

namespace NonInnerAutomorphism
theorem referenceFC14 (G : Type*) [CommGroup G] :
    HasNonInnerAut G ↔ ∃ φ : MulAut G, φ ≠ 1 :=
  _root_.NonInnerAutomorphism.hasNonInnerAut_commGroup_iff G
end NonInnerAutomorphism

namespace NonInnerAutomorphism
theorem referenceFC15 {G : Type*} [Group G] {p : ℕ} (hp : p.Prime)
    {φ : MulAut G} (hφ : φ ∉ (MulAut.conj (G := G)).range) :
    orderOf φ = p ↔ φ ^ p = 1 :=
  _root_.NonInnerAutomorphism.nonInner_orderOf_eq_prime_iff hp hφ
end NonInnerAutomorphism

namespace NonInnerAutomorphism
theorem referenceFC16 :
    HasNonInnerAut (Multiplicative (ZMod 2) × Multiplicative (ZMod 2)) :=
  _root_.NonInnerAutomorphism.hasNonInnerAut_klein_four
end NonInnerAutomorphism

namespace Group
variable (G : Type*) [Group G]
open scoped Nat
theorem referenceFC17 [Subsingleton G] : numPrimeDivisors G = 0 :=
  _root_.Group.numPrimeDivisors_of_subsingleton G
end Group

namespace Group
variable (G : Type*) [Group G]
open scoped Nat
theorem referenceFC18 [Subsingleton G] : largestPrimeDivisor G = 1 :=
  _root_.Group.largestPrimeDivisor_of_subsingleton G
end Group

#print axioms Erdos117.one_le_card_of_isAbelianCover
#print axioms Erdos117.hasAbelianCover_one_of_commute
#print axioms Erdos117.commute_all_of_no_noncommuting_gt_one
#print axioms Erdos117.commute_all_of_no_noncommuting_gt_two
#print axioms Erdos117.card_noncommuting_le_abelianCover
#print axioms Erdos117.erdos117H_one
#print axioms Erdos117.erdos117H_two
#print axioms Erdos635.card_le_maxCard
#print axioms Erdos635.maxCard_le
#print axioms Erdos635.erdos_635.parts.ii
#print axioms Erdos635.erdos_635.variants.t_eq_one
#print axioms Erdos635.erdos_635.variants.logarithmic_lower_bound
#print axioms OpenQuantumProblem18.partialTranspose_partialTranspose
#print axioms OpenQuantumProblem18.IsHermitian.partialTranspose
#print axioms NonInnerAutomorphism.hasNonInnerAut_commGroup_iff
#print axioms NonInnerAutomorphism.nonInner_orderOf_eq_prime_iff
#print axioms NonInnerAutomorphism.hasNonInnerAut_klein_four
#print axioms Group.numPrimeDivisors_of_subsingleton
#print axioms Group.largestPrimeDivisor_of_subsingleton

private def recurNames : List (String × String) := [("Erdos117.one_le_card_of_isAbelianCover", "Erdos117.referenceFC0"),
("Erdos117.hasAbelianCover_one_of_commute", "Erdos117.referenceFC1"),
("Erdos117.commute_all_of_no_noncommuting_gt_one", "Erdos117.referenceFC2"),
("Erdos117.commute_all_of_no_noncommuting_gt_two", "Erdos117.referenceFC3"),
("Erdos117.card_noncommuting_le_abelianCover", "Erdos117.referenceFC4"),
("Erdos117.erdos117H_one", "Erdos117.referenceFC5"),
("Erdos117.erdos117H_two", "Erdos117.referenceFC6"),
("Erdos635.card_le_maxCard", "Erdos635.referenceFC7"),
("Erdos635.maxCard_le", "Erdos635.referenceFC8"),
("Erdos635.erdos_635.parts.ii", "Erdos635.referenceFC9"),
("Erdos635.erdos_635.variants.t_eq_one", "Erdos635.referenceFC10"),
("Erdos635.erdos_635.variants.logarithmic_lower_bound", "Erdos635.referenceFC11"),
("OpenQuantumProblem18.partialTranspose_partialTranspose", "OpenQuantumProblem18.referenceFC12"),
("OpenQuantumProblem18.IsHermitian.partialTranspose", "OpenQuantumProblem18.referenceFC13"),
("NonInnerAutomorphism.hasNonInnerAut_commGroup_iff", "NonInnerAutomorphism.referenceFC14"),
("NonInnerAutomorphism.nonInner_orderOf_eq_prime_iff", "NonInnerAutomorphism.referenceFC15"),
("NonInnerAutomorphism.hasNonInnerAut_klein_four", "NonInnerAutomorphism.referenceFC16"),
("Group.numPrimeDivisors_of_subsingleton", "Group.referenceFC17"),
("Group.largestPrimeDivisor_of_subsingleton", "Group.referenceFC18")]

open Lean
set_option maxHeartbeats 0 in
run_cmd do
  let env ← getEnv
  let stdout ← IO.getStdout
  let mut total := 0
  for row in recurNames do
    let target := row.1.toName
    let changed := row.2.toName
    let some orig := env.find? target | throwError "no such target {target}"
    let some localProof := env.find? changed | throwError "no such check {changed}"
    unless orig.isTheorem && localProof.isTheorem do throwError "not a theorem {target}"
    unless orig.levelParams.length == localProof.levelParams.length do throwError "bad universes {target}"
    let typ := localProof.instantiateTypeLevelParams (orig.levelParams.map mkLevelParam)
    let check := Kernel.isDefEq env {} orig.type typ
    match check with
    | .ok true => pure ()
    | _ => throwError "different statement {target}"
    let origAxes ← collectAxioms target
    let newAxes ← collectAxioms changed
    let entry := Json.mkObj [("name",toJson row.1),("test",toJson row.2),
      ("axioms",toJson (origAxes.map Name.toString)),("test_axioms", toJson (newAxes.map Name.toString)),
      ("universes",toJson orig.levelParams.length),("kernel_defeq",toJson true)]
    stdout.putStrLn ("CERT " ++ entry.compress)
    total := total+1
  stdout.putStrLn s!"CHECKED {total}"
