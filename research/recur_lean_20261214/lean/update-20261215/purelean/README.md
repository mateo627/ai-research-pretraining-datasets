# PureLean v2 · source and overlap audit

**A model can see the same task in two different proof records.** An audit of [PureLean v2](https://huggingface.co/datasets/masstensor/PureLean-Corpus-v2/tree/c2e0075e5a77088dd561cf83a0c3403f7554cd58) found complete validation text in 3,497 candidate training records after whitespace removal. Another 13,962 retained training records share declaration goal text with a reserved problem. This latter screen can match common short types. Keep those cases out of training pending review.

## What the counts mean

The [21 source files](sources.csv) account for all 2,325,145 rows. The retained edition includes 551,836 rows. Exclusion counts are disjoint.

| Screen | Rows excluded |
| --- | ---: |
| Identical UTF-8 text or statement concatenated with proof | 931,986 |
| Formatting or limited preamble variants of one declaration | 127,725 |
| Full validation content in a candidate training record | 3,497 |
| Matching proof with a changed declaration name | 1,223 |
| Single-proof text found in an earlier field | 5,796 |
| Declaration reconstructed from archived source fields | 703,019 |
| Additional variants of a single proof after normalizing comments and assignment spelling | 63 |

The initial field comparison used 1,153,237 eligible field occurrences in 1,579 members of 254 earlier archives. Seventeen of these matches are validation examples. All 3,120 validation inputs were reserved. A whole-record hash alone missed these nested matches. The text rules can conflate different local assumptions. Older source coverage is incomplete and mathematical equivalence is untested.

**Reconstructing proofs materially changed the totals.** The previous extraction retained 1,254,918 rows. Rebuilding declarations from their component fields and normalizing them with [the second comparison rule](proof_key2.py) removed 703,019 additional archived matches and 63 further internal variants. The [16-file comparison](upstream.csv) examined 3,999,907 records in seven original releases. The 703,019 assigned matches include 577,581 in STP, 84,275 in Lean 4 Mathlib, 19,720 in DeepSeek-Prover-V1, 15,622 in Lean-workbook-proofs and 5,821 in NuminaMath-LEAN. All 815 Lean 3 Mathlib matches also occurred in Lean 4. No qualifying single proofs were isolated from the InternLM tactic field. Counts use the first matching file in table order. The [source checker](check_upstream.py) verifies assigned positions against local copies of the pinned data using the crosswalk in the separate edition.

A separate read-back used the earlier archived copies of all seven releases, including all 15 consecutive STP archive parts. Recombining those parts reproduced the recorded archive checksum. All 16 data files had the expected SHA-256. The checker reproduced the complete set of 703,019 assigned proof keys at their original row positions. Unassigned alternatives are outside that read-back test.

There are 1,246 validation rows with earlier proof matches. Of these, 1,229 were identified by the new comparison. Keep the earlier material out of training when using those problems for evaluation. Among remaining training rows, 51,435 share a target group with one of the omitted reconstructed proofs and are flagged for review. These flags can overlap with other signals.

The [selection breakdown](selections.csv) distinguishes 186,846 first unflagged goal groups, 247,872 alternatives, 35,401 contexts without a single goal key, 79,843 review rows and 1,874 reserved examples. The SFT selection has 166,068 first examples. The split hint uses 16 bytes of SHA-256 of whitespace-stripped binder and goal text without the declaration name. The heuristic can both split and join unrelated cases. Keep entire groups together when dividing the data.

## External and internal targets

The external comparison used 488 problems in [miniF2F Lean 4](https://github.com/yangky11/miniF2F-lean4/tree/5746b7d6c47855ce1294bed87329618ff7f1bc31) and 325 in [DeepSeek ProverBench](https://huggingface.co/datasets/deepseek-ai/DeepSeek-ProverBench/tree/3b9f067088e5e005fab91434ddc05a903e0a6252). Among 1,262,314 candidate training rows, no line-start theorem or lemma matched an external declaration name or complete normalized goal immediately after a name. Searching more broadly within documents identified 27 rows with an identifier and 15 containing goal text. Short identifiers and substrings are ambiguous.

For validation, 2,998 nonempty normalized targets were extracted from 3,000 statement pairs. The full-text check also included 120 long contexts. Among the 656,471 SFT candidates, 8,835 matched a validation target. Of these, 3,195 matched at least 70 non-whitespace characters. The respective counts fall to 7,372 and 2,795 after the additional exclusions. See [counts with denominators](overlap-summary.csv) and [review signals](flags.csv). Indicators can overlap. This independent text check uses a different procedure from the publisher's token audit.

## Scope

The [topic table](topics.csv) uses 48 topic combinations across 18 domains, including 35,330 unresolved records. [Classification code](classify.py) applies the same ordered text labels as the filtered edition. These are navigation aids. Statements, proofs, compiler compatibility and subject accuracy have no blanket guarantee.

The source lists nine upstream collections and CC BY-SA 4.0. Check all original terms before reuse. This repository includes summary evidence. The separate filtered edition contains the source notices, row index, data files and detailed usage instructions. To use its companion programs, extract its index folder, keep the seven data ZIPs and the source crosswalk ZIP together, then run `python verify.py /path/to/zips` or `python reader.py /path/to/zips --subset sft --limit 5` from the index folder with Python 3.11+, NumPy and PyArrow. The examples treat all Lean content as text.
