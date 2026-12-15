# The selector recovered in round two and tied the control

**Both second-round policies solved exactly the same 13 of 21 cases.** The first learned policy had dropped from four successes to zero. Its recovery therefore appears four successes larger than the control's. Retaining first-round memory did not change any evaluation decision. The fixed tactic `grind` also solved 13.

We used a local matrix of Lean 4.36.0 checks. We did not run the models on the RSI-Compass leaderboard. We tested a simple selector with classes, tie-breaking rules, splits and a metric fixed before evaluating the options. See the [protocol](PROTOCOL.md) and [original assignment on GitHub](https://github.com/mateo627/ai-research-pretraining-datasets/commit/248f633283be4cb67759ae5e8c9c5cb68624437b).

## Where the cases came from

Of 10,546 candidate signatures from the training set, 96 were accepted with the standard library and local notation. The original proof failed for 65 in this reduced context. We reproduced all 65 failures separately. The split grouped declarations by file, component or identical signature. D1 and D2 had five groups each. Evaluation set E had only four. Both the filter and the change of environment limit generalization.

| Fixed action | D1 out of 22 | D2 out of 22 | E out of 21 |
| --- | ---: | ---: | ---: |
| `simp_all` | 3 | 1 | 4 |
| `rfl` | 0 | 1 | 0 |
| `omega` | 4 | 3 | 0 |
| `grind` | 4 | 4 | 13 |
| `decide` | 0 | 0 | 0 |
| Assumption or contradiction | 0 | 0 | 0 |
| Constructor and simplification | 0 | 1 | 1 |
| Introduction, simplification and omega | 3 | 1 | 5 |
| At least one option succeeds | 6 | 4 | 13 |

The table covers 520 attempts. The 48 successful combinations cover 23 distinct statements. We checked each success in isolation, rebuilt the signature and new body in a clean file and confirmed the proofs with `leanchecker --fresh`. The only allowed axioms were `propext`, `Classical.choice` and `Quot.sound`. We kept alternate versions of each statement out of the training corpus.

## What the selector learned

| One-attempt policy | Action on E | Successes | Accuracy |
| --- | --- | ---: | ---: |
| Initial R0 | `simp_all` | 4/21 | 19.0% |
| R1 after D1 | `omega` | 0/21 | 0.0% |
| D2 only, control | `grind` | 13/21 | 61.9% |
| D1 and D2, treatment | `grind` | 13/21 | 61.9% |

The control gained 9/21 and the treatment gained 13/21. The difference in gains was +19.05 percentage points. Resampling the four whole groups 10,000 times gave a descriptive interval of 0 to 44.44 points. Leaving out one group at a time gave a range of 0 to 33.33 points. The result misses the criterion of improvement in both rounds. The final difference between branches is **zero points**.

D1 contains only arithmetic, and `omega` wins the tie by menu order. E contains eight logic and thirteen arithmetic cases. Even arithmetic families can require different reasoning. A positive difference in gains can arise from an adverse first step. This experiment provides no evidence that the procedure for improving the selector itself improved.

## Files and reproduction

The per-case matrix numbers actions from zero. Identifiers come from the original alignment and omit the answers. Run `python analyze.py` in this directory to repeat the analysis without Lean. To audit the kernel replay, use a clean Lean 4.36.0 environment.

```sh
lean -j1 -M1100 -DmaxHeartbeats=40000 -o Independents.olean Independents.lean
LEAN_PATH=. leanchecker -v --fresh Independents
```

The selection code needs the historical input specified in the protocol. It uses a private temporary working directory and bubblewrap on Linux.

The mathematical material derives from the Mathlib alignment under [Apache-2.0](https://github.com/leanprover-community/mathlib4/blob/v4.36.0/LICENSE). Names, modules and hashes are in [partition.json](partition.json). We generated the alternative bodies during this test. See [verification.json](verification.json) for individual axiom checks and exit codes. The [subsequent repairs](repairs/README.md) do not count toward the score.
