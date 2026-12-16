import ReviewLucas

/- Exact certificates for individual rows in the powerful-pair tables.
   All multiplications in the finite binary exponentiation are reduced modulo n.
   The structural recursion is on the list of binary digits, least significant first. -/
namespace ProgressionAudit

def expValue : List Nat → Nat
| [] => 0
| b :: bs => expValue bs * 2 + b

def modValue (p a : Nat) : List Nat → Nat
| [] => 1
| b :: bs =>
  let z := modValue p a bs
  (z * z * a^b) % p

theorem eval_cast (p a : Nat) (bs : List Nat) :
    ((modValue p a bs : Nat) : ZMod p) = (a : ZMod p)^expValue bs := by
  induction bs with
  | nil => simp [modValue, expValue]
  | cons b bs ih =>
    simp only [modValue, expValue, ZMod.natCast_mod, Nat.cast_mul, Nat.cast_pow, ih,
      pow_add, pow_mul, pow_two]

def PowerTest (p a q : Nat) : Prop :=
  (a : ZMod p)^((p-1)/q) ≠ 1

theorem pass (p a : Nat) (bs : List Nat) (u : expValue bs = p-1)
    (v : modValue p a bs = 1) : (a : ZMod p)^(p-1) = 1 := by
  rw [← u, ← eval_cast, v, Nat.cast_one]

theorem fail (p a q : Nat) (bs : List Nat) (u : expValue bs = (p-1)/q)
    (v : modValue p a bs % p ≠ 1 % p) : PowerTest p a q := by
  unfold PowerTest
  rw [← u, ← eval_cast]
  intro e
  apply v
  exact (ZMod.natCast_eq_natCast_iff' _ _ p).mp (e.trans Nat.cast_one.symm)

/-- It suffices to cover every prime divisor of the order bound. -/
def AllFactors (p a m : Nat) : Prop :=
  ∀ q : Nat, q.Prime → q ∣ m → PowerTest p a q

theorem endCover (p a : Nat) : AllFactors p a 1 := by
  intro q h hq
  exact (h.not_dvd_one hq).elim

theorem extend (p a q k r : Nat) (hq : Nat.Prime q) (ht : PowerTest p a q)
    (tail : AllFactors p a r) : AllFactors p a (q ^ k * r) := by
  intro s hs h
  rcases hs.dvd_mul.mp h with h0|h1
  · have he : s = q := (Nat.prime_dvd_prime_iff_eq hs hq).mp (hs.dvd_of_dvd_pow h0)
    exact he.symm ▸ ht
  · exact tail s hs h1

theorem lucas (p a : Nat) (v : (a : ZMod p)^(p-1) = 1)
    (w : AllFactors p a (p - 1)) : Nat.Prime p := by
  exact lucas_primality p (a : ZMod p) v w

/-- The conventional divisibility definition of a powerful number. -/
def Powerful (n : Nat) : Prop := ∀ p : Nat, Nat.Prime p → p ∣ n → p*p ∣ n

def Triple (n d : Nat) : Prop := Powerful (n-d) ∧ Powerful n ∧ Powerful (n+d)

theorem exclude (n d p : Nat) (pr : Nat.Prime p)
    (hit : (n-d) % p = 0) (miss : (n-d) % (p*p) ≠ 0) : ¬ Triple n d := by
  intro h
  exact miss (Nat.mod_eq_zero_of_dvd (h.1 p pr (Nat.dvd_of_mod_eq_zero hit)))

end ProgressionAudit
