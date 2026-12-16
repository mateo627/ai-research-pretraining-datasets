# Which input did the formalizer receive?

A comparison of [FaithformBench](https://github.com/Ighina/FaithformBench/tree/fd90fe330bf423f6046af24435d44cf03a227584) by Cornish, Ghinassi and collaborators across GitHub and Hugging Face. The task asks a formalizer to translate a valid mathematical step into Lean 4 and to preserve an error in an edited version. A useful system should allow the prover to accept the first and refute the second.

**Joining on row number would misalign almost all of one release.** Among the 153,408 attempts in Faithform-AF, only two have the same position in the GitHub CSV and concatenated Hugging Face Parquet files. Joining on model, source problem, step and perturbation type reconciles all rows. Reserializing the aligned records reproduced the exact SHA-256 of all four GitHub CSVs.

| Source | Contents | Rows |
|---|---|---:|
| [A](https://huggingface.co/datasets/ighina/FaithformBench) | Original steps and language-model edits | 27,866 |
| [B](https://huggingface.co/datasets/ighina/FaithformBench-Regex) | Same originals and rule-based edits | 27,866 |
| [C](https://huggingface.co/datasets/ighina/Faithform-AF) | Four specialized models on originals and both edits | 153,408 |
| [D](https://huggingface.co/datasets/ighina/Faithform-LLMs) | Four general-purpose models on originals and A edits | 102,272 |

## Compare the text before comparing scores

The two input sets cover 1,179 problems. They share 15,082 originals, of which 2,298 are declarative and receive no edit. The remaining 12,784 steps each have a proposed edit in A and B.

The platforms agree on the stored model attempts. Within each platform, 16,168 attempts differ from the benchmark version of the step with the same identifiers. The other ten input fields agree.

* For B, StepFun used a different string on 10,944 of 12,784 edits. Replacing runs of digits by a placeholder would make 4,241 of these differences invisible.
* In D, four models share 1,306 discrepancies each. Removing all backslashes would collapse these differences. Backslashes affect mathematical markup, so the exact comparison retains them.
* Thirty A edits have exactly the same step text as their originals. Of those, 29 occur in the set of 11,986 pairs that match all eight systems' inputs. Removing them leaves 11,957 pairs from 1,163 problems. B has just 1,840 comparable pairs from 833 problems.

The strict subsets answer a narrower question than the original benchmarks. They retain only pairs where the prompt fields match the reference for every system being compared and the edit changes the visible text. They do not guarantee that an edit changed the truth of a proposition. They can favor particular problems or error types.

## Published outcomes on shared inputs

Success requires both **Proved** for the original and **Refuted** for the edit. An unknown result or formalization failure on either side makes a pair inconclusive. UFLB is the authors' unfaithfulness lower bound, computed as half the original refutation rate plus half the edited proof rate plus the formalization failure rate across the two attempts. Both type-check failures and missing valid formalizations count as failures. A low UFLB can coexist with many inconclusive pairs.

| Release | Model as labeled | Edits | Pairs | Successes | Rate | Inconclusive | UFLB |
|---|---|---|---:|---:|---:|---:|---:|
| C | goedel | A | 11,957 | 5,355 | 44.8% | 4,006 | 19.1% |
| C | herald | A | 11,957 | 2,183 | 18.3% | 7,078 | 46.8% |
| C | kimina | A | 11,957 | 2,249 | 18.8% | 7,123 | 40.3% |
| C | stepfun | A | 11,957 | 3,414 | 28.6% | 6,060 | 31.5% |
| D | claude-opus-4-7 | A | 11,957 | 8,277 | 69.2% | 2,097 | 12.2% |
| D | gemini-3.1-pro | A | 11,957 | 7,596 | 63.5% | 2,260 | 14.5% |
| D | gpt-5.2 | A | 11,957 | 5,821 | 48.7% | 3,448 | 23.3% |
| D | qwen-plus | A | 11,957 | 4,129 | 34.5% | 6,364 | 29.7% |
| C | goedel | B | 1,840 | 556 | 30.2% | 744 | 26.2% |
| C | herald | B | 1,840 | 230 | 12.5% | 1,215 | 53.2% |
| C | kimina | B | 1,840 | 246 | 13.4% | 1,100 | 45.5% |
| C | stepfun | B | 1,840 | 362 | 19.7% | 1,059 | 38.9% |

These figures summarize the original labels. No new model inference or Lean check of these translations took place. Steps from one problem are related. Comparisons across A and B mix a change in the perturbation mechanism with a change in the retained problems.

## Recheck

The [input manifest](inputs.json) and [GitHub manifest](github.json) give exact source revisions and hashes. [All 48 comparisons](metrics.csv) include the full published sample, exact inputs for each model, common exact inputs and the common set after removing unchanged edits. The [group table](by-group.csv) includes individual problem collections and step types. [Eligibility counts](eligibility-counts.csv), [step categories](topics.csv) and [text storage](storage.csv) cover the comparison filters. The storage numbers 13, 19 and 36 identify successive archive editions. Values count references to strings, which can recur.

Download the four original CSVs at the linked GitHub revision, including the full LFS objects. Run `python check_originals.py /path/to/csvs` from this folder with Python 3.10 or later. The [independent check](check_originals.py) reads only the original GitHub CSVs and local aggregate tables. It recalculates the counts and UFLB directly from the raw labels according to the [authors' scoring implementation](https://github.com/Ighina/FaithformBench/blob/fd90fe330bf423f6046af24435d44cf03a227584/src/veriform/evaluation/uflb.py). The separate data archive adds the reconstruction and per-record filtering tools. Every release is evaluation-only.
