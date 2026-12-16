# What the 59,653 FormalGen chains count

A chain describes how several transformations compose under stated assumptions. The paper counts chains that end in a condition passing the authors' filter and have a recorded admissible starting state. One state can support many chains. Establishing a mathematical implication, finding a valid example and validating a physical model are three different problems.

We reviewed the [paper](https://arxiv.org/abs/2611.41809), [verification guide](https://github.com/lamm-mit/FormalGen/blob/270a09927bb91dbad93856980f4d0db177644c81/docs/verification.md) and [data and Lean sources](https://github.com/lamm-mit/FormalGen/tree/270a09927bb91dbad93856980f4d0db177644c81/benchmark/results/proof_reuse) at commit `270a09927bb91dbad93856980f4d0db177644c81`. The original project uses Lean 4.12.0.

## Chain counts

| Mechanisms per chain | Indexed | Pass final-condition filter | With starting state | State checked by authors in Lean | State checked numerically outside Lean |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 5,920 | 5,652 | 4,766 | 4,333 | 433 |
| 3 | 26,930 | 25,632 | 14,872 | 12,525 | 2,347 |
| 4 | 98,127 | 92,459 | 40,015 | 29,322 | 10,693 |
| **Total** | **130,977** | **123,743** | **59,653** | **46,180** | **13,473** |

The last two columns partition the 59,653 chains. For 77.4% of them, the authors supply a proof of the starting state in the Lean archives. External numerical checks cover the remaining 657 groups of states. A conditional theorem can hold even when a particular state's membership in its domain lacks a formal proof. Laboratory validation would require additional evidence.

The paper reports 32 mechanisms and 234 component proofs, of which 176 were reused. We found 234 condition definitions in 27 base modules and 220 transfer positions in 109 ordered pairs. The table excludes internal compositions and six files pairing a module with itself that are outside the cross-module index.

## Independent checks

1. We streamed four tar.xz archives and recorded their SHA-256 digests. The program checks member names and matches theorem lines to index entries.
2. The final filter compares each predicate definition to the literal constant `True`. This is a syntactic test. A differently written predicate could still be true for every input.
3. For chains with three or four mechanisms we reconstructed which starting points a given state covers. We excluded 2,535 and 7,779 cases respectively where a later state did not cover the beginning of the chain. For two mechanisms we used the witness flag in the source data.
4. We reconciled counts by group and depth against the state indices. There are 2,788 groups with Lean checks and 31,219 indexed state goals. We found one additional declaration, `k140_4` in `deep_kernel_extra`, outside the index. It is excluded from the total. See [audit.json](audit.json) for the details.

The audit checks counts and source references. It runs neither the kernel nor physical experiments. We record local compilation and proof replay separately.

## Checking the base modules in Lean 4.36.0

We compiled all 27 base modules in the `modules/` directory of the pinned `two_mechanisms.tar.xz` archive. Ten sources compiled unchanged. Seventeen required compatibility edits, including renamed inequalities and tactics that now reject a step when it makes no progress. The [module ledger](modules.csv) records the hashes of the upstream source, the version compiled here and the resulting Lean object. The [summary](module-summary.json) records the toolchain, dependencies and counts.

A combined import of the 27 modules passed a local `leanchecker` replay using the existing imports. Across 5,261 theorem declarations inspected in those modules, the axiom union contained only `propext`, `Classical.choice` and `Quot.sound`. The union does not say which of those axioms each proof uses. This result covers the base modules. Checking all 59,653 longer chains would require separate evidence.

### How many distinct training examples?

| Selection | Count |
| --- | ---: |
| Theorem declarations inspected | 5,261 |
| No source range available | 2,078 |
| Outside the written theorem filter | 522 |
| Written statements paired with exact proof text | 2,661 |
| Repeated statement and proof text beyond the first copy | 875 |
| Distinct statement and proof strings | 1,786 |

We hashed the concatenated UTF-8 text of each prompt and continuation. Of the 1,786 distinct strings, 1,695 occurred once. Fourteen occurred 27 times each. Keeping every occurrence in a random split would put identical material on both sides of some comparisons. A repeated string can also refer to different local definitions, so retain the module identity and dependencies when using one representative. This filter does not detect equivalent proofs written differently.

## Reproduce the counts

With Python 3.11 or later, place [audit.py](audit.py) alongside a copy of the pinned repository named `FormalGen`. Run `python audit.py FormalGen` with assertions enabled. The program writes `audit.json` to the current directory. It needs only the data in `benchmark/results/proof_reuse`. The script reads the archives without extracting them to disk or running upstream code.

## Training and evaluation

* For code pretraining, keep the module text, Apache 2.0 license, source and version adaptations together. For proof prediction, use the hypotheses and goal as input, the proof as the target and the import context as a separate field.
* Label a proof as locally replayed only when it can be tied to its source, dependencies and axiom checks. Track the kind of evidence for the starting state separately.
* To measure composition, split by mechanism family or transfer before generating examples. Keep shared templates and chain prefixes in the same split. Report how many distinct mechanisms and conditions appear.
* For a harder test, reserve an entire transfer and hide all paths derived from it. Ask the model to prove the conditional implication in one exercise and verify a valid state in a second exercise. Report success on each exercise and on both together.
