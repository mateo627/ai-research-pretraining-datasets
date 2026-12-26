import Mathlib
set_option autoImplicit false
set_option linter.all false
set_option maxHeartbeats 600000

namespace RecurRepair

theorem absSq (z : ℤ) : (z.natAbs : ℤ) ^ 2 = z ^ 2 := by
  rw [Int.natCast_natAbs]
  simpa only [sq] using abs_mul_abs_self z

theorem absSqMonotone : StrictMono (fun n : ℕ => (n : ℤ) ^ 2) := by
  intros u v huv
  have h : (u : ℤ) < v := by exact_mod_cast huv
  exact pow_lt_pow_left₀ h (by positivity) (by decide)

theorem absCmp (a b : ℤ) : (a.natAbs ≤ b.natAbs ↔ a ^ 2 ≤ b ^ 2) ∧
    (a.natAbs < b.natAbs ↔ a ^ 2 < b ^ 2) ∧
    (a.natAbs = b.natAbs ↔ a ^ 2 = b ^ 2) := by
  rw [← absSq a, ← absSq b]
  exact ⟨absSqMonotone.le_iff_le.symm, absSqMonotone.lt_iff_lt.symm,
    absSqMonotone.injective.eq_iff.symm⟩

theorem divParts (a b c : ℕ) :
    (a+b) / c = a/c + b/c + (a%c + b%c) / c := by
  by_cases hc : c = 0
  · simp [hc]
  have h : 0 < c := Nat.pos_of_ne_zero hc
  have e : a+b = (a%c + b%c) + c * (a/c + b/c) := by
    rw [Nat.mul_add]
    have ha := Nat.mod_add_div a c
    have hb := Nat.mod_add_div b c
    omega
  conv_lhs => rw [e, Nat.add_mul_div_left _ _ h]
  omega

theorem carry (a b c : ℕ) :
    (a+b)%c + (if c ≤ a%c+b%c then c else 0) = a%c + b%c := by
  rw [Nat.add_mod]
  by_cases hc : c = 0
  · simp [hc]
  have hc' := Nat.pos_of_ne_zero hc
  have ha := Nat.mod_lt a hc'
  have hb := Nat.mod_lt b hc'
  split
  · rename_i hcarry
    rw [Nat.mod_eq_sub_mod hcarry,Nat.mod_eq_of_lt (by omega)]
    omega
  · rename_i hsmall
    rw [Nat.mod_eq_of_lt (by omega)]
    omega

theorem positiveSquare (z : ℤ) : z ≤ z^2 := by
  rcases le_or_gt z 0 with neg|pos
  · exact neg.trans (sq_nonneg _)
  · have h : 1 ≤ z := by omega
    nlinarith

theorem parityN (n : ℕ) : n = 2 * (n/2) + n%2 := by omega
theorem parityZ (n : ℤ) : n = 2 * (n/2) + n%2 := by omega

theorem coprimeSplit (a : ℤ) (m n : ℕ) :
    a.gcd (m*n) = 1 ↔ a.gcd m = 1 ∧ a.gcd n = 1 := by
  simp only [← Int.isCoprime_iff_gcd_eq_one, IsCoprime.mul_right_iff]

theorem finCard {a b : ℕ} (e : Fin a = Fin b) : a = b := by
  have h : Fintype.card (Fin a) = Fintype.card (Fin b) :=
    Fintype.card_congr (Equiv.cast e)
  simpa using h

theorem noFourthSum (a b c : ℤ) (h : a ^ 4 + b ^ 4 = c ^ 2) :
    a = 0 ∨ b = 0 := by
  by_contra hh
  push Not at hh
  have sol : Fermat42 a b c := ⟨hh.1, hh.2, h⟩
  exact (Fermat42.exists_pos_odd_minimal sol).elim fun _ h₁ =>
    h₁.elim fun _ h₂ => h₂.elim fun _ props =>
      Fermat42.not_minimal props.1 props.2.1 props.2.2

theorem xyParity (m n : ℕ) (hn : n%2=1) :
    m*n = 2*(m*(n/2)+m/2)+m%2 := by
  have hn' : n=2*(n/2)+1 := by omega
  calc
    _ = m * (2*(n/2)+1) := congrArg (m*·) hn'
    _ = 2*(m*(n/2)) + m := by ring
    _ = _ := by omega

theorem pellLower (y a : ℤ) (hy : 1 ≤ y) (h : y < a) :
    a ≤ 2 * a * y - y*y - 1 := by
  have hp : 0 ≤ (y-1)*(a-y) := mul_nonneg (by omega) (by omega)
  have he : 0 ≤ (a-y-1)*y := mul_nonneg (by omega) (by omega)
  nlinarith

theorem sameHigh (x y z : Bool) (h : ((x ^^ y) ^^ z) = false) :
    ((y ^^ z) = x) ∧ ((z ^^ x) = y) ∧ ((x ^^ y) = z) := by
  cases x <;> cases y <;> cases z <;> simp_all

theorem oddBit (x y z : Bool) (h : ((x ^^ y) ^^ z) = true) :
    ((y ^^ z) = false ∧ x = true) ∨ ((z ^^ x) = false ∧ y = true) ∨
    ((x ^^ y) = false ∧ z = true) := by
  cases x <;> cases y <;> cases z <;> simp_all

theorem xorBelow (a b c : ℕ) (h : a ^^^ b ^^^ c ≠ 0) :
    b ^^^ c < a ∨ c ^^^ a < b ∨ a ^^^ b < c := by
  obtain ⟨k, one, hi⟩ := Nat.exists_most_significant_bit h
  simp only [Nat.testBit_xor] at one hi
  have same := fun (i : ℕ) (p : k < i) =>
    sameHigh (a.testBit i) (b.testBit i) (c.testBit i) (hi i p)
  rcases oddBit _ _ _ one with ⟨xy, z⟩|⟨xy,z⟩|⟨xy,z⟩
  · left
    exact Nat.lt_of_testBit k (by rw [Nat.testBit_xor,xy]) z
      (fun i p => by rw [Nat.testBit_xor]; exact (same i p).1)
  · right; left
    exact Nat.lt_of_testBit k (by rw [Nat.testBit_xor,xy]) z
      (fun i p => by rw [Nat.testBit_xor]; exact (same i p).2.1)
  · right; right
    exact Nat.lt_of_testBit k (by rw [Nat.testBit_xor,xy]) z
      (fun i p => by rw [Nat.testBit_xor]; exact (same i p).2.2)

theorem addDivClean (a b c : ℕ) (h : c ∣ b) :
    (a + b) / c = a / c + b / c := by
  rw [divParts, Nat.mod_eq_zero_of_dvd h, Nat.add_zero]
  by_cases hz : c = 0
  · simp [hz]
  rw [Nat.div_eq_of_lt (Nat.mod_lt _ (Nat.pos_of_ne_zero hz)),Nat.add_zero]

theorem tinySq (x : ℤ) (hx : x ≠ 0) (hh : x^2 < 4) : x^2 = 1 := by
  have hl : -2 < x := by nlinarith
  have hr : x < 2 := by nlinarith
  have hx' : x = -1 ∨ x = 1 := by omega
  rcases hx' with rfl | rfl <;> norm_num

theorem unitFactors (l : List ℤ) (hh : l.prod = -1) (z : ℤ) (hz : z ∈ l) :
    z = 1 ∨ z = -1 := by
  have h := List.dvd_prod hz
  rw [hh, dvd_neg] at h
  exact Int.isUnit_iff.mp (isUnit_of_dvd_one h)

theorem slowMod (l : List ℕ) (n : ℕ) :
    l.prod % n = (l.map (· % n)).prod % n ∧
    l.sum % n = (l.map (· % n)).sum % n := by
  induction l with
  | nil => exact ⟨rfl,rfl⟩
  | cons z l rec =>
    simp only [List.map_cons,List.prod_cons,List.sum_cons]
    constructor
    · conv_rhs => rw [Nat.mul_mod, Nat.mod_mod]
      rw [Nat.mul_mod z l.prod, rec.1]
    · conv_rhs => rw [Nat.add_mod, Nat.mod_mod]
      rw [Nat.add_mod z l.sum, rec.2]

theorem repair51794 {k l : ℕ} (h : k = l) {i : Fin k} {j : Fin l} :
    i ≍ j ↔ (i : ℕ) = (j : ℕ) := by
  subst l
  rw [heq_eq_eq]
  exact ⟨fun e => congrArg Fin.val e,fun e => Fin.ext e⟩

theorem repair52233 : Function.Injective Fin := by
  intro a b hab
  exact finCard hab

theorem repair67539 (a : ℤ) : (Int.natAbs a : ℤ) ≤ a ^ 2 := by
  have t := positiveSquare (a.natAbs : ℤ)
  rwa [absSq a] at t

theorem repair67934 (n : ℤ) : ∃ k, n = 2 * k ∨ n = 2 * k + 1 := by
  refine ⟨n / 2, ?_⟩
  have tm := parityZ n
  omega

theorem repair68047 {a : ℤ} {m n : ℕ} (h : a.gcd (m * n) = 1) :
    a.gcd m = 1 := by
  exact ((coprimeSplit a m n).mp h).1

theorem repair68057 {a : ℤ} {m n : ℕ} :
    a.gcd (m * n) ≠ 1 ↔ a.gcd m ≠ 1 ∨ a.gcd n ≠ 1 := by
  rw [ne_eq, coprimeSplit, not_and_or]

theorem repair68071 {motive : ℤ → Prop} (i : ℤ)
    (zero : motive 0) (succ : ∀ i : ℕ, motive i → motive (i + 1))
    (pred : ∀ i : ℕ, motive (-i) → motive (-i - 1)) : motive i := by
  cases i with
  | ofNat i =>
    induction i with
    | zero => exact zero
    | succ i ih => exact succ i ih
  | negSucc i =>
    induction i with
    | zero => exact pred 0 zero
    | succ i ih => exact pred (i+1) ih

theorem repair68116 (b : ℤ) : b ≤ b ^ 2 := by
  exact positiveSquare b

theorem repair68281 {a b : ℤ} : a.natAbs = b.natAbs ↔ a * a = b * b := by
  simpa only [sq] using (absCmp a b).2.2

theorem repair68282 {a b : ℤ} : a.natAbs = b.natAbs ↔ a ^ 2 = b ^ 2 := by
  exact (absCmp a b).2.2

theorem repair68296 {a b : ℤ} : a.natAbs ≤ b.natAbs ↔ a * a ≤ b * b := by
  simpa only [sq] using (absCmp a b).1

theorem repair68297 {a b : ℤ} : a.natAbs ≤ b.natAbs ↔ a ^ 2 ≤ b ^ 2 := by
  exact (absCmp a b).1

theorem repair68299 {a b : ℤ} : a.natAbs < b.natAbs ↔ a * a < b * b := by
  simpa only [sq] using (absCmp a b).2.1

theorem repair68300 {a b : ℤ} : a.natAbs < b.natAbs ↔ a ^ 2 < b ^ 2 := by
  exact (absCmp a b).2.1

theorem repair68363 {n : ℕ} : (-1 : ℤ) ^ n ≠ 0 := by
  exact pow_ne_zero n (by decide)

theorem repair68529 {x : ℤ} (h1 : x ^ 2 ≤ 3) (h2 : x ≠ 0) : x ^ 2 = 1 := by
  exact tinySq x h2 (by omega)

theorem repair68530 {x : ℤ} (h1 : x ^ 2 < 4) (h2 : x ≠ 0) : x ^ 2 = 1 := by
  exact tinySq x h2 h1

theorem repair68534 {a b c : ℤ} (h : Int.gcd a b = 1) (heq : a * b = c ^ 2) :
    ∃ a0 : ℤ, a = a0 ^ 2 ∨ a = -a0 ^ 2 := by
  have hc : Nat.gcd a.natAbs b.natAbs = 1 := h
  have hu : IsUnit (gcd a.natAbs b.natAbs) := by
    change IsUnit (Nat.gcd _ _)
    rw [hc]
    exact isUnit_one
  have ep : a.natAbs * b.natAbs = c.natAbs ^ 2 := by
    rw [← Int.natAbs_mul, heq, Int.natAbs_pow]
  obtain ⟨m, hm⟩ := exists_eq_pow_of_mul_eq_pow hu ep
  have ha : |a| = (m : ℤ)^2 := by
    rw [← Int.natCast_natAbs, hm, Nat.cast_pow]
  refine ⟨(m:ℤ), ?_⟩
  rcases le_total 0 a with hpos|hneg
  · exact Or.inl ((abs_of_nonneg hpos).symm.trans ha)
  · right
    rw [← ha,abs_of_nonpos hneg,neg_neg]

theorem repair80263 (L : List ℕ) (h : ∀ i ∈ L, 1 ≤ i) : L.length ≤ L.sum := by
  induction L with
  | nil => exact Nat.le_refl 0
  | cons x xs ih =>
    have hx := h x (List.mem_cons_self ..)
    have ht := ih (fun i hi => h i (List.mem_cons_of_mem x hi))
    rw [List.length_cons,List.sum_cons]
    omega

theorem repair80718 {l : List ℤ} (h : l.prod = -1) : (-1 : ℤ) ∈ l := by
  by_contra no
  have allOne : ∀ z ∈ l, z = 1 := by
    intro z hz
    exact (unitFactors l h z hz).resolve_right (fun e => no (e ▸ hz))
  have h1 := List.prod_eq_one allOne
  omega

theorem repair81341 (l : List ℕ) (n : ℕ) : l.prod % n = (l.map (· % n)).prod % n := by
  exact (slowMod l n).1

theorem repair81834 (l : List ℕ) (n : ℕ) : l.sum % n = (l.map (· % n)).sum % n := by
  exact (slowMod l n).2

theorem repair83639 (p : ℕ) (hp : p ≠ 0) : (2 ^ p - 1 : ℤ) ≠ 0 := by
  have gt : (1:ℤ) < 2^p := by
    calc
      _ = (2:ℤ)^0 := (pow_zero _).symm
      _ < _ := pow_lt_pow_right₀ (by decide) (Nat.pos_of_ne_zero hp)
  omega

theorem repair98654 {a b c : ℕ} (hc : a % c + b % c < c) :
    (a + b) / c = a / c + b / c := by
  rw [divParts, Nat.div_eq_of_lt hc, Nat.add_zero]

theorem repair98658 {a b c : ℕ} (hca : c ∣ b) : (a + b) / c = a / c + b / c := by
  exact addDivClean a b c hca

theorem repair98659 {a b c : ℕ} (hca : c ∣ a) : (a + b) / c = a / c + b / c := by
  rw [Nat.add_comm a b,addDivClean b a c hca,Nat.add_comm]

theorem repair98681 (a b c : ℕ) :
    ((a + b) % c + if c ≤ a % c + b % c then c else 0) = a % c + b % c := by
  exact carry a b c

theorem repair98682 {a b c : ℕ} (hc : c ≤ a % c + b % c) :
    (a + b) % c + c = a % c + b % c := by
  have t := carry a b c
  rwa [if_pos hc] at t

theorem repair98688 {a b c : ℕ} (hc : a % c + b % c < c) :
    (a + b) % c = a % c + b % c := by
  have t := carry a b c
  rwa [if_neg (not_le.mpr hc), Nat.add_zero] at t

theorem repair99521 : Function.Injective ((· ∣ ·) : ℕ → ℕ → Prop) := by
  intro m n e
  apply Nat.dvd_antisymm
  · exact (congrFun e n).mpr (dvd_refl n)
  · exact (congrFun e m).mp (dvd_refl m)

theorem repair99619 (n : ℕ) : ∃ k, n = 2 * k ∨ n = 2 * k + 1 := by
  refine ⟨n/2, ?_⟩
  have decomp := parityN n
  omega

theorem repair99633 {n : ℕ} (hn : n ≠ 0) (p : ℕ) (hp : p ≠ 1) :
    ∃ e n' : ℕ, ¬p ∣ n' ∧ n = p ^ e * n' := by
  have hf := Nat.finiteMultiplicity_iff.mpr ⟨hp,Nat.pos_of_ne_zero hn⟩
  obtain ⟨r,e,h⟩ := hf.exists_eq_pow_mul_and_not_dvd
  exact ⟨multiplicity p n, r, h,e⟩

theorem repair100019 {a b c : ℕ} (h : c ∣ a + b) (ha : ¬c ∣ a) :
    c ≤ a % c + b % c := by
  by_contra hn
  have carryZero := carry a b c
  rw [if_neg hn, Nat.mod_eq_zero_of_dvd h] at carryZero
  exact ha (Nat.dvd_of_mod_eq_zero (by omega))

theorem repair100127 {a b c : ℕ} (h : a < b ^^^ c) : a ^^^ c < b ∨ a ^^^ b < c := by
  have hn : a ^^^ b ^^^ c ≠ 0 := by
    rw [Nat.xor_assoc,Ne, Nat.xor_eq_zero_iff]
    exact h.ne
  rcases xorBelow a b c hn with lt | rest
  · exact (not_lt_of_ge h.le lt).elim
  · rwa [Nat.xor_comm c a] at rest

theorem repair100184 {a b c : ℕ} (h : a ^^^ b ^^^ c ≠ 0) :
    b ^^^ c < a ∨ c ^^^ a < b ∨ a ^^^ b < c := by
  exact xorBelow a b c h

theorem repair100461 {a n : ℕ} (ha : 1 < a) (hn : 1 < n) : ¬ a ^ n ∣ a := by
  intro d
  have gt : a^1 < a^n := Nat.pow_lt_pow_right ha hn
  rw [pow_one] at gt
  exact (not_le.mpr gt) (Nat.le_of_dvd (by omega) d)

theorem repair100509 {n m : ℕ} : n % 2 = 1 → m % 2 = 1 → n * m % 2 = 1 := by
  intro h1 h2
  have h := xyParity n m h2
  omega

theorem repair100510 {m n : ℕ} (hm1 : m % 2 = 1) (hn1 : n % 2 = 1) :
    m * n / 2 = m * (n / 2) + m / 2 := by
  have h := xyParity m n hn1
  omega

theorem repair101254 (n : ℕ) : (n + 1) * (n + 1 - 1) / 2 = n * (n - 1) / 2 + n := by
  rw [Nat.add_sub_cancel]
  cases n with
  | zero => rfl
  | succ k =>
    rw [Nat.succ_sub_one]
    have e : (k+1+1)*(k+1) = (k+1)*k + 2*(k+1) := by ring
    rw [e,Nat.add_mul_div_left _ _ (by decide : 0 < 2)]

theorem repair103961 {a b c : ℤ} (ha : a ≠ 0) (hb : b ≠ 0) : a ^ 4 + b ^ 4 ≠ c ^ 2 := by
  intro bad
  exact (noFourthSum a b c bad).elim ha hb

theorem repair110098 {a y k : ℕ} (hy0 : y ≠ 0) (hk0 : k ≠ 0) (hyk : y ^ k < a) :
    (↑(y ^ k) : ℤ) < 2 * a * y - y * y - 1 := by
  have hy : y < a := (Nat.le_self_pow hk0 y).trans_lt hyk
  have hl : (↑(y^k) : ℤ) < a := by exact_mod_cast hyk
  exact hl.trans_le (pellLower (y:ℤ) a (by omega) (by omega))

theorem repair147579 (n : ℤ) : n • (1 : ℤ) = n := by
  rw [zsmul_eq_mul,Int.cast_id,mul_one]

end RecurRepair
