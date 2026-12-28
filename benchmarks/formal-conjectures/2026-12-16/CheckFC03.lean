import Mathlib
import Lean
import Fc80
import FcBEC
import FcCasas
import FcMarkel
import Pal80Solution
import PalCasasPrime
import PalCounter.Counterexample
import PalPacking

namespace Erdos80
open Filter Finset SimpleGraph
open scoped Topology
theorem checkedSource0 :
    ¬ ∀ c : ℝ, 0 < c → c < 1 / 2 →
      ∃ ε > (0 : ℝ), ∀ᶠ n : ℕ in atTop, (n : ℝ) ^ ε < f c n :=
  _root_.Erdos80Books.erdos_80_parts_i
end Erdos80

namespace Erdos80
open Filter Finset SimpleGraph
open scoped Topology
variable {α : Type*} [Fintype α] [DecidableEq α] (G : SimpleGraph α) [DecidableRel G.Adj]
omit [DecidableEq α] in
theorem checkedSource1 :
    bookNumber G = 0 ↔ ∀ e ∈ G.edgeFinset, G.trianglesContaining e = ∅ :=
  _root_.Erdos80.bookNumber_eq_zero_iff G
end Erdos80

namespace Erdos80
open Filter Finset SimpleGraph
open scoped Topology
theorem checkedSource2 {n : ℕ} : bookNumber (⊥ : SimpleGraph (Fin n)) = 0 :=
  _root_.Erdos80.bookNumber_bot
end Erdos80

namespace Erdos80
open Filter Finset SimpleGraph
open scoped Topology
theorem checkedSource3 {n : ℕ} :
    EveryEdgeInTriangle (⊥ : SimpleGraph (Fin n)) :=
  _root_.Erdos80.everyEdgeInTriangle_bot
end Erdos80

namespace BollobasEldridgeCatlinConjecture
open SimpleGraph
variable {V : Type*}
theorem checkedSource4
    {V : Type} [Fintype V] [DecidableEq V] (G₁ G₂ : SimpleGraph V)
    [DecidableRel G₁.Adj] [DecidableRel G₂.Adj]
    (h : 2 * G₁.maxDegree * G₂.maxDegree < Fintype.card V) : Packs G₁ G₂ :=
  _root_.PalPacking.bollobas_eldridge_catlin_conjecture.variants.sauer_spencer G₁ G₂ h
end BollobasEldridgeCatlinConjecture

namespace BollobasEldridgeCatlinConjecture
open SimpleGraph
variable {V : Type*}
theorem checkedSource5 {G₁ G₂ : SimpleGraph V} (h : Packs G₁ G₂) : Packs G₂ G₁ :=
  _root_.BollobasEldridgeCatlinConjecture.Packs.symm h
end BollobasEldridgeCatlinConjecture

namespace BollobasEldridgeCatlinConjecture
open SimpleGraph
variable {V : Type*}
theorem checkedSource6 (G : SimpleGraph V) : Packs G ⊥ :=
  _root_.BollobasEldridgeCatlinConjecture.packs_bot G
end BollobasEldridgeCatlinConjecture

namespace BollobasEldridgeCatlinConjecture
open SimpleGraph
variable {V : Type*}
theorem checkedSource7
    {V : Type} [Fintype V] [DecidableEq V] (G₁ G₂ : SimpleGraph V)
    [DecidableRel G₁.Adj] [DecidableRel G₂.Adj] (h : G₂.maxDegree = 0) : Packs G₁ G₂ :=
  _root_.BollobasEldridgeCatlinConjecture.bollobas_eldridge_catlin_conjecture.variants.edgeless G₁ G₂ h
end BollobasEldridgeCatlinConjecture

namespace CasasAlvero
open Polynomial
variable {K L : Type*} [Field K] [Field L] {f : K →+* L}
theorem checkedSource8 {P : K[X]}
    (hca : HasCasasAlveroPropᵣ P) : HasCasasAlveroProp P :=
  _root_.CasasAlvero.HasCasasAlveroPropᵣ.hasCasasAlveroProp hca
end CasasAlvero

namespace CasasAlvero
open Polynomial
variable {K L : Type*} [Field K] [Field L] {f : K →+* L}
theorem checkedSource9 {P : K[X]} :
    HasCasasAlveroProp (P.map f) ↔ HasCasasAlveroProp P :=
  _root_.CasasAlvero.HasCasasAlveroProp.map_iff
end CasasAlvero

namespace CasasAlvero
open Polynomial
variable {K L : Type*} [Field K] [Field L] {f : K →+* L}
theorem checkedSource10 {P : K[X]} [IsAlgClosed K] :
    HasCasasAlveroProp P ↔ HasCasasAlveroPropᵣ P :=
  _root_.CasasAlvero.hasCasasAlveroProp_iffᵣ
end CasasAlvero

namespace CasasAlvero
open Polynomial
variable {K L : Type*} [Field K] [Field L] {f : K →+* L}
universe u in
theorem checkedSource11 :
    (∀ {K : Type u} [Field K] [CharZero K] (P : K[X]),
      P.Monic → HasCasasAlveroProp P → ∃ α : K, P = (X - C α) ^ P.natDegree) ↔
    (∀ {K : Type u} [Field K] [CharZero K] (P : K[X]),
      P.Monic → HasCasasAlveroPropᵣ P → ∃ α : K, P = (X - C α) ^ P.natDegree) :=
  _root_.CasasAlvero.casas_alvero_iffᵣ
end CasasAlvero

namespace CasasAlvero
open Polynomial
variable {K L : Type*} [Field K] [Field L] {f : K →+* L}
variable [CharZero K] (P : K[X]) (hP : Monic P)
include hP
theorem checkedSource12 (p k : ℕ) (hp : p.Prime) (hd : P.natDegree = p^k)
    (hP' : HasCasasAlveroProp P) : ∃ α : K, P = (X - C α) ^ P.natDegree :=
  _root_.PalCasasPrime.casas_alvero.prime_power P hP p k hp hd hP'
end CasasAlvero

namespace CasasAlvero
open Polynomial
variable {K L : Type*} [Field K] [Field L] {f : K →+* L}
variable [CharZero K] (P : K[X]) (hP : Monic P)
include hP
theorem checkedSource13 (p k : ℕ) (hp : p.Prime) (hd : P.natDegree = 2 * p^k)
    (hP' : HasCasasAlveroProp P) : ∃ α : K, P = (X - C α) ^ P.natDegree :=
  _root_.PalCasasPrime.casas_alvero.double_prime_power P hP p k hp hd hP'
end CasasAlvero

namespace CasasAlvero
open Polynomial
variable {K L : Type*} [Field K] [Field L] {f : K →+* L}
theorem checkedSource14 {p : ℕ} (hp : p.Prime) :
    ∃ (K : Type*) (_ : Field K) (_ : CharP K p),
      let P := X ^ (p + 1) - X ^ p
      Monic P ∧ HasCasasAlveroProp P ∧
      ¬∃ α : K, P = (X - C α) ^ P.natDegree :=
  _root_.PalCounter.casas_alvero.positive_char_counterexample hp
end CasasAlvero

namespace ConjugacyClassSizes
open ConjClasses
theorem checkedSource15 {G : Type*} [Group G] [Fintype G] :
    HasDistinctConjClassSizes G ↔
      ∀ (a b : ConjClasses G), conjClassCard a = conjClassCard b → a = b :=
  _root_.ConjugacyClassSizes.hasDistinctConjClassSizes_iff
end ConjugacyClassSizes

namespace ConjugacyClassSizes
open ConjClasses
theorem checkedSource16 {G : Type*} [Group G] [Fintype G]
    [Subsingleton G] : HasDistinctConjClassSizes (G := G) :=
  _root_.ConjugacyClassSizes.hasDistinctConjClassSizes_of_subsingleton
end ConjugacyClassSizes

namespace ConjugacyClassSizes
open ConjClasses
theorem checkedSource17 {G : Type*} [Group G] [Fintype G]
    (h : HasDistinctConjClassSizes G) : Subgroup.center G = ⊥ :=
  _root_.ConjugacyClassSizes.trivial_center_of_hasDistinctConjClassSizes h
end ConjugacyClassSizes

namespace ConjugacyClassSizes
open ConjClasses
theorem checkedSource18 :
    HasDistinctConjClassSizes (Equiv.Perm (Fin 3)) :=
  _root_.ConjugacyClassSizes.hasDistinctConjClassSizes_perm_fin_three
end ConjugacyClassSizes

#print axioms Erdos80Books.erdos_80_parts_i
#print axioms Erdos80.bookNumber_eq_zero_iff
#print axioms Erdos80.bookNumber_bot
#print axioms Erdos80.everyEdgeInTriangle_bot
#print axioms PalPacking.bollobas_eldridge_catlin_conjecture.variants.sauer_spencer
#print axioms BollobasEldridgeCatlinConjecture.Packs.symm
#print axioms BollobasEldridgeCatlinConjecture.packs_bot
#print axioms BollobasEldridgeCatlinConjecture.bollobas_eldridge_catlin_conjecture.variants.edgeless
#print axioms CasasAlvero.HasCasasAlveroPropᵣ.hasCasasAlveroProp
#print axioms CasasAlvero.HasCasasAlveroProp.map_iff
#print axioms CasasAlvero.hasCasasAlveroProp_iffᵣ
#print axioms CasasAlvero.casas_alvero_iffᵣ
#print axioms PalCasasPrime.casas_alvero.prime_power
#print axioms PalCasasPrime.casas_alvero.double_prime_power
#print axioms PalCounter.casas_alvero.positive_char_counterexample
#print axioms ConjugacyClassSizes.hasDistinctConjClassSizes_iff
#print axioms ConjugacyClassSizes.hasDistinctConjClassSizes_of_subsingleton
#print axioms ConjugacyClassSizes.trivial_center_of_hasDistinctConjClassSizes
#print axioms ConjugacyClassSizes.hasDistinctConjClassSizes_perm_fin_three

private def recurNames : List (String × String) := [("Erdos80Books.erdos_80_parts_i", "Erdos80.checkedSource0"),
("Erdos80.bookNumber_eq_zero_iff", "Erdos80.checkedSource1"),
("Erdos80.bookNumber_bot", "Erdos80.checkedSource2"),
("Erdos80.everyEdgeInTriangle_bot", "Erdos80.checkedSource3"),
("PalPacking.bollobas_eldridge_catlin_conjecture.variants.sauer_spencer", "BollobasEldridgeCatlinConjecture.checkedSource4"),
("BollobasEldridgeCatlinConjecture.Packs.symm", "BollobasEldridgeCatlinConjecture.checkedSource5"),
("BollobasEldridgeCatlinConjecture.packs_bot", "BollobasEldridgeCatlinConjecture.checkedSource6"),
("BollobasEldridgeCatlinConjecture.bollobas_eldridge_catlin_conjecture.variants.edgeless", "BollobasEldridgeCatlinConjecture.checkedSource7"),
("CasasAlvero.HasCasasAlveroPropᵣ.hasCasasAlveroProp", "CasasAlvero.checkedSource8"),
("CasasAlvero.HasCasasAlveroProp.map_iff", "CasasAlvero.checkedSource9"),
("CasasAlvero.hasCasasAlveroProp_iffᵣ", "CasasAlvero.checkedSource10"),
("CasasAlvero.casas_alvero_iffᵣ", "CasasAlvero.checkedSource11"),
("PalCasasPrime.casas_alvero.prime_power", "CasasAlvero.checkedSource12"),
("PalCasasPrime.casas_alvero.double_prime_power", "CasasAlvero.checkedSource13"),
("PalCounter.casas_alvero.positive_char_counterexample", "CasasAlvero.checkedSource14"),
("ConjugacyClassSizes.hasDistinctConjClassSizes_iff", "ConjugacyClassSizes.checkedSource15"),
("ConjugacyClassSizes.hasDistinctConjClassSizes_of_subsingleton", "ConjugacyClassSizes.checkedSource16"),
("ConjugacyClassSizes.trivial_center_of_hasDistinctConjClassSizes", "ConjugacyClassSizes.checkedSource17"),
("ConjugacyClassSizes.hasDistinctConjClassSizes_perm_fin_three", "ConjugacyClassSizes.checkedSource18")]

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
