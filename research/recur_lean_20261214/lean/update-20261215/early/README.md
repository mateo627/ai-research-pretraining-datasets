# Early Lean names and revisions

This addition contains **3,974 new theorem name prompts**. Each prompt hides the local name and preserves the type signature with normalized whitespace. A second task links 729 distinct ordered pairs of new signatures for the same local name in consecutive revisions. The pairs reuse the prompt IDs. Count them separately.

| Task and first generation | Train | Validation | Test | Review | New | Other links |
|---|---:|---:|---:|---:|---:|---:|
| Names · 0.1 | 261 | 33 | 32 | 169 | 495 | 517 |
| Names · 0.2 | 1,898 | 237 | 237 | 1,107 | 3,479 | 7,945 |
| Changes · 0.1 | 60 | 5 | 5 | 53 | 123 | 175 |
| Changes · 0.2 | 308 | 19 | 18 | 261 | 606 | 2,329 |

**Start with the name task.** The 2,159 training prompts, 270 validation prompts and 269 test prompts come from groups that stay in a single active split. For greater separation from earlier naming datasets, add `--separate`. That leaves 932 training, 172 validation and 165 test prompts. The corresponding change subsets are small, with only 11 separate test pairs. Report counts alongside percentages.

The public review includes the [split counts](task-counts.csv), [topics](task-topics.csv), [review of the earlier selection](earlier-name-audit.csv), [text filters](extract.py) and portable verification code. The row tables and original archives are separate.

## Read and verify

Use the programs with the extracted tables in the separate early-history ZIP and use Python 3.11 or later from the extracted directory. No additional packages or network connection are needed for the default examples. Each reader command prints JSON Lines.

```sh
python reader.py name --generation 1 --split train --limit 5
python reader.py name --generation 2 --split test --separate --limit 5
python reader.py change --split validation --limit 5
python reader.py snapshot --generation 1 --at 2155 --limit 5
python verify.py
```

A snapshot lists **every selected source path** at one original first-parent index. Look up the available indices in `commits.csv`. Snapshot queries ignore the task split. Names and changes default to train. Choose a task with `--split all` to include review and reference rows. To filter the task results further, supply `--domain` or `--subdomain` with an exact label from `task-topics.csv`.

The 8,462 repeated signature IDs have no second prompt payload. For reference rows and the 2,504 changes that involve at least one reference, supply the unmodified archive 08 or the older historical source ZIP 81. Archive 99-ERA is optional for checking the earlier header selection. See `archive.json` and `reference.json` for exact names and SHA-256 hashes. Replace the example paths with the downloaded ZIP paths.

```sh
python reader.py change --split reference --names ../08-names.zip --limit 5
python reader.py name --split reference --source ../81-sources.zip --limit 5
python verify.py --source ../81-sources.zip --names ../08-names.zip --era ../99-ERA.zip
python safety.py ../08-names.zip > older-name-review.jsonl
```

## What changed in the earlier labels

The extended history associates an additional local name with **650 prompts from archive 08**, including 60 of its test items. That earlier prompt may be a valid signature for several names, even across distinct contexts. A second check asks whether the same edit family appeared in different active splits of the earlier archive. The two signals overlap. The combined conservative rule moves 799 previous training, 231 previous validation and 231 previous test assignments to review. `safety.py` reports the affected IDs, extra names, original split and suggested assignment. It preserves the earlier data. Use `--all` to include unaffected rows. The scan covers 8,462 earlier IDs, so an unflagged earlier row outside this set is unexamined.

## Sources and coverage

| Build in src/CMakeLists.txt | Eligible commits | Path appearances | Distinct Git blobs |
|---|---:|---:|---:|
| [0.1](https://github.com/leanprover/lean3/tree/982de5fd4b2f7047877426994e815849733085e4) | 2,134 | 225,288 | 1,707 |
| [0.2 and 0.2.0](https://github.com/leanprover/lean2/tree/8072fdf9a0b31abb9d43ab894d7a858639e20ed7) | 6,618 | 4,758,589 | 12,682 |

The first row represents the Lean 1 era, before a 1.0 label. The second comes from the Lean 2 repository. Commit order follows the first parent of each pinned endpoint. The branches overlap in calendar time. All 2,102 earlier 0.1 commits on the second history are already in the first history. An index counts the complete branch from one, including earlier commits outside a build selection.

Regular Git files ending in `.lean` or `.hlean` were enumerated by decoding Git trees. Replaying the independent Git file change log reproduced every path manifest. The two histories share 310 source blobs. All 14,079 distinct files were read from the previous 81 ZIP and checked against Git and SHA-256. This addition stores the positions and derived tasks only.

## Interpreting a record

- The extractor recognizes certain single-line introductions of theorems and lemmas with a balanced type and a proof assignment. It skips unsupported comments, names, strings, malformed types and simple name leaks. `extract.py` and `filters.json` describe the rules and rejection counts. A signature ID hashes the type and binders after removing whitespace, with SHA-256. Names, surrounding namespaces and declarations are omitted. Different environments can collide under this rule.
- `files.jsonl` lists source hashes and member names in archive 81. `intervals.jsonl` gives the 14,700 inclusive spans in which a file has unchanged bytes at a path. `positions.jsonl` contains 240,431 signature locations within those distinct files. A location can occur across many commits. Cross-table row pointers count from one. Source lines count from one. Offsets count Unicode code points from zero and end offsets are exclusive.
- A change requires a name unique within both file versions at the same path. Only adjacent commits with different signature hashes qualify. The 3,302 events collapse to 3,233 directed pairs. A local name can be reused for an unrelated result. The data cannot establish whether an edit is a correction or whether the proposition stayed the same.
- The grouping joins consecutive changes, identical signatures and repeated local names at the same path, including across gaps. Connected groups were assigned together to approximate 80%, 10%, 10% by the number of eligible names and changes per generation. `--separate` drops groups linked to earlier naming exercises. Exposure to the original raw source or unrelated datasets is still possible.
- Review covers names observed only in compiler tests, names with multiple candidate answers and signatures with no non-test file free of the textual markers sorry, admit or sorryAx. Review also covers changes with an ineligible endpoint or a selected test event. The marker test is file-wide. A compiler test can be intentionally invalid. The exercises have no general proof-validity guarantee.
- The first eligible generation owns each task ID. Within that generation a non-test path has priority. This edition uses nine domains and 29 domain/subdomain pairs for the additional prompts. `topics.py` applies path rules, which can miss the purpose of an individual declaration.

Read the license and notice alongside the source attribution. The portable checks inspect text and data structures. They do not invoke any Lean compiler.
