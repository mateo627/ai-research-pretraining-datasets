# What would leak into evaluation?

**Keep all 244 miniF2F test problems outside training.** The two training releases examined here cover at least 236 of those questions by a text-based check. Four additional names match without meeting the statement check. Coverage in the sampled releases says nothing about which data a particular model has seen.

The [aggregate checks](cross-checks.json) and [source revisions](selections.csv) support the comparisons below. The checkers in [checks](checks/) operate on the accompanying normalized data packages. Those packages retain their source notices and access restrictions separately.

## miniF2F and Proof-Pile

The [original Lean 3 benchmark](https://github.com/openai/miniF2F/tree/4e433ff5cadff23f9911a2bb5bbab2d351ce5554) has 244 validation and 244 test questions. A helper theorem in one extraction is outside both counts. Each row below uses the same 244 original test identifiers as its denominator.

| Training split | Shared identifiers | Text matches |
|---|---:|---:|
| [AperLumen and corresponding GitHub split](https://huggingface.co/datasets/AperLumen/theorem-proving-corpus/tree/f94a1bedc0c67193653627fe97e5205b92f84975) | 221 | 221 |
| [Proof-Pile](https://huggingface.co/datasets/hoskinson-center/proof-pile/tree/490b980249446f2f3bd2df3a8cf085d0f2de240a) | 230 | 180 |
| Either collection | 240 | 236 |

The identifier intersection is 211. The text intersection is 165. In the first release, the source statement was aligned with the extracted statement after normalization. In MathZoo, the comparison removed the declaration name and command and compared the remaining type text after Unicode NFC and whitespace normalization. Namespaces, imports and elaborated types were outside the check. A question can appear as an axiom or a theorem. Either can expose the question during training.

All 23 compressed Proof-Pile files matched the published digests. A scan of 2,128,397 records recovered 3,567 Lean 3 source rows. Of those, 3,382 occur in training, 76 in development and 109 in test. Six [pinned source trees](https://github.com/zhangir-azerbayev/proof-pile/blob/f0a83c2eba1347831696a14bcd70d09c2adca7c7/fetch_books_and_formal.py) reconstructed every field. Two files required line-ending conversion. Another 159 tactic and six metaprogramming files exist in the GitHub snapshot but do not appear in the selected rows. The compact collection stores 118 new source files. Prior matches are referenced. One short fingerprint was treated conservatively.

An evaluation can also leak through hints and solutions under different paths. Keep related teaching examples together, including the LFTCM exercises, hints and answers. Grouping only by exact file digest will miss this relationship.

## EcoLib and Eco-Lean Bench

[EcoLib 0.24.0](https://github.com/jdhart81/ecolib/tree/eb12a59aad283a813c39bc58658819ca623f1501) records 2,009 stated theorems across 159 modules and another 615 entries marked unstated. All 2,009 stated names have a source-line anchor. Repeated local names in one module were checked against the surrounding namespaces. Of the modules, 48 carry the publisher’s flag for a conjectural premise. Interpret their results conditionally.

[Eco-Lean Bench](https://huggingface.co/datasets/viridis-research/eco-lean-bench/tree/9de5080fdb67c803303b3a30d825a3a24ad01d35) has 341 main and 108 extracted targets. The combined set covers 79 tasks. All targets are test cases.

| Match to an EcoLib entry | Targets |
|---|---:|
| Full name and normalized signature | 419 |
| Signature alone | 28 |
| Full name alone | 1 |
| Neither check | 1 |

A signature here is the normalized text between a declaration name and its proof assignment. Nine benchmark targets each matched two source signatures. Including all candidates and the name-only hit flags 457 library names across 81 modules. To evaluate this benchmark, exclude related modules, task variants and renamed copies. The two weakest matches are in ELB-X-IB. One is a changed signature for `learning_dissipation_link`. Compare hypotheses directly before treating two versions as interchangeable.

## A direct label leak in cosmology episodes

The [BAO cosmology episodes](https://huggingface.co/datasets/callensxavier/autoevolve-bao-cosmology-reproductions/tree/5984da7f494d7076136ee4bbb0f9f117ad72a1ac) contain 206 distinct 1,024-dimensional vectors over three studies. Each records one pass or fail. The value of `energy` is exactly 1 minus the indicator for `converged`, and `metadata.tests_passed` repeats that indicator. A predictor given either field can recover all 206 labels without learning the underlying task.

Only 16 rows refer directly to a Lean filename. Fourteen have pass labels, including three negative controls. The other two are failures from the same task. Eleven evidence paths occur literally in the publisher’s archive. Five paths in the cross-survey study are absent. The separate 28 hashed ledger entries connect four Lean modules to reported checks. These entries cannot replace missing step logs.

For a future RECUR experiment, keep whole studies together and remove outcome-bearing features. The publisher reports that its trial failed to beat shuffled labels. Even a high score on this small slice would be weak evidence of generalization. Two failures from one task cannot establish reliable failure detection.

## Additional sources and interpretation

- The [documentation sources](documentation-sources.csv) span 89 projects across the ten original priority domains. The [topic table](documentation-topics.csv) counts 89,365 distinct pairs from 116,940 locations. There are 66,469 training pairs, 8,276 validation pairs, 8,245 test pairs and 6,375 ambiguous pairs reserved for review. A docstring association is a retrieval target.
- The formal economics comparison includes 2,973 distinct pairs. Keep 562 problem-set pairs and 40 solution files separate. Another 145 pairs share text with the problem set.
- LeanEconometrics supplies 43 audit reports covering 10,580 declarations. The 8,689 theorem entries are only one of six declaration kinds. All 826 listed source digests and the 43 report files matched the upstream revision. Build results come from the publisher.
- Litlib’s 571 labels refer to 565 distinct combinations of work, identifier, page and category. All 571 next named declarations were classes. Class assumptions alone cannot establish that the associated scientific claim holds.
- Historical Lean 3 sources add 55 files. The category theory repository describes its work as superseded by Mathlib. Treat later ports as potentially overlapping. Hex graph isomorphism adds 21 source files after comparison with indexed content.
- For Turkish legal data, the source map locates 516 theorems and 42 quoted article anchors. These references show where to inspect evidence. They do not decide legal validity.

The archive comparisons cover available full digests, Git object IDs, matching row schemas and a conservative prefix index. Seven older groups could not be compared completely. Semantic variants, ports and incomplete access leave residual overlap risk. Inspect source terms and toolchain pins before reusing the data.
