# 42 alternative proofs in Lean 4.36.0

The initial evaluation included 65 statements whose isolated proof step had failed with minimal imports. The eight-tactic experiment solved 23. These 42 proofs address the remaining cases. We wrote them after inspecting the failures, with access to Mathlib. **Keep them separate from the selector's score.** They cannot measure performance on unseen problems.

## What we checked

* Lean compiled 42 new proofs and 20 supporting lemmas in [RecurRepair.lean](RecurRepair.lean), plus eight independent results about recurrent mixtures in [RecurStability.lean](RecurStability.lean). [CheckRepairs.lean](CheckRepairs.lean) reports the axioms for all 70 declarations. Their dependencies use at most `propext`, `Classical.choice` and `Quot.sound`.
* [ReviewEquivalence.lean](ReviewEquivalence.lean) compared each of the 42 types with its reference using Lean's definitional equality. All 42 matched. For 41 we used the original Mathlib name. For `zsmul_int_one` we used the adapted historical source in [RecurHistory/C052.lean](RecurHistory/C052.lean). We compiled `RecurRepair.lean` without importing that file.
* We traversed constant names in each type and body available in the environment. None of the 42 final proofs had a dependency path to its own reference. A discarded version of `repair68534` did reach `Int.sq_of_gcd_eq_one` through `Int.sq_of_isCoprime`. The retained proof extracts a natural square root and recovers the sign of the integer. This audit detects dependence on a specific reference. It cannot exclude mathematical equivalence to other lemmas.
* The 42 examples preserve the statements and change the proofs. The stability results form a separate experiment. In real arithmetic, with positive weights, nonnegative decay and bounded write-vector norms, the mean of any finite sequence of writes preserves the bound. A counterexample shows that an output can still change sign. This gives no guarantee of accuracy, finite-precision stability or retention of a solved Sudoku board.

## Reproduction

Use Lean v4.36.0 and [Mathlib fc4f59e](https://github.com/leanprover-community/mathlib4/tree/fc4f59e577feb1a4956671bc04ac18aaaf8cd842) with its dependencies. Keep these files in their own directory. The [audit script](audit.sh) takes the path to an already built Mathlib project, prepares a temporary working copy and sets `LEAN_PATH` for the project and its dependencies. It does not download dependencies. Set `REPLAY=1` to request an additional fresh kernel replay.

```sh
sh audit.sh /path/to/mathlib4
```

The comparison applies to the files identified by SHA-256 in [verification.json](verification.json). We only update the fresh replay field when we have a receipt from `leanchecker --fresh`. The stability theorems are outside the 42 comparisons with Mathlib.

## Data

This repository includes the export generator and the expected digest. Run `python export.py alternatives.jsonl` to reconstruct the data. Each line contains a statement, Lean proof, identifier, domain, subdomain and evidence. To reconstruct an example in its file context, take the prefix of `RecurRepair.lean` before `theorem repair51794`, append the statement and proof, then close the namespace. Keep the helper names intact.

A model trained on all Mathlib proofs might memorize the name of the answer. Exclude these families from that model's blind evaluation. Split by statement across both Lean 3 and Lean 4.

The statements and adapted reference come from Mathlib. The original authors and Apache 2.0 license apply. We wrote the alternative proofs and controls locally. The [license](LICENSE) is included and [mapping.json](mapping.json) identifies the source module for each example.
