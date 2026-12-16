/- Small stable alternatives for all three changed propositions.
   Check the implicit arguments printed by each installed Lean version. -/
set_option autoImplicit false
#check @List.reverse_append
#check List.reverse_append
theorem rev_concat (l m : List Nat) :
    (l ++ m).reverse = m.reverse ++ l.reverse := by
  simp
#print axioms rev_concat

theorem add_before_sub (a b : Nat) (h : b ≤ a) :
    (a + 1) - b = (a - b) + 1 := by
  omega
#print axioms add_before_sub

theorem nested_sub (a b : Nat) (h : b ≤ a) :
    a - (a - b) = b := by
  omega
#print axioms nested_sub
