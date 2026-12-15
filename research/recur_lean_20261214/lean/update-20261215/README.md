# Lean dataset update · 15 December 2026

**Keep the original miniF2F and ProofNet evaluations out of training.** A published extraction places 383 original test examples in a training split. The matching source tables and the history of each example are more useful for choosing a split than the word “train” on an archive.

The [selection register](selections.csv) covers new releases, revisions, alignment tables and newly derived tasks. It supplements the [earlier inventory](../README.md). Several rows may refer to a single release. Read the unit before comparing counts. The number of source rows can exceed the number of retained observations. A zero in both retention columns can indicate that a crosswalk was sufficient. New means unmatched in the specific comparison described. It gives no assurance that a model has never seen the item.

The [cross-collection review](OVERLAP.md) traces overlap across two independent publications of miniF2F data, examines EcoLib and checks for label leakage in cosmology trajectories.

The [verification report](verification/README.md) checks proof repairs against their requested types, tracks changes across three Lean toolchains, groups historical compiler tests and compares duplicate TensorLean files across platforms.

The [migration audit](migration/README.md) compares 78,687 Lean 3 and Lean 4 theorem candidates and reports the effect of excluding shared Lean 4 target text. The [PureLean audit](purelean/README.md) accounts for each selection from a larger pretraining release.

## Training and evaluation overlap

The [OpenAI Math dependency audit](openai/README.md) covers 458 challenge configurations. Use the component IDs to group related solutions before sampling training and test sets.

The [FaithformBench audit](faithform/README.md) reconciles 255,680 Lean 4 autoformalization attempts across GitHub and Hugging Face and tests whether the published systems saw the same edits.

| Source | Observation | Recommended use |
|---|---|---|
| [AperLumen](https://huggingface.co/datasets/AperLumen/theorem-proving-corpus/tree/f94a1bedc0c67193653627fe97e5205b92f84975) and [its matching GitHub tables](https://github.com/JUNNYOfficial/New-Mode-Math/tree/c222d49c690ecac536843d4413e4929dbee39048/data) | All 858 extracted Lean 3 records were matched to their source fields. The GitHub train split contains 221 test problems from miniF2F and 162 from ProofNet. | Use the [alignment counts](benchmark-overlap.csv) to audit the extraction. Exclude the full benchmark families from training if you intend to report their scores. |
| Mathlib4 in the same corpus | Of 183,731 extracted rows, 138,211 could be restored by reference, 19,074 contain variants and 26,446 had no matching statement in the comparison. A local-name and compact-signature key found 198 groups spanning splits, covering 430 rows. | Put all versions of a theorem in one split. Check variants and dependencies before using any proposed training subset. |
| CoMemBench | The 200 cases cover 792 distinct statements and 1,182 directed dependencies. Each source block matched its reported hash. Shared declarations connect cases into 18 groups. | Hold out whole connected groups. A verified text location provides no evidence that a new proof compiles. |
| [Math simulator traces](https://huggingface.co/datasets/Machacini/math-simulator-traces/tree/1a7c9a6e1d5bcfb80b571deaa89635622c0573a3/training) | There are 564,031 paired transitions in 99,799 programs. No program ID or exact input/output pair crosses splits. Eleven heuristic signature groups cross splits, affecting 172 examples. There is no stable signature for another 419. | Treat the two views of each transition as one observation. Review the flagged groups. The [split counts](trace-splits.csv) and [overlap checks](trace-checks.json) cover the compact supervised data only. Some traces record failures. |

## Generation coverage

The [homotopy type theory supplement](hott/README.md) traces 50,616 file appearances across six Lean 2 project histories.

The [early history review](early/README.md) traces 8,752 revisions of the 0.1 and 0.2 build lines and records alternate names for earlier exercises.

Lean 1 era denotes the historical 0.1 line. The old repository name alone cannot establish which generation a file uses. The [revision table](naming-sources.csv) records evidence including build metadata and project manifests. The two new tasks were generated from pinned source trees. They are distinct from publisher-provided benchmarks.

| Generation | Within-generation file edits | Name prompts observed | First observed in this sample |
|---|---:|---:|---:|
| Early 0.1 | 13 | 516 | 516 |
| Lean 2 | 372 | 8,136 | 8,129 |
| Lean 3 | 671 | 2,100 | 1,920 |
| Lean 4 | 595 | 36,933 | 36,883 |
| Across generations | 1,651 | Overlapping | 47,448 |

The [naming data](naming-generations.csv) link 91,801 source occurrences to 47,448 distinct prompts. We held out 1,072 prompts with multiple observed answers for review. Legacy statements can be lexically informative even when they require an obsolete toolchain. Avoid using these counts as a measure of the relative size of each Lean ecosystem.

## Applied areas

- Financial mathematics and formal specifications include pinned comparisons between Hugging Face and GitHub. The finance update changes 22 theorem records. OpenPremise adds 175 distinct modules across 237 new paths.
- In Bulgarian law, we separated revision histories from reference findings. Changes to an act, a timeline or a proof are different events.
- In Ukrainian law, the 2,800 citation occurrences reduce to 2,772 distinct rows. All 615 named article references were checked against the edition's heading index. Three point to an excluded article. Historical references may be intentional.
- In El Salvador, the structural indices link 2,501 clauses to 679 entries across three tax-law compilations. The 22 reviewed findings have separate cutoffs.
- The five-country finance snapshot contains 378 calculator observations and 60 decision summaries. The independent integer tests for 34 Colombian scenarios passed with Lean 4.36.0. Seven accepted Dutch examples differ by one euro when compared exactly. This preserves the publisher's label and the comparison rule.

The [check scripts](checks/) validate the corresponding normalized data layouts. To reproduce a check, place its script next to the manifest and normalized tables it reads. The extraction inputs and their hashes are identified in each data package and at the pinned sources. Upstream terms apply independently. These checks cannot establish legal correctness, certification of all source proofs or the absence of semantic overlap.
