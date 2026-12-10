# Wave 9G independent admission audit of the Round-2 EI2 theorem cache

**Verdict — HOLD.** The frozen 1,500-row cache contains **15 rows with Lean-certified contradictory premises** and **89 other rows with a checked full-type equality or direct proof transfer** to a named reference. These 104 rows meet the two requested exclusion tests. I recommend four further drops on evidence exposed by the same audit. Three reuse the exact integer solution problem from Round 1 with conflicting answers, and one has a checked counterexample. The single exclusion argument below contains **108 distinct zero-based indices** into the frozen JSON `targets` array. Applying it would leave 1,392 rows. Their admission remains open.

## Training exclusion argument

```text
--exclude-indices 4,6,11,15,19,26,29,32,42,43,55,62,73,92,96,101,105,121,133,137,148,158,159,174,200,203,211,215,219,220,229,233,244,267,269,279,283,289,295,309,315,316,318,320,324,331,333,344,348,355,357,366,377,379,382,401,404,424,427,447,457,460,462,465,471,477,478,480,483,486,492,499,503,516,525,526,527,532,536,548,562,563,567,585,590,592,595,619,694,750,775,899,915,956,960,963,965,1032,1053,1064,1079,1228,1234,1238,1360,1364,1389,1432
```

## Input identity and scope

The cache SHA-256 before evaluation and again after all checks was **`2748ce264c92ccbff151cddfae2a5227ba1eae592968cf3ae009ed2f31bad95f`**. I counted 600 `LeanWorkbook.Proved.R2` rows, 500 FineLeanCorpus rows (223 at d1 and 277 at d2), and 400 `GoedelPsetV1.R2` rows from the array. All 1,500 original headers elaborated under the pinned compiler. The audit used CPU, stdin and memory. It opened the named public benchmark exports, the named dev manifests, public benchmark releases, the two training caches, and the Wave 9F methodology. It accessed zero protected confirmation splits, performed no training, and wrote only this report. [Frozen cache](/mnt/rsi-lab/work/f01_heavy_train/ei1_data_v2/ei2_round2_1500_apache_clean.json) · [Wave 9F report](/mnt/rsi-lab/work/f02_rec_artifacts/benchmark_research_2026/audit_wave9f_ei1_mega_cache_astra_xhigh.md)

## Contradictory premises

For each row I retained the leading binders of its elaborated type, including top-level implications in the declared result, and replaced only the terminal result with `False`. The kernel checked all 15 proofs. Their axiom closures contain only subsets of `propext, Classical.choice, Quot.sound`. No certificate depends on the cached theorem, a reference statement, or a proof placeholder.

| Round-2 row | Declared name | Contradiction |
|---:|---|---|
| 6 | `lean_workbook_plus_14479` | The three strict triangle inequalities make all pairwise products of the three triangle gaps positive. Their sum contradicts the stated quadratic equality. |
| 26 | `lean_workbook_plus_14672` | The product of three nonnegative reals is 1, so at least one is ≥ 1 and all three are positive. Their cubes together with a fourth nonnegative cube cannot sum to 1. |
| 42 | `lean_workbook_plus_14753` | A nonnegative triple of product 1 has a coordinate ≥ 1 and two other positive coordinates. Its squares cannot sum to 1. |
| 96 | `lean_workbook_plus_15240` | A positive triple of product 1 has at least one cube ≥ 1. The sum of its cubes is given as 1/9. |
| 121 | `lean_workbook_plus_15499` | Squaring the unit-sum equation and comparing the second equation gives ab + bc + ca = abc. But c < 1 and all three variables are positive. |
| 215 | `lean_workbook_plus_16315` | The two leading implications together give both n % 2 = 1 and n % 2 = 0. Lean parses the second equality inside the conjunction in the second antecedent. |
| 229 | `lean_workbook_plus_16402` | The first antecedent says a ≥ 1/2ⁿ. The next antecedent is a conjunction containing a < 1/2ⁿ. |
| 269 | `lean_workbook_plus_16739` | Three positive reals of sum 1 are all below 1. Their product is required to be 1. |
| 379 | `lean_workbook_plus_17682` | The positive variables sum to 1. The first fraction in the antecedent is negative and the subtracted fraction is positive, yet their difference is set to 1/16. |
| 492 | `lean_workbook_plus_18696` | The three positive reals have product 1 and sum of squares 1, as in row 42. |
| 595 | `lean_workbook_plus_19547` | The three positive reals have product 1 and sum of squares 1, as in row 42. |
| 1234 | `lean_workbook_plus_32012` | Four positive reals sum to 1. Every factor lies below 1, contrary to the product equation. |
| 1238 | `lean_workbook_16499` | Four reals of sum 40 satisfy Σ(x − 10)² = Σx² − 400. The asserted square sum is 100. |
| 1360 | `mod_equation_solution` | The first modular premise demands (5x + 3) % 15 = 7 % 15. Reduction modulo 5 already contradicts it. |
| 1432 | `lean_workbook_53623` | The binder gives −1 < x < 1, while the result-side implication assumes x ≥ 1 or x ≤ −1. |

**Search coverage.** A bounded Lean tactic pass attempted all 1,500 contexts and returned fresh proofs at rows 6, 215, 229 and 1360. Two tactic timeouts occurred at rows 743 and 1308. Z3 4.15.4 independently checked arithmetic abstractions with at least one recognized premise for 642 rows, obtaining 14 UNSAT and 628 SAT results. All 14 UNSAT nominations replayed in Lean. Row 229 came from the Lean pass. Translation used elaborated binder domains, conjunctions, comparisons, casts and supported polynomial, division, modulus and real-square-root operations. A separate abstraction pass covered 105 contexts with selected functions or function applications, including trigonometric bounds. It produced no further UNSAT nomination. SAT on a partial abstraction and a failed tactic leave consistency unresolved.

A supplementary simplifier and `grind` pass examined 881 contexts. A diagnostic-bearing attempt at row 1228 printed an empty axiom report. Fresh replay instead supplied an explicit model of all its premises and refuted its conclusion. This is the fourth additional drop below. Counting the diagnostic output as a proof of contradiction would have misclassified the row.

## Reference coverage

I removed comments, isolated declarations, and used the local JSONL `prefix` fields. I compared complete elaborated expression trees, preserving binder domains, visibility, argument order, constants, literals and normalized universe-parameter references. Candidate generation also used conclusion structure, commutation, names, surface tokens, rare constants, statement similarity and proportional polynomial differences under variable permutations. Each positive row in the main overlap table has a Lean equality by `rfl` or a proof of one complete statement that uses the other. The transfer directions can differ by row. Similarity scores and shared conclusions alone contribute no positives.

| Reference | Records | Types compared | Round-2 rows with `rfl` | Round-2 rows with any checked match |
|---|---:|---:|---:|---:|
| Official PutnamBench, verbatim answers | 672 | 672 | 0 | 1 |
| Historical miniF2F valid | 244 | 244 | 0 | 4 |
| Historical miniF2F test | 244 | 244 | 3 | 8 |
| miniF2F-v2s valid | 244 | 244 | 3 | 8 |
| miniF2F-v2s test | 244 | 244 | 0 | 4 |
| Local miniF2F test prefixes | 244 | 244 | 0 | 4 |
| Local ProofNet verified prefixes | 364 | 364 | 0 | 3 |
| all327 clean dev | 327 | 327 | 0 | 5 |
| P2 exclusive dev | 427 | 427 | 0 | 7 |
| Frozen Round 1 | 2094 | 2094 | 12 | 76 |
| Additional Tonic miniF2F mirror, valid and test | 488 | 488 | 3 | 12 |

The table counts distinct Round-2 rows within each roster. The historical and v2s releases assign some problems to different splits. All 327 clean dev IDs and their printed types are identical to the corresponding entries in P2. The 89-row union includes 14 rows with a full proposition equality by `rfl` and 75 further rows with direct proof transfers. Thirteen of the 14 appeared in the strict tree comparison. Row 101 additionally closed by `rfl` against Round-1 row 46. Some algebraic transfers use a positive rescaling of the same polynomial inequality or substitution into a general theorem. They establish the requested mathematical relationship. Copying or common provenance would require separate evidence.

**Putnam answers.** Row 694 reverses the equality in Putnam 1968 A1. Applying equality symmetry transfers the reference verbatim. Row 1064 states the integral in Putnam 1980 A3 for every real exponent. Setting it to √2 transfers the Round-2 proof to Round-1 row 1255 and, by changing the interval-integral notation, to the official problem with its documented answer π/4. The official source declares that answer as a placeholder constant. The Putnam table counts only 694 against the verbatim proposition. [1968 A1](/mnt/rsi-lab/work/repos/PutnamBench/lean4/src/putnam_1968_a1.lean) · [1980 A3 with documented answer](/mnt/rsi-lab/work/repos/PutnamBench/lean4/src/putnam_1980_a3.lean)

**Reference compatibility.** All 672 tracked Putnam files and both 244-row historical miniF2F splits supplied declarations. Of the Putnam files, 667 elaborated with their original signatures and support definitions. In the remaining five, the in-memory comparison used polynomial-first coefficient access for 1971 A4 and 1987 A4, `List.IsChain` for 2021 A1 and 2022 A5, and the chain on the initial-state-consed list for 2025 A3. The 1966 A4 statement needed classical decidability in scope. All 488 historical miniF2F declarations, 364 ProofNet prefixes and 427 dev types were compared. One ProofNet prefix defines a root-namespace helper. Dev printing required mathematical notation scopes. The local in-memory compatibility work changed no input bytes.

The v2s release had 480 verbatim elaborations and eight compatibility cases. Six used legacy bounded-sum/product notation, one omitted a signature colon, and one used function-vector literals for Euclidean-space vectors. Six of these also occur in the local test export, yielding 238 verbatim and six compatibility comparisons there. The Tonic mirror had 423 native elaborations. Legacy notation and the former complex absolute-value name accounted for the other 65. All 488 mirror rows were subsequently compared and it added no new matched Round-2 index. [Historical miniF2F](https://github.com/yangky11/miniF2F-lean4/tree/5746b7d6c47855ce1294bed87329618ff7f1bc31/MiniF2F) · [miniF2F-v2s](https://github.com/roozbeh-mohit/miniF2F_v2/blob/905eca84f37cf38a49ec54f0f03e7bf99b510168/datasets/miniF2F_v2s.jsonl) · [Tonic mirror](https://huggingface.co/datasets/Tonic/MiniF2F/tree/3a5dceb842b916345a4d7bb7dc4c4c1dbd4b98aa)

## Confirmed Round-2 overlap rows

The reference column records the peers found in the named releases. Round-1 numbers are zero-based in its own frozen array. The last column gives declaration numbers in Appendix B, with one or more replayable witnesses per Round-2 row. The Tonic mirror repeats the miniF2F row set shown above.

| Round-2 row | Declared name | Strongest evidence | Reference peers | Appendix B |
|---:|---|---|---|---|
| 4 | `lean_workbook_plus_14468` | Full type, `rfl` | Round 1 118, 140, 275, 365, 599, 636 | 0 |
| 11 | `lean_workbook_plus_14497` | Direct transfer | historical miniF2F `algebra_sqineq_36azm9asqle36zsq` · v2s `algebra_sqineq_36azm9asqle36zsq` · local miniF2F `algebra_sqineq_36azm9asqle36zsq` | 1, 2, 3 |
| 15 | `lean_workbook_plus_14540` | Direct transfer | local ProofNet `Rudin_exercise_1_13` · P2 dev `abs_sub_upper` | 4, 5 |
| 19 | `lean_workbook_plus_14595` | Direct transfer | Round 1 243, 252 | 6 |
| 29 | `lean_workbook_plus_14681` | Direct transfer | Round 1 247 | 7 |
| 32 | `lean_workbook_plus_14707` | Direct transfer | P2 + all327 `real_Q_ge` · Round 1 410 | 8, 9 |
| 43 | `lean_workbook_plus_14755` | Direct transfer | Round 1 291 | 10 |
| 55 | `lean_workbook_plus_14861` | Direct transfer | P2 + all327 `twoCoordinate_cauchy` · Round 1 207, 303, 935 | 11, 12 |
| 62 | `lean_workbook_plus_14941` | Direct transfer | Round 1 303 | 13 |
| 73 | `lean_workbook_plus_15029` | Direct transfer | Round 1 145, 165, 180, 208, 218, 219, 291, 374, 426, 454, 545, 734, 855, 859 | 14 |
| 92 | `lean_workbook_plus_15185` | Full type, `rfl` | Round 1 862 | 15 |
| 101 | `lean_workbook_plus_15291` | Full type, `rfl` | Round 1 46 | 16 |
| 105 | `lean_workbook_plus_15314` | Direct transfer | Round 1 183 | 17 |
| 133 | `lean_workbook_plus_15592` | Full type, `rfl` | historical miniF2F `algebra_absapbon1pabsapbleqsumabsaon1pabsa` · v2s `algebra_absapbon1pabsapbleqsumabsaon1pabsa` · Round 1 91, 202, 440 | 18, 19, 20, 21, 22 |
| 137 | `lean_workbook_plus_15636` | Direct transfer | Round 1 493 | 23 |
| 148 | `lean_workbook_plus_15729` | Direct transfer | Round 1 291 | 24 |
| 158 | `lean_workbook_plus_15838` | Direct transfer | Round 1 165 | 25 |
| 159 | `lean_workbook_plus_15864` | Direct transfer | Round 1 108 | 26 |
| 174 | `lean_workbook_plus_15965` | Direct transfer | Round 1 118, 140, 365, 636 | 27 |
| 200 | `lean_workbook_plus_16240` | Direct transfer | Round 1 135 | 28 |
| 203 | `lean_workbook_plus_16247` | Direct transfer | Round 1 930 | 29 |
| 211 | `lean_workbook_plus_16306` | Direct transfer | Round 1 137, 262 | 30 |
| 219 | `lean_workbook_plus_16333` | Direct transfer | Round 1 145, 165, 180, 208, 218, 219, 291, 374, 426, 454, 545, 734, 855, 859, 931 | 31 |
| 220 | `lean_workbook_plus_16352` | Direct transfer | Round 1 291 | 32 |
| 233 | `lean_workbook_plus_16437` | Direct transfer | historical miniF2F `algebra_sqineq_at2malt1` · v2s `algebra_sqineq_at2malt1` | 33, 34 |
| 244 | `lean_workbook_plus_16520` | Direct transfer | Round 1 5, 16 | 35 |
| 267 | `lean_workbook_plus_16733` | Direct transfer | historical miniF2F `imo_1964_p2` · v2s `imo_1964_p2` · Round 1 162, 953, 1335 | 36, 37, 38 |
| 279 | `lean_workbook_plus_16805` | Direct transfer | Round 1 137, 262 | 39 |
| 283 | `lean_workbook_plus_16830` | Direct transfer | Round 1 816 | 40 |
| 289 | `lean_workbook_plus_16887` | Direct transfer | Round 1 165 | 41 |
| 295 | `lean_workbook_plus_16958` | Direct transfer | Round 1 118, 140, 275, 365, 599, 636 | 42 |
| 309 | `lean_workbook_plus_17109` | Direct transfer | Round 1 619 | 43 |
| 315 | `lean_workbook_plus_17171` | Direct transfer | P2 + all327 `twoCoordinate_cauchy` · Round 1 335, 1193 | 44, 45 |
| 316 | `lean_workbook_plus_17172` | Direct transfer | Round 1 118, 140, 275, 365, 599, 636 | 46 |
| 318 | `lean_workbook_plus_17201` | Direct transfer | Round 1 555 | 47 |
| 320 | `lean_workbook_plus_17203` | Direct transfer | local ProofNet `Dummit_Foote_exercise_3_1_22a` | 48 |
| 324 | `lean_workbook_plus_17247` | Direct transfer | Round 1 145, 165, 180, 208, 218, 219, 291, 374, 426, 454, 545, 734, 855, 859, 931 | 49 |
| 331 | `lean_workbook_plus_17283` | Direct transfer | Round 1 304, 496, 797 | 50 |
| 333 | `lean_workbook_plus_17293` | Direct transfer | Round 1 145, 165, 180, 208, 218, 219, 291, 374, 426, 454, 545, 734, 855, 859, 931 | 51 |
| 344 | `lean_workbook_plus_17401` | Full type, `rfl` | Round 1 520 | 52 |
| 348 | `lean_workbook_plus_17436` | Direct transfer | historical miniF2F `aime_1989_p8` · v2s `aime_1989_p8` | 53, 54 |
| 355 | `lean_workbook_plus_17488` | Direct transfer | historical miniF2F `algebra_sqineq_36azm9asqle36zsq` · v2s `algebra_sqineq_36azm9asqle36zsq` · local miniF2F `algebra_sqineq_36azm9asqle36zsq` | 55, 56, 57 |
| 357 | `lean_workbook_plus_17499` | Direct transfer | Round 1 137, 262 | 58 |
| 366 | `lean_workbook_plus_17585` | Direct transfer | Round 1 862 | 59 |
| 377 | `lean_workbook_plus_17670` | Full type, `rfl` | Round 1 118, 140, 275, 365, 599, 636 | 60 |
| 382 | `lean_workbook_plus_17710` | Direct transfer | Round 1 301, 989 | 61 |
| 401 | `lean_workbook_plus_17835` | Direct transfer | Round 1 65, 114, 370, 721 | 62 |
| 404 | `lean_workbook_plus_17894` | Direct transfer | Round 1 108 | 63 |
| 424 | `lean_workbook_plus_18108` | Direct transfer | Round 1 145, 165, 180, 208, 218, 219, 291, 374, 426, 454, 545, 734, 855, 859, 931 | 64 |
| 427 | `lean_workbook_plus_18124` | Direct transfer | Round 1 986 | 65 |
| 447 | `lean_workbook_plus_18299` | Full type, `rfl` | Round 1 297 | 66 |
| 457 | `lean_workbook_plus_18379` | Direct transfer | Round 1 150 | 67 |
| 460 | `lean_workbook_plus_18395` | Direct transfer | Round 1 215 | 68 |
| 462 | `lean_workbook_plus_18409` | Direct transfer | Round 1 100, 127, 143, 333, 485, 775 | 69 |
| 465 | `lean_workbook_plus_18472` | Direct transfer | Round 1 100, 127, 143, 333, 485, 775 | 70 |
| 471 | `lean_workbook_plus_18550` | Full type, `rfl` | Round 1 371 | 71 |
| 477 | `lean_workbook_plus_18572` | Direct transfer | Round 1 118, 140, 275, 365, 599, 636 | 72 |
| 478 | `lean_workbook_plus_18573` | Direct transfer | Round 1 145, 165, 180, 208, 218, 219, 291, 374, 426, 454, 545, 734, 855, 859, 931 | 73 |
| 480 | `lean_workbook_plus_18577` | Full type, `rfl` | Round 1 39 | 74 |
| 483 | `lean_workbook_plus_18633` | Direct transfer | Round 1 145, 165, 180, 208, 218, 219, 291, 374, 426, 454, 545, 734, 855, 859, 931 | 75 |
| 486 | `lean_workbook_plus_18661` | Direct transfer | Round 1 858 | 76 |
| 499 | `lean_workbook_plus_18751` | Direct transfer | Round 1 314 | 77 |
| 503 | `lean_workbook_plus_18858` | Direct transfer | Round 1 342 | 78 |
| 516 | `lean_workbook_plus_18938` | Direct transfer | local ProofNet `Rudin_exercise_1_13` · P2 dev `abs_sub_upper` | 79, 80 |
| 525 | `lean_workbook_plus_18975` | Direct transfer | Round 1 401 | 81 |
| 526 | `lean_workbook_plus_18989` | Full type, `rfl` | Round 1 302 | 82 |
| 527 | `lean_workbook_plus_18991` | Direct transfer | Round 1 555 | 83 |
| 532 | `lean_workbook_plus_19029` | Direct transfer | Round 1 243, 252 | 84 |
| 536 | `lean_workbook_plus_19043` | Direct transfer | P2 + all327 `twoCoordinate_cauchy` | 85 |
| 548 | `lean_workbook_plus_19164` | Direct transfer | Round 1 118, 140, 275, 365, 599, 636 | 86 |
| 562 | `lean_workbook_plus_19277` | Direct transfer | Round 1 693 | 87 |
| 563 | `lean_workbook_plus_19282` | Direct transfer | Round 1 455 | 88 |
| 567 | `lean_workbook_plus_19303` | Full type, `rfl` | Round 1 553 | 89 |
| 585 | `lean_workbook_plus_19477` | Direct transfer | Round 1 408, 660 | 90 |
| 590 | `lean_workbook_plus_19503` | Direct transfer | Round 1 868 | 91 |
| 592 | `lean_workbook_plus_19517` | Direct transfer | Round 1 118, 140, 275, 599, 636 | 92 |
| 619 | `inequalities` | Direct transfer | Round 1 887 | 93 |
| 694 | `algebra_568301` | Direct transfer | official Putnam `putnam_1968_a1` | 94 |
| 750 | `prove` | Full type, `rfl` | historical miniF2F `mathd_numbertheory_328` · v2s `mathd_numbertheory_328` | 95, 96 |
| 899 | `Nat.choose_sum` | Direct transfer | historical miniF2F `numbertheory_nckeqnm1ckpnm1ckm1` · v2s `numbertheory_nckeqnm1ckpnm1ckm1` · local miniF2F `numbertheory_nckeqnm1ckpnm1ckm1` | 97, 98, 99 |
| 915 | `inequalities` | Direct transfer | Round 1 408, 660 | 100 |
| 956 | `PrimeP` | Direct transfer | Round 1 1651 | 101 |
| 960 | `cos_sum` | Direct transfer | historical miniF2F `imo_1963_p5` · v2s `imo_1963_p5` · Round 1 1034 | 102, 103, 104 |
| 963 | `qwen` | Full type, `rfl` | historical miniF2F `mathd_numbertheory_769` · v2s `mathd_numbertheory_769` | 105, 106 |
| 965 | `cos_sum` | Direct transfer | historical miniF2F `imo_1963_p5` · v2s `imo_1963_p5` · Round 1 1034 | 107, 108, 109 |
| 1064 | `prove` | Direct transfer | Putnam, published answer `putnam_1980_a3` · Round 1 1255 | 110, 111 |
| 1079 | `n5` | Full type, `rfl` | Round 1 1579 | 112 |
| 1364 | `lean_workbook_32492` | Direct transfer | P2 + all327 `real_Q_ge` · Round 1 410 | 113, 114 |
| 1389 | `system_solution_conditions` | Direct transfer | historical miniF2F `imo_1961_p1` · v2s `imo_1961_p1` · local miniF2F `imo_1961_p1` | 115, 116, 117 |

For example, row 348 restricts AIME 1989 problem 8 by setting three variables to zero. Row 320 changes the visibility of the group and normal-subgroup hypotheses in a ProofNet exercise. Row 1389 changes the binder order and repackages the inequalities from IMO 1961 problem 1. Row 315 implies the dev statement `twoCoordinate_cauchy` by setting the third coordinates to zero and using the nonnegative square left in its identity.

## Four additional admission drops

| Round-2 row | Separate admission evidence |
|---:|---|
| 775 | Uses exactly the integer equation from Round-1 row 1476 and claims a different solution set. The actual solution (2, −7) refutes its pointwise biconditional. |
| 1032 | Reuses the entire solution-set problem from Round-1 row 1476. Lean proved the two left-hand solution sets identical by `rfl`. Their reported answer sets differ, including (3, 7) versus (3, 1). The reason for this drop is repeated problem input. |
| 1053 | Reuses the same solution set, again by `rfl`. Its three-element answer omits (2, −7). Lean refuted the full target. |
| 1228 | Its quadratic assumptions admit a = 1, b = 16/3, c = 11/3 and n = 86/3. Lean checked each quantified premise and refuted the claimed n = 298/9. |

I included these four in the training exclusion argument as a conservative admission decision. They contribute zero rows to the 15 contradictory-premise and 89 full-statement-match counts. Appendix C also refutes the Round-1 answer using (3, 7). The audit made no change to either cache.

## Limits of the verdict

The hashes, positive certificates and marked proof transfers are reproducible. Lean tactic failure does not certify satisfiability. The polynomial comparison covers the supported arithmetic and the transfer search uses finite candidate generation. Additional inconsistent contexts, alternative formalizations, or transfers can remain. The 108 drops remove the established findings. They do not establish that the remaining 1,392 rows satisfy the admission criteria. The HOLD applies to this frozen input.

## Reproduction fingerprints

| Artifact | SHA-256 or named Git commit |
|---|---|
| [Pinned Lean executable](/mnt/rsi-lab/toolchains/elan/toolchains/leanprover--lean4---v4.34.1/bin/lean) | `e8baaa71855a616dc351028f3ad2200051b0671f423a1696a100e809302d5550` |
| [Pinned Mathlib tuple object](/opt/research_cache/oai_kernel_v4341/.lake/packages/mathlib/.lake/build/lib/lean/Mathlib/Data/Fin/Tuple/Basic.olean) | `3401cd026447514de8b674e9fde2d1f5d88e50a78ea7a763f398ad923f4bfbb2` |
| [Round 1](/mnt/rsi-lab/work/f01_heavy_train/ei1_data_v2/ei1_mega_astra9e_cleared.json) | `c5618d7198def7c1a4dfe72e690d9c00f80e7085a905e57d0a2f0941aacc3d3f` |
| [Local miniF2F prefixes](/mnt/rsi-lab/checkpoints/f01_qwen25_15b_lean4_heavy/external_eval_w15/Base_minif2f_v2s_test.jsonl) | `686774eaae6fecf425deefce2dfd6e07b8f660dbe418404868a6495597f7b0a0` |
| [Local ProofNet prefixes](/mnt/rsi-lab/checkpoints/f01_qwen25_15b_lean4_heavy/external_eval_w15/Base_proofnet_verified.jsonl) | `b83cd6df5501074f2ce38976b67a0327505db741a60d420174457ef0863ce360` |
| [all327 dev manifest](/mnt/rsi-lab/work/f02_rec_artifacts/f02_dev_preflight_manifest.json) | `d921b32ac5747accd8ec6bfde77f4133543e0573da2ddb230c42f6dfae9b674e` |
| [P2 dev roster](/mnt/rsi-lab/work/path2_pilot/pilot_v3/p2_v3_exclusive_dev_roster.json) | `bbbf8569a8e1f0c5ecc840b105678176b6e29b5bd151d830b0c4619077173af2` |
| Official PutnamBench Git commit | `5fb50bbcdc24954889e571005dee91c199384360` |
| Historical miniF2F Git commit | `5746b7d6c47855ce1294bed87329618ff7f1bc31` |
| miniF2F-v2s JSONL SHA-256 | `c22f9f7fbd72fda095c0284a891d97bd97b3e48ed413ac518de7fca49d5fcaa5` |
| Tonic JSONL SHA-256 | `d6654c88476ff14db19d57dea25bd955a240525fb52171e460f89d98f83d7dd5` |

## Appendix A · All 15 contradiction certificates

Run each Lean fence as an independent stdin unit with the pinned executable and Mathlib search path. The `QFR` declarations preserve the frozen input types. Only their types enter the statement of each certificate. The successful axiom checks exclude every such declaration from the proofs.

```lean
import Mathlib
import Lean
set_option linter.all false
set_option warn.sorry false
set_option maxHeartbeats 800000
set_option maxRecDepth 8192

section
open Lean Elab Meta
private partial def aFalse : Expr → Expr
  | .forallE n t b bi => .forallE n t (aFalse b) bi
  | .mdata _ b => aFalse b
  | _ => mkConst `False
elab "auditFalse% " id:ident : term => do
  let t ← mkConstWithFreshMVarLevels id.getId
  let ty ← inferType t
  return aFalse ty

end

private theorem oneLarge (a b c : ℝ) (ha : 0 ≤ a) (hb : 0 ≤ b) (hc : 0 ≤ c) (h : a*b*c=1) :
    1 ≤ a ∨ 1 ≤ b ∨ 1 ≤ c := by
  by_contra! H
  obtain ⟨A,B,C⟩ := H
  have ab : a*b ≤ 1 := by nlinarith [mul_nonneg (sub_nonneg.mpr A.le) hb]
  nlinarith [mul_nonneg (sub_nonneg.mpr ab) hc]
private theorem badSq (a b c : ℝ) (A : 0 ≤ a) (B : 0 ≤ b) (C : 0 ≤ c)
    (h : a*b*c=1) (s : a^2+b^2+c^2=1) : False := by
  have pa : 0 < a := lt_of_le_of_ne A (by rintro rfl; norm_num at h)
  have pb : 0 < b := lt_of_le_of_ne B (by rintro rfl; norm_num at h)
  have pc : 0 < c := lt_of_le_of_ne C (by rintro rfl; norm_num at h)
  rcases oneLarge a b c A B C h with v|v|v
  · nlinarith [sq_nonneg (a-1), sq_pos_of_pos pb, sq_nonneg c]
  · nlinarith [sq_nonneg (b-1), sq_pos_of_pos pc, sq_nonneg a]
  · nlinarith [sq_nonneg (c-1), sq_pos_of_pos pa, sq_nonneg b]
private theorem cubeLarge (x : ℝ) (h : 1 ≤ x) : 1 ≤ x^3 := by
  simpa using pow_le_pow_left₀ (by norm_num : (0:ℝ) ≤ 1) h 3

section
open Real Nat BigOperators
axiom QFR6 :
  ∀ a b c K : ℝ, a > 0 ∧ b > 0 ∧ c > 0 ∧ K > 0 ∧ a + b > c ∧ a + c > b ∧ b + c > a ∧ a^2 + b^2 + c^2 = 2 * (a * b + b * c + c * a) →
  Real.sqrt (a^2 * b^2 - 4 * K^2) = a * b * Real.cos c
theorem FC6 : auditFalse% QFR6 := by
  intro a b c K h
  obtain ⟨ha,hb,hc,hK,h1,h2,h3,H⟩ := h
  nlinarith only [H,mul_pos (sub_pos.mpr h1) (sub_pos.mpr h2), mul_pos (sub_pos.mpr h1) (sub_pos.mpr h3), mul_pos (sub_pos.mpr h2) (sub_pos.mpr h3)]
#print axioms FC6
end

section
open Real Nat BigOperators
axiom QFR26 (a b c d : ℝ) (ha : a ≥ 0) (hb : b ≥ 0) (hc : c ≥ 0) (hd : d ≥ 0) (habc : a * b * c = 1) : a^3 + b^3 + c^3 + d^3 = 1 → a^2 / (1 + b * c * d) + b^2 / (1 + c * d * a) + c^2 / (1 + d * a * b) + d^2 / (1 + a * b * c) ≥ 1
theorem FC26 : auditFalse% QFR26 := by
  intro a b c d ha hb hc hd h s
  have pa : 0 < a := lt_of_le_of_ne ha (by rintro rfl; norm_num at h)
  have pb : 0 < b := lt_of_le_of_ne hb (by rintro rfl; norm_num at h)
  have pc : 0 < c := lt_of_le_of_ne hc (by rintro rfl; norm_num at h)
  rcases oneLarge a b c ha hb hc h with v|v|v
  · linarith [cubeLarge a v, pow_pos pb 3, pow_nonneg hc 3, pow_nonneg hd 3]
  · linarith [cubeLarge b v, pow_pos pc 3, pow_nonneg ha 3, pow_nonneg hd 3]
  · linarith [cubeLarge c v, pow_pos pa 3, pow_nonneg hb 3, pow_nonneg hd 3]
#print axioms FC26
end

section
open Real Nat BigOperators
axiom QFR42 (a b c : ℝ) (ha : 0 ≤ a) (hb : 0 ≤ b) (hc : 0 ≤ c) (habc : a * b * c = 1) (h : a^2 + b^2 + c^2 = 1) :
  a / Real.sqrt (1 + b * c) + b / Real.sqrt (1 + c * a) + c / Real.sqrt (1 + a * b) ≤ 3 / 2
theorem FC42 : auditFalse% QFR42 := by
  intro a b c ha hb hc h s
  exact badSq a b c ha hb hc h s
#print axioms FC42
end

section
open Real Nat BigOperators
axiom QFR96 (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c)(habc : a * b * c = 1) : a^3 + b^3 + c^3 = 1 / 9 → a^2 + b^2 + c^2 + 1 / (a^2 * b^2) + 1 / (b^2 * c^2) + 1 / (c^2 * a^2) ≥ 730 / 3
theorem FC96 : auditFalse% QFR96 := by
  intro a b c ha hb hc h s
  rcases oneLarge a b c ha.le hb.le hc.le h with v|v|v
  · linarith [cubeLarge a v, pow_nonneg hb.le 3, pow_nonneg hc.le 3]
  · linarith [cubeLarge b v, pow_nonneg ha.le 3, pow_nonneg hc.le 3]
  · linarith [cubeLarge c v, pow_nonneg ha.le 3, pow_nonneg hb.le 3]
#print axioms FC96
end

section
open Real Nat BigOperators
axiom QFR121 (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) (hab : a + b + c = 1) (h : a^2 + b^2 + c^2 + 2 * a * b * c = 1) :
  (a * b * Real.sqrt (2 - 2 * c)) / (a + b) + (b * c * Real.sqrt (2 - 2 * a)) / (b + c) + (c * a * Real.sqrt (2 - 2 * b)) / (c + a) ≤ 3 / 4
theorem FC121 : auditFalse% QFR121 := by
  intro a b c ha hb hc h s
  have hs : (a+b+c)^2 = 1 := by rw [h]; norm_num
  have cc : c < 1 := by linarith
  nlinarith only [hs,s,mul_pos (mul_pos ha hb) (sub_pos.mpr cc),mul_pos ha hc,mul_pos hb hc]
#print axioms FC121
end

section
open Real Nat BigOperators
axiom QFR215 : ∀ n : ℤ, n % 2 = 1 → 7 * n ^ 2 + 5 ≡ 4 [ZMOD 8] ∧ n % 2 = 0 → n ^ 3 ≡ 0 [ZMOD 8]
theorem FC215 : auditFalse% QFR215 := by
  intro n h q
  omega
#print axioms FC215
end

section
open Real Nat BigOperators
axiom QFR229 (a n : ℕ) : (a : ℝ) ≥ 1 / 2 ^ n → (a : ℝ) ^ (1 - 1 / n) ≤ 2 * a ∧ (a : ℝ) < 1 / 2 ^ n → (a : ℝ) ^ (1 - 1 / n) < 2 * a + 1 / 2 ^ (n - 1)
theorem FC229 : auditFalse% QFR229 := by
  intro a n h q
  exact (not_lt_of_ge h) q.2
#print axioms FC229
end

section
open Real Nat BigOperators
axiom QFR269 (p q r : ℝ) (hp : 0 < p) (hq : 0 < q) (hr : 0 < r) (hpq : p + q + r = 1) (hpqr : p * q * r = 1) (h : r ≥ p * (4 * q - p ^ 2) / 9) : q ≤ p ^ 3 + 36 / (4 * p + 9)
theorem FC269 : auditFalse% QFR269 := by
  intro a b c ha hb hc h p _
  rcases oneLarge a b c ha.le hb.le hc.le p with v|v|v <;> linarith
#print axioms FC269
end

section
open Real Nat BigOperators
axiom QFR379 (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) (hab : a + b + c = 1) : (1 / (a - 1) / (b - 1) / (c - 1) - 4 / (a + 1) / (b + 1) / (c + 1) = 1 / 16) → 1 / a + 1 / b + 1 / c ≥ 1
theorem FC379 : auditFalse% QFR379 := by
  intro a b c ha hb hc h s
  have A : a-1 < 0 := by linarith
  have B : b-1 < 0 := by linarith
  have C : c-1 < 0 := by linarith
  have X := div_neg_of_pos_of_neg (div_pos_of_neg_of_neg (div_neg_of_pos_of_neg (by norm_num : (0:ℝ)<1) A) B) C
  have Y : 0 < 4 / (a+1) / (b+1) / (c+1) := by positivity
  linarith
#print axioms FC379
end

section
open Real Nat BigOperators
axiom QFR492 (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) (hab : a * b * c = 1) (h : a^2 + b^2 + c^2 = 1) : 1 / (a^3 + 2 * b * c) + 1 / (b^3 + 2 * c * a) + 1 / (c^3 + 2 * a * b) ≥ 1
theorem FC492 : auditFalse% QFR492 := by
  intro a b c ha hb hc h s
  exact badSq a b c ha.le hb.le hc.le h s
#print axioms FC492
end

section
open Real Nat BigOperators
axiom QFR595 (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) (habc : a * b * c = 1) (h : a^2 + b^2 + c^2 = 1) : 17 * (a + b + c) + 1 / (a * b * c) ≥ 20 * Real.sqrt 3
theorem FC595 : auditFalse% QFR595 := by
  intro a b c ha hb hc h s
  exact badSq a b c ha.le hb.le hc.le h s
#print axioms FC595
end

section
open BigOperators Real Nat Topology Rat
axiom QFR1234 (a b c d : ℝ)
  (h₀ : 0 < a ∧ 0 < b ∧ 0 < c ∧ 0 < d)
  (h₁ : a + b + c + d = 1)
  (h₂ : a * b * c * d = 1)
  (h₃ : a * b * c + a * b * d + a * c * d + b * c * d = 1) :
  a * b + a * c + a * d + b * c + b * d + c * d = 1
theorem FC1234 : auditFalse% QFR1234 := by
  intro a b c d h s p _
  obtain ⟨ha,hb,hc,hd⟩ := h
  have A : a < 1 := by linarith
  have B : b < 1 := by linarith
  have C : c < 1 := by linarith
  have E : d < 1 := by linarith
  have ab : a*b ≤ 1 := by nlinarith [mul_nonneg (sub_nonneg.mpr A.le) hb.le]
  have abc : a*b*c ≤ 1 := by nlinarith [mul_nonneg (sub_nonneg.mpr ab) hc.le]
  nlinarith [mul_nonneg (sub_nonneg.mpr abc) hd.le]
#print axioms FC1234
end

section
open BigOperators Real Nat Topology Rat
axiom QFR1238 (a b c d : ℝ)
  (h₀ : 0 < a ∧ 0 < b ∧ 0 < c ∧ 0 < d)
  (h₁ : a + b + c + d = 40)
  (h₂ : a^2 + b^2 + c^2 + d^2 = 100) :
  100 < (a + b)^2 + (b + c)^2 + (c + d)^2 + (d + a)^2
theorem FC1238 : auditFalse% QFR1238 := by
  intro a b c d _ s p
  nlinarith [sq_nonneg (a-10),sq_nonneg (b-10),sq_nonneg (c-10),sq_nonneg (d-10)]
#print axioms FC1238
end

section
open BigOperators Real Nat Topology Rat
axiom QFR1360 : 
  ∀ x : ℤ, (5 * x + 3) % 15 = 7 % 15 → x % 4 = 2 % 4 → x % 12 = 6 % 12
theorem FC1360 : auditFalse% QFR1360 := by
  intro x h _
  omega
#print axioms FC1360
end

section
open BigOperators Real Nat Topology Rat
axiom QFR1432 (x : ℝ)
  (h₀ : x^2 < 1)
  (h₁ : -1 < x ∧ x < 1) :
  x ≥ 1 ∨ x ≤ -1 → x^2 ≥ 1
theorem FC1432 : auditFalse% QFR1432 := by
  intro x _ h p
  rcases p with v|v <;> linarith [h.1,h.2]
#print axioms FC1432
end
```

## Appendix B · Checked full-type equalities and proof transfers

Round-2 statements have prefix `AR`, and Round-1 statements have prefix `AB`. Other source declarations are keyed by the reference table. `AJ0` is the documented Putnam answer instantiation. `auditType%` extracts the entire type without consuming implicit parameters. For equality witnesses the kernel checked `rfl`. For other witnesses the fresh axiom report includes the specified source declaration. This block contains 118 successful checks and no failed theorem or placeholder proof.

```lean
import Mathlib
import Lean
set_option linter.all false
set_option warn.sorry false
set_option maxHeartbeats 800000
set_option maxRecDepth 8192

section
open Lean Elab Meta
elab "auditType% " id:ident : term => do
  let c ← mkConstWithFreshMVarLevels id.getId
  inferType c
end

section
open Real Nat BigOperators
axiom AR4 : ∀ a b : ℝ, a^2 + b^2 ≥ 2*a*b
end

section
open Real Nat BigOperators
axiom AB140 (a b : ℝ) : a ^ 2 + b ^ 2 ≥ 2 * a * b
end

section
open Real Nat BigOperators
axiom AR11 (R r : ℝ) : 9 * R ^ 2 - 20 * R * r + 31 * r ^ 2 ≥ 16 * R * r - 5 * r ^ 2
end

section
open BigOperators Real Nat Topology Rat
axiom AH274 (z a : ℝ) : 36 * (a * z) - 9 * a ^ 2 ≤ 36 * z ^ 2
end

section
open BigOperators Real Nat Topology Rat
axiom AM144 (z a : ℝ) : 36 * (a * z) - 9 * a ^ 2 ≤ 36 * z ^ 2
end

section
open BigOperators Real Nat Topology Rat
axiom AV388 (z a : ℝ) : 36 * (a * z) - 9 * a ^ 2 ≤ 36 * z ^ 2
end

section
open Real Nat BigOperators
axiom AR15 (x y : ℝ) : |y| - |x| ≤ |x - y|
end

section
open scoped Topology NNReal ENNReal Asymptotics Filter
axiom AD18 : ∀ (x y : ℝ), |x - y| ≤ |x| + |y|
end

section
open Topology Filter Real Complex TopologicalSpace Finset
open scoped BigOperators
axiom AN58 (x y : ℂ) :
  |‖x‖ - ‖y‖| ≤ ‖x-y‖
end

section
open Real Nat BigOperators
axiom AR19 (a b c : ℝ) : b^4 + b^4 + c^4 + a^4 ≥ 4 * a * b^2 * c
end

section
open Real Nat BigOperators
axiom AB243 (a b c : ℝ) (ha : a ≥ 0) (hb : b ≥ 0) (hc : c ≥ 0) : a ^ 4 + a ^ 4 + b ^ 4 + c ^ 4 ≥ 4 * a ^ 2 * b * c
end

section
open Real Nat BigOperators
axiom AR29 (a : ℝ) : a^2 + 2*a + 1 ≥ 8*a - 8*a^2
end

section
open Real Nat BigOperators
axiom AB247 (a : ℝ) : a^2 + 1 / 9 ≥ 2 / 3 * a
end

section
open Real Nat BigOperators
axiom AR32 (x y : ℝ) : x^2 - 4 * x * y - y^2 ≤ 3 * x^2 + y^2
end

section
open scoped Topology NNReal ENNReal Asymptotics Filter
axiom AD60 : ∀ (m n : ℝ), (m ^ 2 + n ^ 2) / 2 ≤ m ^ 2 + m * n + n ^ 2
end

section
open Real Nat BigOperators
axiom AB410 (a b: ℝ) : 2 * (a ^ 2 + b ^ 2) ≥ (a - b) ^ 2
end

section
open Real Nat BigOperators
axiom AR43 (a b c : ℝ) : 3 * ((a / (a + 2 * b)) ^ 2 + (b / (b + 2 * c)) ^ 2 + (c / (c + 2 * a)) ^ 2) ≥ (a / (a + 2 * b) + b / (b + 2 * c) + c / (c + 2 * a)) ^ 2
end

section
open Real Nat BigOperators
axiom AB291 (a b c : ℝ) : 3 * (a ^ 2 + b ^ 2 + c ^ 2) ≥ (a + b + c) ^ 2
end

section
open Real Nat BigOperators
axiom AR55 (a b c d : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) (hd : 0 < d) : (a + b + c + d) * (a * b * c + b * c * d + c * d * a + d * a * b) ≤ (a + b) * (a + c) * (b + d) * (c + d)
end

section
open Real Nat BigOperators
axiom AB207 {a b c d : ℝ} : (a + c) * (c + d) * (d + b) * (b + a) ≥ (a + b + c + d) * (a * b * c + b * c * d + c * d * a + d * a * b) ∧ (a + c) * (c + b) * (b + d) * (d + a) ≥ (a + b + c + d) * (a * b * c + b * c * d + c * d * a + d * a * b)
end

section
open scoped Topology NNReal ENNReal Asymptotics Filter
axiom AD394 : ∀ (a b x y : ℝ), (a * x + b * y) ^ 2 ≤ (a ^ 2 + b ^ 2) * (x ^ 2 + y ^ 2)
end

section
open Real Nat BigOperators
axiom AR62 (x y a b : ℝ) :
  (x^2 * b + y^2 * a) * (a + b) ≥ a * b * (x + y)^2 ↔
  x^2 * b^2 + y^2 * a^2 ≥ 2 * a * b * x * y
end

section
open Real Nat BigOperators
axiom AB303 (a b c d : ℝ) : (a^2 * b + c^2 * d) * (b + d) ≥ b * d * (a + c)^2
end

section
open Real Nat BigOperators
axiom AR73 (a b c : ℝ) : (a - b) ^ 2 + (b - c) ^ 2 + (c - a) ^ 2 ≥ 0 → a ^ 2 + b ^ 2 + c ^ 2 ≥ a * b + b * c + c * a
end

section
open Real Nat BigOperators
axiom AB165 (a b c : ℝ) : a ^ 2 + b ^ 2 + c ^ 2 ≥ a * b + b * c + a * c
end

section
open Real Nat BigOperators
axiom AR92 (x y z : ℝ) : x^3 + y^3 + z^3 - 3*x*y*z = (x + y + z)*(x^2 + y^2 + z^2 - x*y - x*z - y*z)
end

section
open Real Nat BigOperators
axiom AB862 : ∀ a b c : ℝ, a^3 + b^3 + c^3 - 3*a*b*c = (a + b + c)*(a^2 + b^2 + c^2 - a*b - a*c - b*c)
end

section
open Real Nat BigOperators
axiom AR101 : ∀ n : ℕ, 2 ≤ n → 5 ^ n + 9 < 6 ^ n
end

section
open Real Nat BigOperators
axiom AB46 : ∀ n ≥ 2, (5 ^ n + 9 < 6 ^ n)
end

section
open Real Nat BigOperators
axiom AR105 (a b : ℝ) : a ^ 6 + 3 * a ^ 4 * b ^ 2 + 8 * b ^ 6 ≥ 2 * a ^ 3 * b ^ 3 + 2 * a ^ 2 * b ^ 4 + 8 * a * b ^ 5
end

section
open Real Nat BigOperators
axiom AB183 (a b : ℝ) : (a^2 * b + a * b^2 - 2 * b^3)^2 + (a^3 - 2 * b^3 + a * b^2)^2 ≥ 0
end

section
open Real Nat BigOperators
axiom AR133 (a b : ℝ) :  |a+b| / (1 + |a+b|) ≤ |a| / (1 + |a|) + |b| / (1 + |b|)
end

section
open BigOperators Real Nat Topology Rat
axiom AH18 (a b : ℝ) :
  abs (a + b) / (1 + abs (a + b)) ≤ abs a / (1 + abs a) + abs b / (1 + abs b)
end

section
open BigOperators Real Nat Topology Rat
axiom AV124 (a b : ℝ) :
  abs (a + b) / (1 + abs (a + b)) ≤ abs a / (1 + abs a) + abs b / (1 + abs b)
end

section
open Real Nat BigOperators
axiom AB91 (x y : ℝ) : (abs (x + y) / (1 + abs (x + y))) ≤ abs x / (1 + abs x) + abs y / (1 + abs y)
end

section
open Real Nat BigOperators
axiom AB202 (x y : ℝ) : |x + y| / (1 + |x + y|) ≤ |x| / (1 + |x|) + |y| / (1 + |y|)
end

section
open Real Nat BigOperators
axiom AB440 (a b : ℝ) : (|a + b| / (1 + |a + b|)) ≤ (|a| / (1 + |a|)) + (|b| / (1 + |b|))
end

section
open Real Nat BigOperators
axiom AR137 (a b c : ℝ) (ha : a ≥ 0) (hb : b ≥ 0) (hc : c ≥ 0) : a^4 + b^4 + c^4 ≥ a * b * c * (a + b + c)
end

section
open Real Nat BigOperators
axiom AB493 (x y z : ℝ) : x ^ 4 + y ^ 4 + z ^ 4 ≥ x ^ 2 * y * z + y ^ 2 * z * x + z ^ 2 * x * y
end

section
open Real Nat BigOperators
axiom AR148 (x y z : ℝ) : 3 * (x ^ 2 + y ^ 2 + z ^ 2) ≥ (x + y + z) ^ 2 ∧ (x + y + z) ^ 2 ≥ 3 * (x * y + y * z + z * x)
end

section
open Real Nat BigOperators
axiom AR158 (a b c d : ℝ) : a ^ 2 + b ^ 2 + c ^ 2 + d ^ 2 ≥ a * b + b * c + c * d + d * a
end

section
open Real Nat BigOperators
axiom AR159 : ∀ a b : ℝ, 1 + |a| + |b| ≠ 0 ∧ 1 + |a| ≠ 0 ∧ 1 + |b| ≠ 0 →
  |a| / (1 + |a| + |b|) + |b| / (1 + |a| + |b|) ≤ |a| / (1 + |a|) + |b| / (1 + |b|)
end

section
open Real Nat BigOperators
axiom AB108 (a b : ℝ) (ha : 0 < a) (hb : 0 < b) : a / (a + 1) + b / (b + 1) ≥ (a + b) / (a + b + 1)
end

section
open Real Nat BigOperators
axiom AR174 (a b : ℝ) (h : (a - b) ^ 2 ≥ 0) :
  a * b ≤ 1 / 2 * a ^ 2 + 1 / 2 * b ^ 2
end

section
open Real Nat BigOperators
axiom AB118 (a b : ℝ) : (3 / 4) * (a + b) ^ 2 ≥ 3 * a * b
end

section
open Real Nat BigOperators
axiom AR200 (x y z : ℝ) (hx : 0 < x) (hy : 0 < y) (hz : 0 < z) : (x + y) / (2 * z + x + y) + (y + z) / (2 * x + y + z) + (z + x) / (2 * y + z + x) ≥ 3 / 2
end

section
open Real Nat BigOperators
axiom AB135 (a b c k : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) (hk : 0 ≤ k) : (a + k) / (b + c + 2 * k) + (b + k) / (c + a + 2 * k) + (c + k) / (a + b + 2 * k) ≥ 3 / 2
end

section
open Real Nat BigOperators
axiom AR203 (x : ℝ) : (x + 1) * (x ^ 2 + 1) * (x ^ 3 + 1) ≤ 4 * (x ^ 6 + 1)
end

section
open Real Nat BigOperators
axiom AB930 : ∀ x : ℝ, (x - 1) ^ 2 * (x ^ 2 + 1) * (3 * (x + 5 / 6) ^ 2 + 11 / 12) ≥ 0
end

section
open Real Nat BigOperators
axiom AR211 {a b c : ℝ} (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) : a ^ 4 + b ^ 4 + c ^ 4 + 2 * (a ^ 2 * b ^ 2 + a ^ 2 * c ^ 2 + b ^ 2 * c ^ 2) ≥ 6 * (a ^ 2 * b ^ 2 + a ^ 2 * c ^ 2 + b ^ 2 * c ^ 2) - 3 * (a ^ 4 + b ^ 4 + c ^ 4)
end

section
open Real Nat BigOperators
axiom AB137 : ∀ x y z : ℝ, 28 * (x ^ 4 + y ^ 4 + z ^ 4) ≥ (x + y + z) ^ 4 + (y + z - x) ^ 4 + (z + x - y) ^ 4 + (x + y - z) ^ 4
end

section
open Real Nat BigOperators
axiom AR219 (a b c : ℝ) : 8 * (a + b + c) ^ 2 ≥ 6 * (a ^ 2 + b ^ 2 + c ^ 2) + 18 * (a * b + b * c + c * a)
end

section
open Real Nat BigOperators
axiom AB180 (x y z: ℝ) : (x + y + z) ^ 2 ≤ 3 * (x ^ 2 + y ^ 2 + z ^ 2)
end

section
open Real Nat BigOperators
axiom AR220 (x y z : ℝ) : (x^2 / y^2 + y^2 / z^2 + z^2 / x^2) * (1 + 1 + 1) ≥ (x / y + y / z + z / x)^2
end

section
open Real Nat BigOperators
axiom AR233 : ∀ a : ℝ, (a + 1) ^ 2 ≥ 4 * a
end

section
open BigOperators Real Nat Topology Rat
axiom AH29 (a : ℝ) :
  a * (2 - a) ≤ 1
end

section
open BigOperators Real Nat Topology Rat
axiom AV47 (a : ℝ) : a * (2 - a) ≤ 1
end

section
open Real Nat BigOperators
axiom AR244 (a b c : ℝ) (ha : 0 ≤ a) (hb : 0 ≤ b) (hc : 0 ≤ c) : a^3 + b^3 + c^3 + a * b * c ≥ 1 / 2 * (a + b) * (b + c) * (c + a)
end

section
open Real Nat BigOperators
axiom AB16 {a b c : ℝ} (ha : a ≥ 0) (hb : b ≥ 0) (hc : c ≥ 0) : 2 * (a ^ 3 + b ^ 3 + c ^ 3) + 3 * a * b * c ≥ (a * b + b * c + c * a) * (a + b + c)
end

section
open Real Nat BigOperators
axiom AR267 (a b c : ℝ) (hx: a > 0 ∧ b > 0 ∧ c > 0) (hab : a + b > c) (hbc : b + c > a) (hca : a + c > b) : a^3 + b^3 + c^3 + 3 * a * b * c ≥ a * b * (a + b) + b * c * (b + c) + c * a * (c + a)
end

section
open BigOperators Real Nat Topology Rat
axiom AH82 (a b c : ℝ)
  (h₀ : 0 < a ∧ 0 < b ∧ 0 < c)
  (h₁ : c < a + b)
  (h₂ : b < a + c)
  (h₃ : a < b + c) :
  a^2 * (b + c - a) + b^2 * (c + a - b) + c^2 * (a + b - c) ≤ 3 * a * b * c
end

section
open BigOperators Real Nat Topology Rat
axiom AV198 (a b c : ℝ) (h₀ : 0 < a ∧ 0 < b ∧ 0 < c) (h₁ : c < a + b) (h₂ : b < a + c)
  (h₃ : a < b + c) :
  a ^ 2 * (b + c - a) + b ^ 2 * (c + a - b) + c ^ 2 * (a + b - c) ≤ 3 * a * b * c
end

section
open Real Nat BigOperators
axiom AB162 {a b c : ℝ} (hx: a > 0 ∧ b > 0 ∧ c > 0) (hab : a + b > c) (hbc : b + c > a) (hca : a + c > b) : a^2 * (b + c - a) + b^2 * (c + a - b) + c^2 * (a + b - c) ≤ 3 * a * b * c
end

section
open Real Nat BigOperators
axiom AR279 (a b c : ℝ) : a ^ 4 + b ^ 4 + c ^ 4 ≥ a ^ 2 * b ^ 2 + b ^ 2 * c ^ 2 + c ^ 2 * a ^ 2
end

section
open Real Nat BigOperators
axiom AR283 (a b : ℝ) : (a^2 - a * b + b^2)^2 ≥ 1/2 * (a^4 + b^4)
end

section
open Real Nat BigOperators
axiom AB816 (a b : ℝ) : (a^2+b^2+6*a*b)*(3*a^2+2*a*b+3*b^2) ≤ 4*(a+b)^4
end

section
open Real Nat BigOperators
axiom AR289 (a b c : ℝ) :  (a - b) ^ 2 + (b - c) ^ 2 + (c - a) ^ 2 ≥ 0 ↔ a ^ 2 + b ^ 2 + c ^ 2 ≥ a * b + b * c + c * a
end

section
open Real Nat BigOperators
axiom AR295 (a b : ℝ) : (a + b) ^ 2 - 3 * a * b ≥ (a + b) ^ 2 / 4
end

section
open Real Nat BigOperators
axiom AR309 (x y z : ℝ) (hx : x > 0) (hy : y > 0) (hz : z > 0) (habc : x * y * z = 1) : 1 / (x ^ 2 + x + 1) + 1 / (y ^ 2 + y + 1) + 1 / (z ^ 2 + z + 1) >= 1
end

section
open Real Nat BigOperators
axiom AB619 (x y z : ℝ) (hx : 0 < x) (hy : 0 < y) (hz : 0 < z) (habc : x * y * z = 1) : 1 / (1 + x + x^2) + 1 / (1 + y + y^2) + 1 / (1 + z + z^2) ≥ 1
end

section
open Real Nat BigOperators
axiom AR315 (a b c x y z : ℝ) : (a * x + b * y + c * z) ^ 2 + (a * y - b * x) ^ 2 + (b * z - c * y) ^ 2 + (c * x - a * z) ^ 2 = (a ^ 2 + b ^ 2 + c ^ 2) * (x ^ 2 + y ^ 2 + z ^ 2)
end

section
open Real Nat BigOperators
axiom AB1193 {a b A B : ℝ} :
    (a ^ 2 + b ^ 2) * (A ^ 2 + B ^ 2) =
    (a * A + b * B) ^ 2 + (a * B - b * A) ^ 2
end

section
open Real Nat BigOperators
axiom AR316 (x y : ℝ) : (1 + x ^ 2) * (1 + y ^ 2) ≥ (1 + x * y) ^ 2
end

section
open Real Nat BigOperators
axiom AR318 : ∀ θ : ℝ, (cos θ)^2 = (1 + cos (2 * θ)) / 2
end

section
open Real Nat BigOperators
axiom AB555 : ∀ y : ℝ, cos y ^ 2 = (cos (2 * y) + 1) / 2
end

section
open Real Nat BigOperators
axiom AR320 {G : Type*} [Group G] {H1 H2 : Subgroup G}
  (h1 : H1.Normal) (h2 : H2.Normal) : (H1 ⊓ H2).Normal
end

section
open Fintype Subgroup Set Polynomial Ideal
open scoped BigOperators
axiom AN137 (G : Type*) [Group G] (H K : Subgroup G)
  [Normal H] [Normal K] :
  Normal (H ⊓ K)
end

section
open Real Nat BigOperators
axiom AR324 (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) : a^2 + b^2 + c^2 ≥ (a + b + c)^2 / 3
end

section
open Real Nat BigOperators
axiom AB145 (x y z : ℝ) : x ^ 2 + y ^ 2 + z ^ 2 ≥ (x + y + z) ^ 2 / 3
end

section
open Real Nat BigOperators
axiom AR331 (a b c : ℝ) : a^2 + b^2 + c^2 ≥ b * c + c * a + a * b + 3 * (a - b) * (b - c)
end

section
open Real Nat BigOperators
axiom AB304 (x y z : ℝ) : (x + z) ^ 2 - 4 * y * (x + z) + 4 * y ^ 2 ≥ 0
end

section
open Real Nat BigOperators
axiom AR333 (a b c : ℝ) : a ^ 2 - a * b - a * c + b ^ 2 - b * c + c ^ 2 ≥ 0
end

section
open Real Nat BigOperators
axiom AR344 (x : ℝ) : Real.cos (3 * x) = 4 * Real.cos x ^ 3 - 3 * Real.cos x
end

section
open Real Nat BigOperators
axiom AB520 (a : ℝ) : Real.cos (3 * a) = 4 * (Real.cos a)^3 - 3 * Real.cos a
end

section
open Real Nat BigOperators
axiom AR348 (a b c d : ℝ) (ha : a + 4 * b + 9 * c + 16 * d = 1) (hb : 4 * a + 9 * b + 16 * c + 25 * d = 12) (hc : 9 * a + 16 * b + 25 * c + 36 * d = 123) : 16 * a + 25 * b + 36 * c + 49 * d = 334
end

section
open BigOperators Real Nat Topology Rat
axiom AH7 (a b c d e f g : ℝ)
  (h₀ : a + 4 * b + 9 * c + 16 * d + 25 * e + 36 * f + 49 * g = 1)
  (h₁ : 4 * a + 9 * b + 16 * c + 25 * d + 36 * e + 49 * f + 64 * g = 12)
  (h₂ : 9 * a + 16 * b + 25 * c + 36 * d + 49 * e + 64 * f + 81 * g = 123) :
  16 * a + 25 * b + 36 * c + 49 * d + 64 * e + 81 * f + 100 * g = 334
end

section
open BigOperators Real Nat Topology Rat
axiom AV234 (a b c d e f g : ℝ)
  (h₀ : a + 4 * b + 9 * c + 16 * d + 25 * e + 36 * f + 49 * g = 1)
  (h₁ : 4 * a + 9 * b + 16 * c + 25 * d + 36 * e + 49 * f + 64 * g = 12)
  (h₂ : 9 * a + 16 * b + 25 * c + 36 * d + 49 * e + 64 * f + 81 * g = 123) :
  16 * a + 25 * b + 36 * c + 49 * d + 64 * e + 81 * f + 100 * g = 334
end

section
open Real Nat BigOperators
axiom AR355 (u v : ℝ) (h : u + 2 * v > 4) : 2 * u * v ≤ (u ^ 2 + 4 * v ^ 2) / 2
end

section
open Real Nat BigOperators
axiom AR357 (a b c : ℝ) : (a ^ 2 + b ^ 2 + c ^ 2) ^ 2 ≥ 3 * (a ^ 2 * b ^ 2 + b ^ 2 * c ^ 2 + c ^ 2 * a ^ 2)
end

section
open Real Nat BigOperators
axiom AR366 (a b c : ℝ) : (a + b + c) * (a^2 + b^2 + c^2 - a * b - b * c - a * c) = a^3 + b^3 + c^3 - 3 * a * b * c
end

section
open Real Nat BigOperators
axiom AR377 : ∀ x z : ℝ, 2 * x ^ 2 + 2 * z ^ 2 ≥ 4 * x * z
end

section
open Real Nat BigOperators
axiom AB636 (y z : ℝ) : 2 * y ^ 2 + 2 * z ^ 2 ≥ 4 * y * z
end

section
open Real Nat BigOperators
axiom AR382 (x y z : ℝ) (hx : 0 ≤ x) (hy : 0 ≤ y) (hz : 0 ≤ z) : (x + y) * (y + z) * (z + x) ≥ (x + 2 * y - z) * (y + 2 * z - x) * (z + 2 * x - y)
end

section
open Real Nat BigOperators
axiom AB301 (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) : a^3 + b^3 + c^3 + a * b^2 + b * c^2 + c * a^2 ≥ 2 * (a^2 * b + b^2 * c + c^2 * a)
end

section
open Real Nat BigOperators
axiom AR401 (a b c : ℝ) : (3 * a * b * c + a ^ 3 + b ^ 3 + c ^ 3) * (a + b + c) ≥ 2 * (a ^ 2 + b ^ 2 + c ^ 2) * (a * b + b * c + c * a)
end

section
open Real Nat BigOperators
axiom AB114 {a b c : ℝ} : (1 / 2) * ((a - b) ^ 2 * (a + b - c) ^ 2 + (b - c) ^ 2 * (b + c - a) ^ 2 + (c - a) ^ 2 * (c + a - b) ^ 2) ≥ 0
end

section
open Real Nat BigOperators
axiom AR404 (a b : ℝ) (ha : 0 ≤ a) (hb : 0 ≤ b) : (a / (1 + a) + b / (1 + b)) ≥ (a + b) / (1 + a + b)
end

section
open Real Nat BigOperators
axiom AR424 : ∀ (x y z: ℝ), x ^ 2 + y ^ 2 + z ^ 2 ≥ x * y + y * z + z * x
end

section
open Real Nat BigOperators
axiom AR427 (x y z : ℝ) (h : x*y^2 + y*z^2 + z*x^2 = 3) (hx : 0 < x) (hy : 0 < y) (hz : 0 < z) : (x + 7)^(1/3) + (y + 7)^(1/3) + (z + 7)^(1/3) ≤ 6
end

section
open Real Nat BigOperators
axiom AB986 (x y z : ℝ) (hx : x > 0) (hy : y > 0) (hz : z > 0) (hab : x * y^2 + y * z^2 + z * x^2 = 3) : (x + 7)^(1 / 3) + (y + 7)^(1 / 3) + (z + 7)^(1 / 3) ≤ 6
end

section
open Real Nat BigOperators
axiom AR447 (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) : (a / (b + 2 * c) + b / (c + 2 * a) + c / (a + 2 * b)) ≥ 1
end

section
open Real Nat BigOperators
axiom AB297 (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) : a / (b + 2 * c) + b / (c + 2 * a) + c / (a + 2 * b) ≥ 1
end

section
open Real Nat BigOperators
axiom AR457 (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) (habc : a * b * c = 1) (h : a^2 + b^2 + c^2 + a * b * c = 4) : 2 * Real.sqrt (2 - a * b * c) + a * b * c ≥ a + b + c
end

section
open Real Nat BigOperators
axiom AB150 (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) (habc : a * b * c = 1) (h : a^2 + b^2 + c^2 + a * b * c = 4) : a + b + c ≤ 3
end

section
open Real Nat BigOperators
axiom AR460 (t₁ : ℝ) (r : ℝ) (h : 0 < r) (h' : r < 1) : ∑' i : ℕ, t₁ * r ^ i = t₁ / (1 - r)
end

section
open Real Nat BigOperators
axiom AB215 (a r : ℝ) (h : |r| < 1) : ∑' i : ℕ, a * r ^ i = a / (1 - r)
end

section
open Real Nat BigOperators
axiom AR462 (a b c : ℝ) : a ^ 2 * b ^ 2 + a ^ 2 * c ^ 2 + b ^ 2 * c ^ 2 ≥ a ^ 2 * b * c + a * b ^ 2 * c + a * b * c ^ 2
end

section
open Real Nat BigOperators
axiom AB485 (a b c : ℝ) : a ^ 2 * b ^ 2 + b ^ 2 * c ^ 2 + c ^ 2 * a ^ 2 ≥ a ^ 2 * b * c + b ^ 2 * c * a + c ^ 2 * a * b
end

section
open Real Nat BigOperators
axiom AR465 (l_a l_b l_c : ℝ) : (l_a * l_b + l_b * l_c + l_c * l_a) ^ 2 ≤ 3 * (l_a ^ 2 * l_b ^ 2 + l_b ^ 2 * l_c ^ 2 + l_c ^ 2 * l_a ^ 2)
end

section
open Real Nat BigOperators
axiom AB100 {a b c : ℝ} : 2 * a ^ 2 * b * c + 2 * a * b ^ 2 * c + 2 * a * b * c ^ 2 ≤ 2 * a ^ 2 * b ^ 2 + 2 * b ^ 2 * c ^ 2 + 2 * c ^ 2 * a ^ 2
end

section
open Real Nat BigOperators
axiom AR471 (a b c : ℝ) (ha : 0 ≤ a) (hb : 0 ≤ b) (hc : 0 ≤ c) (habc : a + b + c = 3) : (a^2 * b^2 + b^2 * c^2)^(1/3) + (b^2 * c^2 + c^2 * a^2)^(1/3) + (c^2 * a^2 + a^2 * b^2)^(1/3) ≤ 3 * (2 : ℝ)^(1/3)
end

section
open Real Nat BigOperators
axiom AB371 (a b c : ℝ) (ha : 0 ≤ a) (hb : 0 ≤ b) (hc : 0 ≤ c) (hab : a + b + c = 3) : (a^2 * b^2 + b^2 * c^2)^(1 / 3) + (b^2 * c^2 + c^2 * a^2)^(1 / 3) + (c^2 * a^2 + a^2 * b^2)^(1 / 3) ≤ 3 * (2 : ℝ)^(1 / 3)
end

section
open Real Nat BigOperators
axiom AR477 (x y : ℝ) : x ^ 2 + y ^ 2 - 2 * x * y ≥ 0
end

section
open Real Nat BigOperators
axiom AR478 {p q r : ℝ} : p * q + q * r + r * p ≤ p ^ 2 + q ^ 2 + r ^ 2
end

section
open Real Nat BigOperators
axiom AR480 (a b : ℝ) (ha : 0 < a) (hb : 0 < b) : a + b ≥ 2 * Real.sqrt (a * b)
end

section
open Real Nat BigOperators
axiom AB39 (x_1 x_2 : ℝ) (hx_1 : 0 < x_1) (hx_2 : 0 < x_2) : x_1 + x_2 ≥ 2 * Real.sqrt (x_1 * x_2)
end

section
open Real Nat BigOperators
axiom AR483 : ∀ x y z : ℝ, x * y + y * z + z * x ≤ x ^ 2 + y ^ 2 + z ^ 2
end

section
open Real Nat BigOperators
axiom AR486 (a b c: ℝ) : abs a + abs b + abs c + abs (a + b + c) ≥ abs (a + b) + abs (b + c) + abs (a + c)
end

section
open Real Nat BigOperators
axiom AB858 (a b c : ℝ) : |a + b| + |b + c| + |c + a| ≤ |a| + |b| + |c| + |a + b + c|
end

section
open Real Nat BigOperators
axiom AR499 (p q θ α β : ℝ) (hp : p = Real.cos (θ - α)) (hq : q = Real.sin (θ + β)) : p^2 + q^2 - 2 * p * q * Real.sin (α + β) = Real.cos (α + β)^2
end

section
open Real Nat BigOperators
axiom AB314 (p q α β θ : ℝ) (hp : cos (θ - α) = p) (hq : sin (θ + β) = q) : p^2 + q^2 - 2 * p * q * sin (α + β) = cos (α + β)^2
end

section
open Real Nat BigOperators
axiom AR503 (m n : ℕ) (h : Nat.Coprime m n) : φ m * φ n = φ (m * n)
end

section
open Real Nat BigOperators
axiom AB342 {m n : ℕ} (hmn : Nat.Coprime m n) :
    Nat.totient (m * n) = Nat.totient m * Nat.totient n
end

section
open Real Nat BigOperators
axiom AR516 (z w : ℂ) : ‖z + w‖ ≤ ‖z‖ + ‖w‖
end

section
open Real Nat BigOperators
axiom AR525 (x y z : ℝ) (hx : x > 0) (hy : y > 0) (hz : z > 0) (habc : x*y*z = 1) : (x + 1) * (y + 1) * (z + 1) ≥ 2 * (1 + (x / z)^(1/3) + (y / x)^(1/3) + (z / y)^(1/3))
end

section
open Real Nat BigOperators
axiom AB401 (x y z : ℝ) (hx : 0 < x) (hy : 0 < y) (hz : 0 < z) (habc : x * y * z = 1) : (1 + x) * (1 + y) * (1 + z) ≥ 2 * (1 + (y / x)^(1 / 3) + (z / y)^(1 / 3) + (x / z)^(1 / 3))
end

section
open Real Nat BigOperators
axiom AR526 (n : ℕ) : ∃ m : ℕ, (m % 2 ^ n = 0 ∧ (∀ i ∈ Nat.digits 10 m, i = 1 ∨ i = 2))
end

section
open Real Nat BigOperators
axiom AB302 (n : ℕ) : ∃ m, (m % 2 ^ n = 0 ∧ (∀ i ∈ Nat.digits 10 m, i = 1 ∨ i = 2))
end

section
open Real Nat BigOperators
axiom AR527 : ∀ a : ℝ, (cos a) ^ 2 = (1 + cos (2 * a)) / 2
end

section
open Real Nat BigOperators
axiom AR532 (a b c : ℝ) : a^4 + a^4 + b^4 + c^4 ≥ 4 * a^2 * b * c
end

section
open Real Nat BigOperators
axiom AR536 (a b c d : ℝ) : Real.sqrt ((a^2 + b^2) * (c^2 + d^2)) ≥ a * d + b * c
end

section
open Real Nat BigOperators
axiom AR548 : ∀ x y : ℝ, 4 * (x ^ 2 + x * y + y ^ 2) ≥ 3 * (x + y) ^ 2
end

section
open Real Nat BigOperators
axiom AR562 (a b : ℝ) : (a + b) ^ 2 = a ^ 2 + b ^ 2 + 2 * a * b
end

section
open Real Nat BigOperators
axiom AB693 (a b : ℝ) : (a + b) ^ 2 = a ^ 2 + 2 * a * b + b ^ 2
end

section
open Real Nat BigOperators
axiom AR563 (a b : ℤ) : a^4 + 4 * b^4 = (a^2 + 2 * b^2 - 2 * a * b) * (a^2 + 2 * b^2 + 2 * a * b)
end

section
open Real Nat BigOperators
axiom AB455 (x y : ℤ) : x^4 + 4*y^4 = (x^2 + 2*y^2 + 2*x*y) * (x^2 + 2*y^2 - 2*x*y)
end

section
open Real Nat BigOperators
axiom AR567 (x y z : ℤ) : (x + y) * (y + z) * (z + x) = (x + y + z) * (x*y + y*z + z*x) - x*y*z
end

section
open Real Nat BigOperators
axiom AB553 (a b c : ℤ) : (a + b) * (b + c) * (c + a) = (a + b + c) * (a * b + b * c + c * a) - a * b * c
end

section
open Real Nat BigOperators
axiom AR585 (a : ℝ) :
  a^4 - a^3 - a + 1 ≥ 0
end

section
open Real Nat BigOperators
axiom AB660 (x:ℝ) : (x - 1) ^ 2 * (x ^ 2 + x + 1) ≥ 0
end

section
open Real Nat BigOperators
axiom AR590 (a b c d : ℂ) (h : a + b + c + d = 0) : a^3 + b^3 + c^3 + d^3 = 3 * (a * b * c + a * b * d + b * c * d + a * c * d)
end

section
open Real Nat BigOperators
axiom AB868 : ∀ a b c d : ℝ, a + b + c + d = 0 → a^3 + b^3 + c^3 + d^3 = 3 * (a * b * c + b * c * d + c * d * a + d * a * b)
end

section
open Real Nat BigOperators
axiom AR592 (a b : ℝ) (hab : a ≥ 0 ∧ b ≥ 0) : a^2 + a*b + b^2 ≥ 3/4 * (a + b)^2
end

section
open Real Nat BigOperators
axiom AR619 (a b c : ℝ)
    (ha : 0 < a)
    (hb : 0 < b)
    (hc : 0 < c) :
    3 / (1 / (1 + a) + 1 / (1 + b) + 1 / (1 + c)) ≥
    1 + 3 / (1 / a + 1 / b + 1 / c)
end

section
open Real Nat BigOperators
axiom AB887 (a b c : ℝ) (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) : (1 / (1 / (1 + a) + 1 / (1 + b) + 1 / (1 + c)) - 1 / (1 / a + 1 / b + 1 / c)) ≥ 1 / 3
end

section
open Real
axiom AR694 : ∫ x in (0)..1, x ^ 4 * (1 - x) ^ 4 / (1 + x ^ 2) = 22 / 7 - π
end

section

axiom AP68 : 22/7 - Real.pi = ∫ x in (0)..1, x^4 * (1 - x)^4 / (1 + x^2)
end

section
open Real Nat BigOperators
axiom AR750 : 5^999999 % 7 = 6
end

section
open BigOperators Real Nat Topology Rat
axiom AH204 :
  (5^999999) % 7 = 6
end

section
open BigOperators Real Nat Topology Rat
axiom AV44 : 5 ^ 999999 % 7 = 6
end

section
open Real Nat BigOperators
axiom AR899 {n r : ℕ} (hn : n > 0) (hr : r ≤ n - 1) :
    Nat.choose (n - 1) r + Nat.choose (n - 1) (r + 1) = Nat.choose n (r + 1)
end

section
open BigOperators Real Nat Topology Rat
axiom AH482 (n k : ℕ) (h₀ : 0 < n ∧ 0 < k) (h₁ : k ≤ n) :
  Nat.choose n k = Nat.choose (n - 1) k + Nat.choose (n - 1) (k - 1)
end

section
open BigOperators Real Nat Topology Rat
axiom AM150 (n k : ℕ) (h₀ : 0 < n ∧ 0 < k) (h₁ : k ≤ n) :
  Nat.choose n k = Nat.choose (n - 1) k + Nat.choose (n - 1) (k - 1)
end

section
open BigOperators Real Nat Topology Rat
axiom AV394 (n k : ℕ) (h₀ : 0 < n ∧ 0 < k) (h₁ : k ≤ n) :
  Nat.choose n k = Nat.choose (n - 1) k + Nat.choose (n - 1) (k - 1)
end

section
open Real Nat BigOperators
axiom AR915 (x : ℝ) : x ^ 4 - x ^ 3 - x + 1 ≥ 0
end

section
open Real Nat BigOperators
axiom AR956 (p : ℕ) (hp : Nat.Prime p) (h : 5 < p) :
    ¬∃ x, x^4 = p - 4
end

section
open Real Nat BigOperators
axiom AB1651 (p : ℕ) [hp : Fact (Nat.Prime p)] (h : p > 5) :
    ¬∃ x, x ^ 4 = p - 4
end

section
open Real Set
open scoped Real
axiom AR960 : cos (π / 7) + cos (3 * π / 7) + cos (5 * π / 7) + cos (7 * π / 7) = -1 / 2
end

section
open BigOperators Real Nat Topology Rat
axiom AH81 :
  Real.cos (π / 7) - Real.cos (2 * π / 7) + Real.cos (3 * π / 7) = 1 / 2
end

section
open BigOperators Real Nat Topology Rat
axiom AV24 : Real.cos (Real.pi / 7) - Real.cos (2 * Real.pi / 7) + Real.cos (3 * Real.pi / 7) = 1 / 2
end

section
open Real Set
open scoped Real
axiom AB1034 : cos (π / 7) + cos (3 * π / 7) + cos (5 * π / 7) = 1 / 2
end

section
open Real Nat BigOperators
axiom AR963 : (129^34 + 96^38) % 11 = 9
end

section
open BigOperators Real Nat Topology Rat
axiom AH233 :
  (129^34 + 96^38) % 11 = 9
end

section
open BigOperators Real Nat Topology Rat
axiom AV70 : (129 ^ 34 + 96 ^ 38) % 11 = 9
end

section
open Real Set
open scoped Real
axiom AR965 : cos (π/7) + cos (3*π/7) + cos (5*π/7) + cos (7*π/7) = -1/2
end

section
open Real Set
open scoped BigOperators
axiom AR1064 (r : ℝ) :
  ∫ x in (0)..(π/2), 1 / (1 + tan x ^ r) = π/4
end

section

axiom AJ0 : ∫ x in Set.Ioo 0 (Real.pi / 2), 1 / (1 + (Real.tan x) ^ (Real.sqrt 2)) = (Real.pi/4)
end

section
open Real Set
open scoped BigOperators
axiom AB1255 : ∫ x in (0)..(π/2), 1 / (1 + tan x ^ sqrt 2) = π / 4
end

section
open Real Nat BigOperators
axiom AR1079 : {f : Fin 5 → Fin 5 | f.Injective ∧ ∀ i, f i ≠ i}.ncard = 44
end

section
open Real Nat BigOperators
axiom AB1579 : Set.ncard {x : Fin 5 → Fin 5 | x.Injective ∧ ∀ i, x i ≠ i} = 44
end

section
open BigOperators Real Nat Topology Rat
axiom AR1364 (x y : ℝ) :
  x^2 + 2 * x * y + y^2 ≥ 0
end

section
open BigOperators Real Nat Topology Rat
axiom AR1389 {a b x y z : ℝ} 
    (h1 : x + y + z = a)
    (h2 : x^2 + y^2 + z^2 = b^2)
    (h3 : x * y = z^2)
    (pos_x : x > 0)
    (pos_y : y > 0)
    (pos_z : z > 0)
    (distinct : x ≠ y ∧ y ≠ z ∧ x ≠ z) :
    3 * b^2 > a^2 ∧ a^2 > b^2 ∧ a > 0
end

section
open BigOperators Real Nat Topology Rat
axiom AH322 (x y z a b : ℝ) (h₀ : 0 < x ∧ 0 < y ∧ 0 < z) (h₁ : x ≠ y) (h₂ : y ≠ z)
  (h₃ : z ≠ x) (h₄ : x + y + z = a) (h₅ : x ^ 2 + y ^ 2 + z ^ 2 = b ^ 2) (h₆ : x * y = z ^ 2) :
  0 < a ∧ b ^ 2 < a ^ 2 ∧ a ^ 2 < 3 * b ^ 2
end

section
open BigOperators Real Nat Topology Rat
axiom AM194 (x y z a b : ℝ) (h₀ : 0 < x ∧ 0 < y ∧ 0 < z) (h₁ : x ≠ y) (h₂ : y ≠ z)
  (h₃ : z ≠ x) (h₄ : x + y + z = a) (h₅ : x ^ 2 + y ^ 2 + z ^ 2 = b ^ 2) (h₆ : x * y = z ^ 2) :
  0 < a ∧ b ^ 2 < a ^ 2 ∧ a ^ 2 < 3 * b ^ 2
end

section
open BigOperators Real Nat Topology Rat
axiom AV438 (x y z a b : ℝ) (h₀ : 0 < x ∧ 0 < y ∧ 0 < z) (h₁ : x ≠ y) (h₂ : y ≠ z)
  (h₃ : z ≠ x) (h₄ : x + y + z = a) (h₅ : x ^ 2 + y ^ 2 + z ^ 2 = b ^ 2) (h₆ : x * y = z ^ 2) :
  0 < a ∧ b ^ 2 < a ^ 2 ∧ a ^ 2 < 3 * b ^ 2
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer0 : ((auditType% AR4) = (auditType% AB140)) := by
  rfl
#print axioms transfer0
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer1 : auditType% AR11 := by
  intro v0 v1
  try (casesm* _ ∧ _)
  have h := @AH274 v1 v0
  linear_combination h
#print axioms transfer1
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer2 : auditType% AR11 := by
  intro v0 v1
  try (casesm* _ ∧ _)
  have h := @AM144 v1 v0
  linear_combination h
#print axioms transfer2
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer3 : auditType% AR11 := by
  intro v0 v1
  try (casesm* _ ∧ _)
  have h := @AV388 v1 v0
  linear_combination h
#print axioms transfer3
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer4 : auditType% AR15 := by
  intro x y
  have h := AD18 (y-x) (-x)
  rw [sub_neg_eq_add,sub_add_cancel,abs_neg,abs_sub_comm y x] at h
  linarith only [h]
#print axioms transfer4
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer5 : auditType% AR15 := by
  intro x y
  have h := (abs_le.mp (AN58 (y:ℂ) (x:ℂ))).2
  simp only [← Complex.ofReal_sub, Complex.norm_real,Real.norm_eq_abs] at h
  simpa only [abs_sub_comm y x] using h
#print axioms transfer5
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer6 : auditType% AB243 := by
  intro a b c _ _ _
  convert AR19 c a b using 1 <;> ring
#print axioms transfer6
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer7 : auditType% AR29 := by
  intro v0
  try (casesm* _ ∧ _)
  have h := @AB247 v0
  linear_combination (9/1 : ℝ) * h
#print axioms transfer7
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer8 : auditType% AR32 := by
  intro v0 v1
  try (casesm* _ ∧ _)
  have h := @AD60 v0 v1
  linear_combination (4/1 : ℝ) * h
#print axioms transfer8
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer9 : auditType% AR32 := by
  intro v0 v1
  try (casesm* _ ∧ _)
  have h := @AB410 v0 v1
  linear_combination (2/1 : ℝ) * h
#print axioms transfer9
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer10 : auditType% AR43 := by
  intro a b c
  exact AB291 (a/(a+2*b)) (b/(b+2*c)) (c/(c+2*a))
#print axioms transfer10
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer11 : auditType% AR55 := by
  intro a b c d _ _ _ _
  convert (@AB207 a b c d).1 using 1 <;> ring
#print axioms transfer11
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer12 : auditType% AR55 := by
  intro v0 v1 v2 v3 v4 v5 v6 v7
  try (casesm* _ ∧ _)
  have h := @AD394 v0 v1 v2 v3
  linear_combination h
#print axioms transfer12
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer13 : auditType% AB303 := by
  intro a b c d
  have h := (AR62 a c d b).mpr (by nlinarith only [sq_nonneg (a*b-d*c)])
  convert h using 1 <;> ring
#print axioms transfer13
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer14 : auditType% AR73 := by
  intro a b c _
  simpa only [mul_comm c a] using AB165 a b c
#print axioms transfer14
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer15 : ((auditType% AR92) = (auditType% AB862)) := by
  rfl
#print axioms transfer15
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer16 : ((auditType% AR101) = (auditType% AB46)) := by
  rfl
#print axioms transfer16
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer17 : auditType% AR105 := by
  intro v0 v1
  try (casesm* _ ∧ _)
  have h := @AB183 v0 v1
  linear_combination h
#print axioms transfer17
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer18 : ((auditType% AR133) = (auditType% AH18)) := by
  rfl
#print axioms transfer18
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer19 : ((auditType% AR133) = (auditType% AV124)) := by
  rfl
#print axioms transfer19
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer20 : ((auditType% AR133) = (auditType% AB91)) := by
  rfl
#print axioms transfer20
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer21 : ((auditType% AR133) = (auditType% AB202)) := by
  rfl
#print axioms transfer21
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer22 : ((auditType% AR133) = (auditType% AB440)) := by
  rfl
#print axioms transfer22
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer23 : auditType% AR137 := by
  intro v0 v1 v2 v3 v4 v5
  try (casesm* _ ∧ _)
  have h := @AB493 v0 v1 v2
  linear_combination h
#print axioms transfer23
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer24 : auditType% AB291 := by
  intro a b c
  exact (AR148 a b c).1
#print axioms transfer24
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer25 : auditType% AB165 := by
  intro a b c
  linear_combination AR158 a b c a
#print axioms transfer25
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer26 : auditType% AR159 := by
  intro a b _
  by_cases A : a=0
  · simp [A]
  by_cases B : b=0
  · simp [B]
  have h := AB108 |a| |b| (abs_pos.mpr A) (abs_pos.mpr B)
  rw [← add_div]
  simpa only [add_comm,add_assoc,add_left_comm] using h
#print axioms transfer26
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer27 : auditType% AR174 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have h := @AB118 v0 v1
  linear_combination (2/3 : ℝ) * h
#print axioms transfer27
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer28 : auditType% AR200 := by
  intro x y z hx hy hz
  have H := AB135 (x+y) (y+z) (z+x) 0 (by linarith) (by linarith) (by linarith) (by norm_num)
  convert H using 1 <;> ring
#print axioms transfer28
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer29 : auditType% AR203 := by
  intro v0
  try (casesm* _ ∧ _)
  have h := @AB930 v0
  linear_combination h
#print axioms transfer29
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer30 : auditType% AR211 := by
  intro v0 v1 v2 v3 v4 v5
  try (casesm* _ ∧ _)
  have h := @AB137 v0 v1 v2
  linear_combination (1/6 : ℝ) * h
#print axioms transfer30
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer31 : auditType% AR219 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have h := @AB180 v0 v1 v2
  linear_combination h
#print axioms transfer31
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer32 : auditType% AR220 := by
  intro x y z
  have h := AB291 (x/y) (y/z) (z/x)
  simp only [div_pow] at h
  linear_combination h
#print axioms transfer32
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer33 : auditType% AR233 := by
  intro v0
  try (casesm* _ ∧ _)
  have h := @AH29 v0
  linear_combination h
#print axioms transfer33
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer34 : auditType% AR233 := by
  intro v0
  try (casesm* _ ∧ _)
  have h := @AV47 v0
  linear_combination h
#print axioms transfer34
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer35 : auditType% AR244 := by
  intro v0 v1 v2 v3 v4 v5
  try (casesm* _ ∧ _)
  have h := @AB16 v0 v1 v2 (by first | assumption | (constructor <;> assumption) | (repeat' constructor <;> first | assumption | linarith) | linarith) (by first | assumption | (constructor <;> assumption) | (repeat' constructor <;> first | assumption | linarith) | linarith) (by first | assumption | (constructor <;> assumption) | (repeat' constructor <;> first | assumption | linarith) | linarith)
  linear_combination (1/2 : ℝ) * h
#print axioms transfer35
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer36 : auditType% AR267 := by
  intro a b c h h1 h2 h3
  have H := AH82 a b c h h1 h3 h2
  linear_combination H
#print axioms transfer36
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer37 : auditType% AR267 := by
  intro a b c h h1 h2 h3
  have H := AV198 a b c h h1 h3 h2
  linear_combination H
#print axioms transfer37
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer38 : auditType% AR267 := by
  intro a b c h h1 h2 h3
  linear_combination @AB162 a b c h h1 h2 h3
#print axioms transfer38
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer39 : auditType% AR279 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have h := @AB137 v0 v1 v2
  linear_combination (1/24 : ℝ) * h
#print axioms transfer39
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer40 : auditType% AR283 := by
  intro v0 v1
  try (casesm* _ ∧ _)
  have h := @AB816 v0 v1
  linear_combination (1/2 : ℝ) * h
#print axioms transfer40
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer41 : auditType% AR289 := by
  intro a b c
  constructor
  · intro _
    simpa only [mul_comm c a] using AB165 a b c
  · intro _
    positivity
#print axioms transfer41
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer42 : auditType% AR295 := by
  intro v0 v1
  try (casesm* _ ∧ _)
  have h := @AB118 v0 v1
  linear_combination h
#print axioms transfer42
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer43 : auditType% AR309 := by
  intro a b c ha hb hc h
  simpa only [add_comm,add_assoc,add_left_comm] using AB619 a b c ha hb hc h
#print axioms transfer43
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer44 : auditType% AD394 := by
  intro a b x y
  have H := AR315 a b 0 x y 0
  simp only [mul_zero,zero_mul,add_zero,sub_zero,zero_sub,zero_pow (by decide : 2 ≠ 0)] at H
  nlinarith only [H,sq_nonneg (a*y-b*x)]
#print axioms transfer44
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer45 : auditType% AB1193 := by
  intro a b x y
  have h := AR315 a b 0 x y 0
  simp at h
  linear_combination -h
#print axioms transfer45
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer46 : auditType% AR316 := by
  intro v0 v1
  try (casesm* _ ∧ _)
  have h := @AB140 v0 v1
  linear_combination h
#print axioms transfer46
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer47 : auditType% AR318 := by
  intro x
  convert AB555 x using 1 <;> ring
#print axioms transfer47
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer48 : auditType% AN137 := by
  intro G inst H K hn kn
  exact @AR320 G inst H K hn kn
#print axioms transfer48
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer49 : auditType% AR324 := by
  intro a b c _ _ _
  exact AB145 a b c
#print axioms transfer49
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer50 : auditType% AR331 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have h := @AB304 v0 v1 v2
  linear_combination h
#print axioms transfer50
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer51 : auditType% AR333 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have h := @AB165 v0 v1 v2
  linear_combination h
#print axioms transfer51
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer52 : ((auditType% AR344) = (auditType% AB520)) := by
  rfl
#print axioms transfer52
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer53 : auditType% AR348 := by
  intro a b c d ha hb hc
  simpa only [mul_zero,add_zero] using AH7 a b c d 0 0 0 (by simpa using ha) (by simpa using hb) (by simpa using hc)
#print axioms transfer53
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer54 : auditType% AR348 := by
  intro a b c d ha hb hc
  simpa only [mul_zero,add_zero] using AV234 a b c d 0 0 0 (by simpa using ha) (by simpa using hb) (by simpa using hc)
#print axioms transfer54
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer55 : auditType% AR355 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have h := @AH274 v1 v0
  linear_combination (1/18 : ℝ) * h
#print axioms transfer55
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer56 : auditType% AR355 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have h := @AM144 v1 v0
  linear_combination (1/18 : ℝ) * h
#print axioms transfer56
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer57 : auditType% AR355 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have h := @AV388 v1 v0
  linear_combination (1/18 : ℝ) * h
#print axioms transfer57
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer58 : auditType% AR357 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have h := @AB137 v0 v1 v2
  linear_combination (1/24 : ℝ) * h
#print axioms transfer58
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer59 : auditType% AR366 := by
  intro a b c
  convert (AB862 a b c).symm using 1 <;> ring
#print axioms transfer59
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer60 : ((auditType% AR377) = (auditType% AB636)) := by
  rfl
#print axioms transfer60
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer61 : auditType% AB301 := by
  intro a b c ha hb hc
  linear_combination (1/2:ℝ) * AR382 a c b ha.le hc.le hb.le
#print axioms transfer61
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer62 : auditType% AR401 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have h := @AB114 v0 v1 v2
  linear_combination h
#print axioms transfer62
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer63 : auditType% AB108 := by
  intro a b ha hb
  convert AR404 a b ha.le hb.le using 1 <;> ring
#print axioms transfer63
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer64 : auditType% AR424 := by
  intro a b c
  simpa only [mul_comm c a] using AB165 a b c
#print axioms transfer64
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer65 : auditType% AR427 := by
  intro x y z h hx hy hz
  exact AB986 x y z hx hy hz h
#print axioms transfer65
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer66 : ((auditType% AR447) = (auditType% AB297)) := by
  rfl
#print axioms transfer66
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer67 : auditType% AR457 := by
  intro a b c ha hb hc h s
  have H := AB150 a b c ha hb hc h s
  rw [h]
  norm_num
  linarith only [H]
#print axioms transfer67
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer68 : auditType% AR460 := by
  intro a r hr hr1
  exact AB215 a r (by simpa only [abs_of_pos hr] using hr1)
#print axioms transfer68
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer69 : auditType% AR462 := by
  intro a b c
  convert AB485 a b c using 1 <;> ring
#print axioms transfer69
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer70 : auditType% AR465 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have h := @AB100 v0 v1 v2
  linear_combination h
#print axioms transfer70
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer71 : ((auditType% AR471) = (auditType% AB371)) := by
  rfl
#print axioms transfer71
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer72 : auditType% AR477 := by
  intro v0 v1
  try (casesm* _ ∧ _)
  have h := @AB140 v0 v1
  linear_combination h
#print axioms transfer72
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer73 : auditType% AR478 := by
  intro a b c
  simpa only [mul_comm c a] using AB165 a b c
#print axioms transfer73
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer74 : ((auditType% AR480) = (auditType% AB39)) := by
  rfl
#print axioms transfer74
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer75 : auditType% AR483 := by
  intro a b c
  simpa only [mul_comm c a] using AB165 a b c
#print axioms transfer75
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer76 : auditType% AR486 := by
  intro a b c
  simpa only [add_comm c a] using AB858 a b c
#print axioms transfer76
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer77 : auditType% AR499 := by
  intro p q t a b hp hq
  exact AB314 p q a b t hp.symm hq.symm
#print axioms transfer77
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer78 : auditType% AR503 := by
  intro a b h
  exact (@AB342 a b h).symm
#print axioms transfer78
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer79 : auditType% AD18 := by
  intro x y
  have h := AR516 (x:ℂ) (-(y:ℂ))
  change ‖(x:ℂ)-(y:ℂ)‖ ≤ _ at h
  simpa only [← Complex.ofReal_sub,Complex.norm_real,Real.norm_eq_abs,norm_neg] using h
#print axioms transfer79
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer80 : auditType% AN58 := by
  intro x y
  apply abs_le.mpr
  constructor
  · have h := AR516 (y-x) x
    rw [sub_add_cancel,norm_sub_rev] at h
    linarith only [h]
  · have h := AR516 (x-y) y
    rw [sub_add_cancel] at h
    linarith only [h]
#print axioms transfer80
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer81 : auditType% AR525 := by
  intro a b c ha hb hc h
  convert AB401 a b c ha hb hc h using 1 <;> ring
#print axioms transfer81
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer82 : ((auditType% AR526) = (auditType% AB302)) := by
  rfl
#print axioms transfer82
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer83 : auditType% AR527 := by
  intro x
  convert AB555 x using 1 <;> ring
#print axioms transfer83
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer84 : auditType% AB243 := by
  intro a b c _ _ _
  exact AR532 a b c
#print axioms transfer84
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer85 : auditType% AR536 := by
  intro a b c d
  have h := AD394 a b d c
  rw [add_comm (d^2) (c^2)] at h
  exact Real.le_sqrt_of_sq_le h
#print axioms transfer85
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer86 : auditType% AR548 := by
  intro v0 v1
  try (casesm* _ ∧ _)
  have h := @AB140 v0 v1
  linear_combination h
#print axioms transfer86
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer87 : auditType% AR562 := by
  intro a b
  convert AB693 a b using 1 <;> ring
#print axioms transfer87
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer88 : auditType% AR563 := by
  intro x y
  simpa only [mul_comm (_ + _) (_ - _)] using AB455 x y
#print axioms transfer88
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer89 : ((auditType% AR567) = (auditType% AB553)) := by
  rfl
#print axioms transfer89
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer90 : auditType% AR585 := by
  intro v0
  try (casesm* _ ∧ _)
  have h := @AB660 v0
  linear_combination h
#print axioms transfer90
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer91 : auditType% AB868 := by
  intro a b c d h
  have H := AR590 (a:ℂ) b c d (by exact_mod_cast h)
  have J : a^3+b^3+c^3+d^3=3*(a*b*c+a*b*d+b*c*d+a*c*d) := by exact_mod_cast H
  linear_combination J
#print axioms transfer91
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer92 : auditType% AR592 := by
  intro v0 v1 v2
  try (casesm* _ ∧ _)
  have h := @AB118 v0 v1
  linear_combination (1/3 : ℝ) * h
#print axioms transfer92
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer93 : auditType% AR619 := by
  intro a b c ha hb hc
  linear_combination 3 * AB887 a b c ha hb hc
#print axioms transfer93
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer94 : auditType% AR694 := by
  exact AP68.symm
#print axioms transfer94
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer95 : ((auditType% AR750) = (auditType% AH204)) := by
  rfl
#print axioms transfer95
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer96 : ((auditType% AR750) = (auditType% AV44)) := by
  rfl
#print axioms transfer96
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer97 : auditType% AR899 := by
  intro n r hn hr
  have h := AH482 n (r+1) ⟨hn,by omega⟩ (by omega)
  simpa only [Nat.add_sub_cancel,add_comm ((n-1).choose r)] using h.symm
#print axioms transfer97
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer98 : auditType% AR899 := by
  intro n r hn hr
  have h := AM150 n (r+1) ⟨hn,by omega⟩ (by omega)
  simpa only [Nat.add_sub_cancel,add_comm ((n-1).choose r)] using h.symm
#print axioms transfer98
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer99 : auditType% AR899 := by
  intro n r hn hr
  have h := AV394 n (r+1) ⟨hn,by omega⟩ (by omega)
  simpa only [Nat.add_sub_cancel,add_comm ((n-1).choose r)] using h.symm
#print axioms transfer99
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer100 : auditType% AR915 := by
  intro v0
  try (casesm* _ ∧ _)
  have h := @AB660 v0
  linear_combination h
#print axioms transfer100
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer101 : auditType% AR956 := by
  intro p hp h
  exact @AB1651 p ⟨hp⟩ h
#print axioms transfer101
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer102 : auditType% AR960 := by
  have hc : Real.cos (5*Real.pi/7) = -Real.cos (2*Real.pi/7) := by
    rw [show 5*Real.pi/7 = Real.pi-(2*Real.pi/7) by ring, Real.cos_pi_sub]
  rw [hc, show 7 * Real.pi / 7 = Real.pi by ring, Real.cos_pi]
  linarith only [AH81]
#print axioms transfer102
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer103 : auditType% AR960 := by
  have hc : Real.cos (5*Real.pi/7) = -Real.cos (2*Real.pi/7) := by
    rw [show 5*Real.pi/7 = Real.pi-(2*Real.pi/7) by ring, Real.cos_pi_sub]
  rw [hc, show 7 * Real.pi / 7 = Real.pi by ring, Real.cos_pi]
  linarith only [AV24]
#print axioms transfer103
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer104 : auditType% AR960 := by
  have h := AB1034
  rw [show 7 * Real.pi / 7 = Real.pi by ring, Real.cos_pi]
  linarith only [h]
#print axioms transfer104
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer105 : ((auditType% AR963) = (auditType% AH233)) := by
  rfl
#print axioms transfer105
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer106 : ((auditType% AR963) = (auditType% AV70)) := by
  rfl
#print axioms transfer106
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer107 : auditType% AR965 := by
  have hc : Real.cos (5*Real.pi/7) = -Real.cos (2*Real.pi/7) := by
    rw [show 5*Real.pi/7 = Real.pi-(2*Real.pi/7) by ring, Real.cos_pi_sub]
  rw [hc, show 7 * Real.pi / 7 = Real.pi by ring, Real.cos_pi]
  linarith only [AH81]
#print axioms transfer107
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer108 : auditType% AR965 := by
  have hc : Real.cos (5*Real.pi/7) = -Real.cos (2*Real.pi/7) := by
    rw [show 5*Real.pi/7 = Real.pi-(2*Real.pi/7) by ring, Real.cos_pi_sub]
  rw [hc, show 7 * Real.pi / 7 = Real.pi by ring, Real.cos_pi]
  linarith only [AV24]
#print axioms transfer108
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer109 : auditType% AR965 := by
  have h := AB1034
  rw [show 7 * Real.pi / 7 = Real.pi by ring, Real.cos_pi]
  linarith only [h]
#print axioms transfer109
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer110 : auditType% AJ0 := by
  have h := AR1064 (Real.sqrt 2)
  rw [intervalIntegral.integral_of_le (by positivity : 0 ≤ Real.pi/2),MeasureTheory.integral_Ioc_eq_integral_Ioo] at h
  exact h
#print axioms transfer110
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer111 : auditType% AB1255 := by
  exact AR1064 (Real.sqrt 2)
#print axioms transfer111
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer112 : ((auditType% AR1079) = (auditType% AB1579)) := by
  rfl
#print axioms transfer112
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer113 : auditType% AR1364 := by
  intro v0 v1
  try (casesm* _ ∧ _)
  have h := @AD60 v0 v1
  linear_combination (2/1 : ℝ) * h
#print axioms transfer113
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer114 : auditType% AR1364 := by
  intro v0 v1
  try (casesm* _ ∧ _)
  have h := @AB410 v0 v1
  linear_combination h
#print axioms transfer114
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer115 : auditType% AR1389 := by
  intro a b x y z hs hq hg hx hy hz hd
  obtain ⟨u,v,w⟩ := AH322 x y z a b ⟨hx,hy,hz⟩ hd.1 hd.2.1 (Ne.symm hd.2.2) hs hq hg
  exact ⟨w,v,u⟩
#print axioms transfer115
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer116 : auditType% AR1389 := by
  intro a b x y z hs hq hg hx hy hz hd
  obtain ⟨u,v,w⟩ := AM194 x y z a b ⟨hx,hy,hz⟩ hd.1 hd.2.1 (Ne.symm hd.2.2) hs hq hg
  exact ⟨w,v,u⟩
#print axioms transfer116
end
section
open Real Nat BigOperators
set_option maxHeartbeats 450000 in
theorem transfer117 : auditType% AR1389 := by
  intro a b x y z hs hq hg hx hy hz hd
  obtain ⟨u,v,w⟩ := AV438 x y z a b ⟨hx,hy,hz⟩ hd.1 hd.2.1 (Ne.symm hd.2.2) hs hq hg
  exact ⟨w,v,u⟩
#print axioms transfer117
end
```

## Appendix C · Reused solution predicate and counterexamples

```lean
import Mathlib
import Lean
set_option linter.all false
set_option warn.sorry false
set_option maxHeartbeats 800000
set_option maxRecDepth 8192

section
open Real Nat BigOperators
axiom AR775 (x y : ℤ) :
    1 + x^2 * y = x^2 + 2 * x * y + 2 * x + y ↔
    (x, y) = (0, 1) ∨ (x, y) = (1, -1) ∨ (x, y) = (2, 9) ∨
    (x, y) = (3, 7) ∨ (x, y) = (-1, -1)
end

section
open Real Nat BigOperators
axiom AR1032 :
    {(x, y) : ℤ × ℤ | 1 + x^2 * y = x^2 + 2 * x * y + 2 * x + y} =
    {(0, 1), (2, -7), (3, 7), (-1, -1), (1, -1)}
end

section
open Real Nat BigOperators
axiom AR1053 : {(x, y) : ℤ × ℤ | 1 + x ^ 2 * y = x ^ 2 + 2 * x * y + 2 * x + y} = {(0, 1), (-1, -1), (3, -2)}
end

section
open Real Nat BigOperators
axiom AB1476 : {(x, y) : ℤ × ℤ | 1 + x ^ 2 * y = x ^ 2 + 2 * x * y + 2 * x + y} =
    {(0, 1), (1, -1), (2, -7), (3, 1), (-1, -1)}
end

section
open Lean Elab Meta
elab "auditType% " id:ident : term => do
  let c ← mkConstWithFreshMVarLevels id.getId
  inferType c
end

theorem refute775 : ¬ (auditType% AR775) := by
  intro h
  have t := (h 2 (-7)).mp (by norm_num)
  norm_num at t
theorem refute1053 : ¬ (auditType% AR1053) := by
  intro h
  have t : ((2,-7):ℤ×ℤ) ∈ {p : ℤ×ℤ | 1 + p.1^2 * p.2 = p.1^2 + 2*p.1*p.2 + 2*p.1 + p.2} := by norm_num
  change ((2,-7):ℤ×ℤ) ∈ {(x,y) : ℤ×ℤ | 1 + x^2*y = x^2+2*x*y+2*x+y} at t
  rw [h] at t
  norm_num at t
theorem refuteB1476 : ¬ (auditType% AB1476) := by
  intro h
  have t : ((3,7):ℤ×ℤ) ∈ {(x,y) : ℤ×ℤ | 1 + x^2*y = x^2+2*x*y+2*x+y} := by norm_num
  rw [h] at t
  norm_num at t
#print axioms refute775
#print axioms refute1053
#print axioms refuteB1476

section
open Lean Elab Meta
elab "solutionSet% " id:ident : term => do
  let c ← mkConstWithFreshMVarLevels id.getId
  let t ← inferType c
  unless t.isAppOfArity `Eq 3 do throwError "expected equality"
  return t.getAppArgs[1]!
end

theorem sameSet1032 : (solutionSet% AR1032) = (solutionSet% AB1476) := rfl
theorem sameSet1053 : (solutionSet% AR1053) = (solutionSet% AB1476) := rfl
#print axioms sameSet1032
#print axioms sameSet1053

section
open Lean Elab Meta
elab "solutionPred% " id:ident : term => do
  let c ← mkConstWithFreshMVarLevels id.getId
  forallTelescope (← inferType c) fun xs body => do
    unless body.isAppOfArity `Iff 2 do throwError "expected iff"
    mkLambdaFVars xs body.getAppArgs[0]!
end

theorem samePred775 : (solutionPred% AR775) =
    (fun x y : ℤ => (x,y) ∈ (solutionSet% AB1476)) := rfl
#print axioms samePred775
```

```lean
import Mathlib
import Lean
set_option linter.all false
set_option warn.sorry false
set_option maxHeartbeats 800000
set_option maxRecDepth 8192

section
open Lean Elab Meta
elab "auditType% " id:ident : term => do
  let c ← mkConstWithFreshMVarLevels id.getId
  inferType c
end

section
open BigOperators Real Nat Topology Rat
axiom AR1228 (a b c n : ℝ)
  (h₀ : 0 < a)
  (h₁ : ∀ x, ∀ y, y = a * x^2 + b * x + c ∧ x = 1 → y = 10)
  (h₂ : ∀ x, ∀ y, y = a * x^2 + b * x + c ∧ x = -2 → y = -3)
  (h₃ : ∀ x, ∀ y, y = a * x^2 + b * x + c ∧ x = 3 → y = n) :
  n = 298 / 9
end

theorem refute1228 : ¬ (auditType% AR1228) := by
  intro h
  have t := h 1 (16/3) (11/3) (86/3) (by norm_num)
    (by intro x y ⟨hy,hx⟩; rw [hy,hx]; norm_num)
    (by intro x y ⟨hy,hx⟩; rw [hy,hx]; norm_num)
    (by intro x y ⟨hy,hx⟩; rw [hy,hx]; norm_num)
  norm_num at t
#print axioms refute1228
```

Report body SHA-256 through the final Lean fence and its newline is `235e88adf3d7ef5f2a2dcb49583541882bbad47eb8ee18f4245611919abb7338`.
