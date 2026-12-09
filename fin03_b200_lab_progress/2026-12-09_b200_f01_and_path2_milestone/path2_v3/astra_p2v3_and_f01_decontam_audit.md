# Independent CPU audit of Path 2 v3 and F01 Phase 0

9 December 2026 · loud-tree-closes-fin-03

**Path 2 v3. Confirmation stays held.** All 12 submitted bundles passed two fresh Lean kernel admissions, proof-local support checks, and singleton removal controls. They represent 10 theorems in eight components. The 8,231 permitted modules have exclusive Path 2 dev component ownership. However, 64 of 427 roster rows attribute their source to the wrong challenge within that component. No arm reached the preregistered gate.

**F01. Module separation passes. Theorem-level decontamination fails.** The 84,887 training-corpus allowlist entries have zero intersection with the recomputed forbidden OAI source set. At least **17 of the 427 pilot propositions** nevertheless appear in F01 CPT and SFT training data. Two are certified pilot theorems, and actual F01 training proofs independently solve both. All 23 Protocol v17 registry files match their pinned bytes.

## Part A · Ownership and accounting

I joined every owner-plan challenge to its repository-relative JSON path, family and component. For each challenge I traversed both the challenge and solution roots. I ran Lean 4.34.1's Lake header parser, `Lean.parseImports'`, on all **191,856** repository Lean files and resolved the alternate `HodgeConjecture` source root from the lakefile. The tracked file set and all 191,856 Git blob hashes match commit `231fff3d84657fd4e36282e32c099d048bbe6b68`. I separately joined the published inventory's 427 closures to the owner plan after verifying its canonical SHA-256 `48b2f0e4a61f00cc7cb83e6c8a0eb9f3479cf4f3ce8cfa99cbf8f1688bef6d9f`. The two graphs reach 175,441 and 175,170 unique local sources respectively. The live graph adds files for five challenges, including 257 Hodge helper sources and a Unicode-named module.

| Check | Independent result |
|---|---|
| Allowlist ownership | 8,231 unique modules in 26 dev components. Every module belongs to exactly its assigned component on both graphs. The allowlist selects 8,231 of the 10,187 exclusive dev OAI modules. |
| Roster ownership | 427 unique targets, 427 distinct stored canonical hashes, 252 source modules, 24 components. All 427 source paths match their module names and occur on their assigned component's allowlist. |
| Protected module intersections | Zero for the allowlist and for roster sources against each of Train-A, Train-B, development, public test, sealed test, EV3, ElementaryPositivity, unknown ownership, and all 27 confirmation components. |
| Challenge attribution | 363 of 427 sources occur in the named challenge's closure. The other 64 rows cover 31 modules in sibling challenges. The labels are AtomicGaussian (25), SKFullSupport (23), BalancedRyser (12), and DimensionTenPair (4). Both graphs agree. |
| Train-A text deduplication | All 427 exact text and canonical hashes recompute. Zero intersections with the 79,850-entry v17 Train-A canonical index. The index normalizes text and retains binder names. Part B tests actual propositions. |
| Prior confirmation exposure | The historical raw dev harvest intersects exactly the four declared retired confirmation components. The pinned inventory gives 7,672 rows in 1,036 modules. The live graph gives 7,686 rows in 1,042 modules. Both identify the same four components. The other 23 have zero matches in that harvest. All 27 have zero v3 allowlist, roster or ledger target exposure. This establishes artifact-level separation. Historical process reads would require access logs. |

The pilot summary matches the supplied SHA-256 `3edd898e9b1721a0b6910fa223042663843cff71d2bb0d8f6146e42f0762f981`. The ledger contains exactly 1,555 unique arm–target records. Baseline coverage is 427/427, with **49 solved, 2 wall timeouts and 376 completed misses**. Each arm ran exactly once on those same 376 targets. All reported certified rows, ranking entries, winning singleton identities, summary entries and bundle content IDs agree, with zero missing or orphan bundles.

| Arm | Search misses | Budget exhausted | Search infra | Raw positives | Certified types | Components | Certification rejections |
|---|---:|---:|---:|---:|---:|---:|---|
| G1-FP8-s42 | 341 | 5 | 21 | 9 | 7 | 6 | 2 still solved after removal |
| BM25-SYM | 352 | 1 | 15 | 8 | 4 | 3 | 3 first-replay and 1 second-replay timeouts |
| G0-FROZEN | 367 | 1 | 7 | 1 | 1 | 1 | 0 |

All 43 arm search infrastructure errors were wall timeouts. BM25's four additional certification timeouts belong to the eight raw positives and are outside the 15 search timeouts. The three-per-component cap changes none of the counts. The gate requires 30 distinct certified types in 12 independently owned components, zero baseline and arm infrastructure errors, within one configuration. The best individual result was 7 in 6 with 21 arm errors. Pooling yields only 10 in 8 and is outside the gate definition.

## Formal certificates

The release binary reports Lean 4.34.1, commit `5045d0056413266e57c625dcd7c365b10e377c52`. The actual Mathlib `Mathlib/Data/Fin/Tuple/Basic.olean` SHA-256 is `3401cd026447514de8b674e9fde2d1f5d88e50a78ea7a763f398ad923f4bfbb2`. I used the pinned cache and standalone Mathlib inputs. Each positive process independently elaborated the roster type, checked the theorem at the byte-identical bundle type, checked definitional equality, and collected axioms from the admitted theorem. Proof-local inspection walked the value and newly created helper bodies only. The actual support appears for all 12. All 24 admissions had exactly `Classical.choice`, `Quot.sound` and `propext`, with zero `sorryAx`. The two serialized proof-and-helper outputs for each bundle were byte-identical. All 10 distinct certified propositions also passed a Lean definitional equality check against the corresponding source declaration headers.

| Roster challenge | Certified theorem | Certified arm(s) | Proof-local premise |
|---|---|---|---|
| AtomicGaussian | `atom_phase_norm` | G1-FP8-s42 | `Complex.norm_exp` |
| AtomicGaussian | `phase_norm` | G1-FP8-s42 | `Complex.norm_exp` |
| BernoulliNonflatInSeven | `eq_zero_of_abs_lt` | BM25-SYM, G1-FP8-s42 | `eq_of_abs_sub_lt_all` |
| FalconerAllDimensions | `sqrt_dimension_le` | G1-FP8-s42 | `Real.sqrt_le_left` |
| HeilbronnTriangle | `abs_sum_three_le` | BM25-SYM | `Fin.sum_univ_three` |
| HeilbronnTriangle | `sample_half_le_nat_floor` | BM25-SYM | `Nat.floor_eq_iff` |
| PowerFreeValues | `finsupp_tsub_le_iff` | BM25-SYM | `tsub_le_iff_tsub_le` |
| SKFullSupport | `tanh_sq_gap_pos` | G0-FROZEN, G1-FP8-s42 | `Real.tanh_sq_lt_one` |
| SwitchChain | `eigenvalue_le_two` | G1-FP8-s42 | `mul_le_iff_le_one_left` |
| TorsionFreeZeroDivisors | `ratio_le_exp` | G1-FP8-s42 | `Real.add_one_le_exp` |

The two AtomicGaussian rows above originate in the **PlanarPacking** challenge closure. Their component and theorem types check.

I ran each positive singleton tactic and a matched removal control at 12,000 heartbeats. For `simp` and `grind` I removed the explicit lemma. For `apply` and `rw` I removed the premise-dependent step and retained the recorded closing alternatives. **All 12 removal controls failed at the tactic or goal level.** I also reconstructed and ran all 12 stored removal tactics using the remaining proposed premises. Ten failed on the proof and two rejected an invalid `grind` pattern (BM25 `abs_sum_three_le`, G0 `tanh_sq_gap_pos`). Trying the remaining lemmas individually also failed for those two. No audit control experienced a wall timeout.

The stored ablation changes the singleton into a search over other premises. Restoring the support to that larger configuration produced a proof in **6/12** cases (G1 4/7, BM25 2/4, G0 0/1). Only those six establish the paired effect in that larger configuration. The singleton controls establish the narrower effect for all 12. The production runner treats every unsuccessful ablation, including a timeout, as satisfying its removal condition. The fresh runs above distinguish these outcomes. [Certification runner](/mnt/rsi-lab/work/path2_pilot/pilot_v3/p2_v3_run_pilot.py:394)

## Part B · Recomputed source boundary

The owner plan and recursive on-disk comparator inventory contain the same 427 challenge JSONs. Applying the split and component exclusions yields **191 allowed challenges in 37 components** and **236 forbidden challenges**. Both the allowed challenge and component sets match the F01 manifest's allowlist. The forbidden union reaches **90,351 local files, of which 89,856 are OAI modules**. Every one of the 84,887 unique allowlist entries is disjoint from that union, including along local imports from clean files. The 427 pilot targets' 252 source modules are all in the forbidden union and all absent from F01. All 8,231 pilot allowlist entries are absent from F01.

| Forbidden group | Challenges whose roots were traversed | Distinct OAI modules | F01 allowlist hits |
|---|---:|---:|---:|
| development | 43 | 6,211 | 0 |
| public_test | 41 | 11,472 | 0 |
| sealed_test | 37 | 39,298 | 0 |
| Train-B | 45 | 6,686 | 0 |
| EV3 | 13 | 3,748 | 0 |
| p2_dev_26 | 34 | 10,187 | 0 |
| p2_confirm_27 | 35 | 15,648 | 0 |
| ElementaryPositivity | 1 | 549 | 0 |
| unknown | 1 | 354 | 0 |

Groups overlap. Train-B includes 28 frozen challenges and 17 additional challenges sharing their components. EV3 contains 15 pinned theorem entries across 13 challenge files and 10 components. ElementaryPositivity is separately excluded. MatrixFields is the challenge with unknown split and no mapped component.

**Builder discrepancies with measured impact**

- The builder enumerates only top-level comparator JSON files. It reports 235 forbidden challenges and 36 sealed challenges, omitting `HodgeConjectureCMAbelianVarieties/main.json` (owner-plan ID `main`). Its 33,169 OAI modules are excluded in this build because both root modules also appear in the separately staged CRLF tree. Zero reached F01. [Challenge enumeration](/mnt/rsi-lab/work/f01_heavy_train/build_decontaminated_corpus.py:333)
- The builder's ASCII import regex misses `OAI.Analysis.MatrixSigning.Arithmetic.Kappa₁`. The module is absent from the clean allowlist. I reproduced the builder's exclusion set of 89,867, which omits this actual forbidden module and includes 12 additional `OAI.AlgebraicGeometry.CartierSections` modules. Thus the manifest's zero-overlap assertions, evaluated against its own subtraction set, would be insufficient on their own. [Import parser](/mnt/rsi-lab/work/f01_heavy_train/build_decontaminated_corpus.py:54)
- The CRLF walk selected 688 files, comprising 686 under ComparatorChallenges plus `OAI.lean` and `lakefile.lean`. All 41 distinct frozen Train-B/EV3 challenge files are present, as is ElementaryPositivity. The builder does not index the two top-level files. If its comment about treating **every** staged file as a forbidden *root* were read literally, the `OAI.lean` umbrella alone reaches 42,159 clean modules. That umbrella is absent from the registered forbidden challenge roots and from the training records. The registered-challenge intersection is zero. [CRLF enumeration](/mnt/rsi-lab/work/f01_heavy_train/build_decontaminated_corpus.py:292)
- The independent header parser found no unresolved local OAI or ComparatorChallenges imports. It resolved the non-OAI Hodge helpers using Lake's alternate source root. There were zero exact parent-directory or top-three module-prefix matches between clean and forbidden OAI files. Clean OAI modules import public libraries across 20 external top-level namespaces. The local closure comparison ends at external package boundaries. I checked the actual training records separately.

## F01 packed data and repeated theorems

I recomputed all **13/13** dataset and HF binary SHA-256 digests. I decoded the Lean CPT streams with the local Qwen tokenizer vocabulary, reversed the 32-block interleave, and verified every module header and source payload. All 84,887 OAI modules occurred exactly once (84,656 train, 231 validation). Mathlib supplied 8,480 train modules twice and 49 validation modules once. All CPT payloads matched the source text after the tokenizer's NFC normalization. I checked all SFT mask boundaries and matched each decoded prompt and supervised proof back to a source-derived pair across **698,318 train and 1,768 validation records**. No unexpected module, pair, split, or multiplicity appeared. The SFT extractor includes up to 25 preceding lines, capped at 1,200 characters, which can reintroduce a neighboring theorem as prompt context. [SFT source extraction](/mnt/rsi-lab/work/f01_heavy_train/build_decontaminated_corpus.py:188)

I screened all allowlisted OAI source files and the decoded CPT, SFT and HF token streams using 974 text patterns covering the 427 pilot targets, 28 frozen Train-B targets and 15 EV3 targets. These include whitespace-insensitive source signatures, roster type forms, and registered qualified names where available. A separate binder-renaming search examined 690,420 candidate theorem and lemma headers in the clean OAI files. Lean then verified definitional equality between 26 candidate training declaration headers and **17 distinct roster types**. The declarations occur in 24 clean OAI modules whose actual bytes were recovered from CPT train. Sixteen of the 17 also appear as SFT training goals paired with supervised proofs. The seventeenth, `measurable_real_gradient`, occurs in training prompt context. Sixteen of the 17 were baseline misses, and one was a baseline solve.

| Repeated roster proposition | Example F01 declaration | SFT exposure |
|---|---|---|
| `AtomicGaussian::real_mul_bounds` | [OAI.Probability.SKRatio.Certificates.CertifiedInterval.four_products](/mnt/rsi-lab/work/repos/openai-math/lean/OAI/Probability/SKRatio/Certificates/CertifiedInterval.lean) | Goal and supervised proof |
| `BalancedRyser::choose_le_exp_mul_div_pow` | [OAI.Probability.RandomSAT.CenterBounds.choose_exp_bound](/mnt/rsi-lab/work/repos/openai-math/lean/OAI/Probability/RandomSAT/CenterBounds.lean) | Goal and supervised proof |
| `BalancedRyser::neg_two_mul_le_log_one_sub` | [OAI.Analysis.FiniteFactor.TagExponentialLower.log_one_sub_ge_neg_two](/mnt/rsi-lab/work/repos/openai-math/lean/OAI/Analysis/FiniteFactor/TagExponentialLower.lean) | Goal and supervised proof |
| `Brenier::midpoint_derivative_ge_geometric_mean` | [OAI.Analysis.Unitarizability.SparseSplitting.sqrt_mul_le_half_add](/mnt/rsi-lab/work/repos/openai-math/lean/OAI/Analysis/Unitarizability/SparseSplitting.lean) | Goal and supervised proof |
| `CubicTorus::smoothTransition_deriv_zero_gt` | [OAI.Analysis.CoulombIonization.Variational.SmoothTransitionBound.smoothTransition_deriv_zero_of_one_lt](/mnt/rsi-lab/work/repos/openai-math/lean/OAI/Analysis/CoulombIonization/Variational/SmoothTransitionBound.lean) | Goal and supervised proof |
| `CubicTorus::smoothTransition_deriv_zero_neg` | [OAI.Analysis.CoulombIonization.Variational.SmoothTransitionBound.smoothTransition_deriv_zero_of_neg](/mnt/rsi-lab/work/repos/openai-math/lean/OAI/Analysis/CoulombIonization/Variational/SmoothTransitionBound.lean) | Goal and supervised proof |
| `FalconerAllDimensions::sqrt_dimension_le` | [OAI.NumberTheory.DirichletL.Moments.CommonRadialCost.sqrt_nat_le_add_one](/mnt/rsi-lab/work/repos/openai-math/lean/OAI/NumberTheory/DirichletL/Moments/CommonRadialCost.lean) | Goal and supervised proof |
| `HeilbronnTriangle::sample_half_le_nat_floor` | [OAI.Computability.BorderVNP.CrossingRate.nat_floor_ge_half](/mnt/rsi-lab/work/repos/openai-math/lean/OAI/Computability/BorderVNP/CrossingRate.lean) | Goal and supervised proof |
| `PowerFreeValues::leadingCoeff_nonneg_of_eventually_nat_eval_nonneg` | [OAI.NumberTheory.Jacobsthal.Siegel.CoefficientSubspaceEquiv.leadingCoeff_nonneg_of_eventually_nat_eval_nonneg](/mnt/rsi-lab/work/repos/openai-math/lean/OAI/NumberTheory/Jacobsthal/Siegel/CoefficientSubspaceEquiv.lean) | Goal and supervised proof |
| `PowerFreeValues::succ_le_geometric` | [OAI.NumberTheory.DirichletL.QuadraticSieve.FiniteOperator.linear_le_geometric](/mnt/rsi-lab/work/repos/openai-math/lean/OAI/NumberTheory/DirichletL/QuadraticSieve/FiniteOperator.lean) | Goal and supervised proof |
| `SKFullSupport::abs_sub_upper` | [OAI.NumberTheory.Ostmann.Arithmetic.HistorySmoothWeightExprBound.abs_sub_le_abs_sum](/mnt/rsi-lab/work/repos/openai-math/lean/OAI/NumberTheory/Ostmann/Arithmetic/HistorySmoothWeightExprBound.lean) | Goal and supervised proof |
| `SKFullSupport::tanh_nonneg_of_nonneg` | [OAI.Probability.InvariantIsing.Fields.FieldFoldedKernel.field_tanh_nonneg](/mnt/rsi-lab/work/repos/openai-math/lean/OAI/Probability/InvariantIsing/Fields/FieldFoldedKernel.lean) | Goal and supervised proof |
| `SLELowerPositivity::gaussian_square_integral` | [OAI.MathematicalPhysics.CriticalSK.SphereSaddle.gaussian_square_mean](/mnt/rsi-lab/work/repos/openai-math/lean/OAI/MathematicalPhysics/CriticalSK/SphereSaddle.lean) | Goal and supervised proof |
| `SLELowerPositivity::gaussian_square_memLp` | [OAI.MathematicalPhysics.CriticalSK.SphereSaddle.gaussian_square_memLp](/mnt/rsi-lab/work/repos/openai-math/lean/OAI/MathematicalPhysics/CriticalSK/SphereSaddle.lean) | Goal and supervised proof |
| `SLELowerPositivity::measurable_real_gradient` | [OAI.Analysis.DiskMaximal.BandBounds.gradient_measurable](/mnt/rsi-lab/work/repos/openai-math/lean/OAI/Analysis/DiskMaximal/BandBounds.lean) | Preceding prompt context |
| `TorsionFreeZeroDivisors::disk_mem` | [OAI.GroupTheory.UniversalGroup.CellularLifting.disk_mem](/mnt/rsi-lab/work/repos/openai-math/lean/OAI/GroupTheory/UniversalGroup/CellularLifting.lean) | Goal and supervised proof |
| `TorsionFreeZeroDivisors::finRotate_same` | [OAI.LinearAlgebra.SpectralBooks.PortGraph.PlanarNumberedRotation.finRotate_sameCycle](/mnt/rsi-lab/work/repos/openai-math/lean/OAI/LinearAlgebra/SpectralBooks/PortGraph/PlanarNumberedRotation.lean) | Goal and supervised proof |

Two of those repeated propositions were certified in Part A. I replayed the F01 proof body for each, then used the resulting theorem at its exact roster type in Lean. Both passed with the three permitted axioms. The matched SFT prompt/NUL/completion SHA-256 digests are shown below.

| Certified pilot theorem | F01 training proof | SFT pair SHA-256 |
|---|---|---|
| `sqrt_dimension_le` | `sqrt_nat_le_add_one` | `4a0db287b99596d5e61f926787bc98caf900ce7cc1a72796dcab4a3070e615a6` |
| `sample_half_le_nat_floor` | `nat_floor_ge_half` | `1072e8de40d9dd30620f3bcb880f871dc72cdf745080dfbc676c869be3dec0cf` |

A separate fifth literal source-signature hit beyond the four literal declaration matches was `DimensionTenPair::sqrtTwo_ne`. Six allowed OAI modules contain its complex-valued source proposition as a local proof step. The stored roster text `↑√2 ≠ 0` elaborates over `ℝ` in the stripped environment. The original source explicitly coerces to `ℂ`. Lean rejected definitional equality. This row is outside both the 17 verified repetitions and the 12 certified bundles.

No registered Train-B or EV3 fully qualified theorem name matched in the packed-text screen. Generic names such as `MainStatement`, `MainConclusion` and `MainClaim` produced Train-B text hits in other namespaces. These strings do not identify their underlying propositions. No Train-B or EV3 theorem-level leak was established. The 17 is a lower bound. Text fingerprints and binder renaming cannot rule out additional matches under aliases, different notation, different hypotheses, or mathematical reformulation. Exposure here means presence in the prepared training artifacts. Optimizer consumption of particular windows, prior training of the pilot arms, and model memorization are separate questions.

## HF mixture, pins and audit boundaries

The three direct HF inputs are HuggingFaceTB/finemath (finemath-4plus and infiwebmath-4plus) and HuggingFaceFW/fineweb-edu (sample/10BT). Together the packed files contain 1,250,000,000 train and 8,000,000 validation tokens. The manifest excludes `google-deepmind/formal-papers`. The downloader has no job for it. None of the 974 exact text patterns matched in any of the six HF binaries. The production filter uses a short substring list and reports zero dropped documents for each source. These tests establish direct-source provenance and bounded text-screen results. Web-source paraphrases or republications remain possible. [Downloader and filter](/mnt/rsi-lab/work/f01_heavy_train/build_hf_mixture.py:32)

- **finemath4**. 433,373/433,373 decoded document records or terminal prefixes matched NFC-normalized text from the cached Parquet sequence. The comparison found 0 mismatches.
- **infiwebmath4**. 246,813/246,813 decoded document records or terminal prefixes matched NFC-normalized text from the cached Parquet sequence. The comparison found 0 mismatches.
- **finewebedu**. 245,927/245,927 decoded document records or terminal prefixes matched NFC-normalized text from the cached Parquet sequence. The comparison found 0 mismatches.

All **23/23 registry entries** in the v17 protocol table matched their SHA-256 digests on this host. The protocol document itself matches the earlier audit's SHA-256 shown below. This verifies present byte identity. Historical write/restore events would require an independent access log. I used CPU-only Python with empty `CUDA_VISIBLE_DEVICES`, and at most three concurrent Lean replay processes. All scratch files were written under `/tmp`. A filename search received a permission denial while attempting to enumerate the excluded cross-lab run directory and returned no directory contents. No frozen-eval content was opened, and the audit did not launch or change training.

## Artifact SHA-256

| Input | Observed SHA-256 |
|---|---|
| `G2_CONTROLLED_EXPERIMENT_PROTOCOL.v17.md` | `3797ca91730488ef4f681ea577320e77c9b9780e6916cf2930987907e39cb9a4` |
| `owner_plan.v6.json` | `92d3462d4dfdef51d548fb1cfec2dc136f12ca0cfbccc754fb49bea8c8618f4c` |
| `inventory.pinned.v3.json.gz` | `b5085f0658ad333aa5098559da5f96e452239b42e4b288497bb99dc009fce0bd` |
| `path2_component_split_manifest.json` | `bd5fb1455939bcfc148930ee9a6a1e1dbaaabe14bbb093ae8a0740b463e9758f` |
| `exclusive_dev_module_allowlist.json` | `65a60b4dbd94479d261f16b58e1959d6dd50f868b4dc28ed79e677dd60d96a6b` |
| `p2_v3_exclusive_dev_roster.json` | `bbbf8569a8e1f0c5ecc840b105678176b6e29b5bd151d830b0c4619077173af2` |
| `pilot_v3_summary.json` | `3edd898e9b1721a0b6910fa223042663843cff71d2bb0d8f6146e42f0762f981` |
| `v3_teacher_rankings.json` | `24e5556c60ef4442eaf8fecc3d93950e1b99c2b879ecd2f014431205f1126cdc` |
| `per_attempt_ledger.jsonl` | `3abdae1c37553009b592a158317b9a4645761cf25d21c686e3f263fce594a6a5` |
| `p2_v3_run_pilot.py` | `3b0c1f42611ec4d25b03c8a4b30f5021a306cc0d586b99f9b552e164e9267565` |
| `build_decontaminated_corpus.py` | `e430e67ff3d0439288aaf860d639bdf3cb483b9bb9a56e0ecb7786e5f2c502f5` |
| `dataset_manifest.json` | `216fd54e14a9b419d5f69032be3804d192f7454cbaa7b998933adf3a7d46b7e4` |
| `clean_oai_modules_allowlist.json` | `9bf92ffd7ef49481309151e367a35144280dd3f41a7957f4fa4d653ae68cb2d0` |
| `hf_mixture_manifest.json` | `0d131a99cc9ce8ce9352a17329a80a1279ba0f0176e6c1ec730b0acacc73b4f1` |
| `build_hf_mixture.py` | `3933e88b412e29bd07ee4dd48f1b3c3741d5a9bb835836c291b0de328ca8215d` |

### Certified bundle content IDs

These are the SHA-256 digests of the canonical bundle objects with the self-hash field removed, as used in the pilot ledger.

| Arm | Theorem | Recomputed bundle SHA-256 |
|---|---|---|
| G1-FP8-s42 | `atom_phase_norm` | `2f24dd4488705bbf01315a3f8b99eb7c9bbf09a0ee8aff23fb4b0e866f2d5d01` |
| G1-FP8-s42 | `phase_norm` | `cdd2d528d8567a6740ce8ed366c8f6107ffbba414b2f16f89df1a9e4730b2084` |
| BM25-SYM | `eq_zero_of_abs_lt` | `da5306debd6b8b496b0cc2576e910465ada22b8697ad0127fc21d95a3c5e2a65` |
| G1-FP8-s42 | `eq_zero_of_abs_lt` | `4965af9b40dd269c50ef032a03b6a970b22c97b287dc651b6358f721280ceae7` |
| G1-FP8-s42 | `sqrt_dimension_le` | `4b493ffefb3f03350ffd1911d6919170a3be412c185adc5c297be055ee338c1d` |
| BM25-SYM | `abs_sum_three_le` | `b552bc1d6afb6865254345ce8ae804770f3ecf8f88e559c64099f77a2f228c49` |
| BM25-SYM | `sample_half_le_nat_floor` | `4af49a0445497e899ef1e16bb6652b2aa55b5bf44d9fa9c0d7a8fcda0adc34b8` |
| BM25-SYM | `finsupp_tsub_le_iff` | `af2afa5c707559939607ed4945c93bd07b674addf8842315ce5b1891a89889e4` |
| G0-FROZEN | `tanh_sq_gap_pos` | `a77904e83eb21160c995a6b131f7d558bbc6f692688c791ce63013d30eaaf3f2` |
| G1-FP8-s42 | `tanh_sq_gap_pos` | `bff1d8b2cd0c67538486fdbfb144959bd2a62e3a12dc3a0f90e36f99d5ef4505` |
| G1-FP8-s42 | `eigenvalue_le_two` | `acac445a243336eb24e930e9e521bb2dc48f5abc10eb997a06963642e144c546` |
| G1-FP8-s42 | `ratio_le_exp` | `d74353d823a07ee5f7b538c578d85ec946d21e705b896d81dedf1d71bbf3e23e` |

### Reproduction evidence

The scratch evidence includes the live graph, proof diagnostics, record-level matches, and per-pin and packed-file digests. It is local to this host.

- [Live and pinned closure joins](/tmp/astra-p2f01-fxf5RTh3/graph.json)
- [Builder exclusions and umbrella-root sensitivity](/tmp/astra-p2f01-fxf5RTh3/supplement.json)
- [Independent ledger counts](/tmp/astra-p2f01-fxf5RTh3/ledger.json)
- [All fresh replay and removal results](/tmp/astra-p2f01-fxf5RTh3/replay.json)
- [Larger-list matched ablations](/tmp/astra-p2f01-fxf5RTh3/matched.json)
- [All 26 declaration witnesses, kernel checks and SFT digests](/tmp/astra-p2f01-fxf5RTh3/alpha_evidence.json)
- [Fresh proofs from the F01 corpus](/tmp/astra-p2f01-fxf5RTh3/two_copies.json)
- [Complete CPT/SFT source-bound checks](/tmp/astra-p2f01-fxf5RTh3/provenance.json)
- [HF document-source checks](/tmp/astra-p2f01-fxf5RTh3/hf_provenance.json)
- [23 individual pin hashes and 13 packed-file hashes](/tmp/astra-p2f01-fxf5RTh3/artifacts.json)
