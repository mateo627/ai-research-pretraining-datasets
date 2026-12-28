import Mathlib
import Lean
import FormalConjecturesForMathlib.Geometry.Euclidean
import FormalConjecturesForMathlib.Geometry.Metric
import Erdos1085.LowerD2
import Erdos1085.LowerD4Lenz
import PalGaschutz

open Filter Real
open scoped EuclideanGeometry Topology

namespace RecurDeepMindErdos1085
variable {d : ℕ}

/-- The maximal number of pairs of points which are distance 1 apart that a set of `n` points in
`ℝ^d` make. -/
noncomputable def f (d n : ℕ) : ℕ := ⨆ (s : Finset (ℝ^ d)) (_ : s.card = n), unitDistNum s

theorem erdos_1085.variants.lower_d2 :
    ∃ c > (0 : ℝ), ∀ᶠ n : ℕ in atTop, (n : ℝ) ^ (1 + c / log (log n)) < f 2 n :=
  _root_.Erdos1085.erdos_1085.variants.lower_d2

theorem erdos_1085.variants.lower_d4_lenz (hd : 4 ≤ d) :
    ∃ C : ℝ, ∀ n : ℕ, ↑(d / 2 - 1) / (2 * ↑(d / 2)) * n ^ 2 - C ≤ f d n :=
  _root_.Erdos1085.erdos_1085.variants.lower_d4_lenz hd

end RecurDeepMindErdos1085

namespace RecurDeepMindNonInnerAutomorphism
def HasNonInnerAut (G : Type*) [Group G] : Prop :=
  ∃ φ : MulAut G, φ ∉ (MulAut.conj (G := G)).range

theorem gaschutz_non_inner_p_power_automorphism
    (p : ℕ) (hp : p.Prime) (G : Type*) [Group G] [Finite G]
    (hG : IsPGroup p G) (hnonab : ¬ ∀ a b : G, a * b = b * a) :
    ∃ φ : MulAut G, φ ∉ (MulAut.conj (G := G)).range ∧ ∃ k : ℕ, orderOf φ = p ^ k :=
  _root_.PalGaschutz.gaschutz_non_inner_p_power_automorphism p hp G hG hnonab

theorem gaschutz_hasNonInnerAut_of_card_gt_prime
    (p : ℕ) (hp : p.Prime) (G : Type*) [Group G] [Finite G]
    (hG : IsPGroup p G) (hcard : p < Nat.card G) :
    HasNonInnerAut G :=
  _root_.PalGaschutz.gaschutz_hasNonInnerAut_of_card_gt_prime p hp G hG hcard

end RecurDeepMindNonInnerAutomorphism

#print axioms Erdos1085.erdos_1085.variants.lower_d2
#print axioms Erdos1085.erdos_1085.variants.lower_d4_lenz
#print axioms PalGaschutz.gaschutz_non_inner_p_power_automorphism
#print axioms PalGaschutz.gaschutz_hasNonInnerAut_of_card_gt_prime

private def recurNames : List (String × String) := [("Erdos1085.erdos_1085.variants.lower_d2", "RecurDeepMindErdos1085.erdos_1085.variants.lower_d2"),
("Erdos1085.erdos_1085.variants.lower_d4_lenz", "RecurDeepMindErdos1085.erdos_1085.variants.lower_d4_lenz"),
("PalGaschutz.gaschutz_non_inner_p_power_automorphism", "RecurDeepMindNonInnerAutomorphism.gaschutz_non_inner_p_power_automorphism"),
("PalGaschutz.gaschutz_hasNonInnerAut_of_card_gt_prime", "RecurDeepMindNonInnerAutomorphism.gaschutz_hasNonInnerAut_of_card_gt_prime")]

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
