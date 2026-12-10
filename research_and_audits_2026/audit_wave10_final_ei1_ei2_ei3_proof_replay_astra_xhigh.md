# Wave 10 · Independent Lean proof replay and integrity audit

**Verdict — PASS WITH CORRECTIONS.** All 59 claimed F01-EI3-MEGA solutions passed two independent fresh-process replays each. All 118 theorem-specific axiom reports agreed with their stored winner records. All three exclusion sets reconciled, and none of the 45 solved miniF2F statements occurred verbatim in the 1,780 retained training proof records.

Two claims need correction. **SFT-5.5h solved 2/96 on SELECTED96**. The model card lists 1/96. **Round 3 had 56/339 theorems solved only at R=2 or R=4 in the generated candidate slates.** The published 70/339 is correct for the two-proof retention policy. Fourteen additional R=1 proofs passed fresh replay. The 216/568 recurrent-only retained proof bodies and the 18 R=4-only theorem count both stand.

## EI3 proof replay

| Evaluation panel | Targets | Greedy hits | Sampled hits | Mixed hits | Winners replayed twice | Fresh passes |
|---|---:|---:|---:|---:|---:|---:|
| miniF2F-v2s test | 244 | 35 | 40 | 45 | 45/45 | 90/90 |
| all327 dev | 327 | 3 | 10 | 11 | 11/11 | 22/22 |
| ProofNet-Verified | 364 | 1 | 3 | 3 | 3/3 | 6/6 |
| **Total** | **935** | **39** | **53** | **59** | **59/59** | **118/118** |

Mixed hits count the union of targets solved by the greedy candidate and the sampled candidates. The greedy and sampled columns reproduce the stored flags. The fresh runs tested each designated winning body twice. The miniF2F and ProofNet slates contain four candidates per target. The all327 slates contain sixteen.

| Exact transitive axiom set | miniF2F | all327 | ProofNet | Winners |
|---|---:|---:|---:|---:|
| Empty | 11 | 0 | 0 | 11 |
| `propext` | 5 | 0 | 1 | 6 |
| `propext`, `Quot.sound` | 1 | 0 | 0 | 1 |
| `propext`, `Classical.choice`, `Quot.sound` | 28 | 11 | 2 | 41 |

Each proof came from the recorded candidate index in the raw JSONL. The replay used the original external benchmark prefix or the exact all327 dev type with the scorer’s `autoImplicit false` and `maxHeartbeats 100000`. I appended the unmodified candidate and `#print axioms` for that declaration. Both processes had to exit zero and emit exactly one identifiable axiom report with the recorded dependencies. Multiline reports and explicit axiom-free reports were parsed. All 59 source units passed the forbidden-token and unsafe-command screen. None introduced a proof placeholder, native decision procedure, unsafe declaration or extra axiom. Six winners emitted unused-simp-argument warnings.

The winning bodies for `amc12a_2009_p2` and `mathd_algebra_536` each pass their own declaration name to `norm_num`. Both original bodies passed twice. As a control, bare `norm_num` also proved each original statement twice with the same dependencies.

The executable reported Lean 4.34.1, commit `5045d0056413266e57c625dcd7c365b10e377c52`. I invoked the pinned binary directly with `-j1 --stdin`, `CUDA_VISIBLE_DEVICES=""`, and prebuilt Mathlib in the pinned workspace. The working directory was `/opt/research_cache/oai_kernel_v4341`. `LEAN_PATH` listed `.lake/build/lib/lean`, the toolchain’s `lib/lean`, then each existing `.lake/packages/*/.lake/build/lib/lean` in sorted package order. The audit never exceeded 12 simultaneous single-worker Lean processes. Inputs and compiler source stayed read-only or in memory. The audit did not access running GPU jobs, Protocol v17, pristine confirmation components or the frozen evaluation directory.

| Pinned artifact | Measured SHA-256 |
|---|---|
| [Lean executable](/mnt/rsi-lab/toolchains/elan/toolchains/leanprover--lean4---v4.34.1/bin/lean) | `e8baaa71855a616dc351028f3ad2200051b0671f423a1696a100e809302d5550` |
| [Mathlib/Data/Fin/Tuple/Basic.olean](/opt/research_cache/oai_kernel_v4341/.lake/packages/mathlib/.lake/build/lib/lean/Mathlib/Data/Fin/Tuple/Basic.olean) | `3401cd026447514de8b674e9fde2d1f5d88e50a78ea7a763f398ad923f4bfbb2` |

## Six-stage scorecard and checkpoint lineage

Each cell below gives greedy, sampled, then mixed target counts. SELECTED96 is a subset of all327. The final column counts distinct components with an all327 win.

| Checkpoint | miniF2F /244 | all327 /327 | SELECTED96 /96 | ProofNet /364 | all327 components |
|---|---:|---:|---:|---:|---:|
| `Base` | 1 / 1 / 2 | 0 / 0 / 0 | 0 / 0 / 0 | 1 / 0 / 1 | 0 |
| `F01_CPT_6h` | 9 / 17 / 20 | 1 / 2 / 3 | 0 / 1 / 1 | 0 / 2 / 2 | 3 |
| `F01_SFT_5p5h` | 12 / 15 / 21 | 0 / 4 / 4 | 0 / 2 / 2 | 0 / 3 / 3 | 4 |
| `F01_EI1_MEGA` | 27 / 34 / 40 | 3 / 9 / 9 | 1 / 3 / 3 | 1 / 2 / 2 | 7 |
| `F01_EI2_MEGA` | 32 / 39 / 42 | 3 / 10 / 11 | 2 / 3 / 4 | 1 / 2 / 2 | 10 |
| `F01_EI3_MEGA` | 35 / 40 / 45 | 3 / 10 / 11 | 2 / 4 / 5 | 1 / 3 / 3 | 9 |

**Model-card correction.** F01-SFT-5.5h solved **2/96 (2.08%)**, both sampled. The card gives 1/96 (1.04%). The dev roster contains both `BernoulliNonflatInSeven::norm_positivePart` (slot 11) and `Conductivity::complex_linear_axis_smooth` (slot 14). I replayed both winning candidates twice. All four fresh runs passed with the three permitted axioms. The machine-readable verified file and its summary already give 2/96. All other headline solve counts in the six requested model-card rows matched the underlying records. [Model card](/mnt/rsi-lab/checkpoints/f01_qwen25_15b_lean4_heavy/CHAMPION_MODEL_CARD_README.md:35) · [SFT all327 results](/mnt/rsi-lab/checkpoints/f01_qwen25_15b_lean4_heavy/decoupled_lean_all327/F01_SFT_5p5h_all327_k16_verified.json) · [Dev roster](/mnt/rsi-lab/work/f02_rec_artifacts/f02_dev_preflight_manifest.json)

Across six stages I recomputed the counts from unique solved IDs, the stored per-target flags and exact SELECTED96 membership. I checked every stored winner against its indexed candidate, all 18 candidate-file digests against generation receipts, and all327 aggregate counts and component sets against the decoupled summaries. The three panels carried identical statements across stages. The 244 miniF2F test rows matched the locally pinned public release with the export’s proof-wrapper handling. The 364 ProofNet prefixes matched the locally pinned public source, and the three EI3 winners replaced the entire placeholder proof. All 327 target IDs, rendered types and canonical hashes matched the clean dev roster. Fresh proof replay covered the EI3 winners and the two disputed SFT results. [miniF2F source at 905eca84](/mnt/rsi-lab/work/f01_heavy_train/external_eval_cache/repos/miniF2F_v2/datasets/miniF2F_v2s.jsonl) · [ProofNet source at 57c4e005](/mnt/rsi-lab/work/f01_heavy_train/external_eval_cache/repos/ProofNet-Verified/proofnet-verified-latest)

| Checkpoint file | Measured model.safetensors SHA-256 |
|---|---|
| [Qwen2.5-1.5B](/mnt/rsi-lab/models/Qwen2.5-1.5B/model.safetensors) | `a961db72e75d52b18e6b0c9d379e51a26973b233385e0e127fdda7d648aec796` |
| [cpt_final](/mnt/rsi-lab/checkpoints/f01_qwen25_15b_lean4_heavy/cpt_final/model.safetensors) | `97b210ab95d4427a0a3cd8f3dfcb54372c18ff46e8c06194889af28431abf796` |
| [sft_final](/mnt/rsi-lab/checkpoints/f01_qwen25_15b_lean4_heavy/sft_final/model.safetensors) | `961de59fbb840b2ac822090d8263cd10e8079e5d1caa0a4947e864bfb177c919` |
| [sft_5p5h_final](/mnt/rsi-lab/checkpoints/f01_qwen25_15b_lean4_heavy/sft_5p5h_final/model.safetensors) | `8194c6541ff1a161a661b1e776e0a152d07caeb23ae2f4a1c8dc476f70828930` |
| [ei1_mega_final](/mnt/rsi-lab/checkpoints/f01_qwen25_15b_lean4_heavy/ei1_mega_final/model.safetensors) | `d9774653d05265961cc5759cbf6d6f4bb30f1c02351d75d4a5441139c1152f6d` |
| [ei2_mega_final](/mnt/rsi-lab/checkpoints/f01_qwen25_15b_lean4_heavy/ei2_mega_final/model.safetensors) | `7039c8fca5759d8ba40b7636354a0d9676e4d9aaad26ad01ea44f675e84188c1` |
| [ei3_mega_final](/mnt/rsi-lab/checkpoints/f01_qwen25_15b_lean4_heavy/ei3_mega_final/model.safetensors) | `5f2f2c7052897085be7a7bd7c29c3020ff30909353c0b9fa699d054b18232f4a` |

The weights matched the evaluation receipts for all six stages and the training summaries for every trained parent, including the intermediate `sft_final`. SFT-5.5h resumed that CPT-derived SFT checkpoint at step offset 3,244. EI1 trained from SFT-5.5h, EI2 from EI1 and EI3 from EI2. Each EI stage recorded 400 steps and 104,857,600 tokens, and its step-zero validation values matched its parent’s final values. The three EI backup receipts also record the measured weight digests.

## Exclusions, training records and statement overlap

| Round | Frozen targets | Required indices excluded | Sent to verifier | Solved headers | Retained proofs | Winning miniF2F statements matched |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 2094 | 28/28 | 2066 | 381 | 614 | 0/45 |
| 2 | 1500 | 108/108 | 1392 | 346 | 598 | 0/45 |
| 3 | 1200 | 221/221 | 979 | 339 | 568 | 0/45 |

For Astra-9F I reconstructed the 28 indices from the contradiction and overlap tables. For 9G and 9H I parsed the full exclusion arguments. In Rounds 1 and 2, the pre-filter candidate targets matched the complete frozen array, in order. The harvest summaries contain exactly the required index sets. Round 2 reused the JSON key `excluded_astra9f_indices` for the 108 Astra-9G indices. In Round 3, removing the 221 specified rows from the 1,200-row array exactly reproduced the ordered 979-row post-audit manifest and the candidate targets. Its source-cache and audit-report digests matched. The empty exclusion list in the Round 3 harvest records the second, already-filtered stage. Every retained proof matched a candidate for its own permitted header, source, theorem name and opening directives.

I checked the actual token and loss-mask files named by the three training summaries. I re-encoded every verified header and body, parsed all EI blocks, checked complete examples and block-end prefixes against the permitted examples, and compared the replay blocks with the original SFT token and mask streams. Every one of the 614, 598 and 568 records appeared as a complete example in its respective pack. Each pack contained 32,002,048 EI tokens and 95,997,952 replay tokens. This verifies the content of the supplied training packs.

For contamination I compared each of the 45 solved public statements with every retained header and searched the full header-plus-body text, including comments, for the literal declaration and the name-independent binder-and-conclusion text. I also compared declaration identifiers and the tokenized full signatures to catch layout changes. All comparisons gave zero hits in every round, across 80,100 target–record pairs. This measures verbatim overlap within the three EI harvests. Semantic reformulations, the original SFT replay corpus and base pretraining are outside that result.

## Round 3 depth attribution

The completed generation logs identify Round 1’s teachers as SFT-CTRL and SFT-5.5h, eight candidates each, and Round 2’s teacher as flat EI1, sixteen candidates. Round 3 used the Loop-EI2 adapter on frozen EI2. The adapter summary records the measured EI2 parent hash, and the adapter-state file matched its recorded SHA-256, `f8020e28192c544ef1b635649e80f786bbf536450b2e40bd044f744e53b1f413`. Every one of the 979 Round 3 candidate slates has six R=1, six R=2 and four R=4 slots. These artifacts establish three EI training rounds with direct recurrent-depth proof generation in Round 3. [Round 1 generation](/mnt/rsi-lab/logs/b200_ei1_mega_harvest_gen.log) · [Round 2 generation](/mnt/rsi-lab/logs/b200_f01_ei1_mega_train_and_ei2_gen.log:113) · [Round 3 generation](/mnt/rsi-lab/logs/b200_loop_ei2_and_ei3_mega_chain.log:57)

Matching each retained body to **every** identical candidate for the same header reproduced every field in `loop_depth_provenance.json`. Of 568 retained proofs, **216** occurred only at R=2 or R=4, 150 only at R=1, and 202 at both R=1 and a recurrent depth. The depth-specific counts were 352 at R=1, 313 at R=2 and 257 at R=4. First-matching depths were 352, 129 and 87. Among the 339 solved headers, the retained proofs gave 269 with an R=1 match, **70** with only recurrent-depth matches and **18** with only R=4 matches. [Depth provenance](/mnt/rsi-lab/work/f01_heavy_train/ei3_mega_harvest/loop_depth_provenance.json)

**Candidate-level correction.** The harvest verifier tests candidate bodies shortest first and stops after two pass. I replayed one retained recurrent-depth winner twice on each of the 70 headers, with **140/140 passes** and exact agreement with the recorded axiom sets. I then tested the six raw R=1 slots on each header, and the six raw R=2 slots on each of the 18 putative R=4-only headers. Each target/depth search considered distinct bodies shortest first and stopped at its first double-fresh success or exhausted the slate. I used the harvest’s declaration wrapper, `autoImplicit false`, 100,000 heartbeats, a 60-second wall limit and the same three-axiom allowlist. Across 88 target/depth searches I tested 457 distinct target/depth/body cases and repeated the 14 positive cases in a second process. No process timed out. [Harvest verifier and two-proof cap](/mnt/rsi-lab/work/f01_heavy_train/harvest_f01_ei1_mega_ensemble.py:49)

Fourteen headers had an additional kernel-accepted R=1 proof. In all 14 cases that candidate was longer than both retained proofs. The other 56 headers exhausted their R=1 candidates without a passing proof. Thus **283/339** solved headers have an R=1 proof in the sampled slates and **56/339 (16.52%)** required R=2 or R=4 within those slates. All 18 putative R=4-only headers exhausted both lower depths without a win. These counts describe the saved slates under this verifier budget. Establishing a causal effect on subsequent EI3 benchmark gains would require a matched training control.

| Original 1,200-row index | Filtered 979-row index | Theorem | Additional passing R=1 slot |
|---:|---:|---|---:|
| 103 | 85 | `lean_workbook_plus_45247` | 2 |
| 175 | 145 | `lean_workbook_plus_46094` | 0 |
| 231 | 187 | `lean_workbook_plus_46660` | 4 |
| 316 | 256 | `lean_workbook_plus_47499` | 1 |
| 323 | 261 | `lean_workbook_plus_47581` | 4 |
| 716 | 572 | `prove_rate_of_interest` | 0 |
| 739 | 593 | `Real_sub` | 2 |
| 864 | 701 | `karate` | 1 |
| 914 | 740 | `a_b` | 4 |
| 924 | 749 | `algebraic_461817` | 5 |
| 1056 | 855 | `algebra_457674` | 2 |
| 1090 | 886 | `total_surface_area` | 0 |
| 1115 | 906 | `prove_dances` | 0 |
| 1190 | 969 | `MatrixEq` | 0 |

## Replay ledger

Candidate slots are zero-based. Each row passed both fresh runs. “All three” refers to the exact set `propext`, `Classical.choice`, `Quot.sound`.

### miniF2F-v2s

| Target ID | Winner slot | Axioms in both runs |
|---|---:|---|
| `mathd_algebra_182` | 0 | All three |
| `mathd_numbertheory_169` | 0 | None |
| `mathd_algebra_462` | 2 | All three |
| `mathd_numbertheory_466` | 0 | All three |
| `mathd_algebra_48` | 0 | All three |
| `mathd_numbertheory_132` | 0 | None |
| `mathd_numbertheory_188` | 0 | None |
| `mathd_numbertheory_236` | 1 | `propext` |
| `mathd_algebra_547` | 0 | All three |
| `mathd_algebra_510` | 0 | All three |
| `mathd_numbertheory_45` | 0 | None |
| `mathd_numbertheory_739` | 0 | None |
| `mathd_algebra_245` | 1 | All three |
| `mathd_algebra_433` | 2 | All three |
| `mathd_algebra_35` | 2 | All three |
| `mathd_numbertheory_102` | 0 | `propext` |
| `mathd_numbertheory_81` | 0 | None |
| `mathd_numbertheory_155` | 0 | All three |
| `mathd_algebra_15` | 0 | All three |
| `mathd_numbertheory_211` | 0 | All three |
| `mathd_numbertheory_640` | 0 | None |
| `algebra_2rootsintpoly_am10tap11eqasqpam110` | 0 | All three |
| `mathd_algebra_55` | 0 | All three |
| `mathd_algebra_96` | 2 | All three |
| `amc12a_2009_p2` | 0 | All three |
| `mathd_algebra_536` | 0 | All three |
| `mathd_numbertheory_37` | 0 | None |
| `mathd_numbertheory_458` | 0 | `Quot.sound`, `propext` |
| `mathd_numbertheory_252` | 0 | None |
| `algebra_3rootspoly_amdtamctambeqnasqmbpctapcbtdpasqmbpctapcbta` | 0 | All three |
| `mathd_algebra_190` | 1 | All three |
| `mathd_numbertheory_269` | 0 | `propext` |
| `mathd_numbertheory_101` | 0 | None |
| `algebra_2rootspoly_apatapbeq2asqp2ab` | 2 | All three |
| `mathd_algebra_568` | 0 | All three |
| `mathd_algebra_616` | 0 | All three |
| `mathd_algebra_159` | 0 | All three |
| `mathd_numbertheory_30` | 0 | `propext` |
| `mathd_numbertheory_961` | 0 | None |
| `algebra_manipexpr_2erprsqpesqeqnrpnesq` | 3 | All three |
| `mathd_algebra_119` | 0 | All three |
| `mathd_numbertheory_84` | 2 | All three |
| `mathd_algebra_247` | 0 | All three |
| `mathd_numbertheory_202` | 0 | `propext` |
| `mathd_algebra_10` | 0 | All three |

### all327

| Target ID | Winner slot | Axioms in both runs |
|---|---:|---|
| `p2v3::TorsionFreeZeroDivisors::ratio_le_exp::879ff94a` | 14 | All three |
| `p2v3::AtomicGaussian::atom_phase_norm::6043fff3` | 0 | All three |
| `p2v3::AtomicGaussian::phase_norm::8785c782` | 0 | All three |
| `p2v3::BernoulliNonflatInSeven::norm_positivePart::4ad79902` | 11 | All three |
| `p2v3::SwitchChain::fin_eq_zero_value_of_adjacent_eq::7b4adf3f` | 12 | All three |
| `p2v3::HeilbronnTriangle::abs_sum_three_le::fdd70f77` | 8 | All three |
| `p2v3::TriangleRemoval::cube_ge_self::ae307f67` | 0 | All three |
| `p2v3::FourierLLogL::orliczDensity_nonneg::d5acd9ab` | 4 | All three |
| `p2v3::PowerFreeValues::finsupp_tsub_le_iff::e41e9fd8` | 14 | All three |
| `p2v3::SLELowerPositivity::dyadic_sum::dba6767a` | 9 | All three |
| `p2v3::SLELowerPositivity::norm_real_gradient::50ef94e6` | 14 | All three |

### ProofNet-Verified

| Target ID | Winner slot | Axioms in both runs |
|---|---:|---|
| `proofnet-211` · `Dummit_Foote_exercise_1_1_2a` | 0 | `propext` |
| `proofnet-38` · `Dummit_Foote_exercise_2_4_4` | 3 | All three |
| `proofnet-87` · `Herstein_exercise_4_3_25` | 1 | All three |

## Artifact fingerprints

The following SHA-256 values identify the files used for the central comparisons. The candidate digests also matched the original generation receipts.

| Input | SHA-256 |
|---|---|
| [EI3 miniF2F raw candidates](/mnt/rsi-lab/checkpoints/f01_qwen25_15b_lean4_heavy/external_eval_w15_ei3_mega/F01_EI3_MEGA_minif2f_v2s_test.jsonl) | `b2bdad706e7729fa30db0d11cdc3c582ef1e1b30d41852968eec0e8c9b23f59b` |
| [EI3 ProofNet raw candidates](/mnt/rsi-lab/checkpoints/f01_qwen25_15b_lean4_heavy/external_eval_w15_ei3_mega/F01_EI3_MEGA_proofnet_verified.jsonl) | `9c5910325fccf462b45d87d7e9dd426fde11e99348145a7febf5d5bf985f7bf8` |
| [EI3 Wave 15 scorecard](/mnt/rsi-lab/checkpoints/f01_qwen25_15b_lean4_heavy/external_eval_w15_ei3_mega/f01_wave15_extended_scorecard.json) | `41163ab920ae08c51b5b04f042481c1ea143cebaa647933087f10a671a2f0919` |
| [EI3 all327 raw candidates](/mnt/rsi-lab/checkpoints/f01_qwen25_15b_lean4_heavy/decoupled_lean_all327_ei3_mega/F01_EI3_MEGA_all327_k16_candidates.jsonl) | `b26d8f1819294085a50b70f408878924199f67bb38d45af07b8356765229dc0d` |
| [EI3 all327 verified records](/mnt/rsi-lab/checkpoints/f01_qwen25_15b_lean4_heavy/decoupled_lean_all327_ei3_mega/F01_EI3_MEGA_all327_k16_verified.json) | `7e993e73680d07ba7c68d2ff6a87daf196a9de0e21e5a27b24561176ed0fcb3c` |
| [all327 dev preflight manifest](/mnt/rsi-lab/work/f02_rec_artifacts/f02_dev_preflight_manifest.json) | `d921b32ac5747accd8ec6bfde77f4133543e0573da2ddb230c42f6dfae9b674e` |
| [Public miniF2F-v2s source](/mnt/rsi-lab/work/f01_heavy_train/external_eval_cache/repos/miniF2F_v2/datasets/miniF2F_v2s.jsonl) | `c22f9f7fbd72fda095c0284a891d97bd97b3e48ed413ac518de7fca49d5fcaa5` |
| [Champion model card](/mnt/rsi-lab/checkpoints/f01_qwen25_15b_lean4_heavy/CHAMPION_MODEL_CARD_README.md) | `0a4ea6913bc123930a4bf3b79a03a045ae7d3efafc3d22c39b6b5f51301f4b93` |
| [Round 1 exclusion audit](/mnt/rsi-lab/work/f02_rec_artifacts/benchmark_research_2026/audit_wave9f_ei1_mega_cache_astra_xhigh.md) | `eabcd1a77a5fca9b31ac18a1dbf0fab9813a4bc335a145f5efc0fc0e511217a9` |
| [Round 1 frozen cache](/mnt/rsi-lab/work/f01_heavy_train/ei1_data_v2/ei1_mega_astra9e_cleared.json) | `c5618d7198def7c1a4dfe72e690d9c00f80e7085a905e57d0a2f0941aacc3d3f` |
| [Round 1 raw harvest](/mnt/rsi-lab/work/f01_heavy_train/ei1_mega_harvest/mega_candidates.jsonl) | `7e5a69dbc4f84c5fd6351240cd99c2b333ad3c12689794b4e6231115c4abb83d` |
| [Round 1 verified training records](/mnt/rsi-lab/work/f01_heavy_train/ei1_mega_harvest/ei1_mega_harvest_summary.json) | `92bc6c9485257595437022ba273ad54c0c65ae48c98223c261f717c5333eb258` |
| [Round 1 packed tokens](/mnt/rsi-lab/work/f01_heavy_train/ei1_mega_harvest/ei1_mega_train_tokens.bin) | `19d6ba58cba373cd8c930b1172ea4dfd848feab0eabeccf9dc623e2823f73eb5` |
| [Round 1 packed loss mask](/mnt/rsi-lab/work/f01_heavy_train/ei1_mega_harvest/ei1_mega_train_mask.bin) | `4a823994f2d1bb9df85c85eadc010b8e519394b8e43d412c1b72a19daf56eee7` |
| [Round 2 exclusion audit](/mnt/rsi-lab/work/f02_rec_artifacts/benchmark_research_2026/audit_wave9g_ei2_round2_cache_astra_xhigh.md) | `befbf7f49421d52e7e33b3c6389a145a9b7eda8f8eb6d5a34f8f4c307ae1347c` |
| [Round 2 frozen cache](/mnt/rsi-lab/work/f01_heavy_train/ei1_data_v2/ei2_round2_1500_apache_clean.json) | `2748ce264c92ccbff151cddfae2a5227ba1eae592968cf3ae009ed2f31bad95f` |
| [Round 2 raw harvest](/mnt/rsi-lab/work/f01_heavy_train/ei2_mega_harvest/mega_candidates.jsonl) | `24b0d9d232bb35691fe5383e0c6c3ee8d70106aeb7cf8ff1003522f7270f35e8` |
| [Round 2 verified training records](/mnt/rsi-lab/work/f01_heavy_train/ei2_mega_harvest/ei1_mega_harvest_summary.json) | `bb21eeb9037263df50f00be7ef51042d974651c5da3e748f303233a83f9ed132` |
| [Round 2 packed tokens](/mnt/rsi-lab/work/f01_heavy_train/ei2_mega_harvest/ei1_mega_train_tokens.bin) | `e23643c9e1b3eed0084914b83b6adb6845151c9261a994b5821e45a88f01d728` |
| [Round 2 packed loss mask](/mnt/rsi-lab/work/f01_heavy_train/ei2_mega_harvest/ei1_mega_train_mask.bin) | `70bdd3e0f249594458282fd4599032069303b1694e23cb8430ecb0302938ed7e` |
| [Round 3 exclusion audit](/mnt/rsi-lab/work/f02_rec_artifacts/benchmark_research_2026/audit_wave9h_ei3_round3_cache_astra_xhigh.md) | `a77c871643998423f9e94e3ad74966e9108208b9ca2df99ffba7cff29131fbe4` |
| [Round 3 frozen cache](/mnt/rsi-lab/work/f01_heavy_train/ei1_data_v2/ei3_round3_1200_highyield_apache_clean.json) | `a4a93daa9deed7f6e874bbe2f184670a4d7bb20e557334cef49548e5043d8543` |
| [Round 3 raw harvest](/mnt/rsi-lab/work/f01_heavy_train/ei3_mega_harvest/mega_candidates.jsonl) | `e45d4d1c25cdcd5b32aadd77105f9ec6adbcd975cf8082b76f4695be00b7fb85` |
| [Round 3 verified training records](/mnt/rsi-lab/work/f01_heavy_train/ei3_mega_harvest/ei1_mega_harvest_summary.json) | `88da2f0e247c6651f23d154c3f039679a864b871fcd7fd2213ccb31e99ad682d` |
| [Round 3 packed tokens](/mnt/rsi-lab/work/f01_heavy_train/ei3_mega_harvest/ei1_mega_train_tokens.bin) | `fefd90840bec65fbf1eba35a0b667086f08b90dd13083b93b85f356de7e52f69` |
| [Round 3 packed loss mask](/mnt/rsi-lab/work/f01_heavy_train/ei3_mega_harvest/ei1_mega_train_mask.bin) | `69ab82f88236aa264a554b7ad794152a0d5a0796e602529e0164fc88b58121b9` |
| [Round 3 filtered cache](/mnt/rsi-lab/work/f01_heavy_train/ei1_data_v2/ei3_round3_979_post_astra9h.json) | `ea7c8b5c7c75898ad32142f99627f9819d6b37603a61cdbbc767cd86594a567d` |
| [Round 3 depth provenance](/mnt/rsi-lab/work/f01_heavy_train/ei3_mega_harvest/loop_depth_provenance.json) | `c6a35548e1b91b0731aa0fcdb4e4d41f6b2518bd06ede6a7d1b6f5615df36623` |
