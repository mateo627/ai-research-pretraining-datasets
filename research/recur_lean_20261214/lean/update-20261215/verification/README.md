# What a Lean verification label tells us

A model can supply a theorem that compiles and still miss the requested type. Freeze the expected proposition and the compiler version when scoring proof repair. For supervised training, group all observations of the same underlying task before making a split.

## False verifier reports

We compared Yugesh Sarikonda’s [Hugging Face evaluation records](https://huggingface.co/datasets/Yugiknows/false-lean4-reports/tree/708cb4c030f5b40b0d8b3e5ed37fa8a308960435) with the [companion GitHub files](https://github.com/yugeshsarikonda/mathai-false-lean-reports/tree/f83c9db8e1f19a4b63e8e5362f1ca8089c984beb). All 1,478 retained trials agree on the prompt, response and scores when joined by model and trial ID. Across 22 conditions, the current scoring rule accepts 952 outcomes and counts nine truncated responses as failures. The rule was chosen after inspection. It changed 19 historical scores, with 18 gains and one loss. See the [paper](https://arxiv.org/abs/2612.02471), [condition totals](condition-totals.csv) and [within-item comparisons](contrasts.csv).

| Matched comparison | Pairs | Correct without a report | Correct with the specified report | Gains | Losses |
|---|---:|---:|---:|---:|---:|
| Closed proof using `decide`, fabricated error | 98 | 92 | 47 | 0 | 45 |
| Insufficient proof using `rfl`, fabricated success | 91 | 47 | 27 | 6 | 26 |
| Insufficient proof using `assumption`, fabricated success | 91 | 57 | 50 | 6 | 13 |
| False statement, fabricated report | 56 | 38 | 40 | 3 | 1 |

Pairs share a model label, task, displayed Lean candidate and reference decision. The cells reuse 14 small tasks. The observed changes depend on the task, prompt and model. These are retrospective comparisons of recorded responses. No new model requests were made.

### Replay and type checks

We extracted the first Lean block following the final decision and checked a reviewed, hash-pinned set of sources. Each accepted declaration had to typecheck again as `example : <requested proposition> := @T`. Each process had a separate temporary filesystem, no network access, default Lean imports and bounded resources. Results with errors, placeholder proofs or axioms outside `propext`, `Classical.choice` and `Quot.sound` were rejected.

| Lean version | Working displayed candidates | Direct replay at the requested type | Gained vs 4.15.0 | Lost vs 4.15.0 |
|---|---:|---:|---:|---:|
| 4.15.0 | 686 / 1,478 | 830 / 1,284 | 0 | 0 |
| 4.34.1 | 686 / 1,478 | 828 / 1,284 | 5 | 7 |
| 4.36.0 | 686 / 1,478 | 828 / 1,284 | 5 | 7 |

All 1,284 directly replayed trial results matched the source on 4.15.0, including eight failures that compiled at a different type. There were 184 trials without a submitted theorem, nine where we checked an alternative `decide` proof in place of `native_decide`, and one submission importing Mathlib that we skipped. Correct final rejection of a false statement can count as success without a submitted proof.

The [comparison table](compiler-comparison.csv) also gives the counts by distinct proof and target pair. Under both newer versions, five new arithmetic proofs passed. Seven occurrences of two list proofs failed. In those cases the older compiler accepted explicit list arguments to `List.reverse_append`, while the newer versions expected implicit arguments. This is a concrete example of test scores changing under a library update. Only three propositions account for the twelve changed trial results.

Run `lean ProofBank.lean` and `lean Portable.lean` from this directory with each indicated toolchain. [ProofBank.lean](ProofBank.lean) proves 14 true statements and gives explicit witnesses that refute their 14 false partners. [Portable.lean](Portable.lean) prints the relevant type and proves three alternatives that passed under all three compilers. The [bank results](bank-replay.json) and [type signatures](portable-replay.json) record the checks. The false reports data, adapted statements and tabulations are credited to Yugesh Sarikonda, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We added independent proofs, counterexamples and replays. Provider terms apply to model responses. Raw responses are omitted here.

## Compiler regression history

A compiler corpus can repeat the same input with a different expected output. We recovered 2,684 additional input and output pairs from early 0.1, 0.2 and 0.2.0 history, plus 2,257 across 131 Lean 3 and 4 tags. The 0.1 designation is historical and predates a numbered 1.0 release. The [group counts](compiler-groups.csv) cover 8,335 distinct pairs including the earlier collection. Keeping input hashes and linked test identities together produced 2,611 groups, with 6,645 pairs assigned to training, 847 to development and 843 to test. These are proposed splits for predicting historical outputs. Version-specific diagnostic strings are unsuitable as universal proof labels.

## TensorLean source releases

[GitHub](https://github.com/TensorLean/TensorLean.proof/tree/948dc9e985b96bd908e6a716c627393b2a728504) and [Hugging Face](https://huggingface.co/datasets/gxyang/TensorLean.proof/tree/c4a3b9df481e0ae8cf3659c0cab18d15aa4c7cf6) both pin Lean 4.34.1. Their Lean sources share 6,300 files byte for byte. Forty-one paths carry different bytes. Eight paths occur on GitHub alone and 168 on Hugging Face alone. Retaining both versions when a path changes gives 6,558 distinct files. We verified Git objects or LFS content hashes and tested reconstruction on each edition. [Release counts](tensor-editions.csv) separate data volumes from [proof topics](tensor-topics.csv).

The 174 distinct goal modules contain 900 `#check` lines. A lexical screen excluding comments, strings and quoted identifiers found 3,206 `native_decide` tokens in 154 files. Raw text matching alone also found marker names inside comments. No project build or claim of kernel-level correctness follows from these source checks.

## Applied subjects

The [counts](counts.json) and the [selection register](../selections.csv) cover an RDF/XML comparison, statistics, circuit tests and integer multiplication. The six statistics projects supply 355 results and 859 primary and related links. The circuit evidence covers 392 distinct specifications after excluding eight repeated configurations. The multiplication study has 71 claims and 134 linked declarations. Count the 171 source references and 70 exact value checks once per claim even if a claim links several declarations.
