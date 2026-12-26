set_option autoImplicit false
set_option linter.unusedVariables false

theorem positive_sub_add_cancel (a b : Nat) : (a + b) - b = a := by omega
#print axioms positive_sub_add_cancel
theorem refute_sub_add_cancel : ¬ (∀ (a b : Nat), (a - b) + b = a) := by
  intro hyp
  have w := hyp 0 1
  revert w
  decide
#print axioms refute_sub_add_cancel

theorem positive_sub_sub_assoc (a b c : Nat) : a - b - c = a - (b + c) := by omega
#print axioms positive_sub_sub_assoc
theorem refute_sub_sub_assoc : ¬ (∀ (a b c : Nat), a - (b - c) = a - b + c) := by
  intro hyp
  have w := hyp 0 1 1
  revert w
  decide
#print axioms refute_sub_sub_assoc

theorem positive_div_two_le (n : Nat) : 2 * (n / 2) ≤ n := by omega
#print axioms positive_div_two_le
theorem refute_div_two_le : ¬ (∀ (n : Nat), 2 * (n / 2) = n) := by
  intro hyp
  have w := hyp 1
  revert w
  decide
#print axioms refute_div_two_le

theorem positive_pred_succ (n : Nat) : (n + 1) - 1 = n := by omega
#print axioms positive_pred_succ
theorem refute_pred_succ : ¬ (∀ (n : Nat), (n - 1) + 1 = n) := by
  intro hyp
  have w := hyp 0
  revert w
  decide
#print axioms refute_pred_succ

theorem positive_sub_self_sub (a b : Nat) (h : b ≤ a) : a - (a - b) = b := by omega
#print axioms positive_sub_self_sub
theorem refute_sub_self_sub : ¬ (∀ (a b : Nat), a - (a - b) = b) := by
  intro hyp
  have w := hyp 0 1
  revert w
  decide
#print axioms refute_sub_self_sub

theorem positive_minmax_sum (a b : Nat) : min a b + max a b = a + b := by omega
#print axioms positive_minmax_sum
theorem refute_minmax_sum : ¬ (∀ (a b : Nat), min a b + max a b = 2 * a) := by
  intro hyp
  have w := hyp 0 1
  revert w
  decide
#print axioms refute_minmax_sum

theorem positive_div_mul_le (n : Nat) : n / 3 * 3 ≤ n := by omega
#print axioms positive_div_mul_le
theorem refute_div_mul_le : ¬ (∀ (n : Nat), n / 3 * 3 = n) := by
  intro hyp
  have w := hyp 1
  revert w
  decide
#print axioms refute_div_mul_le

theorem positive_mod_add_div (n : Nat) : n % 4 + 4 * (n / 4) = n := by omega
#print axioms positive_mod_add_div
theorem refute_mod_add_div : ¬ (∀ (n : Nat), n % 4 + 4 * (n / 4) = n + 1) := by
  intro hyp
  have w := hyp 0
  revert w
  decide
#print axioms refute_mod_add_div

theorem positive_sub_lt_self (a b : Nat) (h : 0 < a) : a - b < a + 1 := by omega
#print axioms positive_sub_lt_self
theorem refute_sub_lt_self : ¬ (∀ (a b : Nat), a - b < a) := by
  intro hyp
  have w := hyp 1 0
  revert w
  decide
#print axioms refute_sub_lt_self

theorem positive_succ_sub (a b : Nat) (h : b ≤ a) : (a+1) - b = (a - b) + 1 := by omega
#print axioms positive_succ_sub
theorem refute_succ_sub : ¬ (∀ (a b : Nat), (a+1) - b = (a - b) + 1) := by
  intro hyp
  have w := hyp 0 1
  revert w
  decide
#print axioms refute_succ_sub

theorem positive_rev_append (l m : List Nat) : (l ++ m).reverse = m.reverse ++ l.reverse := by simp
#print axioms positive_rev_append
theorem refute_rev_append : ¬ (∀ (l m : List Nat), (l ++ m).reverse = l.reverse ++ m.reverse) := by
  intro hyp
  have w := hyp [0] [1]
  revert w
  decide
#print axioms refute_rev_append

theorem positive_len_append (l m : List Nat) : (l ++ m).length = l.length + m.length := by simp
#print axioms positive_len_append
theorem refute_len_append : ¬ (∀ (l m : List Nat), (l ++ m).length = l.length * m.length) := by
  intro hyp
  have w := hyp [] [1]
  revert w
  decide
#print axioms refute_len_append

theorem positive_rev_rev (l : List Nat) : l.reverse.reverse = l := by simp
#print axioms positive_rev_rev
theorem refute_rev_rev : ¬ (∀ (l : List Nat), l.reverse = l) := by
  intro hyp
  have w := hyp [0, 1]
  revert w
  decide
#print axioms refute_rev_rev

theorem positive_map_len (l : List Nat) (f : Nat → Nat) : (l.map f).length = l.length := by simp
#print axioms positive_map_len
theorem refute_map_len : ¬ (∀ (l : List Nat) (f : Nat → Nat), (l.map f).length = l.length + 1) := by
  intro hyp
  have w := hyp [] (fun a => a)
  revert w
  decide
#print axioms refute_map_len
