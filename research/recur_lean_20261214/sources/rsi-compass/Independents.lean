import Std
set_option autoImplicit false
set_option linter.all false
namespace RCProbe
local notation "ℕ" => Nat
local notation "ℤ" => Int
theorem p4119003 (p : Prop) [Decidable p] : ¬p ∨ p := by grind
#print axioms RCProbe.p4119003

theorem p4420603 (p : Prop) : ¬p ∨ p := by grind
#print axioms RCProbe.p4420603

theorem p4826700 {p : Prop} {q : p → Prop} (h : ∀ h, q h) : (∃ h, q h) ↔ p := by simp_all
#print axioms RCProbe.p4826700

theorem p4826703 {p : Prop} {q : p → Prop} (h : ∀ h, q h) : (∃ h, q h) ↔ p := by grind
#print axioms RCProbe.p4826703

theorem p4826706 {p : Prop} {q : p → Prop} (h : ∀ h, q h) : (∃ h, q h) ↔ p := by constructor <;> simp_all
#print axioms RCProbe.p4826706

theorem p4826707 {p : Prop} {q : p → Prop} (h : ∀ h, q h) : (∃ h, q h) ↔ p := by intros <;> simp_all <;> omega
#print axioms RCProbe.p4826707

theorem p4841300 {p : Prop} {q : p → Prop} : ¬p → ¬∃ h' : p, q h' := by simp_all
#print axioms RCProbe.p4841300

theorem p4841303 {p : Prop} {q : p → Prop} : ¬p → ¬∃ h' : p, q h' := by grind
#print axioms RCProbe.p4841303

theorem p4841307 {p : Prop} {q : p → Prop} : ¬p → ¬∃ h' : p, q h' := by intros <;> simp_all <;> omega
#print axioms RCProbe.p4841307

theorem p5879000 {p p' : Prop} {q q' : p → Prop} (hq : ∀ h, q h ↔ q' h) (hp : p ↔ p') :
    (∀ h, q h) = ∀ h : p', q' (hp.2 h) := by simp_all
#print axioms RCProbe.p5879000

theorem p5879003 {p p' : Prop} {q q' : p → Prop} (hq : ∀ h, q h ↔ q' h) (hp : p ↔ p') :
    (∀ h, q h) = ∀ h : p', q' (hp.2 h) := by grind
#print axioms RCProbe.p5879003

theorem p5879007 {p p' : Prop} {q q' : p → Prop} (hq : ∀ h, q h ↔ q' h) (hp : p ↔ p') :
    (∀ h, q h) = ∀ h : p', q' (hp.2 h) := by intros <;> simp_all <;> omega
#print axioms RCProbe.p5879007

theorem p6089403 {a b : Prop} : (a → b) → ¬b → ¬a := by grind
#print axioms RCProbe.p6089403

theorem p6089407 {a b : Prop} : (a → b) → ¬b → ¬a := by intros <;> simp_all <;> omega
#print axioms RCProbe.p6089407

theorem p6777500 (m n : ℕ) : ((m / n : ℕ) : ℤ) = m / n := by simp_all
#print axioms RCProbe.p6777500

theorem p6777501 (m n : ℕ) : ((m / n : ℕ) : ℤ) = m / n := by rfl
#print axioms RCProbe.p6777501

theorem p6777502 (m n : ℕ) : ((m / n : ℕ) : ℤ) = m / n := by omega
#print axioms RCProbe.p6777502

theorem p6777503 (m n : ℕ) : ((m / n : ℕ) : ℤ) = m / n := by grind
#print axioms RCProbe.p6777503

theorem p6777506 (m n : ℕ) : ((m / n : ℕ) : ℤ) = m / n := by constructor <;> simp_all
#print axioms RCProbe.p6777506

theorem p6777507 (m n : ℕ) : ((m / n : ℕ) : ℤ) = m / n := by intros <;> simp_all <;> omega
#print axioms RCProbe.p6777507

theorem p6818500 (a b c : ℤ) : a % (b * c) % c = a % c := by simp_all
#print axioms RCProbe.p6818500

theorem p6818507 (a b c : ℤ) : a % (b * c) % c = a % c := by intros <;> simp_all <;> omega
#print axioms RCProbe.p6818507

theorem p6818600 (a b c : ℤ) : a % (b * c) % b = a % b := by simp_all
#print axioms RCProbe.p6818600

theorem p6818607 (a b c : ℤ) : a % (b * c) % b = a % b := by intros <;> simp_all <;> omega
#print axioms RCProbe.p6818607

theorem p6819302 (n : ℤ) : n % 2 = 0 ∨ n % 2 = 1 := by omega
#print axioms RCProbe.p6819302

theorem p6819303 (n : ℤ) : n % 2 = 0 ∨ n % 2 = 1 := by grind
#print axioms RCProbe.p6819303

theorem p6856700 (n : ℕ) : 0 < (n : ℤ) + 1 := by simp_all
#print axioms RCProbe.p6856700

theorem p6856702 (n : ℕ) : 0 < (n : ℤ) + 1 := by omega
#print axioms RCProbe.p6856702

theorem p6856703 (n : ℕ) : 0 < (n : ℤ) + 1 := by grind
#print axioms RCProbe.p6856703

theorem p6856707 (n : ℕ) : 0 < (n : ℤ) + 1 := by intros <;> simp_all <;> omega
#print axioms RCProbe.p6856707

theorem p6860502 {i : ℤ} (h : 0 < i) : ((i.toNat - 1 : ℕ) : ℤ) = i - 1 := by omega
#print axioms RCProbe.p6860502

theorem p6860503 {i : ℤ} (h : 0 < i) : ((i.toNat - 1 : ℕ) : ℤ) = i - 1 := by grind
#print axioms RCProbe.p6860503

theorem p9997303 (n m k : ℕ) : (n &&& m) &&& k = n &&& (m &&& k) := by grind
#print axioms RCProbe.p9997303

theorem p9997503 (n m : ℕ) : n &&& m = m &&& n := by grind
#print axioms RCProbe.p9997503

theorem p10009803 (n m k : ℕ) : (n ||| m) ||| k = n ||| (m ||| k) := by grind
#print axioms RCProbe.p10009803

theorem p10010003 (n m : ℕ) : n ||| m = m ||| n := by grind
#print axioms RCProbe.p10010003

theorem p10050702 {n : ℕ} : n % 2 = 1 ↔ n % 4 = 1 ∨ n % 4 = 3 := by omega
#print axioms RCProbe.p10050702

theorem p10050703 {n : ℕ} : n % 2 = 1 ↔ n % 4 = 1 ∨ n % 4 = 3 := by grind
#print axioms RCProbe.p10050703

theorem p10051102 {n : ℕ} : n % 4 = 1 → n % 2 = 1 := by omega
#print axioms RCProbe.p10051102

theorem p10051103 {n : ℕ} : n % 4 = 1 → n % 2 = 1 := by grind
#print axioms RCProbe.p10051103

theorem p10051202 {n : ℕ} : n % 4 = 3 → n % 2 = 1 := by omega
#print axioms RCProbe.p10051202

theorem p10051203 {n : ℕ} : n % 4 = 3 → n % 2 = 1 := by grind
#print axioms RCProbe.p10051203

theorem p10055803 (n m : ℕ) : 1 ≤ (m + 1) ^ n := by grind
#print axioms RCProbe.p10055803

theorem p10455400 {a : Prop} : ¬¬a → a := by simp_all
#print axioms RCProbe.p10455400

theorem p10455403 {a : Prop} : ¬¬a → a := by grind
#print axioms RCProbe.p10455403

theorem p10455407 {a : Prop} : ¬¬a → a := by intros <;> simp_all <;> omega
#print axioms RCProbe.p10455407

theorem p10574403 {p : Prop} : p ∨ ¬p := by grind
#print axioms RCProbe.p10574403

theorem p11018803 (y2 y1 y0 yn1 yn0 xn1 xn0 ay a2 : ℤ) :
    (a2 * yn1 - yn0) * ay + y2 - (a2 * xn1 - xn0) =
      y2 - a2 * y1 + y0 + a2 * (yn1 * ay + y1 - xn1) - (yn0 * ay + y0 - xn0) := by grind
#print axioms RCProbe.p11018803

end RCProbe
