# Historical Lean 2 projects in homotopy type theory

Use the files to study how formal definitions and proofs changed. For instance, filter `topics.csv` for the Serre spectral sequence and exact couples. Find a file in `inventory.csv`, then follow its path through `intervals.jsonl`. Each interval gives the first and last revision indices, inclusive, for which a file had those exact bytes. Join on project and index in `revisions.csv` to find a commit. The `source` links in the inventory lead to the selected historical files on GitHub.

| Collection | Files added | Train | Validation | Test |
| --- | ---: | ---: | ---: | ---: |
| leansnippets | 222 | 178 | 22 | 22 |
| Spectral | 866 | 693 | 87 | 86 |
| Total | 1,088 | 871 | 109 | 108 |

The two primary project READMEs identify Lean 2. Their dated snapshots, copied under `attribution`, and the excerpts in `evidence.json` document this choice. Individual revisions can require different development builds or local changes. The files were checked as UTF-8 historical text. They were never compiled for this edition. The archive omits dependencies and earlier matches. Use the original repository at a suitable revision for compilation.

The materials here include [project and split counts](overview.csv), [source revisions](sources.csv), [topics](topics.csv) and [version excerpts](evidence.json). The original source files and full inventory stay in the separate distribution. The verification code is reproduced for review.

## Read or check the files

Extract the separate historical source ZIP into its own folder and run these commands from there with Python 3.10 or later. They need no packages or network connection.

```sh
python verify.py
python reader.py --group Spectral --split validation --limit 4
python reader.py --domain "Algebraic topology" --metadata
python reader.py --separate --unflagged --split test
python reader.py --metadata --all-links
```

The reader emits one UTF-8 JSON object per line. It checks the byte count and SHA-256 before returning any source text. The code reads the source as data. The verifier also checks the Git blob identifiers, locations, domain assignments and split reconstruction. Original paths can recur across snapshots. The archive stores each retained file once under `source` by Git blob ID. See `LICENSE.txt` and `NOTICE.txt` for credit and reuse.

## Selection and omissions

The six GitHub histories in `sources.csv` cover first-parent chains ending at their listed heads. Forks share history. Counting a file once per project, revision and path produces 50,616 appearances in 3,681 intervals. The inventory reduces those to 1,410 distinct Git blobs across all six. It assigns each blob to one occurrence, preferring a project license and then a primary repository. Counts in `overview.csv` follow that assignment. As a result they can differ from the per-repository totals in `sources.csv`.

* 301 matched earlier source indexes. One more reduced to the same text as an earlier match under ASCII whitespace folding. Another nine repeated a retained content key under the same rule. Folding can discard meaningful changes to strings or indentation. All retained files preserve their original bytes.
* Eleven had no established license at a matching revision or in the file header. Only metadata and source links appear here. Of the 1,088 files included, 1,053 have the project license at the selected commit and 35 have an explicit Apache 2.0 header.
* The four additional histories supplied no new eligible files. The sample covers `.hlean` files only. It makes no guarantee of complete coverage of Lean 2 or of semantic uniqueness.

## Before using a split

The path rules in `topics.py` assign five domains and 16 domain and subdomain pairs. A label describes a file's likely subject. The marker field flags 786 files containing at least one occurrence of `sorry`, `admit`, `axiom`, `constant` or `unsafe`, including in comments. Both false positives and missed unfinished proofs are possible.

A shared original path or whitespace-folded key links revisions into 158 components, including omitted records. Components stay together. The deterministic rule in `partition.py` targets 80/10/10 by project and tries to keep counts usable when filters are applied. The splits are for exploration. Neighboring modules can repeat declarations, and dates can overlap.

| Filter | Train | Validation | Test | Total |
| --- | ---: | ---: | ---: | ---: |
| `--separate` | 104 | 12 | 14 | 130 |
| `--unflagged` | 240 | 31 | 31 | 302 |
| Both | 52 | 5 | 6 | 63 |

Use `--separate` when combining this edition with the earlier sources. It excludes 958 files whose component includes an earlier match. `--unflagged` applies the marker filter. The six test files left after both filters are too few for a reliable generalization estimate.
