# Independent audit of three Wave 11 Lean reports

9 December 2026 UTC. The three frozen inputs matched their supplied SHA-256 digests before and after the audit. All checks used CPUs. The only persisted audit output is this report. Source, generated declarations, and comparison results passed through stdin, pipes, or anonymous memory files. The audit used allowlist metadata, train-allowlisted OAI sources, the pinned public Mathlib cache, and the published F01 dev and external evaluation records. No protected split or pristine confirmation component was opened.

| Frozen report | Verdict | Decisive evidence |
|---|---|---|
| Local `.olean` extractor | **FAIL** | The 56 lines execute and all 500 accepted headers elaborate. Five change the original kernel type, including a comparison of two filters that becomes reflexive. |
| Procedural depth families | **PASS WITH CORRECTIONS** | All 24 proofs and all 168 reported bare-tactic failures reproduce. One fixed two-tactic script solves family 3 at all four depths. C0 ownership is a design that can be checked on paper. Its implementation has no attestation in the audited evidence. |
| F01 solved-theorem curriculum | **PASS WITH CORRECTIONS** | All four cited paired p-values and all three mixed-solve unions reproduce. The all327 greedy union is 2. Several tactic rates depend on definitions omitted from the report. |

## 1. Local theorem extractor

**Inventory and disjointness.** A filesystem walk of the pinned project counted 8,929 files ending exactly in `.olean`. The breakdown was Mathlib package 8,548 (8,530 rooted at `Mathlib`, including the root module, and 18 Cache), Batteries 192, Aesop 132, Qq 14, Plausible 13, ProofWidgets 13, ImportGraph 10, LeanSearchClient 4, and Lake configuration 3. There were 8,926 package objects, zero OAI modules, and 2,520 separate objects under the Lean distribution’s `lib/lean`. The fifteen listed Mathlib subfield counts matched. The cached checkout and both project manifests pin Mathlib at `d13f23b723b8a846827a245b89c10fc7d3f11612`. The two manifest files have different byte digests (cache `614bf473…`, OAI repo `b0848e36…`).

Flattening the 26 dev lists and checking duplicates gave **84,887 distinct train names, 8,231 distinct dev names, intersection 0**. All names start with `OAI.` and all their source paths exist. The train metadata lists 191 challenges and 37 components. Dev metadata reports 139,618 indexed modules. Git tree metadata at OAI commit `231fff3d84657fd4e36282e32c099d048bbe6b68` lists 191,168 tracked `.lean` files below `lean/OAI/`, hence 106,281 outside train. These checks establish exact module-name disjointness. They do not measure equivalent propositions across sources. The global claim about every unrelated cache was outside the protected-data-safe inventory traversal.

**Theorem census.** Using the report’s `importModules` with the single `Mathlib` import and empty options environment and walking the unique imported constant map reproduced **783,115 constants**, **542,546 theorems**, **448,785 Mathlib-origin theorems**, and **266,452** after the stated internal/detail/auxiliary exclusions. Applying the stated extra `.eq_1` / `.eq_2` suffix and `._` checks still gave **266,452**. The report gives 261,875. Lean’s `Name.isInternalDetail` already removes terminal numbered `eq_` helpers. Applying the blueprint’s full name filter instead gave **258,365** before its research-module restriction. Raw per-module arrays include duplicate entries and are unsuitable for a unique-declaration census.

**Train imports.** Lean’s own `parseImports'` read all 84,887 train headers without a parse error. Counting direct imports by root gives the following mutually exclusive cells. “External” here means outside `OAI`, `Mathlib`, `Init`, `Std`, and `Lean`.

| Direct imports | Modules |
|---|---:|
| Neither OAI nor external | 3,154 |
| External only, with no OAI import | 43 |
| OAI and no external import | 81,430 |
| Both OAI and external | 260 |

The 81,690 with OAI imports reproduce. One of the 3,154 has no explicit import and uses the implicit prelude (`OAI.Hierarchy.DescentStageVenueDate`). Counting only leaves with explicit core/Mathlib imports gives 3,153. The omitted file uses only the implicit prelude. A header count cannot certify compilation of every body. The stated train-only Minors example typechecked with `autoImplicit=false`. The audit did not reproduce its on-disk artifact size or the extrapolated build throughput. The allowlist also has a dependency gap. Its `OAI.AlgebraicGeometry.CartierSections.ChartCompactness` imports two OAI modules outside train. Neither belongs to the dev allowlist. Their names were read from the train header only. Quarantine that dependent source and any dependants until the train-side closure is established. With the published `isResearchMod`, even the allowlisted Minors module returns `false`. Track B needs a different module selector.

**Exact blueprint replay.** I extracted the 56-line Lean fence verbatim, supplied `SHARD_IDX=7`, `NUM_SHARDS=17`, `LIMIT=500`, and sent `OUT_JSONL` to an anonymous file descriptor. It exited 0 with 23 modules visited, 547 attempted and 500 emitted in 4,743 ms of internal measurement on the first run. A fresh process with `import Mathlib` and `set_option autoImplicit false` accepted all 500 together. Each emitted theorem had a `sorry` proof placeholder.

For a separate check, I gave each emitted declaration an isolated namespace, aligned its declared universe parameters by position to the source, then applied `Lean.Kernel.isDefEq` to the **complete closed types** in the fresh environment. I also compared universe arity and the sequence of outer `forallE` binder modes and checked for `sorry` in the types. All 500 comparisons completed. All had matching universe arity and binder modes. No emitted type contained `sorry`. **495/500 (99.0%) passed kernel type equality.** The five printed showcase examples separately passed 5/5. A control with an undeclared carrier failed under `autoImplicit false` and passed under `true`.

| Source theorem | Change accepted by the published gate |
|---|---|
| `Nat.ceil_ofNat`, `Nat.floor_ofNat` | The source takes the ceiling/floor of a numeral in arbitrary semiring `R`. The exported numeral defaults to `Nat`. The general `R` assumptions remain printed but lose their role in the conclusion. |
| `Finset.filter_true`, `Finset.filter_false` | The source passes its quantified decision procedure `h` explicitly to `filter`. The exported notation synthesizes its own decision procedure. |
| `Finset.filter_congr_decidable` | The original compares a filter using explicit `h` with a filter using an instance. The emitted conclusion uses the instance on both sides and is provable by `rfl`. |

These are observable changes of statement even though Lean can prove both versions. Require kernel conversion after universe alignment, preserve the binder interface, and reject declarations with new implicits or proof holes in their types. Re-render or discard each mismatch. Until then, the quoted throughput measures syntactically accepted prompts. It does not measure source-faithful exports. Also, `import Mathlib` makes the original theorems available to proof search. An evaluation of independent proving must account for access to those premises.

## 2. Procedural theorem families and C0

The public generator, its human-readable examples, and all six printed broken-premise/transition controls ran in Lean 4.34.1. The generator’s 24 declarations at depths 1, 2, 4 and 8 all passed. Axiom output matched at every depth.

| Family | What scales in the public construction | Reference axioms | Declared ownership |
|---|---|---|---|
| 1. Subgroup path | Required path edges. Products can be balanced. | `propext` | Train/dev |
| 2. Uniform section | Successive restricted preimages used to construct one function | `Classical.choice` | Train/dev |
| 3. Predicate transport | Contracts at each leaf of an arbitrary tree | None | C0 |
| 4. Finite-state safety | Reachable radius of the machine | `propext` | C0 |
| 5. Newton deflation | Matching remainder observations along a quotient tower | `propext`, `Classical.choice`, `Quot.sound` | Train/dev |
| 6. Composite adjoint | Local adjunction laws crossed in establishing a greatest element | `propext` | C0 |

For each tactic I also replaced the reference proof with a fresh `example` on each untouched goal. There was no reference theorem in the test environments. The import was `Mathlib`, with one Lean thread, 200,000 heartbeats and recursion depth 1,024. The tactic-specific positive controls all passed.

| Independent closure attempts | Kernel-accepted closures | Budget outcomes |
|---|---:|---|
| The seven published tactics individually, `simp`, `omega`, `ring`, `grind`, `aesop`, `decide`, `norm_num` | 0/168 | No budget errors |
| `bv_decide`, `tauto`, `simp_all`, `solve_by_elim`, `decide +kernel`, individually | 0/120 | No budget errors |
| `exact?` | 0/24 | 20 ordinary failures. Four budget errors occurred at family 3 depth 8 and family 5 depths 2, 4 and 8. |

The `bv_decide` run included a passing `BitVec 8` control. Its temporary solver handles were mapped to anonymous RAM files. A resource limit on `exact?` leaves the higher-budget outcome open.

**A reusable shortcut matters for C0.** The same proof, `induction t generalizing x <;> grind [exec]`, closed family 3 at **4/4 depths** with the allowed axioms. The fixed script `induction t generalizing x <;> simp only [exec] <;> solve_by_elim (maxDepth := 24)` also closed 4/4, using no axioms. In family 1, `simpa using H.inv_mem h0` closed the canonical depth-1 goal. These results leave the seven-bare-tactic observation intact and demonstrate why canonical depth alone cannot establish hard-instance status. Use the family 3 scripts as frozen baselines for prospective variants. The printed family 3 helper `exec` also depends on the report’s explicit `autoImplicit true` setting. With strict headers it produces “Unknown identifier A”. Adding `{A : Type}` to `exec` let the full grid run under `autoImplicit false`.

**Independent fixed-size check.** I reconstructed the four public 12-state tables and their two-edge swaps. Breadth-first search gave reachable counts **2, 3, 5, 9**, safe decoy counts **9, 8, 6, 2**, original radii **1, 2, 4, 8**, and shortest swapped failure lengths **2, 3, 5, 9**. Each pair preserved the true-edge destination histogram. Lean checked each original safety theorem and each explicit failure after the swap, all using only `propext`. Reachable count still changes with radius on this panel.

**Holdout finding.** The stated train/dev families `{1,2,5}` and C0 families `{3,4,6}` are disjoint and cover all six exactly once. Development is restricted to reserved nonisomorphic components in the train families. Public fixtures, their immediate renamings, the 12-state panel and broken controls are excluded from scored C0 and training. The published emitter can emit all six and contains no ownership check, private seed commitment or release manifest. I verified the allocation and public exclusions **as specified**. Operational isolation, instance freshness, canonical graph disjointness and exclusion from retrievers/training remain **unverified**. A redacted evaluator-side manifest attestation with per-family counts, component intersections, fixture exclusions, checkpoint-freeze and generation commitments would support those claims without disclosing C0 content. No model or recurrence gain was measured.

## 3. F01 paired outcomes and tactic blind spots

I parsed all327 model blocks and winning IDs from the Wave 1 CPU log and the per-model solved-ID arrays from the Wave 1.5 log. The verified JSON files and external scorecard supplied stable target IDs and greedy flags. They agreed with the raw-log solved sets. I counted target IDs once per benchmark and checkpoint. The denominator for uncertainty is paired targets. A checkpoint union pools attempts across models with a larger total sampling budget.

| Benchmark | Mixed hits by checkpoint | Greedy hits by checkpoint | Mixed union | Greedy union |
|---|---|---|---:|---:|
| all327, 327 × 16 | Base 0, CPT 3, 3.5h 5, 5.5h 4, CTRL 6 | 0, 1, 1, 0, 2 | 10 | **2** |
| miniF2F, 244 × 4 | Base 2, CPT 20, 5.5h 21 | 1, 9, 12 | 25 | 13 |
| ProofNet, 364 × 4 | Base 1, CPT 2, 5.5h 3 | 1, 0, 0 | 4 | 1 |

The historical mixed unions give **39 benchmark-qualified IDs**, and the 18 all327 hits are checkpoint–target pairs. The two all327 greedy IDs are `AtomicGaussian::phase_norm` and `FourierLLogL::orliczDensity_nonneg`. The latter was already a 5.5h **sampled** solve. CTRL made it greedy. The four CTRL gains against 5.5h are `phase_norm`, `threshold_bounds`, `abs_planar_second_flux`, and `data_zero_iff`. The two losses are `complex_linear_axis_smooth` and `ratio_le_exp`. The snapshot’s pending external CTRL run has since completed. It gives **19/244** miniF2F (12 greedy) and **3/364** ProofNet (0 greedy), with no additions to either union.

For old-only count `b`, new-only count `c`, and `n=b+c`, I computed the exact two-sided p-value by doubling the binomial lower tail through `min(b,c)` at probability 1/2 and capping the result at 1.

| Paired comparison | Old only | New only | Exact p | Decimal |
|---|---:|---:|---:|---:|
| all327 Base → CTRL | 0 | 6 | 1/32 | 0.03125 |
| all327 5.5h → CTRL | 2 | 4 | 11/16 | 0.6875 |
| all327 3.5h → CTRL | 1 | 2 | 1 | 1.0000 |
| miniF2F Base → CPT | 1 | 19 | 21/524288 | 0.0000400543212890625 |

All four agree at the reported precision. The 0.03125 is an unadjusted comparison. Attribution of gains to a particular training mechanism and the proposed curriculum yield bands require a controlled experiment.

**Tactic evidence.** The verifier logs contain solve outcomes. For the requested percentages I read the candidate bodies in the cited JSONLs. Each checkpoint had a unique, matching target roster and exactly 16 or 4 slots per target. Counting case-sensitive whole-word occurrences once per candidate, including repeated identical slots, yields the numerators below. Divide each entry by its column group's denominator. Within all327, model order is Base, CPT, 3.5h, 5.5h, CTRL. External panels omit 3.5h.

| Token | all327 / 5,232 each | miniF2F / 976 each | ProofNet / 1,456 each |
|---|---|---|---|
| `aesop` | 0, 0, 0, 0, 0 | 0, 1, 0, 0 | 0, 1, 0, 1 |
| `push_neg` | 0, 0, 0, 0, 0 | 0, 0, 0, 0 | 0, 0, 0, 0 |
| `interval_cases` | 0, 0, 0, 0, 0 | 0, 0, 0, 0 | 0, 0, 0, 0 |
| `fin_cases` | 0, 7, 4, 5, 4 | 0, 2, 1, 2 | 0, 1, 0, 1 |
| `norm_cast` | 18, 11, 13, 17, 16 | 0, 0, 3, 2 | 4, 1, 4, 4 |
| `gcongr` | 0, 99, 89, 87, 90 | 0, 3, 1, 0 | 0, 2, 2, 2 |

- The all327 `aesop` zero is **0/26,160**. Across all three panels `push_neg` and `interval_cases` each recorded **0/35,888**. `fin_cases` spans **0–0.20%** including zero cells. `norm_cast` reaches **0.34%** in all327 Base and **0.32%** in 5.5h, above the quoted 0.31% ceiling. All327 trained-checkpoint `gcongr` rates are **1.89%, 1.70%, 1.66%, 1.72%**. These are text mentions per attempt. For example, the three Base matches for the word `bound` consist of a local variable and prose, giving no evidence that the tactic ran.
- The report gives no labeling rule for “214/327 inequalities”. All 327 stored target types re-elaborated with `autoImplicit false`. Stripping leading universal quantifiers and implications and inspecting the resulting head gave **140** outer comparisons (`LE.le`, `LT.lt`, `GE.ge`, `GT.gt`). Searching the entire elaborated type for any of the four constants gave **237**. A count of 214 needs a published classification, especially if used as an opportunity denominator for a tactic.
- For CTRL, three or more occurrences of the word `have` followed by whitespace reproduce **2,085/5,232 = 39.85%**. Counting a bare word boundary also at the end of output gives **2,086 = 39.87%**. In the four literal whole-body closers listed by the report, only **one** candidate qualifies (`norm_num`, **0.02%**). Including the separate whole-body form `decide +kernel` gives the reported **two, 0.04%**. CTRL also gives 72 `norm_num [...]` candidates (1.38%) and 222 containing the theorem-name string (4.24%).
- On miniF2F CPT the 14 `decide +kernel` mentions are contained in the 80 `decide` mentions. Combined incidence is **80/976 = 8.20%**. Adding the two percentages to get 9.6% double-counts the modifier. On all327, the 5.5h→CTRL identical-output counts reproduce at **154/327** greedy and **1,506/4,905** sampled.
- The all327 solved statement lengths reproduce at 26–106 characters, mean 54.2 and median 47.5. A literal `∃` occurs in **35/317** unsolved target strings and 0/10 solved, against the table’s 34/317. These observed sample ranges do not establish hard capability ceilings.

## Integrity and replay references

The pinned executable was Lean 4.34.1, commit `5045d0056413266e57c625dcd7c365b10e377c52`. SHA-256 was `e8baaa71855a616dc351028f3ad2200051b0671f423a1696a100e809302d5550` for `bin/lean` and `3401cd026447514de8b674e9fde2d1f5d88e50a78ea7a763f398ad923f4bfbb2` for `Mathlib/Data/Fin/Tuple/Basic.olean`. For replay, use this binary with `-j1 --stdin` and join the existing `.lake/packages/*/.lake/build/lib/lean` directories under `/opt/research_cache/oai_kernel_v4341` on `LEAN_PATH`.

| Evidence | SHA-256 |
|---|---|
| [Train allowlist](/mnt/rsi-lab/work/f01_heavy_train/data/clean_oai_modules_allowlist.json) | `9bf92ffd7ef49481309151e367a35144280dd3f41a7957f4fa4d653ae68cb2d0` |
| [Exclusive dev allowlist](/mnt/rsi-lab/work/path2_pilot/pilot_v3/exclusive_dev_module_allowlist.json) | `65a60b4dbd94479d261f16b58e1959d6dd50f868b4dc28ed79e677dd60d96a6b` |
| [Wave 1 CPU log](/mnt/rsi-lab/logs/cpu_async_lean_verifier_wave1.log) | `344ac5d33cf4f838596559e283e4c9f9196c7e2933aa97553a7e1a967cdd9937` |
| [Wave 1.5 CPU log](/mnt/rsi-lab/logs/cpu_wave15_lean_verify.log) | `6c1cb2c7c34f55ee80bbed24cbcde86b19db8e411b06d74cf14cafb1034880f3` |
| Five all327 candidate JSONLs, aggregate manifest | `1b8f3b157a82fae5e26aa3159148f5edaff1ea2d418aa9af962b004a220eaf55` |
| Eight miniF2F and ProofNet candidate JSONLs, aggregate manifest | `e571ce06e01588776d6f8a676eb3ef5dd75e59af3d7eef7e0af9556c23737ba1` |

Candidate-manifest digests hash UTF-8 lines in basename order, each containing the lowercase file SHA-256, two spaces, basename, and LF. The all327 files are the five `*_all327_k16_candidates.jsonl` in `decoupled_lean_all327`. The external files are the four pairs `*_minif2f_v2s_test.jsonl` and `*_proofnet_verified.jsonl` in `external_eval_w15` under the F01 checkpoint root. Greedy set intersections were cross-checked against the [external scorecard](/mnt/rsi-lab/checkpoints/f01_qwen25_15b_lean4_heavy/external_eval_w15/f01_wave15_extended_scorecard.json).

| Frozen input | SHA-256 before | SHA-256 after |
|---|---|---|
| [wave11_local_olean_theorem_extractor_design_neon.md](/mnt/rsi-lab/work/f02_rec_artifacts/benchmark_research_2026/wave11_local_olean_theorem_extractor_design_neon.md) | `8f3342e9c154c6d43d2caa68b02252450a899e4db1a76350fc00d5253198029a` | `8f3342e9c154c6d43d2caa68b02252450a899e4db1a76350fc00d5253198029a` |
| [wave11_procedural_depth_lean4341_theorems_astra_xhigh.md](/mnt/rsi-lab/work/f02_rec_artifacts/benchmark_research_2026/wave11_procedural_depth_lean4341_theorems_astra_xhigh.md) | `500f54cc54f64b15ad52f40d793d8bd76da50a3f04d46b295f8f787680056284` | `500f54cc54f64b15ad52f40d793d8bd76da50a3f04d46b295f8f787680056284` |
| [wave11_f01_solved_theorem_curriculum_analysis_neon.md](/mnt/rsi-lab/work/f02_rec_artifacts/benchmark_research_2026/wave11_f01_solved_theorem_curriculum_analysis_neon.md) | `02d8cf91d1fca846a4354b7b0a56cd56bb4c268c209488f93921fa6e328881ce` | `02d8cf91d1fca846a4354b7b0a56cd56bb4c268c209488f93921fa6e328881ce` |

Report payload SHA-256 (all bytes before this blank line): `dd8b9f615ba64c4562e0fa6f5b995362cd84d7d6c7a82de09fad6ca3e5fea737`.
