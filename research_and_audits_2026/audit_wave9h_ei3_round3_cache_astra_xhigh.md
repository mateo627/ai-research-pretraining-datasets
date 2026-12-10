# Wave 9H independent admission audit of the frozen Round 3 EI3 theorem cache

**Verdict — HOLD.** Strict mathematical disjointness fails against both earlier training rounds and the evaluation references. The audit identified **221 distinct zero-based rows** for exclusion, comprising 138 LeanWorkbook rows and 83 FineLeanCorpus rows. The argument below leaves **979 rows**. Those rows have passed a bounded screen and still lack admission clearance.

## Training exclusion argument

Indices address the original JSON `targets` array in its frozen order.

```text
--exclude-indices 3,4,7,14,16,19,22,26,30,32,49,50,59,67,71,74,75,87,112,121,138,143,146,148,151,154,155,156,161,174,177,179,181,182,194,205,206,207,213,215,217,219,220,228,236,237,240,249,255,256,265,272,277,288,292,302,305,309,310,313,318,322,326,334,342,343,346,356,362,366,370,371,372,384,389,390,398,399,402,405,411,419,423,434,448,457,459,460,461,462,471,473,476,477,480,494,496,506,508,509,511,514,515,521,525,536,540,546,547,549,560,583,589,592,597,604,605,607,609,615,617,620,621,629,631,634,642,643,647,648,649,650,651,664,668,677,682,687,700,702,703,705,708,710,726,727,763,767,773,780,784,792,802,814,816,823,828,833,836,837,844,846,848,869,872,879,886,888,890,893,896,897,898,900,923,927,928,931,938,941,942,944,945,946,947,948,949,951,952,972,976,991,992,995,1001,1003,1013,1032,1034,1052,1055,1060,1061,1087,1101,1104,1110,1112,1114,1116,1127,1131,1142,1143,1145,1146,1157,1169,1177,1179,1187
```

## Findings

| Finding | Distinct Round 3 rows |
|---|---:|
| Premises imply `False` in Lean, including leading result-side implications | 17 |
| A Lean proof refutes the complete frozen proposition | 50 |
| Goal restates an assumption, is reflexive, has a degenerate witness, or collapses under natural-number division in an exponent | 50 |
| Full proposition equality or direct proof transfer with an earlier round or an evaluation reference | 90 |
| Within those 90, shared with Round 1 or Round 2 | 76 |
| Within those 90, shared with an evaluation reference | 26 |
| Later row of a checked repetition within Round 3 | 28 |
| Same counting problem as Round 1 with incompatible recorded answers | 1 |

The groups intersect. Thirty of the 90 external matches have a full-type equality checked by `rfl`. The other 60 have a proof transfer. The argument also includes the low-information goals and later within-cache repeats as conservative exclusions. Each count in this report addresses distinct Round 3 indices within its stated group.

Three examples show how the exclusion criteria affect admission.

- Rows 700 and 702 use the same 20-term average. Setting the missing entry to 584 satisfies the premise and refutes the claimed answers 512 and 634. Rows 705 and 708 have a different defect. Their factorial premise would require a factorial strictly between `77!` and `78!`.
- Row 471 has a full-type match with Round 1 and local miniF2F. Row 366 has a full-type match with ProofNet’s `Rudin_exercise_1_13`. The all327 two-coordinate Cauchy inequality supplies an explicit proof of row 642 when applied twice.
- Row 703 counts four-digit integers with exactly three distinct digits. Its counting expression is definitionally identical to Round 1 row 1409. Their asserted answers are 3,888 and 3,024. Direct enumeration over 1,000 through 9,999 gives 3,888. Row 703 is excluded for reuse. The Lean certificates check equality of the counting expressions and incompatibility of the two answers.

## Frozen identity, syntax and disjointness

The SHA-256 before evaluation and after the final Lean replay was `a4a93daa9deed7f6e874bbe2f184670a4d7bb20e557334cef49548e5043d8543`. The array contains 1,200 rows. Rows 0–699 are `LeanWorkbook.Proved.R3`. Rows 700–1199 are `FineLeanCorpus.R3.d1`. All 500 carry integer difficulty 1 and zero carry difficulty 0. The cache uses `FineLeanCorpus.R3.d0_1` as its aggregate label. Its schema declares `regex_shims_applied = false` and records zero removals by the builder’s vacuity filter. [Frozen Round 3 cache](/mnt/rsi-lab/work/f01_heavy_train/ei1_data_v2/ei3_round3_1200_highyield_apache_clean.json)

All 1,200 original headers elaborated under Lean 4.34.1 with the stored open lines, theorem names, whitespace and binder syntax. Each had its own namespace, `autoImplicit false` and a placeholder only after the stored `:= by`. A separate `rfl` check verified the full type of every certificate alias against the corresponding verbatim declaration, using shared universe parameters. The row table uses the name parsed from the declaration. The stored `theorem_name` truncates 23 dotted names, including `Int.mod_eq_div` at row 1169. Header elaboration verifies syntax and typing. The 50 refutations illustrate why it cannot establish truth.

| Literal comparison with Round 3 | Round 1 (2,094 rows) | Round 2 (1,500 rows) |
|---|---:|---:|
| Shared full header strings | 0 | 0 |
| Shared stored `type_norm` strings | 0 | 0 |
| Shared stored `alpha_norm` strings | 0 | 0 |
| Shared distinct cached `theorem_name` values | 58 | 47 |
| Shared distinct full declaration names | 61 | 48 |
| Round 3 rows sharing a full declaration name | 216 | 187 |
| Round 3 rows with a checked full-type equality or transfer | 58 | 52 |

Round 3 has 1,200 distinct values for each of `header`, `type_norm` and `alpha_norm`. The builder’s two goal-string keys discard information relevant to mathematical disjointness. Generic names such as `prove` recur across unrelated statements. Even the numeric Workbook names on rows 80 and 247 occur on unrelated Round 2 problems (rows 1363 and 1361). Name reuse is reported separately from the exclusion certificates. [Round 1](/mnt/rsi-lab/work/f01_heavy_train/ei1_data_v2/ei1_mega_astra9e_cleared.json) · [Round 2](/mnt/rsi-lab/work/f01_heavy_train/ei1_data_v2/ei2_round2_1500_apache_clean.json) · [Round 3 builder](/mnt/rsi-lab/work/f01_heavy_train/build_ei3_round3_highyield_cache_cpu.py)

## License and row provenance

All 1,200 row-level `license` fields and the top-level list say `Apache-2.0`. I matched the frozen headers to independently obtained public parquet data in memory.

- All 700 Workbook headers matched public `proved` records in the builder’s admitted stream range, at zero-based offsets 14,000–15,975 among the matches. The join reproduced the builder’s final proof-opener normalization, which turns upstream spellings such as `:=  by sorry` into `:= by`. A problem can occupy multiple tactic rows. The publisher marks the release Apache-2.0. [Workbook card](https://huggingface.co/datasets/internlm/Lean-Workbook/blob/2e066e310b2c6d2c27616927ae131f82901c8f1c/README.md) · [Workbook parquet revision](https://huggingface.co/datasets/internlm/Lean-Workbook/tree/436e4a211602529d6d43f089e13f5f2043da4f99/default/train)
- All 500 FineLeanCorpus headers matched the public Lean code at difficulty 1 and upstream source `AoPs`, at offsets 60,001–62,483 among the matches. The dataset card names AoPS among its sources and asks users to honor the original licenses for referenced content. The frozen cache omits upstream IDs, individual rights statements and original problem licenses. An Apache-2.0 tag on the release therefore leaves per-problem rights unresolved for this whole cohort. The exclusion argument addresses theorem-quality and overlap findings. The AoPS qualification also applies to the 417 FineLean rows outside that argument. [FineLeanCorpus usage notice](https://huggingface.co/datasets/m-a-p/FineLeanCorpus/blob/e32e721f08698ffc2821af8b8248000b0464318e/README.md) · [FineLeanCorpus parquet revision](https://huggingface.co/datasets/m-a-p/FineLeanCorpus/tree/e2c94a849e0d0f231a467c2d5bcccdbc83dc068d/default/train)

## Reference coverage

| Reference | Types compared | Round 3 rows with `rfl` | Round 3 rows with any checked match |
|---|---:|---:|---:|
| Round 1  | 2,094 | 16 | 58 |
| Round 2  | 1,500 | 15 | 52 |
| Local miniF2F-v2s test prefixes  | 244 | 10 | 13 |
| Cached miniF2F-v2s valid | 244 | 9 | 13 |
| Cached miniF2F-v2s test | 244 | 10 | 13 |
| Local ProofNet-Verified prefixes  | 364 | 1 | 1 |
| Official PutnamBench  | 672 | 0 | 0 |
| all327 clean dev  | 327 | 0 | 4 |
| Historical miniF2F valid | 244 | 12 | 14 |
| Historical miniF2F test | 244 | 11 | 14 |
| cat-searcher miniF2F mirror valid | 244 | 12 | 14 |
| cat-searcher miniF2F mirror test | 244 | 11 | 14 |
| Tonic miniF2F mirror valid | 244 | 12 | 14 |
| Tonic miniF2F mirror test | 244 | 11 | 14 |

I read the two named local JSONL exports from `prefix`, the cached v2s release from `formal_statement` and the dev manifest from its 327 `clean_targets` types. Every one of the 672 local Putnam source files matched its tracked Git blob at commit `5fb50bbcdc24954889e571005dee91c199384360`. The Putnam comparison retained the official solution constants. Zero checked Putnam matches emerged from this screen. The historical, v2s and mirror splits have different assignments. [Local miniF2F test](/mnt/rsi-lab/checkpoints/f01_qwen25_15b_lean4_heavy/external_eval_w15/Base_minif2f_v2s_test.jsonl) · [Cached v2s valid and test](/mnt/rsi-lab/work/f01_heavy_train/external_eval_cache/repos/miniF2F_v2/datasets/miniF2F_v2s.jsonl) · [Local ProofNet](/mnt/rsi-lab/checkpoints/f01_qwen25_15b_lean4_heavy/external_eval_w15/Base_proofnet_verified.jsonl) · [Putnam sources](/mnt/rsi-lab/work/repos/PutnamBench/lean4/src) · [all327 manifest](/mnt/rsi-lab/work/f02_rec_artifacts/f02_dev_preflight_manifest.json)

All 7,153 external reference and earlier-round records yielded comparison types. Reference-only compatibility edits in memory handled legacy finite sums/products, a missing signature colon, Euclidean vector literals, legacy complex absolute value and mirror transcription errors. ProofNet helpers were isolated and the declaration in a prefix containing a partial proof was read at its signature. Putnam needed classical decidability for 1966 A4, polynomial-first coefficient access for 1971 A4 and 1987 A4, and current list-chain notation for 2021 A1, 2022 A5 and 2025 A3. The last uses the initial state prepended to the list. The frozen Round 3 headers required zero compatibility edits. [Historical miniF2F](https://github.com/yangky11/miniF2F-lean4/tree/5746b7d6c47855ce1294bed87329618ff7f1bc31/MiniF2F) · [Cached v2s source](https://github.com/roozbeh-mohit/miniF2F_v2/tree/905eca84f37cf38a49ec54f0f03e7bf99b510168) · [Tonic mirror](https://huggingface.co/datasets/Tonic/MiniF2F/tree/b488b3a2e5446cda4e6083cd10287c5152dfc2c7/default/train) · [cat-searcher mirror](https://huggingface.co/datasets/cat-searcher/minif2f-lean4/tree/42046aa6f89a2e64f91c7e1efa4fc12359b1afe2/default)

## Search coverage and limits

Every Round 3 row received a Lean premise-contradiction attempt, a direct-hypothesis or reflexivity check and a negated-proposition test using closed reductions or small substitutions. A supplementary bounded `grind` pass covered 704 contexts with structured binder domains. The arithmetic search translated supported binders, equations, inequalities, conjunctions, casts, powers, division, modulus and real square roots to Z3 4.15.4. Of the 531 contexts with usable premises submitted in the final arithmetic pass, 12 returned UNSAT, 518 SAT and one unknown. All 12 UNSAT leads produced Lean contradiction proofs. For 598 supported counterexample queries, the solver returned 29 SAT, 548 UNSAT and 21 unknown. All 29 SAT leads have Lean refutations, including the irrational counterexample at row 869, proved by the intermediate value theorem. The 50 total refutations also include direct Lean witnesses and finite counts. For example, Lean computed 219 for row 823’s four-digit count and 80 for row 900’s coprime count.

I compared the full elaborated statements against the reference rosters using structural fingerprints, followed by fingerprints that orient inequalities and evaluate bounded closed arithmetic. Further candidates came from polynomial differences up to scale and variable permutation, conclusion structure, token similarity in each roster, and manual specializations. Lean checked each reported equality or transfer. Some computationally identical types express different surface questions. For example, row 49 and miniF2F’s `mathd_numbertheory_102` both reduce to the same natural-number equality. This meets the requested definitional-equality criterion. It supplies no evidence about copying.

For a contradiction certificate, the replay preserves the leading binders of the elaborated type and replaces the final goal with `False`. For a counterexample, it proves the negation of the complete proposition. The vacuous-goal group includes directly supplied conclusions, reflexive statements, unconstrained witnesses and goals that disappear because a fractional exponent has type `Nat`. Transfer certificates require the source theorem’s axiom to occur in the checked proof after beta reduction and elimination of unused local proofs. That check rejected five candidate certificates containing an unused reference. The terminal axiom checks admit only `propext`, `Classical.choice` and `Quot.sound`, plus the single designated source axiom when checking a transfer.

This was a bounded screen for arbitrary Lean propositions. An unsuccessful tactic, a model for a partial abstraction, and absence from the match table do not establish consistency, truth or semantic disjointness. The search did not attempt to prove every surviving theorem or decide every possible transfer. Review and final certificate replay ran on CPU with `CUDA_VISIBLE_DEVICES=""`, inherited niceness 10, at most five Lean processes and one Lean worker thread per process. All Lean inputs and intermediate search data stayed in memory. The two explicitly named public JSONL exports were the only files read under the checkpoints path.

## Exclusion register

Indices are zero-based. The first table identifies every excluded row. The second names the corresponding peer and proof direction for each comparison certificate. It gives one witness per represented roster and split for each row, preferring full-type equality. The complete Lean for every listed certificate follows the tables.

| Row | Declared theorem | Findings and replay certificates |
|---:|---|---|
| 3 | `lean_workbook_plus_44320` | Vacuous goal `wit3` |
| 4 | `lean_workbook_plus_44339` | Vacuous goal `taut4` |
| 7 | `lean_workbook_plus_44371` | Earlier-round or benchmark match `match256` |
| 14 | `lean_workbook_plus_44473` | Contradictory premises `grind14` |
| 16 | `lean_workbook_plus_44492` | Earlier-round or benchmark match `match262`, `match276` |
| 19 | `lean_workbook_plus_44512` | Earlier-round or benchmark match `match307`, `match346` |
| 22 | `lean_workbook_plus_44543` | Earlier-round or benchmark match `match364` |
| 26 | `lean_workbook_plus_44565` | Contradictory premises `vac26` |
| 30 | `lean_workbook_plus_44620` | Vacuous goal `echo30` |
| 32 | `lean_workbook_plus_44665` | Vacuous goal `zeroexp32` · Earlier-round or benchmark match `match1505` |
| 49 | `lean_workbook_plus_44843` | Earlier-round or benchmark match `match2086`, `match2087`, `match2083`, `match2084`, `match2076`, `match2080`, `match2082`, `match2078` |
| 50 | `lean_workbook_plus_44862` | Earlier-round or benchmark match `match367`, `match0` |
| 59 | `lean_workbook_plus_44961` | Earlier-round or benchmark match `match370`, `match388` |
| 67 | `lean_workbook_plus_44993` | Earlier-round or benchmark match `match2089`, `match2096`, `match2116`, `match2118`, `match2112`, `match2114`, `match2102`, `match2108`, `match2110`, `match2104`, `match2106` |
| 71 | `lean_workbook_plus_45014` | Earlier-round or benchmark match `match2067`, `match252` |
| 74 | `lean_workbook_plus_45026` | Vacuous goal `zeroexp74` · Earlier-round or benchmark match `match2327` |
| 75 | `lean_workbook_plus_45031` | Contradictory premises `vac75` |
| 87 | `lean_workbook_plus_45123` | Contradictory premises `vac87` |
| 112 | `lean_workbook_plus_45426` | Earlier-round or benchmark match `match4` |
| 121 | `lean_workbook_plus_45517` | Earlier-round or benchmark match `match414`, `match452` |
| 138 | `lean_workbook_plus_45675` | Vacuous goal `taut138` |
| 143 | `lean_workbook_plus_45783` | Earlier-round or benchmark match `match2121`, `match2128`, `match2148`, `match2150`, `match2144`, `match2146`, `match2134`, `match2140`, `match2142`, `match2136`, `match2138` · Within-cache repeat `match2120` |
| 146 | `lean_workbook_plus_45807` | Earlier-round or benchmark match `match31` |
| 148 | `lean_workbook_plus_45825` | Vacuous goal `zeroexp148` |
| 151 | `lean_workbook_plus_45841` | Vacuous goal `taut151` |
| 154 | `lean_workbook_plus_45907` | Vacuous goal `taut154` |
| 155 | `lean_workbook_plus_45916` | Vacuous goal `taut155` |
| 156 | `lean_workbook_plus_45923` | Contradictory premises `vac156` |
| 161 | `lean_workbook_plus_46013` | Contradictory premises `vac161` |
| 174 | `lean_workbook_plus_46083` | Earlier-round or benchmark match `match251` |
| 177 | `lean_workbook_plus_46105` | Vacuous goal `zeroexp177` |
| 179 | `lean_workbook_plus_46119` | Earlier-round or benchmark match `match33` |
| 181 | `lean_workbook_plus_46145` | Earlier-round or benchmark match `match38` |
| 182 | `lean_workbook_plus_46157` | Contradictory premises `vac182` |
| 194 | `lean_workbook_plus_46268` | Earlier-round or benchmark match `match456`, `match2075`, `match2074`, `match2073`, `match2054` |
| 205 | `lean_workbook_plus_46438` | Vacuous goal `wit205` |
| 206 | `lean_workbook_plus_46442` | Earlier-round or benchmark match `match48` |
| 207 | `lean_workbook_plus_46444` | Vacuous goal `wit207` |
| 213 | `lean_workbook_plus_46486` | Vacuous goal `taut213` |
| 215 | `lean_workbook_plus_46526` | Vacuous goal `taut215` |
| 217 | `lean_workbook_plus_46535` | Earlier-round or benchmark match `match479`, `match476`, `match473` |
| 219 | `lean_workbook_plus_46540` | Vacuous goal `wit219` |
| 220 | `lean_workbook_plus_46559` | Vacuous goal `zeroexp220` |
| 228 | `lean_workbook_plus_46622` | Earlier-round or benchmark match `match51` |
| 236 | `lean_workbook_plus_46737` | Earlier-round or benchmark match `match498`, `match507` |
| 237 | `lean_workbook_plus_46743` | Earlier-round or benchmark match `match511`, `match523`, `match520`, `match517`, `match514` |
| 240 | `lean_workbook_plus_46791` | Earlier-round or benchmark match `match538`, `match535`, `match526`, `match532`, `match529` |
| 249 | `lean_workbook_plus_46871` | Earlier-round or benchmark match `match192` |
| 255 | `lean_workbook_plus_46969` | Vacuous goal `zeroexp255` |
| 256 | `lean_workbook_plus_46972` | Earlier-round or benchmark match `match570`, `match616` |
| 265 | `lean_workbook_plus_47004` | Vacuous goal `zeroexp265` |
| 272 | `lean_workbook_plus_47064` | Earlier-round or benchmark match `match1654` |
| 277 | `lean_workbook_plus_47096` | Vacuous goal `wit277` |
| 288 | `lean_workbook_plus_47195` | Earlier-round or benchmark match `match637`, `match652` |
| 292 | `lean_workbook_plus_47234` | Vacuous goal `zeroexp292` |
| 302 | `lean_workbook_plus_47335` | Earlier-round or benchmark match `match673` |
| 305 | `lean_workbook_plus_47364` | Vacuous goal `wit305` |
| 309 | `lean_workbook_plus_47398` | Contradictory premises `vac309` |
| 310 | `lean_workbook_plus_47413` | Earlier-round or benchmark match `match675` |
| 313 | `lean_workbook_plus_47452` | Earlier-round or benchmark match `match2332` |
| 318 | `lean_workbook_plus_47547` | Earlier-round or benchmark match `match681`, `match690` |
| 322 | `lean_workbook_plus_47564` | Earlier-round or benchmark match `match705` |
| 326 | `lean_workbook_plus_47595` | Earlier-round or benchmark match `match2154`, `match2161`, `match2181`, `match2183`, `match2177`, `match2179`, `match2167`, `match2173`, `match2175`, `match2169`, `match2171` · Within-cache repeat `match2152` |
| 334 | `lean_workbook_plus_47667` | Earlier-round or benchmark match `match2188`, `match2195`, `match2215`, `match2217`, `match2211`, `match2213`, `match2201`, `match2207`, `match2209`, `match2203`, `match2205` · Within-cache repeat `match2185` |
| 342 | `lean_workbook_plus_47728` | Earlier-round or benchmark match `match250` |
| 343 | `lean_workbook_plus_47740` | Earlier-round or benchmark match `match708` |
| 346 | `lean_workbook_plus_47762` | Vacuous goal `zeroexp346` · Earlier-round or benchmark match `match2333` |
| 356 | `lean_workbook_plus_47929` | Earlier-round or benchmark match `match712` |
| 362 | `lean_workbook_plus_47969` | Vacuous goal `zeroexp362` |
| 366 | `lean_workbook_plus_47980` | Earlier-round or benchmark match `match253` |
| 370 | `lean_workbook_plus_48003` | Vacuous goal `zeroexp370` |
| 371 | `lean_workbook_plus_48010` | Vacuous goal `wit371` |
| 372 | `lean_workbook_plus_48018` | Earlier-round or benchmark match `match715`, `match720` |
| 384 | `lean_workbook_plus_48104` | Vacuous goal `taut384` |
| 389 | `lean_workbook_plus_48158` | Vacuous goal `wit389` |
| 390 | `lean_workbook_plus_48175` | Vacuous goal `wit390` |
| 398 | `lean_workbook_plus_48298` | Vacuous goal `zeroexp398` |
| 399 | `lean_workbook_plus_48302` | Vacuous goal `zeroexp399` |
| 402 | `lean_workbook_plus_48345` | Vacuous goal `zeroexp402` |
| 405 | `lean_workbook_plus_48375` | Earlier-round or benchmark match `match735` |
| 411 | `lean_workbook_plus_48453` | Contradictory premises `vac411` |
| 419 | `lean_workbook_plus_48513` | Contradictory premises `grind419` |
| 423 | `lean_workbook_plus_48552` | Earlier-round or benchmark match `match1777` |
| 434 | `lean_workbook_plus_48649` | Earlier-round or benchmark match `match2340`, `match2338`, `match2336`, `match2334` |
| 448 | `lean_workbook_plus_48782` | Earlier-round or benchmark match `match65` |
| 457 | `lean_workbook_plus_48872` | Earlier-round or benchmark match `match739`, `match784` |
| 459 | `lean_workbook_plus_48903` | Vacuous goal `taut459` |
| 460 | `lean_workbook_plus_48904` | Vacuous goal `taut460` |
| 461 | `lean_workbook_plus_48907` | Earlier-round or benchmark match `match66` |
| 462 | `lean_workbook_plus_48912` | Earlier-round or benchmark match `match1795` |
| 471 | `lean_workbook_plus_48988` | Earlier-round or benchmark match `match69`, `match2063`, `match2062`, `match72`, `match2061`, `match75` |
| 473 | `lean_workbook_plus_49034` | Within-cache repeat `match2033` |
| 476 | `lean_workbook_plus_49072` | Earlier-round or benchmark match `match79`, `match834` |
| 477 | `lean_workbook_plus_49092` | Vacuous goal `wit477` |
| 480 | `lean_workbook_plus_49100` | Contradictory premises `vac480` |
| 494 | `lean_workbook_plus_49250` | Earlier-round or benchmark match `match98` |
| 496 | `lean_workbook_plus_49273` | Earlier-round or benchmark match `match851`, `match848`, `match99`, `match845`, `match102` |
| 506 | `lean_workbook_plus_49409` | Vacuous goal `zeroexp506` |
| 508 | `lean_workbook_plus_49427` | Earlier-round or benchmark match `match855` |
| 509 | `lean_workbook_plus_49428` | Vacuous goal `zeroexp509` |
| 511 | `lean_workbook_plus_49432` | Earlier-round or benchmark match `match858`, `match903` |
| 514 | `lean_workbook_plus_49439` | Contradictory premises `vac514` |
| 515 | `lean_workbook_plus_49446` | Vacuous goal `taut515` |
| 521 | `lean_workbook_plus_49497` | Vacuous goal `zeroexp521` · Earlier-round or benchmark match `match1836` |
| 525 | `lean_workbook_plus_49540` | Earlier-round or benchmark match `match934`, `match931`, `match922`, `match928`, `match2052` |
| 536 | `lean_workbook_plus_49641` | Earlier-round or benchmark match `match937`, `match954` |
| 540 | `lean_workbook_plus_49699` | Vacuous goal `taut540` |
| 546 | `lean_workbook_plus_49747` | Vacuous goal `taut546` |
| 547 | `lean_workbook_plus_49748` | Earlier-round or benchmark match `match960` |
| 549 | `lean_workbook_plus_49751` | Vacuous goal `echo549` |
| 560 | `lean_workbook_plus_49947` | Earlier-round or benchmark match `match966`, `match1009` |
| 583 | `lean_workbook_plus_50179` | Earlier-round or benchmark match `match1026`, `match1029` |
| 589 | `lean_workbook_plus_50230` | Within-cache repeat `match2331` |
| 592 | `lean_workbook_plus_50269` | Earlier-round or benchmark match `match1035`, `match1059` |
| 597 | `lean_workbook_plus_50311` | Earlier-round or benchmark match `match2047` |
| 604 | `lean_workbook_plus_50389` | Earlier-round or benchmark match `match1083`, `match1098` |
| 605 | `lean_workbook_plus_50403` | Earlier-round or benchmark match `match1888`, `match1129`, `match1126`, `match1123`, `match246` |
| 607 | `lean_workbook_plus_50417` | Earlier-round or benchmark match `match108` |
| 609 | `lean_workbook_plus_50445` | Earlier-round or benchmark match `match2049` |
| 615 | `lean_workbook_plus_50485` | Earlier-round or benchmark match `match1917`, `match1149` |
| 617 | `lean_workbook_plus_50501` | Earlier-round or benchmark match `match1173`, `match2051` |
| 620 | `lean_workbook_plus_50546` | Vacuous goal `wit620` |
| 621 | `lean_workbook_plus_50552` | Earlier-round or benchmark match `match113` |
| 629 | `lean_workbook_plus_50585` | Earlier-round or benchmark match `match2050` |
| 631 | `lean_workbook_plus_50601` | Earlier-round or benchmark match `match2048` |
| 634 | `lean_workbook_plus_50633` | Vacuous goal `zeroexp634` |
| 642 | `lean_workbook_plus_50698` | Earlier-round or benchmark match `match243` |
| 643 | `lean_workbook_plus_50710` | Vacuous goal `wit643` |
| 647 | `lean_workbook_plus_50747` | Earlier-round or benchmark match `match114`, `match1191` |
| 648 | `lean_workbook_plus_50767` | Earlier-round or benchmark match `match1196`, `match1212` · Within-cache repeat `match2342` |
| 649 | `lean_workbook_plus_50771` | Earlier-round or benchmark match `match1216`, `match1224` |
| 650 | `lean_workbook_plus_50775` | Vacuous goal `zeroexp650` |
| 651 | `lean_workbook_plus_50804` | Vacuous goal `zeroexp651` |
| 664 | `lean_workbook_plus_50878` | Earlier-round or benchmark match `match1230`, `match1275` |
| 668 | `lean_workbook_plus_50933` | Vacuous goal `taut668` |
| 677 | `lean_workbook_plus_51003` | Earlier-round or benchmark match `match1293`, `match124` |
| 682 | `lean_workbook_plus_51034` | Vacuous goal `taut682` |
| 687 | `lean_workbook_plus_51046` | Earlier-round or benchmark match `match1296`, `match1341` |
| 700 | `prove` | Counterexample `cex700` |
| 702 | `sum_of_dogs` | Counterexample `cex702` |
| 703 | `prove` | Conflicting Round 1 answer `same703 / incompatible703` |
| 705 | `Nat.factorial_eq` | Contradictory premises `vac705` |
| 708 | `Nat.factorial_eq` | Contradictory premises `vac708` |
| 710 | `ComplexSolutions` | Within-cache repeat `match2059` |
| 726 | `prove` | Counterexample `cex726` |
| 727 | `prove` | Counterexample `cex727` · Within-cache repeat `match2034` |
| 763 | `PolynomialFact` | Counterexample `cex763` |
| 767 | `prove_6` | Within-cache repeat `match2035` |
| 773 | `mod_5` | Earlier-round or benchmark match `match2343`, `match2347`, `match2346`, `match2345` |
| 780 | `iden` | Within-cache repeat `match2036` |
| 784 | `algebra_1` | Earlier-round or benchmark match `match2223`, `match2230`, `match2250`, `match2252`, `match2246`, `match2248`, `match2236`, `match2242`, `match2244`, `match2238`, `match2240` · Within-cache repeat `match2219` |
| 792 | `Nat_eq20` | Counterexample `cex792` |
| 802 | `RealInequality` | Earlier-round or benchmark match `match1362`, `match135` · Within-cache repeat `match2330` |
| 814 | `line_parallel` | Vacuous goal `wit814` |
| 816 | `Int_floor` | Earlier-round or benchmark match `match244` |
| 823 | `solution` | Counterexample `cex823` |
| 828 | `algebra_1` | Counterexample `sample828` |
| 833 | `prove_incr` | Counterexample `cex833` |
| 836 | `find_min_root` | Counterexample `cex836` |
| 837 | `algebra_371896` | Counterexample `cex837` |
| 844 | `Real.sqrt_eq` | Counterexample `cex844` |
| 846 | `abs_diff` | Within-cache repeat `match2037` |
| 848 | `sqrt_inequality` | Earlier-round or benchmark match `match141` |
| 869 | `prove` | Counterexample `cex869` |
| 872 | `sqrt_expr` | Within-cache repeat `match2038` |
| 879 | `profit_percentage` | Counterexample `cex879` |
| 886 | `solution_set` | Counterexample `cex886` |
| 888 | `qwen` | Counterexample `cex888` |
| 890 | `prove` | Counterexample `sample890` |
| 893 | `algebra` | Contradictory premises `vac893` |
| 896 | `Nat.choose_eq` | Counterexample `sample896` · Earlier-round or benchmark match `match146` |
| 897 | `ballratio` | Counterexample `sample897` |
| 898 | `prove` | Counterexample `cex898` |
| 900 | `solution` | Counterexample `cex900` |
| 923 | `age_sum` | Within-cache repeat `match2039` |
| 927 | `prove` | Within-cache repeat `match2040` |
| 928 | `tan` | Earlier-round or benchmark match `match248` |
| 931 | `sum` | Counterexample `sample931` |
| 938 | `algebra` | Counterexample `cex938` |
| 941 | `n_power_5` | Within-cache repeat `match2348` |
| 942 | `probability_yahtzee` | Counterexample `cex942` |
| 944 | `solution_set` | Within-cache repeat `match2055` |
| 945 | `exercise_1` | Within-cache repeat `match2056` |
| 946 | `solution_set_eq` | Within-cache repeat `match2057` |
| 947 | `exercise293` | Within-cache repeat `match2058` |
| 948 | `algebra_458621` | Counterexample `cex948` |
| 949 | `sum_infinite` | Counterexample `cex949` |
| 951 | `estimate_time` | Counterexample `cex951` |
| 952 | `calculate_time` | Counterexample `cex952` · Within-cache repeat `match2041` |
| 972 | `number_of_4_digit_numbers_satisfying` | Counterexample `cex972` |
| 976 | `algebra_1` | Within-cache repeat `match2042` |
| 991 | `prove` | Earlier-round or benchmark match `match2259`, `match2266`, `match2286`, `match2288`, `match2282`, `match2284`, `match2272`, `match2278`, `match2280`, `match2274`, `match2276` · Within-cache repeat `match2254` |
| 992 | `alice_bowling` | Counterexample `cex992` |
| 995 | `algebra_386108` | Counterexample `cex995` |
| 1001 | `prove` | Counterexample `cex1001` |
| 1003 | `ladder_rungs` | Counterexample `cex1003` |
| 1013 | `algebra_458843` | Counterexample `sample1013` |
| 1032 | `quadratic_eq` | Contradictory premises `vac1032` |
| 1034 | `number_theory` | Counterexample `sample1034` |
| 1052 | `prove` | Counterexample `cex1052` |
| 1055 | `sum_of_reciprocals` | Earlier-round or benchmark match `match2296`, `match2303`, `match2323`, `match2325`, `match2319`, `match2321`, `match2309`, `match2315`, `match2317`, `match2311`, `match2313` · Within-cache repeat `match2290` |
| 1060 | `prove` | Contradictory premises `grind1060` |
| 1061 | `a` | Counterexample `sample1061` |
| 1087 | `Real.sin_x` | Within-cache repeat `match2043` |
| 1101 | `sumOfDigits` | Counterexample `sample1101` |
| 1104 | `Real.logb_10` | Within-cache repeat `match2044` |
| 1110 | `logb3` | Within-cache repeat `match2045` |
| 1112 | `algebra_1` | Counterexample `cex1112` |
| 1114 | `last_digit` | Earlier-round or benchmark match `match2354`, `match2355`, `match2352`, `match2353`, `match2350`, `match2351`, `match2349` |
| 1116 | `prove` | Counterexample `cex1116` |
| 1127 | `algebra_486035` | Counterexample `cex1127` |
| 1131 | `triangular_hypotenuse` | Counterexample `cex1131` |
| 1142 | `Real.floor` | Counterexample `cex1142` |
| 1143 | `prove` | Counterexample `cex1143` |
| 1145 | `prove` | Counterexample `cex1145` |
| 1146 | `prove` | Counterexample `cex1146` |
| 1157 | `squareOfOdd` | Earlier-round or benchmark match `match247` |
| 1169 | `Int.mod_eq_div` | Counterexample `cex1169` |
| 1177 | `number_theory` | Counterexample `cex1177` |
| 1179 | `algebra_573617` | Counterexample `cex1179` |
| 1187 | `seq_258324` | Counterexample `cex1187` |

### Comparison witnesses

| Round 3 row | Peer roster and record | Peer theorem | Relationship | Certificate |
|---:|---|---|---|---|
| 7 | Round 1 #334 | `lean_workbook_plus_2788` | Round 3 proves peer | `match256` |
| 16 | Round 1 #140 | `lean_workbook_plus_1190` | Round 3 proves peer | `match262` |
| 16 | Round 2 #4 | `lean_workbook_plus_14468` | Peer proves Round 3 | `match276` |
| 19 | Round 1 #180 | `lean_workbook_plus_1476` | Round 3 proves peer | `match307` |
| 19 | Round 2 #219 | `lean_workbook_plus_16333` | Round 3 proves peer | `match346` |
| 22 | Round 2 #554 | `lean_workbook_plus_19216` | Round 3 proves peer | `match364` |
| 32 | Round 2 #300 | `lean_workbook_plus_16997` | Full type equality by `rfl` | `match1505` |
| 49 | Historical miniF2F test #188 | `mathd_numbertheory_229` | Full type equality by `rfl` | `match2086` |
| 49 | Historical miniF2F valid #421 | `mathd_numbertheory_102` | Full type equality by `rfl` | `match2087` |
| 49 | cat-searcher miniF2F mirror test #136 | `mathd_numbertheory_229` | Full type equality by `rfl` | `match2083` |
| 49 | cat-searcher miniF2F mirror valid #323 | `mathd_numbertheory_102` | Full type equality by `rfl` | `match2084` |
| 49 | Local miniF2F-v2s test prefixes #79 | `mathd_numbertheory_102` | Full type equality by `rfl` | `match2076` |
| 49 | Tonic miniF2F mirror valid #79 | `mathd_numbertheory_102` | Full type equality by `rfl` | `match2080` |
| 49 | Tonic miniF2F mirror test #381 | `mathd_numbertheory_229` | Full type equality by `rfl` | `match2082` |
| 49 | Cached miniF2F-v2s test #323 | `mathd_numbertheory_102` | Full type equality by `rfl` | `match2078` |
| 50 | Round 1 #183 | `lean_workbook_plus_1487` | Round 3 proves peer | `match367` |
| 50 | Round 2 #105 | `lean_workbook_plus_15314` | Full type equality by `rfl` | `match0` |
| 59 | Round 1 #118 | `lean_workbook_plus_966` | Round 3 proves peer | `match370` |
| 59 | Round 2 #4 | `lean_workbook_plus_14468` | Round 3 proves peer | `match388` |
| 67 | Round 1 #126 | `lean_workbook_plus_1017` | Full type equality by `rfl` | `match2089` |
| 67 | Round 2 #669 | `algebra_548169` | Full type equality by `rfl` | `match2096` |
| 67 | Historical miniF2F test #207 | `mathd_numbertheory_342` | Full type equality by `rfl` | `match2116` |
| 67 | Historical miniF2F valid #426 | `mathd_numbertheory_132` | Full type equality by `rfl` | `match2118` |
| 67 | cat-searcher miniF2F mirror test #42 | `mathd_numbertheory_345` | Full type equality by `rfl` | `match2112` |
| 67 | cat-searcher miniF2F mirror valid #275 | `mathd_numbertheory_132` | Full type equality by `rfl` | `match2114` |
| 67 | Local miniF2F-v2s test prefixes #31 | `mathd_numbertheory_132` | Full type equality by `rfl` | `match2102` |
| 67 | Tonic miniF2F mirror valid #31 | `mathd_numbertheory_132` | Full type equality by `rfl` | `match2108` |
| 67 | Tonic miniF2F mirror test #286 | `mathd_numbertheory_345` | Full type equality by `rfl` | `match2110` |
| 67 | Cached miniF2F-v2s valid #42 | `mathd_numbertheory_345` | Full type equality by `rfl` | `match2104` |
| 67 | Cached miniF2F-v2s test #275 | `mathd_numbertheory_132` | Full type equality by `rfl` | `match2106` |
| 71 | Local miniF2F-v2s test prefixes #121 | `numbertheory_sqmod3in01d` | Round 3 proves peer | `match2067` |
| 71 | Cached miniF2F-v2s test #365 | `numbertheory_sqmod3in01d` | Round 3 proves peer | `match252` |
| 74 | Round 1 #497 | `lean_workbook_plus_4170` | Full type equality by `rfl` | `match2327` |
| 112 | Round 1 #186 | `lean_workbook_plus_1512` | Peer proves Round 3 | `match4` |
| 121 | Round 1 #165 | `lean_workbook_plus_1384` | Peer proves Round 3 | `match414` |
| 121 | Round 2 #424 | `lean_workbook_plus_18108` | Full type equality by `rfl` | `match452` |
| 143 | Round 1 #126 | `lean_workbook_plus_1017` | Full type equality by `rfl` | `match2121` |
| 143 | Round 2 #669 | `algebra_548169` | Full type equality by `rfl` | `match2128` |
| 143 | Historical miniF2F test #207 | `mathd_numbertheory_342` | Full type equality by `rfl` | `match2148` |
| 143 | Historical miniF2F valid #426 | `mathd_numbertheory_132` | Full type equality by `rfl` | `match2150` |
| 143 | cat-searcher miniF2F mirror test #42 | `mathd_numbertheory_345` | Full type equality by `rfl` | `match2144` |
| 143 | cat-searcher miniF2F mirror valid #275 | `mathd_numbertheory_132` | Full type equality by `rfl` | `match2146` |
| 143 | Local miniF2F-v2s test prefixes #31 | `mathd_numbertheory_132` | Full type equality by `rfl` | `match2134` |
| 143 | Round 3 (earlier index) #67 | `lean_workbook_plus_44993` | Full type equality by `rfl` | `match2120` |
| 143 | Tonic miniF2F mirror valid #31 | `mathd_numbertheory_132` | Full type equality by `rfl` | `match2140` |
| 143 | Tonic miniF2F mirror test #286 | `mathd_numbertheory_345` | Full type equality by `rfl` | `match2142` |
| 143 | Cached miniF2F-v2s valid #42 | `mathd_numbertheory_345` | Full type equality by `rfl` | `match2136` |
| 143 | Cached miniF2F-v2s test #275 | `mathd_numbertheory_132` | Full type equality by `rfl` | `match2138` |
| 146 | all327 clean dev #236 | `real_pair_dot_le_one` | Peer proves Round 3 | `match31` |
| 174 | Round 2 #18 | `lean_workbook_plus_14572` | Peer proves Round 3 | `match251` |
| 179 | Round 1 #549 | `lean_workbook_plus_4763` | Full type equality by `rfl` | `match33` |
| 181 | Round 2 #202 | `lean_workbook_plus_16244` | Round 3 proves peer | `match38` |
| 194 | Round 1 #953 | `lean_workbook_plus_8500` | Peer proves Round 3 | `match456` |
| 194 | Historical miniF2F test #82 | `imo_1964_p2` | Peer proves Round 3 | `match2075` |
| 194 | cat-searcher miniF2F mirror test #197 | `imo_1964_p2` | Peer proves Round 3 | `match2074` |
| 194 | Tonic miniF2F mirror test #442 | `imo_1964_p2` | Peer proves Round 3 | `match2073` |
| 194 | Cached miniF2F-v2s valid #198 | `imo_1964_p2` | Peer proves Round 3 | `match2054` |
| 206 | Round 1 #199 | `lean_workbook_plus_1577` | Full type equality by `rfl` | `match48` |
| 217 | Historical miniF2F valid #247 | `aime_1983_p9` | Full type equality by `rfl` | `match479` |
| 217 | cat-searcher miniF2F mirror valid #383 | `aime_1983_p9` | Full type equality by `rfl` | `match476` |
| 217 | Tonic miniF2F mirror valid #138 | `aime_1983_p9` | Full type equality by `rfl` | `match473` |
| 228 | Round 1 #718 | `lean_workbook_plus_6294` | Full type equality by `rfl` | `match51` |
| 236 | Round 1 #114 | `lean_workbook_plus_910` | Peer proves Round 3 | `match498` |
| 236 | Round 2 #401 | `lean_workbook_plus_17835` | Peer proves Round 3 | `match507` |
| 237 | Round 2 #233 | `lean_workbook_plus_16437` | Round 3 proves peer | `match511` |
| 237 | Historical miniF2F test #29 | `algebra_sqineq_at2malt1` | Round 3 proves peer | `match523` |
| 237 | cat-searcher miniF2F mirror test #47 | `algebra_sqineq_at2malt1` | Round 3 proves peer | `match520` |
| 237 | Tonic miniF2F mirror test #291 | `algebra_sqineq_at2malt1` | Round 3 proves peer | `match517` |
| 237 | Cached miniF2F-v2s valid #47 | `algebra_sqineq_at2malt1` | Round 3 proves peer | `match514` |
| 240 | Historical miniF2F valid #268 | `algebra_apb4leq8ta4pb4` | Round 3 proves peer | `match538` |
| 240 | cat-searcher miniF2F mirror valid #303 | `algebra_apb4leq8ta4pb4` | Round 3 proves peer | `match535` |
| 240 | Local miniF2F-v2s test prefixes #59 | `algebra_apb4leq8ta4pb4` | Round 3 proves peer | `match526` |
| 240 | Tonic miniF2F mirror valid #59 | `algebra_apb4leq8ta4pb4` | Round 3 proves peer | `match532` |
| 240 | Cached miniF2F-v2s test #303 | `algebra_apb4leq8ta4pb4` | Round 3 proves peer | `match529` |
| 249 | Round 2 #127 | `lean_workbook_plus_15528` | Peer proves Round 3 | `match192` |
| 256 | Round 1 #145 | `lean_workbook_plus_1244` | Peer proves Round 3 | `match570` |
| 256 | Round 2 #219 | `lean_workbook_plus_16333` | Round 3 proves peer | `match616` |
| 272 | Round 1 #3 | `lean_workbook_plus_24` | Peer proves Round 3 | `match1654` |
| 288 | Round 1 #118 | `lean_workbook_plus_966` | Round 3 proves peer | `match637` |
| 288 | Round 2 #4 | `lean_workbook_plus_14468` | Round 3 proves peer | `match652` |
| 302 | Round 2 #554 | `lean_workbook_plus_19216` | Round 3 proves peer | `match673` |
| 310 | Round 2 #362 | `lean_workbook_plus_17552` | Peer proves Round 3 | `match675` |
| 313 | Round 2 #1414 | `bus_passengers_count` | Full type equality by `rfl` | `match2332` |
| 318 | Round 1 #114 | `lean_workbook_plus_910` | Peer proves Round 3 | `match681` |
| 318 | Round 2 #401 | `lean_workbook_plus_17835` | Peer proves Round 3 | `match690` |
| 322 | Round 1 #1401 | `RealInequality` | Peer proves Round 3 | `match705` |
| 326 | Round 1 #126 | `lean_workbook_plus_1017` | Full type equality by `rfl` | `match2154` |
| 326 | Round 2 #669 | `algebra_548169` | Full type equality by `rfl` | `match2161` |
| 326 | Historical miniF2F test #207 | `mathd_numbertheory_342` | Full type equality by `rfl` | `match2181` |
| 326 | Historical miniF2F valid #426 | `mathd_numbertheory_132` | Full type equality by `rfl` | `match2183` |
| 326 | cat-searcher miniF2F mirror test #42 | `mathd_numbertheory_345` | Full type equality by `rfl` | `match2177` |
| 326 | cat-searcher miniF2F mirror valid #275 | `mathd_numbertheory_132` | Full type equality by `rfl` | `match2179` |
| 326 | Local miniF2F-v2s test prefixes #31 | `mathd_numbertheory_132` | Full type equality by `rfl` | `match2167` |
| 326 | Round 3 (earlier index) #67 | `lean_workbook_plus_44993` | Full type equality by `rfl` | `match2152` |
| 326 | Tonic miniF2F mirror valid #31 | `mathd_numbertheory_132` | Full type equality by `rfl` | `match2173` |
| 326 | Tonic miniF2F mirror test #286 | `mathd_numbertheory_345` | Full type equality by `rfl` | `match2175` |
| 326 | Cached miniF2F-v2s valid #42 | `mathd_numbertheory_345` | Full type equality by `rfl` | `match2169` |
| 326 | Cached miniF2F-v2s test #275 | `mathd_numbertheory_132` | Full type equality by `rfl` | `match2171` |
| 334 | Round 1 #126 | `lean_workbook_plus_1017` | Full type equality by `rfl` | `match2188` |
| 334 | Round 2 #669 | `algebra_548169` | Full type equality by `rfl` | `match2195` |
| 334 | Historical miniF2F test #207 | `mathd_numbertheory_342` | Full type equality by `rfl` | `match2215` |
| 334 | Historical miniF2F valid #426 | `mathd_numbertheory_132` | Full type equality by `rfl` | `match2217` |
| 334 | cat-searcher miniF2F mirror test #42 | `mathd_numbertheory_345` | Full type equality by `rfl` | `match2211` |
| 334 | cat-searcher miniF2F mirror valid #275 | `mathd_numbertheory_132` | Full type equality by `rfl` | `match2213` |
| 334 | Local miniF2F-v2s test prefixes #31 | `mathd_numbertheory_132` | Full type equality by `rfl` | `match2201` |
| 334 | Round 3 (earlier index) #67 | `lean_workbook_plus_44993` | Full type equality by `rfl` | `match2185` |
| 334 | Tonic miniF2F mirror valid #31 | `mathd_numbertheory_132` | Full type equality by `rfl` | `match2207` |
| 334 | Tonic miniF2F mirror test #286 | `mathd_numbertheory_345` | Full type equality by `rfl` | `match2209` |
| 334 | Cached miniF2F-v2s valid #42 | `mathd_numbertheory_345` | Full type equality by `rfl` | `match2203` |
| 334 | Cached miniF2F-v2s test #275 | `mathd_numbertheory_132` | Full type equality by `rfl` | `match2205` |
| 342 | all327 clean dev #308 | `twoCoordinate_cauchy` | Peer proves Round 3 | `match250` |
| 343 | Round 1 #483 | `lean_workbook_plus_4048` | Peer proves Round 3 | `match708` |
| 346 | Round 1 #4 | `lean_workbook_plus_26` | Full type equality by `rfl` | `match2333` |
| 356 | Round 1 #444 | `lean_workbook_plus_3670` | Round 3 proves peer | `match712` |
| 366 | Local ProofNet-Verified prefixes #58 | `Rudin_exercise_1_13` | Full type equality by `rfl` | `match253` |
| 372 | Round 1 #5 | `lean_workbook_plus_33` | Round 3 proves peer | `match715` |
| 372 | Round 2 #244 | `lean_workbook_plus_16520` | Peer proves Round 3 | `match720` |
| 405 | Round 1 #1401 | `RealInequality` | Peer proves Round 3 | `match735` |
| 423 | Round 2 #711 | `algebra_567980` | Peer proves Round 3 | `match1777` |
| 434 | Historical miniF2F test #199 | `mathd_numbertheory_299` | Full type equality by `rfl` | `match2340` |
| 434 | cat-searcher miniF2F mirror test #14 | `mathd_numbertheory_299` | Full type equality by `rfl` | `match2338` |
| 434 | Tonic miniF2F mirror test #257 | `mathd_numbertheory_299` | Full type equality by `rfl` | `match2336` |
| 434 | Cached miniF2F-v2s valid #13 | `mathd_numbertheory_299` | Full type equality by `rfl` | `match2334` |
| 448 | Round 1 #198 | `lean_workbook_plus_1576` | Round 3 proves peer | `match65` |
| 457 | Round 1 #145 | `lean_workbook_plus_1244` | Round 3 proves peer | `match739` |
| 457 | Round 2 #219 | `lean_workbook_plus_16333` | Round 3 proves peer | `match784` |
| 461 | Round 2 #1484 | `product_from_sum_and_sum_of_squares` | Full type equality by `rfl` | `match66` |
| 462 | Round 2 #92 | `lean_workbook_plus_15185` | Peer proves Round 3 | `match1795` |
| 471 | Round 1 #293 | `lean_workbook_plus_2378` | Full type equality by `rfl` | `match69` |
| 471 | Historical miniF2F valid #485 | `numbertheory_sqmod4in01d` | Full type equality by `rfl` | `match2063` |
| 471 | cat-searcher miniF2F mirror valid #271 | `numbertheory_sqmod4in01d` | Full type equality by `rfl` | `match2062` |
| 471 | Local miniF2F-v2s test prefixes #27 | `numbertheory_sqmod4in01d` | Full type equality by `rfl` | `match72` |
| 471 | Tonic miniF2F mirror valid #27 | `numbertheory_sqmod4in01d` | Full type equality by `rfl` | `match2061` |
| 471 | Cached miniF2F-v2s test #271 | `numbertheory_sqmod4in01d` | Full type equality by `rfl` | `match75` |
| 473 | Round 3 (earlier index) #166 | `lean_workbook_plus_46043` | Full type equality by `rfl` | `match2033` |
| 476 | Round 1 #180 | `lean_workbook_plus_1476` | Peer proves Round 3 | `match79` |
| 476 | Round 2 #219 | `lean_workbook_plus_16333` | Peer proves Round 3 | `match834` |
| 494 | Round 1 #349 | `lean_workbook_plus_2941` | Round 3 proves peer | `match98` |
| 496 | Historical miniF2F valid #276 | `algebra_xmysqpymzsqpzmxsqeqxyz_xpypzp6dvdx3y3z3` | Full type equality by `rfl` | `match851` |
| 496 | cat-searcher miniF2F mirror valid #286 | `algebra_xmysqpymzsqpzmxsqeqxyz_xpypzp6dvdx3y3z3` | Full type equality by `rfl` | `match848` |
| 496 | Local miniF2F-v2s test prefixes #42 | `algebra_xmysqpymzsqpzmxsqeqxyz_xpypzp6dvdx3y3z3` | Full type equality by `rfl` | `match99` |
| 496 | Tonic miniF2F mirror valid #42 | `algebra_xmysqpymzsqpzmxsqeqxyz_xpypzp6dvdx3y3z3` | Full type equality by `rfl` | `match845` |
| 496 | Cached miniF2F-v2s test #286 | `algebra_xmysqpymzsqpzmxsqeqxyz_xpypzp6dvdx3y3z3` | Full type equality by `rfl` | `match102` |
| 508 | Round 2 #98 | `lean_workbook_plus_15267` | Peer proves Round 3 | `match855` |
| 511 | Round 1 #145 | `lean_workbook_plus_1244` | Peer proves Round 3 | `match858` |
| 511 | Round 2 #219 | `lean_workbook_plus_16333` | Peer proves Round 3 | `match903` |
| 521 | Round 1 #776 | `lean_workbook_plus_6819` | Round 3 proves peer | `match1836` |
| 525 | Historical miniF2F valid #268 | `algebra_apb4leq8ta4pb4` | Round 3 proves peer | `match934` |
| 525 | cat-searcher miniF2F mirror valid #303 | `algebra_apb4leq8ta4pb4` | Round 3 proves peer | `match931` |
| 525 | Local miniF2F-v2s test prefixes #59 | `algebra_apb4leq8ta4pb4` | Round 3 proves peer | `match922` |
| 525 | Tonic miniF2F mirror valid #59 | `algebra_apb4leq8ta4pb4` | Round 3 proves peer | `match928` |
| 525 | Cached miniF2F-v2s test #303 | `algebra_apb4leq8ta4pb4` | Peer proves Round 3 | `match2052` |
| 536 | Round 1 #100 | `lean_workbook_plus_834` | Round 3 proves peer | `match937` |
| 536 | Round 2 #462 | `lean_workbook_plus_18409` | Peer proves Round 3 | `match954` |
| 547 | Round 1 #786 | `lean_workbook_plus_6923` | Peer proves Round 3 | `match960` |
| 560 | Round 1 #165 | `lean_workbook_plus_1384` | Peer proves Round 3 | `match966` |
| 560 | Round 2 #219 | `lean_workbook_plus_16333` | Round 3 proves peer | `match1009` |
| 583 | Round 1 #301 | `lean_workbook_plus_2438` | Peer proves Round 3 | `match1026` |
| 583 | Round 2 #382 | `lean_workbook_plus_17710` | Peer proves Round 3 | `match1029` |
| 589 | Round 3 (earlier index) #307 | `lean_workbook_plus_47393` | Full type equality by `rfl` | `match2331` |
| 592 | Round 1 #118 | `lean_workbook_plus_966` | Peer proves Round 3 | `match1035` |
| 592 | Round 2 #295 | `lean_workbook_plus_16958` | Peer proves Round 3 | `match1059` |
| 597 | Round 1 #29 | `lean_workbook_plus_140` | Peer proves Round 3 | `match2047` |
| 604 | Round 1 #140 | `lean_workbook_plus_1190` | Peer proves Round 3 | `match1083` |
| 604 | Round 2 #4 | `lean_workbook_plus_14468` | Peer proves Round 3 | `match1098` |
| 605 | Round 1 #507 | `lean_workbook_plus_4292` | Peer proves Round 3 | `match1888` |
| 605 | Historical miniF2F test #16 | `algebra_9onxpypzleqsum2onxpy` | Round 3 proves peer | `match1129` |
| 605 | cat-searcher miniF2F mirror test #121 | `algebra_9onxpypzleqsum2onxpy` | Round 3 proves peer | `match1126` |
| 605 | Tonic miniF2F mirror test #366 | `algebra_9onxpypzleqsum2onxpy` | Round 3 proves peer | `match1123` |
| 605 | Cached miniF2F-v2s valid #122 | `algebra_9onxpypzleqsum2onxpy` | Peer proves Round 3 | `match246` |
| 607 | Round 2 #1054 | `algebra_1` | Full type equality by `rfl` | `match108` |
| 609 | Round 1 #198 | `lean_workbook_plus_1576` | Round 3 proves peer | `match2049` |
| 615 | Round 1 #935 | `lean_workbook_plus_8351` | Round 3 proves peer | `match1917` |
| 615 | Round 2 #4 | `lean_workbook_plus_14468` | Peer proves Round 3 | `match1149` |
| 617 | Round 1 #176 | `lean_workbook_plus_1461` | Peer proves Round 3 | `match1173` |
| 617 | Round 2 #86 | `lean_workbook_plus_15108` | Round 3 proves peer | `match2051` |
| 621 | Round 1 #318 | `lean_workbook_plus_2623` | Round 3 proves peer | `match113` |
| 629 | Round 2 #536 | `lean_workbook_plus_19043` | Peer proves Round 3 | `match2050` |
| 631 | Round 2 #133 | `lean_workbook_plus_15592` | Peer proves Round 3 | `match2048` |
| 642 | all327 clean dev #308 | `twoCoordinate_cauchy` | Peer proves Round 3 | `match243` |
| 647 | Round 1 #127 | `lean_workbook_plus_1018` | Full type equality by `rfl` | `match114` |
| 647 | Round 2 #462 | `lean_workbook_plus_18409` | Peer proves Round 3 | `match1191` |
| 648 | Round 1 #127 | `lean_workbook_plus_1018` | Full type equality by `rfl` | `match1196` |
| 648 | Round 2 #462 | `lean_workbook_plus_18409` | Peer proves Round 3 | `match1212` |
| 648 | Round 3 (earlier index) #647 | `lean_workbook_plus_50747` | Full type equality by `rfl` | `match2342` |
| 649 | Round 1 #137 | `lean_workbook_plus_1162` | Round 3 proves peer | `match1216` |
| 649 | Round 2 #279 | `lean_workbook_plus_16805` | Peer proves Round 3 | `match1224` |
| 664 | Round 1 #145 | `lean_workbook_plus_1244` | Peer proves Round 3 | `match1230` |
| 664 | Round 2 #219 | `lean_workbook_plus_16333` | Peer proves Round 3 | `match1275` |
| 677 | Round 1 #493 | `lean_workbook_plus_4148` | Peer proves Round 3 | `match1293` |
| 677 | Round 2 #137 | `lean_workbook_plus_15636` | Peer proves Round 3 | `match124` |
| 687 | Round 1 #145 | `lean_workbook_plus_1244` | Peer proves Round 3 | `match1296` |
| 687 | Round 2 #219 | `lean_workbook_plus_16333` | Peer proves Round 3 | `match1341` |
| 710 | Round 3 (earlier index) #709 | `ComplexSquare` | Peer proves Round 3 | `match2059` |
| 727 | Round 3 (earlier index) #726 | `prove` | Full type equality by `rfl` | `match2034` |
| 767 | Round 3 (earlier index) #766 | `q` | Full type equality by `rfl` | `match2035` |
| 773 | Round 2 #135 | `lean_workbook_plus_15620` | Full type equality by `rfl` | `match2343` |
| 773 | Historical miniF2F test #230 | `mathd_numbertheory_728` | Full type equality by `rfl` | `match2347` |
| 773 | cat-searcher miniF2F mirror test #61 | `mathd_numbertheory_728` | Full type equality by `rfl` | `match2346` |
| 773 | Tonic miniF2F mirror test #306 | `mathd_numbertheory_728` | Full type equality by `rfl` | `match2345` |
| 780 | Round 3 (earlier index) #778 | `algebraic_eq` | Full type equality by `rfl` | `match2036` |
| 784 | Round 1 #126 | `lean_workbook_plus_1017` | Full type equality by `rfl` | `match2223` |
| 784 | Round 2 #669 | `algebra_548169` | Full type equality by `rfl` | `match2230` |
| 784 | Historical miniF2F test #207 | `mathd_numbertheory_342` | Full type equality by `rfl` | `match2250` |
| 784 | Historical miniF2F valid #426 | `mathd_numbertheory_132` | Full type equality by `rfl` | `match2252` |
| 784 | cat-searcher miniF2F mirror test #42 | `mathd_numbertheory_345` | Full type equality by `rfl` | `match2246` |
| 784 | cat-searcher miniF2F mirror valid #275 | `mathd_numbertheory_132` | Full type equality by `rfl` | `match2248` |
| 784 | Local miniF2F-v2s test prefixes #31 | `mathd_numbertheory_132` | Full type equality by `rfl` | `match2236` |
| 784 | Round 3 (earlier index) #67 | `lean_workbook_plus_44993` | Full type equality by `rfl` | `match2219` |
| 784 | Tonic miniF2F mirror valid #31 | `mathd_numbertheory_132` | Full type equality by `rfl` | `match2242` |
| 784 | Tonic miniF2F mirror test #286 | `mathd_numbertheory_345` | Full type equality by `rfl` | `match2244` |
| 784 | Cached miniF2F-v2s valid #42 | `mathd_numbertheory_345` | Full type equality by `rfl` | `match2238` |
| 784 | Cached miniF2F-v2s test #275 | `mathd_numbertheory_132` | Full type equality by `rfl` | `match2240` |
| 802 | Round 1 #165 | `lean_workbook_plus_1384` | Peer proves Round 3 | `match1362` |
| 802 | Round 2 #424 | `lean_workbook_plus_18108` | Full type equality by `rfl` | `match135` |
| 802 | Round 3 (earlier index) #121 | `lean_workbook_plus_45517` | Full type equality by `rfl` | `match2330` |
| 816 | all327 clean dev #250 | `floor_add_carry` | Peer proves Round 3 | `match244` |
| 846 | Round 3 (earlier index) #845 | `abs_diff` | Full type equality by `rfl` | `match2037` |
| 848 | Round 1 #580 | `lean_workbook_plus_5161` | Full type equality by `rfl` | `match141` |
| 872 | Round 3 (earlier index) #871 | `prove` | Full type equality by `rfl` | `match2038` |
| 896 | Round 1 #574 | `lean_workbook_plus_5035` | Round 3 proves peer | `match146` |
| 923 | Round 3 (earlier index) #922 | `age_sum` | Full type equality by `rfl` | `match2039` |
| 927 | Round 3 (earlier index) #926 | `prove` | Full type equality by `rfl` | `match2040` |
| 928 | Round 2 #982 | `tan_sum` | Peer proves Round 3 | `match248` |
| 941 | Round 3 (earlier index) #940 | `n` | Full type equality by `rfl` | `match2348` |
| 944 | Round 3 (earlier index) #943 | `algebra_586944` | Peer proves Round 3 | `match2055` |
| 945 | Round 3 (earlier index) #943 | `algebra_586944` | Peer proves Round 3 | `match2056` |
| 946 | Round 3 (earlier index) #943 | `algebra_586944` | Peer proves Round 3 | `match2057` |
| 947 | Round 3 (earlier index) #943 | `algebra_586944` | Peer proves Round 3 | `match2058` |
| 952 | Round 3 (earlier index) #951 | `estimate_time` | Full type equality by `rfl` | `match2041` |
| 976 | Round 3 (earlier index) #975 | `prove1` | Full type equality by `rfl` | `match2042` |
| 991 | Round 1 #126 | `lean_workbook_plus_1017` | Full type equality by `rfl` | `match2259` |
| 991 | Round 2 #669 | `algebra_548169` | Full type equality by `rfl` | `match2266` |
| 991 | Historical miniF2F test #207 | `mathd_numbertheory_342` | Full type equality by `rfl` | `match2286` |
| 991 | Historical miniF2F valid #426 | `mathd_numbertheory_132` | Full type equality by `rfl` | `match2288` |
| 991 | cat-searcher miniF2F mirror test #42 | `mathd_numbertheory_345` | Full type equality by `rfl` | `match2282` |
| 991 | cat-searcher miniF2F mirror valid #275 | `mathd_numbertheory_132` | Full type equality by `rfl` | `match2284` |
| 991 | Local miniF2F-v2s test prefixes #31 | `mathd_numbertheory_132` | Full type equality by `rfl` | `match2272` |
| 991 | Round 3 (earlier index) #67 | `lean_workbook_plus_44993` | Full type equality by `rfl` | `match2254` |
| 991 | Tonic miniF2F mirror valid #31 | `mathd_numbertheory_132` | Full type equality by `rfl` | `match2278` |
| 991 | Tonic miniF2F mirror test #286 | `mathd_numbertheory_345` | Full type equality by `rfl` | `match2280` |
| 991 | Cached miniF2F-v2s valid #42 | `mathd_numbertheory_345` | Full type equality by `rfl` | `match2274` |
| 991 | Cached miniF2F-v2s test #275 | `mathd_numbertheory_132` | Full type equality by `rfl` | `match2276` |
| 1055 | Round 1 #126 | `lean_workbook_plus_1017` | Full type equality by `rfl` | `match2296` |
| 1055 | Round 2 #669 | `algebra_548169` | Full type equality by `rfl` | `match2303` |
| 1055 | Historical miniF2F test #207 | `mathd_numbertheory_342` | Full type equality by `rfl` | `match2323` |
| 1055 | Historical miniF2F valid #426 | `mathd_numbertheory_132` | Full type equality by `rfl` | `match2325` |
| 1055 | cat-searcher miniF2F mirror test #42 | `mathd_numbertheory_345` | Full type equality by `rfl` | `match2319` |
| 1055 | cat-searcher miniF2F mirror valid #275 | `mathd_numbertheory_132` | Full type equality by `rfl` | `match2321` |
| 1055 | Local miniF2F-v2s test prefixes #31 | `mathd_numbertheory_132` | Full type equality by `rfl` | `match2309` |
| 1055 | Round 3 (earlier index) #67 | `lean_workbook_plus_44993` | Full type equality by `rfl` | `match2290` |
| 1055 | Tonic miniF2F mirror valid #31 | `mathd_numbertheory_132` | Full type equality by `rfl` | `match2315` |
| 1055 | Tonic miniF2F mirror test #286 | `mathd_numbertheory_345` | Full type equality by `rfl` | `match2317` |
| 1055 | Cached miniF2F-v2s valid #42 | `mathd_numbertheory_345` | Full type equality by `rfl` | `match2311` |
| 1055 | Cached miniF2F-v2s test #275 | `mathd_numbertheory_132` | Full type equality by `rfl` | `match2313` |
| 1087 | Round 3 (earlier index) #1086 | `sin_sum` | Full type equality by `rfl` | `match2043` |
| 1104 | Round 3 (earlier index) #1103 | `Real.logb_10` | Full type equality by `rfl` | `match2044` |
| 1110 | Round 3 (earlier index) #1109 | `logb3` | Full type equality by `rfl` | `match2045` |
| 1114 | Historical miniF2F test #228 | `mathd_numbertheory_66` | Full type equality by `rfl` | `match2354` |
| 1114 | Historical miniF2F valid #434 | `mathd_numbertheory_200` | Full type equality by `rfl` | `match2355` |
| 1114 | cat-searcher miniF2F mirror test #202 | `mathd_numbertheory_66` | Full type equality by `rfl` | `match2352` |
| 1114 | cat-searcher miniF2F mirror valid #295 | `mathd_numbertheory_200` | Full type equality by `rfl` | `match2353` |
| 1114 | Tonic miniF2F mirror valid #51 | `mathd_numbertheory_200` | Full type equality by `rfl` | `match2350` |
| 1114 | Tonic miniF2F mirror test #447 | `mathd_numbertheory_66` | Full type equality by `rfl` | `match2351` |
| 1114 | Cached miniF2F-v2s valid #203 | `mathd_numbertheory_66` | Full type equality by `rfl` | `match2349` |
| 1157 | Cached miniF2F-v2s valid #212 | `numbertheory_aoddbdiv4asqpbsqmod8eq1` | Peer proves Round 3 | `match247` |

## Reproduction fingerprints

| Artifact | SHA-256 |
|---|---|
| [Lean 4.34.1 executable](/mnt/rsi-lab/toolchains/elan/toolchains/leanprover--lean4---v4.34.1/bin/lean) | `e8baaa71855a616dc351028f3ad2200051b0671f423a1696a100e809302d5550` |
| [Mathlib tuple object](/opt/research_cache/oai_kernel_v4341/.lake/packages/mathlib/.lake/build/lib/lean/Mathlib/Data/Fin/Tuple/Basic.olean) | `3401cd026447514de8b674e9fde2d1f5d88e50a78ea7a763f398ad923f4bfbb2` |
| [Round 3](/mnt/rsi-lab/work/f01_heavy_train/ei1_data_v2/ei3_round3_1200_highyield_apache_clean.json) | `a4a93daa9deed7f6e874bbe2f184670a4d7bb20e557334cef49548e5043d8543` |
| [Round 1](/mnt/rsi-lab/work/f01_heavy_train/ei1_data_v2/ei1_mega_astra9e_cleared.json) | `c5618d7198def7c1a4dfe72e690d9c00f80e7085a905e57d0a2f0941aacc3d3f` |
| [Round 2](/mnt/rsi-lab/work/f01_heavy_train/ei1_data_v2/ei2_round2_1500_apache_clean.json) | `2748ce264c92ccbff151cddfae2a5227ba1eae592968cf3ae009ed2f31bad95f` |
| [Cached miniF2F-v2s](/mnt/rsi-lab/work/f01_heavy_train/external_eval_cache/repos/miniF2F_v2/datasets/miniF2F_v2s.jsonl) | `c22f9f7fbd72fda095c0284a891d97bd97b3e48ed413ac518de7fca49d5fcaa5` |
| [Local miniF2F test](/mnt/rsi-lab/checkpoints/f01_qwen25_15b_lean4_heavy/external_eval_w15/Base_minif2f_v2s_test.jsonl) | `686774eaae6fecf425deefce2dfd6e07b8f660dbe418404868a6495597f7b0a0` |
| [Local ProofNet](/mnt/rsi-lab/checkpoints/f01_qwen25_15b_lean4_heavy/external_eval_w15/Base_proofnet_verified.jsonl) | `b83cd6df5501074f2ce38976b67a0327505db741a60d420174457ef0863ce360` |
| [all327 dev manifest](/mnt/rsi-lab/work/f02_rec_artifacts/f02_dev_preflight_manifest.json) | `d921b32ac5747accd8ec6bfde77f4133543e0573da2ddb230c42f6dfae9b674e` |

## Replay the certificates

The command reads this Markdown file, prepends the common Lean definitions to each independent certificate group and feeds each group to the pinned compiler on stdin. The declarations labeled `R`, `A` and `B` preserve the frozen Round 3, Round 1 and Round 2 types. The other prefixes identify the roster named in the comparison table. Declaring the statement types as axioms makes proof dependencies visible to `#print axioms`.

```bash
export CUDA_VISIBLE_DEVICES=""
nice -n 10 python3 -B - <<'PY'
from pathlib import Path
import os, re, subprocess

report = Path("/mnt/rsi-lab/work/f02_rec_artifacts/benchmark_research_2026/audit_wave9h_ei3_round3_cache_astra_xhigh.md")
lean = "/mnt/rsi-lab/toolchains/elan/toolchains/leanprover--lean4---v4.34.1/bin/lean"
packages = Path("/opt/research_cache/oai_kernel_v4341/.lake/packages")
env = dict(os.environ, CUDA_VISIBLE_DEVICES="",
           LEAN_PATH=":".join(str(p) for p in sorted(packages.glob("*/.lake/build/lib/lean"))))
units = re.findall(r"^```lean\n(.*?)^```$", report.read_text(), re.M | re.S)
assert len(units) == 26
import hashlib, json
from collections import Counter

frozen = Path("/mnt/rsi-lab/work/f01_heavy_train/ei1_data_v2/ei3_round3_1200_highyield_apache_clean.json")
expected = "a4a93daa9deed7f6e874bbe2f184670a4d7bb20e557334cef49548e5043d8543"
assert hashlib.sha256(frozen.read_bytes()).hexdigest() == expected
base = json.loads(frozen.read_bytes())["targets"]
assert Counter(t["source_module"] for t in base) == {"LeanWorkbook.Proved.R3": 700, "FineLeanCorpus.R3.d1": 500}
for unit in units[1:]:
    for row_id in set(re.findall(r"^axiom R(\d+)\b", unit, re.M)):
        row = base[int(row_id)]
        signature = re.sub(r"^(?:theorem|lemma)\s+[^\s:({\[]+", "axiom R" + row_id, row["header"], count=1)
        signature = re.sub(r"\s*:=\s*by\s*$", "", signature)
        assert "section\n" + "\n".join(row["open_lines"]) + "\n" + signature + "\nend\n" in unit, row_id

total = 0
for index, unit in enumerate(units[1:], 1):
    source = units[0] + "\n" + unit
    result = subprocess.run([lean, "-j1", "--stdin"], input=source, text=True,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env)
    if result.returncode or re.search(r"^<stdin>:\d+:\d+: (error|warning)", result.stdout, re.M):
        raise SystemExit(f"Unit {index} failed\n{result.stdout}")
    peers = dict(re.findall(r"^#uses (\w+) (\w+)$", unit, re.M))
    wanted = set(re.findall(r"^#print axioms (\w+)$", unit, re.M))
    seen = set()
    for name, listing in re.findall(
        r"^'(\w+)' (?:depends on axioms: \[([^\]]*)\]|does not depend on any axioms)",
        result.stdout, re.M
    ):
        axioms = set(listing.split(", ")) - {""}
        peer = {peers[name]} if name in peers else set()
        assert peer <= axioms <= peer | {"propext", "Classical.choice", "Quot.sound"}, (name, axioms)
        seen.add(name)
    assert seen == wanted, (index, wanted - seen)
    total += len(seen)
assert hashlib.sha256(frozen.read_bytes()).hexdigest() == expected
print(f"Verified {total} certificates in {len(units)-1} Lean units")
PY
```

### Common Lean definitions

```lean
import Mathlib
import Lean
set_option linter.all false
set_option warn.sorry false
set_option maxHeartbeats 800000
set_option maxRecDepth 8192
open Lean Elab Meta in
elab "w9type% " id:ident : term => do
  inferType (← mkConstWithFreshMVarLevels id.getId)
open Lean Elab Meta in
elab "w9false% " id:ident : term => do
  let t ← inferType (← mkConstWithFreshMVarLevels id.getId)
  forallTelescope t fun xs _ => mkForallFVars xs (mkConst `False)
open Lean Elab Meta in
elab "w9lhs% " id:ident : term => do
  let c ← mkConstWithFreshMVarLevels id.getId
  forallTelescope (← inferType c) fun xs b => do
    unless b.isAppOfArity `Eq 3 do throwError "expected equality"
    mkLambdaFVars xs b.getAppArgs[1]!
open Lean Elab Command Meta in
elab "#uses " th:ident peer:ident : command => liftTermElabM do
  let .thmInfo info ← getConstInfo th.getId | throwError "expected theorem"
  let v ← zetaReduce (← Core.betaReduce info.value)
  unless (← Core.betaReduce v).getUsedConstants.contains peer.getId do
    throwError "unused peer {peer.getId}"
```

### Row checks · 1

```lean
section
open Real Nat BigOperators
axiom R3 (x : ℕ → ℝ) (n : ℕ) (hx: x 1 = 1) (hn: ∀ n, (x n)^2 + 1 = (n + 1) * (x (n + 1))^2) : ∃ f : ℕ → ℝ, ∀ n, x n = f n
end
section
open Real Nat BigOperators
axiom R4 (x : ℕ → ℕ) (a : ℕ → ℕ) (b : ℕ → ℕ) (n : ℕ) (h₀ : x n = a n ^ 2 + b n ^ 2) (h₁ : a n = 5 * (a (n - 1) - a (n - 2)) + a (n - 3)) (h₂ : a 0 = 0) (h₃ : a 1 = 0) (h₄ : a 2 = 2) (h₅ : b n = a n + 1) : x n = a n ^ 2 + b n ^ 2
end
section
open Real Nat BigOperators
axiom R14 : ∀ x ∈ Set.Ioo 0 1, ∃ n : ℤ, 1/3 ≤ Int.fract n * x ∧ Int.fract n * x < 1/2
end
section
open Real Nat BigOperators
axiom R26 (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) (habc : a * b * c = 1) (h : a^2 + b^2 + c^2 = 1) : a^3 / (b^2 + c) + b^3 / (c^2 + a) + c^3 / (a^2 + b) ≥ Real.sqrt 3 / (1 + a + b + c)
end
section
open Real Nat BigOperators
axiom R30 (f : ℕ → ℕ) (hf: ∀ n, n > 0 → f (2 * n) = 2 * n - 1) : ∀ n, n > 0 → f (2 * n) = 2 * n - 1
end
section
open Real Nat BigOperators
axiom R32 (x : ℝ) (hx : 0 < x) : (27 + 8 * x)^(1/3) < (1 + x)^(1/3) + (1 + 8 * x)^(1/3)
end
section
open Real Nat BigOperators
axiom R74 (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) : (a^4 / (b^2 + b * c + c^2))^(1/5) + (b^4 / (c^2 + c * a + a^2))^(1/5) + (c^4 / (a^2 + a * b + b^2))^(1/5) ≥ (27 * (a * b + b * c + c * a))^(1/5)
end
section
open Real Nat BigOperators
axiom R75 (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) (habc : a * b * c = 1) (h : a^2 + b^2 + c^2 = 1) : a / (a^3 + b * c) + b / (b^3 + c * a) + c / (c^3 + a * b) > 3
end
section
open Real Nat BigOperators
axiom R87 (a b c : ℝ) (ha : 0 ≤ a) (hb : 0 ≤ b) (hc : 0 ≤ c) (habc : a * b * c = 1) : a / (a + 1) + 3 * b / (b + 1) + 3 * c / (c + 1) = 1 → a * b * c ≤ 1 / 120
end
section
open Real Nat BigOperators
axiom R138 (P r t : ℝ) : P * r * t = P * r * t
end
section
open Real Nat BigOperators
axiom R148 (a b c : ℝ) (ha : 0 ≤ a) (hb : 0 ≤ b) (hc : 0 ≤ c) : (a / (4 * a + 5 * b))^(1 / 2) + (b / (4 * b + 5 * c))^(1 / 2) + (c / (4 * c + 5 * a))^(1 / 2) ≥ 5 / 6
end
section
open Real Nat BigOperators
axiom R151 (θ : ℝ) (k : ℤ) : θ = π/6 + π*k/2 ↔ θ = π/6 + π*k/2
end
section
open Real Nat BigOperators
axiom R154 (x : ℝ) : 2 * Real.cos 2 * x = Real.sin x * Real.cos 2 * x + Real.sqrt 3 * Real.cos 2 * x * Real.cos x ↔ 2 * Real.cos 2 * x = Real.sin x * Real.cos 2 * x + Real.sqrt 3 * Real.cos 2 * x * Real.cos x
end
section
open Real Nat BigOperators
axiom R155 (x : ℝ) (f : ℝ → ℝ) (hf: f x = (sin x ^ 2 * (1 - sin x)) / (1 + sin x ^ 2)) : f x = (sin x ^ 2 * (1 - sin x)) / (1 + sin x ^ 2)
end
section
open Real Nat BigOperators
axiom R156 (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) (habc : a * b * c = 1) (h : a^2 + b^2 + c^2 = 1) : a / (b^2 + c^2) + b / (a^2 + c^2) + c / (a^2 + b^2) ≥ 3 / 2 * Real.sqrt 3
end
section
open Real Nat BigOperators
axiom R161 (a b c : ℝ) (ha : a > 0) (hb : b > 0) (hc : c > 0) (hab : a * b * c = 1) (h : a^2 + b^2 + c^2 = 3 / 2) : 1 / a + 1 / b - 1 / c ≤ 3 / (4 * a * b * c)
end
section
open Real Nat BigOperators
axiom R177 (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) (hab : a + b + c = 6) : 2 * (b * (a + c))^(1 / 3) + 2 * (a * (b + c))^(1 / 3) + 2 * (c * (a + b))^(1 / 3) + 3 * (2 / 3 * (a ^ 2 + b ^ 2 + c ^ 2))^(1 / 3) ≤ 18
end
section
open Real Nat BigOperators
axiom R182 (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) (habc : a + b + c = 1) (h : (a + b) * (b + c) * (c + a) = 1) : a * b + b * c + c * a ≤ 3 / 4
end
set_option maxHeartbeats 55000 in
theorem wit3 : w9type% R3 := by
  intro x n _ _
  exact ⟨x, fun _ => rfl⟩
#print axioms wit3
set_option maxHeartbeats 55000 in
theorem taut4 : w9type% R4 := by
  intros
  first | assumption
#print axioms taut4
set_option maxHeartbeats 55000 in
theorem grind14 : w9false% R14 := by
  intros
  try (casesm* _ ∧ _)
  grind (splits := 2)
#print axioms grind14
set_option maxHeartbeats 55000 in
theorem vac26 : w9false% R26 := by
  intro a b c ha hb hc hp hs
  have A : a < 1 := by nlinarith [sq_nonneg (a-1), sq_pos_of_pos hb, sq_nonneg c]
  have B : b < 1 := by nlinarith [sq_nonneg (b-1), sq_pos_of_pos hc, sq_nonneg a]
  have C : c < 1 := by nlinarith [sq_nonneg (c-1), sq_pos_of_pos ha, sq_nonneg b]
  have ab : a*b < 1 := by nlinarith [mul_pos (sub_pos.mpr A) hb]
  nlinarith [mul_pos (sub_pos.mpr ab) hc]
#print axioms vac26
set_option maxHeartbeats 55000 in
theorem echo30 : w9type% R30 := by
  intro f h
  exact h
#print axioms echo30
set_option maxHeartbeats 55000 in
theorem zeroexp32 : w9type% R32 := by
  intros
  norm_num
#print axioms zeroexp32
set_option maxHeartbeats 55000 in
theorem zeroexp74 : w9type% R74 := by
  intros
  norm_num
#print axioms zeroexp74
set_option maxHeartbeats 55000 in
theorem vac75 : w9false% R75 := by
  intro a b c ha hb hc hp hs
  have A : a < 1 := by nlinarith [sq_nonneg (a-1), sq_pos_of_pos hb, sq_nonneg c]
  have B : b < 1 := by nlinarith [sq_nonneg (b-1), sq_pos_of_pos hc, sq_nonneg a]
  have C : c < 1 := by nlinarith [sq_nonneg (c-1), sq_pos_of_pos ha, sq_nonneg b]
  have ab : a*b < 1 := by nlinarith [mul_pos (sub_pos.mpr A) hb]
  nlinarith [mul_pos (sub_pos.mpr ab) hc]
#print axioms vac75
set_option maxHeartbeats 55000 in
theorem vac87 : w9false% R87 := by
  intro a b c ha hb hc hp h
  field_simp [show a+1 ≠ 0 by linarith, show b+1 ≠ 0 by linarith, show c+1 ≠ 0 by linarith] at h
  nlinarith [mul_nonneg ha hb, mul_nonneg hb hc, mul_nonneg ha hc]
#print axioms vac87
set_option maxHeartbeats 55000 in
theorem taut138 : w9type% R138 := by
  intros
  first | assumption | rfl
#print axioms taut138
set_option maxHeartbeats 55000 in
theorem zeroexp148 : w9type% R148 := by
  intros
  norm_num
#print axioms zeroexp148
set_option maxHeartbeats 55000 in
theorem taut151 : w9type% R151 := by
  intros
  first | assumption | rfl
#print axioms taut151
set_option maxHeartbeats 55000 in
theorem taut154 : w9type% R154 := by
  intros
  first | assumption | rfl
#print axioms taut154
set_option maxHeartbeats 55000 in
theorem taut155 : w9type% R155 := by
  intros
  first | assumption
#print axioms taut155
set_option maxHeartbeats 55000 in
theorem vac156 : w9false% R156 := by
  intro a b c ha hb hc hp hs
  have A : a < 1 := by nlinarith [sq_nonneg (a-1), sq_pos_of_pos hb, sq_nonneg c]
  have B : b < 1 := by nlinarith [sq_nonneg (b-1), sq_pos_of_pos hc, sq_nonneg a]
  have C : c < 1 := by nlinarith [sq_nonneg (c-1), sq_pos_of_pos ha, sq_nonneg b]
  have ab : a*b < 1 := by nlinarith [mul_pos (sub_pos.mpr A) hb]
  nlinarith [mul_pos (sub_pos.mpr ab) hc]
#print axioms vac156
set_option maxHeartbeats 55000 in
theorem vac161 : w9false% R161 := by
  intro a b c ha hb hc p s
  have ab : a*b ≤ 3/4 := by nlinarith [sq_nonneg (a-b), sq_nonneg c]
  have C : 4/3 ≤ c := by nlinarith [mul_nonneg (sub_nonneg.mpr ab) hc.le]
  nlinarith [sq_nonneg (c-4/3), sq_nonneg a, sq_nonneg b]
#print axioms vac161
set_option maxHeartbeats 55000 in
theorem zeroexp177 : w9type% R177 := by
  intros
  norm_num
#print axioms zeroexp177
set_option maxHeartbeats 55000 in
theorem vac182 : w9false% R182 := by
  intro a b c ha hb hc s p
  have h : (a+b)*(b+c) < 1 := by nlinarith [mul_pos (show 0 < 1-(a+b) by linarith) (add_pos hb hc)]
  nlinarith [mul_pos (sub_pos.mpr h) (add_pos hc ha)]
#print axioms vac182
```

### Row checks · 2

```lean
section
open Real Nat BigOperators
axiom R205 (x y z : ℝ) (h : x ≠ y ∧ y ≠ z ∧ z ≠ x) : ∃ f : ℝ → ℝ, f x * f y * f z = f x / (x - y) / (x - z) + f y / (y - x) / (y - z) + f z / (z - x) / (z - y)
end
section
open Real Nat BigOperators
axiom R207 (s t : ℝ) (n m : ℕ) : ∃ (f : ℝ → ℝ), ∀ x ∈ Set.Icc 0 t, f x = exp x * (x - t) ^ n * (x - s) ^ m
end
section
open Real Nat BigOperators
axiom R213 (x : ℝ) : -1 / 2 < x ∧ x < 45 / 8 ↔ -1 / 2 < x ∧ x < 45 / 8
end
section
open Real Nat BigOperators
axiom R215  (a b n : ℝ)
  (h₀ : 64 - 8 * a + b = 0)
  (h₁ : a = n + 8)
  (h₂ : b = 8 * n) :
  64 - 8 * a + b = 0
end
section
open Real Nat BigOperators
axiom R219 (n : ℤ) : ∃ k : ℤ, n * (n + 1) / 2 = k
end
section
open Real Nat BigOperators
axiom R220 (a b c d : ℝ) (ha : a ≥ 0) (hb : b ≥ 0) (hc : c ≥ 0) (hd : d ≥ 0) (hab : a + b + c + d = 100) : (a / (b + 7))^(1 / 3) + (b / (c + 7))^(1 / 3) + (c / (d + 7))^(1 / 3) + (d / (a + 7))^(1 / 3) ≤ 8 / (7:ℝ)^(1 / 3)
end
section
open Real Nat BigOperators
axiom R255 : (4:ℝ)^(1/3) - 1 = (2^(1/3) - 1) * (2^(1/3) + 1)
end
section
open Real Nat BigOperators
axiom R265 (a b c : ℝ) (ha : 0 ≤ a) (hb : 0 ≤ b) (hc : 0 ≤ c) (habc : a * b + b * c + c * a ≠ 0) : (a^2 + b * c)^(1/3) + (b^2 + c * a)^(1/3) + (c^2 + a * b)^(1/3) ≥ (4 * (a^2 + b^2 + c^2) / (a * b + b * c + c * a))^(1/3) + 1 / (2^(1/3))
end
section
open Real Nat BigOperators
axiom R277 : ∃ f : ℤ → ℤ, ∀ x, f x = - x^2
end
section
open Real Nat BigOperators
axiom R292 (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) : (2 * a ^ 3 / (a ^ 2 + b ^ 2)) ^ (1 / 3) + (2 * b ^ 3 / (b ^ 2 + c ^ 2)) ^ (1 / 3) + (2 * c ^ 3 / (c ^ 2 + a ^ 2)) ^ (1 / 3) ≤ 3
end
section
open Real Nat BigOperators
axiom R305 (x : ℝ) (k : ℤ) : ∃ f : ℝ → ℝ, ∀ x, f x = k * π
end
section
open Real Nat BigOperators
axiom R309  (a b c : ℝ)
  (h₀ : 0 < a ∧ 0 < b ∧ 0 < c)
  (h₁ : c / a + a / b + b / c = -3 / 2) :
  b^2 / a^2 + c^2 / b^2 + a^2 / c^2 ≥ 9 / 4
end
section
open Real Nat BigOperators
axiom R346 (a b c : ℝ) :
  (12 * a / (3 * a + 4 * b + 5 * c))^(25 / 27) + (12 * b / (5 * a + 3 * b + 4 * c))^(25 / 27) + (12 * c / (4 * a + 5 * b + 3 * c))^(25 / 27) ≥ 3
end
section
open Real Nat BigOperators
axiom R362 (a b c d : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) (hd : 0 < d) (habc : a + b + c + d = 1) : (1 - a)^(1/3) + (1 - b)^(1/3) + (1 - c)^(1/3) + (1 - d)^(1/3) ≥ a^(1/3) + b^(1/3) + c^(1/3) + d^(1/3)
end
section
open Real Nat BigOperators
axiom R370 (x y z : ℝ) (hx : 0 < x) (hy : 0 < y) (hz : 0 < z) (h : x*y*z = 1) : (2 / (1 + x))^(1 / 3) + (2 / (1 + y))^(1 / 3) + (2 / (1 + z))^(1 / 3) ≤ 3
end
section
open Real Nat BigOperators
axiom R371 : ∃ k : ℕ, (7 ^ (3 ^ 2019) - 1) / (3 ^ 2019) = k
end
section
open Real Nat BigOperators
axiom R384 (m : ℕ) (hm : 2 ≤ m) (f : ℕ → ℤ) (hf: f (3*m) ≥ 2 ∧ f (3*m+1) ≤ -1 ∧ f (3*m+2) ≤ -1) : f (3*m) ≥ 2 ∧ f (3*m+1) ≤ -1 ∧ f (3*m+2) ≤ -1
end
section
open Real Nat BigOperators
axiom R389 (n : ℕ) : ∃ f : ℕ → ℝ, ∀ n, f n = 1 / (n + 1)^2
end
set_option maxHeartbeats 55000 in
theorem wit205 : w9type% R205 := by
  intros
  exact ⟨fun _ => 0, by simp⟩
#print axioms wit205
set_option maxHeartbeats 55000 in
theorem wit207 : w9type% R207 := by
  intro s t n m
  exact ⟨fun x => Real.exp x * (x-t)^n * (x-s)^m, fun _ _ => rfl⟩
#print axioms wit207
set_option maxHeartbeats 55000 in
theorem taut213 : w9type% R213 := by
  intros
  first | assumption | rfl
#print axioms taut213
set_option maxHeartbeats 55000 in
theorem taut215 : w9type% R215 := by
  intros
  first | assumption
#print axioms taut215
set_option maxHeartbeats 55000 in
theorem wit219 : w9type% R219 := by
  intro n
  exact ⟨_,rfl⟩
#print axioms wit219
set_option maxHeartbeats 55000 in
theorem zeroexp220 : w9type% R220 := by
  intros
  norm_num
#print axioms zeroexp220
set_option maxHeartbeats 55000 in
theorem zeroexp255 : w9type% R255 := by
  intros
  norm_num
#print axioms zeroexp255
set_option maxHeartbeats 55000 in
theorem zeroexp265 : w9type% R265 := by
  intros
  norm_num
#print axioms zeroexp265
set_option maxHeartbeats 55000 in
theorem wit277 : w9type% R277 := by
  exact ⟨fun x => -x^2, fun _ => rfl⟩
#print axioms wit277
set_option maxHeartbeats 55000 in
theorem zeroexp292 : w9type% R292 := by
  intros
  norm_num
#print axioms zeroexp292
set_option maxHeartbeats 55000 in
theorem wit305 : w9type% R305 := by
  intro x k
  exact ⟨fun _ => k*Real.pi, fun _ => rfl⟩
#print axioms wit305
set_option maxHeartbeats 55000 in
theorem vac309 : w9false% R309 := by
  intro a b c ⟨ha,hb,hc⟩ h
  have z : 0 < c/a + a/b + b/c := by positivity
  linarith
#print axioms vac309
set_option maxHeartbeats 55000 in
theorem zeroexp346 : w9type% R346 := by
  intros
  norm_num
#print axioms zeroexp346
set_option maxHeartbeats 55000 in
theorem zeroexp362 : w9type% R362 := by
  intros
  norm_num
#print axioms zeroexp362
set_option maxHeartbeats 55000 in
theorem zeroexp370 : w9type% R370 := by
  intros
  norm_num
#print axioms zeroexp370
set_option maxHeartbeats 55000 in
theorem wit371 : w9type% R371 := by
  exact ⟨_,rfl⟩
#print axioms wit371
set_option maxHeartbeats 55000 in
theorem taut384 : w9type% R384 := by
  intros
  first | assumption
#print axioms taut384
set_option maxHeartbeats 55000 in
theorem wit389 : w9type% R389 := by
  intro n
  exact ⟨fun n => 1 / (n+1)^2,fun _ => rfl⟩
#print axioms wit389
```

### Row checks · 3

```lean
section
open Real Nat BigOperators
axiom R390 : ∃ f : ℤ → ℤ, ∀ x, f x = x + 2017
end
section
open Real Nat BigOperators
axiom R398 (a b c : ℝ) : (a - 1)^(1 / 2) + (a + 1)^(1 / 2) - 2 * (a)^(1 / 2) = 2 * (b + 1)^(1 / 2) - (b - 1)^(1 / 2) - (b)^(1 / 2) + 2 * (c - 1)^(1 / 2) - (c)^(1 / 2) - (c + 1)^(1 / 2)
end
section
open Real Nat BigOperators
axiom R399 (a b c : ℝ) (ha : 0 ≤ a) (hb : 0 ≤ b) (hc : 0 ≤ c) (habc : a + b + c = 1) : (1 / (a^3 + 7)^(1 / 3) + 1 / (b^3 + 7)^(1 / 3) + 1 / (c^3 + 7)^(1 / 3)) ≥ 1 / 2 + 2 / (7 : ℝ)^(1 / 3)
end
section
open Real Nat BigOperators
axiom R402 (a b c d : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) (hd : 0 < d) : (a / (b + c + 12 * d))^(1 / 2) + (b / (c + d + 12 * a))^(1 / 2) + (c / (d + a + 12 * b))^(1 / 2) + (d / (a + b + 12 * c))^(1 / 2) ≥ 2 / 7 * (14:ℝ)^(1 / 2)
end
section
open Real Nat BigOperators
axiom R411 (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) (habc : a * b * c = 1) (h : a^2 + b^2 + c^2 = 1) :
  a^3 / (1 - b * c) + b^3 / (1 - c * a) + c^3 / (1 - a * b) ≤
    (a^4 + b^4 + c^4) / (2 * a * b * c * (a * b + b * c + c * a))
end
section
open Real Nat BigOperators
axiom R419 : ∀ a b c : ℝ, (a * b * c)^(1/3) ≤ 1/3 → 1/3 * (a^2 * b^2 * c^2)^(1/3) ≥ a * b * c
end
section
open Real Nat BigOperators
axiom R459 (h₁ : 7 * 11 * 13 * 1003 - 3 * 17 * 59 * 331 = 8024) : 7 * 11 * 13 * 1003 - 3 * 17 * 59 * 331 = 8024
end
section
open Real Nat BigOperators
axiom R460 (h₁ : 111 * 10 + 11 + 1 = 1122) : 111 * 10 + 11 + 1 = 1122
end
section
open Real Nat BigOperators
axiom R477 (A : Set ℝ) : ∃ f : ℝ → ℝ, Continuous f ∧ ∀ a ∈ A, ∀ b, f (a + b) + f (a - b) = 2 * f a
end
section
open Real Nat BigOperators
axiom R480 (a b c : ℝ) (ha : 1 < a) (hb : 1 < b) (hc : 1 < c) (habc : a * b * c = 1) : 1 / (a - 1) + 2 / (b - 1) + 1 / (c - 1) = 2 → a + b + c + (111 + 19 * Real.sqrt 57) / 16 ≤ a * b * c
end
section
open Real Nat BigOperators
axiom R506 (x y z t : ℝ) (hx : 0 < x) (hy : 0 < y) (hz : 0 < z) (ht : 0 < t) : (x * y)^(1 / 2) + (y * z)^(1 / 2) + (z * t)^(1 / 2) + (t * x)^(1 / 2) + (x * z)^(1 / 2) + (y * t)^(1 / 2) ≥ 3 * (x * y * z + x * y * t + x * z * t + y * z * t)^(1 / 3)
end
section
open Real Nat BigOperators
axiom R509 (a b c : ℝ) (ha : 0 ≤ a) (hb : 0 ≤ b) (hc : 0 ≤ c) (hab : a + b + c = 6) : (a^2 + 2 * b * c)^(1 / 3) + (b^2 + 2 * c * a)^(1 / 3) + (c^2 + 2 * a * b)^(1 / 3) ≥ (36)^(1 / 3)
end
section
open Real Nat BigOperators
axiom R514 (a b c : ℝ) (h1 : a + b + c = 5) (h2 : a * b + b * c + c * a = 10) : a^3 + b^3 + c^3 - 3 * a * b * c = -25
end
section
open Real Nat BigOperators
axiom R515  (p : ℕ)
  (h₀ : p ≡ 875 [MOD 1000]) :
  p ≡ 875 [MOD 10^3]
end
section
open Real Nat BigOperators
axiom R521 (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) : (a / (b + c) + b / (c + a))^(1 / 3) + (b / (c + a) + c / (a + b))^(1 / 3) + (c / (a + b) + a / (b + c))^(1 / 3) ≥ 3
end
section
open Real Nat BigOperators
axiom R540 (h₁ : 2^5 * 2^10 * 5^10 * 15^5 = 2^5 * 2^10 * 5^10 * 15^5) : 2^5 * 2^10 * 5^10 * 15^5 = 2^5 * 2^10 * 5^10 * 15^5
end
section
open Real Nat BigOperators
axiom R546 (a b : ℝ) (h₁ : a ≠ 24) (h₂ : b = 24 * (a - 12) / (a - 24)) : b = 24 * (a - 12) / (a - 24)
end
section
open Real Nat BigOperators
axiom R549  (f : ℝ → ℝ)
  (h₀ : ∀ x, x ≠ 1 → f x = (2 * x^2 - 1) / (1 - x^4))
  : ∀ x, x ≠ 1 → f x = (2 * x^2 - 1) / (1 - x^4)
end
set_option maxHeartbeats 55000 in
theorem wit390 : w9type% R390 := by
  exact ⟨fun x => x+2017,fun _ => rfl⟩
#print axioms wit390
set_option maxHeartbeats 55000 in
theorem zeroexp398 : w9type% R398 := by
  intros
  norm_num
#print axioms zeroexp398
set_option maxHeartbeats 55000 in
theorem zeroexp399 : w9type% R399 := by
  intros
  norm_num
#print axioms zeroexp399
set_option maxHeartbeats 55000 in
theorem zeroexp402 : w9type% R402 := by
  intros
  norm_num
#print axioms zeroexp402
set_option maxHeartbeats 55000 in
theorem vac411 : w9false% R411 := by
  intro a b c ha hb hc hp hs
  have A : a < 1 := by nlinarith [sq_nonneg (a-1), sq_pos_of_pos hb, sq_nonneg c]
  have B : b < 1 := by nlinarith [sq_nonneg (b-1), sq_pos_of_pos hc, sq_nonneg a]
  have C : c < 1 := by nlinarith [sq_nonneg (c-1), sq_pos_of_pos ha, sq_nonneg b]
  have ab : a*b < 1 := by nlinarith [mul_pos (sub_pos.mpr A) hb]
  nlinarith [mul_pos (sub_pos.mpr ab) hc]
#print axioms vac411
set_option maxHeartbeats 55000 in
theorem grind419 : w9false% R419 := by
  intros
  try (casesm* _ ∧ _)
  grind (splits := 2)
#print axioms grind419
set_option maxHeartbeats 55000 in
theorem taut459 : w9type% R459 := by
  intros
  first | assumption
#print axioms taut459
set_option maxHeartbeats 55000 in
theorem taut460 : w9type% R460 := by
  intros
  first | assumption
#print axioms taut460
set_option maxHeartbeats 55000 in
theorem wit477 : w9type% R477 := by
  intro A
  exact ⟨fun _ => 0,continuous_const,by simp⟩
#print axioms wit477
set_option maxHeartbeats 55000 in
theorem vac480 : w9false% R480 := by
  intro a b c ha hb hc p _
  have ab : 1 < a*b := by nlinarith [mul_pos (sub_pos.mpr ha) (show 0 < b by linarith)]
  nlinarith [mul_pos (sub_pos.mpr ab) (show 0 < c by linarith)]
#print axioms vac480
set_option maxHeartbeats 55000 in
theorem zeroexp506 : w9type% R506 := by
  intros
  norm_num
#print axioms zeroexp506
set_option maxHeartbeats 55000 in
theorem zeroexp509 : w9type% R509 := by
  intros
  norm_num
#print axioms zeroexp509
set_option maxHeartbeats 55000 in
theorem vac514 : w9false% R514 := by
  intro a b c h j
  have e : (a+b+c)^2 = 25 := by rw [h]; norm_num
  nlinarith [sq_nonneg (a-b),sq_nonneg (b-c),sq_nonneg (c-a)]
#print axioms vac514
set_option maxHeartbeats 55000 in
theorem taut515 : w9type% R515 := by
  intros
  first | assumption
#print axioms taut515
set_option maxHeartbeats 55000 in
theorem zeroexp521 : w9type% R521 := by
  intros
  norm_num
#print axioms zeroexp521
set_option maxHeartbeats 55000 in
theorem taut540 : w9type% R540 := by
  intros
  first | assumption | rfl
#print axioms taut540
set_option maxHeartbeats 55000 in
theorem taut546 : w9type% R546 := by
  intros
  first | assumption
#print axioms taut546
set_option maxHeartbeats 55000 in
theorem echo549 : w9type% R549 := by
  intro f h
  exact h
#print axioms echo549
```

### Row checks · 4

```lean
section
open Real Nat BigOperators
axiom R620 : ∃ f : ℕ → ℕ, ∀ m, f m = m
end
section
open Real Nat BigOperators
axiom R634 (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) : (a^5 * (b + c) / ((b^2 + c^2) * (a^2 + b * c)^2))^(1/3) + (b^5 * (c + a) / ((c^2 + a^2) * (b^2 + c * a)^2))^(1/3) + (c^5 * (a + b) / ((a^2 + b^2) * (c^2 + a * b)^2))^(1/3) ≥ 3 / (4^(1/3))
end
section
open Real Nat BigOperators
axiom R643 : ∃ k : ℕ, k = 1 * 2 * 3 * 2 * 5 * 7 * 2 * 3
end
section
open Real Nat BigOperators
axiom R650 (x y z : ℝ) (hx : x ≠ 0) (hyz : y + z ≠ 0) : (x / (y + z))^(1/3) = (2:ℝ)^(1/3) / (2 * (y / x + z / x))^(2/3)
end
section
open Real Nat BigOperators
axiom R651 (a b c d : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) (hd : 0 < d) (habc : a * b * c * d = 1) : (a^(1 / 16) + b^(1 / 16) + c^(1 / 16) + d^(1 / 16)) / 4 ≥ ((a + b + c + d) * (a * b * c + b * c * d + c * d * a + d * a * b) / 16)^(1 / 16)
end
section
open Real Nat BigOperators
axiom R668 (f : ℕ → ℕ) (n : ℕ) (hf: f n = 2 ^ (Nat.floor (Real.logb 2 n))) : f n = 2 ^ (Nat.floor (Real.logb 2 n))
end
section
open Real Nat BigOperators
axiom R682 (x y : ℝ) : y = x / Real.sqrt 3 ↔ y = x / Real.sqrt 3
end
section
open Real Nat BigOperators
axiom R700 (x : ℝ) (h : (50 + 55 + 60 + 88 + 90 + 10 + 77 + 88 + 91 + 108 + 11 + 15 + 18 + 69 + 40 + 88 + 100 + 98 + 20 + x) / 20 = 88) :
    x = 512
end
section
open Real Nat BigOperators
axiom R702 (x : ℝ) (h : (50 + 55 + 60 + 88 + 90 + 10 + 77 + 88 + 91 + 108 + 11 + 15 + 18 + 69 + 40 + 88 + 100 + 98 + 20 + x) / 20 = 88) :
    x = 634
end
section
open Real Nat BigOperators
axiom R705 {n : ℕ} (h : Nat.factorial 12 * Nat.factorial n = Nat.factorial 82) :
    Nat.factorial n = Nat.factorial 70
end
section
open Real Nat BigOperators
axiom R708 {n : ℕ} (h : Nat.factorial 12 * Nat.factorial n = Nat.factorial 82) :
    Nat.factorial n = Nat.factorial 82 / Nat.factorial 12
end
section
open Real Nat BigOperators
axiom R726 (x : ℤ) :
    (x * (x ^ 2 - 1) * (x ^ 2 - 4)) / (x + abs x) = 0 ↔ x = 1 ∨ x = 2
end
section
open Real Nat BigOperators
axiom R727 (x : ℤ) :
    x * (x ^ 2 - 1) * (x ^ 2 - 4) / (x + abs x) = 0 ↔ x = 1 ∨ x = 2
end
section
open Real Nat BigOperators
axiom R763 (a b c : ℝ) :
    (a ^ 3 - (b + c) * a ^ 2 - (b - c) ^ 2 * a + (b - c) ^ 2 * (b + c)) =
    (a - b - c) * ((b - c) ^ 2 - a ^ 2)
end
section
open Real Nat BigOperators
axiom R792 (x y z : ℕ) (h₀ : x + y + z = 20) (h₁ : 5 * x + 2 * y + z / 4 = 40) :
    x = 7 ∧ y = 1 ∧ z = 12
end
section
open Real Nat BigOperators
axiom R814 (f : ℝ → ℝ) (hf : f = fun x => 3 * x - 4) :
    ∃ g : ℝ → ℝ, g = fun x => 3 * x + 6
end
section
open Real Nat BigOperators
axiom R823 : {n : ℕ | n ∈ Finset.Icc 1000 9999 ∧ (Nat.digits 10 n).sum = 10}.ncard = 220
end
section
open Real Nat BigOperators
axiom R828 : (Nat.floor ((3 / 7 + 2 / 6) * 10 ^ 6)) % 1000000 = 761904
end
set_option maxHeartbeats 55000 in
theorem wit620 : w9type% R620 := by
  exact ⟨id,fun _ => rfl⟩
#print axioms wit620
set_option maxHeartbeats 55000 in
theorem zeroexp634 : w9type% R634 := by
  intros
  norm_num
#print axioms zeroexp634
set_option maxHeartbeats 55000 in
theorem wit643 : w9type% R643 := by
  exact ⟨_,rfl⟩
#print axioms wit643
set_option maxHeartbeats 55000 in
theorem zeroexp650 : w9type% R650 := by
  intros
  norm_num
#print axioms zeroexp650
set_option maxHeartbeats 55000 in
theorem zeroexp651 : w9type% R651 := by
  intros
  norm_num
#print axioms zeroexp651
set_option maxHeartbeats 55000 in
theorem taut668 : w9type% R668 := by
  intros
  first | assumption
#print axioms taut668
set_option maxHeartbeats 55000 in
theorem taut682 : w9type% R682 := by
  intros
  first | assumption | rfl
#print axioms taut682
set_option maxHeartbeats 55000 in
theorem cex700 : ¬ (w9type% R700) := by
  intro hc
  have wrong := @hc (584) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num))
  first | (norm_num at wrong) | (revert wrong; decide +kernel)
#print axioms cex700
set_option maxHeartbeats 55000 in
theorem cex702 : ¬ (w9type% R702) := by
  intro hc
  have wrong := @hc (584) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num))
  first | (norm_num at wrong) | (revert wrong; decide +kernel)
#print axioms cex702
set_option maxHeartbeats 55000 in
theorem vac705 : w9false% R705 := by
  intro n h
  by_cases hn : n ≤ 77
  · have hh := Nat.mul_le_mul_left (Nat.factorial 12) (Nat.factorial_le hn)
    have cut : Nat.factorial 12 * Nat.factorial 77 < Nat.factorial 82 := by decide +kernel
    omega
  · have hh := Nat.mul_le_mul_left (Nat.factorial 12) (Nat.factorial_le (show 78 ≤ n by omega))
    have cut : Nat.factorial 82 < Nat.factorial 12 * Nat.factorial 78 := by decide +kernel
    omega
#print axioms vac705
set_option maxHeartbeats 55000 in
theorem vac708 : w9false% R708 := by
  intro n h
  by_cases hn : n ≤ 77
  · have hh := Nat.mul_le_mul_left (Nat.factorial 12) (Nat.factorial_le hn)
    have cut : Nat.factorial 12 * Nat.factorial 77 < Nat.factorial 82 := by decide +kernel
    omega
  · have hh := Nat.mul_le_mul_left (Nat.factorial 12) (Nat.factorial_le (show 78 ≤ n by omega))
    have cut : Nat.factorial 82 < Nat.factorial 12 * Nat.factorial 78 := by decide +kernel
    omega
#print axioms vac708
set_option maxHeartbeats 55000 in
theorem cex726 : ¬ (w9type% R726) := by
  intro hc
  have wrong := @hc (-1)
  first | (norm_num at wrong) | (revert wrong; decide +kernel)
#print axioms cex726
set_option maxHeartbeats 55000 in
theorem cex727 : ¬ (w9type% R727) := by
  intro hc
  have wrong := @hc (-1)
  first | (norm_num at wrong) | (revert wrong; decide +kernel)
#print axioms cex727
set_option maxHeartbeats 55000 in
theorem cex763 : ¬ (w9type% R763) := by
  intro hc
  have wrong := @hc (0) (0) (-1)
  first | (norm_num at wrong) | (revert wrong; decide +kernel)
#print axioms cex763
set_option maxHeartbeats 55000 in
theorem cex792 : ¬ (w9type% R792) := by
  intro hc
  have wrong := @hc (0) (20) (0) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num)) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num))
  first | (norm_num at wrong) | (revert wrong; decide +kernel)
#print axioms cex792
set_option maxHeartbeats 55000 in
theorem wit814 : w9type% R814 := by
  intros
  exact ⟨_,rfl⟩
#print axioms wit814
set_option maxHeartbeats 55000 in
theorem cex823 : ¬ (w9type% R823) := by
  intro h
  let S := (Finset.Icc 1000 9999).filter (fun n => (Nat.digits 10 n).sum = 10)
  have E : {n : ℕ | n ∈ Finset.Icc 1000 9999 ∧ (Nat.digits 10 n).sum = 10} = (S : Set ℕ) := by ext n; simp [S]
  have c : S.card = 219 := by decide +kernel
  rw [E,Set.ncard_coe_finset,c] at h
  norm_num at h
#print axioms cex823
set_option maxHeartbeats 55000 in
theorem sample828 : ¬ (w9type% R828) := by
  intro h
  (have w := @h ; norm_num at w; done)
#print axioms sample828
```

### Row checks · 5

```lean
section
open Real Nat BigOperators
axiom R833 (a b : ℝ) (h₀ : 0 < a) (h₁ : 0 < b)
    (h₂ : (a + 1) * (b + 1) = a * b + 39) :
    (a + 2) * (b + 2) = a * b + 41
end
section
open Real Nat BigOperators
axiom R836 {a b : ℤ} (h : a + b = 4) (x₁ x₂ : ℤ)
    (hx₁ : x₁^2 - a * x₁ + b = 0) (hx₂ : x₂^2 - a * x₂ + b = 0) :
    min x₁ x₂ = -6
end
section
open Real Nat BigOperators
axiom R837 (a b : ℤ) (h : a + b = 4) (r s : ℤ)
    (hr : r^2 - a * r + b = 0) (hs : s^2 - a * s + b = 0)
    (hroots : r < s) :
    r = -6
end
section
open Real Nat BigOperators
axiom R844 (x : ℝ) :
    Real.sqrt (19 - x) + Real.sqrt (97 + x) = 14 ↔ x = -81 ∨ x = 3
end
section
open Real Nat BigOperators
axiom R869 {a b c : ℝ} (ha : 0 < a) (hb : 0 < b)
    (hc : c = Real.sqrt (a^2 + b^2)) (hperim : 2 * (a + b) = 36)
    (harea : a * b = a - b * c^2) : a * b = 81
end
section
open Real Nat BigOperators
axiom R879 {x y : ℝ} (hx : x / y = 5 / 7) :
    (x - y) / x * 100 = 40
end
section
open Real Nat BigOperators
axiom R886 (x : ℝ) : abs (x - 1) + abs (x - 2) + abs (x - 3) = 4 ↔ x = 2 / 3
end
section
open Real Nat BigOperators
axiom R888 (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c)
    (h : (a + b)^2 = c^2 + 4 * a * b) :
    c^2 = a^2 + b^2
end
section
open Real Nat BigOperators
axiom R890 : Even (2 ^ 0 - 2 + 1)
end
section
open Real Nat BigOperators
axiom R893 {x : ℝ} (hx : x ≠ 0) (h : (x ^ 2 + 6 * x + 1) / x = 5) :
    x ^ 2 + 1 / x ^ 2 = -1
end
section
open Nat
axiom R896 (n k : ℕ) : Nat.choose n k = Nat.choose n (n - k)
end
section
open Real Nat BigOperators
axiom R897 (r : Fin 2 → ℕ) (h₀ : r 0 * 7 = r 1 * 3) (h₁ : (r 0 - 9) * 3 = (r 1 - 9)) :
    r 0 + r 1 = 90
end
section
open Real Nat BigOperators
axiom R898 {x y : ℕ} (h₀ : x * 7 = y * 3) (h₁ : (x - 9) * 3 = (y - 9)) :
    x + y = 90
end
section
open Real Nat BigOperators
axiom R900 : {x : ℕ | x < 300 ∧ Nat.Coprime x 30}.encard = 71
end
section
open Finset Real
axiom R931 : ∑ i ∈ range 9, (i / (i + 1) + 1 / (i + 2)) = 8 + 1 / 10
end
section
open Real Nat BigOperators
axiom R938 {x y : ℝ} (hx : x ≠ 0) (hy : y ≠ 0)
    (h1 : (-5 / x) + (4 / y) = -2) (h2 : (2 / x) - (1 / y) = 4) :
    x = -1 / 6 ∧ y = -1 / 16
end
section
open Real Nat BigOperators
axiom R942 : (1 / 1296 : ℝ) = {p : Fin 5 → ℕ | p 0 = p 1 ∧ p 1 = p 2 ∧ p 2 = p 3 ∧ p 3 = p 4}.ncard / 6 ^ 5
end
section
open Real Nat BigOperators
axiom R948 :
    {(x, y) : ℤ × ℤ | x * y = x + y + 3} =
    {(2, 5), (5, 2), (0, -3), (-3, 0), (3, 3)}
end
set_option maxHeartbeats 55000 in
theorem cex833 : ¬ (w9type% R833) := by
  intro hc
  have wrong := @hc (1) (37) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num)) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num)) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num))
  first | (norm_num at wrong) | (revert wrong; decide +kernel)
#print axioms cex833
set_option maxHeartbeats 55000 in
theorem cex836 : ¬ (w9type% R836) := by
  intro hc
  have wrong := @hc (4) (0) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num)) (4) (0) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num)) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num))
  first | (norm_num at wrong) | (revert wrong; decide +kernel)
#print axioms cex836
set_option maxHeartbeats 55000 in
theorem cex837 : ¬ (w9type% R837) := by
  intro hc
  have wrong := @hc (4) (0) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num)) (0) (4) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num)) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num)) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num))
  first | (norm_num at wrong) | (revert wrong; decide +kernel)
#print axioms cex837
set_option maxHeartbeats 55000 in
theorem cex844 : ¬ (w9type% R844) := by
  intro hc
  have wrong := @hc (99)
  first | (norm_num at wrong) | (revert wrong; decide +kernel)
#print axioms cex844
set_option maxHeartbeats 55000 in
theorem cex869 : ¬ (w9type% R869) := by
  intro h
  let f : ℝ → ℝ := fun b => (18-b)*b + b*((18-b)^2+b^2) - (18-b)
  have hf : Continuous f := by dsimp [f]; fun_prop
  obtain ⟨b, hb, root⟩ := intermediate_value_Icc (show (0:ℝ) ≤ 1 by norm_num) hf.continuousOn (show 0 ∈ Set.Icc (f 0) (f 1) by norm_num [f, Set.mem_Icc])
  change (18-b)*b + b*((18-b)^2+b^2) - (18-b) = 0 at root
  have bp : 0 < b := lt_of_le_of_ne hb.1 (by rintro rfl; norm_num at root)
  let a := 18-b
  have ap : 0 < a := by dsimp [a]; linarith [hb.2]
  have z : 0 ≤ a^2+b^2 := by positivity
  have w := @h a b (Real.sqrt (a^2+b^2)) ap bp rfl (by dsimp [a]; ring) (by rw [Real.sq_sqrt z]; dsimp [a]; linarith)
  dsimp [a] at w
  nlinarith [hb.2,sq_nonneg b]
#print axioms cex869
set_option maxHeartbeats 55000 in
theorem cex879 : ¬ (w9type% R879) := by
  intro hc
  have wrong := @hc (-1) (-7 / 5) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num))
  first | (norm_num at wrong) | (revert wrong; decide +kernel)
#print axioms cex879
set_option maxHeartbeats 55000 in
theorem cex886 : ¬ (w9type% R886) := by
  intro hc
  have wrong := @hc (10 / 3)
  first | (norm_num at wrong) | (revert wrong; decide +kernel)
#print axioms cex886
set_option maxHeartbeats 55000 in
theorem cex888 : ¬ (w9type% R888) := by
  intro hc
  have wrong := @hc (1) (1 / 2) (1 / 2) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num)) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num)) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num)) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num))
  first | (norm_num at wrong) | (revert wrong; decide +kernel)
#print axioms cex888
set_option maxHeartbeats 55000 in
theorem sample890 : ¬ (w9type% R890) := by
  intro h
  (have w := @h ; norm_num at w; done)
#print axioms sample890
set_option maxHeartbeats 55000 in
theorem vac893 : w9false% R893 := by
  intro x hx h
  field_simp [hx] at h
  nlinarith [sq_nonneg (x + 1/2)]
#print axioms vac893
set_option maxHeartbeats 55000 in
theorem sample896 : ¬ (w9type% R896) := by
  intro h
  first
  | (have w := @h 0 0; norm_num at w; done)
  | (have w := @h 1 1; norm_num at w; done)
  | (have w := @h (0) (0); norm_num at w; done)
  | (have w := @h 0 1; norm_num at w; done)
  | (have w := @h 2 2; norm_num at w; done)
#print axioms sample896
set_option maxHeartbeats 55000 in
theorem sample897 : ¬ (w9type% R897) := by
  intro h
  (have w := @h (fun _ => 0) (by first | (norm_num; done) | (decide +kernel) | (exact 0) | (exact ∅)) (by first | (norm_num; done) | (decide +kernel) | (exact 0) | (exact ∅)); norm_num at w; done)
#print axioms sample897
set_option maxHeartbeats 55000 in
theorem cex898 : ¬ (w9type% R898) := by
  intro hc
  have wrong := @hc (3) (7) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num)) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num))
  first | (norm_num at wrong) | (revert wrong; decide +kernel)
#print axioms cex898
set_option maxHeartbeats 55000 in
theorem cex900 : ¬ (w9type% R900) := by
  intro h
  let S := (Finset.range 300).filter (fun n => Nat.Coprime n 30)
  have E : {n : ℕ | n < 300 ∧ Nat.Coprime n 30} = (S : Set ℕ) := by ext n; simp [S]
  have c : S.card = 80 := by decide +kernel
  rw [E, Set.encard_coe_eq_coe_finsetCard, c] at h
  norm_num at h
#print axioms cex900
set_option maxHeartbeats 55000 in
theorem sample931 : ¬ (w9type% R931) := by
  intro h
  (have w := @h ; norm_num at w; done)
#print axioms sample931
set_option maxHeartbeats 55000 in
theorem cex938 : ¬ (w9type% R938) := by
  intro hc
  have wrong := @hc (3 / 14) (3 / 16) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num)) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num)) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num)) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num))
  first | (norm_num at wrong) | (revert wrong; decide +kernel)
#print axioms cex938
set_option maxHeartbeats 55000 in
theorem cex942 : ¬ (w9type% R942) := by
  intro h
  let S := {p : Fin 5 → ℕ | p 0 = p 1 ∧ p 1 = p 2 ∧ p 2 = p 3 ∧ p 3 = p 4}
  have hI : S.Infinite := by
    apply Set.Infinite.mono (s := Set.range (fun n : ℕ => fun _ : Fin 5 => n))
    · rintro _ ⟨n,rfl⟩
      exact ⟨rfl,rfl,rfl,rfl⟩
    · exact Set.infinite_range_of_injective (fun a b e => congrFun e 0)
  change (1/1296 : ℝ) = S.ncard / 6^5 at h
  rw [Set.Infinite.ncard hI] at h
  norm_num at h
#print axioms cex942
set_option maxHeartbeats 55000 in
theorem cex948 : ¬ (w9type% R948) := by
  intro h
  have t : ((-1,-1) : ℤ × ℤ) ∈ {(x,y) : ℤ × ℤ | x*y=x+y+3} := by norm_num
  rw [h] at t
  norm_num at t
#print axioms cex948
```

### Row checks · 6

```lean
section
open Real
axiom R949 (a : ℕ → ℝ) (ha : ∀ i, a i = 9 / 10 ^ i) :
    ∑' i, a i = 1
end
section
open Real Nat BigOperators
axiom R951 (r : ℝ) (hr : r = 4000) (v : ℝ) (hv : v = 500) :
    (2 * π * r) / v = 50
end
section
open Real Nat BigOperators
axiom R952 (radius : ℝ) (h : radius = 4000) (speed : ℝ) (hs : speed = 500) :
    (2 * π * radius) / speed = 50
end
section
open Real Nat BigOperators
axiom R972 :
    Set.ncard {n : ℕ | n ∈ Finset.Icc 1000 9999 ∧
      (Nat.digits 10 n).length = 4 ∧
      (Nat.digits 10 n).toFinset.card = 4 ∧
      ∀ i j k l, n = 1000 * i + 100 * j + 10 * k + l → i > j ∧ j > k ∧ k > l} = Nat.choose 10 4
end
section
open Real Nat BigOperators
axiom R992 (a b c d : ℕ) (ha : a = 139) (hb : b = 143) (hc : c = 144)
    (hd : (a + b + c + d) / 4 = 145) :
    d = 154
end
section
open Real Nat BigOperators
axiom R995 {A B : ℝ} (n x : ℝ) (h₀ : A * B = x) (h₁ : A + B = n) :
    A = (n + Real.sqrt (n ^ 2 - 4 * x)) / 2 ∧ B = (n - Real.sqrt (n ^ 2 - 4 * x)) / 2
end
section
open Real Nat BigOperators
axiom R1001 {a b : ℕ} (ha : a ≠ 0) (hb : b ≠ 0)
    (hdist : a ≠ b) (h : 1 / 3 = 1 / a + 1 / b) :
    (a = 4 ∧ b = 12) ∨ (a = 12 ∧ b = 4)
end
section
open Real Nat BigOperators
axiom R1003 (n : ℕ) (h₀ : n > 0) (h₁ : (n / 2 + 3 - 5 + 7 + 6) = n) :
    n = 22
end
section
open Real Nat BigOperators
axiom R1013 (a b : ℕ) (ha : 0 < a) (hb : 0 < b)
    (h : (1 / a - 1 / (a * b) = 1 / 2005)) :
    (a, b) = (1604, 5) ∨ (a, b) = (2000, 401) ∨ (a, b) = (2004, 2005)
end
section
open Real Nat BigOperators
axiom R1032 (a b c : ℤ) (h₀ : a ≠ 0) (h₁ : b^2 - 4 * a * c = 23) :
    ¬∃ x : ℚ, a * x^2 + b * x + c = 0
end
section
open Real Nat BigOperators
axiom R1034 :
    ∃ s1 s2 s3 : Finset ℕ,
      s1 = {13^2, 10^2, 2^2} ∧
      s2 = {12^2, 8^2, 7^2, 4^2} ∧
      s3 = {11^2, 9^2, 6^2, 5^2, 3^2, 1^2} ∧
      ∑ n ∈ s1, n^2 = ∑ n ∈ s2, n^2 ∧
      ∑ n ∈ s2, n^2 = ∑ n ∈ s3, n^2
end
section
open Real Nat BigOperators
axiom R1052 (a b c : ℕ) (ha : a ≠ 0) (hb : b ≠ 0) (hc : c ≠ 0)
    (h : a < 10 ∧ b < 10 ∧ c < 10) (h1 : (10 * a + b) / (10 * b + c) = a / c) :
    (10 * a + b) / (10 * b + c) = 1 / 4 ∨ (10 * a + b) / (10 * b + c) = 1 / 5 ∨
    (10 * a + b) / (10 * b + c) = 2 / 5 ∨ (10 * a + b) / (10 * b + c) = 4 / 8
end
section
open Real Nat BigOperators
axiom R1060 (h₀ : ∀ a b : ℝ, b ≠ 0 → a / b * b = a)
    (h₁ : ∀ a : ℝ, a * 0 = 0) (h₂ : ¬∃ x : ℝ, 1 / 0 = x) :
    ¬∃ x : ℝ, (1 / 0) * 0 = x
end
section
open Real Nat BigOperators
axiom R1061 (n : ℕ) :
    (10 ^ (n + 1) - 9 * n - 10) / 81 = ∑ i ∈ Finset.range n, 10 ^ i
end
section
open Real Nat BigOperators
axiom R1101 : (Nat.digits 10 ((999999999999)^2)).sum = 117
end
section
open Real Nat BigOperators
axiom R1112 (a x : ℝ) (ha : a ≠ 0) :
    (a + 3 * x) / (2 * a) + (a - x) / (6 * a) - (2 * x + a) / (3 * a) =
    1 + 2 * x / (3 * a)
end
section
open Real Nat BigOperators
axiom R1116 (A B C : ℕ) (h₀ : A ≠ B) (h₁ : A ≠ C) (h₂ : B ≠ C)
    (h₃ : 0 ≤ A ∧ A ≤ 9) (h₄ : 0 ≤ B ∧ B ≤ 9) (h₅ : 0 ≤ C ∧ C ≤ 9)
    (h₆ : (10 * A + A) + (10 * B + B) + (10 * C + C) = 100 * B + 10 * A + C) :
    A = 1 ∧ B = 9 ∧ C = 8
end
section
open Real Nat BigOperators
axiom R1127 (x : ℝ) :
    ((x ^ 2 + 7 * x + 12) / 12) * (4 / (x + 4)) = (x + 3) / 3 ∧
    ((x ^ 2 - 64) / (x ^ 2 - 16)) / ((x + 8) / (x + 4)) = (x - 8) / (x - 4)
end
set_option maxHeartbeats 55000 in
theorem cex949 : ¬ (w9type% R949) := by
  intro h
  have t := h (fun i => 9 * (1/10:ℝ)^i) (by intro i; simp [one_div, div_eq_mul_inv])
  rw [tsum_mul_left, tsum_geometric_of_lt_one (by norm_num) (by norm_num)] at t
  norm_num at t
#print axioms cex949
set_option maxHeartbeats 55000 in
theorem cex951 : ¬ (w9type% R951) := by
  intro h
  have H := h 4000 rfl 500 rfl
  linarith [Real.pi_gt_d2]
#print axioms cex951
set_option maxHeartbeats 55000 in
theorem cex952 : ¬ (w9type% R952) := by
  intro h
  have H := h 4000 rfl 500 rfl
  linarith [Real.pi_gt_d2]
#print axioms cex952
set_option maxHeartbeats 55000 in
theorem cex972 : ¬ (w9type% R972) := by
  intro h
  have he : {n : ℕ | n ∈ Finset.Icc 1000 9999 ∧ (Nat.digits 10 n).length = 4 ∧ (Nat.digits 10 n).toFinset.card = 4 ∧ ∀ i j k l, n = 1000 * i + 100 * j + 10 * k + l → i > j ∧ j > k ∧ k > l} = ∅ := by
    apply Set.eq_empty_iff_forall_notMem.mpr
    intro n hn
    exact (Nat.lt_irrefl 0) (hn.2.2.2 0 0 0 n (by simp)).1
  rw [he] at h
  norm_num [Nat.choose] at h
#print axioms cex972
set_option maxHeartbeats 55000 in
theorem cex992 : ¬ (w9type% R992) := by
  intro hc
  have wrong := @hc (139) (143) (144) (155) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num)) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num)) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num)) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num))
  first | (norm_num at wrong) | (revert wrong; decide +kernel)
#print axioms cex992
set_option maxHeartbeats 55000 in
theorem cex995 : ¬ (w9type% R995) := by
  intro hc
  have wrong := @hc (-1 / 2) (1 / 2) (0) (-1 / 4) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num)) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num))
  first | (norm_num at wrong) | (revert wrong; decide +kernel)
#print axioms cex995
set_option maxHeartbeats 55000 in
theorem cex1001 : ¬ (w9type% R1001) := by
  intro hc
  have wrong := @hc (2) (3) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num)) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num)) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num)) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num))
  first | (norm_num at wrong) | (revert wrong; decide +kernel)
#print axioms cex1001
set_option maxHeartbeats 55000 in
theorem cex1003 : ¬ (w9type% R1003) := by
  intro hc
  have wrong := @hc (21) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num)) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num))
  first | (norm_num at wrong) | (revert wrong; decide +kernel)
#print axioms cex1003
set_option maxHeartbeats 55000 in
theorem sample1013 : ¬ (w9type% R1013) := by
  intro h
  first
  | (have w := @h 0 0 (by first | (norm_num; done) | (decide +kernel) | (exact 0) | (exact ∅)) (by first | (norm_num; done) | (decide +kernel) | (exact 0) | (exact ∅)) (by first | (norm_num; done) | (decide +kernel) | (exact 0) | (exact ∅)); norm_num at w; done)
  | (have w := @h 1 1 (by first | (norm_num; done) | (decide +kernel) | (exact 0) | (exact ∅)) (by first | (norm_num; done) | (decide +kernel) | (exact 0) | (exact ∅)) (by first | (norm_num; done) | (decide +kernel) | (exact 0) | (exact ∅)); norm_num at w; done)
  | (have w := @h (0) (0) (by first | (norm_num; done) | (decide +kernel) | (exact 0) | (exact ∅)) (by first | (norm_num; done) | (decide +kernel) | (exact 0) | (exact ∅)) (by first | (norm_num; done) | (decide +kernel) | (exact 0) | (exact ∅)); norm_num at w; done)
  | (have w := @h 0 1 (by first | (norm_num; done) | (decide +kernel) | (exact 0) | (exact ∅)) (by first | (norm_num; done) | (decide +kernel) | (exact 0) | (exact ∅)) (by first | (norm_num; done) | (decide +kernel) | (exact 0) | (exact ∅)); norm_num at w; done)
  | (have w := @h 2 2 (by first | (norm_num; done) | (decide +kernel) | (exact 0) | (exact ∅)) (by first | (norm_num; done) | (decide +kernel) | (exact 0) | (exact ∅)) (by first | (norm_num; done) | (decide +kernel) | (exact 0) | (exact ∅)); norm_num at w; done)
#print axioms sample1013
set_option maxHeartbeats 55000 in
theorem vac1032 : w9false% R1032 := by
  intro a b c _ h
  have hh := congrArg (fun z : ℤ => (z : ZMod 4)) h
  push_cast at hh
  norm_num at hh
  have hn : ∀ z : ZMod 4, z^2 ≠ 3 := by decide
  rw [show (4 : ZMod 4) = 0 by decide, show (23 : ZMod 4) = 3 by decide] at hh
  simp at hh
  exact hn _ hh
#print axioms vac1032
set_option maxHeartbeats 55000 in
theorem sample1034 : ¬ (w9type% R1034) := by
  intro h
  (have w := @h ; norm_num at w; done)
#print axioms sample1034
set_option maxHeartbeats 55000 in
theorem cex1052 : ¬ (w9type% R1052) := by
  intro hc
  have wrong := @hc (1) (1) (1) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num)) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num)) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num)) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num)) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num))
  first | (norm_num at wrong) | (revert wrong; decide +kernel)
#print axioms cex1052
set_option maxHeartbeats 55000 in
theorem grind1060 : w9false% R1060 := by
  intros
  try (casesm* _ ∧ _)
  grind (splits := 2)
#print axioms grind1060
set_option maxHeartbeats 55000 in
theorem sample1061 : ¬ (w9type% R1061) := by
  intro h
  first
  | (have w := @h 0; norm_num at w; done)
  | (have w := @h 1; norm_num at w; done)
  | (have w := @h (0); norm_num at w; done)
  | (have w := @h 2; norm_num at w; done)
#print axioms sample1061
set_option maxHeartbeats 55000 in
theorem sample1101 : ¬ (w9type% R1101) := by
  intro h
  (have w := @h ; norm_num at w; done)
#print axioms sample1101
set_option maxHeartbeats 55000 in
theorem cex1112 : ¬ (w9type% R1112) := by
  intro hc
  have wrong := @hc (-1) (1 / 3) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num))
  first | (norm_num at wrong) | (revert wrong; decide +kernel)
#print axioms cex1112
set_option maxHeartbeats 55000 in
theorem cex1116 : ¬ (w9type% R1116) := by
  intro hc
  have wrong := @hc (9) (1) (8) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num)) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num)) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num)) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num)) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num)) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num)) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num))
  first | (norm_num at wrong) | (revert wrong; decide +kernel)
#print axioms cex1116
set_option maxHeartbeats 55000 in
theorem cex1127 : ¬ (w9type% R1127) := by
  intro hc
  have wrong := @hc (-8)
  first | (norm_num at wrong) | (revert wrong; decide +kernel)
#print axioms cex1127
```

### Row checks · 7

```lean
section
open Real
axiom R1131 (a b c : ℝ)
    (h₀ : a = sqrt 300) (h₁ : b = sqrt 61) (h₂ : a^2 + b^2 = c^2) :
    c = 19
end
section
open Real Nat BigOperators
axiom R1142 (x : ℝ) (y : ℝ) (hxy : x > y) :
    x - ⌊x⌋ ≥ y - ⌊y⌋
end
section
open Real Nat BigOperators
axiom R1143 (mother father son daughter : ℕ)
    (h₀ : mother + father + son + daughter = 75)
    (h₁ : (mother - 6) + (father - 6) + (son - 6) + (daughter - 6) = 53)
    (h₂ : father = mother + 4)
    (h₃ : daughter = son + 3) :
    father = 38
end
section
open Real Nat BigOperators
axiom R1145 (a : ℕ → ℕ)
    (h₀ : a 0 = 1)
    (h₁ : a 1 = 2)
    (h₂ : ∀ n, a (n + 2) = a n * a (n + 1)) :
    {i | i ∈ Finset.range 200 ∧ (Nat.digits 10 (a i)).contains 9}.encard = 0
end
section
open Real Nat BigOperators
axiom R1146 {K X z t : ℝ} (hK : K ≠ 0) (hX : X ≠ 0)
    (h : 1 / (2 * K) * Real.log ((K + X) / (K - X)) = -z * t) :
    X = (K * (Real.exp (-2 * K * z * t) - 1)) / (Real.exp (-2 * K * z * t) + 1)
end
section
open Real Nat BigOperators
axiom R1169 : ∀ a b : ℤ, b > 0 → b ∣ a ↔ a % b = 0
end
section
open Real Nat BigOperators
axiom R1177 :
    -3 * 6 = -18 ∧ (-1 : ℝ) ^ 8 = 1 ∧ -1 / 3 * (-1 / 2) = 1 / 6 ∧ 8 * (-3 / 4) = -6 ∧ 1 + (-2 + 4) * 5 = 11
end
section
open Real Set
open scoped BigOperators
axiom R1179 (x : ℝ) :
  (√((x - 2) / (1 - 2 * x)) > -1 ↔ (1 / 2 < x ∧ x ≤ 2))
end
section
open Real Nat BigOperators
axiom R1187
    (a : ℕ → ℝ)
    (h_a1 : a 1 = 1 / 2)
    (h_an : ∀ n ≥ 2, (n - 1) * a (n - 1) = (n + 1) * a n) :
    ∀ n, a n = 1 / (n * (n + 1))
end
set_option maxHeartbeats 55000 in
theorem cex1131 : ¬ (w9type% R1131) := by
  intro h
  have t := h (Real.sqrt 300) (Real.sqrt 61) (-19) rfl rfl (by rw [Real.sq_sqrt (by norm_num), Real.sq_sqrt (by norm_num)]; norm_num)
  norm_num at t
#print axioms cex1131
set_option maxHeartbeats 55000 in
theorem cex1142 : ¬ (w9type% R1142) := by
  intro h
  have t := h 1 (1/2) (by norm_num)
  norm_num at t
#print axioms cex1142
set_option maxHeartbeats 55000 in
theorem cex1143 : ¬ (w9type% R1143) := by
  intro hc
  have wrong := @hc (4) (8) (30) (33) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num)) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num)) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num)) (by first | (norm_num; done) | (decide +kernel) | (constructor <;> norm_num))
  first | (norm_num at wrong) | (revert wrong; decide +kernel)
#print axioms cex1143
set_option maxHeartbeats 55000 in
theorem cex1145 : ¬ (w9type% R1145) := by
  intro h
  let a : ℕ → ℕ := fun n => 2^(Nat.fib n)
  have H := h a (by decide +kernel) (by decide +kernel) (by intro i; dsimp [a]; rw [Nat.fib_add_two,pow_add])
  have E := Set.encard_eq_zero.mp H
  have t : 7 ∈ {i | i ∈ Finset.range 200 ∧ (Nat.digits 10 (a i)).contains 9} := by decide +kernel
  rw [E] at t
  exact t
#print axioms cex1145
set_option maxHeartbeats 55000 in
theorem cex1146 : ¬ (w9type% R1146) := by
  intro h
  have t := @h 1 (-1) 0 0 (by norm_num) (by norm_num) (by norm_num)
  norm_num at t
#print axioms cex1146
set_option maxHeartbeats 55000 in
theorem cex1169 : ¬ (w9type% R1169) := by
  intro hc
  have wrong := @hc (1) (0)
  first | (norm_num at wrong) | (revert wrong; decide +kernel)
#print axioms cex1169
set_option maxHeartbeats 55000 in
theorem cex1177 : ¬ (w9type% R1177) := by
  intro hc
  have wrong := @hc 
  first | (norm_num at wrong) | (revert wrong; decide +kernel)
#print axioms cex1177
set_option maxHeartbeats 55000 in
theorem cex1179 : ¬ (w9type% R1179) := by
  intro hc
  have wrong := @hc (0)
  first | (norm_num at wrong) | (revert wrong; decide +kernel)
#print axioms cex1179
set_option maxHeartbeats 55000 in
theorem cex1187 : ¬ (w9type% R1187) := by
  intro h
  let a : ℕ → ℝ := fun n => if n=0 then 1 else 1/((n:ℝ)*(n+1))
  have recu : ∀ (n : ℕ), n ≥ 2 → ((n:ℝ)-1) * a (n-1) = ((n:ℝ)+1) * a n := by
    intro n hn
    have hn0 : n ≠ 0 := by omega
    have hm : n-1 ≠ 0 := by omega
    have hnR : (2:ℝ) ≤ n := by exact_mod_cast hn
    simp only [a,if_neg hm,if_neg hn0,Nat.cast_sub (show 1 ≤ n by omega),Nat.cast_one]
    field_simp [show (n:ℝ) ≠ 0 by linarith, show (n:ℝ)-1 ≠ 0 by linarith, show (n:ℝ)+1 ≠ 0 by linarith] <;> ring
  have t := h a (by norm_num [a]) recu 0
  norm_num [a] at t
#print axioms cex1187
```

### Proof comparisons · 8

```lean
section
open Real Nat BigOperators
axiom R7 (x y z : ℝ) (hx : x ≥ 0) (hy : y ≥ 0) (hz : z ≥ 0) : x^3 + y^3 + z^3 - 3 * x * y * z ≥ 0
end
section
open Real Nat BigOperators
axiom A334 (x y z : ℝ) (hx : 0 ≤ x) (hy : 0 ≤ y) (hz : 0 ≤ z) : x ^ 3 + y ^ 3 + z ^ 3 ≥ 3 * x * y * z
end
section
open Real Nat BigOperators
axiom R16 (c d : ℝ) : c^2 - c * d + d^2 ≥ c * d
end
section
open Real Nat BigOperators
axiom A140 (a b : ℝ) : a ^ 2 + b ^ 2 ≥ 2 * a * b
end
section
open Real Nat BigOperators
axiom B4 : ∀ a b : ℝ, a^2 + b^2 ≥ 2*a*b
end
section
open Real Nat BigOperators
axiom R19 (a b c : ℝ) : (a^2 + b^2 + c^2) * 3 ≥ (a + b + c)^2
end
section
open Real Nat BigOperators
axiom A180 (x y z: ℝ) : (x + y + z) ^ 2 ≤ 3 * (x ^ 2 + y ^ 2 + z ^ 2)
end
section
open Real Nat BigOperators
axiom B219 (a b c : ℝ) : 8 * (a + b + c) ^ 2 ≥ 6 * (a ^ 2 + b ^ 2 + c ^ 2) + 18 * (a * b + b * c + c * a)
end
section
open Real Nat BigOperators
axiom R22 (x:ℝ) : x^4 ≥ 4*x-3
end
section
open Real Nat BigOperators
axiom B554 (x : ℝ) (hx : 0 < x) : 3 + x ^ 4 ≥ 4 * x
end
section
open Real Nat BigOperators
axiom R32 (x : ℝ) (hx : 0 < x) : (27 + 8 * x)^(1/3) < (1 + x)^(1/3) + (1 + 8 * x)^(1/3)
end
section
open Real Nat BigOperators
axiom B300  (x : ℝ)
  (h₀ : 0 < x) :
  (27 + 8 * x)^(1 / 3) < (1 + x)^(1 / 3) + (8 + x)^(1 / 3)
end
section
open Real Nat BigOperators
axiom R49 : 7 % 2 = 1
end
section



open BigOperators Real Nat Topology Rat

axiom G188 :
  (5^30) % 7 = 1
end
section



open BigOperators Real Nat Topology Rat

axiom G421 : 2 ^ 8 % 5 = 1
end
section











open BigOperators
open Real
open Nat
open Topology

axiom H136 :
  (5^30) % 7 = 1
end
section











open BigOperators
open Real
open Nat
open Topology

axiom H323 :
  (2^8) % 5 = 1
end
section




open BigOperators Real Nat Topology Rat

axiom M79 : 2 ^ 8 % 5 = 1
end
section




open BigOperators Real Nat Topology Rat

axiom T79 : 2 ^ 8 % 5 = 1
end
section




open BigOperators Real Nat Topology Rat

axiom T381 : 5 ^ 30 % 7 = 1
end
section




open BigOperators Real Nat Topology Rat

axiom V323 : 2 ^ 8 % 5 = 1
end
section
open Real Nat BigOperators
axiom R50 (a b : ℝ) : a^6 + 3*a^4*b^2 + 8*b^6 >= 2*a^3*b^3 + 2*a^2*b^4 + 8*a*b^5
end
section
open Real Nat BigOperators
axiom A183 (a b : ℝ) : (a^2 * b + a * b^2 - 2 * b^3)^2 + (a^3 - 2 * b^3 + a * b^2)^2 ≥ 0
end
set_option maxHeartbeats 55000 in
theorem match256 : w9type% A334 := by
  intro v0 v1 v2 v3 v4 v5
  try (casesm* _ ∧ _)
  have hh := @R7 v0 v1 v2 (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega) (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega) (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega)
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match256
#uses match256 R7
set_option maxHeartbeats 55000 in
theorem match262 : w9type% A140 := by
  intro v0 v1
  try (casesm* _ ∧ _)
  have hh := @R16 v0 v1
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match262
#uses match262 R16
set_option maxHeartbeats 55000 in
theorem match276 : w9type% R16 := by
  intro v0 v1
  try (casesm* _ ∧ _)
  have hh := @B4 v0 v1
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match276
#uses match276 B4
set_option maxHeartbeats 55000 in
theorem match307 : w9type% A180 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have hh := @R19 v0 v1 v2
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match307
#uses match307 R19
set_option maxHeartbeats 55000 in
theorem match346 : w9type% B219 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have hh := @R19 v0 v1 v2
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match346
#uses match346 R19
set_option maxHeartbeats 55000 in
theorem match364 : w9type% B554 := by
  intro v0 v1
  try (casesm* _ ∧ _)
  have hh := @R22 v0
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match364
#uses match364 R22
set_option maxHeartbeats 55000 in
theorem match1505 : (w9type% R32) = (w9type% B300) := by
  rfl
#print axioms match1505
set_option maxHeartbeats 55000 in
theorem match2086 : (w9type% R49) = (w9type% G188) := by
  rfl
#print axioms match2086
set_option maxHeartbeats 55000 in
theorem match2087 : (w9type% R49) = (w9type% G421) := by
  rfl
#print axioms match2087
set_option maxHeartbeats 55000 in
theorem match2083 : (w9type% R49) = (w9type% H136) := by
  rfl
#print axioms match2083
set_option maxHeartbeats 55000 in
theorem match2084 : (w9type% R49) = (w9type% H323) := by
  rfl
#print axioms match2084
set_option maxHeartbeats 55000 in
theorem match2076 : (w9type% R49) = (w9type% M79) := by
  rfl
#print axioms match2076
set_option maxHeartbeats 55000 in
theorem match2080 : (w9type% R49) = (w9type% T79) := by
  rfl
#print axioms match2080
set_option maxHeartbeats 55000 in
theorem match2082 : (w9type% R49) = (w9type% T381) := by
  rfl
#print axioms match2082
set_option maxHeartbeats 55000 in
theorem match2078 : (w9type% R49) = (w9type% V323) := by
  rfl
#print axioms match2078
set_option maxHeartbeats 55000 in
theorem match367 : w9type% A183 := by
  intro v0 v1
  try (casesm* _ ∧ _)
  have hh := @R50 v0 v1
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match367
#uses match367 R50
```

### Proof comparisons · 9

```lean
section
open Real Nat BigOperators
axiom R50 (a b : ℝ) : a^6 + 3*a^4*b^2 + 8*b^6 >= 2*a^3*b^3 + 2*a^2*b^4 + 8*a*b^5
end
section
open Real Nat BigOperators
axiom B105 (a b : ℝ) : a ^ 6 + 3 * a ^ 4 * b ^ 2 + 8 * b ^ 6 ≥ 2 * a ^ 3 * b ^ 3 + 2 * a ^ 2 * b ^ 4 + 8 * a * b ^ 5
end
section
open Real Nat BigOperators
axiom R59 (x y : ℝ) : (x ^ 2 + y ^ 2) / 2 ≥ (x + y) ^ 2 / 4
end
section
open Real Nat BigOperators
axiom A118 (a b : ℝ) : (3 / 4) * (a + b) ^ 2 ≥ 3 * a * b
end
section
open Real Nat BigOperators
axiom B4 : ∀ a b : ℝ, a^2 + b^2 ≥ 2*a*b
end
section
open Real Nat BigOperators
axiom R67 :
  ((27 / 64) / (27 / 64 + 1 / 216) * (3 / 4) + (1 / 216) / (27 / 64 + 1 / 216) * (1 / 6)) = (6577 / 8844)
end
section
open Real Nat BigOperators
axiom A126 : 2 % 2 = 0
end
section
open Real Nat BigOperators
axiom B669 : (1 / 9 + 1 / 99 + 1 / 9999) = 1213 / 9999
end
section



open BigOperators Real Nat Topology Rat

axiom G207 :
  54 % 6 = 0
end
section



open BigOperators Real Nat Topology Rat

axiom G426 : 2004 % 12 = 0
end
section











open BigOperators
open Real
open Nat
open Topology

axiom H42 :
  (2000 + 2001 + 2002 + 2003 + 2004 + 2005 + 2006) % 7 = 0
end
section











open BigOperators
open Real
open Nat
open Topology

axiom H275 :
  2004 % 12 = 0
end
section




open BigOperators Real Nat Topology Rat

axiom M31 : 2004 % 12 = 0
end
section




open BigOperators Real Nat Topology Rat

axiom T31 : 2004 % 12 = 0
end
section




open BigOperators Real Nat Topology Rat

axiom T286 : (2000 + 2001 + 2002 + 2003 + 2004 + 2005 + 2006) % 7 = 0
end
section




open BigOperators Real Nat Topology Rat

axiom V42 : (2000 + 2001 + 2002 + 2003 + 2004 + 2005 + 2006) % 7 = 0
end
section




open BigOperators Real Nat Topology Rat

axiom V275 : 2004 % 12 = 0
end
section
open Real Nat BigOperators
axiom R71 (a : ℤ) (h : a ≡ 1 [ZMOD 3] ∨ a ≡ 2 [ZMOD 3]) : a^2 ≡ 1 [ZMOD 3]
end
section




open BigOperators Real Nat Topology Rat

axiom M121 (a : ℤ) : a ^ 2 ≡ 0 [ZMOD 3] ∨ a ^ 2 ≡ 1 [ZMOD 3]
end
section




open BigOperators Real Nat Topology Rat

axiom V365 (a : ℤ) : a ^ 2 ≡ 0 [ZMOD 3] ∨ a ^ 2 ≡ 1 [ZMOD 3]
end
set_option maxHeartbeats 55000 in
theorem match0 : (w9type% R50) = (w9type% B105) := by
  rfl
#print axioms match0
set_option maxHeartbeats 55000 in
theorem match370 : w9type% A118 := by
  intro v0 v1
  try (casesm* _ ∧ _)
  have hh := @R59 v0 v1
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (3) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match370
#uses match370 R59
set_option maxHeartbeats 55000 in
theorem match388 : w9type% B4 := by
  intro v0 v1
  try (casesm* _ ∧ _)
  have hh := @R59 v0 v1
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (4) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match388
#uses match388 R59
set_option maxHeartbeats 55000 in
theorem match2089 : (w9type% R67) = (w9type% A126) := by
  rfl
#print axioms match2089
set_option maxHeartbeats 55000 in
theorem match2096 : (w9type% R67) = (w9type% B669) := by
  rfl
#print axioms match2096
set_option maxHeartbeats 55000 in
theorem match2116 : (w9type% R67) = (w9type% G207) := by
  rfl
#print axioms match2116
set_option maxHeartbeats 55000 in
theorem match2118 : (w9type% R67) = (w9type% G426) := by
  rfl
#print axioms match2118
set_option maxHeartbeats 55000 in
theorem match2112 : (w9type% R67) = (w9type% H42) := by
  rfl
#print axioms match2112
set_option maxHeartbeats 55000 in
theorem match2114 : (w9type% R67) = (w9type% H275) := by
  rfl
#print axioms match2114
set_option maxHeartbeats 55000 in
theorem match2102 : (w9type% R67) = (w9type% M31) := by
  rfl
#print axioms match2102
set_option maxHeartbeats 55000 in
theorem match2108 : (w9type% R67) = (w9type% T31) := by
  rfl
#print axioms match2108
set_option maxHeartbeats 55000 in
theorem match2110 : (w9type% R67) = (w9type% T286) := by
  rfl
#print axioms match2110
set_option maxHeartbeats 55000 in
theorem match2104 : (w9type% R67) = (w9type% V42) := by
  rfl
#print axioms match2104
set_option maxHeartbeats 55000 in
theorem match2106 : (w9type% R67) = (w9type% V275) := by
  rfl
#print axioms match2106
set_option maxHeartbeats 55000 in
theorem match2067 : w9type% M121 := by
  intro a
  by_cases h : a ≡ 0 [ZMOD 3]
  · left
    simpa using h.pow 2
  · right
    apply R71
    change a % 3 ≠ 0 at h
    change a % 3 = 1 % 3 ∨ a % 3 = 2 % 3
    omega
#print axioms match2067
#uses match2067 R71
set_option maxHeartbeats 55000 in
theorem match252 : w9type% V365 := by
  intro a
  by_cases h : a ≡ 0 [ZMOD 3]
  · left
    simpa using h.pow 2
  · right
    apply R71
    change a % 3 ≠ 0 at h
    change a % 3 = 1 % 3 ∨ a % 3 = 2 % 3
    omega
#print axioms match252
#uses match252 R71
```

### Proof comparisons · 10

```lean
section
open Real Nat BigOperators
axiom R74 (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) : (a^4 / (b^2 + b * c + c^2))^(1/5) + (b^4 / (c^2 + c * a + a^2))^(1/5) + (c^4 / (a^2 + a * b + b^2))^(1/5) ≥ (27 * (a * b + b * c + c * a))^(1/5)
end
section
open Real Nat BigOperators
axiom A497 (x y z : ℝ) (hx : 0 < x) (hy : 0 < y) (hz : 0 < z) : (x / (x + y + z))^(3 / 4) + (y / (x + y + z))^(3 / 4) + (z / (x + y + z))^(3 / 4) ≥ 1
end
section
open Real Nat BigOperators
axiom R112 (x y z : ℝ) (h : x + y + z = 3) : x*y + x*z + y*z ≤ 3
end
section
open Real Nat BigOperators
axiom A186 (a b c : ℝ) (hab : a + b + c = 3) : a * b + b * c + c * a ≤ 3
end
section
open Real Nat BigOperators
axiom R121 (a b c: ℝ): a * b + b * c + c * a <= a ^ 2 + b ^ 2 + c ^ 2
end
section
open Real Nat BigOperators
axiom A165 (a b c : ℝ) : a ^ 2 + b ^ 2 + c ^ 2 ≥ a * b + b * c + a * c
end
section
open Real Nat BigOperators
axiom B424 : ∀ (x y z: ℝ), x ^ 2 + y ^ 2 + z ^ 2 ≥ x * y + y * z + z * x
end
section
open Real Nat BigOperators
axiom R143 :
  (1 / 5) * ((20 + 2 * 5 + 10 + 0) / 20) = 2 / 5
end
section
open Real Nat BigOperators
axiom A126 : 2 % 2 = 0
end
section
open Real Nat BigOperators
axiom B669 : (1 / 9 + 1 / 99 + 1 / 9999) = 1213 / 9999
end
section



open BigOperators Real Nat Topology Rat

axiom G207 :
  54 % 6 = 0
end
section



open BigOperators Real Nat Topology Rat

axiom G426 : 2004 % 12 = 0
end
section











open BigOperators
open Real
open Nat
open Topology

axiom H42 :
  (2000 + 2001 + 2002 + 2003 + 2004 + 2005 + 2006) % 7 = 0
end
section











open BigOperators
open Real
open Nat
open Topology

axiom H275 :
  2004 % 12 = 0
end
section




open BigOperators Real Nat Topology Rat

axiom M31 : 2004 % 12 = 0
end
section
open Real Nat BigOperators
axiom R67 :
  ((27 / 64) / (27 / 64 + 1 / 216) * (3 / 4) + (1 / 216) / (27 / 64 + 1 / 216) * (1 / 6)) = (6577 / 8844)
end
section




open BigOperators Real Nat Topology Rat

axiom T31 : 2004 % 12 = 0
end
section




open BigOperators Real Nat Topology Rat

axiom T286 : (2000 + 2001 + 2002 + 2003 + 2004 + 2005 + 2006) % 7 = 0
end
section




open BigOperators Real Nat Topology Rat

axiom V42 : (2000 + 2001 + 2002 + 2003 + 2004 + 2005 + 2006) % 7 = 0
end
section




open BigOperators Real Nat Topology Rat

axiom V275 : 2004 % 12 = 0
end
set_option maxHeartbeats 55000 in
theorem match2327 : (w9type% R74) = (w9type% A497) := by
  rfl
#print axioms match2327
set_option maxHeartbeats 55000 in
theorem match4 : w9type% R112 := by
  intro v0 v1 v2 v3
  try (casesm* _ ∧ _)
  have hh := @A186 v0 v1 v2 (by first | assumption | (constructor <;> assumption) | positivity | linarith | omega)
  first
  | exact hh
  | exact Eq.symm hh
  | (convert hh using 1 <;> ring)
  | (linear_combination (1) * hh)
  | (linarith only [hh])
#print axioms match4
#uses match4 A186
set_option maxHeartbeats 55000 in
theorem match414 : w9type% R121 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have hh := @A165 v0 v1 v2
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match414
#uses match414 A165
set_option maxHeartbeats 55000 in
theorem match452 : (w9type% R121) = (w9type% B424) := by
  rfl
#print axioms match452
set_option maxHeartbeats 55000 in
theorem match2121 : (w9type% R143) = (w9type% A126) := by
  rfl
#print axioms match2121
set_option maxHeartbeats 55000 in
theorem match2128 : (w9type% R143) = (w9type% B669) := by
  rfl
#print axioms match2128
set_option maxHeartbeats 55000 in
theorem match2148 : (w9type% R143) = (w9type% G207) := by
  rfl
#print axioms match2148
set_option maxHeartbeats 55000 in
theorem match2150 : (w9type% R143) = (w9type% G426) := by
  rfl
#print axioms match2150
set_option maxHeartbeats 55000 in
theorem match2144 : (w9type% R143) = (w9type% H42) := by
  rfl
#print axioms match2144
set_option maxHeartbeats 55000 in
theorem match2146 : (w9type% R143) = (w9type% H275) := by
  rfl
#print axioms match2146
set_option maxHeartbeats 55000 in
theorem match2134 : (w9type% R143) = (w9type% M31) := by
  rfl
#print axioms match2134
set_option maxHeartbeats 55000 in
theorem match2120 : (w9type% R143) = (w9type% R67) := by
  rfl
#print axioms match2120
set_option maxHeartbeats 55000 in
theorem match2140 : (w9type% R143) = (w9type% T31) := by
  rfl
#print axioms match2140
set_option maxHeartbeats 55000 in
theorem match2142 : (w9type% R143) = (w9type% T286) := by
  rfl
#print axioms match2142
set_option maxHeartbeats 55000 in
theorem match2136 : (w9type% R143) = (w9type% V42) := by
  rfl
#print axioms match2136
set_option maxHeartbeats 55000 in
theorem match2138 : (w9type% R143) = (w9type% V275) := by
  rfl
#print axioms match2138
```

### Proof comparisons · 11

```lean
section
open Real Nat BigOperators
axiom R146 : ∀ x y u v : ℝ, x^2 + y^2 = 1 ∧ u^2 + v^2 = 1 → x * u + y * v ≤ 1
end
section
open scoped BigOperators Topology Matrix
open Set Filter MeasureTheory
axiom D236 : ∀ {a b f g : ℝ}, a ^ 2 + b ^ 2 = 1 → f ^ 2 + g ^ 2 ≤ 1 → a * f + b * g ≤ 1
end
section
open Real Nat BigOperators
axiom R174 : ∀ a b c : ℝ, a > 0 ∧ b > 0 ∧ c > 0 → (a - b) / (b + c) + (b - c) / (c + a) + (c - a) / (a + b) ≥ 0
end
section
open Real Nat BigOperators
axiom B18 : ∀ x y z : ℝ, x > 0 ∧ y > 0 ∧ z > 0 → (x - y) / (z + x) + (y - z) / (x + y) + (z - x) / (y + z) ≤ 0
end
section
open Real Nat BigOperators
axiom R179 (α : ℝ) : (sin α - 1) ^ 2 ≥ 0
end
section
open Real Nat BigOperators
axiom A549 (β : ℝ) : (sin β - 1) ^ 2 ≥ 0
end
section
open Real Nat BigOperators
axiom R181 (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) (habc : a + b + c = 3) : a^4 + b^4 + c^4 ≥ a^3 + b^3 + c^3
end
section
open Real Nat BigOperators
axiom B202 (a b c : ℝ) (ha : a>0 ∧ b>0 ∧ c>0 ∧ a+b+c=3) : a^4+b^4+c^4 ≥ a^3+b^3+c^3
end
section
open Real Nat BigOperators
axiom R194 (a b c : ℝ) (hx: a > 0 ∧ b > 0 ∧ c > 0) (hab : a + b > c) (hbc : b + c > a) (hca : a + c > b) : a * (b * b + c * c) + b * (c * c + a * a) + c * (a * a + b * b) ≤ a * a * a + b * b * b + c * c * c + 3 * a * b * c
end
section
open Real Nat BigOperators
axiom A953 (m n p : ℝ) (hm : 0 < m) (hn : 0 < n) (hp : 0 < p) : m * (m - n) * (m - p) + n * (n - m) * (n - p) + p * (p - m) * (p - n) ≥ 0
end
section



open BigOperators Real Nat Topology Rat

axiom G82
  (a b c : ℝ)
  (h₀ : 0 < a ∧ 0 < b ∧ 0 < c)
  (h₁ : c < a + b)
  (h₂ : b < a + c)
  (h₃ : a < b + c) :
  a^2 * (b + c - a) + b^2 * (c + a - b) + c^2 * (a + b - c) ≤ 3 * a * b * c
end
section











open BigOperators
open Real
open Nat
open Topology

axiom H197
  (a b c : ℝ)
  (h₀ : 0 < a ∧ 0 < b ∧ 0 < c)
  (h₁ : c < a + b)
  (h₂ : b < a + c)
  (h₃ : a < b + c) :
  a^2 * (b + c - a) + b^2 * (c + a - b) + c^2 * (a + b - c) ≤ 3 * a * b * c
end
section




open BigOperators Real Nat Topology Rat

axiom T442 (a b c : ℝ) (h₀ : 0 < a ∧ 0 < b ∧ 0 < c) (h₁ : c < a + b) (h₂ : b < a + c)
    (h₃ : a < b + c) :
    a ^ 2 * (b + c - a) + b ^ 2 * (c + a - b) + c ^ 2 * (a + b - c) ≤ 3 * a * b * c
end
section




open BigOperators Real Nat Topology Rat

axiom V198 (a b c : ℝ) (h₀ : 0 < a ∧ 0 < b ∧ 0 < c) (h₁ : c < a + b) (h₂ : b < a + c)
  (h₃ : a < b + c) :
  a ^ 2 * (b + c - a) + b ^ 2 * (c + a - b) + c ^ 2 * (a + b - c) ≤ 3 * a * b * c
end
section
open Real Nat BigOperators
axiom R206 (x : ℝ) (hx : x ≥ -1/3) : x / (x ^ 2 + 1) ≤ 1 / 2
end
section
open Real Nat BigOperators
axiom A199 (z : ℝ) (hz : -1/3 ≤ z) : z / (z^2 + 1) ≤ 1/2
end
section
open Real Nat BigOperators
axiom R217 (x : ℝ) (hx : 0 < x ∧ x < π) : (9 * (x ^ 2 * (sin x) ^ 2) + 4) / (x * sin x) ≥ 12
end
section



open BigOperators Real Nat Topology Rat

axiom G247 (x : ℝ) (h₀ : 0 < x ∧ x < Real.pi) :
  12 ≤ (9 * (x ^ 2 * Real.sin x ^ 2) + 4) / (x * Real.sin x)
end
section
open BigOperators Real Nat Topology Rat

axiom H383
  (x : ℝ)
  (h₀ : 0 < x ∧ x < Real.pi) :
  12 ≤ ((9 * (x^2 * (Real.sin x)^2)) + 4) / (x * Real.sin x)
end
section




open BigOperators Real Nat Topology Rat

axiom T138 (x : ℝ) (h₀ : 0 < x ∧ x < Real.pi) :
  12 ≤ (9 * (x ^ 2 * Real.sin x ^ 2) + 4) / (x * Real.sin x)
end
section
open Real Nat BigOperators
axiom R228 (x y z : ℝ) (hx : 0 < x) (hy : 0 < y) (hz : 0 < z) : (x + y) * (y + z) * (z + x) ≥ 8 / 9 * (x + y + z) * (x * y + y * z + z * x)
end
section
open Real Nat BigOperators
axiom A718 (x y z : ℝ) (hx : 0 < x) (hy : 0 < y) (hz : 0 < z) : (x + y) * (y + z) * (z + x) ≥ (8 / 9) * (x + y + z) * (x * y + y * z + z * x)
end
section
open Real Nat BigOperators
axiom R236 (a b c : ℝ) :
  (a^2 + b^2 + c^2)^2 ≥ (a * (b^2 - b * c + c^2) + b * (c^2 - c * a + a^2) + c * (a^2 - a * b + b^2)) * (a + b + c)
end
section
open Real Nat BigOperators
axiom A114 {a b c : ℝ} : (1 / 2) * ((a - b) ^ 2 * (a + b - c) ^ 2 + (b - c) ^ 2 * (b + c - a) ^ 2 + (c - a) ^ 2 * (c + a - b) ^ 2) ≥ 0
end
section
open Real Nat BigOperators
axiom B401 (a b c : ℝ) : (3 * a * b * c + a ^ 3 + b ^ 3 + c ^ 3) * (a + b + c) ≥ 2 * (a ^ 2 + b ^ 2 + c ^ 2) * (a * b + b * c + c * a)
end
set_option maxHeartbeats 55000 in
theorem match31 : w9type% R146 := by
  intro v0 v1 v2 v3 v4
  try (casesm* _ ∧ _)
  have hh := @D236 v0 v1 v2 v3 (by first | assumption | (constructor <;> assumption) | positivity | linarith | omega) (by first | assumption | (constructor <;> assumption) | positivity | linarith | omega)
  first
  | exact hh
  | exact Eq.symm hh
  | (convert hh using 1 <;> ring)
  | (linear_combination (1) * hh)
  | (linarith only [hh])
#print axioms match31
#uses match31 D236
set_option maxHeartbeats 55000 in
theorem match251 : w9type% R174 := by
  intro a b c h
  have H := B18 c b a ⟨h.2.2,h.2.1,h.1⟩
  ring_nf at H ⊢
  linarith only [H]
#print axioms match251
#uses match251 B18
set_option maxHeartbeats 55000 in
theorem match33 : (w9type% R179) = (w9type% A549) := by
  rfl
#print axioms match33
set_option maxHeartbeats 55000 in
theorem match38 : w9type% B202 := by
  intro v0 v1 v2 v3
  try (casesm* _ ∧ _)
  have hh := @R181 v0 v1 v2 (by first | assumption | (constructor <;> assumption) | positivity | linarith | omega) (by first | assumption | (constructor <;> assumption) | positivity | linarith | omega) (by first | assumption | (constructor <;> assumption) | positivity | linarith | omega) (by first | assumption | (constructor <;> assumption) | positivity | linarith | omega)
  first
  | exact hh
  | exact Eq.symm hh
  | (convert hh using 1 <;> ring)
  | (linear_combination (1) * hh)
  | (linarith only [hh])
#print axioms match38
#uses match38 R181
set_option maxHeartbeats 55000 in
theorem match456 : w9type% R194 := by
  intro v0 v1 v2 v3 v4 v5 v6
  try (casesm* _ ∧ _)
  have hh := @A953 v0 v1 v2 (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega) (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega) (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega)
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match456
#uses match456 A953
set_option maxHeartbeats 55000 in
theorem match2075 : w9type% R194 := by
  intro a b c h t u v
  linear_combination G82 a b c h t v u
#print axioms match2075
#uses match2075 G82
set_option maxHeartbeats 55000 in
theorem match2074 : w9type% R194 := by
  intro a b c h t u v
  linear_combination H197 a b c h t v u
#print axioms match2074
#uses match2074 H197
set_option maxHeartbeats 55000 in
theorem match2073 : w9type% R194 := by
  intro a b c h t u v
  linear_combination T442 a b c h t v u
#print axioms match2073
#uses match2073 T442
set_option maxHeartbeats 55000 in
theorem match2054 : w9type% R194 := by
  intro a b c h t u v
  linear_combination V198 a b c h t v u
#print axioms match2054
#uses match2054 V198
set_option maxHeartbeats 55000 in
theorem match48 : (w9type% R206) = (w9type% A199) := by
  rfl
#print axioms match48
set_option maxHeartbeats 55000 in
theorem match479 : (w9type% R217) = (w9type% G247) := by
  rfl
#print axioms match479
set_option maxHeartbeats 55000 in
theorem match476 : (w9type% R217) = (w9type% H383) := by
  rfl
#print axioms match476
set_option maxHeartbeats 55000 in
theorem match473 : (w9type% R217) = (w9type% T138) := by
  rfl
#print axioms match473
set_option maxHeartbeats 55000 in
theorem match51 : (w9type% R228) = (w9type% A718) := by
  rfl
#print axioms match51
set_option maxHeartbeats 55000 in
theorem match498 : w9type% R236 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have hh := @A114 v0 v1 v2
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match498
#uses match498 A114
set_option maxHeartbeats 55000 in
theorem match507 : w9type% R236 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have hh := @B401 v0 v1 v2
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match507
#uses match507 B401
```

### Proof comparisons · 12

```lean
section
open Real Nat BigOperators
axiom R237 (c : ℝ) : (1 + c^2) / 2 ≥ c
end
section
open Real Nat BigOperators
axiom B233 : ∀ a : ℝ, (a + 1) ^ 2 ≥ 4 * a
end
section



open BigOperators Real Nat Topology Rat

axiom G29
  (a : ℝ) :
  a * (2 - a) ≤ 1
end
section











open BigOperators
open Real
open Nat
open Topology

axiom H47
  (a : ℝ) :
  a * (2 - a) ≤ 1
end
section




open BigOperators Real Nat Topology Rat

axiom T291 (a : ℝ) : a * (2 - a) ≤ 1
end
section




open BigOperators Real Nat Topology Rat

axiom V47 (a : ℝ) : a * (2 - a) ≤ 1
end
section
open Real Nat BigOperators
axiom R240 (x y : ℝ) : (x - y) ^ 2 * (7 * x ^ 2 + 7 * y ^ 2 + 10 * x * y) ≥ 0
end
section



open BigOperators Real Nat Topology Rat

axiom G268 (a b : ℝ) (h₀ : 0 < a ∧ 0 < b) : (a + b) ^ 4 ≤ 8 * (a ^ 4 + b ^ 4)
end
section











open BigOperators
open Real
open Nat
open Topology

axiom H303
  (a b : ℝ)
  (h₀ : 0 < a ∧ 0 < b) :
  (a + b)^4 ≤ 8 * (a^4 + b^4)
end
section




open BigOperators Real Nat Topology Rat

axiom M59 (a b : ℝ) (h₀ : 0 < a ∧ 0 < b) : (a + b) ^ 4 ≤ 8 * (a ^ 4 + b ^ 4)
end
section




open BigOperators Real Nat Topology Rat

axiom T59 (a b : ℝ) (h₀ : 0 < a ∧ 0 < b) : (a + b) ^ 4 ≤ 8 * (a ^ 4 + b ^ 4)
end
section




open BigOperators Real Nat Topology Rat

axiom V303 (a b : ℝ) (h₀ : 0 < a ∧ 0 < b) : (a + b) ^ 4 ≤ 8 * (a ^ 4 + b ^ 4)
end
section
open Real Nat BigOperators
axiom R249 : ∀ a b c : ℝ, a + b + c = 0 → (a^7 + b^7 + c^7) / 7 = (a^5 + b^5 + c^5) / 5 * (a^2 + b^2 + c^2) / 2
end
section
open Real Nat BigOperators
axiom B127 (a b c : ℝ) (habc : a + b + c = 0) : (a^2 + b^2 + c^2) / 2 * (a^5 + b^5 + c^5) / 5 = (a^7 + b^7 + c^7) / 7
end
section
open Real Nat BigOperators
axiom R256 (a b c : ℝ) : a^2 + b^2 + c^2 ≥ (a + b + c) * (a + b + c)/3
end
section
open Real Nat BigOperators
axiom A145 (x y z : ℝ) : x ^ 2 + y ^ 2 + z ^ 2 ≥ (x + y + z) ^ 2 / 3
end
section
open Real Nat BigOperators
axiom B219 (a b c : ℝ) : 8 * (a + b + c) ^ 2 ≥ 6 * (a ^ 2 + b ^ 2 + c ^ 2) + 18 * (a * b + b * c + c * a)
end
section
open Real Nat BigOperators
axiom R272 {a b c : ℝ} (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) : (1 / 2) * (1 / a + 1 / b + 1 / c) ≥ 1 / (a + b) + 1 / (b + c) + 1 / (c + a)
end
section
open Real Nat BigOperators
axiom A3 (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) : 1 / a + 1 / b + 1 / c ≥ 2 * (1 / (b + c) + 1 / (c + a) + 1 / (a + b))
end
section
open Real Nat BigOperators
axiom R288 (b c : ℝ) : 2 * (b ^ 2 + c ^ 2) + 5 * b * c ≤ (9 / 4) * (b + c) ^ 2
end
section
open Real Nat BigOperators
axiom A118 (a b : ℝ) : (3 / 4) * (a + b) ^ 2 ≥ 3 * a * b
end
section
open Real Nat BigOperators
axiom B4 : ∀ a b : ℝ, a^2 + b^2 ≥ 2*a*b
end
set_option maxHeartbeats 55000 in
theorem match511 : w9type% B233 := by
  intro v0
  try (casesm* _ ∧ _)
  have hh := @R237 v0
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (2) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match511
#uses match511 R237
set_option maxHeartbeats 55000 in
theorem match523 : w9type% G29 := by
  intro v0
  try (casesm* _ ∧ _)
  have hh := @R237 v0
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (2) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match523
#uses match523 R237
set_option maxHeartbeats 55000 in
theorem match520 : w9type% H47 := by
  intro v0
  try (casesm* _ ∧ _)
  have hh := @R237 v0
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (2) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match520
#uses match520 R237
set_option maxHeartbeats 55000 in
theorem match517 : w9type% T291 := by
  intro v0
  try (casesm* _ ∧ _)
  have hh := @R237 v0
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (2) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match517
#uses match517 R237
set_option maxHeartbeats 55000 in
theorem match514 : w9type% V47 := by
  intro v0
  try (casesm* _ ∧ _)
  have hh := @R237 v0
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (2) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match514
#uses match514 R237
set_option maxHeartbeats 55000 in
theorem match538 : w9type% G268 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have hh := @R240 v0 v1
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match538
#uses match538 R240
set_option maxHeartbeats 55000 in
theorem match535 : w9type% H303 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have hh := @R240 v0 v1
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match535
#uses match535 R240
set_option maxHeartbeats 55000 in
theorem match526 : w9type% M59 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have hh := @R240 v0 v1
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match526
#uses match526 R240
set_option maxHeartbeats 55000 in
theorem match532 : w9type% T59 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have hh := @R240 v0 v1
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match532
#uses match532 R240
set_option maxHeartbeats 55000 in
theorem match529 : w9type% V303 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have hh := @R240 v0 v1
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match529
#uses match529 R240
set_option maxHeartbeats 55000 in
theorem match192 : w9type% R249 := by
  intro v0 v1 v2 v3
  try (casesm* _ ∧ _)
  have hh := @B127 v0 v1 v2 (by first | assumption | (repeat constructor <;> assumption) | (positivity; done) | linarith | omega)
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (-1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match192
#uses match192 B127
set_option maxHeartbeats 55000 in
theorem match570 : w9type% R256 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have hh := @A145 v0 v1 v2
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match570
#uses match570 A145
set_option maxHeartbeats 55000 in
theorem match616 : w9type% B219 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have hh := @R256 v0 v1 v2
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (3) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match616
#uses match616 R256
set_option maxHeartbeats 55000 in
theorem match1654 : w9type% R272 := by
  first
  | exact @A3
  | (intros; apply @A3 <;> (first | assumption | (solve_by_elim only [And.intro]) | positivity) <;> done)
  | (intro v0 v1 v2 v3 v4 v5
     try (casesm* _ ∧ _)
     have hh := @A3 v0 v1 v2 (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega) (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega) (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega)
     first
     | exact hh
     | exact Eq.symm hh
     | (linear_combination (1) * hh)
     | (linarith only [hh])
     | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done); done)
#print axioms match1654
#uses match1654 A3
set_option maxHeartbeats 55000 in
theorem match637 : w9type% A118 := by
  intro v0 v1
  try (casesm* _ ∧ _)
  have hh := @R288 v0 v1
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (3) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match637
#uses match637 R288
set_option maxHeartbeats 55000 in
theorem match652 : w9type% B4 := by
  intro v0 v1
  try (casesm* _ ∧ _)
  have hh := @R288 v0 v1
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (4) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match652
#uses match652 R288
```

### Proof comparisons · 13

```lean
section
open Real Nat BigOperators
axiom R302 (x : ℝ) : 4 * x - x ^ 4 ≤ 3
end
section
open Real Nat BigOperators
axiom B554 (x : ℝ) (hx : 0 < x) : 3 + x ^ 4 ≥ 4 * x
end
section
open Real Nat BigOperators
axiom R310  (a b : ℝ) :
  (1 + a^4) * (1 + b^4) ≥ (1 + a^2 * b^2) * (a^2 + b^2)
end
section
open Real Nat BigOperators
axiom B362 (a b : ℝ) : a^2 * (1 + b^4) + b^2 * (1 + a^4) ≤ (1 + a^4) * (1 + b^4)
end
section
open Real Nat BigOperators
axiom R313 :
  (60 + 100 + 90 + 40 + 50 + 200 + 90) / 7 = 90
end
section
open BigOperators Real Nat Topology Rat
axiom B1414 : 47 + 43 = 90
end
section
open Real Nat BigOperators
axiom R318 (a b c : ℝ) : 2 * (a ^ 4 + b ^ 4 + c ^ 4 + a ^ 2 * b * c + b ^ 2 * a * c + c ^ 2 * a * b) ≥ 2 * (a ^ 3 * b + a ^ 3 * c + b ^ 3 * a + b ^ 3 * c + c ^ 3 * a + c ^ 3 * b)
end
section
open Real Nat BigOperators
axiom A114 {a b c : ℝ} : (1 / 2) * ((a - b) ^ 2 * (a + b - c) ^ 2 + (b - c) ^ 2 * (b + c - a) ^ 2 + (c - a) ^ 2 * (c + a - b) ^ 2) ≥ 0
end
section
open Real Nat BigOperators
axiom B401 (a b c : ℝ) : (3 * a * b * c + a ^ 3 + b ^ 3 + c ^ 3) * (a + b + c) ≥ 2 * (a ^ 2 + b ^ 2 + c ^ 2) * (a * b + b * c + c * a)
end
section
open Real Nat BigOperators
axiom R322 (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) (habc : a + b + c = 1) : a^2 * (b + c) + b^2 * (c + a) + c^2 * (a + b) ≥ 6 * a * b * c
end
section
open Real Nat BigOperators
axiom A1401 (x y z : ℝ) :
    ((x + y + z) / 3) * ((x * y + y * z + z * x) / 3) ≤
    (x + y) * (y + z) * (z + x) / 8
end
section
open Real Nat BigOperators
axiom R326 :
  (2 * (6 / 21 * 1 / 21 + 5 / 21 * 2 / 21 + 3 / 21 * 4 / 21)) = 8 / 63
end
section
open Real Nat BigOperators
axiom A126 : 2 % 2 = 0
end
section
open Real Nat BigOperators
axiom B669 : (1 / 9 + 1 / 99 + 1 / 9999) = 1213 / 9999
end
section



open BigOperators Real Nat Topology Rat

axiom G207 :
  54 % 6 = 0
end
section



open BigOperators Real Nat Topology Rat

axiom G426 : 2004 % 12 = 0
end
section











open BigOperators
open Real
open Nat
open Topology

axiom H42 :
  (2000 + 2001 + 2002 + 2003 + 2004 + 2005 + 2006) % 7 = 0
end
section











open BigOperators
open Real
open Nat
open Topology

axiom H275 :
  2004 % 12 = 0
end
section




open BigOperators Real Nat Topology Rat

axiom M31 : 2004 % 12 = 0
end
section
open Real Nat BigOperators
axiom R67 :
  ((27 / 64) / (27 / 64 + 1 / 216) * (3 / 4) + (1 / 216) / (27 / 64 + 1 / 216) * (1 / 6)) = (6577 / 8844)
end
section




open BigOperators Real Nat Topology Rat

axiom T31 : 2004 % 12 = 0
end
section




open BigOperators Real Nat Topology Rat

axiom T286 : (2000 + 2001 + 2002 + 2003 + 2004 + 2005 + 2006) % 7 = 0
end
set_option maxHeartbeats 55000 in
theorem match673 : w9type% B554 := by
  intro v0 v1
  try (casesm* _ ∧ _)
  have hh := @R302 v0
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match673
#uses match673 R302
set_option maxHeartbeats 55000 in
theorem match675 : w9type% R310 := by
  intro v0 v1
  try (casesm* _ ∧ _)
  have hh := @B362 v0 v1
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match675
#uses match675 B362
set_option maxHeartbeats 55000 in
theorem match2332 : (w9type% R313) = (w9type% B1414) := by
  rfl
#print axioms match2332
set_option maxHeartbeats 55000 in
theorem match681 : w9type% R318 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have hh := @A114 v0 v1 v2
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (2) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match681
#uses match681 A114
set_option maxHeartbeats 55000 in
theorem match690 : w9type% R318 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have hh := @B401 v0 v1 v2
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (2) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match690
#uses match690 B401
set_option maxHeartbeats 55000 in
theorem match705 : w9type% R322 := by
  intro v0 v1 v2 v3 v4 v5 v6
  try (casesm* _ ∧ _)
  have hh := @A1401 v0 v1 v2
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (72) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match705
#uses match705 A1401
set_option maxHeartbeats 55000 in
theorem match2154 : (w9type% R326) = (w9type% A126) := by
  rfl
#print axioms match2154
set_option maxHeartbeats 55000 in
theorem match2161 : (w9type% R326) = (w9type% B669) := by
  rfl
#print axioms match2161
set_option maxHeartbeats 55000 in
theorem match2181 : (w9type% R326) = (w9type% G207) := by
  rfl
#print axioms match2181
set_option maxHeartbeats 55000 in
theorem match2183 : (w9type% R326) = (w9type% G426) := by
  rfl
#print axioms match2183
set_option maxHeartbeats 55000 in
theorem match2177 : (w9type% R326) = (w9type% H42) := by
  rfl
#print axioms match2177
set_option maxHeartbeats 55000 in
theorem match2179 : (w9type% R326) = (w9type% H275) := by
  rfl
#print axioms match2179
set_option maxHeartbeats 55000 in
theorem match2167 : (w9type% R326) = (w9type% M31) := by
  rfl
#print axioms match2167
set_option maxHeartbeats 55000 in
theorem match2152 : (w9type% R326) = (w9type% R67) := by
  rfl
#print axioms match2152
set_option maxHeartbeats 55000 in
theorem match2173 : (w9type% R326) = (w9type% T31) := by
  rfl
#print axioms match2173
set_option maxHeartbeats 55000 in
theorem match2175 : (w9type% R326) = (w9type% T286) := by
  rfl
#print axioms match2175
```

### Proof comparisons · 14

```lean
section
open Real Nat BigOperators
axiom R326 :
  (2 * (6 / 21 * 1 / 21 + 5 / 21 * 2 / 21 + 3 / 21 * 4 / 21)) = 8 / 63
end
section




open BigOperators Real Nat Topology Rat

axiom V42 : (2000 + 2001 + 2002 + 2003 + 2004 + 2005 + 2006) % 7 = 0
end
section




open BigOperators Real Nat Topology Rat

axiom V275 : 2004 % 12 = 0
end
section
open Real Nat BigOperators
axiom R334 :
  (1 / 8 + 1 / 12 + 1 / 24) = 1 / 4
end
section
open Real Nat BigOperators
axiom A126 : 2 % 2 = 0
end
section
open Real Nat BigOperators
axiom B669 : (1 / 9 + 1 / 99 + 1 / 9999) = 1213 / 9999
end
section



open BigOperators Real Nat Topology Rat

axiom G207 :
  54 % 6 = 0
end
section



open BigOperators Real Nat Topology Rat

axiom G426 : 2004 % 12 = 0
end
section











open BigOperators
open Real
open Nat
open Topology

axiom H42 :
  (2000 + 2001 + 2002 + 2003 + 2004 + 2005 + 2006) % 7 = 0
end
section











open BigOperators
open Real
open Nat
open Topology

axiom H275 :
  2004 % 12 = 0
end
section




open BigOperators Real Nat Topology Rat

axiom M31 : 2004 % 12 = 0
end
section
open Real Nat BigOperators
axiom R67 :
  ((27 / 64) / (27 / 64 + 1 / 216) * (3 / 4) + (1 / 216) / (27 / 64 + 1 / 216) * (1 / 6)) = (6577 / 8844)
end
section




open BigOperators Real Nat Topology Rat

axiom T31 : 2004 % 12 = 0
end
section




open BigOperators Real Nat Topology Rat

axiom T286 : (2000 + 2001 + 2002 + 2003 + 2004 + 2005 + 2006) % 7 = 0
end
section
open Real Nat BigOperators
axiom R342 : ∀ a b : ℝ, Real.sqrt (2 * (a ^ 2 + b ^ 2)) ≥ a + b
end
section
open scoped BigOperators Topology Matrix
open Set Filter MeasureTheory
axiom D308 : ∀ (a b x y : ℝ), (a * x + b * y) ^ 2 ≤ (a ^ 2 + b ^ 2) * (x ^ 2 + y ^ 2)
end
section
open Real Nat BigOperators
axiom R343 {a b c : ℝ} (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) : (a^2 + b^2)^2 ≥ (a + b + c) * (a + b - c) * (b + c - a) * (c + a - b)
end
section
open Real Nat BigOperators
axiom A483 : ∀ a b c : ℝ, (2 * a ^ 2 - c ^ 2) ^ 2 + (2 * b ^ 2 - c ^ 2) ^ 2 ≥ 0
end
set_option maxHeartbeats 55000 in
theorem match2169 : (w9type% R326) = (w9type% V42) := by
  rfl
#print axioms match2169
set_option maxHeartbeats 55000 in
theorem match2171 : (w9type% R326) = (w9type% V275) := by
  rfl
#print axioms match2171
set_option maxHeartbeats 55000 in
theorem match2188 : (w9type% R334) = (w9type% A126) := by
  rfl
#print axioms match2188
set_option maxHeartbeats 55000 in
theorem match2195 : (w9type% R334) = (w9type% B669) := by
  rfl
#print axioms match2195
set_option maxHeartbeats 55000 in
theorem match2215 : (w9type% R334) = (w9type% G207) := by
  rfl
#print axioms match2215
set_option maxHeartbeats 55000 in
theorem match2217 : (w9type% R334) = (w9type% G426) := by
  rfl
#print axioms match2217
set_option maxHeartbeats 55000 in
theorem match2211 : (w9type% R334) = (w9type% H42) := by
  rfl
#print axioms match2211
set_option maxHeartbeats 55000 in
theorem match2213 : (w9type% R334) = (w9type% H275) := by
  rfl
#print axioms match2213
set_option maxHeartbeats 55000 in
theorem match2201 : (w9type% R334) = (w9type% M31) := by
  rfl
#print axioms match2201
set_option maxHeartbeats 55000 in
theorem match2185 : (w9type% R334) = (w9type% R67) := by
  rfl
#print axioms match2185
set_option maxHeartbeats 55000 in
theorem match2207 : (w9type% R334) = (w9type% T31) := by
  rfl
#print axioms match2207
set_option maxHeartbeats 55000 in
theorem match2209 : (w9type% R334) = (w9type% T286) := by
  rfl
#print axioms match2209
set_option maxHeartbeats 55000 in
theorem match2203 : (w9type% R334) = (w9type% V42) := by
  rfl
#print axioms match2203
set_option maxHeartbeats 55000 in
theorem match2205 : (w9type% R334) = (w9type% V275) := by
  rfl
#print axioms match2205
set_option maxHeartbeats 55000 in
theorem match250 : w9type% R342 := by
  intro a b
  apply Real.le_sqrt_of_sq_le
  have h := D308 1 1 a b
  norm_num at h
  convert h using 1 <;> ring
#print axioms match250
#uses match250 D308
set_option maxHeartbeats 55000 in
theorem match708 : w9type% R343 := by
  intro v0 v1 v2 v3 v4 v5
  try (casesm* _ ∧ _)
  have hh := @A483 v0 v1 v2
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1 / 2) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match708
#uses match708 A483
```

### Proof comparisons · 15

```lean
section
open Real Nat BigOperators
axiom R346 (a b c : ℝ) :
  (12 * a / (3 * a + 4 * b + 5 * c))^(25 / 27) + (12 * b / (5 * a + 3 * b + 4 * c))^(25 / 27) + (12 * c / (4 * a + 5 * b + 3 * c))^(25 / 27) ≥ 3
end
section
open Real Nat BigOperators
axiom A4 (a b c : ℝ) : (2 * a / (b + c)) ^ (27 / 46) + (2 * b / (a + c)) ^ (27 / 46) + (2 * c / (a + b)) ^ (27 / 46) ≥ 3
end
section
open Real Nat BigOperators
axiom R356 (a b : ℝ) : (a - b) ^ 2 * (a + b) ≥ 0 → a ^ 3 + b ^ 3 ≥ a ^ 2 * b + a * b ^ 2
end
section
open Real Nat BigOperators
axiom A444 (a b : ℝ) (ha : 0 < a) (hb : 0 < b) : (a + b) ^ 3 / 4 ≥ a ^ 2 * b + a * b ^ 2
end
section
open Real Nat BigOperators
axiom R366 (z w : ℂ) : ‖z - w‖ ≥ ‖‖z‖ - ‖w‖‖
end
section


open Topology Filter Real Complex TopologicalSpace Finset
open scoped BigOperators

axiom N58 (x y : ℂ) :
  |‖x‖ - ‖y‖| ≤ ‖x-y‖
end
section
open Real Nat BigOperators
axiom R372 (x y z : ℝ) (hx : 0 < x) (hy : 0 < y) (hz : 0 < z) : 2 * (x + y + z) ^ 3 + 9 * x * y * z ≥ 7 * (x + y + z) * (x * y + y * z + z * x)
end
section
open Real Nat BigOperators
axiom A5 :
    ∀ a b c : ℝ, a > 0 ∧ b > 0 ∧ c > 0 ∧ a + b > c ∧ a + c > b ∧ b + c > a → a * (2 * a^2 - b^2 - c^2) + b * (2 * b^2 - c^2 - a^2) + c * (2 * c^2 - a^2 - b^2) ≥ 0
end
section
open Real Nat BigOperators
axiom B244 (a b c : ℝ) (ha : 0 ≤ a) (hb : 0 ≤ b) (hc : 0 ≤ c) : a^3 + b^3 + c^3 + a * b * c ≥ 1 / 2 * (a + b) * (b + c) * (c + a)
end
section
open Real Nat BigOperators
axiom R405 (a b c : ℝ) (ha : a ≥ 0) (hb : b ≥ 0) (hc : c ≥ 0) : (a + b) * (b + c) * (a + c) ≥ 8 * a * b * c
end
section
open Real Nat BigOperators
axiom A1401 (x y z : ℝ) :
    ((x + y + z) / 3) * ((x * y + y * z + z * x) / 3) ≤
    (x + y) * (y + z) * (z + x) / 8
end
section
open Real Nat BigOperators
axiom R423 (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) (habc : a * b * c = 1) : 1 / a ^ 2 + 1 / b ≥ 4 / (a ^ 2 + b)
end
section
open Real Nat BigOperators
axiom B711 (a b : ℝ) (ha : 0 < a) (hb : 0 < b) :
    1 / a + 1 / b ≥ 4 / (a + b)
end
section
open Real Nat BigOperators
axiom R434 : 32 % 9 = 5
end
section



open BigOperators Real Nat Topology Rat

axiom G199 :
  (1 * 3 * 5 * 7 * 9 * 11 * 13) % 10 = 5
end
section











open BigOperators
open Real
open Nat
open Topology

axiom H14 :
  (1 * 3 * 5 * 7 * 9 * 11 * 13) % 10 = 5
end
section




open BigOperators Real Nat Topology Rat

axiom T257 : 1 * 3 * 5 * 7 * 9 * 11 * 13 % 10 = 5
end
section




open BigOperators Real Nat Topology Rat

axiom V13 : 1 * 3 * 5 * 7 * 9 * 11 * 13 % 10 = 5
end
section
open Real Nat BigOperators
axiom R448 : ∀ a b c : ℝ, a^3 + b^3 + c^3 - 3*a*b*c = 1/2 * (a + b + c) * ((a - b)^2 + (b - c)^2 + (c - a)^2)
end
section
open Real Nat BigOperators
axiom A198 (a b c : ℝ) (h : a + b + c = 0) : a^3 + b^3 + c^3 - 3 * a * b * c = 1 / 2 * (a + b + c) * ((a - b)^2 + (b - c)^2 + (c - a)^2)
end
section
open Real Nat BigOperators
axiom R457 (x y z : ℝ) : (x^2+y^2+z^2)/2 ≥ (x+y+z)^2/6
end
section
open Real Nat BigOperators
axiom A145 (x y z : ℝ) : x ^ 2 + y ^ 2 + z ^ 2 ≥ (x + y + z) ^ 2 / 3
end
section
open Real Nat BigOperators
axiom B219 (a b c : ℝ) : 8 * (a + b + c) ^ 2 ≥ 6 * (a ^ 2 + b ^ 2 + c ^ 2) + 18 * (a * b + b * c + c * a)
end
section
open Real Nat BigOperators
axiom R461 (x y : ℤ) (h₁ : x + y = 8) (h₂ : x^2 + y^2 = 34) : x*y = 15
end
section
open BigOperators Real Nat Topology Rat
axiom B1484 
    (x y : ℤ) -- Put x and y in assumptions
    (h_sum : x + y = 8) -- First condition
    (h_sum_sq : x^2 + y^2 = 34) -- Second condition
    : x * y = 15
end
section
open Real Nat BigOperators
axiom R462 (r s t : ℝ) :
  r^3 + s^3 + t^3 - 3 * r * s * t =
    (r + s + t) * ((r + s + t)^2 - 3 * (r * s + s * t + r * t))
end
section
open Real Nat BigOperators
axiom B92 (x y z : ℝ) : x^3 + y^3 + z^3 - 3*x*y*z = (x + y + z)*(x^2 + y^2 + z^2 - x*y - x*z - y*z)
end
set_option maxHeartbeats 55000 in
theorem match2333 : (w9type% R346) = (w9type% A4) := by
  rfl
#print axioms match2333
set_option maxHeartbeats 55000 in
theorem match712 : w9type% A444 := by
  intro v0 v1 v2 v3
  try (casesm* _ ∧ _)
  have hh := @R356 v0 v1 (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega)
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1 / 4) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match712
#uses match712 R356
set_option maxHeartbeats 55000 in
theorem match253 : (w9type% R366) = (w9type% N58) := by
  rfl
#print axioms match253
set_option maxHeartbeats 55000 in
theorem match715 : w9type% A5 := by
  intro v0 v1 v2 v3
  try (casesm* _ ∧ _)
  have hh := @R372 v0 v1 v2 (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega) (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega) (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega)
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match715
#uses match715 R372
set_option maxHeartbeats 55000 in
theorem match720 : w9type% R372 := by
  intro v0 v1 v2 v3 v4 v5
  try (casesm* _ ∧ _)
  have hh := @B244 v0 v1 v2 (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega) (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega) (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega)
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (2) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match720
#uses match720 B244
set_option maxHeartbeats 55000 in
theorem match735 : w9type% R405 := by
  intro v0 v1 v2 v3 v4 v5
  try (casesm* _ ∧ _)
  have hh := @A1401 v0 v1 v2
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (72) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match735
#uses match735 A1401
set_option maxHeartbeats 55000 in
theorem match1777 : w9type% R423 := by
  first
  | exact @B711
  | (intros; apply @B711 <;> (first | assumption | (solve_by_elim only [And.intro]) | positivity) <;> done)
#print axioms match1777
#uses match1777 B711
set_option maxHeartbeats 55000 in
theorem match2340 : (w9type% R434) = (w9type% G199) := by
  rfl
#print axioms match2340
set_option maxHeartbeats 55000 in
theorem match2338 : (w9type% R434) = (w9type% H14) := by
  rfl
#print axioms match2338
set_option maxHeartbeats 55000 in
theorem match2336 : (w9type% R434) = (w9type% T257) := by
  rfl
#print axioms match2336
set_option maxHeartbeats 55000 in
theorem match2334 : (w9type% R434) = (w9type% V13) := by
  rfl
#print axioms match2334
set_option maxHeartbeats 55000 in
theorem match65 : w9type% A198 := by
  intro v0 v1 v2 v3
  try (casesm* _ ∧ _)
  have hh := @R448 v0 v1 v2
  first
  | exact hh
  | exact Eq.symm hh
  | (convert hh using 1 <;> ring)
  | (linear_combination (1) * hh)
  | (linarith only [hh])
#print axioms match65
#uses match65 R448
set_option maxHeartbeats 55000 in
theorem match739 : w9type% A145 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have hh := @R457 v0 v1 v2
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (2) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match739
#uses match739 R457
set_option maxHeartbeats 55000 in
theorem match784 : w9type% B219 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have hh := @R457 v0 v1 v2
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (6) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match784
#uses match784 R457
set_option maxHeartbeats 55000 in
theorem match66 : (w9type% R461) = (w9type% B1484) := by
  rfl
#print axioms match66
set_option maxHeartbeats 55000 in
theorem match1795 : w9type% R462 := by
  first
  | exact @B92
  | (intros; apply @B92 <;> (first | assumption | (solve_by_elim only [And.intro]) | positivity) <;> done)
  | (intro v0 v1 v2
     try (casesm* _ ∧ _)
     have hh := @B92 v0 v1 v2
     first
     | exact hh
     | exact Eq.symm hh
     | (linear_combination (1) * hh)
     | (linarith only [hh])
     | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done); done)
#print axioms match1795
#uses match1795 B92
```

### Proof comparisons · 16

```lean
section
open Real Nat BigOperators
axiom R471 (a : ℤ) : a^2 ≡ 0 [ZMOD 4] ∨ a^2 ≡ 1 [ZMOD 4]
end
section
open Real Nat BigOperators
axiom A293 : ∀ n : ℤ, n ^ 2 ≡ 0 [ZMOD 4] ∨ n ^ 2 ≡ 1 [ZMOD 4]
end
section



open BigOperators Real Nat Topology Rat

axiom G485 (a : ℤ) : a ^ 2 % 4 = 0 ∨ a ^ 2 % 4 = 1
end
section











open BigOperators
open Real
open Nat
open Topology

axiom H271
  (a : ℤ) :
  (a^2 % 4) = 0 ∨ (a^2 % 4) = 1
end
section




open BigOperators Real Nat Topology Rat

axiom M27 (a : ℤ) : a ^ 2 ≡ 0 [ZMOD 4] ∨ a ^ 2 ≡ 1 [ZMOD 4]
end
section




open BigOperators Real Nat Topology Rat

axiom T27 (a : ℤ) : a ^ 2 % 4 = 0 ∨ a ^ 2 % 4 = 1
end
section




open BigOperators Real Nat Topology Rat

axiom V271 (a : ℤ) : a ^ 2 ≡ 0 [ZMOD 4] ∨ a ^ 2 ≡ 1 [ZMOD 4]
end
section
open Real Nat BigOperators
axiom R473 (a b : ℝ) (x : ℝ) : a * Real.sin x + b * Real.cos x ≤ Real.sqrt (a ^ 2 + b ^ 2)
end
section
open Real Nat BigOperators
axiom R166 (a b : ℝ) : ∀ θ : ℝ, a * Real.sin θ + b * Real.cos θ ≤ Real.sqrt (a ^ 2 + b ^ 2)
end
section
open Real Nat BigOperators
axiom R476 : ∀ a b c : ℝ, a > 0 ∧ b > 0 ∧ c > 0 → (a + b + c) ^ 2 ≤ 3 * (a ^ 2 + b ^ 2 + c ^ 2)
end
section
open Real Nat BigOperators
axiom A180 (x y z: ℝ) : (x + y + z) ^ 2 ≤ 3 * (x ^ 2 + y ^ 2 + z ^ 2)
end
section
open Real Nat BigOperators
axiom B219 (a b c : ℝ) : 8 * (a + b + c) ^ 2 ≥ 6 * (a ^ 2 + b ^ 2 + c ^ 2) + 18 * (a * b + b * c + c * a)
end
section
open Real Nat BigOperators
axiom R494 (x y z : ℝ) (hx : 0 < x) (hy : 0 < y) (hz : 0 < z) : 4 / (x ^ 2 + y * z) ≤ 1 / (x * y) + 1 / (x * z)
end
section
open Real Nat BigOperators
axiom A349  (x y z : ℝ)
  (h₀ : 0 < x ∧ 0 < y ∧ 0 < z) :
  4 / (x^2 + y * z) ≤ 1 / (x * y) + 1 / (x * z)
end
section
open Real Nat BigOperators
axiom R496 (x y z : ℤ) (h : (x - y) ^ 2 + (y - z) ^ 2 + (z - x) ^ 2 = x * y * z) : (x + y + z + 6) ∣ (x ^ 3 + y ^ 3 + z ^ 3)
end
section



open BigOperators Real Nat Topology Rat

axiom G276 (x y z : ℤ)
  (h₀ : (x - y) ^ 2 + (y - z) ^ 2 + (z - x) ^ 2 = x * y * z) :
  x + y + z + 6 ∣ x ^ 3 + y ^ 3 + z ^ 3
end
section











open BigOperators
open Real
open Nat
open Topology

axiom H286
  (x y z : ℤ)
  (h₀ : (x - y)^2 + (y - z)^2 + (z - x)^2 = x * y * z) :
  (x + y + z + 6) ∣ (x^3 + y^3 + z^3)
end
section




open BigOperators Real Nat Topology Rat

axiom M42 (x y z : ℤ)
  (h₀ : (x - y) ^ 2 + (y - z) ^ 2 + (z - x) ^ 2 = x * y * z) :
  x + y + z + 6 ∣ x ^ 3 + y ^ 3 + z ^ 3
end
section




open BigOperators Real Nat Topology Rat

axiom T42 (x y z : ℤ)
  (h₀ : (x - y) ^ 2 + (y - z) ^ 2 + (z - x) ^ 2 = x * y * z) :
  x + y + z + 6 ∣ x ^ 3 + y ^ 3 + z ^ 3
end
section




open BigOperators Real Nat Topology Rat

axiom V286 (x y z : ℤ)
  (h₀ : (x - y) ^ 2 + (y - z) ^ 2 + (z - x) ^ 2 = x * y * z) :
  x + y + z + 6 ∣ x ^ 3 + y ^ 3 + z ^ 3
end
section
open Real Nat BigOperators
axiom R508 (x y z : ℝ) (hx : 0 < x) (hy : 0 < y) (hz : 0 < z) : (x^3 + y^3 + z^3)^2 ≥ (9/8)*(x^2 + y*z)*(y^2 + z*x)*(z^2 + x*y)
end
section
open Real Nat BigOperators
axiom B98 (x y z : ℝ) (hx : 0 ≤ x) (hy : 0 ≤ y) (hz : 0 ≤ z) : 8 * (x ^ 3 + y ^ 3 + z ^ 3) ^ 2 ≥ 9 * (x ^ 2 + y * z) * (y ^ 2 + z * x) * (z ^ 2 + x * y)
end
set_option maxHeartbeats 55000 in
theorem match69 : (w9type% R471) = (w9type% A293) := by
  rfl
#print axioms match69
set_option maxHeartbeats 55000 in
theorem match2063 : (w9type% R471) = (w9type% G485) := by
  rfl
#print axioms match2063
set_option maxHeartbeats 55000 in
theorem match2062 : (w9type% R471) = (w9type% H271) := by
  rfl
#print axioms match2062
set_option maxHeartbeats 55000 in
theorem match72 : (w9type% R471) = (w9type% M27) := by
  rfl
#print axioms match72
set_option maxHeartbeats 55000 in
theorem match2061 : (w9type% R471) = (w9type% T27) := by
  rfl
#print axioms match2061
set_option maxHeartbeats 55000 in
theorem match75 : (w9type% R471) = (w9type% V271) := by
  rfl
#print axioms match75
set_option maxHeartbeats 55000 in
theorem match2033 : (w9type% R473) = (w9type% R166) := by
  rfl
#print axioms match2033
set_option maxHeartbeats 55000 in
theorem match79 : w9type% R476 := by
  intro v0 v1 v2 v3
  try (casesm* _ ∧ _)
  have hh := @A180 v0 v1 v2
  first
  | exact hh
  | exact Eq.symm hh
  | (convert hh using 1 <;> ring)
  | (linear_combination (1) * hh)
  | (linarith only [hh])
#print axioms match79
#uses match79 A180
set_option maxHeartbeats 55000 in
theorem match834 : w9type% R476 := by
  intro v0 v1 v2 v3
  try (casesm* _ ∧ _)
  have hh := @B219 v0 v1 v2
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match834
#uses match834 B219
set_option maxHeartbeats 55000 in
theorem match98 : w9type% A349 := by
  intro v0 v1 v2 v3
  try (casesm* _ ∧ _)
  have hh := @R494 v0 v1 v2 (by first | assumption | (constructor <;> assumption) | positivity | linarith | omega) (by first | assumption | (constructor <;> assumption) | positivity | linarith | omega) (by first | assumption | (constructor <;> assumption) | positivity | linarith | omega)
  first
  | exact hh
  | exact Eq.symm hh
  | (convert hh using 1 <;> ring)
  | (linear_combination (1) * hh)
  | (linarith only [hh])
#print axioms match98
#uses match98 R494
set_option maxHeartbeats 55000 in
theorem match851 : (w9type% R496) = (w9type% G276) := by
  rfl
#print axioms match851
set_option maxHeartbeats 55000 in
theorem match848 : (w9type% R496) = (w9type% H286) := by
  rfl
#print axioms match848
set_option maxHeartbeats 55000 in
theorem match99 : (w9type% R496) = (w9type% M42) := by
  rfl
#print axioms match99
set_option maxHeartbeats 55000 in
theorem match845 : (w9type% R496) = (w9type% T42) := by
  rfl
#print axioms match845
set_option maxHeartbeats 55000 in
theorem match102 : (w9type% R496) = (w9type% V286) := by
  rfl
#print axioms match102
set_option maxHeartbeats 55000 in
theorem match855 : w9type% R508 := by
  intro v0 v1 v2 v3 v4 v5
  try (casesm* _ ∧ _)
  have hh := @B98 v0 v1 v2 (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega) (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega) (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega)
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1 / 8) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match855
#uses match855 B98
```

### Proof comparisons · 17

```lean
section
open Real Nat BigOperators
axiom R511 (x y z: ℝ) : x ^ 2 - 2 * x * y + y ^ 2 + y ^ 2 - 2 * y * z + z ^ 2 + x ^ 2 - 2 * x * z + z ^ 2 ≥ 0
end
section
open Real Nat BigOperators
axiom A145 (x y z : ℝ) : x ^ 2 + y ^ 2 + z ^ 2 ≥ (x + y + z) ^ 2 / 3
end
section
open Real Nat BigOperators
axiom B219 (a b c : ℝ) : 8 * (a + b + c) ^ 2 ≥ 6 * (a ^ 2 + b ^ 2 + c ^ 2) + 18 * (a * b + b * c + c * a)
end
section
open Real Nat BigOperators
axiom R521 (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) : (a / (b + c) + b / (c + a))^(1 / 3) + (b / (c + a) + c / (a + b))^(1 / 3) + (c / (a + b) + a / (b + c))^(1 / 3) ≥ 3
end
section
open Real Nat BigOperators
axiom A776 (a b k : ℝ) (ha : 0 < a) (hb : 0 < b) (hk : 7 ≤ k) : (a / (a + k * b))^(1 / 3) + (b / (b + k * a))^(1 / 3) ≥ 2 / (k + 1)^(1 / 3)
end
section
open Real Nat BigOperators
axiom R525 (a b : ℝ) (ha : 0 < a) (hb : 0 < b) : 8 * (a^4 + b^4) ≥ (a + b)^4
end
section



open BigOperators Real Nat Topology Rat

axiom G268 (a b : ℝ) (h₀ : 0 < a ∧ 0 < b) : (a + b) ^ 4 ≤ 8 * (a ^ 4 + b ^ 4)
end
section











open BigOperators
open Real
open Nat
open Topology

axiom H303
  (a b : ℝ)
  (h₀ : 0 < a ∧ 0 < b) :
  (a + b)^4 ≤ 8 * (a^4 + b^4)
end
section




open BigOperators Real Nat Topology Rat

axiom M59 (a b : ℝ) (h₀ : 0 < a ∧ 0 < b) : (a + b) ^ 4 ≤ 8 * (a ^ 4 + b ^ 4)
end
section




open BigOperators Real Nat Topology Rat

axiom T59 (a b : ℝ) (h₀ : 0 < a ∧ 0 < b) : (a + b) ^ 4 ≤ 8 * (a ^ 4 + b ^ 4)
end
section




open BigOperators Real Nat Topology Rat

axiom V303 (a b : ℝ) (h₀ : 0 < a ∧ 0 < b) : (a + b) ^ 4 ≤ 8 * (a ^ 4 + b ^ 4)
end
section
open Real Nat BigOperators
axiom R536 (x y z: ℝ) : (x * z) ^ 2 + (y * x) ^ 2 + (z * y) ^ 2 ≥ x * y * z * (x + y + z)
end
section
open Real Nat BigOperators
axiom A100 {a b c : ℝ} : 2 * a ^ 2 * b * c + 2 * a * b ^ 2 * c + 2 * a * b * c ^ 2 ≤ 2 * a ^ 2 * b ^ 2 + 2 * b ^ 2 * c ^ 2 + 2 * c ^ 2 * a ^ 2
end
section
open Real Nat BigOperators
axiom B462 (a b c : ℝ) : a ^ 2 * b ^ 2 + a ^ 2 * c ^ 2 + b ^ 2 * c ^ 2 ≥ a ^ 2 * b * c + a * b ^ 2 * c + a * b * c ^ 2
end
section
open Real Nat BigOperators
axiom R547 (a b c d : ℝ) : (3 / 2) * (a ^ 4 + b ^ 4 + c ^ 4 + d ^ 4) ≥ a ^ 2 * b ^ 2 + a ^ 2 * c ^ 2 + a ^ 2 * d ^ 2 + b ^ 2 * c ^ 2 + b ^ 2 * d ^ 2 + c ^ 2 * d ^ 2
end
section
open Real Nat BigOperators
axiom A786 (a b c d : ℝ) : (3 / 8) * (a ^ 2 + b ^ 2 + c ^ 2 + d ^ 2) ^ 2 ≥ d ^ 2 * a ^ 2 + c ^ 2 * a ^ 2 + a ^ 2 * b ^ 2 + b ^ 2 * c ^ 2 + c ^ 2 * d ^ 2 + b ^ 2 * d ^ 2
end
section
open Real Nat BigOperators
axiom R560 (a b c : ℝ) : a^2 + b^2 + c^2 + 3 * (a * b + b * c + c * a) ≥ 4 * (a * b + b * c + c * a)
end
section
open Real Nat BigOperators
axiom A165 (a b c : ℝ) : a ^ 2 + b ^ 2 + c ^ 2 ≥ a * b + b * c + a * c
end
section
open Real Nat BigOperators
axiom R583 (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) : a^3 + b^3 + c^3 + a^2 * b + b^2 * c + c^2 * a ≥ 2 * (a^2 * c + c^2 * b + b^2 * a)
end
section
open Real Nat BigOperators
axiom A301 (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) : a^3 + b^3 + c^3 + a * b^2 + b * c^2 + c * a^2 ≥ 2 * (a^2 * b + b^2 * c + c^2 * a)
end
section
open Real Nat BigOperators
axiom B382 (x y z : ℝ) (hx : 0 ≤ x) (hy : 0 ≤ y) (hz : 0 ≤ z) : (x + y) * (y + z) * (z + x) ≥ (x + 2 * y - z) * (y + 2 * z - x) * (z + 2 * x - y)
end
section
open Real Nat BigOperators
axiom R589 : 2^(1+2+3) - (2^1 + 2^2 + 2^3) = 50
end
section
open Real Nat BigOperators
axiom R307 :
  6 * 3 + 10 * 1 + 15 * 1 + 7 * 1 = 50
end
set_option maxHeartbeats 55000 in
theorem match858 : w9type% R511 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have hh := @A145 v0 v1 v2
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (3) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match858
#uses match858 A145
set_option maxHeartbeats 55000 in
theorem match903 : w9type% R511 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have hh := @B219 v0 v1 v2
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match903
#uses match903 B219
set_option maxHeartbeats 55000 in
theorem match1836 : w9type% A776 := by
  first
  | exact @R521
  | (intros; apply @R521 <;> (first | assumption | (solve_by_elim only [And.intro]) | positivity) <;> done)
  | (intro v0 v1 v2 v3 v4 v5
     try (casesm* _ ∧ _)
     have hh := @R521 v0 v1 v2 (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega) (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega) (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega)
     first
     | exact hh
     | exact Eq.symm hh
     | (linear_combination (1) * hh)
     | (linarith only [hh])
     | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done); done)
#print axioms match1836
#uses match1836 R521
set_option maxHeartbeats 55000 in
theorem match934 : w9type% G268 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have hh := @R525 v0 v1 (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega) (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega)
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match934
#uses match934 R525
set_option maxHeartbeats 55000 in
theorem match931 : w9type% H303 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have hh := @R525 v0 v1 (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega) (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega)
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match931
#uses match931 R525
set_option maxHeartbeats 55000 in
theorem match922 : w9type% M59 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have hh := @R525 v0 v1 (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega) (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega)
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match922
#uses match922 R525
set_option maxHeartbeats 55000 in
theorem match928 : w9type% T59 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have hh := @R525 v0 v1 (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega) (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega)
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match928
#uses match928 R525
set_option maxHeartbeats 55000 in
theorem match2052 : w9type% R525 := by
  intro a b ha hb
  exact V303 a b ⟨ha,hb⟩
#print axioms match2052
#uses match2052 V303
set_option maxHeartbeats 55000 in
theorem match937 : w9type% A100 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have hh := @R536 v0 v1 v2
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (2) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match937
#uses match937 R536
set_option maxHeartbeats 55000 in
theorem match954 : w9type% R536 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have hh := @B462 v0 v1 v2
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match954
#uses match954 B462
set_option maxHeartbeats 55000 in
theorem match960 : w9type% R547 := by
  intro v0 v1 v2 v3
  try (casesm* _ ∧ _)
  have hh := @A786 v0 v1 v2 v3
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (4) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match960
#uses match960 A786
set_option maxHeartbeats 55000 in
theorem match966 : w9type% R560 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have hh := @A165 v0 v1 v2
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match966
#uses match966 A165
set_option maxHeartbeats 55000 in
theorem match1009 : w9type% B219 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have hh := @R560 v0 v1 v2
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (2) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match1009
#uses match1009 R560
set_option maxHeartbeats 55000 in
theorem match1026 : w9type% R583 := by
  intro v0 v1 v2 v3 v4 v5
  try (casesm* _ ∧ _)
  have hh := @A301 v0 v2 v1 (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega) (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega) (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega)
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match1026
#uses match1026 A301
set_option maxHeartbeats 55000 in
theorem match1029 : w9type% R583 := by
  intro v0 v1 v2 v3 v4 v5
  try (casesm* _ ∧ _)
  have hh := @B382 v0 v1 v2 (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega) (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega) (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega)
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1 / 2) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match1029
#uses match1029 B382
set_option maxHeartbeats 55000 in
theorem match2331 : (w9type% R589) = (w9type% R307) := by
  rfl
#print axioms match2331
```

### Proof comparisons · 18

```lean
section
open Real Nat BigOperators
axiom R592 : ∀ b c : ℝ, b^2 - b*c + c^2 ≥ (b + c)^2 / 4
end
section
open Real Nat BigOperators
axiom A118 (a b : ℝ) : (3 / 4) * (a + b) ^ 2 ≥ 3 * a * b
end
section
open Real Nat BigOperators
axiom B295 (a b : ℝ) : (a + b) ^ 2 - 3 * a * b ≥ (a + b) ^ 2 / 4
end
section
open Real Nat BigOperators
axiom R597 (x y : ℝ) : x^2 + y^2 + 1 ≥ x*y + x + y
end
section
open Real Nat BigOperators
axiom A29 (x y: ℝ): x ^ 2 + x + y ^ 2 + y + 1 ≥ x * y
end
section
open Real Nat BigOperators
axiom R604 (a b : ℝ) : a ^ 2 - 2 * a * b + b ^ 2 ≥ 0
end
section
open Real Nat BigOperators
axiom A140 (a b : ℝ) : a ^ 2 + b ^ 2 ≥ 2 * a * b
end
section
open Real Nat BigOperators
axiom B4 : ∀ a b : ℝ, a^2 + b^2 ≥ 2*a*b
end
section
open Real Nat BigOperators
axiom R605 (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) : 2 / (a + b) + 2 / (b + c) + 2 / (c + a) ≥ 9 / (a + b + c)
end
section
open Real Nat BigOperators
axiom A507 (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) : (1 / a + 1 / b + 1 / c) ≥ (2 / (a + b) + 2 / (b + c) + 2 / (c + a)) ∧ (2 / (a + b) + 2 / (b + c) + 2 / (c + a)) ≥ 9 / (a + b + c)
end
section



open BigOperators Real Nat Topology Rat

axiom G16
  (x y z : ℝ)
  (h₀ : 0 < x ∧ 0 < y ∧ 0 < z) :
  9 / (x + y + z) ≤ 2 / (x + y) + 2 / (y + z) + 2 / (z + x)
end
section











open BigOperators
open Real
open Nat
open Topology

axiom H121
  (x y z : ℝ)
  (h₀ : 0 < x ∧ 0 < y ∧ 0 < z) :
  9 / (x + y + z) ≤ 2 / (x + y) + 2 / (y + z) + 2 / (z + x)
end
section




open BigOperators Real Nat Topology Rat

axiom T366 (x y z : ℝ) (h₀ : 0 < x ∧ 0 < y ∧ 0 < z) :
    9 / (x + y + z) ≤ 2 / (x + y) + 2 / (y + z) + 2 / (z + x)
end
section




open BigOperators Real Nat Topology Rat

axiom V122 (x y z : ℝ) (h₀ : 0 < x ∧0 < y ∧ 0 < z) :
  9 / (x + y + z) ≤ 2 / (x + y) + 2 / (y + z) + 2 / (z + x)
end
section
open Real Nat BigOperators
axiom R607 (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) : (1 + a / b) * (1 + b / c) * (1 + c / a) = 9 → 1 / a + 1 / b + 1 / c = 10 / (a + b + c)
end
section
open Real Nat BigOperators
axiom B1054 {a b c : ℝ} (ha : 0 < a) (hb : 0 < b) (hc : 0 < c)
    (h : (1 + a / b) * (1 + b / c) * (1 + c / a) = 9) :
    1 / a + 1 / b + 1 / c = 10 / (a + b + c)
end
section
open Real Nat BigOperators
axiom R609 (a b c : ℝ) : a^3 + b^3 + c^3 - 3*a*b*c = (a + b + c)*((a - b)^2 + (b - c)^2 + (c - a)^2)/2
end
section
open Real Nat BigOperators
axiom A198 (a b c : ℝ) (h : a + b + c = 0) : a^3 + b^3 + c^3 - 3 * a * b * c = 1 / 2 * (a + b + c) * ((a - b)^2 + (b - c)^2 + (c - a)^2)
end
section
open Real Nat BigOperators
axiom R615 (b c : ℝ) : (b - c) ^ 2 ≥ 0
end
section
open Real Nat BigOperators
axiom A935 (x y α β : ℝ) : (x * β - y * α) ^ 2 ≥ 0
end
section
open Real Nat BigOperators
axiom R617  (a b c : ℝ) :
  a^4 + b^4 + c^4 ≥ a^3 * b + b^3 * c + c^3 * a
end
section
open Real Nat BigOperators
axiom A176 (x y z : ℝ) : x^4 + y^4 + z^4 + x*y^3 + y*z^3 + z*x^3 ≥ 2*(x*y^3 + y*z^3 + z*x^3)
end
section
open Real Nat BigOperators
axiom B86 (c b : ℝ) : c^4 + b^4 ≥ c^3 * b + c * b^3
end
set_option maxHeartbeats 55000 in
theorem match1035 : w9type% R592 := by
  intro v0 v1
  try (casesm* _ ∧ _)
  have hh := @A118 v0 v1
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match1035
#uses match1035 A118
set_option maxHeartbeats 55000 in
theorem match1059 : w9type% R592 := by
  intro v0 v1
  try (casesm* _ ∧ _)
  have hh := @B295 v0 v1
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match1059
#uses match1059 B295
set_option maxHeartbeats 55000 in
theorem match2047 : w9type% R597 := by
  intro x y
  linear_combination A29 (-x) (-y)
#print axioms match2047
#uses match2047 A29
set_option maxHeartbeats 55000 in
theorem match1083 : w9type% R604 := by
  intro v0 v1
  try (casesm* _ ∧ _)
  have hh := @A140 v0 v1
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match1083
#uses match1083 A140
set_option maxHeartbeats 55000 in
theorem match1098 : w9type% R604 := by
  intro v0 v1
  try (casesm* _ ∧ _)
  have hh := @B4 v0 v1
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match1098
#uses match1098 B4
set_option maxHeartbeats 55000 in
theorem match1888 : w9type% R605 := by
  first
  | exact @A507
  | (intros; apply @A507 <;> (first | assumption | (solve_by_elim only [And.intro]) | positivity) <;> done)
  | (intro v0 v1 v2 v3 v4 v5
     try (casesm* _ ∧ _)
     have hh := @A507 v0 v1 v2 (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega) (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega) (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega)
     first
     | exact hh
     | exact Eq.symm hh
     | (linear_combination (1) * hh)
     | (linarith only [hh])
     | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done); done)
#print axioms match1888
#uses match1888 A507
set_option maxHeartbeats 55000 in
theorem match1129 : w9type% G16 := by
  intro v0 v1 v2 v3
  try (casesm* _ ∧ _)
  have hh := @R605 v0 v1 v2 (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega) (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega) (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega)
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match1129
#uses match1129 R605
set_option maxHeartbeats 55000 in
theorem match1126 : w9type% H121 := by
  intro v0 v1 v2 v3
  try (casesm* _ ∧ _)
  have hh := @R605 v0 v1 v2 (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega) (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega) (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega)
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match1126
#uses match1126 R605
set_option maxHeartbeats 55000 in
theorem match1123 : w9type% T366 := by
  intro v0 v1 v2 v3
  try (casesm* _ ∧ _)
  have hh := @R605 v0 v1 v2 (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega) (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega) (by first | assumption | (solve_by_elim (maxDepth := 8) only [And.intro]) | (positivity; done) | linarith | omega)
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match1123
#uses match1123 R605
set_option maxHeartbeats 55000 in
theorem match246 : w9type% R605 := by
  intro a b c A B C
  exact V122 a b c ⟨A,B,C⟩
#print axioms match246
#uses match246 V122
set_option maxHeartbeats 55000 in
theorem match108 : (w9type% R607) = (w9type% B1054) := by
  rfl
#print axioms match108
set_option maxHeartbeats 55000 in
theorem match2049 : w9type% A198 := by
  intro a b c _
  linear_combination R609 a b c
#print axioms match2049
#uses match2049 R609
set_option maxHeartbeats 55000 in
theorem match1917 : w9type% A935 := by
  first
  | exact @R615
  | (intros; apply @R615 <;> (first | assumption | (solve_by_elim only [And.intro]) | positivity) <;> done)
#print axioms match1917
#uses match1917 R615
set_option maxHeartbeats 55000 in
theorem match1149 : w9type% R615 := by
  intro v0 v1
  try (casesm* _ ∧ _)
  have hh := @B4 v0 v1
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match1149
#uses match1149 B4
set_option maxHeartbeats 55000 in
theorem match1173 : w9type% R617 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have hh := @A176 v0 v2 v1
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match1173
#uses match1173 A176
set_option maxHeartbeats 55000 in
theorem match2051 : w9type% B86 := by
  intro c b
  linear_combination R617 c c b
#print axioms match2051
#uses match2051 R617
```

### Proof comparisons · 19

```lean
section
open Real Nat BigOperators
axiom R621 {a b c : ℤ} : 5 * (a - b) * (b - c) * (c - a) ∣ (a - b)^5 + (b - c)^5 + (c - a)^5
end
section
open Real Nat BigOperators
axiom A318 (x y z : ℤ) (hxy : x ≠ y) (hyz : y ≠ z) (hxz : x ≠ z) : 5 * (x - y) * (y - z) * (z - x) ∣ (x - y) ^ 5 + (y - z) ^ 5 + (z - x) ^ 5
end
section
open Real Nat BigOperators
axiom R629 (a b c : ℝ) : Real.sqrt ((a^2 + b^2) * (a^2 + c^2)) ≥ a^2 + b * c
end
section
open Real Nat BigOperators
axiom B536 (a b c d : ℝ) : Real.sqrt ((a^2 + b^2) * (c^2 + d^2)) ≥ a * d + b * c
end
section
open Real Nat BigOperators
axiom R631 (a b : ℝ) :  |a - b| / (1 + |a - b|) ≤ |a| / (1 + |a|) + |b| / (1 + |b|)
end
section
open Real Nat BigOperators
axiom B133 (a b : ℝ) :  |a+b| / (1 + |a+b|) ≤ |a| / (1 + |a|) + |b| / (1 + |b|)
end
section
open Real Nat BigOperators
axiom R642 (a b c d x y : ℝ) : (a * x + b * y) ^ 2 + (c * x + d * y) ^ 2 ≤ (a ^ 2 + b ^ 2 + c ^ 2 + d ^ 2) * (x ^ 2 + y ^ 2)
end
section
open scoped BigOperators Topology Matrix
open Set Filter MeasureTheory
axiom D308 : ∀ (a b x y : ℝ), (a * x + b * y) ^ 2 ≤ (a ^ 2 + b ^ 2) * (x ^ 2 + y ^ 2)
end
section
open Real Nat BigOperators
axiom R647 (x1 x2 x3 : ℝ) : (x1 * x2 + x2 * x3 + x3 * x1) ^ 2 ≥ 3 * x1 * x2 * x3 * (x1 + x2 + x3)
end
section
open Real Nat BigOperators
axiom A127 : ∀ a b c : ℝ, (a * b + b * c + c * a) ^ 2 ≥ 3 * a * b * c * (a + b + c)
end
section
open Real Nat BigOperators
axiom B462 (a b c : ℝ) : a ^ 2 * b ^ 2 + a ^ 2 * c ^ 2 + b ^ 2 * c ^ 2 ≥ a ^ 2 * b * c + a * b ^ 2 * c + a * b * c ^ 2
end
section
open Real Nat BigOperators
axiom R648 (a b c : ℝ) : 3 * a * b * c * (a + b + c) ≤ (a * b + b * c + c * a) ^ 2
end
section
open Real Nat BigOperators
axiom R649 (a b c : ℝ) : 4 * (a ^ 2 + b ^ 2 + c ^ 2) ^ 2 ≥ 3 * (a ^ 4 + b ^ 4 + c ^ 4 + 3 * (a ^ 2 * b ^ 2 + b ^ 2 * c ^ 2 + c ^ 2 * a ^ 2))
end
section
open Real Nat BigOperators
axiom A137 : ∀ x y z : ℝ, 28 * (x ^ 4 + y ^ 4 + z ^ 4) ≥ (x + y + z) ^ 4 + (y + z - x) ^ 4 + (z + x - y) ^ 4 + (x + y - z) ^ 4
end
section
open Real Nat BigOperators
axiom B279 (a b c : ℝ) : a ^ 4 + b ^ 4 + c ^ 4 ≥ a ^ 2 * b ^ 2 + b ^ 2 * c ^ 2 + c ^ 2 * a ^ 2
end
section
open Real Nat BigOperators
axiom R664 : ∀ a b c : ℝ, 3 * (a ^ 2 + b ^ 2 + c ^ 2) ≥ a ^ 2 + b ^ 2 + c ^ 2 + 2 * (a * b + b * c + c * a)
end
section
open Real Nat BigOperators
axiom A145 (x y z : ℝ) : x ^ 2 + y ^ 2 + z ^ 2 ≥ (x + y + z) ^ 2 / 3
end
section
open Real Nat BigOperators
axiom B219 (a b c : ℝ) : 8 * (a + b + c) ^ 2 ≥ 6 * (a ^ 2 + b ^ 2 + c ^ 2) + 18 * (a * b + b * c + c * a)
end
section
open Real Nat BigOperators
axiom R677 (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) : a^4 + b^4 + c^4 >= a * b * c * (a + b + c)
end
section
open Real Nat BigOperators
axiom A493 (x y z : ℝ) : x ^ 4 + y ^ 4 + z ^ 4 ≥ x ^ 2 * y * z + y ^ 2 * z * x + z ^ 2 * x * y
end
section
open Real Nat BigOperators
axiom B137 (a b c : ℝ) (ha : a ≥ 0) (hb : b ≥ 0) (hc : c ≥ 0) : a^4 + b^4 + c^4 ≥ a * b * c * (a + b + c)
end
section
open Real Nat BigOperators
axiom R687 (a b c : ℝ) : 2 * a ^ 2 + 2 * b ^ 2 + 2 * c ^ 2 ≥ 2 * a * b + 2 * b * c + 2 * a * c
end
set_option maxHeartbeats 55000 in
theorem match113 : w9type% A318 := by
  intro v0 v1 v2 v3 v4 v5
  try (casesm* _ ∧ _)
  have hh := @R621 v0 v1 v2
  first
  | exact hh
  | exact Eq.symm hh
  | (convert hh using 1 <;> ring)
  | (linear_combination (1) * hh)
  | (linarith only [hh])
#print axioms match113
#uses match113 R621
set_option maxHeartbeats 55000 in
theorem match2050 : w9type% R629 := by
  intro a b c
  have H := B536 a b c a
  rw [add_comm (c^2) (a^2)] at H
  simpa [sq,mul_comm b c] using H
#print axioms match2050
#uses match2050 B536
set_option maxHeartbeats 55000 in
theorem match2048 : w9type% R631 := by
  intro a b
  simpa [sub_eq_add_neg] using B133 a (-b)
#print axioms match2048
#uses match2048 B133
set_option maxHeartbeats 55000 in
theorem match243 : w9type% R642 := by
  intro a b c d x y
  linear_combination D308 a b x y + D308 c d x y
#print axioms match243
#uses match243 D308
set_option maxHeartbeats 55000 in
theorem match114 : (w9type% R647) = (w9type% A127) := by
  rfl
#print axioms match114
set_option maxHeartbeats 55000 in
theorem match1191 : w9type% R647 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have hh := @B462 v0 v1 v2
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match1191
#uses match1191 B462
set_option maxHeartbeats 55000 in
theorem match1196 : (w9type% R648) = (w9type% A127) := by
  rfl
#print axioms match1196
set_option maxHeartbeats 55000 in
theorem match1212 : w9type% R648 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have hh := @B462 v0 v1 v2
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match1212
#uses match1212 B462
set_option maxHeartbeats 55000 in
theorem match2342 : (w9type% R648) = (w9type% R647) := by
  rfl
#print axioms match2342
set_option maxHeartbeats 55000 in
theorem match1216 : w9type% A137 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have hh := @R649 v0 v1 v2
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (24) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match1216
#uses match1216 R649
set_option maxHeartbeats 55000 in
theorem match1224 : w9type% R649 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have hh := @B279 v0 v1 v2
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match1224
#uses match1224 B279
set_option maxHeartbeats 55000 in
theorem match1230 : w9type% R664 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have hh := @A145 v0 v1 v2
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (3) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match1230
#uses match1230 A145
set_option maxHeartbeats 55000 in
theorem match1275 : w9type% R664 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have hh := @B219 v0 v1 v2
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match1275
#uses match1275 B219
set_option maxHeartbeats 55000 in
theorem match1293 : w9type% R677 := by
  intro v0 v1 v2 v3 v4 v5
  try (casesm* _ ∧ _)
  have hh := @A493 v0 v1 v2
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match1293
#uses match1293 A493
set_option maxHeartbeats 55000 in
theorem match124 : w9type% R677 := by
  intro v0 v1 v2 v3 v4 v5
  try (casesm* _ ∧ _)
  have hh := @B137 v0 v1 v2 (by first | assumption | (constructor <;> assumption) | positivity | linarith | omega) (by first | assumption | (constructor <;> assumption) | positivity | linarith | omega) (by first | assumption | (constructor <;> assumption) | positivity | linarith | omega)
  first
  | exact hh
  | exact Eq.symm hh
  | (convert hh using 1 <;> ring)
  | (linear_combination (1) * hh)
  | (linarith only [hh])
#print axioms match124
#uses match124 B137
set_option maxHeartbeats 55000 in
theorem match1296 : w9type% R687 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have hh := @A145 v0 v1 v2
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (3) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match1296
#uses match1296 A145
```

### Proof comparisons · 20

```lean
section
open Real Nat BigOperators
axiom R687 (a b c : ℝ) : 2 * a ^ 2 + 2 * b ^ 2 + 2 * c ^ 2 ≥ 2 * a * b + 2 * b * c + 2 * a * c
end
section
open Real Nat BigOperators
axiom B219 (a b c : ℝ) : 8 * (a + b + c) ^ 2 ≥ 6 * (a ^ 2 + b ^ 2 + c ^ 2) + 18 * (a * b + b * c + c * a)
end
section
open Real Nat BigOperators
axiom R710 (z : ℂ) (hz : z ^ 2 = 21 - 20 * .I) :
    z = 5 - 2 * .I ∨ z = -5 + 2 * .I
end
section
open Real Nat BigOperators
axiom R709 (z : ℂ) (hz : z ^ 2 = 21 - 20 * .I) :
    z = -5 + 2 * .I ∨ z = 5 - 2 * .I
end
section
open Real Nat BigOperators
axiom R727 (x : ℤ) :
    x * (x ^ 2 - 1) * (x ^ 2 - 4) / (x + abs x) = 0 ↔ x = 1 ∨ x = 2
end
section
open Real Nat BigOperators
axiom R726 (x : ℤ) :
    (x * (x ^ 2 - 1) * (x ^ 2 - 4)) / (x + abs x) = 0 ↔ x = 1 ∨ x = 2
end
section
open Finset
axiom R767 (n : ℕ) : 6 ∣ n * (n + 1) * (n + 2)
end
section
open Real Nat BigOperators
axiom R766 : ∀ n : ℕ, 6 ∣ n * (n + 1) * (n + 2)
end
section
open Real Nat BigOperators
axiom R773 : 13 % 5 = 3
end
section
open Real Nat BigOperators
axiom B135 :
  (29 * 31 + 37 - 41) % 4 = 3
end
section



open BigOperators Real Nat Topology Rat

axiom G230 :
  (29^13 - 5^13) % 7 = 3
end
section











open BigOperators
open Real
open Nat
open Topology

axiom H61 :
  (29^13 - 5^13) % 7 = 3
end
section




open BigOperators Real Nat Topology Rat

axiom T306 : (29 ^ 13 - 5 ^ 13) % 7 = 3
end
section
open Real Nat BigOperators
axiom R780 : ∀ x : ℝ, 5 * (-3 * x - 2) - (x - 3) = -4 * (4 * x + 5) + 13
end
section
open Real Nat BigOperators
axiom R778 (x : ℝ) : 5 * (-3 * x - 2) - (x - 3) = -4 * (4 * x + 5) + 13
end
section
open Real Nat BigOperators
axiom R784 : 5 / 12 - 4 / 12 = 1 / 12
end
section
open Real Nat BigOperators
axiom A126 : 2 % 2 = 0
end
section
open Real Nat BigOperators
axiom B669 : (1 / 9 + 1 / 99 + 1 / 9999) = 1213 / 9999
end
section



open BigOperators Real Nat Topology Rat

axiom G207 :
  54 % 6 = 0
end
section



open BigOperators Real Nat Topology Rat

axiom G426 : 2004 % 12 = 0
end
section











open BigOperators
open Real
open Nat
open Topology

axiom H42 :
  (2000 + 2001 + 2002 + 2003 + 2004 + 2005 + 2006) % 7 = 0
end
section











open BigOperators
open Real
open Nat
open Topology

axiom H275 :
  2004 % 12 = 0
end
section




open BigOperators Real Nat Topology Rat

axiom M31 : 2004 % 12 = 0
end
set_option maxHeartbeats 55000 in
theorem match1341 : w9type% R687 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have hh := @B219 v0 v1 v2
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match1341
#uses match1341 B219
set_option maxHeartbeats 55000 in
theorem match2059 : w9type% R710 := by
  intro z h
  exact (R709 z h).symm
#print axioms match2059
#uses match2059 R709
set_option maxHeartbeats 55000 in
theorem match2034 : (w9type% R727) = (w9type% R726) := by
  rfl
#print axioms match2034
set_option maxHeartbeats 55000 in
theorem match2035 : (w9type% R767) = (w9type% R766) := by
  rfl
#print axioms match2035
set_option maxHeartbeats 55000 in
theorem match2343 : (w9type% R773) = (w9type% B135) := by
  rfl
#print axioms match2343
set_option maxHeartbeats 55000 in
theorem match2347 : (w9type% R773) = (w9type% G230) := by
  rfl
#print axioms match2347
set_option maxHeartbeats 55000 in
theorem match2346 : (w9type% R773) = (w9type% H61) := by
  rfl
#print axioms match2346
set_option maxHeartbeats 55000 in
theorem match2345 : (w9type% R773) = (w9type% T306) := by
  rfl
#print axioms match2345
set_option maxHeartbeats 55000 in
theorem match2036 : (w9type% R780) = (w9type% R778) := by
  rfl
#print axioms match2036
set_option maxHeartbeats 55000 in
theorem match2223 : (w9type% R784) = (w9type% A126) := by
  rfl
#print axioms match2223
set_option maxHeartbeats 55000 in
theorem match2230 : (w9type% R784) = (w9type% B669) := by
  rfl
#print axioms match2230
set_option maxHeartbeats 55000 in
theorem match2250 : (w9type% R784) = (w9type% G207) := by
  rfl
#print axioms match2250
set_option maxHeartbeats 55000 in
theorem match2252 : (w9type% R784) = (w9type% G426) := by
  rfl
#print axioms match2252
set_option maxHeartbeats 55000 in
theorem match2246 : (w9type% R784) = (w9type% H42) := by
  rfl
#print axioms match2246
set_option maxHeartbeats 55000 in
theorem match2248 : (w9type% R784) = (w9type% H275) := by
  rfl
#print axioms match2248
set_option maxHeartbeats 55000 in
theorem match2236 : (w9type% R784) = (w9type% M31) := by
  rfl
#print axioms match2236
```

### Proof comparisons · 21

```lean
section
open Real Nat BigOperators
axiom R784 : 5 / 12 - 4 / 12 = 1 / 12
end
section
open Real Nat BigOperators
axiom R67 :
  ((27 / 64) / (27 / 64 + 1 / 216) * (3 / 4) + (1 / 216) / (27 / 64 + 1 / 216) * (1 / 6)) = (6577 / 8844)
end
section




open BigOperators Real Nat Topology Rat

axiom T31 : 2004 % 12 = 0
end
section




open BigOperators Real Nat Topology Rat

axiom T286 : (2000 + 2001 + 2002 + 2003 + 2004 + 2005 + 2006) % 7 = 0
end
section




open BigOperators Real Nat Topology Rat

axiom V42 : (2000 + 2001 + 2002 + 2003 + 2004 + 2005 + 2006) % 7 = 0
end
section




open BigOperators Real Nat Topology Rat

axiom V275 : 2004 % 12 = 0
end
section
open Real Nat BigOperators
axiom R802 (x y z : ℝ) : x^2 + y^2 + z^2 ≥ x * y + y * z + z * x
end
section
open Real Nat BigOperators
axiom A165 (a b c : ℝ) : a ^ 2 + b ^ 2 + c ^ 2 ≥ a * b + b * c + a * c
end
section
open Real Nat BigOperators
axiom B424 : ∀ (x y z: ℝ), x ^ 2 + y ^ 2 + z ^ 2 ≥ x * y + y * z + z * x
end
section
open Real Nat BigOperators
axiom R121 (a b c: ℝ): a * b + b * c + c * a <= a ^ 2 + b ^ 2 + c ^ 2
end
section
open Real Nat BigOperators
axiom R816 (x y : ℝ) :
    ⌊x + y⌋ ≥ ⌊x⌋ + ⌊y⌋
end
section
open scoped BigOperators Topology Matrix
open Set Filter MeasureTheory
axiom D250 : ∀ (u v : ℝ), ⌊u + v⌋ = ⌊u⌋ + ⌊v⌋ ∨ ⌊u + v⌋ = ⌊u⌋ + ⌊v⌋ + 1
end
section
open Real Nat BigOperators
axiom R846 (x : ℝ) : abs (x - 3) + abs (x - 3) = abs (2 * (x - 3))
end
section
open Real Nat BigOperators
axiom R845 (x : ℝ) : |x - 3| + |x - 3| = |2 * (x - 3)|
end
section
open Real
axiom R848 (a b : ℝ) (ha : 0 < a) (hb : 0 < b) :
    (a + b) / 2 ≥ sqrt (a * b)
end
section
open Real Nat BigOperators
axiom A580 (a b : ℝ) (ha : 0 < a) (hb : 0 < b) : (a + b) / 2 ≥ Real.sqrt (a * b)
end
section
open Real Nat BigOperators
axiom R872 : Real.sqrt ((8^10 + 4^10) / (8^4 + 4^11)) = 16
end
section
open Real Nat BigOperators
axiom R871 : Real.sqrt ((8 ^ 10 + 4 ^ 10) / (8 ^ 4 + 4 ^ 11)) = 16
end
section
open Nat
axiom R896 (n k : ℕ) : Nat.choose n k = Nat.choose n (n - k)
end
section
open Real Nat BigOperators
axiom A574 (n k : ℕ) (h₁ : k ≤ n) : choose n k = choose n (n - k)
end
section
open Real Nat BigOperators
axiom R923 (j a f : ℕ) (h₀ : j + a = 24 + f) (h₁ : j + f = 10 + a)
    (h₂ : f + a = 20 + j) : j + f + a = 54
end
section
open Real Nat BigOperators
axiom R922 (J A F : ℕ) (h₀ : J + A = 24 + F) (h₁ : J + F = 10 + A) (h₂ : F + A = 20 + J) :
    J + F + A = 54
end
section
open Real Nat BigOperators
axiom R927 (n : ℕ) (h₀ : n = 120) :
    (n * (8^2)) / (2^2) = 1920
end
section
open Real Nat BigOperators
axiom R926 (n : ℕ) (h : n = 120) :
    (n * (8 ^ 2)) / (2 ^ 2) = 1920
end
section
open Real Set
open scoped Real
axiom R928(A B : ℝ) :
  tan (A + B) = (tan A + tan B) / (1 - tan A * tan B)
end
section
open Real Set
open scoped Real
axiom B982 (A B C : ℝ) :
  tan (A + B + C) = (tan A + tan B + tan C - tan A * tan B * tan C) / (1 - tan A * tan B - tan A * tan C - tan B * tan C)
end
set_option maxHeartbeats 55000 in
theorem match2219 : (w9type% R784) = (w9type% R67) := by
  rfl
#print axioms match2219
set_option maxHeartbeats 55000 in
theorem match2242 : (w9type% R784) = (w9type% T31) := by
  rfl
#print axioms match2242
set_option maxHeartbeats 55000 in
theorem match2244 : (w9type% R784) = (w9type% T286) := by
  rfl
#print axioms match2244
set_option maxHeartbeats 55000 in
theorem match2238 : (w9type% R784) = (w9type% V42) := by
  rfl
#print axioms match2238
set_option maxHeartbeats 55000 in
theorem match2240 : (w9type% R784) = (w9type% V275) := by
  rfl
#print axioms match2240
set_option maxHeartbeats 55000 in
theorem match1362 : w9type% R802 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have hh := @A165 v0 v1 v2
  first
  | exact hh
  | exact Eq.symm hh
  | (linear_combination (1) * hh)
  | (linarith only [hh])
  | (convert hh using 1 <;> (first | ring | ac_rfl) <;> done)
#print axioms match1362
#uses match1362 A165
set_option maxHeartbeats 55000 in
theorem match135 : (w9type% R802) = (w9type% B424) := by
  rfl
#print axioms match135
set_option maxHeartbeats 55000 in
theorem match2330 : (w9type% R802) = (w9type% R121) := by
  rfl
#print axioms match2330
set_option maxHeartbeats 55000 in
theorem match244 : w9type% R816 := by
  intro x y
  rcases D250 x y with h|h <;> omega
#print axioms match244
#uses match244 D250
set_option maxHeartbeats 55000 in
theorem match2037 : (w9type% R846) = (w9type% R845) := by
  rfl
#print axioms match2037
set_option maxHeartbeats 55000 in
theorem match141 : (w9type% R848) = (w9type% A580) := by
  rfl
#print axioms match141
set_option maxHeartbeats 55000 in
theorem match2038 : (w9type% R872) = (w9type% R871) := by
  rfl
#print axioms match2038
set_option maxHeartbeats 55000 in
theorem match146 : w9type% A574 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have hh := @R896 v0 v1
  first
  | exact hh
  | exact Eq.symm hh
  | (convert hh using 1 <;> ring)
  | (linear_combination (1) * hh)
  | (linarith only [hh])
#print axioms match146
#uses match146 R896
set_option maxHeartbeats 55000 in
theorem match2039 : (w9type% R923) = (w9type% R922) := by
  rfl
#print axioms match2039
set_option maxHeartbeats 55000 in
theorem match2040 : (w9type% R927) = (w9type% R926) := by
  rfl
#print axioms match2040
set_option maxHeartbeats 55000 in
theorem match248 : w9type% R928 := by
  intro x y
  simpa using B982 x y 0
#print axioms match248
#uses match248 B982
```

### Proof comparisons · 22

```lean
section
open Real Nat BigOperators
axiom R941 (n : ℤ) : n ^ 5 ≡ n [ZMOD 10]
end
section
open Real Nat BigOperators
axiom R940 : ∀ n : ℤ, (n ^ 5) % 10 = n % 10
end
section
open Real Nat BigOperators
axiom R944 : {(x, y) : ℤ × ℤ | x * y = x + y + 3} =
    {(5, 2), (2, 5), (3, 3), (0, -3), (-3, 0), (-1, -1)}
end
section
open Real Nat BigOperators
axiom R943 : {p : ℤ × ℤ | p.1 * p.2 = p.1 + p.2 + 3} = {(-3, 0), (-1, -1), (0, -3), (2, 5), (3, 3), (5, 2)}
end
section
open Real Nat BigOperators
axiom R945 : {(m, n) : ℤ × ℤ | m * n = m + n + 3} =
    {(2, 5), (0, -3), (5, 2), (-3, 0), (3, 3), (-1, -1)}
end
section
open Real Nat BigOperators
axiom R946 :
  {(x, y) : ℤ × ℤ | x * y = x + y + 3} = {(2, 5), (5, 2), (0, -3), (-3, 0), (3, 3), (-1, -1)}
end
section
open Real Nat BigOperators
axiom R947 : {(x,y) : ℤ × ℤ | x*y = x + y + 3} = {(-3, 0), (0, -3), (-1, -1), (2, 5), (5, 2), (3, 3)}
end
section
open Real Nat BigOperators
axiom R952 (radius : ℝ) (h : radius = 4000) (speed : ℝ) (hs : speed = 500) :
    (2 * π * radius) / speed = 50
end
section
open Real Nat BigOperators
axiom R951 (r : ℝ) (hr : r = 4000) (v : ℝ) (hv : v = 500) :
    (2 * π * r) / v = 50
end
section
open Real Nat BigOperators
axiom R976 (x : ℝ) (hx : x = 12345) :
    (x * (1 + 25 / 100)^6 * (1 - 20 / 100)^6) = 12345
end
section
open Real
axiom R975 (x : ℝ) (hx : x = 12345) :
    (x * (1 + 25 / 100) ^ 6 * (1 - 20 / 100) ^ 6) = 12345
end
section
open Real Nat BigOperators
axiom R991 : (11^10 - 1) % 100 = 0
end
section
open Real Nat BigOperators
axiom A126 : 2 % 2 = 0
end
section
open Real Nat BigOperators
axiom B669 : (1 / 9 + 1 / 99 + 1 / 9999) = 1213 / 9999
end
section



open BigOperators Real Nat Topology Rat

axiom G207 :
  54 % 6 = 0
end
section



open BigOperators Real Nat Topology Rat

axiom G426 : 2004 % 12 = 0
end
section











open BigOperators
open Real
open Nat
open Topology

axiom H42 :
  (2000 + 2001 + 2002 + 2003 + 2004 + 2005 + 2006) % 7 = 0
end
section











open BigOperators
open Real
open Nat
open Topology

axiom H275 :
  2004 % 12 = 0
end
section




open BigOperators Real Nat Topology Rat

axiom M31 : 2004 % 12 = 0
end
section
open Real Nat BigOperators
axiom R67 :
  ((27 / 64) / (27 / 64 + 1 / 216) * (3 / 4) + (1 / 216) / (27 / 64 + 1 / 216) * (1 / 6)) = (6577 / 8844)
end
section




open BigOperators Real Nat Topology Rat

axiom T31 : 2004 % 12 = 0
end
set_option maxHeartbeats 55000 in
theorem match2348 : (w9type% R941) = (w9type% R940) := by
  rfl
#print axioms match2348
set_option maxHeartbeats 55000 in
theorem match2055 : w9type% R944 := by
  convert R943 using 1
  ext p
  simp only [Set.mem_insert_iff,Set.mem_singleton_iff]
  tauto
#print axioms match2055
#uses match2055 R943
set_option maxHeartbeats 55000 in
theorem match2056 : w9type% R945 := by
  convert R943 using 1
  ext p
  simp only [Set.mem_insert_iff,Set.mem_singleton_iff]
  tauto
#print axioms match2056
#uses match2056 R943
set_option maxHeartbeats 55000 in
theorem match2057 : w9type% R946 := by
  convert R943 using 1
  ext p
  simp only [Set.mem_insert_iff,Set.mem_singleton_iff]
  tauto
#print axioms match2057
#uses match2057 R943
set_option maxHeartbeats 55000 in
theorem match2058 : w9type% R947 := by
  convert R943 using 1
  ext p
  simp only [Set.mem_insert_iff,Set.mem_singleton_iff]
  tauto
#print axioms match2058
#uses match2058 R943
set_option maxHeartbeats 55000 in
theorem match2041 : (w9type% R952) = (w9type% R951) := by
  rfl
#print axioms match2041
set_option maxHeartbeats 55000 in
theorem match2042 : (w9type% R976) = (w9type% R975) := by
  rfl
#print axioms match2042
set_option maxHeartbeats 55000 in
theorem match2259 : (w9type% R991) = (w9type% A126) := by
  rfl
#print axioms match2259
set_option maxHeartbeats 55000 in
theorem match2266 : (w9type% R991) = (w9type% B669) := by
  rfl
#print axioms match2266
set_option maxHeartbeats 55000 in
theorem match2286 : (w9type% R991) = (w9type% G207) := by
  rfl
#print axioms match2286
set_option maxHeartbeats 55000 in
theorem match2288 : (w9type% R991) = (w9type% G426) := by
  rfl
#print axioms match2288
set_option maxHeartbeats 55000 in
theorem match2282 : (w9type% R991) = (w9type% H42) := by
  rfl
#print axioms match2282
set_option maxHeartbeats 55000 in
theorem match2284 : (w9type% R991) = (w9type% H275) := by
  rfl
#print axioms match2284
set_option maxHeartbeats 55000 in
theorem match2272 : (w9type% R991) = (w9type% M31) := by
  rfl
#print axioms match2272
set_option maxHeartbeats 55000 in
theorem match2254 : (w9type% R991) = (w9type% R67) := by
  rfl
#print axioms match2254
set_option maxHeartbeats 55000 in
theorem match2278 : (w9type% R991) = (w9type% T31) := by
  rfl
#print axioms match2278
```

### Proof comparisons · 23

```lean
section
open Real Nat BigOperators
axiom R991 : (11^10 - 1) % 100 = 0
end
section




open BigOperators Real Nat Topology Rat

axiom T286 : (2000 + 2001 + 2002 + 2003 + 2004 + 2005 + 2006) % 7 = 0
end
section




open BigOperators Real Nat Topology Rat

axiom V42 : (2000 + 2001 + 2002 + 2003 + 2004 + 2005 + 2006) % 7 = 0
end
section




open BigOperators Real Nat Topology Rat

axiom V275 : 2004 % 12 = 0
end
section
open Real Nat BigOperators
axiom R1055 : (1/2 + 1/4 + 1/6) = 11/12
end
section
open Real Nat BigOperators
axiom A126 : 2 % 2 = 0
end
section
open Real Nat BigOperators
axiom B669 : (1 / 9 + 1 / 99 + 1 / 9999) = 1213 / 9999
end
section



open BigOperators Real Nat Topology Rat

axiom G207 :
  54 % 6 = 0
end
section



open BigOperators Real Nat Topology Rat

axiom G426 : 2004 % 12 = 0
end
section











open BigOperators
open Real
open Nat
open Topology

axiom H42 :
  (2000 + 2001 + 2002 + 2003 + 2004 + 2005 + 2006) % 7 = 0
end
section











open BigOperators
open Real
open Nat
open Topology

axiom H275 :
  2004 % 12 = 0
end
section




open BigOperators Real Nat Topology Rat

axiom M31 : 2004 % 12 = 0
end
section
open Real Nat BigOperators
axiom R67 :
  ((27 / 64) / (27 / 64 + 1 / 216) * (3 / 4) + (1 / 216) / (27 / 64 + 1 / 216) * (1 / 6)) = (6577 / 8844)
end
section




open BigOperators Real Nat Topology Rat

axiom T31 : 2004 % 12 = 0
end
section
open Real Nat BigOperators
axiom R1087 (x : ℝ) (h : Real.sin x + Real.cos x = 1.2) : Real.sin (2 * x) = 0.44
end
section
open Real Set
open scoped Real
axiom R1086 (x : ℝ) (h : sin x + cos x = 1.2) :
    sin (2 * x) = 0.44
end
set_option maxHeartbeats 55000 in
theorem match2280 : (w9type% R991) = (w9type% T286) := by
  rfl
#print axioms match2280
set_option maxHeartbeats 55000 in
theorem match2274 : (w9type% R991) = (w9type% V42) := by
  rfl
#print axioms match2274
set_option maxHeartbeats 55000 in
theorem match2276 : (w9type% R991) = (w9type% V275) := by
  rfl
#print axioms match2276
set_option maxHeartbeats 55000 in
theorem match2296 : (w9type% R1055) = (w9type% A126) := by
  rfl
#print axioms match2296
set_option maxHeartbeats 55000 in
theorem match2303 : (w9type% R1055) = (w9type% B669) := by
  rfl
#print axioms match2303
set_option maxHeartbeats 55000 in
theorem match2323 : (w9type% R1055) = (w9type% G207) := by
  rfl
#print axioms match2323
set_option maxHeartbeats 55000 in
theorem match2325 : (w9type% R1055) = (w9type% G426) := by
  rfl
#print axioms match2325
set_option maxHeartbeats 55000 in
theorem match2319 : (w9type% R1055) = (w9type% H42) := by
  rfl
#print axioms match2319
set_option maxHeartbeats 55000 in
theorem match2321 : (w9type% R1055) = (w9type% H275) := by
  rfl
#print axioms match2321
set_option maxHeartbeats 55000 in
theorem match2309 : (w9type% R1055) = (w9type% M31) := by
  rfl
#print axioms match2309
set_option maxHeartbeats 55000 in
theorem match2290 : (w9type% R1055) = (w9type% R67) := by
  rfl
#print axioms match2290
set_option maxHeartbeats 55000 in
theorem match2315 : (w9type% R1055) = (w9type% T31) := by
  rfl
#print axioms match2315
set_option maxHeartbeats 55000 in
theorem match2317 : (w9type% R1055) = (w9type% T286) := by
  rfl
#print axioms match2317
set_option maxHeartbeats 55000 in
theorem match2311 : (w9type% R1055) = (w9type% V42) := by
  rfl
#print axioms match2311
set_option maxHeartbeats 55000 in
theorem match2313 : (w9type% R1055) = (w9type% V275) := by
  rfl
#print axioms match2313
set_option maxHeartbeats 55000 in
theorem match2043 : (w9type% R1087) = (w9type% R1086) := by
  rfl
#print axioms match2043
```

### Proof comparisons · 24

```lean
section
open Real Nat BigOperators
axiom R1104 (M : ℝ) (hM : M > 0) :
    Real.logb 10 (M ^ ((2 : ℝ) / 3)) = (2 / 3) * Real.logb 10 M
end
section
open Real Nat BigOperators
axiom R1103 (M : ℝ) (hM : M > 0) :
    Real.logb 10 (M ^ ((2 : ℝ) / 3)) = 2 / 3 * Real.logb 10 M
end
section
open Real
axiom R1110 : logb 3 5 + logb 3 7 = logb 3 (35)
end
section
open Real Nat BigOperators
axiom R1109 : Real.logb 3 5 + Real.logb 3 7 = Real.logb 3 (35)
end
section
open Real Nat BigOperators
axiom R1114 : (3^35) % 10 = 7
end
section



open BigOperators Real Nat Topology Rat

axiom G228 :
  194 % 11 = 7
end
section



open BigOperators Real Nat Topology Rat

axiom G434 : 139 % 11 = 7
end
section











open BigOperators
open Real
open Nat
open Topology

axiom H202 :
  194 % 11 = 7
end
section











open BigOperators
open Real
open Nat
open Topology

axiom H295 :
  139 % 11 = 7
end
section




open BigOperators Real Nat Topology Rat

axiom T51 : 139 % 11 = 7
end
section




open BigOperators Real Nat Topology Rat

axiom T447 : 194 % 11 = 7
end
section




open BigOperators Real Nat Topology Rat

axiom V203 : 194 % 11 = 7
end
section
open Real Nat BigOperators
axiom R1157 (n : ℤ) (h₀ : Odd n) : n^2 ≡ 1 [ZMOD 8]
end
section




open BigOperators Real Nat Topology Rat

axiom V212 
  (a : ℤ) (b : ℕ) (h₀ : Odd a) (h₁ : 4 ∣ b) : 
  (a ^ 2 + b ^ 2) ≡ 1 [ZMOD 8]
end
set_option maxHeartbeats 55000 in
theorem match2044 : (w9type% R1104) = (w9type% R1103) := by
  rfl
#print axioms match2044
set_option maxHeartbeats 55000 in
theorem match2045 : (w9type% R1110) = (w9type% R1109) := by
  rfl
#print axioms match2045
set_option maxHeartbeats 55000 in
theorem match2354 : (w9type% R1114) = (w9type% G228) := by
  rfl
#print axioms match2354
set_option maxHeartbeats 55000 in
theorem match2355 : (w9type% R1114) = (w9type% G434) := by
  rfl
#print axioms match2355
set_option maxHeartbeats 55000 in
theorem match2352 : (w9type% R1114) = (w9type% H202) := by
  rfl
#print axioms match2352
set_option maxHeartbeats 55000 in
theorem match2353 : (w9type% R1114) = (w9type% H295) := by
  rfl
#print axioms match2353
set_option maxHeartbeats 55000 in
theorem match2350 : (w9type% R1114) = (w9type% T51) := by
  rfl
#print axioms match2350
set_option maxHeartbeats 55000 in
theorem match2351 : (w9type% R1114) = (w9type% T447) := by
  rfl
#print axioms match2351
set_option maxHeartbeats 55000 in
theorem match2349 : (w9type% R1114) = (w9type% V203) := by
  rfl
#print axioms match2349
set_option maxHeartbeats 55000 in
theorem match247 : w9type% R1157 := by
  intro n hn
  simpa using V212 n 0 hn (by decide)
#print axioms match247
#uses match247 V212
```

### Conflicting Round 1 answer · 25

```lean
section
open Real Nat BigOperators
axiom R703 :
    Set.ncard {n : ℕ | n ∈ Finset.Icc 1000 9999 ∧ (Nat.digits 10 n).length = 4 ∧
      (Nat.digits 10 n).toFinset.card = 3} = 3888
end
section
open Real Nat BigOperators
axiom A1409 :
    Set.ncard {n : ℕ | n ∈ Finset.Icc 1000 9999 ∧ (Nat.digits 10 n).length = 4 ∧ (Nat.digits 10 n).toFinset.card = 3} = 3024
end
theorem same703 : (w9lhs% R703) = (w9lhs% A1409) := rfl
#print axioms same703
theorem incompatible703 : ¬ ((w9type% R703) ∧ (w9type% A1409)) := by
  intro ⟨h,j⟩
  rw [h] at j
  norm_num at j
#print axioms incompatible703
```
