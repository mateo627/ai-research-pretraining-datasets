import Lean

set_option autoImplicit false
set_option linter.unusedVariables false

open Lean Elab Tactic Meta

namespace RJ02B

-- Fail on expressions outside the propositional grammar of this experiment.
private partial def tree (e : Expr) : MetaM Json := do
  match e with
  | .mdata _ body => tree body
  | .sort .zero => return toJson #["sort", "Prop"]
  | .fvar id => return toJson #["ref", (← id.getDecl).userName.toString]
  | .const n [] => return toJson #["const", n.toString]
  | .app f x => return Json.arr #[toJson "app", ← tree f, ← tree x]
  | .forallE _ d b _ =>
    if b.hasLooseBVars then throwError "unexpected dependent binder"
    return Json.arr #[toJson "forall", ← tree d, ← tree b]
  | _ => throwError "unexpected expression in RJ-02B"

private def snapshot : TacticM Json := do
  let [m] ← getUnsolvedGoals | throwError "expected one open goal"
  m.withContext do
    let mut ctx := #[]
    for d in ← getLCtx do
      if d.isImplementationDetail then continue
      ctx := ctx.push (Json.arr #[toJson d.userName.toString, ← tree (← instantiateMVars d.type)])
    let target ← tree (← instantiateMVars (← m.getType))
    let pretty := (← ppGoal m).pretty
    return Json.mkObj [("hypotheses", toJson ctx), ("goal", target), ("text", toJson pretty)]

-- Each candidate is tested from the same unmodified state.
elab "rj_probe " tag:str " => " step:tactic : tactic => do
  let saved ← saveState
  let before ← snapshot
  evalTactic step
  let after ← snapshot
  evalTactic (← `(tactic| try assumption))
  let closed := (← getUnsolvedGoals).isEmpty
  saved.restore
  let row := Json.mkObj [("key", toJson tag.getString), ("before", before),
                         ("after", after), ("closed", toJson closed)]
  logInfo ("RJ02B " ++ row.compress)

end RJ02B
