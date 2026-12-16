# Testing whether a proof-repair selector improves

We fixed this plan on December 15, 2026, before computing the tactic results. This is a local Lean study with a programmed selector. It borrows the two-branch design from RSI-Compass and the distinction between solving a task and choosing how to change the solution procedure from HyperAgents. We do not run their official models or tasks.

## Question and unit of measurement

When a Mathlib proof fails outside its original file and only one attempt remains, can we learn which tactic to suggest? Does updating the selector a second time on another set of problems add a benefit?

Each row earns one point if Lean accepts the proof produced by the policy's single chosen tactic. Report the percentage, number of groups and raw successes for each split. Performance depends in part on which useful lemmas the standard library already contains.

## Selection before scoring

* Use only the training split of the Mathlib 3 and 4 alignment. The compressed input has SHA-256 `d10fff31970f983b8fc65a7cfb6110ce100f7b78776aba746c8d6c464ab92dd2`. Exclude rows that failed the structural and safety checks in the initial migration attempt. The unit is a Lean 4 declaration with a fresh local name.
* Select short signatures under 310 characters with elementary vocabulary. The filter in [prepare.py](prepare.py) produced 10,546 candidates before we inspected any selector outcomes. Each proposition must be valid in Lean 4.36.0 with Std, automatic implicit variables disabled and the usual local notation for natural numbers and integers. Reusing the original proof must fail in that environment. Missing dependencies can cause such a failure. It says nothing by itself about the truth of the theorem.
* Before deduplication, take the transitive union of links by alignment component, Lean 4 file and identical signature. Deduplicate signatures after removing whitespace and keep the lowest ID. Order groups by descending size, then by the hash of their sorted IDs. Assign each group to the split with the fewest rows, breaking ties in the order D1, D2, E. Publish the assignment hash before evaluating tactics. If fewer than three groups remain, report descriptive coverage only.
* D1 and D2 are the two learning rounds. Keep E out of selection. Previously known results from the larger project and possible undetected mathematical equivalences prevent treating this as an external blind test.

## Budget and policy

Use this fixed menu, in tie-breaking order.

1. `simp_all`
2. `rfl`
3. `omega`
4. `grind`
5. `decide`
6. `first | assumption | contradiction`
7. `constructor <;> simp_all`
8. `intros <;> simp_all <;> omega`

Place the chosen tactic after `by`. The selector cannot read the original name, proof body or error messages. Store a Boolean matrix indexed by task and option. A tactic error or budget overrun scores zero. Record infrastructure interruptions separately and retry them before computing statistics. Cap each declaration at 40,000 heartbeats. Both branches reuse exactly the same D2 outcomes. Query counts and limits match, while CPU and memory use may vary.

The initial control R0 always uses the first option. Each update stores success counts by action and class. We determine classes from signature syntax in the following order, fixed before scoring.

1. Sequences if the signature contains List, Array or String.
2. Arithmetic if it contains Nat, Int, Fin, ℕ or ℤ.
3. Logic if it contains Prop, True, False, ∨, ∧, ¬ or ↔.
4. Other cases.

After observing a training set, the policy chooses the action in each class that maximizes `(local successes + 4 × global action mean) / (local rows + 4)`. Global means use all learning rows available to that branch. For an empty class use the best global action.

In D2 the policy adds counts to its starting memory. This tests whether prior memory changes the gain from the update. The update rule stays fixed. Testing whether the update algorithm itself improves would also require separating the effects of accumulated memory and a changed rule.

Compare R0, R1 trained on D1, R2-control trained only on D2 and R2-treatment trained on D1 and D2. Each chooses one option per case in E. Also report each fixed tactic, the best global action chosen from D1 alone and a retrospective upper bound from trying all eight options. That bound costs up to eight attempts and sits outside the one-attempt comparison.

## Interpretation and controls

Control gain is E(R2-control) minus E(R0). Treatment gain is E(R2-treatment) minus E(R1). Their difference, treatment minus control, is the primary measure. Check whether R2-treatment beats R1 and whether R1 beats R0.

Report sensitivity to leaving out one E group at a time and a descriptive interval from resampling whole E groups 10,000 times with seed 261218769, keeping the policies fixed. Uncertainty can be large with so few groups. Retain negative effects.

Rebuild winning proofs in clean files without reference proofs or failed attempts. Check axioms and perform a fresh kernel replay. Allow only `propext`, `Classical.choice` and `Quot.sound`. Verify that changing the body preserves the original signature. Store the outputs separately from pretraining examples to prevent duplication and leakage. If a clean check disagrees with the matrix, invalidate the success and rerun the analysis with a record of the change.

## Protocol history

This English translation preserves the design in the [original protocol](https://github.com/mateo627/ai-research-pretraining-datasets/blob/78afdbb42773ab06d266cfbf993f45ba606a475a/research/recur_lean_20261214/sources/rsi-compass/PROTOCOLO.md). The SHA-256 of that version is `6e4dceda7dd9eeee4255b46fedf01d7496f3637bb3a0f0a2e8249fbd1d7a5b84`.
