# Six proof families for F01 training and F02-REC depth measurement

**Lean 4.34.1 · research design and CPU verification · 9 December 2026**

Lean checked 24 reference theorems across six families at `d = 1, 2, 4, 8`. On these statements, **0 of 168** independent attempts closed the goal using bare `simp`, `omega`, `ring`, `grind`, `aesop`, `decide`, or `norm_num`. All 24 proofs used at most `propext`, `Classical.choice`, and `Quot.sound`. A separate finite-state experiment varies reachability depth while keeping the theorem text, state count, and transition-table identifier frequencies fixed.

Use subgroup paths, uniform witness construction, and polynomial deflation to train F01. Reserve structural predicate transport, finite-state safety, and adjoint universal properties for a whole-family C0 evaluation of F01 and F02-REC. The proposed primary F02 comparison changes `R` within one frozen checkpoint and pairs scores on exactly the same problems. No model performance, EI gain, or recurrent gain was measured here.

### What the guarantees cover

- **Formal correctness** is per theorem. The constructions below give a proof compiler for every finite positive `d`. Emit a dataset row only after the actual source checks in the pinned environment and its transitive axiom set passes the allowlist. Extremely large instances can exceed compilation or prompt limits. A skipped row earns no verification credit.
- **Contamination control** can guarantee disjoint family ownership and no identical admitted items across the training and evaluation streams under the protocol below. Unknown pretraining data precludes an absolute claim about prior exposure to a mathematical idea. A one-edge subgroup theorem can have only one normalized shape in a chosen grammar, regardless of how many seeds or names one generates. The printed examples are public calibration fixtures and are ineligible for C0.
- **Depth** has a family-specific unit. Dependency length, evidence count, search distance, certificate length, and the number of recurrent passes are different observables. Finite tests establish that particular tactics failed with particular imports and budgets. No theorem has an intrinsic lower bound on the number of Lean tactic invocations when new tactics can be written.

## Why an Olympiad score is a poor recurrent-depth axis

The formal goal determines what the prover must do. A long word problem may formalize to the first row below. A short statement about a symbolic interpreter may require a new invariant. Repeated public statements and standard library lemmas permit retrieval, while pass@large-k can hide per-attempt failures. At the opposite extreme a model that never gets a first verified proof yields no EI example and an all-zero binary-reward GRPO group. Either extreme can flatten an `R` comparison. This is a measurement argument about classes of goals. It gives no saturation rate for F01 or the protected benchmark. [miniF2F repository](https://github.com/facebookresearch/miniF2F) · [Goedel-Prover results with explicit sampling budgets](https://goedel-lm.github.io/)

| Formal shape | Common collapse in the pinned Lean setting | Information a harder task must supply |
|---|---|---|
| Linear integer/natural arithmetic with local bounds, parity or constant coefficients | `omega` can close a goal such as `2*x ≤ 5 → x ≤ 2` over integers. Subtractions, casts and divisors must normalize into the supported fragment. | Selection or proof of a structural fact before arithmetic becomes applicable. |
| Identity of commutative-semiring/ring expressions | `ring` compares normal forms. Nesting a binomial expansion more deeply still invites the same tactic. | E.g. extracting and composing polynomial division facts before any normalization can finish. |
| Ground numerical equality or inequality, closed decidable proposition | `norm_num` evaluates supported arithmetic. `decide` checks a reducible decision procedure. An enormous closed finite table can measure evaluator cost. | An open parameter, arbitrary input trace, or genuinely constructed section. |
| Constructor reductions, registered rewrites, symmetry of elementary propositional data | `rfl`/`simp` and `aesop` using introductions, constructors and default rules can close these. `simp_all` additionally uses local facts. | A missing intermediate invariant, nonlocal path, or witness term. |
| Equality/congruence closure, ground instances of quantified local rules, arithmetic integrated with those facts | `grind` combines congruence, E-matching and theory solvers. A displayed list of eight implications can still be one solver invocation. | A dependent function witness or a policy for generalizing an induction hypothesis. |
| Stronger hypotheses than intended, contradictory bounds, a library theorem restated up to notation | Contradiction, simplification or premise lookup can solve an otherwise impressive statement. Typechecking the translation does not certify fidelity to the source mathematics. | A satisfying interpretation and a countermodel for a deliberately broken premise or transition. |

The non-commutative, higher-order, or inductive surface of a statement is insufficient evidence of difficulty. Some Olympiad formalizations genuinely require a substitution, a global invariant, or a chain of lemmas. They make good external transfer questions. They lack a generator-supplied path depth and matched counterfactual, so their aggregate score cannot identify a recurrent-depth effect. [Lean grind reference](https://lean-lang.org/doc/reference/latest/The--grind--tactic/) · [Mathlib tactic descriptions](https://leanprover-community.github.io/mathlib4_docs/tactics.html) · [Reliable Evaluation and Benchmarks for Statement Autoformalization](https://aclanthology.org/2025.emnlp-main.907/)

## Verified environment and interpretation of the audit

The local Lean release reported commit `5045d0056413266e57c625dcd7c365b10e377c52`. The cached mathlib manifest pinned `d13f23b723b8a846827a245b89c10fc7d3f11612` and Aesop `355695d523e41d0554926416cba2a2b3544fbbc9`. All examples used `import Mathlib`, one Lean thread, default rule registrations, `maxHeartbeats 200000`, and `maxRecDepth 1024`. Source was supplied on stdin. The code below is sufficient to replay each displayed example when prefixed with the common header. [Lean release](https://github.com/leanprover/lean4/releases/tag/v4.34.1) · [Pinned mathlib tree](https://github.com/leanprover-community/mathlib4/tree/d13f23b723b8a846827a245b89c10fc7d3f11612)

| Family | What scales with `d` in the canonical generator | Checked depths | Bare seven solved | Axioms in reference proof |
|---|---|---|---:|---|
| 1. Subgroup paths | Necessary edge facts on the queried path | 1, 2, 4, 8 | 0/28 | `propext` |
| 2. Uniform sections | Successive restricted preimages per input | 1, 2, 4, 8 | 0/28 | `Classical.choice` |
| 3. Structural predicate transport | Local transport rules per leaf of an arbitrary tree | 1, 2, 4, 8 | 0/28 | None |
| 4. Finite-state safety | Reachable radius from start; canonical backward distance from first decoy to failure | 1, 2, 4, 8 | 0/28 | `propext` |
| 5. Newton deflation | Successive matching coefficients in quotient towers | 1, 2, 4, 8 | 0/28 | All three |
| 6. Adjoint universal properties | Typed adjunction boundaries crossed in a feasibility proof | 1, 2, 4, 8 | 0/28 | `propext` |

For the main audit each tactic received the unchanged theorem as its own `example ... := by <tactic>` declaration, without the reference proof in scope. Partial simplification counted as failure to prove. All seven tactics had working positive controls, reproduced below. No heartbeat error was required for any of the 168 failures. The same 24 tasks also resisted bare `simp_all` and `solve_by_elim`. The more expensive `exact?` probe is reported separately below. A second check inserted `fail_if_success solve | <tactic>` once for each of the seven tactics before the reference proof and checked `#print axioms`. This combination guards against both a fake tactic failure from missing imports and accidental acceptance of a broken theorem via recovery.

**Common Lean header**

```lean
import Mathlib

set_option autoImplicit true
set_option maxHeartbeats 200000
set_option maxRecDepth 1024
```

## 1. Subgroup membership along a signed path

**Specification.** Take any group `G`, subgroup `H` and vertices `x₀,…,x_d : G` on a simple path. Each edge supplies either `xᵢ⁻¹ xᵢ₊₁ ∈ H` or its reverse. Prove `x_d⁻¹ x₀ ∈ H`. For richer instances, generate a forest with a distinguished pair at distance exactly `d`, arbitrary edge orientations and off-path branches. Emit the whole forest in a permuted order. All variables have the same type, so the intermediate vertex has to be identified from the incident edges.

**Proof compiler.** Follow the unique path. Invert misoriented facts using `H.inv_mem`. Multiply consecutive facts using `H.mul_mem` and cancel the shared vertex by group laws. Invert the accumulated product if the goal is reversed. Induction on path length proves the compiler works. No commutation of unrelated factors is used.

**Non-vacuity and depth.** In the additive integers take the even subgroup and use values differing by two along each edge. To see that every path edge can matter, delete it, assign 0 to all vertices on one side and 1 to all on the other. Every remaining edge lies in the subgroup, while the endpoints differ by an odd number. The same assignment extends down every off-path branch. This proves an evidence lower bound of `d` for this presentation. Multiplication can be balanced into a logarithmic-height proof tree. It makes a good control for confusing evidence count with serial reasoning.

**Shortcut pressure.** The target is subgroup membership. Commutative normalization cannot justify closure or invent the relevant path. Default equality propagation lacks the needed signed-membership derivation on the checked instances. A graph algorithm can solve the whole family, so also score a deliberately simple symbolic path finder as an upper control for template solving.

**Canonical Lean instance, `d=2`**

```lean
namespace W1D2

theorem claim
    {G : Type} [Group G] (H : Subgroup G)
    (x0 x1 x2 : G)
    (h0 : x0⁻¹ * x1 ∈ H)
    (h1 : x2⁻¹ * x1 ∈ H) :
    x2⁻¹ * x0 ∈ H := by
  have e1 : x1⁻¹ * x2 ∈ H := by
    simpa using H.inv_mem h1
  have p1 : x0⁻¹ * x2 ∈ H := by
    simpa [mul_assoc] using H.mul_mem h0 e1
  simpa using H.inv_mem p1

#print axioms claim

end W1D2
```

## 2. A single section function from restricted preimages

**Specification.** For predicates `P₀,…,P_d` on `A` and maps `fᵢ : A → A`, assume each good target `y ∈ Pᵢ` has a good preimage `x ∈ Pᵢ₊₁` under `fᵢ`. Construct one function `s : {z // P₀ z} → {w // P_d w}` such that `f₀(f₁(…f_d₋₁(s z)…)) = z` on underlying values. The object of the existential quantifier is a function. Restricting the predicates need not make any map globally surjective.

**Proof compiler.** Fix a good `z`. Eliminate the first existence premise at `z`, then eliminate the next premise at that witness with its predicate proof. After `d` eliminations the last subtype witness satisfies the composite equation by substitution in reverse order. Apply `Classical.choose` once pointwise to the resulting existence proof and use `Classical.choose_spec` for the section law. The goal only asserts existence, so no computable choice principle is presupposed.

**Non-vacuity and depth.** Use Boolean or finite tagged carriers, nonempty singleton predicates, and maps carrying the next tagged point to its predecessor. They can be arbitrary elsewhere. With all predicates true on `Bool` and all maps identity except one constant-false map, the other premises hold and no section can hit `true`. Each edge law is therefore necessary in some model. The forward proof has `d` dependent preimage calls. An implementation with a library of whole section functions could compose them in a different order.

**Shortcut pressure.** Bare `grind` actually solved the discarded `d=2` version asking only for `∃ w, P₂ w ∧ f₀(f₁ w) = z` at a specified good `z`. It failed on the uniform function goal. For training, hide a path in a graph of compatible predicates and surjections and vary the intermediate carrier or use product-carrier branch inputs. For the latter, require a good preimage for every good input pair, and choose component lifts before pairing them. Keep these variants in the same split as the unary section family and re-audit each emitted row.

**Canonical Lean instance, `d=2`**

```lean
namespace W2D2

theorem claim
    {A : Type} (P0 P1 P2 : A → Prop)
    (f0 f1 : A → A)
    (h0 : ∀ y, P0 y → ∃ x, P1 x ∧ f0 x = y)
    (h1 : ∀ y, P1 y → ∃ x, P2 x ∧ f1 x = y) :
    ∃ s : {a // P0 a} → {a // P2 a}, ∀ z, f0 (f1 (s z).val) = z.val := by
  have lift (z : {a // P0 a}) : ∃ w : {a // P2 a}, f0 (f1 w.val) = z.val := by
    obtain ⟨x1, p1, e0⟩ := h0 z.val z.property
    obtain ⟨x2, p2, e1⟩ := h1 x1 p1
    refine ⟨⟨x2, p2⟩, ?_⟩
    change f0 (f1 x2) = z.val
    rw [e1, e0]
  exact ⟨fun z => Classical.choose (lift z), fun z => Classical.choose_spec (lift z)⟩

#print axioms claim

end W2D2
```

## 3. Structural induction with a transported predicate

**Specification.** A program is either a leaf or a sequential composition of two programs. A leaf executes `f₀,…,f_d₋₁` in order. A sequential node executes its right child on the result of its left child. The stage contracts are `Pᵢ x → P_(i+1 mod d) (fᵢ x)`. For any finite program `t` and arbitrary input satisfying `P₀`, prove that execution preserves `P₀`. The knob counts the local inference chain inside each leaf. The program height is universally quantified.

**Proof compiler.** Induct on the program with a generalized input state. At a leaf apply the `d` contracts. At a sequential node apply the left induction hypothesis and feed its output state and proof into the right induction hypothesis. Keeping the input fixed before induction loses the necessary right-hand instance. To vary proof structure, give the syntax multiple leaf constructors with distinct contract paths through a predicate graph and nodes that compose children in different orders. Require every leaf path to start and end at `P₀`, and compute its actual maximum/minimum length in the generator. Sample seed families with different shared prefixes and branch arities.

**Non-vacuity and depth.** Interpret the carrier as phase labels plus a poison value, with `Pᵢ` selecting phase `i` and each valid stage moving its phase one position. Start in phase 0 and keep poison absorbing. Deleting any one contract permits that stage to send its good phase to poison, so one leaf now falsifies the theorem. Arbitrarily branching programs still have valid executions in the good model.

**Shortcut pressure.** Reducing the interpreter on an unknown program needs a structural argument. Bare simplification and arithmetic fail even at `d=1`. A short script that generalizes the input and dispatches all leaf cases may solve many instances. Cross-test frozen scripts against reordered children and altered leaf graphs before promoting a variant to a recurrent-depth task.

**Canonical Lean instance, `d=2`**

```lean
namespace W3D2

inductive Plan where
  | atom
  | seq (left right : Plan)

def exec (f0 f1 : A → A) : Plan → A → A
  | .atom, x => f1 (f0 (x))
  | .seq l r, x => exec f0 f1 r (exec f0 f1 l x)

theorem claim
    {A : Type} (P0 P1 : A → Prop)
    (f0 f1 : A → A)
    (h0 : ∀ x, P0 x → P1 (f0 x))
    (h1 : ∀ x, P1 x → P0 (f1 x))
    (t : Plan) (x : A) (hx : P0 x) :
    P0 (exec f0 f1 t x) := by
  induction t generalizing x with
  | atom => exact h1 _ (h0 _ hx)
  | seq l r ihl ihr => exact ihr _ (ihl _ hx)

#print axioms claim

end W3D2
```

## 4. Safety under an unbounded input trace

**Specification.** A Boolean-input machine has reachable states `q₀,…,q_d`, safe decoys `j₀,…,j_d₋₁`, and unsafe `bad`. The false input stutters. The true input advances around the reachable cycle, advances along the decoy chain into `bad`, and fixes `bad`. Start at `q₀`. Prove safety after every finite word. The displayed interpreter consumes the list tail before the head. Quantification covers all words. Only `bad` violates the stated safety predicate.

**Proof compiler.** Compute forward reachability from the start by a finite graph traversal. Generate the stronger predicate “state belongs to the reachable set,” prove start membership by reduction and closure by exhaustive state/letter cases, then induct on the input word. Finally weaken the invariant to output safety. The decoy just before `bad` is safe and has an unsafe successor. An induction hypothesis containing only present-state safety cannot justify the usual universal preservation step.

**Non-vacuity and depth.** The empty trace and all reachable states witness actual executions. The farthest reachable state is exactly `d` true-input steps away. The most distant canonical decoy is `d` steps from failure. Swap the destinations of the cycle-closing edge and the last decoy edge; the same transition-count histogram now allows `d+1` true inputs to reach `bad`. No shorter word suffices in this construction. The general generator accepts a safe machine only after graph traversal checks the reachable radius, excludes the bad state, and finds at least one safe-to-unsafe decoy edge.

**Shortcut pressure.** Finite control leaves an arbitrary list argument. `decide` cannot enumerate all words and `grind` did not discover the inductive invariant. Enumerator tactics become appropriate *inside* the closure proof. This family tests invariant discovery most directly after opaque labels, decoys and matched transition tables replace the explanatory `q`/`j` labels. The equal-size experiment below does so.

**Canonical Lean instance, `d=2`**

```lean
namespace W4D2

inductive Phase where
  | q0 | q1 | q2 | j0 | j1 | bad

def move : Bool → Phase → Phase
  | false, s => s
  | true, .q0 => .q1
  | true, .q1 => .q2
  | true, .q2 => .q0
  | true, .j0 => .j1
  | true, .j1 => .bad
  | true, .bad => .bad

def run : List Bool → Phase
  | [] => .q0
  | a :: w => move a (run w)

def safe : Phase → Prop
  | .bad => False
  | _ => True

theorem claim
    (w : List Bool) :
    safe (run w) := by
  let inv : Phase → Prop := fun s => match s with
    | .j0 | .j1 | .bad => False
    | _ => True
  have closed (a : Bool) (s : Phase) (hs : inv s) : inv (move a s) := by
    cases a <;> cases s <;> simp_all [move, inv]
  have reachable : inv (run w) := by
    induction w with
    | nil => exact True.intro
    | cons a w ih => exact closed a _ ih
  cases h : run w <;> simp_all [safe, inv]

#print axioms claim

end W4D2
```

## 5. Divisibility from matching Newton coefficients

**Specification.** For `p,q ∈ ℚ[X]` choose any centers `a₀,…,a_d₋₁`, allowing repetitions. Set `Lᵢ = X − C aᵢ`, `p₀ = p` and `pᵢ₊₁ = pᵢ /ₘ Lᵢ`, with the same recursion for `q`. Assume `pᵢ(aᵢ) = qᵢ(aᵢ)` for every stage. Prove `L₀⋯L_d₋₁ ∣ p − q`. At a repeated center the later premise tests the deflated polynomials. Duplicating the first root observation would give an invalid multiplicity claim.

**Proof compiler.** Division with remainder gives `C(pᵢ(aᵢ)) + Lᵢ pᵢ₊₁ = pᵢ`. Subtract the corresponding identity for `qᵢ`. Matching remainders produce the local identity `Lᵢ(pᵢ₊₁ − qᵢ₊₁) = pᵢ − qᵢ`. Choose `p_d − q_d` as the divisibility witness, reassociate, and apply the local identities inside-out. The reference synthesizes the local lemma once. `linear_combination` then closes a genuinely local algebraic obligation.

**Non-vacuity and depth.** Take `q=0` and `p=(∏ Lᵢ)r` with any nonzero `r`. The hypotheses hold in a nontrivial field and the dividend is nonzero. Delete observation `i` and take `p=∏_{j<i}Lⱼ`, `q=0`. Successive quotients first lose their displayed factors, then equal 1 at stage `i`, and are 0 thereafter. Every other observation holds but the full product cannot divide this nonzero polynomial of degree `i<d`. Thus all `d` coefficients can be essential even if the centers coincide.

**Shortcut pressure.** `ring` can combine prepared equalities but cannot infer quotient/remainder identities from equality of evaluations. A simpler one-polynomial root formulation at `d=1` was solved by `exact?` and discarded. For structural variants use several deflation towers and query one path, mixed orientation of equality observations, and repeated-center partitions induced by binder sharing. The producer must avoid cross-tower assumptions that imply the target in fewer stages. The reference can always unroll just the selected tower. [Pinned polynomial division identities](https://github.com/leanprover-community/mathlib4/blob/d13f23b723b8a846827a245b89c10fc7d3f11612/Mathlib/Algebra/Polynomial/Div.lean)

**Canonical Lean instance, `d=2`**

```lean
namespace W5D2

open Polynomial

theorem claim
    (p q : Polynomial ℚ) (a0 a1 : ℚ)
    (h0 : p.eval a0 = q.eval a0)
    (h1 : (p /ₘ (X - C a0)).eval a1 = (q /ₘ (X - C a0)).eval a1) :
    (X - C a0) * (X - C a1) ∣ p - q := by
  have peel (s t : Polynomial ℚ) (a : ℚ) (h : s.eval a = t.eval a) :
      (X - C a) * (s /ₘ (X - C a) - t /ₘ (X - C a)) = s - t := by
    have hs := modByMonic_add_div s (X - C a)
    have ht := modByMonic_add_div t (X - C a)
    rw [modByMonic_X_sub_C_eq_C_eval, h] at hs
    rw [modByMonic_X_sub_C_eq_C_eval] at ht
    linear_combination hs - ht
  have e0 := peel p q a0 h0
  have e1 := peel (p /ₘ (X - C a0)) (q /ₘ (X - C a0)) a1 h1
  refine ⟨((p /ₘ (X - C a0)) /ₘ (X - C a1)) - ((q /ₘ (X - C a0)) /ₘ (X - C a1)), ?_⟩
  simp only [mul_assoc]
  rw [e1, e0]

#print axioms claim

end W5D2
```

## 6. Synthesizing the universal property of a composite adjoint

**Specification.** Take preorders `A₀,…,A_d` and pairs of functions `lᵢ : Aᵢ → Aᵢ₊₁` and `uᵢ : Aᵢ₊₁ → Aᵢ`. A local typeclass exposes the law `lᵢ x ≤ y ↔ x ≤ uᵢ y`. Let `L = l_d₋₁ ∘ ⋯ ∘ l₀` and `U = u₀ ∘ ⋯ ∘ u_d₋₁`. Given `b : A_d`, prove that `U b` is a greatest element of `{x | L x ≤ b}`. A preorder suffices because the statement demands a greatest element without requiring uniqueness by equality.

**Proof compiler.** Synthesize the intermediate cut `∀ x, L x ≤ b ↔ x ≤ U b` by moving one typed boundary at a time across `≤`. Use its backward direction at `U b` and reflexivity for feasibility. Use its forward direction for the upper-bound obligation. This exposes both directions of the local laws. A second admissible endpoint query is the dual least element of `{y | x ≤ U y}`. It requires the opposite direction in each endpoint obligation. Generate typed branches and distractor instances with distinct map parameters so that each named pair selects one instance.

**Non-vacuity and depth.** Integer translations and their inverse translations give inhabited, nonidentity examples. Direct image and inverse image on powersets supply non-invertible adjunctions. If one class law is removed, take every carrier to be the two-element chain, all maps identity except the corresponding `uᵢ` set constantly to top, and choose `b` bottom. The proposed greatest element is infeasible. Each boundary therefore contributes essential information in some instance. The cuts can also be assembled by balanced composition of adjunctions.

**Shortcut pressure.** Typeclass synthesis supplies the law for a chosen pair. The conclusion requires both a feasible element and a universal bound, and the explanatory cut is absent from the statement. The default tactics did not construct it. Include a baseline that converts the local fields to mathlib `GaloisConnection` and composes library lemmas. A successful reusable solver identifies a useful abstraction and a ceiling for this particular depth test.

**Canonical Lean instance, `d=2`**

```lean
namespace W6D2

class AdjointLaw (A B : Type) [Preorder A] [Preorder B]
    (l : A → B) (u : B → A) : Prop where
  law (x : A) (y : B) : l x ≤ y ↔ x ≤ u y

theorem claim
    {A0 : Type} [Preorder A0]
    {A1 : Type} [Preorder A1]
    {A2 : Type} [Preorder A2]
    (l0 : A0 → A1) (u0 : A1 → A0)
    [AdjointLaw A0 A1 l0 u0]
    (l1 : A1 → A2) (u1 : A2 → A1)
    [AdjointLaw A1 A2 l1 u1]
    (b : A2) :
    IsGreatest {x | l1 (l0 x) ≤ b} (u0 (u1 b)) := by
  have cut (x : A0) : l1 (l0 x) ≤ b ↔ x ≤ u0 (u1 b) := by
    rw [AdjointLaw.law (l := l1) (u := u1)]
    rw [AdjointLaw.law (l := l0) (u := u0)]
  exact ⟨(cut _).2 le_rfl, fun x hx => (cut x).1 hx⟩

#print axioms claim

end W6D2
```

## A fixed-size experiment for separating depth from prompt length

I also checked four 12-state machines outside the 24 canonical examples. The public prelude lists the states in the order `ki xa lo mu ve zi ta ni ro pa ge bu`. Start at `ro`, mark only `ve` unsafe, and use `zi` as the first decoy. Take the ordered pool `mu ge pa xa ni bu lo ki ta`. The reachable cycle consists of `ro` followed by the first `d` pool elements. The decoy chain consists of `zi` and the remaining elements, ending at `ve`. The false input stutters everywhere. The true input follows the edges, and `ve` loops. Emit transition rows in declaration order. The theorem in all four environments is literally `theorem claim (w : List Bool) : safe (run w)`.

| `d` | Total states | Reachable states | Safe decoys | Shortest word to failure after the two-edge swap | Verified |
|---:|---:|---:|---:|---:|---|
| 1 | 12 | 2 | 9 | 2 | Safety proof and counterexample |
| 2 | 12 | 3 | 8 | 3 | Safety proof and counterexample |
| 4 | 12 | 5 | 6 | 5 | Safety proof and counterexample |
| 8 | 12 | 9 | 2 | 9 | Safety proof and counterexample |

For each row, swap the destinations of the last reachable and last decoy true-edges. The sequence of `d+1` true inputs now reaches `ve`. Minimality follows because before this last step there is only one advance edge at each reachable state, and false never advances. Lean checked each original universal safety theorem and each explicit counterexample. Both proofs printed only `propext`. The seven bare tactics failed to close all four original theorems. In the true-edge destination column, `zi` occurs zero times, `ve` occurs twice, and every other label occurs once, even after the swap. Constructor count, row count and identifier histogram therefore give the same answer across the panel. Verify actual tokenization for the deployed tokenizer.

Reachable-set cardinality still covaries with radius here. For a separate cardinality-matched test, take nine reachable states, retain a path from the start through all nine on one letter, and vary branching on the other letter. Search and retain transition tables with the same reachable count and different measured radii. For a binary alphabet, radius 1 cannot cover nine states. Compare feasible radii such as 3, 4 and 8, or increase the alphabet and match it in every cell. Disclose the distinction. The four measured rows above used the stuttering construction.

## Admission rules for theorem generation

1. **Generate semantics first.** Sample a typed graph, proof tree, pair of quotient towers or finite transition system. Record the intended target and an independently computed depth certificate, such as a shortest path, dependent witness path, local transfer depth, reachable radius, quotient stage count or adjoint cut sequence. Generate the statement, auxiliary declarations and an out-of-band reference term from that object. Put all required definitions and local laws in the prover's input. Omission of the transition table or interpreter would test guessing hidden definitions.
2. **Check the statement and proof independently of the model.** Typecheck in a fresh pinned environment. Check the exact elaborated target, kernel acceptance and transitive axiom **subset** for every reference and every accepted candidate. Reject `sorryAx`, new axioms, unsafe trust bridges and modified environments. Permit the task's quantified hypotheses and typeclass fields as parameters. Keep only the proof-body entry point for model submissions. Verify the declaration against the trusted wrapper with no reference theorem, prior submissions, generated solver annotations or search index containing the solution. A process that emitted an error followed by a plausible `#print axioms` line has failed.
3. **Check non-vacuity and depth.** Require the family's model construction and a broken-premise or broken-transition witness. Verify the graph metric after adding distractors. In a serious release, check finite witnesses with Lean or another independent checker and retain their certificates privately. Counterexamples belong to a falsification/control stream. An unprovable positive theorem must never be scored as an ordinary missed proof. Six concrete `d=2` controls were checked here and appear in the appendix.
4. **Gate every actual surface rendering.** Run each member of the seven-tactic panel from the untouched goal in an independent declaration. For example, a one-edge reversed subgroup query may reproduce its input hypothesis verbatim. A closed proof discards the item from the hard stratum or moves it to the easy control set. Record clean tactic failure, missing capability, resource exhaustion, kernel rejection and success separately. Pin lemma registrations, imports, heartbeats and search access. Add `rfl`, `assumption`, `simp_all`, `solve_by_elim`, `exact?`, the installed arithmetic and noncommutative normalization tactics, and frozen short scripts from the training grammar as stronger baselines. If the evaluator permits retrieval, audit against the exact retrieval snapshot available to the model.
5. **Audit pattern matching directly.** Compare a name-blind, nearest-template proof with argument substitution, a bounded tactic enumerator, and a family-specific deterministic solver. Record seed-blind proof replay on sibling shapes and on rewired twins. Retain the easy controls and report their ceiling separately. Restrict claims about recurrence to cells in which superficial baselines leave headroom. There is intentionally a complete symbolic solver in the generator. Unlimited access to that solver would invalidate the diagnostic.

In the extended audit bare `exact?` closed zero of the final 24 under the specified budget. It returned ordinary failures on 20 and budget errors on four (family 3 at 8 and family 5 at 2, 4 and 8). These four are unresolved above that budget. The main seven-tactic result is independent of them. A blanket ban on `simp` or `ring` inside submitted proofs would throw away the valid local simplification in families 1 and 4 and the algebraic step in family 5.

## Whole-family split and leakage controls

| Partition | Proposed ownership for the first experiment | Permitted use |
|---|---|---|
| EI/GRPO train | 1 subgroup paths, 2 uniform sections, 5 Newton deflation | On-policy sampling, verifier feedback, reference-assisted curriculum bootstrapping if labeled, proof replay |
| Development | Reserved nonisomorphic components **within 1, 2 and 5**, including fixed-length controls | Tune depth mixture, decoding, search budget, early stopping and basic verifier behavior. Report as in-family generalization. |
| Sealed internal C0 | Entire families 3 structural predicate transport, 4 finite-state safety and 6 adjoint universal properties, including duals and renamed variants | One preregistered evaluation of frozen F01 and of one frozen F02-REC at all three loop counts |
| Public reproducibility fixtures | All printed canonical instances, their immediate renamings, the 12-state panel and the broken-premise examples | Toolchain checks and demonstration only. Exclude from scored C0 and from the training corpus for this experiment. |

Assign split ownership to the semantic construction before seed generation. Keep mirrored paths, dual order formulations, proof sketches, solved descendants, generator prompts and reference code with their parent. Families 3 and 4 share induction/invariant infrastructure; keeping both on the same side avoids teaching a near-equivalent theorem through a state-machine reskin. Check the actual proof graphs for more equivalences across family names. If a translation erases to the same target-and-evidence graph, merge its component before splitting, or exclude it. Report family-wise and also with 3 and 4 grouped as a sensitivity check.

Use domain-separated seeds, e.g. `HMAC(key, experiment || partition || family || version || index)` with unambiguous length-delimited fields. The evaluator alone owns the C0 key and generator outputs. Commit the generator, split policy, budgets and analysis before freezing checkpoints; generate secret C0 instances after the freeze. Withhold C0 statements, C0 answer keys, C0 proofs, C0 failure logs and this report from training, retrievers, prompt examples, distillation and model-driven task generation. Run oversight of both training manifests and accessible retrieval indices. Evaluation infrastructure may compare fingerprints against authorized manifests without handing raw C0 material to the trainer.

Deduplicate with separate keys for normalized Lean declaration + auxiliary definitions, role-preserving graph isomorphism, and reference proof dependency shape. Erase names, binder order where independent, formatting and inert padding. Preserve map directions, types, sharing, binding, constructor behavior, center reuse and actual edges. A digest hit warrants a comparison of canonical serializations. Log exclusions and unique structural counts per depth. A small grammar can exhaust its supply of distinct shapes. If a shallow cell has no fresh components, report it as unavailable or as calibration. Cryptographic seeds cannot remedy semantic duplication.

For a later training ablation that consumes a C0 family, score that lineage against newly reserved family grammars and fresh instances. Repeated inspection of C0 outcomes turns that panel into development data. If historic pretraining inventories are unavailable, describe the result as “sealed post-freeze instances, held out from the audited training pipeline.” The mathematical primitives and some equivalent statements can already be public.

## F01 training protocol for a compact prover

Start from short `d=1,2` instances in the three training families. For EI, collect verified on-policy completions, deduplicate proof terms or normalized tactic traces, balance the replay buffer by family, structural component and depth, and retain different valid constructions. Bucket by the smallest sampling budget that first yields a proof. Keep some already-solvable tasks for retention. When a family is all misses, shorten the path or supply verified training-only subgoals such as “combine two membership facts,” “construct one subtype preimage,” or “derive one deflation identity.” Label supplied reference demonstrations separately from self-generated successes. Re-evaluate the parent goal without the scaffold. [Formal Mathematics Statement Curriculum Learning](https://arxiv.org/abs/2202.01344)

For GRPO, use kernel-accepted final proofs as the binary reward, with a fixed modest group size such as `G=8` during the development pilot. Under independent Bernoulli attempts with success probability `p`, the probability of both successes and failures is `1 − pᴳ − (1−p)ᴳ`. At `G=8` it is about 0.57 for `p=0.1` and 0.992 for `p=0.5`. Equal binary rewards give no within-group task-reward advantage under standard group centering. Correlated completions reduce the value of the independence estimate. Measure the actual fraction of mixed groups, verified successes per sampled token, diversity of successful proofs, and improvements on fresh development components. Use those observations to move probability mass between adjacent depth bins. A training-only starting band of empirical pass@1 around 0.1–0.7 is a pilot choice. Estimate an operating band for 1.5B on development data. [DeepSeekMath and GRPO](https://arxiv.org/abs/2402.03300)

Keep the EI and GRPO comparisons on the same initial weights, train-family supply and total rollout-token or measured compute budget. Log verifier calls, wall time and supervised reference use separately. Depth competes with syntax accuracy, mathlib retrieval and context length in a small model. Track parse, elaboration, unsolved goals, axiom rejection and truncation separately; a rise in truncation calls for a length-matched diagnosis before calling the theorem too deep.

## F02-REC evaluation and interpretation

1. **Intervene on the loop count.** Run `R=1,2,4` on exactly the same ordered statements with the same frozen F02 weights, tokenizer, recurrent-state initialization policy, precision, prompt, context window, maximum output tokens, stopping rule, tactic permissions and sample count. Fix decoding settings and pair random seeds across conditions. Record the actual block applications and whether the model saw these loop counts in training. Clear recurrent state between problems. F01 gets the same proof environment and serves as a separate model comparison. Differences between F01 and F02 cannot identify the effect of recurrence.
2. **Measure beyond proof length.** In addition to whole-proof pass@1, use a fixed-prefix, single-decision diagnostic. Make a hole at a witness, intermediate-state choice or cut lemma in a saved calibration proof. Enumerate typed candidate terms and keep only holes with one kernel-valid completion for the fixed suffix. Randomize their display order and use equal-token answer labels; the runner substitutes the chosen term. This gives each `R` the same input and observable answer length. On C0 the evaluator constructs equivalent holes from private proofs and reports this separately from unscaffolded proving. Whole-proof decoding itself provides sequential computation through generated tokens.
3. **Pair semantics with nuisance controls.** Freeze isomorphic renderings with independently permuted opaque identifiers, reordered hypotheses and randomized constructor order. Build nonisomorphic twins by rewiring a necessary edge or changing the witness route while matching type counts, statement length, token histogram, binder count, branching and distractor rate as closely as possible. Include same-depth/different-length and same-length/different-depth controls. For subgroup paths a single long tree can supply several endpoint pairs at different distances with the same context. For safety use the fixed-size design above. Measure prompt tokens, normalized proof-term size, generated tokens and verifier effort. Do not select primary samples by the eventual model's response length.
4. **Separate loop allocation from total inference spend.** First compare equal generated-token and attempt budgets, allowing extra compute for more loops. Then give `R=1` additional independent samples or decoding budget to match measured recurrent-block FLOPs, and report a latency-matched comparison separately. Log prefill, decode, KV-cache policy, completed attempts and verifier cost. Four loops need not cost four times as much end to end. Randomize or counterbalance run order. With paired seeds, compute remains an intervention whose cost is measured, not a hidden confound. [Recurrent-depth inference design](https://arxiv.org/abs/2502.05171)
5. **Predeclare endpoints.** Use family-macro pass@1 and paired `R4−R1` at each `d` as primary endpoints. Secondary endpoints include `R2−R1`, `R4−R2`, single-decision accuracy, pass@k with identical `k`, and compute-matched success. For a prespecified hard/easy contrast compute `[pass₄(hard)−pass₁(hard)] − [pass₄(easy)−pass₁(easy)]` within each family, using matched component sets where possible. Give raw solved counts, discordant pairs, actual denominators, and confidence intervals from a hierarchical paired bootstrap over mathematical components, keeping seeds, renderings and loop conditions together. Predeclare sample size from development estimates of discordant-pair rates and a minimum effect worth detecting. Thousands of renamings of one graph count as one structural cluster for uncertainty. Three held-out families give limited evidence about transfer to mathematics at large.
6. **Set a falsification criterion.** A recurrent-depth interpretation gains support if the deep-minus-shallow interaction survives surface randomization, length controls and the single-decision test, with headroom above the frozen template solver. If the gain occurs only on longer prompts, disappears on rewired twins, or is reproduced by equal-compute `R=1` sampling, report that observation. An accuracy shift under a loop intervention establishes a behavioral effect for this checkpoint and budget. It does not expose a count of internal mathematical deductions or establish a universal advantage for recurrence.

## Replay and concrete controls

In an existing environment with the pinned mathlib objects on `LEAN_PATH`, concatenate the common header and any family block and pass the text to `lean -j1 --stdin`. On this host the binary is `/mnt/rsi-lab/toolchains/elan/toolchains/leanprover--lean4---v4.34.1/bin/lean`. For `LEAN_PATH`, join the existing `.lake/packages/*/.lake/build/lib/lean` directories below `/opt/research_cache/oai_kernel_v4341` with the platform path separator. No Lake build is needed. To repeat a shortcut attempt replace the proof body with the bare tactic and remove `#print axioms`. Inspect the error for incomplete proofs or synthesis failures. Keep a separate clean process for the valid certificate.

The following seven examples are the positive controls used for tactic availability.

```lean
example (x : ℤ) (h : 2*x ≤ 5) : x ≤ 2 := by omega
example (x y : ℚ) : (x+y)^2 = x^2 + 2*x*y + y^2 := by ring
example : (3:ℚ)/4 + 1/4 = 1 := by norm_num
example {A : Type} (x : A) (s : List A) : (x :: s).length = s.length + 1 := by simp
example {A : Type} (f : A → A) (x y : A) (h : x = y) : f (f x) = f (f y) := by grind
example (P Q : Prop) (h : P ∧ Q) : Q ∧ P := by aesop
example : (13:Nat) % 5 = 3 := by decide
```

The following six `d=2` controls were also checked. For each, the declaration names in the corresponding example block supply its types and definitions. The subgroup, section, transport, polynomial and adjoint controls break one required premise or law; the machine control breaks safety by a two-destination swap. Each exhibits a concrete failure. These examples accompany the all-depth arguments above.

```lean
namespace W1D2

open Multiplicative
example : (1 : Multiplicative ℤ)⁻¹ * 1 ∈ (⊥ : Subgroup (Multiplicative ℤ)) ∧
    (1 : Multiplicative ℤ)⁻¹ * ofAdd (1 : ℤ) ∉ (⊥ : Subgroup (Multiplicative ℤ)) := by
  constructor
  · simp
  · simp

end W1D2

namespace W2D2

example :
    (∀ y : Bool, True → ∃ x : Bool, True ∧ id x = y) ∧
    ¬ (∃ s : {_a : Bool // True} → {_a : Bool // True},
      ∀ z, (fun _ : Bool => false) (id (s z).val) = z.val) := by
  refine ⟨fun y _ => ⟨y, True.intro, rfl⟩, ?_⟩
  rintro ⟨s, h⟩
  cases h ⟨true, True.intro⟩

end W2D2

namespace W3D2

example : (∀ x : Bool, x = true → id x = true) ∧
    ¬ (exec (id : Bool → Bool) (fun _ => false) .atom true = true) := by
  exact ⟨fun _ h => h, by decide⟩

end W3D2

namespace W4D2

def faultyMove : Bool → Phase → Phase
  | true, .q2 => .bad
  | true, .j1 => .q0
  | a, s => move a s

def faultyRun : List Bool → Phase
  | [] => .q0
  | a :: w => faultyMove a (faultyRun w)

example : safe .j1 ∧ ¬ safe (move true .j1) ∧
    ¬ safe (faultyRun [true, true, true]) := by
  exact ⟨True.intro, id, id⟩

end W4D2

namespace W5D2

open Polynomial
example : ((1 : Polynomial ℚ) /ₘ (X - C 0)).eval 0 = ((0 : Polynomial ℚ) /ₘ (X - C 0)).eval 0 ∧
    ¬ (X - C 0) * (X - C 0) ∣ ((1 : Polynomial ℚ) - 0) := by
  constructor
  · have hq : (1 : Polynomial ℚ) /ₘ (X - C 0) = 0 :=
      (divByMonic_eq_zero_iff (monic_X_sub_C _)).2 (by simp)
    rw [hq]
    simp
  · intro h
    have e : (X : Polynomial ℚ) ∣ 1 := by
      exact dvd_trans (dvd_mul_right _ _) (by simpa using h)
    have bad : IsRoot (1 : Polynomial ℚ) 0 :=
      dvd_iff_isRoot.mp (by simpa using e)
    simp [IsRoot] at bad

end W5D2

namespace W6D2

example : AdjointLaw ℕ ℕ id id ∧ ¬ IsGreatest {x : ℕ | id (id x) ≤ 0} (1 : ℕ) := by
  exact ⟨⟨fun _ _ => Iff.rfl⟩, fun h => Nat.not_succ_le_zero _ h.1⟩

end W6D2
```

## Executable reference generator

The following Python 3 block emits a complete Lean source module on stdout. Its default grid covers all 24 canonical theorems with the seven closure checks and axiom reports. To produce another positive depth, use `HEADER + emit(family, depth)`. The emitter uses only the Python standard library. Its complete emitted grid and the human-readable Lean blocks above were each replayed successfully. The matched machine panel and C0 randomization are specified separately above. Keep this generator and its proofs on the verifier side.

<details>
<summary>Expand the reference generator</summary>

```python
from textwrap import indent

HEADER = """import Mathlib
set_option autoImplicit true
set_option maxHeartbeats 200000
set_option maxRecDepth 1024
"""
TACTICS = ("simp", "omega", "ring", "grind", "aesop", "decide", "norm_num")


def names(prefix, count):
    return " ".join(f"{prefix}{i}" for i in range(count))


def apply_maps(prefix, indices, term):
    for i in indices:
        term = f"{prefix}{i} ({term})"
    return term


def subgroup(d):
    args = ["{G : Type} [Group G] (H : Subgroup G)", f"({names('x', d+1)} : G)"]
    steps = []
    for i in range(d):
        a, b = (i, i+1) if i % 2 == 0 else (i+1, i)
        args.append(f"(h{i} : x{a}⁻¹ * x{b} ∈ H)")
        proof = f"h{i}" if i % 2 == 0 else f"by simpa using H.inv_mem h{i}"
        steps.append(f"have edge{i} : x{i}⁻¹ * x{i+1} ∈ H := {proof}")
        if i:
            steps.append(f"have path{i} : x0⁻¹ * x{i+1} ∈ H := by\n"
                         f"  simpa [mul_assoc] using H.mul_mem {path} edge{i}")
        path = f"path{i}" if i else "edge0"
    steps.append(f"simpa using H.inv_mem {path}")
    return "", args, f"x{d}⁻¹ * x0 ∈ H", "\n".join(steps)


def section(d):
    args = [f"{{A : Type}} ({names('P', d+1)} : A → Prop)", f"({names('f', d)} : A → A)"]
    steps = []
    comp = lambda t: apply_maps("f", reversed(range(d)), t)
    for i in range(d):
        args.append(f"(h{i} : ∀ y, P{i} y → ∃ x, P{i+1} x ∧ f{i} x = y)")
        given = "z.val z.property" if i == 0 else f"x{i} p{i}"
        steps.append(f"obtain ⟨x{i+1}, p{i+1}, e{i}⟩ := h{i} {given}")
    source, target = "{a // P0 a}", f"{{a // P{d} a}}"
    goal = f"∃ s : {source} → {target}, ∀ z, {comp('(s z).val')} = z.val"
    steps += [f"refine ⟨⟨x{d}, p{d}⟩, ?_⟩", f"change {comp(f'x{d}')} = z.val",
              "rw [" + ", ".join(f"e{i}" for i in reversed(range(d))) + "]"]
    proof = (f"have lift (z : {source}) : ∃ w : {target}, {comp('w.val')} = z.val := by\n"
             + indent("\n".join(steps), "  ")
             + "\nexact ⟨fun z => Classical.choose (lift z), fun z => Classical.choose_spec (lift z)⟩")
    return "", args, goal, proof


def transport(d):
    fs = names("f", d)
    defs = ("inductive Plan where\n  | atom\n  | seq (left right : Plan)\n\n"
            f"def exec ({fs} : A → A) : Plan → A → A\n"
            f"  | .atom, x => {apply_maps('f', range(d), 'x')}\n"
            f"  | .seq l r, x => exec {fs} r (exec {fs} l x)")
    args = [f"{{A : Type}} ({names('P', d)} : A → Prop)", f"({fs} : A → A)"]
    leaf = "hx"
    for i in range(d):
        args.append(f"(h{i} : ∀ x, P{i} x → P{(i+1)%d} (f{i} x))")
        leaf = f"h{i} _ ({leaf})"
    args.append("(t : Plan) (x : A) (hx : P0 x)")
    proof = (f"induction t generalizing x with\n| atom => exact {leaf}\n"
             "| seq l r ihl ihr => exact ihr _ (ihl _ hx)")
    return defs, args, f"P0 (exec {fs} t x)", proof


def machine(d):
    cycle = [f"q{i}" for i in range(d+1)]
    decoys = [f"j{i}" for i in range(d)]
    states = cycle + decoys + ["bad"]
    dests = cycle[1:] + cycle[:1] + decoys[1:] + ["bad", "bad"]
    rows = "\n".join(f"  | true, .{a} => .{b}" for a, b in zip(states, dests))
    defs = ("inductive Phase where\n  | " + " | ".join(states)
            + "\n\ndef move : Bool → Phase → Phase\n  | false, s => s\n" + rows
            + "\n\ndef run : List Bool → Phase\n  | [] => .q0\n  | a :: w => move a (run w)"
            + "\n\ndef safe : Phase → Prop\n  | .bad => False\n  | _ => True")
    excluded = " | ".join("." + s for s in decoys + ["bad"])
    proof = f"""let inv : Phase → Prop := fun s => match s with
  | {excluded} => False
  | _ => True
have closed (a : Bool) (s : Phase) (hs : inv s) : inv (move a s) := by
  cases a <;> cases s <;> simp_all [move, inv]
have reachable : inv (run w) := by
  induction w with
  | nil => exact True.intro
  | cons a w ih => exact closed a _ ih
cases h : run w <;> simp_all [safe, inv]"""
    return defs, ["(w : List Bool)"], "safe (run w)", proof


def deflation(d):
    args = [f"(p q : Polynomial ℚ) ({names('a', d)} : ℚ)"]
    steps = ["""have peel (s t : Polynomial ℚ) (a : ℚ) (h : s.eval a = t.eval a) :
    (X - C a) * (s /ₘ (X - C a) - t /ₘ (X - C a)) = s - t := by
  have hs := modByMonic_add_div s (X - C a)
  have ht := modByMonic_add_div t (X - C a)
  rw [modByMonic_X_sub_C_eq_C_eval, h] at hs
  rw [modByMonic_X_sub_C_eq_C_eval] at ht
  linear_combination hs - ht"""]
    p, q = "p", "q"
    factors = []
    for i in range(d):
        factor = f"(X - C a{i})"
        factors.append(factor)
        args.append(f"(h{i} : {p}.eval a{i} = {q}.eval a{i})")
        steps.append(f"have e{i} := peel {p} {q} a{i} h{i}")
        p, q = f"({p} /ₘ {factor})", f"({q} /ₘ {factor})"
    steps.append(f"refine ⟨{p} - {q}, ?_⟩")
    if d > 1:
        steps.append("simp only [mul_assoc]")
    steps.append("rw [" + ", ".join(f"e{i}" for i in reversed(range(d))) + "]")
    return "open Polynomial", args, " * ".join(factors) + " ∣ p - q", "\n".join(steps)


def adjoints(d):
    defs = """class AdjointLaw (A B : Type) [Preorder A] [Preorder B]
    (l : A → B) (u : B → A) : Prop where
  law (x : A) (y : B) : l x ≤ y ↔ x ≤ u y"""
    args = [f"{{A{i} : Type}} [Preorder A{i}]" for i in range(d+1)]
    for i in range(d):
        args.append(f"(l{i} : A{i} → A{i+1}) (u{i} : A{i+1} → A{i})")
        args.append(f"[AdjointLaw A{i} A{i+1} l{i} u{i}]")
    args.append(f"(b : A{d})")
    left = apply_maps("l", range(d), "x")
    right = apply_maps("u", reversed(range(d)), "b")
    goal = f"IsGreatest {{x | {left} ≤ b}} ({right})"
    steps = [f"have cut (x : A0) : {left} ≤ b ↔ x ≤ {right} := by"]
    steps += [f"  rw [AdjointLaw.law (l := l{i}) (u := u{i})]" for i in reversed(range(d))]
    steps.append("exact ⟨(cut _).2 le_rfl, fun x hx => (cut x).1 hx⟩")
    return defs, args, goal, "\n".join(steps)


FAMILIES = (subgroup, section, transport, machine, deflation, adjoints)


def emit(family, depth, audit=True):
    if family not in range(1, 7) or depth < 1:
        raise ValueError("Expected a family in 1..6 and a positive depth")
    defs, args, goal, proof = FAMILIES[family-1](depth)
    namespace = f"Grid{family}D{depth}"
    checks = "".join(f"fail_if_success solve | {t}\n" for t in TACTICS) if audit else ""
    return (f"namespace {namespace}\n\n{defs}\n\ntheorem claim\n"
            + indent("\n".join(args), "    ") + f" :\n    {goal} := by\n"
            + indent(checks + proof, "  ") + f"\n#print axioms claim\nend {namespace}\n")


if __name__ == "__main__":
    print(HEADER)
    for depth in (1, 2, 4, 8):
        for family in range(1, 7):
            print(emit(family, depth))
```

</details>
