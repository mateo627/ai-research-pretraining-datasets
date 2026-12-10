# Public Lean theorem pools for F01 and F02-REC

**Research decision, 9 December 2026. Hold all seven raw pools for EI1-v2, EI2 and GRPO.** There are usable subsets, but the cached Workbook manifest already contains false targets, the STP release contains benchmark prompts, and NuminaMath-LEAN reproduces the informal statements of 729 FormalMATH problems. A successful Lean exit with a placeholder body clears only the statement-elaboration step. The release criteria in §5 apply to each proposed subset.

## 1. Findings that change the training decision

- **Workbook.** In the 317-row EI1-v2 cache snapshot, 59 targets (18.6%) match upstream `disproved` rows by **both** ID and statement. I checked the negations of two on Lean 4.34.1. That leaves at most 258 after the status filter, before the leakage, feasibility and proof checks. A separate public Workbook example, `lean_workbook_plus_17`, has inconsistent premises. §4 gives its independently replayed proof of `False`.
- **STP.** In the released statement-training prompts, 95 of 244 entries labeled **test in the pinned v2s file** (38.9%) occur with the same declaration name and whitespace-normalized header payload. The same 95 IDs are labeled **valid in the older DeepSeek copy**. The flip holds for all 488 IDs. Source IDs must cross version and split boundaries. There are also 21 ProofNet-Verified target IDs with a matching statement-prompt payload after removing the declaration name. These are textual exposures, even before comparing proof bodies.
- **Numina and FormalMATH.** Exactly 729/5,560 (13.1%) of FormalMATH-All target IDs match a complete informal problem in NuminaMath-LEAN under the narrow text rule below. Eight PutnamBench and one ProofNet-Verified ID also match. Assessing the remaining targets requires source and formal comparisons. A claim of disjointness based on different Lean declaration names would miss every one of these hits.
- **Local dev.** All 317 cached Workbook headers and all 327 allowed dev manifest types elaborated on the pinned stack. There were zero exact ordered-binder matches, and zero pairs that could match by reordering the leading binders under the structural rule in §3. The 96 selected IDs are included. This result is specific to those inputs and that rule. The 59 negative labels show why a leakage pass alone cannot qualify even this small cache.
- **Imported answers.** The Mathlib repository’s IMO archive has ten exact contest/year/problem IDs in common with v2s, including three in its labeled test split. Seven ProofNet-Verified problems also had an expression-equal imported Mathlib theorem in the public probe. A theorem extracted from Mathlib and re-presented under a fresh name with `import Mathlib` can also bring its original proof into scope. EI can reward lookup unless the verifier checks the actual premise environment and proof dependencies.

The work used CPU and in-memory public data reads. Local evidence came from the expressly named dev manifest, a training-target cache, evaluator/harvester source and the pinned public Lean/Mathlib installation. No protected split, pristine confirmation component, checkpoint or running training/evaluation job was used. No current F01 or F02-REC model yield was measured. Public data comparisons never included private text in a network request.

## 2. Leakage matrix and what its counts measure

The unit in each public column is a **distinct evaluation target ID**, so ten duplicate training rows still count once. `T` means a complete, case-sensitive informal-text match after Python `" ".join(s.split())`, minimum 40 Unicode characters. `H` means a matching formal header payload under the specified textual comparison. `I` means a matching source problem ID. `A` is the structural check in §3. A zero is an observed zero for that test only. A dash means the channel was unavailable or unmeasured.

| Published training pool or local slice | miniF2F-v2s, 488 | ProofNet-Verified, 367 | PutnamBench Lean, 672 | FormalMATH-All, 5,560 | Dev manifest, 327 (96 selected) |
|---|---:|---:|---:|---:|---|
| InternLM Workbook full JSON | T 1 | T 1 | T 0 | T 0 | D: 0 names / 0 literals for full pool. Local 317 slice A 0/327 and 0/96 |
| Goedel-Pset-v1, four shards | T 1 | T 1 | T 23 | T 9 | D: 0 names / 0 literals |
| NuminaMath-LEAN | T 0 | T 1 | T 8 | **T 729** | D: 0 names / 0 literals |
| Herald_statements | T 1 | T 1 | T 0 | T 0 | D: 0 names / 0 literals |
| Herald_proofs, theorem fields | T 0 | T 0 | T 0 | T 0 | 1 name flag, 0 type literals; see below |
| STP_Lean, seven shards | **H 95** in statement prompts. Any-tag declaration names hit 283 IDs | **H 21** after stripping names. Older valid lineage detailed below | 0 exact benchmark declaration names in prompts | 0 exact benchmark declaration names in prompts | D: 3 names / 0 literals |
| DeepSeek-Prover-V1 public JSONL | 0 declaration names | 0 declaration names | 0 declaration names | 0 declaration names | D: 0 names / 0 literals |
| Mathlib at target revision | **I 10** if the full repository includes `Archive/Imo` | **7/333** elaborated rows match an imported theorem type | 0/65 elaborated rows in probe | 0/89 elaborated rows in probe | 0/327 in the imported-theorem expression comparison below |

**D, full released fields against the authorized dev manifest.** All 327 dev declaration names (including the selected 96) were indexable. Of the closed dev type strings, 297/327 and 85/96 met the 40-character minimum. After whitespace collapse, search the entire public statement field (the full prompt for STP) for each eligible **complete type string** as a contiguous substring, and apply the declaration-name detector independently. No eligible dev type literal appeared in any of the six primary releases or the Herald proof-theorem fields. Workbook, Goedel, Numina, Herald statements and DeepSeek had zero dev declaration-name hits. STP prompts contained **three** distinct dev names and Herald proofs **one**, all outside the selected 96. These four signals counted per pool can reflect ubiquitous lemma names. The Herald record's header field reads `Unable to analyze`, and its stand-alone declaration has undeclared section variables with `autoImplicit false`; its name hit remains unresolved. Hold the implicated rows for premise/source reconstruction. These full-file literal scans do not replace the structural comparisons or rule out renamed dev content. No manifest type or identifier was sent outside the machine.

**Bounds.** For the exposure channel “complete matching informal text, matching header, or confirmed common source problem,” each measured positive is a lower bound on the number of exposed targets. In a cell with lower bound (L) and column size (E), the inclusive interval is `[L,E]`. For an unmeasured cell it is `[0,E]`, and `[0,96]` on the selected panel. These are logical bounds. The table gives exact counts for the narrow tests with known coverage. They do not upper-bound mathematical paraphrases, hints, indirect proofs, model pretraining or memorization. A matching informal text with an incorrect formalization still exposes the evaluation question. A matching declaration name by itself has a **zero** lower bound on same-problem exposure. A shared library definition by itself does not establish exposure to an answer. One cannot sum columns or counts from different match rules to obtain a union without the matched IDs.

**Public snapshot ledger.** Hashes identify dataset revisions, not individual rows. The target columns use both v2s splits, all verified ProofNet rows, the Putnam Lean file roster and FormalMATH-All. Lite is a subset and must inherit the All exclusions. The local evaluation wrapper’s mapping to a differently named split or subset must be checked by ID before projecting any of the public figures onto its score.

| Release component | Revision used | Audited unit |
|---|---|---|
| [miniF2F-v2s](https://github.com/roozbeh-mohit/miniF2F_v2/blob/905eca84f37cf38a49ec54f0f03e7bf99b510168/datasets/miniF2F_v2s.jsonl) | `905eca84f37cf38a49ec54f0f03e7bf99b510168` | 244 valid + 244 test by this file’s labels. Field `informal statement` contains a space. The simplified benchmark can incorporate the answer into the question. |
| [ProofNet-Verified](https://huggingface.co/datasets/marcusm117/ProofNet-Verified/tree/d59f3966bd42e3f019bf606a927821c11f221316) | `d59f3966bd42e3f019bf606a927821c11f221316` | 367 names and formal statements agree with the [authors’ latest JSONL](https://github.com/marcusm117/ProofNet-Verified/blob/57c4e00534b242138713909050dcaf2162e34c4b/data/proofnet-verified-latest.jsonl). No split field in the HF JSONL. Original ProofNet had 371 inputs. |
| [PutnamBench](https://github.com/trishullab/PutnamBench/tree/5fb50bbcdc24954889e571005dee91c199384360/lean4/src) | `5fb50bbcdc24954889e571005dee91c199384360` | 672 Lean file stems joined to 672 of 673 informal records. Use the Lean roster. Older reports use different denominators. Index the source year/slot and any separate answer definition. |
| [FormalMATH-All](https://huggingface.co/datasets/SphereLab/FormalMATH-All/tree/8eea2550f174ce8b95444334da18a7473c2d169c) | `8eea2550f174ce8b95444334da18a7473c2d169c` | 5,560 unique `theorem_names`. Matched `refined_statement`. There are 2,409 Numina-Olympiad, 1,210 Omni, 1,099 BlueMO, 371 AIME, 358 U-Math, 67 Hardmath, 46 DEMIMATH. Source table in the [FormalMATH paper](https://openreview.net/pdf?id=mGzeNcMGFu). |
| [Workbook](https://huggingface.co/datasets/internlm/Lean-Workbook/tree/2e066e310b2c6d2c27616927ae131f82901c8f1c) | `2e066e310b2c6d2c27616927ae131f82901c8f1c` | `lean_workbook.json` has 57,321 original + 82,893 Plus = 140,214 rows. Card spells the first number 57,231. `wkbk_1009.parquet` has 25,214 tactic rows for 13,517 IDs. |
| [Goedel-Pset-v1](https://huggingface.co/datasets/Goedel-LM/Goedel-Pset-v1/tree/79fc4fbe87b4c694a941bc63ad92dc38d39d41db) | `79fc4fbe87b4c694a941bc63ad92dc38d39d41db` | 1,732,594 statement rows. The solved set and final model’s training mixture have different denominators. |
| [NuminaMath-LEAN](https://huggingface.co/datasets/project-numina/NuminaMath-LEAN/tree/51fa67f1f647ae1ecd81eef9f19306aa8a7b3a94) | `51fa67f1f647ae1ecd81eef9f19306aa8a7b3a94` | 104,155 rows. The AI-MO URL redirects to project-numina. `formal_ground_truth`, `formal_proof` and RL telemetry are separate channels. |
| [Herald statements](https://huggingface.co/datasets/FrenzyMath/Herald_statements/tree/d8d849682ecfba92dda26026a97e10a662187f4c) | `d8d849682ecfba92dda26026a97e10a662187f4c` | 579,883 release rows. [Herald_proofs](https://huggingface.co/datasets/FrenzyMath/Herald_proofs/tree/2d31b459df74d730bff85682de237d894b4eecfa) contains 44,553 proof pairs. Its separate matrix row scans the theorem fields only. |
| [STP_Lean](https://huggingface.co/datasets/kfdong/STP_Lean/tree/30a52fa0b690a272c76ac42765345e64321d48d0) | `30a52fa0b690a272c76ac42765345e64321d48d0` | 1,738,754 weighted training examples. The authors are Dong and Ma. `FrenzyMath/STP` did not resolve publicly. [STP_Lean_0320](https://huggingface.co/datasets/kfdong/STP_Lean_0320) has 3,262,558 rows and requires its own audit. |
| [DeepSeek-Prover-V1](https://huggingface.co/datasets/deepseek-ai/DeepSeek-Prover-V1/tree/1ee889f608fb12ba3596757ee91a60acd663ea81) | `1ee889f608fb12ba3596757ee91a60acd663ea81` | 27,503 public JSONL rows. The [V1 paper](https://arxiv.org/abs/2405.14333) reports 8M synthetic examples in training. V1.5 benchmark files supply a historical crosswalk only. |
| [Mathlib](https://github.com/leanprover-community/mathlib4/tree/d13f23b723b8a846827a245b89c10fc7d3f11612) | `d13f23b723b8a846827a245b89c10fc7d3f11612` | Distinguish imported theorem constants, the `Mathlib/` source tree, and the complete checkout including `Archive/`. They expose different problems. |

### How to reproduce and interpret the joins

1. Build four inverted maps from normalized, full `informal statement`, `informal_stmt`, `informal_statement` and `refined_statement` respectively to **sets** of target IDs. Stream each release at its pinned revision. For Workbook use the full JSON’s `natural_language_statement`, for Goedel/Herald use `informal_statement`, for Numina use `problem`. Query exact keys of length ≥40, union the target IDs, retain source row IDs separately. For the separate Herald proof-pair table, scan `informal_theorem` and `formal_theorem`. The matching train-row counts across the four target maps were 2 Workbook, 84 Goedel, 784 Numina and 2 Herald. DeepSeek V1 has no corresponding informal problem field. Do not query third-party services with private manifests.
2. As a *diagnostic*, find ASCII identifiers following the tokens `theorem` or `lemma` using the regular expression `\b(?:theorem|lemma)\s+([A-Za-z_][A-Za-z0-9_'.]*)` in the formal statement field, or `prompt` for STP. It deliberately detects named declarations embedded in prompts. It misses renamed statements and can hit a name inside a comment or conjecture. This gave zero benchmark-name hits for the four T-scanned releases and DeepSeek. STP had 4,592 prompt rows with a benchmark name, spanning 192 v2s-test and 91 v2s-valid IDs. The 283 is an identifier signal, **not** a count of 283 matching theorems.
3. For the STP refinement, restrict to prompts tagged `['statement']`; extract the declaration name and binder/result text through the proof delimiter, collapse whitespace and compare the payload including punctuation. miniF2F gave 169 test-labeled v2s **names**, 168 matching **older** headers, 95 matching **v2s** headers. The 95 include the name and everything from after it to `:= by`; original imports, source helper context and final proof are outside the comparison. Conjecture prompts can reuse an existing name with different content. Against ProofNet, matching the first named declaration through its final `:=` found 39 distinct older valid entries. Comparing payloads after removing the name gave 21 current Verified targets. Of those 39 older entries, 37 also join to a Verified item on normalized informal text plus the old exercise suffix. The 37 measure problem provenance, the 21 measure header text, and their union cannot be inferred by addition. Generic names such as `exercise_1_13a` collide across books. The older 371 rows have 349 distinct name strings. [Original miniF2F port](https://github.com/deepseek-ai/DeepSeek-Prover-V1.5/blob/2c4ba91/datasets/minif2f.jsonl) · [original ProofNet port](https://github.com/deepseek-ai/DeepSeek-Prover-V1.5/blob/2c4ba91/datasets/proofnet.jsonl) · [STP training splits, §4](https://proceedings.mlr.press/v267/dong25h.html).
4. For Mathlib, join `Archive/Imo/ImoYYYYQk.lean` to `imo_YYYY_pk`. There are 54 matching-format archive filenames and ten overlapping IDs, seven v2s-valid and three v2s-test. For the distinct dev test, elaborate the 327 manifest types, bucket by Lean `Expr` hash/equality and scan all 542,546 imported `thmInfo` constants visible after `import Mathlib`. For a matching type, require the origin module to begin with the `Mathlib` name component. Zero dev IDs matched by this raw `Expr.eqv` rule. This scan does not normalize universe parameter names, unfold definitions, reorder binders, scan non-theorem constants or test source-family similarity. [Pinned IMO archive](https://github.com/leanprover-community/mathlib4/tree/d13f23b723b8a846827a245b89c10fc7d3f11612/Archive/Imo) · [Lean expression comparison](https://github.com/leanprover/lean4/blob/v4.34.1/src/Lean/Expr.lean).

**Library-answer probe on public targets.** From all 488 miniF2F and 367 Verified entries, and SHA-256-ID-ordered samples of 128 Putnam and 256 FormalMATH IDs, select standalone single declarations with explicit supported headers, no separate helper or in-type proof, and a removable final proof delimiter. Preserve supported namespace/scoped opens under `import Mathlib`, with finite options and `autoImplicit false`. Use a fresh name and discard every declaration with a row-local error. Compare the resulting type to imported `thmInfo` types with Lean `Expr.eqv`, then confirm the matched constant comes from a `Mathlib` module. This comparison ignores term-binder names and annotations and does not search by theorem name. The counts (sampled, eligible for elaboration, elaborated without errors, matched target IDs) were miniF2F **(488, 488, 479, 0)**, ProofNet **(367, 337, 333, 7)**, Putnam **(128, 65, 65, 0)** and FormalMATH **(256, 93, 89, 0)**. Each of the seven ProofNet matches is a possible exact library lookup under this environment; a human or model actually using that lookup was not measured. Counting every untested or failed target as possibly matching gives whole-roster bounds of **[0, 9], [7, 41], [0, 607], [0, 5471]** for this specific direct-type comparison. Definitional variants, source overlap and alternate imports exceed the scope of these bounds.

### Cross-corpus leakage outside identical theorem types

| Pair | Distinct shared full informal strings of ≥40 characters |
|---|---:|
| Workbook ∩ Herald | **87,493** |
| Goedel ∩ NuminaMath-LEAN | **16,845** |
| Goedel ∩ Workbook | 386 |
| Goedel ∩ Herald | 387 |
| NuminaMath-LEAN ∩ Workbook | 120 |
| NuminaMath-LEAN ∩ Herald | 120 |

These counts use SHA-256 of the UTF-8 normalized text above, deduplicated inside each release. The respective distinct-string counts are Workbook 87,493, Herald 492,465, Goedel 841,041 and Numina 103,491. **Every qualifying Workbook text occurs in the Herald statements release.** This is stronger evidence about the artifact’s contents than the description of Herald’s Mathlib informalization pipeline. It does not imply that all of their Lean translations coincide. Cap sampling weights after the cross-pool join. [Herald paper](https://proceedings.iclr.cc/paper_files/paper/2025/hash/8c2bb821410066459be64d03a4dc5719-Abstract-Conference.html) · [Goedel data construction](https://openreview.net/pdf/047be6bba4d4ce1c4aae8dfe2c987deef335ef45.pdf).

Workbook originates in contest-forum problems. Goedel translates Numina and separately uses Workbook and Mathlib in prover training. NuminaMath-LEAN draws on NuminaMath 1.5 and extra competition reference material. The Kimina paper reports 13-gram filtering and removing sources that overlapped its miniF2F test protocol. That finding has a specific benchmark version and pipeline. FormalMATH’s 2,409 Numina-Olympiad rows describe shared upstream provenance, **not** 2,409 matched rows with either Goedel or NuminaMath-LEAN. STP explicitly used Workbook, original miniF2F-valid and ProofNet-valid and distributed self-play conjectures and Mathlib examples. Original-valid exposure exists even where a later correction changes the proposition. DeepSeek’s V1 release names theorems `thm_i`, sharply limiting the name detector’s recall. Its paper describes simultaneous proving of statements and negations. [Workbook paper](https://papers.neurips.cc/paper_files/paper/2024/file/bf236666a2cc5f3ae05d2e08485efc4c-Paper-Datasets_and_Benchmarks_Track.pdf) · [Kimina paper, §3.1](https://arxiv.org/html/2504.11354v1) · [Numina card](https://huggingface.co/datasets/project-numina/NuminaMath-LEAN) · [STP release](https://huggingface.co/datasets/kfdong/STP_Lean) · [DeepSeek V1 paper](https://arxiv.org/html/2405.14333v1).

**Independent published lexical measurements.** Mathesis Appendix B, Tables 5–6, used normalized 50-character windows beginning at word boundaries. At ≥80% matched-window coverage, Goedel flagged 31/488 miniF2F and 41/661 PutnamBench targets, with 85 and 187 more in the 20–80% band. Workbook flagged 0/488 and 0/661 at ≥80%, with 2 and 1 in the intermediate band. These are different releases, denominators and lexical criteria. Windows can match at multiple corpus locations. Neither 31 nor 41 is a count of kernel-equal theorems. The direct full-string matches above should not be added to them. [Mathesis, Appendix B](https://openreview.net/pdf?id=CJdX82odge).
## 3. Decontamination on the target toolchain

### Local evidence and the defect in the current prefilter

The dev manifest SHA-256 is `d921b32ac5747accd8ec6bfde77f4133543e0573da2ddb230c42f6dfae9b674e`. Its reconciliation is 427 roster entries, 49 baseline solves, two baseline timeouts and 376 completed misses. Sixteen exclusions intersect the misses, leaving 360 provisional targets. Of these, 327 elaborated and 33 were quarantined. The 327 span 24 components and 202 source modules; the selected 96 span the same 24 components and 80 modules. All 327 stored canonical hashes are distinct. These hashes should be preserved as evidence of the original extractor; compare formats and environment fingerprints before using another extractor’s hashes. [Dev manifest](/mnt/rsi-lab/work/f02_rec_artifacts/f02_dev_preflight_manifest.json) · [preflight implementation](/mnt/rsi-lab/work/f02-rec-worktree/f02_recurrent/evaluator/preflight_roster.py:48).

The Workbook cache changed on disk during the audit. The first snapshot had 320 targets, SHA-256 `eaa5ecac3f609f23cdbe08d3cebd0e1a14095c8291ef9d142f178c9e9cd0d8c6`. The 317-target snapshot, SHA-256 `20140801cb8ecb4bcf46dfc1adc61d8ceafd310bd145f35d1d619d7e27e6e1ff`, records `vacuous_removed_count=3`. The label and removal count are producer metadata. All subsequent local type, polarity and premise-screen figures here use 317. The upstream parquet contains 18,985 proved and 6,229 disproved **steps**, or 10,434 proved and 3,083 disproved **distinct IDs**, with no conflicting status per ID in this artifact. All 317 matched exact ID and statement including conclusion, after dropping the terminal placeholder and collapsing whitespace. [Training cache, mutable path](/mnt/rsi-lab/work/f01_heavy_train/ei1_data_v2/preflighted_targets_cache.json) · [pinned upstream parquet listing](https://huggingface.co/datasets/internlm/Lean-Workbook/tree/2e066e310b2c6d2c27616927ae131f82901c8f1c).

The producer matches a regex beginning at the **first colon**. On `theorem t (x : ℕ) (h : x = 1) : x ≤ 2 := by`, its extracted text starts with `ℕ) (h ...`. A manifest may instead contain the closed expression `∀ (x : Nat), x = 1 → x ≤ 2`. Renaming only `x` to `n` changes the whitespace key again. A genuine failure mode survives even if both strings use precisely the same spacing. The producer silently skips unavailable comparison files, considers two named external files, restricts length, shuffles a prefix of up to 700 candidates and compiles with a placeholder body. The harvest cache-load branch takes cached rows without reproducing the current target-intersection checks on those rows. Separately, the F02 verifier performs a real kernel definitional-equality test, but also hashes string renderings for replay receipts. A receipt digest and a cross-corpus alpha key serve different purposes. [Workbook prefilter](/mnt/rsi-lab/work/f01_heavy_train/preflight_ei1_lean_workbook_cpu.py:31) · [cache-loading code](/mnt/rsi-lab/work/f01_heavy_train/run_f01_ei1_harvest_v2.py:348) · [F02 verifier](/mnt/rsi-lab/work/f02-rec-worktree/f02_recurrent/evaluator/lean_verifier.py:153).

### Protocol

Use three dispositions throughout: retained, excluded with evidence, or quarantined for missing evidence. The checks apply before deduplication at train sampling time and on each incremental EI generation. Preserve all origins of a deduplicated item, since a clean-looking copy can have an excluded parent.

1. **Freeze the comparison universe.** Identify pool/config/shards/split, file hashes, row ID, licence text, parent problem ID, source document and version, historical benchmark aliases, import/header and minimal helper set. Record every output channel that might be used for training or retrieval, including natural-language questions, gold answers, source proofs, tactic-state traces, failed attempts, feedback, conjecture seed/context, replay data and few-shot examples. Treat alternate solutions, translations, fixes, and answer variants of one problem as one family. Maintain mappings for contest/year/round/problem and textbook/edition/chapter/exercise/subpart. Use an actual-ID crosswalk for v2s labels. Bind all caches, including negative decisions, to this roster and to the gate version.
2. **Elaborate one declaration under a controlled context.** Use the Lean command parser to identify declarations, binders, proof delimiter, scopes and helpers. Protect quoted strings, nested comments, notation, grouped and anonymous binders, universe levels and let expressions. Reconstruct the original proposition using a trusted driver, in a fresh section and with `autoImplicit false`; recover legitimate implicit or section parameters explicitly. Refuse ambiguous extra commands, unverified local helpers and holes in types. In a separate hash-only process a trusted dummy declaration can expose its closed `ConstantInfo.type`; its stub and any placeholder must never be available to proof search, the vacuity oracle, or replay. Elaborate the dev type strings independently. Version the normalized preamble. A parse/elaboration error is a missing comparison, never a successful miss.
3. **Exact structural pass.** Serialize the closed Lean expression as the tagged tree in Appendix A. Erase term-binder names and metadata. Bound-variable occurrences are de Bruijn indices. Keep constructors, constant name components, ordered arguments including instances and implicit arguments, projections, binder kinds, all literals and universe-level operations. Rename universe parameters by first occurrence with repetition preserved. Ignore the nonsemantic let implementation hint. Reject unresolved variables. Use UTF-8 compact JSON and SHA-256 with a schema/domain prefix; compare canonical bytes on every hash hit. Store the environment fingerprint next to the key and require it to match before comparing. The built-in 64-bit `Expr.hash` is suitable for a local bucket; it is insufficient as a portable identity. A truly identical closed tree proves syntactic identity modulo these erasures. Definitional equality also identifies reductions that this tree preserves.
4. **Telescope order.** Changing `∀ (a : Nat) (b : Int), (a : Int) = b` to `∀ (j : Int) (i : Nat), (i : Int) = j` permutes independent binders. This exceeds ordinary alpha-renaming. Build the dependency DAG from references in each binder domain, including instance and proof dependencies. Enumerate legal topological orders, rebase de Bruijn indices in each domain **and** the body, then take the lexicographically least canonical bytes. Keep inner lambda/Pi/let bindings capture-free. This yields exact equality modulo renaming and permutation of the *leading* telescope under this representation. It gives a reversible argument permutation between the two propositions, not necessarily kernel definitional equality of their original function types. Never sort argument names or commute the operands of an arbitrary operation. `(n : Nat) (v : Fin n)` cannot be swapped. The cap in Appendix A produces an unresolved decision if exhaustive comparison is required. A useful necessary prefilter is the multiset of (binder kind, domain tree) plus the result tree, replacing every reference to a leading telescope slot by one marker, preserving inner indices and erasing all universe parameter names. A differing prefilter key excludes a match under this rule. On 317 × 327 = 103,659 pairs there were **zero shared prefilter buckets**. The positive reorder and rename controls and a changed-relation negative control all behaved as specified. A secondary search may also ignore binder visibility, inline selected reducible abbreviations or normalize safe beta/iota/zeta reductions. Treat hits from that broader search as candidates for checked comparison.
5. **Overlapping fragments and paraphrases.** Build deterministic inverted indices of distinct contiguous token 5- and 13-grams for each eval problem, per channel. For Lean surface tokens, traverse the parsed syntax leaves in source order using token spans, omit trivia, header boilerplate and the declaration name, retain operators, numerals and string literals. Generate separate grams over the elaborated type: preorder node tokens, one token per qualified constant with universe vector, one per variable with index, one per literal with kind/value, one per operator/binder node with kind. This avoids counting a long constant name’s internal JSON tags as mathematical similarity. For informal text use a conservative case-preserving stream and a retrieval-only NFKC/casefold stream, splitting words, numbers, TeX control tokens and individual operators. Compare standalone problem/solution regions to both named fields and embedded prompt/response regions. Lengths and positions belong to the same **pair of regions**. Never assemble a single near-duplicate from common windows across unrelated rows.
6. **Decision rule for approximate matches.** For sets of grams (A,B), record Jaccard `|A∩B|/|A∪B|` and symmetric containment `|A∩B|/min(|A|,|B|)`, plus both directional coverages. Proposed review triggers are any shared 13-gram, or at least three distinct shared 5-grams with containment ≥0.50 or Jaccard ≥0.30. For 1–4 token statements compare the whole sequence and its structural/formal keys. For 5–12 tokens also trigger review on a single shared 5-gram and containment ≥0.80. Index names, source IDs, short formulas and exact bytes independently of these thresholds. Always scan both proofs and prompts, including substrings of long contexts. Use postings with full verification of grams; optional MinHash/LSH/embedding search **adds** candidates. Removing common grams for speed may affect ranking only if another complete index implements the stated triggers. For a minimal informative-text tokenizer in Python, use `re.findall(r"\\[A-Za-z]+|[^\W\d_]+|\d+|[^\w\s]|_", s, re.UNICODE)` and disclose its limitations on TeX/macros. Keep old and corrected language separate. Try source-ID lookup, retrieval by constants/domain, and human mathematical comparison for changed hypotheses, negation, algebraic paraphrases and translated exercises. A numeric or sign change should yield a different exact key even when it deserves family quarantine.
7. **Adjudication.** Exact keys or verified source-problem identity with held-out data exclude the entire training family, including generated descendants and retrieval material. Confirm a definitional candidate in the fixed environment with aligned universe parameters and `Lean.Kernel.isDefEq`. For reordered binders, retain the permutation and check transport in both directions. For genuine reformulations require substantive source identity or a reviewed correspondence of assumptions, conclusion and answer; a bare proof of `P ↔ Q` between two independently provable closed theorems does **not** establish that they are the same problem. Keep generic shared library definitions out of family edges. Unresolved plausible matches remain quarantined. Record raw pair scores, source IDs and the reason for every adjudicated edge. If a necessary protected comparison lacks an approved pre-existing fingerprint/owner receipt or a certified source boundary, record coverage as unknown and hold that pool. The trainer needs a signed disposition or opaque training-family exclusion set, never protected content or confirmation scores.

**Bounded verification of the full protocol.** The artifact includes executable low-level matching and probe code plus the admission design. The bounded tests above exercised those primitives. The full n-gram index, human semantic adjudication, two-replay gate for every corpus proof and model-specific yield pilots were not run across all seven pools.

**Scope of “zero.”** Header self-occurrence in public data and later training exposure can be measured. A clean-family decision for the proposed EI increment does not reconstruct the base model’s pretraining history. Report prior exposure, incremental exposure and unseen-component performance separately. A benchmark with known training-family collisions can still measure a disclosed engineering task; use a separately frozen clean slice for generalization claims.

## 4. Lean 4.9–4.15 artifacts on 4.34.1

The local executable reports Lean 4.34.1, commit `5045d0056413266e57c625dcd7c365b10e377c52`. SHA-256 values were checked directly for the binary (`e8baaa71855a616dc351028f3ad2200051b0671f423a1696a100e809302d5550`), Lake manifest (`614bf473650976788a1d32be5d18cfe0b018a6d19b553a907e720fd53b2841d0`), Mathlib root olean (`065be85a86482547d3349f913e9aedc228bd81c651937d0a7e0550a112ef94fc`) and Fin.Tuple.Basic olean (`3401cd026447514de8b674e9fde2d1f5d88e50a78ea7a763f398ad923f4bfbb2`). Mathlib revision is in §2. The cache manifest pins Aesop `355695d523e41d0554926416cba2a2b3544fbbc9`. The real source range extends down to Workbook’s **4.8.0-rc1**. Herald declares 4.11.0 and NuminaMath-LEAN declares Mathlib 4.15.0. Preserve unknown source toolchains as unknown. Lean 4.34.0 and 4.34.1 contain kernel/runtime correctness fixes; matching the exact patch version matters. [Local Lake manifest](/mnt/rsi-lab/cache/oai_kernel_v4341/lake-manifest.json) · [Workbook card](https://huggingface.co/datasets/internlm/Lean-Workbook/blob/2e066e310b2c6d2c27616927ae131f82901c8f1c/README.md) · [Lean 4.34.1 release](https://lean-lang.org/doc/reference/latest/releases/v4.34.1/) · [4.34.0 release](https://lean-lang.org/doc/reference/latest/releases/v4.34.0/).

| Trap | Evidence or target-version behavior | Consequence for porting/admission |
|---|---|---|
| Mathlib module moves | `import Mathlib` itself still works. `Mathlib.Data.Nat.Prime` exists in 4.9 and fails with a missing olean here. `Mathlib.Data.Nat.Prime.Basic` provides `Nat.Prime`. `Mathlib.Data.Real.Sqrt` still loads with a deprecation warning pointing to `Mathlib.Analysis.Real.Sqrt`. | Distinguish missing import, compatibility shim and missing theorem. Repair individual imports by dependency. Broadening an import may change instances and may import the answer. [Old Nat module](https://github.com/leanprover-community/mathlib4/blob/v4.9.0/Mathlib/Data/Nat/Prime.lean) · [current Real shim](https://github.com/leanprover-community/mathlib4/blob/v4.34.1/Mathlib/Data/Real/Sqrt.lean) |
| Big operators and opens | On 4.34.1 the corpus header `open BigOperators Real Nat Topology Rat` was accepted. In the same context `∑ i in Finset.range 5, i` failed at `in`; `∑ i ∈ Finset.range 5, i` elaborated to a Nat sum. The historical change includes products. | Use scoped notation where appropriate, preserve real namespace opens needed for unqualified names, and migrate sum/product binder syntax in parsed positions. Replacing all occurrences of `in` in a file damages other constructs. [Mathlib notation change](https://github.com/leanprover-community/mathlib4/pull/6795) |
| A Real lemma keeps its name but changes orientation | In 4.9 `Real.sqrt_eq_iff_mul_self_eq` gives the square product equal to the radicand. On the pin it gives the radicand equal to the square product. Old `Real.sqrt_eq_iff_sq_eq` failed as unknown; current `Real.sqrt_eq_iff_eq_sq` requires both nonnegativity hypotheses and has the latter orientation. | Read the entire lemma type. Port an `rw`, `exact` or `.mp` with the correct orientation. Preserve domain conditions. In particular `Real.sqrt (x^2)` simplifies to `|x|` without a sign assumption. [4.9 source](https://github.com/leanprover-community/mathlib4/blob/v4.9.0/Mathlib/Data/Real/Sqrt.lean) · [4.34.1 source](https://github.com/leanprover-community/mathlib4/blob/v4.34.1/Mathlib/Analysis/Real/Sqrt.lean) |
| Nat alias lifetime and overloaded arithmetic | 4.34.0 renames `Nat.div_eq` and `Nat.mod_eq` to the `_ite` names. Both `Nat.div_eq` and `Nat.div_eq_ite` still resolved on this pin. Opening `Nat` or `Real` affects name resolution, not the intended carrier. | Qualify constants; inspect inserted casts, division, truncated subtraction, powers, and typeclass instances. `(1/3 : Nat)` is zero while `(1/3 : ℝ)` is not. Elaboration of a changed type is a new row until reviewed. [Lean rename](https://lean-lang.org/doc/reference/latest/releases/v4.34.0/) |
| Tactic progress vs completed proof | On this pin a `simp_arith` use produced an error with replacements including `simp +arith`. The 4.19 release changed `omega` auxiliary proof generation and added cutsat cases that `grind` can solve. On the pin `grind` closed incompatible Nat bounds; `omega` failed on incompatible linear Real bounds where `linarith` closed the goal. `aesop` closed a direct `P, ¬P` example. | Separate statement drift from proof-script drift. Simp lemmas, Aesop rule sets, priorities, `grind` patterns, arithmetic preprocessing, proof shape and cost all depend on the imports/pin. Use independent bounded strategies. A tactic that makes progress can leave goals. `solve | tactic` enforces closure; replay a completed declaration. [4.19 release notes](https://lean-lang.org/doc/reference/latest/releases/v4.19.0/) · [Aesop rules](https://github.com/leanprover-community/aesop/blob/355695d523e41d0554926416cba2a2b3544fbbc9/README.md) |
| Headers, helpers and old traces | Rows can contain `import Aesop`, scoped notation, section variables, local definitions, multiple declarations or `set_option maxHeartbeats 0`. A legacy state string can print `false = true` through a Bool-to-Prop coercion. Putnam answer placeholders and some Numina auxiliary lemmas can contain holes independently of the final proof. | Use a fixed wall/heartbeat limit. Parse the command and helper dependency graph, check every reachable type and value, keep required definitions with provenance, and quarantine missing/incompatible helpers. An added typeclass, `Nonempty` assumption, answer or hypothesis changes the problem. Verify supplied tactic traces end to end on the same initial state. |
| Standard and additional axioms | The standard allowance here is the subset of `{propext, Classical.choice, Quot.sound}`. `classical` selects classical instances; a proof may then use standard choice. On 4.34.1 the test `2+2=4` by `decide` had no axioms; by `native_decide` it depended on a declaration-specific `…_native.native_decide.ax_1_1`. | Inspect transitive `Lean.collectAxioms` on the actual declaration and its dependencies. Reject any other axiom, including `sorryAx`, generated native axioms, older compiler-trust axioms, and imported assumptions. An explicit `axiom` hidden behind an ordinary lemma still fails. A token blacklist misses aliases and indirect dependencies. [Lean axiom reference](https://lean-lang.org/doc/reference/latest/Axioms/) · [native tactic change](https://github.com/leanprover/lean4/pull/12217) |

**Migration policy.** Classify each row as unchanged, syntax/import port, proof-only port, reviewed semantic revision, or unresolved. Keep the original text, source environment, change and signature. For a simple port, require a common-environment elaboration/typed translation of the original and the port, with kernel-checked correspondence or explicit review of removed/renamed constants. Cross-version hashes from different libraries cannot establish preservation by themselves. Check binder arity, quantifier scope, all carrier types, assumptions, numerator/denominator side conditions, and the conclusion against the informal problem. Regenerate proof traces only after the statement identity is fixed. Headers that need an unknown global instance or a synthesized “helpful” premise remain quarantined.
### Premise feasibility, refutation and triviality are different tests

For a target `T = ∀ Γ, C`, where Γ includes the actual data, typeclass instances and premise proofs, admit three different certificates:

| Certificate accepted by the kernel under the axiom/dependency policy | Meaning | Disposition |
|---|---|---|
| `∀ Γ, False` | No joint assignment satisfies the designated premises. From such a context Lean can prove any conclusion. | Exclude from ordinary EI/GRPO. Preserve an intentional impossibility theorem only in a separately reviewed task class. |
| `¬ T`, including a checked concrete counterexample | The stated theorem is false. Trying to prove a negation with all parameters left universally quantified tests a different property. | Exclude the original and its positive replay traces. Preserve status and evidence. |
| A joint dependent witness for Γ, equivalently a proof of `∃ Γ, True` with the original dependencies | At least one admissible assignment exists at the specified universes. | Clears this premise-feasibility obligation. The conclusion may still be false, trivial or mistranslated. |
| `C` closes by `assumption` or definitional reflexivity | Answer copied into a premise, tautological translation, or deliberately elementary problem. | Tag separately; exclude copied answers and tautological autoformalizations from the proposed difficulty pool. |

**An observed Workbook contradiction.** The informal problem for `lean_workbook_plus_17` gives positive reals with fourth powers summing to one. The formalizer adds a product-equals-one hypothesis. Each variable is strictly less than one, so their product is also strictly less than one. The certificate below checks on the target pin using only the three allowed axioms. The original conclusion does not occur in the certificate. This witness is from the public upstream artifact, not a claim that row 17 is present in the 317 cache. [Public Workbook record](https://huggingface.co/datasets/internlm/Lean-Workbook/viewer/default/train).

```lean
import Mathlib
open Real Nat BigOperators
set_option autoImplicit false
theorem workbook17_empty (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c)
    (hp : a*b*c = 1) (hs : a^4+b^4+c^4 = 1) : False := by
  have bound (x y z : ℝ) (hy : 0 < y) (hz : 0 < z)
      (h : x^4 + y^4 + z^4 = 1) : x < 1 := by
    by_contra! h'
    have hpow : 1 ≤ x^4 := one_le_pow₀ h'
    linarith [pow_pos hy 4, pow_pos hz 4]
  have A := bound a b c hb hc hs
  have B := bound b a c ha hc (by linarith)
  have C := bound c a b ha hb (by linarith)
  have AB : a*b < 1 := by nlinarith [mul_pos (sub_pos.mpr A) hb]
  nlinarith [mul_pos (sub_pos.mpr AB) hc]
#print axioms workbook17_empty
theorem workbook676_refuted : ¬ (¬ (0 : ℝ) / 0 = 0) := by simp
#print axioms workbook676_refuted
theorem workbook606_refuted : ¬ (∀ c : ℝ, c^3 ≤ 2*c^2) := by
  intro h
  have hh := h 3
  norm_num at hh
#print axioms workbook606_refuted
```

The latter two declarations refute targets **in the 317-row cache**. The first uses Lean’s totalized real division with zero denominator. The second uses the witness 3. This yields a kernel-certified lower bound of 2/317 false statements and a separate upstream-label count of 59/317. The STP authors’ manual review of 20 *unproved* Workbook statements found 13 judged unprovable. Sampling that residual set cannot estimate a rate for the full release. [STP paper, §4 and Appendix B](https://proceedings.mlr.press/v267/dong25h.html).

**Automated screen.** Determine the designated premise boundary from the parsed original declaration and a versioned problem schema. Expand grouped source binders and include generated parameters only after verification. Try both the declaration parameters and explicit leading `∀`/implication premises inside the result. Inspect the surface proposition to preserve intentional conclusions such as `¬ P`, `P → False`, or “there exists no solution.” For the latter, run the pre-conclusion probe and classify the negative goal independently. If a translated result uses a leading `let`, zeta-reduce that let in the trusted term and recover its intended boundary. Record ambiguous boundaries for review. In particular, introducing a proof of `P` while proving `¬P` and deriving `False` is an ordinary proof of the conclusion. It does not show the original assumptions were inconsistent. If a premise says `h : ¬P`, keep that hypothesis in Γ.

Use the Appendix B term elaborator to **construct a new type** from exactly the first `k` binders. It retains dependent binder domains and discards the original conclusion. The statement under test and its answer cannot be present as assumed constants. For each accepted boundary, generate a fresh proof attempt with `intros` on this new type. Run each of the following branches separately so a stuck branch cannot hide later tests. Suggested budgets per branch are 30,000 heartbeats, one worker thread, 5 s CPU after imports and 15 s wall for the attempt after worker readiness; allow the separately pinned worker startup budget. A timeout, checker crash or premature tactic “success” is a distinct outcome. A fresh worker or restored identical starting state is required for every branch.

```lean
-- Each line after intros is a separate proposed terminal tactic.
first | assumption | contradiction
solve | simp_all
solve | norm_num at *
solve | omega
solve | linarith
solve | nlinarith
solve | aesop
solve | grind
```

For the `False` goal, add a second pass starting with decomposition of conjunctions, existential hypotheses and constructors (`rcases`/constructor cases with all branches retained), then simplification and the relevant arithmetic tactic. Try explicit witnesses/instantiations for quantified hypotheses on a fixed, logged schedule. For a finite or suitably bounded domain, enumerate assignments or use a solver to *suggest* witnesses, and recheck them in Lean. Independently generate `¬ T` and search it, including small Nat/Int/rational counterexamples, bad zero/sign/denominator cases and curated counterexamples for polynomials. Run cheap `rfl`, `assumption` and source-answer checks on the unmodified positive proposition. A derived `False` is actionable only after independent fresh replay, correct binding, complete proof and the same dependency/axiom checks as a reward.

A narrower diagnostic was actually run on all 317 cached headers. It replaced just the result after the **explicit header binders** by `False`, and tried assumption, contradiction, `simp_all`, `omega`, `linarith`, `norm_num at *` and `nlinarith` in order with a shared 30,000-heartbeat declaration cap. It obtained zero allowed-axiom contradiction certificates across 317 axiom reports. Failure placeholders were diagnostic sentinels and never counted as certificates. This test misses nested result premises and stronger nonlinear arguments. Its zero is consistent with the two checked *refutations*, which are a different test.

**Completeness boundary.** There is no total decision procedure for the satisfiability of arbitrary Lean hypotheses. In the proposed high-assurance autoformalized pool, `no contradiction found` is a search result. It does not clear feasibility on its own. For final admission, construct a checked joint witness for nontrivial premises, or supply an equivalent kernel-checked nonemptiness certificate for the dependent context. Build nested `Exists` over the real telescope or a dependent assignment structure and use `Nonempty` of that structure. Earlier variables must be substituted into all later domains, including instance arguments. A single instantiated example suffices for joint nonemptiness at fixed universes; it need not imply feasibility for every value of a free external parameter. If the task requires that stronger interpretation, quantify over those designated parameters *before* asking for witnesses. Review polymorphic or abstract contexts where the intended parameter/assumption distinction changes this obligation. A premise-free closed proposition has an immediate empty-context witness. An incomplete witness, model-generated “looks consistent” judgment, or failure of all tactics leaves a row in the research queue. Genuine proofs by contradiction remain admissible: the proof checker inspects the designated *original premises*, not the spelling `exfalso` or a local use of `False.elim` in a sound proof.

## 5. Formal admission gate

The following thresholds are **proposed operating choices** for a new pool release. The measured counts above and the existing F02 double-replay requirement are separate. Pool release means “eligible to use at the stated stage and with the stated verifier.” These criteria do not authorize a training run.

| Gate | Release condition | Failure handling |
|---|---|---|
| G0. Identity and rights | 100% of rows offered to the trainer resolve to an immutable shard/row, declared field semantics, allowed use, source family, environment and parent ledger. Record licence of the artifact and material inherited from upstream. Check the actual release licence file, e.g. Goedel has an explicit MIT file; DeepSeek declares a custom licence. | Omit untraceable/incompatible rows. Hold an undelimited mixture. Do not equate public availability with training rights. [Goedel licence](https://huggingface.co/datasets/Goedel-LM/Goedel-Pset-v1/blob/79fc4fbe87b4c694a941bc63ad92dc38d39d41db/LICENSE) · [DeepSeek release](https://huggingface.co/datasets/deepseek-ai/DeepSeek-Prover-V1) |
| G1. Disjoint families | For every admitted row and every held-out family, all required comparison channels have a completion receipt, all exact/source-family hits are excluded, and all approximate flags are adjudicated. Rebuild splits after unioning confirmed family links. Verify zero retained cross-split family edges, including helper/proof/retrieval/replay paths. | Exclude the whole exposed family. Missing coverage, stale caches or unresolved protected comparisons hold the affected release. Do not move an exposed dev/eval item into training merely to silence a collision. |
| G2. Statement and semantics | The frozen target elaborates to a closed proposition with its intended telescope and no unresolved type/level metavariables, holes, smuggled assumptions or forbidden dependencies. Preserve its canonical bytes. Require clean status across all rows for the source ID, successful §4 checks, explicit feasibility evidence for autoformalized premises, and an identified policy for trivial statements. Evaluate translation fidelity as below. | Quarantine source-negative/disputed, unfaithful, copied-answer, impossible-context and refuted families. An incorrect conclusion cannot be silently edited in place. A corrected revision gets a new ID and retains its ancestry. |
| G3. Available premises | Freeze an import/helper closure for the theorem. For Mathlib-derived training, reconstruct the source prefix *before* the original declaration, or use a checked environment excluding the target and its answer-equivalent declarations. Account for indirect imports, aliases, simplifier sets and tactic retrieval. Restrict proof dependencies transitively to approved premises. | A proof citing the already-imported original or alias receives no reward. If the actual environment cannot enforce the premise policy or inspect the evidence, withhold the row. Preserve normal approved library arithmetic and domain lemmas. |
| G4. Proof/reward integrity | Trusted code owns the declaration name, type, imports, options and schema. Parse a proof term/body only. Use bounded, isolated, offline verifier workers and allowlisted elaboration features; restrict user-controlled tactics/commands and file/environment access. Infer the completed type, require kernel definitional equality to the frozen target, and check the term and its reachable helpers. Require `collectAxioms ⊆ {propext, Classical.choice, Quot.sound}`, no holes/unsafe assumptions or forbidden proof dependencies. Two fresh replays with the same pins, budgets and target must agree on the verified type, proof evidence, dependencies and axioms. Traverse types **and values** of constants through aliases/auxiliaries with a visited set. If imported opaque theorem bodies are unavailable to this check, use a hashed dependency manifest from their trusted build or a restricted prefix with verified closure. | Any unknown axiom, `sorryAx`, generated native axiom, missing evidence, target-type drift, altered answer or failed replay invalidates the proof. A recurrent infrastructure/replay discrepancy holds the pool pending cause. A candidate timeout under a healthy verifier is an unsolved attempt. |
| G5. Immutable release | Record exact retained/excluded IDs, family sizes and reasons, stage counts, index version, policy/environment hash, clean yield and source-stratified audits. Hash the release and the baseline/exposure ledger. Train only from those IDs. A new source revision or changed gate invalidates old approvals for affected records. | A summary count such as “0 dev overlap,” a cached filename or a proof-rate improvement is insufficient to reconstruct admission. |

The allowed three axioms must be named trusted declarations of the pinned environment. A textual `#print axioms` line alone cannot authenticate a candidate-produced log. Read the actual constant and structured result in a trusted process. Pay particular attention to target proofs in few-shot prompts, answer definitions in Putnam, textbook helpers, copied theorem names and proofs attached to a *negation* in Workbook. For polarity, reconstruct the actual proposition the trace proves. Independently check the original target before any positive label. For a `with_sorry` Numina ground truth, the status can identify a research prompt; that proof cannot enter replay until every hole is replaced and the result passes G4. [F02 replay requirements](/mnt/rsi-lab/work/f02_rec_artifacts/f02_architecture_and_eval_spec_v01.md:124) · [Lean proof validation](https://lean-lang.org/doc/reference/latest/ValidatingProofs/) · [Numina field definitions](https://huggingface.co/datasets/project-numina/NuminaMath-LEAN).

### Statistical checks and stage-specific promotion

**Report the denominators.** Publish raw rows → distinct source problems → post-family-dedup candidates → successfully ported → excluded by each leakage/logic rule → certified feasible and faithfully reviewed → eligible prompts → attempted distinct families → distinct families with at least one G4 proof. Report both first-exclusion counts (summing to the input total) and overlapping reasons. Include failures, truncations, unknowns, candidate timeouts, worker errors, partitions without coverage, verification seconds and accepted proof tokens. Repeat by source file, version, human/autoformalized status, domain, problem length and family multiplicity. For the 317 snapshot the upstream status filter alone removes 59. That is a census of this selected cache, not an estimate for 140,214 Workbook rows.

**Quality audit before promotion.** Freeze all cutoffs, seed, strata and the intended sampling unit in advance. After automatic exclusions, sample independent source families uniformly within each declared release stratum, inspect the source problem/answer and every admitted variant in a sampled family, and have two mathematically qualified reviewers adjudicate fidelity, hidden answer hints and close held-out variants. Sample the excluded and near-threshold families separately to estimate yield loss. Never combine that enriched sample with the random residual-defect sample. Use planted controls for capture avoidance, independent/dependent binder permutations, changed sign/domain, copied comments, old/new benchmark IDs, indirect forbidden dependencies, native/sorry, genuine contradictions, false conclusions and satisfiable negative goals. Require 100% expected outcomes on deterministic controls; one missed positive or a false proof acceptance blocks the affected gate version. Passing mutation controls alone is not a population recall estimate.

For a concrete release criterion, set the upper limit on residual **serious family defects** at 1% with one-sided simultaneous 95% confidence. Let (h) be the preregistered number of quality strata and use `α = .05/h`. With zero defects in `n` independent sampled families the binomial upper limit is `1 − α^(1/n)`; `n ≥ ceil(log(α)/log(.99))` suffices (299 for one stratum, 459 for five). With sampling without replacement from a finite roster of `N` families, invert `Pr(0 | D) = choose(N−D,n)/choose(N,n)`; take the largest compatible `D/N` with tail probability at least α, or run a census when the roster is smaller. A confirmed serious defect triggers family removal and root-cause review regardless of the interval. Re-freeze the rules and use an independent acceptance audit after remediation. If the target is a **row-weighted** error rate, sample by row or probability proportional to size and report the appropriate design-based interval. Proof samples for one problem are never independent families.

**1.5B yield pilot, prospective only.** For each authorized model/stage separately, freeze the generation policy, prompt template, context/output limits, temperature, seeds and verification budget. Select one representative from each of 256 uniformly sampled eligible **training** families (or census a smaller stratum). Give every selected family (K=8) independent draws under the frozen decoding protocol. Stratified oversampling requires weighting back to the intended mixture. Report success on the first attempt, `solved@8`, valid attempts/attempts, mixed reward groups, all-fail/all-success groups, verification time and distinct accepted families per 1,000 draws. Reuse paired families and budgets for F01 and F02-REC. Use family/component resampling for differences or an exact paired discordance test. Freeze any future dev score analysis independently; no training reward, threshold tuning or per-target retries can use the 96 dev targets or pristine confirmation.

| Stage | What goes into training | Proposed pilot release threshold |
|---|---|---|
| EI1-v2 | G0–G3 certify prompts for a train-only harvest. Only G4-positive proofs of the exact proposition enter imitation data. Admit one proof per distinct family by a frozen rule (shortest verified proof by token length, then earliest attempt index); cap duplicate family weight across corpora. Unsolved prompts remain research candidates. | One-sided 95% lower bound on fraction of randomly sampled families solved at 8 draws ≥5%, **and** at least 16 newly solved distinct families, within the prespecified compute budget. For a finite census use the observed fraction for that roster. |
| EI2 | Re-run the gates on new prompts, synthetic descendants, translations and replay. Record teacher/model, round, parent proof/statement and attempted denominator. Deduplicate against EI1 positives and all held-out families. Keep replay counts and newly solved counts separately. | On the preregistered **previously unsolved** training-family stratum, the corresponding lower bound on newly solved@8 ≥5% and at least 16 newly solved families. Freeze the previously-unsolved denominator before generating. Gains from alternative proofs of already-solved items cannot meet this criterion. |
| GRPO | Immutable certified prompts, on-policy groups and binary reward 1 exactly for G4-accepted proofs. Healthy invalid/empty/budget-failed outputs receive 0; infrastructure failures invalidate and replay the entire affected group under a linked receipt. Keep all outcomes in the pilot ledger. | At least 32 distinct mixed-reward families in the pilot and a one-sided 95% lower bound ≥10% on the fraction with both outcomes in an 8-draw group. Fix reward/zero-variance handling before training. A group with uniform rewards gives zero centered task advantage. Report any KL/auxiliary effect separately. |

For a binomial success count `s>0` out of `n` independent sampled families, use the lower Clopper–Pearson bound `BetaInv(α; s, n−s+1)`, and 0 for `s=0`. Use the corresponding finite-population/design-based calculation where sampling warrants it. For simultaneous claims across several pilot releases, adjust α for those preregistered comparisons. With `c_i` accepted attempts among `n_i` on each problem, optional subsampled pass@k is the mean of `1 − choose(n_i−c_i,k)/choose(n_i,k)` for a fixed eligible roster with `n_i ≥ k`. Count separately an infrastructure-incomplete pilot and an ordinary zero-yield pilot. Report actual observed mixed-group fractions; `1−p^8−(1−p)^8` holds only under independent Bernoulli draws with a common per-problem success probability. These floors are operating decisions, not published success rates or estimates for either checkpoint.

**Release disposition.** Rebuild the Workbook candidate list from the status-preserving source first. Quarantine STP families touching both historical benchmarks; a source-homogeneous, provenance-complete portion can be re-audited. Apply the full cross-corpus family matcher to Numina, Goedel and Herald before pooling them. Screen V1 by content and certificates, and split Mathlib by declaration dependency/premise availability. No new pool qualified for production in this audit.
## Appendix A. Reference code for statement matching

The Lean emitter, Python ordered and permuted keys, universe/dependent-binder controls, n-gram checks and both proof examples were executed from the report blocks against the pin. This appendix provides the runnable core. Feed it only parsed, authorized statements in the trusted diagnostic environment described in §3. Unbounded input sizes, missing modules, parser errors, unknown emitted nodes, resource caps or incomplete rosters must produce a recorded unresolved result. An isolated diagnostic axiom exposes a type for hashing; it is not evidence that the proposition has a proof.

```lean
import Mathlib
open Lean Elab Command
namespace AuditWire
def node (tag : String) (xs : Array Json := #[]) : Json :=
  Json.arr (#[Json.str tag] ++ xs)
def nam : Name → Json
  | .anonymous => node "root"
  | .str p s => node "str" #[nam p, toJson s]
  | .num p k => node "num" #[nam p, toJson k]
partial def lvl : Level → Json
  | .zero => node "0"
  | .succ u => node "s" #[lvl u]
  | .max u v => node "max" #[lvl u, lvl v]
  | .imax u v => node "imax" #[lvl u, lvl v]
  | .param n => node "u" #[nam n]
  | .mvar _ => node "INVALID"
def bi : BinderInfo → String
  | .default => "e"
  | .implicit => "i"
  | .strictImplicit => "s"
  | .instImplicit => "I"
partial def tree : Expr → Json
  | .bvar i => node "b" #[toJson i]
  | .sort u => node "sort" #[lvl u]
  | .const n us => node "c" #[nam n, Json.arr (us.toArray.map lvl)]
  | .app f x => node "a" #[tree f, tree x]
  | .lam _ d b i => node "l" #[toJson (bi i), tree d, tree b]
  | .forallE _ d b i => node "p" #[toJson (bi i), tree d, tree b]
  | .letE _ d v b _ => node "z" #[tree d, tree v, tree b]
  | .lit (.natVal n) => node "N" #[toJson n]
  | .lit (.strVal s) => node "S" #[toJson s]
  | .proj n i e => node "j" #[nam n, toJson i, tree e]
  | .mdata _ e => tree e
  | .fvar _ | .mvar _ => node "INVALID"
elab "#typewire " n:ident : command => do
  let some d := (← getEnv).find? n.getId | throwError "missing declaration"
  if d.type.hasLooseBVars || d.type.hasFVar || d.type.hasMVar then
    throwError "open declaration type"
  liftIO <| IO.println ("WIRE " ++ n.getId.toString ++ " " ++ (tree d.type).compress)
end AuditWire

axiom r1 (a : Nat) (b : Int) : (a : Int) = b
axiom r2 (j : Int) (i : Nat) : (i : Int) = j
axiom r3 (i : Nat) (j : Int) : (i : Int) = j
axiom r4 (i : Nat) (j : Int) : (i : Int) < j
#typewire r1
#typewire r2
#typewire r3
#typewire r4
```

With a prebuilt project, invoke the pinned Lean binary as `lean -j1 --stdin` and supply the block through stdin. Set `LEAN_PATH` to the colon-separated `.lake/build/lib/lean` directories for Mathlib and its packages in the locked manifest. Locally these are the package directories beneath [the pinned Lake project](/mnt/rsi-lab/cache/oai_kernel_v4341/lake-manifest.json). No olean output or Lake rebuild is needed. Require successful exit, one expected `WIRE` record per declaration, closure of the type at `Prop`, and a clean diagnostic status before parsing with `line.split(" ", 2)` and `json.loads(payload)`. Use a schema tag and an environment-specific index partition. In production have a trusted extractor select the actual declaration object and authenticate its records.

```python
import hashlib
import json

def packed(t):
    return json.dumps(t, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode("utf-8")

def alpha(t):
    levels = {}
    def visit(x):
        if not isinstance(x, list):
            return x
        if x and x[0] == "INVALID":
            raise ValueError("unresolved variable")
        if x and x[0] == "u":
            key = packed(x[1])
            return ["u", levels.setdefault(key, len(levels))]
        return [visit(y) for y in x]
    return packed(visit(t))

def mapped(e, f, depth=0):
    tag = e[0]
    if tag == "b":
        k = e[1] - depth
        return e if k < 0 else f(k, depth)
    if tag in ("p", "l"):
        return [tag, e[1], mapped(e[2], f, depth), mapped(e[3], f, depth+1)]
    if tag == "z":
        return [tag, mapped(e[1], f, depth), mapped(e[2], f, depth),
                mapped(e[3], f, depth+1)]
    if tag == "a":
        return [tag, mapped(e[1], f, depth), mapped(e[2], f, depth)]
    if tag == "j":
        return [tag, e[1], e[2], mapped(e[3], f, depth)]
    return e

def unpack(t):
    ds = []
    while t[0] == "p":
        ds.append((t[1], t[2]))
        t = t[3]
    return ds, t

def reorder_key(t, cap=10000):
    ds, body = unpack(t)
    deps = []
    for i, (_, d) in enumerate(ds):
        parents = set()
        def mark(k, depth):
            parents.add(i-1-k)
            return ["free"]
        mapped(d, mark)
        deps.append(parents)
    best, count = None, 0
    def search(order, used):
        nonlocal best, count
        if len(order) < len(ds):
            for i, parents in enumerate(deps):
                if i not in used and parents <= used:
                    search(order+[i], used | {i})
            return
        count += 1
        if count > cap:
            raise OverflowError("telescope order cap")
        pos = {old: new for new, old in enumerate(order)}
        def shift(e, olddepth, newdepth):
            return mapped(e, lambda k,d: ["b", d+newdepth-1-pos[olddepth-1-k]])
        out = shift(body, len(ds), len(ds))
        for j in reversed(range(len(ds))):
            i = order[j]
            bi, d = ds[i]
            out = ["p", bi, shift(d, i, j), out]
        key = alpha(out)
        best = key if best is None else min(best, key)
    search([], set())
    return best

def statement_keys(tree):
    ordered = alpha(tree)
    permuted = reorder_key(tree)
    def digest(kind, data):
        return hashlib.sha256(b"lean4341-type-v1/" + kind + b"\0" + data).hexdigest()
    return digest(b"ordered", ordered), digest(b"telescope", permuted)
```

The first digest of r1 equals r3’s, and differs from r2’s. Additional executed controls preserved the hash under a universe-parameter rename and under a valid reorder around a dependent `Fin n` binder. The second digest of r1 equals r2’s and differs from r4’s. Choosing the minimum over complete topological orders resolves ties between indistinguishable domain types without relying on names or input order. For large telescopes, bucket by the permutation-invariant coarse signature first. On a shared bucket, enforce both wall/node limits and the extension cap. Mark an unresolved matching bucket for review; do not use the smallest key observed before interruption. All statements are assumed closed and well-scoped as checked by Lean. The local measurements used full canonical-byte equality after any bucketing; the sample digests are suitable index keys with that verification step.

```python
import re
import unicodedata

def nl_tokens(s, folded=False):
    if folded:
        s = unicodedata.normalize("NFKC", s).casefold()
    return re.findall(r"\\[A-Za-z]+|[^\W\d_]+|\d+|[^\w\s]|_", s, re.UNICODE)

def expr_tokens(e):
    tag = e[0]
    if tag in ("b", "sort", "c", "N", "S"):
        yield packed(e)
    elif tag in ("p", "l"):
        yield packed(e[:2])
        yield from expr_tokens(e[2])
        yield from expr_tokens(e[3])
    elif tag in ("a", "z"):
        yield packed([tag])
        for child in e[1:]:
            yield from expr_tokens(child)
    elif tag == "j":
        yield packed(e[:3])
        yield from expr_tokens(e[3])
    else:
        raise ValueError(f"unknown node {tag}")

def grams(tokens, n):
    return {tuple(tokens[i:i+n]) for i in range(len(tokens)-n+1)}

def review_pair(a, b):
    # Call only on like channels. Exact keys, IDs and human/source review run separately.
    if not a or not b:
        return False
    if a == b:
        return True
    if grams(a, 13) & grams(b, 13):
        return True
    x, y = grams(a, 5), grams(b, 5)
    common = len(x & y)
    if common == 0:
        return False
    containment = common / min(len(x), len(y))
    jaccard = common / len(x | y)
    return ((common >= 3 and (containment >= .50 or jaccard >= .30))
            or (min(len(a), len(b)) < 13 and containment >= .80))
```

For Expr grams, pass `list(expr_tokens(json.loads(alpha(tree))))` to `review_pair`. Supply raw syntax-token lists for the surface channel. At corpus scale use postings to discover all candidate pairs with at least one common gram, run the exact pair check and store the matched positions and IDs. Numeric and operator changes remain visible even when the approximate rule flags their common family.

## Appendix B. Reference Lean premise probe

This block was executed on Lean 4.34.1. In production a trusted driver supplies `k` and the term for the closed proposition from the parsed input. The first example checks inconsistent integer bounds, the second checks an empty data domain, and the final example tests that a negative conclusion stays out of the premises.

```lean
import Mathlib
open Lean Meta Elab Term
elab "emptyCtx% " k:num " of " t:term : term => do
  let e ← elabTermEnsuringType t (mkSort .zero)
  synthesizeSyntheticMVarsNoPostponing
  let e ← instantiateMVars e
  forallBoundedTelescope e (some k.getNat) fun xs _ => do
    unless xs.size == k.getNat do throwError "wrong premise count"
    mkForallFVars xs (mkConst `False)

theorem integerConflict : emptyCtx% 3 of
    (∀ n : Nat, n ≤ 2 → 3 ≤ n → n = 0) := by
  intros
  omega
#print axioms integerConflict
theorem dependentConflict : emptyCtx% 2 of
    (∀ n : Nat, Fin 0 → n = 5) := by
  intro _ i
  exact Fin.elim0 i
#print axioms dependentConflict
example : (emptyCtx% 1 of (∀ n : Nat, ¬ n < 0)) = (∀ _ : Nat, False) := rfl
```

Run the resulting fresh theorem through G4, exactly as for a positive proof. Use a distinct worker for `¬ T`, for witnesses and for each candidate proof. A failed search yields no counterexample, no proof of consistency and no positive training label.
