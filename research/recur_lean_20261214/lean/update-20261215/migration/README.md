# Mathlib migration from Lean 3 to Lean 4

**Use the candidate subset to compare two versions of the same named result.** It contains 78,687 proposed pairs linked to both Hugging Face snapshots. A matching name cannot establish that the types, assumptions or proofs are equivalent. The remaining records include imports, absent names, alternatives and historical or generated evidence.

| Resource | Published table | Additional at v3-eol | Additional at 4.7.0 | Generated only | Unique total |
|---|---:|---:|---:|---:|---:|
| Declaration names | 130,784 | 700 | 3,854 | 5,721 | 141,059 |
| Imports | 3,019 | 278 | 228 | 3,224 | 6,749 |

A row in `alignments.parquet` is one distinct tuple of kind, old name and target name. Existence in several sources never increases that total. `role` gives the first applicable column from the left. `release_rank` recovers source order for Mathport's two JSON tables. Zero means absent from those tables. Each row has a domain and subdomain, derived primarily from the path of the Lean 4 module and then a linked source path. There are 22 domains and 1,092 combinations. `topics.csv` separates provenance and candidate split. `summary.csv` counts link states and kinds of name change.

The public materials include the [repository versions](github.csv), [dataset versions](huggingface.json), [published file hashes](source-maps.json), [topics](topics.csv), [link categories](summary.csv), [overlap counts](copy-split-audit.csv) and companion programs. The row tables, notices and individual markers are in the separate research edition. The programs use those extracted tables.

## Which subset should I choose?

The two published maps come from [Mathport](https://github.com/leanprover-community/mathport/tree/375a0a491c3179de17e4524875c69a7d92459588/Aligns). The [upstream README](https://github.com/leanprover-community/mathport/tree/375a0a491c3179de17e4524875c69a7d92459588) describes the end of Lean 3 support. Use `role = published` for the historical reference tables. The 130,784 declaration entries include 998 explicit `#noalign` markers presented as `[anonymous]` and one placeholder. Neither is a migration target.

The two earlier sources are the [Mathlib4 v3-eol tag](https://github.com/leanprover-community/mathlib4/tree/23c87df3dc33f21c40279c894022a37b71ffa918) and [v4.7.0](https://github.com/leanprover-community/mathlib4/tree/a45ae63747140c1b2cbad9d46f518015c047047a). The third is the [machine-generated port](https://github.com/leanprover-community/mathlib3port/tree/2836efbbb0a3c67ed0178272a08d7d1775a1778a). Its `Mathbin` paths are kept separate from actual `Mathlib` modules. A generated target is a lead that may be obsolete or incorrect. The four published names without a matching end-of-life directive are `_sorry_placeholder_`, `array`, `mk_array` and `nat.to_digits`.

Of the published declaration entries, 98,419 link to exactly one indexed declaration on each side, 31,356 are missing at least one name and 10 have ambiguous name matches. Spelling is exact, including case and namespaces. No fuzzy match was used. Cross-checks against the two source repositories located every path recorded in the HF declaration tables. The two HF snapshots use Mathlib3 at Lean 3.51.1 and a later Mathlib4 snapshot at Lean 4.31.0-rc1. The historical map belongs to an earlier Lean 4 era.

A candidate requires a published and end-of-life link, one-to-one use of the released target, a unique declaration name and valid source path on each side, lemma or theorem labels on both sides, a statement and body, and none of four marker words in the extracted text. Those words are `sorry`, `admit`, `sorryAx` and `axiom`. Names ending in the modification suffix `ₓ` are excluded. The filter does not run Lean or check mathematical equivalence.

## Split and reuse

| Split | Candidate pairs |
|---|---:|
| Training | 62,949 |
| Validation | 7,869 |
| Test | 7,869 |

The 2,671 old and 3,611 new source paths form a bipartite graph. Each pair connects two paths. Assigning all 2,297 connected components whole keeps a file from appearing in multiple candidate splits. Starting with the largest components, each component went to the split furthest below the 80%, 10%, 10% target in number of pairs. Ties use the component's lexical root and a fixed training, validation, test order. The largest component has 6,163 pairs. No candidate source path, exact name in its respective language or indexed row crosses splits. Shared dependencies, copied proofs, similar statements or exposure in other datasets are still possible. The `other` partition contains everything outside this candidate set.

## Target text overlap

For an evaluation that avoids common proof bodies crossing splits, use the exclusive screen. It keeps the original partition and removes every candidate whose normalized Lean 4 proof, statement or parsed goal is also present in a different candidate split. Apply it to all three splits. This stricter subset underrepresents short routine proofs. The fresh screen keeps training intact and excludes matches to training in each held-out split. Both require a parsed target. Neither screen removes repetitions confined to one split or checks overlap with unrelated datasets.

| Split | Full | Fresh against train | Exclusive to split |
|---|---:|---:|---:|
| Train | 62,949 | Use full | 52,891 |
| Validation | 7,869 | 6,502 | 6,475 |
| Test | 7,869 | 6,342 | 6,318 |

```sh
python reader.py --split test --screen exclusive --limit 5
python reader.py --split test --screen fresh --source3 Lean3.parquet --source4 Lean4.parquet --limit 5
```

Of 7,869 test targets, 1,498 have proof bodies also found in training. Three such overlaps have 70 or more non-whitespace characters. The 35 goal matches are all shorter than 70 characters. Four test targets match both goal and proof together on the same training record. A common short script can prove unrelated results. Target text overlap alone gives no evidence that statements or expected answers were leaked deliberately.

The independent question of how far one can get by copying the Lean 3 input has a different denominator. Verbatim copying recovers the Lean 4 proof field for 15,666 of 78,687 candidate pairs, the statement for 7,466 and both fields for 2,704. On the test set both fields match in 178 of 7,869 pairs. Equal strings can behave differently under imports, version changes and local notation.

Join `candidate-flags.csv` by `id`. Columns ending in `_copy` use unmodified fields. Those ending in `_copy_folded` first collapse runs of whitespace. Other comparisons use collapsed whitespace. The target `goal` is an approximation that removes the first token of the declaration statement when it looks like an ordinary name. This can merge distinct implicit contexts. `_long` uses the descriptive threshold of 70 non-whitespace characters. `_in_train` applies only to validation and test. `_other_split` checks both other partitions. The counts in `copy-split-audit.csv` include both per-domain and All rows. Do not add the All rows to domain counts. Run `python port_checks.py Lean3.parquet Lean4.parquet --out split-check` to regenerate both tables. The optional two-source verifier also regenerates and compares them.

## Read and verify

Extract the separate migration ZIP. Python 3.11+ and PyArrow are sufficient. The reader prints UTF-8 JSON Lines. Reading without external sources returns the alignment metadata. A full join needs the two existing archived source files specified in `huggingface.json`, either as individual Parquet files, local dataset folders or source ZIPs with a matching member. Supplying these files is optional. Original text stays in its existing archive.

```sh
python reader.py --split test --domain "Number theory" --limit 5
python reader.py --split all --limit 5
python verify.py --restore original-maps
python reader.py --source3 Lean3.parquet --source4 Lean4.parquet --split train --limit 10
python verify.py --source3 Lean3.parquet --source4 Lean4.parquet
```

The optional sources are [Lean3-Mathlib](https://huggingface.co/datasets/phanerozoic/Lean3-Mathlib/tree/437daf394fc1caa474f84bdc56ba5b807fa8c919) and [Lean4-Mathlib](https://huggingface.co/datasets/phanerozoic/Lean4-Mathlib/tree/f17915ed50d1bdeb2e12cf05e005f73a60e71bce). Both archived source ZIPs were read back. All 78,687 candidate pairs and their source positions passed a fresh join and overlap count. The reader checks file size, SHA-256 and indexed identities before returning any text. Row indices are one-based. Zero means no unique position.

`anchors.parquet` lists 281,433 line references. Join by `id` to the mapping, then by `edition` and `file` to `source-files.parquet`. Combine that path and one-based line with the commit in `github.csv`. The historical commit in import directives can predate the HF source commit. The scan masks nested block comments, line comments and strings. It includes 26 release directives broken across lines. Most apparent name alignments in the generated port are inside comments and are excluded. A path or directive is evidence of a text link only.

The verifier checks published map bytes, table ordering, unique tuples, source reference counts, topic totals, candidate splits and optional source joins. Restore writes the two original JSON files into a new directory. `eol`, `release` and `generated` count references in their respective editions. `targets` and `sources` count alternatives in the combined history. `release_sources` refers only to the published map. `change` labels the first matching textual edit rule. This edition is for historical study. Applying these names to modern Lean requires independent checking.
