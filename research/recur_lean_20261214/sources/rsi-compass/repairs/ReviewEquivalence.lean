import Lean
import RecurRepair
import RecurHistory.C052

open Lean Elab Command Meta
set_option maxHeartbeats 0

/-- Number of declaration dependencies and one explicit path to the named reference if it occurs. -/
def traceTo (env : Environment) (start goal : Name) : Nat × List Name := Id.run do
  let mut seen : NameSet := {}
  let mut todo : Array (Name × List Name) := #[(start, [])]
  let mut cnt := 0
  let mut hit := []
  while !todo.isEmpty do
    let (n, path) := todo.back!
    todo := todo.pop
    if seen.contains n then continue
    seen := seen.insert n
    cnt := cnt + 1
    if n == goal then hit := (n :: path).reverse
    if let some c := env.find? n then
      let used := c.type.getUsedConstants ++ ((c.value? (allowOpaque := true)).map (fun v => v.getUsedConstants)).getD #[]
      for d in used do
        if !seen.contains d then todo := todo.push (d,n :: path)
  return (cnt - 1,hit)

def inspectOne (refId : Nat) (repair orig : Name) : MetaM Unit := do
  let rc ← getConstInfo repair
  let env ← getEnv
  unless rc.isTheorem do throwError "Expected theorem {repair}"
  if let some src := env.find? orig then
    let same ← withTransparency .all (isDefEq rc.type src.type)
    let (n, path) := traceTo env repair orig
    let steps := String.intercalate " / " (path.map toString)
    IO.println s!"REVIEW|{refId}|{repair}|{orig}|{same}|{n}|{steps}"
  else
    IO.println s!"ABSENT|{refId}|{orig}"

run_cmd liftTermElabM do
  inspectOne 51794 `RecurRepair.repair51794 `Fin.heq_ext_iff
  inspectOne 52233 `RecurRepair.repair52233 `fin_injective
  inspectOne 67539 `RecurRepair.repair67539 `Int.natAbs_le_self_sq
  inspectOne 67934 `RecurRepair.repair67934 `Int.even_or_odd'
  inspectOne 68047 `RecurRepair.repair68047 `Int.gcd_eq_one_of_gcd_mul_right_eq_one_left
  inspectOne 68057 `RecurRepair.repair68057 `Int.gcd_ne_one_iff_gcd_mul_right_ne_one
  inspectOne 68071 `RecurRepair.repair68071 `Int.induction_on
  inspectOne 68116 `RecurRepair.repair68116 `Int.le_self_sq
  inspectOne 68281 `RecurRepair.repair68281 `Int.natAbs_eq_iff_mul_self_eq
  inspectOne 68282 `RecurRepair.repair68282 `Int.natAbs_eq_iff_sq_eq
  inspectOne 68296 `RecurRepair.repair68296 `Int.natAbs_le_iff_mul_self_le
  inspectOne 68297 `RecurRepair.repair68297 `Int.natAbs_le_iff_sq_le
  inspectOne 68299 `RecurRepair.repair68299 `Int.natAbs_lt_iff_mul_self_lt
  inspectOne 68300 `RecurRepair.repair68300 `Int.natAbs_lt_iff_sq_lt
  inspectOne 68363 `RecurRepair.repair68363 `Int.neg_one_pow_ne_zero
  inspectOne 68529 `RecurRepair.repair68529 `Int.sq_eq_one_of_sq_le_three
  inspectOne 68530 `RecurRepair.repair68530 `Int.sq_eq_one_of_sq_lt_four
  inspectOne 68534 `RecurRepair.repair68534 `Int.sq_of_gcd_eq_one
  inspectOne 80263 `RecurRepair.repair80263 `List.length_le_sum_of_one_le
  inspectOne 80718 `RecurRepair.repair80718 `List.neg_one_mem_of_prod_eq_neg_one
  inspectOne 81341 `RecurRepair.repair81341 `List.prod_nat_mod
  inspectOne 81834 `RecurRepair.repair81834 `List.sum_nat_mod
  inspectOne 83639 `RecurRepair.repair83639 `LucasLehmer.mersenne_int_ne_zero
  inspectOne 98654 `RecurRepair.repair98654 `Nat.add_div_eq_of_add_mod_lt
  inspectOne 98658 `RecurRepair.repair98658 `Nat.add_div_of_dvd_left
  inspectOne 98659 `RecurRepair.repair98659 `Nat.add_div_of_dvd_right
  inspectOne 98681 `RecurRepair.repair98681 `Nat.add_mod_add_ite
  inspectOne 98682 `RecurRepair.repair98682 `Nat.add_mod_add_of_le_add_mod
  inspectOne 98688 `RecurRepair.repair98688 `Nat.add_mod_of_add_mod_lt
  inspectOne 99521 `RecurRepair.repair99521 `Nat.dvd_left_injective
  inspectOne 99619 `RecurRepair.repair99619 `Nat.even_or_odd'
  inspectOne 99633 `RecurRepair.repair99633 `Nat.exists_eq_pow_mul_and_not_dvd
  inspectOne 100019 `RecurRepair.repair100019 `Nat.le_mod_add_mod_of_dvd_add_of_not_dvd
  inspectOne 100127 `RecurRepair.repair100127 `Nat.lt_xor_cases
  inspectOne 100184 `RecurRepair.repair100184 `Nat.xor_trichotomy
  inspectOne 100461 `RecurRepair.repair100461 `Nat.not_pos_pow_dvd
  inspectOne 100509 `RecurRepair.repair100509 `Nat.odd_mul_odd
  inspectOne 100510 `RecurRepair.repair100510 `Nat.odd_mul_odd_div_two
  inspectOne 101254 `RecurRepair.repair101254 `Nat.triangle_succ
  inspectOne 103961 `RecurRepair.repair103961 `not_fermat_42
  inspectOne 110098 `RecurRepair.repair110098 `Pell.eq_pow_of_pell_lem
  inspectOne 147579 `RecurRepair.repair147579 `zsmul_int_one
