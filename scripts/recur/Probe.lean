import Lean
open Lean Elab Tactic Meta

/- This probe is restricted to the propositional fragment used in RJ-02B.
   Local references are relative to the current context, never global IDs. -/
namespace RJ02B

private def exprTree (ids : Array FVarId) : Expr → Json
  | .sort _ => .arr #[.str "sort"]
  | .const n _ => .arr #[.str "const", .str n.toString]
  | .fvar i => .arr #[.str "ref", toJson (ids.idxOf i)]
  | .app f a => .arr #[.str "app", exprTree ids f, exprTree ids a]
  | .forallE _ a b _ => .arr #[.str "forall", exprTree ids a, exprTree ids b]
  | .mdata _ e => exprTree ids e
  | _ => .arr #[.str "unsupported"]

private def snapshotGoals : TacticM Json := do
  let mut goals : Array Json := #[]
  for g in (← getUnsolvedGoals) do
    let item ← g.withContext do
      let mut ids : Array FVarId := #[]
      let mut decls : Array Json := #[]
      for d in (← getLCtx) do
        if !d.isImplementationDetail then
          let ty ← instantiateMVars d.type
          decls := decls.push (Json.arr #[.str d.userName.toString, exprTree ids ty])
          ids := ids.push d.fvarId
      let target ← instantiateMVars (← g.getType)
      let rendered ← Meta.ppGoal g
      return Json.mkObj [("locals", .arr decls), ("target", exprTree ids target),
                         ("pretty", .str (toString rendered))]
    goals := goals.push item
  return .arr goals

elab "rj_before" : tactic => do
  let state ← snapshotGoals
  logInfo m!"RJ02B {state.compress}"

elab "rj_branch " step:tactic : tactic => do
  let saved ← Lean.Elab.Tactic.saveState
  evalTactic step
  let state ← snapshotGoals
  saved.restore
  logInfo m!"RJ02B {state.compress}"

end RJ02B

set_option autoImplicit false
set_option linter.unusedVariables false
set_option pp.width 2048
