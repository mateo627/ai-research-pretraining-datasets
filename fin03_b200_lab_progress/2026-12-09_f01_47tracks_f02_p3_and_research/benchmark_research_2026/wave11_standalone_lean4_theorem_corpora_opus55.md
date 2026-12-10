# Wave 11: Standalone Lean 4 theorem corpora (2024–2026) for on-policy EI and GRPO on a 1.5B–7B Lean 4.34.1 prover (`F01`, `F02-REC`)

**Date (UTC):** 2026-12-09 · **Author:** Opus 5.5 research sub-agent · **Mode:** read-only. No GPU was used. No checkpoints, running jobs or protected eval splits were touched. Nothing was written except this file.
**Verifier target:** Lean `v4.34.1` with the lab's Mathlib `d13f23b723b8a846827a245b89c10fc7d3f11612`. I read the pin from `/opt/research_cache/oai_kernel_v4341/lake-manifest.json` without modifying it.

### Evidence tags

| Tag | Meaning |
|---|---|
| **[V]** | Read at the primary source during this session: Hugging Face API metadata or commit SHA, the dataset card, datasets-server row counts and column statistics, a GitHub raw file, or an arXiv abstract or HTML. If the source is a third-party card, the tag means "the card states this". It does not mean I reproduced the claim. |
| **[V-local]** | Checked by reading the lab's pinned Mathlib `d13f23b` source tree. Grep only; no Lean was run. |
| **[V-lab]** | Measured earlier by the lab's own auditors (Astra Wave 2, Neon Wave 11 forensic). I cite these and did not re-run them. |
| **[M]** | My own measurement this session: a static regex scan of 300 rows per corpus (three random 100-row windows, seed 2026) fetched through the datasets-server `rows` API. |
| **[S]** | Secondary source: a sibling report, a search snippet, or a card describing a different artifact. |
| **[U]** | Unverified, or my estimate. Every pass@16 yield figure in this report is [U]. Section 5 gives the derivations. |

**Why there is no Lean elaboration in this report.** The host's load average was about 29 on 30 vCPUs. A running 24-worker Lean 4.34.1 verification job was using the cores (`ps`, 23:16 UTC). Adding elaboration work would have competed with that job. Survival rates therefore come from three sources: third-party ports with published compile counts, static scans for constructs that I confirmed are removed from `d13f23b`, and the lab's earlier measurements.

---

## 0. Executive summary

1. **The decisive 4.34.1 fact (new) [V-local].** The lab's Mathlib `d13f23b` keeps deprecated aliases only back to 2026-02. Its 4,317 `@[deprecated]` declarations are all dated `since 2026-02` through `2026-09`, and none are older. In practice, any name deprecated in 2024–2025 is now a **hard error**, not a warning. Statements break on four confirmed constructs:
   - The big-operator syntax `∑ x in s, f x` / `∏ x in s` is gone. `bigOpBinder` only accepts `x`, `x : T`, `x ∈ s`, `x ∉ s`, `x < n`, and similar forms.
   - `Complex.abs` is not defined anywhere. It survives only in docstrings and lemma names such as `Complex.abs_re_le_norm`.
   - The module `Mathlib.Data.Nat.Prime` no longer exists; it is now a directory.
   - `Matrix.dotProduct` became `dotProduct`, and `Nat.factors` became `Nat.primeFactorsList`.

   My 300-row scans [M] put the `∑/∏ x in` breaker in **10.7% of Lean-Workbook statements**, 8.3% of STP, 8.7% of Goedel-RL-V2, 5.7% of FormalVerse, 4.0% of Goedel-Pset, Kimina and FineLean, and 2.3% of NuminaMath-LEAN. **100% of FormalVerse** statements use per-module `import Mathlib.X` lines. On the proof side, the old `div_le_iff` family appears in **19% of STP proofs** and **8.7% of Goedel Lean-workbook-proofs**. The root lemmas are gone and only the `…₀` versions exist [V-local].
2. **The single most important new pool: `robertboy18/Nemotron-Math-Proofs-Lean-v4.34.1` [V].** It is pinned to Lean v4.34.1 and **Mathlib commit d13f23b, which is exactly the lab's pin** [V-local]. It contains:
   - **368,218 statement-only rows** that compile, for RL use: 305,984 from mathstack and 62,234 from AoPS.
   - **421,675 proofs** over 121,586 statements, each passing elaboration, a `pp.all` type match and an axiom allowlist.

   Caveats: it is a third-party repack, CC-BY-SA-4.0, and about 25% of its proofs were repaired by LLMs (`terra`/`luna`/`sol`). It needs a local re-verification pass before use. It is the only large pool with zero migration risk.
3. **Other 2026 releases the lab has not yet triaged** [V]:
   - `m-a-p/OProofs` (mirrored as `OProver/OProofs`): 6,804,694 proofs over about 1.77M statements, Apache-2.0, verified on Lean 4.15.0 per arXiv 2605.17283. A sampled first row uses `native_decide`.
   - `Goedel-LM/SFT_dataset_v2` (1,745,010 rows) and `RL_dataset_V2` (98,632 rows), Apache-2.0, Lean 4.9.0-rc1.
   - `openbmb/FormalVerse`: 366,568 statements, Apache-2.0, Lean 4.21.0.
   - `PrincetonPLI/Goedel-Prover-V3-train`: Lean **4.34.0**, CC-BY-SA. It consists of agentic bash trajectories of up to 240K tokens and is **unusable as 1.5B whole-proof data**; only its statement keys are reusable.
   - `davinci-prover/agentic-prover-RL-env`: 4,030 tasks on Lean 4.35.0 per the card. The paper says v4.26.
   - `formalmathatepfl/rl_data`: Goedel-RL-V2 statements annotated with Qwen3-8B solve-rate bands.
   - Three Lean 4.27 ports: `banach1729/goedel-workbook-lean427`, `ChristianZ97/NuminaMath-LEAN-satp-v4.27`, and `JWei05/olympiad-lean-geometry-combinatorics`.
4. **Several requested IDs do not exist publicly** (HTTP 401 from the HF API) [V]: `internlm/Lean-Workbook-Plus` (WB+ is the 82,893-row split *inside* `internlm/Lean-Workbook`), `FrenzyMath/STP_Lean` (the STP data lives at `kfdong/STP_Lean*`), `Goedel-LM/Goedel-Pset-v1-solved`, and `Goedel-LM/Goedel-Pset-v2`. DeepSeek released **no** V2 subgoal or theorem training set; `deepseek-ai` has only the two datasets `DeepSeek-Prover-V1` and `DeepSeek-ProverBench`. ByteDance-Seed (BFS-Prover, Seed-Prover) has **zero** Lean datasets on HF.
5. **Yield reality: every raw pool is U-shaped, and F01 sits at the floor.**
   - **F01 [V-lab]:** F01-SFT-5.5h solved 21/244 on miniF2F-v2s at k=4 (8.6%), 3/364 on ProofNet-Verified (0.8%), and 4/327 on all327 at k=16 (1.2%). The earlier EI1-v1 harvest was **0/500 at k=10**, recorded as a header bug in the Neon forensic report.
   - **Reference models on the pools themselves [V]:**

     | Model and pool | Never solved | In band | Always solved |
     |---|---|---|---|
     | Goedel-V2-**8B**, Goedel-Pset pool, n=8 | 41.8% | 19.9% | 38.3% |
     | Qwen3-8B, Goedel RL_dataset_V2, n=8 | 57.2% at 0/8 | 33.0% at 1–6/8 | 9.8% at ≥7/8 |
     | Kimina-Prover-**72B** RL, NuminaMath-LEAN (my sample: 600 rows fetched, 500 with a win rate [M]) | 62.8% | 29.0% | 8.2% |

   - **Consequence [U]:** unfiltered pools give a 1.5B F01 roughly **1–6% pass@16**. Pre-filtering to known-provable subsets plus the F01 structural envelope (short statement, at most 2 hypotheses, no `∃`, no typeclass binders) should lift EI1-v2 to roughly **10–25%**. Run the 35-minute calibration screen in §7.1 before committing the budget.
6. **Contamination: hard bans and mandatory filters.** Measured overlaps:
   - NuminaMath-LEAN matches **74/244 miniF2F-test** and **729/5,560 FormalMATH** [V-lab]. Its `source` column includes `math_test` (1,490 rows), `amc_aime` (1,875) and `olympiads_ref` (3,311) [V].
   - Goedel-Pset matches 17/18 of miniF2F test/valid [V-lab].
   - The Lean-Workbook formalizer was trained on all of miniF2F and ProofNet (paper §4.1) [V-lab].

   **Hard-ban** `StepFun-Formalizer-RL-6K`, whose card says it contains MiniF2F, ProofNet, PutnamBench, Compfiles and FormalMATH [V]. Also ban `humanfia-lab/lean-eval-source` (its card warns against training on it), `iiis-lean/lean-math-formal-corpus` (a benchmark aggregator), and every miniF2F, ProofNet, Putnam, MOBench, CombiBench or ProverBench mirror. **Mathlib-derived pools** (Herald, Lean-Github, LeanDojo, STP `['mathlib']`, TheoremLlama OBT) are memorization for F01, which was CPT/SFT-trained on Mathlib v4.34.1. Exclude them from on-policy yield accounting.
7. **Recommended ranked mix (§7).**
   - **EI1-v2:** about 12K statements, k=16, roughly 7.8 h of CPU verification at the lab's ~24.7K checks/h. Mix: Goedel-Pset-v1 envelope-filtered 33% · Lean-Workbook `proved` subset (shimmed) 21% · STP_Lean_0320 `statement` plus early `conjecture` 17% · Nemotron-Lean-v4.34.1 AoPS / proved subset 17% · FineLeanCorpus difficulty ≤2 13%. Expected **about 1.2–2.5K newly solved statements [U]**.
   - **EI2:** shift toward RL_dataset_V2 easy and in-band rows, NuminaMath-LEAN with win_rate ≥0.5 after decontamination, OProofs and FormalVerse statements, and EI1 near-misses.
   - **GRPO:** only prompts with an observed F01 in-band rate of 1–12 out of 16; target 3–6K prompts.

---

## 1. Scope and method

- **Discovery [V].** HF `api/datasets?search=` over 40+ queries (lean4, prover, minif2f, workbook, goedel, kimina, formal, conjecture, and others) plus `?author=` listings for about 40 organizations, about 1,600 rows in total. I then pulled `api/datasets/{id}` metadata, the commit SHA, the license field and the file list for about 100 IDs. Row counts and categorical frequencies came from datasets-server `/size` and `/statistics`. Card text came from `raw/main/README.md`.
- **Toolchain pins [V].** `lean-toolchain` files via `raw.githubusercontent.com` for PutnamBench, the FATE-M/H/X submodules, CombiBench, the miniF2F ports, ProofNet-Verified, VERINA, formal-conjectures, compfiles, IMOSLLean4, Goedel-Prover-V3 and atp-checkers. The GitHub API rate-limited me partway through, so some license fields come from READMEs instead.
- **Papers [V].** arXiv export API abstracts for about 40 IDs, plus arXiv HTML greps for the Lean version and decontamination text in OProver, MathForm/FormalVerse, Goedel-V2, daVinci, CriticLean and Nemotron-Math.
- **Static breaker scan [M].** 300 sampled rows for each of 17 corpora, scanned with regexes for the constructs confirmed removed in `d13f23b`.
- **Lab context [V-lab].** `f01_heavy_train/{dataset_manifest.json,ei1_data/ei1_harvest_summary.json,preflight_ei1_lean_workbook_cpu.py}`, `audit_wave2_astra_xhigh.md` (overlap tables), `wave11_f01_solved_theorem_curriculum_analysis_neon.md` (F01 solve census), and `MASTER_BENCHMARK_PORTFOLIO_2026.md`.

---

## 2. Lean 4.34.1 compatibility: verified facts, measured breaker rates, shims

### 2.1 Facts verified in the lab's Mathlib `d13f23b` [V-local]

| Construct | Status in `d13f23b` | Evidence |
|---|---|---|
| `∑ x in s, f x`, `∏ x in s, f x` | **Removed (parse error).** `bigOpBinder := term:max ((" : " term) <|> binderPred)?`. The only remaining "∑ k in …" occurrences are inside docstrings. | `Algebra/BigOperators/Group/Finset/Defs.lean` L105–196 |
| `Complex.abs` | **Not defined.** It appears only in comments, a `local notation` in `Analysis/Complex/Isometry.lean`, and names like `Complex.abs_re_le_norm`. | 7 textual hits, 0 declarations |
| `import Mathlib.Data.Nat.Prime` | **Module gone.** It is now `Mathlib/Data/Nat/Prime/` (a directory) plus `PrimeFin.lean`. | `ls` |
| `Matrix.dotProduct` | Renamed to root `dotProduct`. | `Data/Matrix/Mul.lean:72` |
| `Nat.factors` | Renamed to `Nat.primeFactorsList`. | `Data/Nat/Factors.lean:38` |
| `div_le_iff`, `le_div_iff`, `lt_div_iff`, `div_lt_iff` (ordered field) | Root versions are gone. Only `ENNReal.`/`EReal.`/`Filter.`/`Submodule.` variants remain, and `div_le_iff₀`, `le_div_iff₀`, `lt_div_iff₀`, `div_lt_iff₀` exist. | `Algebra/Order/GroupWithZero/Basic.lean:1129–1432` |
| `pow_le_pow_left`, `pow_lt_pow_right` (root) | Not found as declarations. `pow_le_pow_left₀` and `pow_lt_pow_right₀` exist. Caveat: `@[to_additive]` names are invisible to grep, so confirm with `#check` in preflight. | grep |
| Deprecation window | 4,317 `@[deprecated]` declarations, `since` 2026-02 (1), 2026-03 (574), … 2026-09 (148). **Nothing older survives.** | grep and histogram |

### 2.2 Third-party empirical survival counts (forward migration) [V card text, not reproduced]

| Port | From → to | Statements surviving | Proofs surviving |
|---|---|---|---|
| `robertboy18/Nemotron-Math-Proofs-Lean-v4.34.1` | Lean 4.12 (card claim) → **4.34.1 / Mathlib d13f23b** | **368,218 / 428,597 = 85.9%** statement-only rows compile | 266,109 / 432,276 = **61.6% as-is**; +51,507 mechanical renames (`∑ x in`→`∑ x ∈`, `Complex.abs z`→`‖z‖`, `Matrix.dotProduct`→`dotProduct`) = **73.5%**; the rest needed LLM repair. Final 421,675 = 97.5%. 12,980 statements needed a meaning-preserving port; 1,195 of 2,041 non-compiling statements were ported after 2-judge LLM equivalence. |
| `banach1729/goedel-workbook-lean427` | Lean 4.8 → 4.27.0 | – | **28,016 / 29,750 = 94.1%** of Goedel WB proofs compile |
| `iiis-lean/lean-math-formal-corpus` | normalized → 4.27 / 4.15 / 4.9 | 2,877/2,877 (4.27), 2,717 (4.15), 2,846 (4.9) | mixed |
| `viai957/lean-prover-data` (elaboration under **4.9.0-rc1**) | various → 4.9 (a *backward* port) | WB 92,503/96,209 = 96.1% · NuminaMath-LEAN 17,656/32,462 = **54.4%** · Kimina 5,107/5,489 = 93.0% · Goedel-Pset 2,000/2,000 · NuminaMath-LEAN-Sol 61,136/73,089 = 83.6% · Nemotron 6,679/8,583 = 77.8% | – |

How to read these numbers: NuminaMath-LEAN's 54% under 4.9 reflects *backward* incompatibility, because the statements were written for Mathlib v4.15. Forward survival to 4.34.1 is governed by §2.1.

### 2.3 Static breaker scan [M] (300 rows per corpus)

| Corpus (field scanned) | `∑/∏ x in` | `Complex.abs` | `Matrix.dotProduct` | per-module `import Mathlib.X` | median length (chars) | Proof side: old `div_le_iff` family | Proof side: `native_decide` |
|---|---:|---:|---:|---:|---:|---:|---:|
| `internlm/Lean-Workbook` (`formal_statement`) | **32 (10.7%)** | 0 | 0 | 0 (no header) | 139 | – | – |
| `Goedel-LM/Goedel-Pset-v1` | 12 (4.0%) | 2 (0.7%) | 0 | 0 | 515 (with header) | – | – |
| `Goedel-LM/Lean-workbook-proofs` (`full_proof`) | 12 (4.0%) | 0 | 0 | 0 | 1,301 | **26 (8.7%)** | 0 |
| `project-numina/NuminaMath-LEAN` | 7 (2.3%) | 1 | 1 | 4 (1.3%) | 386 | 0 | **8 (2.7%)** |
| `project-numina/Kimina-Prover-Promptset` | 12 (4.0%) | 0 | 0 | 8 (2.7%) | 313 | – | – |
| `FrenzyMath/Herald_statements` | 7 (2.3%) | 1 | 0 | 0 | 215 | – | – |
| `kfdong/STP_Lean_0320` (`prompt`/`target`) | 25 (8.3%) | 3 (1.0%) | 0 | 8 (2.7%) | 299 | **57 (19.0%)** | 0 |
| `deepseek-ai/DeepSeek-Prover-V1` | 13 (4.3%) | 0 | 0 | 0 | 169 | 0 | 0 |
| `m-a-p/FineLeanCorpus` (`lean_code`) | 12 (4.0%) | 0 | 0 | 3 (1.0%) | 186 | – | – |
| `Goedel-LM/RL_dataset_V2` (`messages`) | 26 (8.7%) | 4 (1.3%) | 0 | 0 | 1,107 | – | – |
| `openbmb/FormalVerse` | 17 (5.7%) | 0 | 0 | **300 (100%)** | 267 | – | – |
| `nvidia/Nemotron-Math-Proofs-v1` (`lean` config) | 2 (0.7%) | 0 | 0 | 0 (separate header) | 192 | – | – |
| `robertboy18/…-Lean-v4.34.1` (`statements`) | **0** | 0 | 0 | 0 | 502 | – | – |
| `davinci-prover/agentic-prover-RL-env` (4.35-native) | 0 | 0 | 0 | 68 (22.7%) | 1,531 | – | – |
| `ChristianZ97/NuminaMath-LEAN-satp-v4.27` | 0 | 0 | 0 | 1 | 164 | – | – |
| `FrenzyMath/Herald_proofs` | 0 | 0 | 0 | 0 | 131 | 0 | 0 |
| `SphereLab/FormalMATH-All` (**eval**) | 9 (3.0%) | 0 | 0 | 10 (3.3%) | 203 | – | – |

Additional observations: the first `m-a-p/OProofs` row uses `native_decide` [V, `first-rows`], and one Lean-3 `λ x,` appeared in `RL_dataset_V2` [M].

### 2.4 Exact migration shims (apply in order, record a flag per row, then re-elaborate on 4.34.1)

1. **S1 header normalization.**
   - Replace every `import Mathlib.*` and `import Aesop` line with `import Mathlib` and `import Aesop`.
   - Keep the row's own `open …`, `namespace`, `variable` and `set_option` lines verbatim. Do **not** inject the Goedel `open BigOperators Real Nat Topology Rat` line into rows that lack it, because injected opens change name resolution (`π`, `sqrt`, `exp`). viai957 found 4 miniF2F-valid items with an ambiguous `π` [V].
   - Rewrite `set_option maxHeartbeats 0` to a finite cap such as `400000`.
   - Keep the lab's `autoImplicit false` and drop rows that fail only because of it.
2. **S2 big operators.** Rewrite `([∑∏])(\s*)([^,∈∑∏]+?)\s+in\s+` to `\1\2\3 ∈ `, applying it to binder positions only. This is a pure notation change and preserves meaning [V-local].
3. **S3 complex absolute value.** Rewrite `Complex.abs <atom|(…)>` to `‖…‖` using a balanced-paren parser. `Complex.abs z = ‖z‖` held definitionally in older Mathlib, so this is meaning-preserving and matches the port in §2.2 [V].
4. **S4.** `Matrix.dotProduct` → `dotProduct` (and the same for `Matrix.dotProduct_*` lemma names in proofs).
5. **S5.** `Nat.factors` → `Nat.primeFactorsList`.
6. **S6.** Reject rows containing Lean-3 syntax (`λ x,`, `begin … end`).
7. **S7 (proof-side, SFT warm-start data only).**
   - `div_le_iff`→`div_le_iff₀`, `le_div_iff`→`le_div_iff₀`, `lt_div_iff`→`lt_div_iff₀`, `div_lt_iff`→`div_lt_iff₀`. The hypothesis has the same `0 < c` shape.
   - `pow_le_pow_left`→`pow_le_pow_left₀` and `pow_lt_pow_right`→`pow_lt_pow_right₀`. Gate each rename with a preflight `#check`.
   - Then compile, and **drop proofs that still fail. Do not use LLM repair**, because it would inject off-policy text into the EI stream.
8. **S8 soundness.** Reject `native_decide`, `decide +native`, `Lean.ofReduceBool`, `sorry`/`admit`, extra `axiom`/`opaque`/`macro`/`elab`, and `set_option debug.*`. This matches the lab's 3-axiom allowlist and the `lean4export`→`nanoda` replay.
9. **S9 statement lock.** Each candidate must elaborate to a target whose `pp.all` type equals the type of the (shimmed) canonical statement compiled on its own. This is the robertboy18 and Goedel-V3 rule, and the F02 spec's "proof of the original Lean declaration's type in two fresh replays".

**Expected statement survival on 4.34.1 [U, derived from §2.1–2.3].**

| Corpus | Raw → after S1–S6 | Basis |
|---|---|---|
| Lean-Workbook | ~85–89% → **~94–97%** | §2.3 scan plus banach1729 94.1% and viai957 96.1% |
| Goedel-Pset / STP / RL-V2 | ~86–92% → ~95–98% | |
| NuminaMath-LEAN / Kimina | ~90–94% → ~96–98% | |
| FormalVerse | ~55–80% (module renames) → ~93–97% after S1 | |
| FineLeanCorpus / DeepSeek-V1 | ~90–94% → ~96% | |
| Nemotron-4.34.1 port | ~100% (pinned) | Re-verify locally anyway |
| Herald / OBT (Mathlib-derived, v4.11-era) | ~60–80% | Many referenced Mathlib names were renamed after 2024-09 |

---

## 3. Master table: standalone statement pools (training candidates)

Column notes. *#stmts* means unique statements where known; otherwise rows. *Stand.* means standalone: the item compiles with `import Mathlib` plus a header. The *4.34.1* column gives the survival estimate after shims, from §2.4. *Band* is the difficulty band. *F01 p@16* is the estimated pass@16 for the 1.5B F01 [U], derived in §5. *Contam.* is the contamination warning.

| # | Exact ID @ SHA | #stmts / rows | License | Orig. Lean | Stand. | 4.34.1 (shims) | Band | F01 p@16 raw → filtered | Contam. vs miniF2F / ProofNet / Putnam / FormalMATH / Mathlib | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | **`robertboy18/Nemotron-Math-Proofs-Lean-v4.34.1`** @`d0de90c015` [V] | 368,218 statements (305,984 mathstack + 62,234 AoPS); 421,675 proofs over 121,586 statements [V] | CC-BY-SA-4.0 [V] | **4.34.1 + Mathlib d13f23b** [V] = lab pin [V-local] | Yes, full files [V] | ~100%; re-verify | Olympiad (AoPS) / undergrad (MSE), proof-style | **1–3% raw → 4–10%** on the AoPS + proved + envelope slice | Nvidia states semantic dedup and benchmark decontamination [V card]. viai957's 9-stage check flagged 41/8,624 upstream rows: miniF2F-test 9, valid 1, MOBench 25, ProofNet 3+3 [V]. Mathstack rows are the ProofNet-adjacent risk. | **EI1 core (native).** Legal review needed for SA terms. LLM-repaired proofs are SFT-only. |
| 2 | **`Goedel-LM/Goedel-Pset-v1`** @`79fc4fbe87` [V] | 1,732,594 rows [V]; ~1.43M single-`sorry` eligible [V viai957] | MIT in `LICENSE`; card field empty [V] | 4.9.0-rc1 era [S] | Yes (`import Mathlib`, `Aesop`) | ~95–98% (S1–S3; 4% `∑ in`, 0.7% `Complex.abs` [M]) | Numina autoformalized: HS → olympiad, many computational | **8–14% → 15–35%** with envelope filter | **17/18 miniF2F test/valid** (informal), 18 miniF2F + 0 ProofNet + 0 Putnam by Lean header, **126 FormalMATH header** and 9 informal matches [V-lab]. Putnam informal 24 [V-lab]. | **EI1 core.** Top yield source for F01. |
| 3 | **`internlm/Lean-Workbook`** @`2e066e310b` [V] | 57,231 WB + 82,893 WB+ = 140,124 (JSON) [V card]; parquet `wkbk_1009` has 25,214 rows: **18,985 `proved` / 6,229 `disproved`** [V stats] | Apache-2.0 [V] | **v4.8.0-rc1** [V card] | Yes | ~94–97% (**10.7% need S2** [M]) | Contest inequalities and algebra; many **false** statements | **2–5% raw → 8–15%** on proved subsets | Formalizer trained on **all miniF2F + ProofNet** [V-lab, paper §4.1]. Informal miniF2F 1 test / 2 valid; Lean-header 6/0/0; FormalMATH header 51 [V-lab]. | **EI1** (proved ∪ Goedel-solved IDs only). Drop all 6,229 `disproved`. |
| 4 | `Goedel-LM/Lean-workbook-proofs` @`b731852af8` [V] | 29,750 proofs ("29.7K", DeepSeek-V1.5 environment) [V] | MIT in `LICENSE` [V-lab, Wave 8] | 4.8/4.9 [S]; 4.27 port 94.1% [V] | Yes | Proofs ~85–92% after S7 (8.7% old `div_le_iff` [M]) | WB solved subset | **8–15%** (statements) | As WB | Use as the **known-provable WB ID list** and for SFT warm-start (after S7, compile filter). |
| 5 | `kfdong/STP_Lean_0320` @`8759699c72` [V] (also `STP_Lean` @`30a52fa0b6`, 1,738,754 rows; `STP_Lean_SFT` @`7166a1964c`, 235,430 rows) | 3,262,558 rows: **`['conjecture']` 2,751,225 · `['statement']` 404,412 · `['mathlib']` 106,921**; iteration 0–47 (median 25) [V stats] | MIT [V] | 4.9-rc1 (DeepSeek-V1.5 environment) [S] | Yes except `mathlib` | Statements ~95%. Proofs: **19% old `div_le_iff` family** [M] | Conjectures were "barely provable" for STP-7B when generated [V abstract] | **8–20%** for statements and iteration ≤10 conjectures | WB-derived (inherits WB teacher exposure). `['mathlib']` is Mathlib → memorization for F01. STP abstract: 28.5% of WB proven with 51.3B tokens generated [V]. | **EI1 secondary.** Exclude `['mathlib']`. Cap conjecture share; many are near-duplicates. |
| 6 | **`project-numina/NuminaMath-LEAN`** (redirect from `AI-MO/`) @`51fa67f1f6` [V] | 104,155: author `autoformalizer` 84,003 / `human` 20,152; `complete` human proofs 9,475 [V stats] | Apache-2.0 [V] | **Mathlib v4.15.0** [V card] | Yes | ~96–98% | Olympiad-heavy; Kimina-72B RL win-rate: **62.8% never solved, 8.2% always** [M, n=500 shown] | **2–5% raw → 10–20%** at win_rate ≥0.5 | **HIGHEST RISK.** 74/244 miniF2F-test and 106/244 valid (informal), **729/5,560 FormalMATH** informal and 647 header matches, 286/500 MATH-500, 8 Putnam [V-lab]. `source` includes **`math_test` 1,490 · `amc_aime` 1,875 · `olympiads_ref` 3,311** [V]. Overlaps MOBench IMO problems. | **EI2 only, after** dropping `source ∈ {math_test, amc_aime, olympiads_ref}` plus 9-stage decontamination. |
| 7 | `project-numina/Kimina-Prover-Promptset` @`3009c548d9` [V] | 24,418: `synthetic` 10,031 / `autoformalizer` 7,698 / `human` 6,689 [V stats] | Apache-2.0 (prose; no card tag) [V] | v4.15 [S] | Yes | ~96% | **Hard by construction**: win_rate ≤0.5 for Kimina-72B, plus Gemini variants and duplicated hard items [V card] | **0–2% (floor)** | 1 miniF2F + 1 ProofNet Lean header; informal 0/0 [V-lab]. Gemini rewrites defeat text filters. | **Do not use for 1.5B EI.** 7B GRPO tail only. |
| 8 | **`Goedel-LM/RL_dataset_V2`** @`5c99dce377` [V] | 98,632: `lean4_completion` 49,994 / `lean4_revision` 48,638 [V stats]. IDs like `OMR_problem_*` [V rows] | Apache-2.0 [V] | 4.9.0-rc1 [V paper] | Yes (statement in prompt) | ~95% (8.7% `∑ in`, 1.3% `Complex.abs` [M]) | Hard. Qwen3-8B at n=8 on 61,992 rows: **57.2% 0/8, 33.0% 1–6/8, 9.8% ≥7/8** [V, `formalmathatepfl/rl_data` card] | **1–4% raw → 8–15%** on the "easy" ≥7/8 band | Goedel lineage (Numina, OpenMathReasoning). `EmpyreanAether/goedel-v2-lean4-curriculum` (76,706 rows, Apache-2.0) adds judged difficulty bands [V]. | **EI2 / GRPO** (completion subset; easy and in-band bands). |
| 9 | **`m-a-p/OProofs`** @`d3bb4410c8` (= `OProver/OProofs` @`3bae0c0615`) [V] | 6,804,694 proof rows; **~1.77M statements** [V arXiv 2605.17283] | Apache-2.0 [V] | **Lean 4.15.0** (Kimina server) [V paper] | Mostly | ~93–97% (estimated) | All have verified proofs from strong provers (CPT/SFT/RL corpus) | **5–12% raw → 15–25%** on short statements | Built from NuminaMath-LEAN, WB, Leanabell, Goedel-Pset and CriticLean autoformalized web data [V paper]. **No decontamination statement found** in the paper HTML [V grep]. Inherits Numina, WB and Goedel exposure. Proofs include **`native_decide`** [V]. | **EI2 statement lake** (dedup against everything). Proofs are SFT-only after S8. |
| 10 | **`openbmb/FormalVerse`** @`8200c0e4ff` [V] | 366,568 rows; sources: Lean-Workbook 120,261 · NuminaMath 95,285 · DeepMath 41,784 · DeepTheorem 36,885 · AceReason 28,480 · OpenR1 26,483 · Principia 16,554 · Textbook 836 [V stats] | Apache-2.0 [V] | **Lean 4.21.0** [V paper] | Yes, but **100% per-module imports** [M] | ~93–97% after S1 | Topics: Inequalities 108,980 · Algebra 60,998 · Geometry 41,813 · **Arithmetic 39,619** … [V] | **5–10% raw → 15–25%** (Arithmetic/Algebra) | Re-formalizes WB, Numina and OpenR1 problems, so it **inherits their miniF2F/AIME exposure**. Statement-only (gpt-oss-120b). | **EI2** (Arithmetic, Algebra and Number Theory after decontamination). |
| 11 | `m-a-p/FineLeanCorpus` @`e32e721f08` [V] | 509,358 rows; AoPS 350,714 · DeepMath 45,853 · NuminaMath-TIR 45,152 · DeepTheorem 31,409 · DeepScaleR 22,360 · DAPO 8,868 · Omni-MATH 1,181 … [V stats]; difficulty 0–10 (mean 3.33) [V] | Apache-2.0 (README; no card tag) [V] | v4.15 [S] | Yes | ~96% | **79.19% human-judged semantic accuracy** [V card] | **4–8% raw → 10–20%** at difficulty ≤2 | DeepScaleR, DAPO and Omni-MATH sources carry AIME/AMC exposure (DAPO matches 48 miniF2F records informally [V-lab]). Drop those sources for eval hygiene. | **EI1 tail / EI2.** About 21% of statements may be unfaithful or false. |
| 12 | `deepseek-ai/DeepSeek-Prover-V1` @`1ee889f608` [V] | 27,503 statement+proof rows [V] | **"other"** (custom DeepSeek terms) [V] | 2024 Lean 4 [U] | Yes (separate `header`) | ~95% (4.3% `∑ in` [M]) | Proved by DSP-V1 | **10–20%** | Autoformalized HS/undergrad competition problems. Unknown decontamination. | **Optional** (legal check). Small marginal value next to Goedel. |
| 13 | `HangHor/RL-Goedel-Pset-Level-4-5` @`0c5883005d` [V] | 46,290 rows [V] | MIT [V] | Goedel 4.9 [S] | Yes | ~95% | Harder Goedel subset (Level 4–5) | **1–4%** | viai957: 192/39,812 flagged (miniF2F-test 82, valid 109, MOBench 31) [V] | 7B / EI2 only. |
| 14 | `iiis-lean/NuminaMath-LEAN-Sol` @`d205284157` [V] | 81,311 rows [V] | Apache-2.0 [V] | v4.15 (**no compile check**) [V card] | Yes | ~96% | As Numina, plus NL solutions | as #6 | As #6. viai957: 783/73,872 flagged [V] | Prefer upstream #6 with the source filter. |
| 15 | `ChristianZ97/NuminaMath-LEAN-satp-v4.27` @`3e5030a4b2` [V] | 75,008 rows; every statement elaborates on **4.27.0** / Mathlib `a3a10db` [V] | Apache-2.0 [V] | **4.27.0** [V] | Yes (`:= by`) | ~98% (0 breakers [M]) | As Numina | as #6 | As #6 (carries `math_test` and other sources, with no `source` column) | Useful **pre-ported** Numina mirror, but it lacks a `source` column, so join to #6 by statement to filter. |
| 16 | `JWei05/olympiad-lean-geometry-combinatorics` @`3656c60208` [V] | 2,500 + 2,500; tiers: Compfiles (8 geometry / 114 combinatorics), FineLean difficulty 6–10 [V] | Apache-2.0 [V] | **4.27.0** [V] | Yes | ~98% | Hard (geometry and combinatorics) | **0–1%** | Tier 1 is Compfiles IMO/USAMO → **MOBench/CombiBench overlap** | Eval-adjacent; **exclude tier 1**; 7B only. |
| 17 | `davinci-prover/agentic-prover-RL-env` @`6ec4281d22` [V] | 4,030 tasks: Nemotron-v3-RL 2,266 · oproof 1,525 · goedel 237 · RL-V2 2; easy 1,313 / medium 1,696 / hard 1,021 [V stats] | Per-row: cc-by-4.0 for 2,266; others unspecified [V] | **4.35.0** (card, Mathlib `56a00585`) vs **v4.26** (paper) [V both] | Yes (long, with NL comments) | ~97% | Teacher-cost labels | **2–8%** (easy) | Paper reports decontamination plus "confirmed benchmark overlaps detected before decontamination" (Table 7) [V HTML] | GRPO candidates (easy and medium) after re-verifying on 4.34.1. |
| 18 | `FrenzyMath/Herald_statements` @`d8d849682e` [V] | 579,883 NL–FL rows [V] | Apache-2.0 [V] | **4.11.0** [V card] | Semi (Mathlib context) | ~60–80% | Mathlib theorems | High, but **memorized** | **100% Mathlib → F01 exposure** (CPT on Mathlib v4.34.1) | **Exclude** from EI yield. Use only as autoformalization data. |
| 19 | `FrenzyMath/Herald_proofs` @`2d31b459df` [V] | 44,553 rows [V] | Apache-2.0 [V] | 4.11.0 [V] | Context-dependent (`header`, `variable` blocks) | ~60–80% | Mathlib | n/a | Mathlib | SFT/NL-proof only. |
| 20 | `internlm/Lean-Github` @`22220a1073` [V] | 218,866 tactic rows, about 29K theorems from 100+ repos [V] | Apache-2.0 [V] | Mixed 2024 [V] | **Context-dependent** (tactic states) | Low | Repository theorems | n/a | GitHub, including Mathlib forks and benchmark repos | Not for EI statements. |
| 21 | LeanDojo Benchmark 4 (Zenodo [S]; HF mirrors such as `1337xyz1337xyz/leandojo-benchmark4-v10` and `charliemeyer2000/leandojo_benchmark_lean4_17_0` [V existence]) | ~100K+ Mathlib theorems [S] | CC-BY [S] | Mathlib snapshots | Context-dependent | Low | Mathlib | n/a | **Mathlib → memorization** | Exclude. |
| 22 | `RickyDeSkywalker/OpenBootstrappedTheorem` (TheoremLlama OBT) @`ea5d734a69` [V] | gated rows (datasets-server 401) [V] | cc-by-2.0 tag [V] | 2024 Mathlib [U] | Semi | ~60–80% | Mathlib, NL-aligned | n/a | **Mathlib** | Exclude from EI. |
| 23 | `stoney0062/Leanabell-Prover-Formal-Statement` @`8958e75918` [V] | 1,133,283 rows [V] | **None** (card returns 404) [V] | ? [U] | Yes | ? | Mixed | ? | Unknown | Skip (no license). |
| 24 | `minimario/Goedel-Pset-v1-Solutions` @`1ab42bb5e9` [V] | 1,196,363 rows [V] | **None**, no card [V] | ? | ? | ? | Possibly a mirror of the non-public "Pset-solved" set [U] | ? | Unknown provenance | Skip. |
| 25 | `BertilBraun/lean4-search-grpo-qwen3.5-4b` @`8d019b5844` [V] | ~59K verified statements in `verified_pool/` [V card] | "other" [V] | 4.24–4.34 [S] | Yes | High | Qwen3.5-4B search probe: 40%→61% at 16 expansions on held-out pool items [V] | 10–25% [U] | Evaluated on miniF2F-*valid* only. Pool provenance is mixed (`LICENSE_SOURCES.md`). | Optional. Check licenses per source. |

### 3.1 Proof / SFT / RL corpora (not statement pools; for warm-start or replay)

| ID @ SHA | Size | License | Lean | Use for F01 | Notes |
|---|---|---|---|---|---|
| `Goedel-LM/SFT_dataset_v2` @`da71b450f7` [V] | 1,745,010 rows [V] | Apache-2.0 [V] | 4.9.0-rc1 [V] | SFT warm-start only after S1–S8 compile filtering | Long CoT plus proof plans. Prompt format differs from F01's. |
| `nvidia/Nemotron-Math-Proofs-v1` @`3b328da00f` [V] | `lean` config 219,516 rows. Card: about 580K NL problems, about 550K statements, about 900K traces [V] | CC-BY-SA-4.0 [V] | 4.12 (per port card) [S] | Use the #1 port instead | gpt-oss-120b statements; Goedel-V2-32B proofs [V]. |
| `PrincetonPLI/Goedel-Prover-V3-train` @`2205e19311` [V] | iter1 2,733 train / 53 val; iter2 4,693 / 79; up to 240K tokens per sample [V] | CC-BY-SA-4.0 [V] | **4.34.0** / Mathlib v4.34.0 [V]; repo `lean_server/lean-toolchain` v4.34.0 [V] | **No** for whole-proof 1.5B training. The task keys (`numina/…`, `nemotron/…`) give an *olympiad-filtered* statement list. | Teacher is DeepSeek-V4.1-Flash; agentic bash harness. |
| `m-a-p/FineLeanCorpusProof` @`4fd1549026` [V] | DeepSeek-Prover-V2-7B CoT best-of-n proofs (gated) [V files] | none [V] | ? | Skip | – |
| `stepfun-ai/StepFun-Formalizer-Training` @`298c1ea067` [V] | 188,411 rows (NuminaMath-Formal-SFT-183K + **RL-6K**) [V] | Apache-2.0 [V] | 4.15.0 [V] | **Ban the RL-6K file.** The 183K Kimina-autoformalized rows are Numina-exposed. | Card: RL-6K "including MiniF2F, ProofNet, PutnamBench, Compfiles and FormalMATH" [V]. |
| `formalmathatepfl/rl_data` @`cbccf5628e` [V] | train 65,221 (entirely `Goedel-LM/RL_dataset_V2` [V stats]); `train_mixed` 40,932; validation 429 [V] | unspecified [V] | 4.15 [S] | Use the **difficulty bands as metadata**; join to the upstream Apache rows | Qwen3-8B 8-sample bands (§0 item 5) [V]. |
| `EPFL-LARA/lean-world-model-sft` @`a6c97d639d` [V] | train 2,763,895 / test 623,741 [V] | Apache-2.0 [V] | 4.15 [S] | Optional verifier/critic data | – |
| `viai957/lean-prover-data` @`0931c25213` [V] | `supply_v1` 111,016 decontaminated, elaborated (4.9) statements; 2,000-row pool with Goedel-V2-8B verdicts [V] | CC-BY-SA-4.0 (whole repository) [V] | 4.9.0-rc1 [V] | **Reuse its 9-stage decontamination recipe and reports.** Do not reuse its eval files. | It reports PutnamBench was **not** decontaminated [V]. |
| `banach1729/goedel-workbook-lean427` @`4049a8c4c2` [V] | 29,750 files (28,016 compile on 4.27) plus 60,341 tactic pairs [V] | Apache-2.0 [V] | **4.27.0** [V] | Best pre-ported WB proof warm-start (closest to 4.34) | Median proof depth 1 [V]; short `nlinarith` proofs fit the F01 envelope. |

---

## 4. Benchmarks and eval-only sets (blocklist; never train)

| ID (pin) | Size | License | Lean pin | Stand.? | F01 expectation | Notes |
|---|---|---|---|---|---|---|
| miniF2F: `yangky11/miniF2F-lean4` (GH), `google-deepmind/miniF2F` (GH), `roozbeh-yz/miniF2F_v2` @`065cb8057c` (v2s/v2c), `project-numina/minif2f_test`, `Tonic/MiniF2F`, `cat-searcher/minif2f-lean4` | 244 test + 244 valid [V] | MIT / Apache-2.0 [V] | **v4.24.0** / **v4.27.0** (GH `lean-toolchain`) [V] | Yes | v2s 8.6% at k=4 [V-lab] | Index **all variants and both splits**. |
| ProofNet: `hoskinson-center/proofnet` (Lean 3), `PAug/ProofNetSharp` @`a8da405fbd` (185/186), `PAug/ProofNetVerif`, **`marcusm117/ProofNet-Verified`** @`d59f3966bd` (367) | 371 → 367 [V] | MIT / Apache-2.0 [V] | ProofNet#: 4.7–4.16-rc2 [V card]; **ProofNet-Verified 4.34.0** [V GH] | Yes | 0.8% at k=4 [V-lab] | Critical against Nemotron *mathstack* and Herald/Mathlib. |
| PutnamBench `trishullab/PutnamBench` (GH; HF `amitayusht/PutnamBench` is stale at 522 rows) | **672 Lean 4 problems** (1962–2025) [V README] | Apache-2.0 for Lean (README) [V] | **v4.33.1** (`lean4/lean-toolchain`) [V] | Yes | 0% | Authors ask people not to write proofs [V]. viai957 confirms PutnamBench was absent from its decontamination index [V]. Add it. |
| FormalMATH `SphereLab/FormalMATH-All` @`8eea2550f1` / `-Lite` @`75e91a8357` | 5,560 / 425 [V]; sources olympid 2,409 · omni 1,210 · blue_prove 703 · blue_quant 396 · aime 371 · u-math 358 … [V stats] | MIT (HF), Apache-2.0 (GH) [V] | v4.15 [S] | Yes | Lite 2–6% [U] | Numina overlap 729 [V-lab]. OProofs lists FormalMATH in its comparison table; inclusion in OProofs is [U]. |
| CombiBench `project-numina/CombiBench` @`882ba08bef` | 100 [V] | MIT [V] | GH `lean/lean-toolchain` **v4.24.0** [V] (sibling report's v4.15 reflects the older HF copy [S]) | Yes | 0–1% | IMO 2024 P3/P5 are in `mathlib4/Archive` [V card] → Mathlib exposure. |
| FATE `frenzymath/FATE-{M,H,X}` | **150 / 100 / 100** [V README] | MIT [V] | **v4.28.0** each [V] | Yes | FATE-M 0–3%; H/X 0% | **Correction:** the master portfolio's "FATE-M 339/350" must mean all of FATE; FATE-M alone has 150 [V]. |
| MathOlympiadBench `Goedel-LM/MathOlympiadBench` @`1397f5ece2` | 360 (158 IMO, 131 ISL, …) [V] | Apache-2.0 [V] | Compfiles (now 4.37-rc2) / IMOSLLean4 (4.35.0) [V] | Mostly (225 start with `def`) [V viai957] | 0% | Overlaps Numina `olympiads_ref` and JWei05 tier 1. |
| DeepSeek-ProverBench @`3b9f067088` | 325 (15 AIME 24/25 + 310 textbook) [V] | empty [V] | 4.9-era [S] | Yes | 1–4% | – |
| `l3lab/miniCTX-v2` @`91bd27f994` | 7 repos × 50 test/valid (FLT 34) [V] | Apache-2.0 [V] | per repo | **Context-dependent** | n/a | **34/50 Mathlib test pairs are in the F01 CPT stream** [V-lab]. |
| `elohn/miniCodeProps` @`a11d7e216e` | 201 [V] | BSD-3 [V] | 2024 | Context (program definitions) | – | Code verification, not math EI. |
| `sunblaze-ucb/verina` @`da39182947` | 189 [V] | Apache-2.0 card; GPL-3.0 in paper [V-lab] | GH **v4.18.0** [V] | Context | – | Code-spec-proof. |
| `google-deepmind/formal-conjectures` (mirror `nielsr/formal-conjectures` @`4e1a4aaba3`) | 9,740 statements / 2,190 files (mirror) [V]; paper: 7,559 (1,642 open) [V] | Apache-2.0 [V] | **v4.33.1** [V] | Context (`FormalConjecturesForMathlib`) | ~0% | Discovery eval. The `research solved` / `textbook` subsets could serve as a 7B dev set. |
| `uw-math-ai/FormalArXiv` @`962166fd0b` | 89 (Aug-2026 arXiv) [V] | other [V] | recent [S] | Context | 0% | – |
| AnnalsChallenge (arXiv 2610.18301) · Lean-GAP (2606.02588, 430 D&F) · MathAdv (2608.25449) · Ineq-Comp `zzzzzhy/Ineq-Comp` (75 seed + variants) · `Formal-Math-Reasoning/ConjectureBench` (457) · `xlr8harder/lean-proof-or-refute-300` · `project-numina/GeometryLeanBench` (122) · `MathArena/putnam_2025` (12, CC-BY-NC-SA) · `humanfia-lab/lean-eval-source` (226; card says do not train) [V] | small | mixed | mixed | mixed | ~0% | **Lean-GAP overlaps ProofNet's Dummit–Foote family.** Treat it as a ProofNet sibling. |
| FormL4 (arXiv 2406.01940) [V paper] | ? | ? | ? | ? | – | No HF repo found by search [U]. Treat as eval if obtained. |

---

## 5. Yield calibration: how the pass@16 numbers were derived [U]

**Anchors.**
- **F01 [V-lab].** F01-SFT-5.5h: miniF2F-v2s solved@4 = 21/244 = 8.6% (12 greedy). ProofNet-Verified 3/364 = 0.8% at k=4. all327 4/327 = 1.2% at k=16. Neon's envelope analysis: every all327 solve had a statement of 26–106 characters, 0 typeclass binders, 0 `∃`, and at most 2 arrows. 80% of miniF2F solves had zero hypotheses.
- **Projecting F01 to k=16.** For low solve-rate models, going from k=4 to k=16 typically multiplies the solve rate by 1.4–1.8. That puts F01's miniF2F-class pass@16 at **about 12–16%**.

**Pool-difficulty transfer.** I multiply F01's miniF2F-class rate by the pool/miniF2F solve ratio observed for stronger models:

| Reference model and pool | Pool solve rate | miniF2F solve rate (same model) | Ratio |
|---|---|---|---|
| Goedel-V2-8B, Goedel-Pset, n=8 | 58.2% | 78.7% | **≈0.74** [V viai957] |
| STP-7B, Lean-Workbook (cumulative) | 28.5% | 65.0% (pass@3200) | **≈0.44** [V abstract] |
| Goedel-Prover (V1), Workbook (cumulative) | 29.7K/140K ≈ 21% | – | – [V] |
| Goedel-Prover series, Goedel-Pset (cumulative) | >800K/1.64M ≈ 49% | – | – [V abstract] |
| Qwen3-8B, Goedel RL-V2, n=8 | 42.8% | – | – (pool built hard) [V] |
| Kimina-72B, NuminaMath-LEAN (during RL) | 37% ever solved | – | – [M] |

Weak models gain *relatively more* on pools that have a computational tail (Goedel-Pset, FineLean difficulty ≤2, FormalVerse "Arithmetic") because F01's competence is concentrated in hypothesis-free numeric goals. Weak models gain relatively less on proof-style pools (Nemotron mathstack, RL-V2, Kimina). That asymmetry is why the filtered columns in §3 diverge from the raw ones.

**Envelope filter (apply before sampling).** Applied to the statement body without its header:
- length ≤ 200 characters;
- at most 2 named hypotheses;
- no `∃` / `∃!`;
- no `[` typeclass binders;
- no `Set.ncard`, `Finset.card` of a filter over a large range, `deriv`, `∫` or `Matrix`;
- the goal must not be `False`.

This should raise yield 2–3× [U], consistent with Neon's Tier-1 projection of 35–60% for procedural items.

**U-shape caveat.** At n=8, 80% of an 8B model's Goedel-Pset pool is 0/8 or 8/8, and a text-only in-band classifier reached AUC 0.52 [V viai957]. **You cannot predict in-band items from text.** Measure them with a cheap k=4 screen.

---

## 6. Contamination: measured overlaps and mandatory decontamination

### 6.1 Measured overlaps

| Pool | miniF2F informal (test / valid) | Lean-header matches (miniF2F / ProofNet# / Putnam) | FormalMATH (informal / header) | Other |
|---|---|---|---|---|
| NuminaMath-LEAN | **74 / 106** | 8 / 0 / 2 | **729 / 647** | MATH-500 286, AIME-panel 31, AIME-24 11, Putnam informal 8 [V-lab]. viai957's 9-stage check flagged 256 miniF2F-test, 205 valid, 327 MOBench (on the -Sol variant) [V]. |
| Goedel-Pset-v1 | **17 / 18** | 18 / 0 / 0 | 9 / 126 | Putnam informal 24 [V-lab]; train_pool re-check flagged 10/2,000 [V viai957] |
| Lean-Workbook | 1 / 2 | 6 / 0 / 0 | 0 / 51 | Formalizer trained on **all** of miniF2F and ProofNet [V-lab] |
| Kimina-Promptset | 0 / 0 | 1 / 1 / 0 | 21 / 16 | Gemini paraphrases evade text filters [V-lab] |
| Goedel RL-L4-5 (`HangHor`) | – | – | – | miniF2F-test 82, valid 109, MOBench 31 of 39,812 [V] |
| Nemotron-v1 sample | – | – | – | miniF2F-test 9, valid 1, MOBench 25, ProofNet 3+3 of 8,624 [V] |
| FormalMATH-All, used as a training source by viai957 | – | – | – | 120/4,757 flagged against miniF2F/MOBench [V]. **FormalMATH is itself a lab eval candidate, so never train on it.** |

### 6.2 Decontamination protocol for F01 / F02-REC (the EI1-v2 gate)

- **D0. Source bans.** Remove: StepFun RL-6K; `humanfia-lab/*`; `iiis-lean/lean-math-formal-corpus`; `viai957` eval files; `JWei05` tier 1; every dataset whose ID matches `minif2f|proofnet|putnam|mobench|combibench|proverbench|formalmath|fate`; Numina `source ∈ {math_test, amc_aime, olympiads_ref}`; FineLean `source ∈ {DeepScaleR, DAPO-Math-17k, Omni-MATH, OnlineMathContest}`.
- **D1. Eval index.** Build it from:
  - miniF2F test and valid, in the v1, v2s and v2c variants, from all Lean ports (488+);
  - ProofNet / ProofNet# / ProofNet-Verified (371);
  - PutnamBench Lean (672) plus Putnam informal;
  - FormalMATH-All (5,560); MOBench (360); CombiBench (100); ProverBench (325); FATE M/H/X (350); miniCTX-v2 (668); FormalArXiv (89); Lean-GAP and Ineq-Comp if used; MATH-500, AIME 24/25 and the AMC panel (informal);
  - the lab's protected OAI rosters (`p2_v3_exclusive_dev_roster`, `f02_dev_preflight_manifest`, and the sealed and forbidden closures), **through the lab's existing blocklist tooling. I did not open those files.**
- **D2. The 9-stage matcher** [V recipe from viai957]. Run in order:
  1. normalized text hash;
  2. signature SHA with the name removed;
  3. α-renamed SHA;
  4. **elaborated-type hash on 4.34.1** (the `pp.all` type), which is the strongest check;
  5. MinHash-LSH over α-renamed Lean tokens (128 permutations, 32 bands, threshold 0.6);
  6. Lean 5-gram containment ≥0.7;
  7. informal exact hash;
  8. informal word 10-gram containment ≥0.2;
  9. informal MinHash ≥0.6.

  In viai957's run, exact hashes caught only 49 of 1,146 flagged rows [V]. **Do not rely on exact matching alone.**
- **D3. Family closure.** Drop every row that shares contest, year and problem number, or source URL or UUID ancestry, with any eval item, including translations and corrected versions (per Astra's rule).
- **D4. Mathlib exposure.** Tag rows derived from Mathlib or Archive (Herald, OBT, LeanDojo, Lean-Github, STP `['mathlib']`, Mathlib-extracted OProofs rows, CombiBench IMO 2024 P3/P5) as `memorized`. Exclude them from EI yield and from any "unseen" claim.
- **D5. Faithfulness and triviality.** Run a cheap kernel screen of `simp_all`, `norm_num`, `omega`, `decide` and `positivity` at 2 s each.
  - If the statement closes, mark it `trivial` and cap the trivial share at ≤20% of an EI batch.
  - Also try proving the negation or an inconsistency of the hypotheses with `simp_all; linarith`. If that succeeds, mark the statement `vacuous/false` and drop it.

  The Lean benchmark audit (arXiv 2606.29493) reports 4,833 findings, including 398 mechanically certified defects, across 5 benchmarks [V]. Autoformalized pools are worse.
- **D6. Soundness.** Apply S8 and S9 (§2.4) together with the lab's `lean4export`→`nanoda` replay and the 3-axiom allowlist. Require two fresh replays, as in the F02 spec.

---

## 7. Ranked EI1-v2 / EI2 / GRPO curriculum for a 1.5B Lean 4.34.1 prover

The lab's throughput figure is ~3.5 s per check across 24 workers, about **24.7K checks/hour** [V-lab, master portfolio]. All yields below are [U] and must be replaced by the §7.1 screen results.

### 7.1 Step 0: calibration screen (about 35 CPU-minutes)

Sample 500 decontaminated, shimmed, envelope-filtered statements from each of the 7 candidates:
1. Goedel-Pset-v1
2. Lean-Workbook `proved`
3. STP_Lean_0320 `statement`
4. Nemotron-4.34.1 `aops`
5. FineLeanCorpus difficulty ≤2
6. FormalVerse `Arithmetic`
7. RL-V2 `completion`

Run F01 with the production prompt and header at k=4 (14K checks). Allocate the EI1-v2 budget in proportion to `solved@4 × remaining pool size`, with a 10% floor per pool to keep diversity. This also guards against a repeat of the EI1-v1 header and prompt mismatch (0/500).

### 7.2 EI1-v2 (escape the floor; about 12K statements, k=16, ~192K checks ≈ 7.8 h, or about 6.5 h with stop-on-first-success for the harvest)

| Rank | Source (pin) | Statements | Filters | Est. p@16 | Est. new solves |
|---|---|---:|---|---:|---:|
| 1 | `Goedel-LM/Goedel-Pset-v1` @`79fc4fbe87` | 4,000 | Single `:= by sorry`; S1–S3; envelope; D0–D5 | 15–35% | 600–1,400 |
| 2 | `internlm/Lean-Workbook` @`2e066e310b`, restricted to `status=proved` (18,985) ∪ IDs in `Goedel-LM/Lean-workbook-proofs` @`b731852af8` | 2,500 | Drop the 6,229 `disproved`; S2 mandatory (10.7%) | 8–15% | 200–375 |
| 3 | `kfdong/STP_Lean_0320` @`8759699c72`, `tag ∈ {['statement'], ['conjecture'] with iteration ≤10}` | 2,000 | Exclude `['mathlib']`; near-duplicate dedup against #2 | 8–20% | 160–400 |
| 4 | `robertboy18/Nemotron-Math-Proofs-Lean-v4.34.1` @`d0de90c015` (statements), `source=aops` ∪ the 121,586 proved UUIDs | 2,000 | Re-verify statement elaboration locally; envelope; MinHash against ProofNet | 4–10% | 80–200 |
| 5 | `m-a-p/FineLeanCorpus` @`e32e721f08`, `difficulty ≤ 2` | 1,500 | D0 source bans; D5 faithfulness screen | 10–20% | 150–300 |
| | **Total** | **12,000** | | **≈10–22%** | **≈1.2–2.7K** |

**SFT on the harvest.**
- Train on completion tokens only, with at most 4 distinct proofs per statement.
- Exclude statements solved 16/16, as viai957 does with 8/8; they carry no signal.
- Keep a replay mix with the original SFT. Neon recommends about 22% structured replay to stop the NetConfEval and GSM8K regressions [V-lab].
- Optionally use weight averaging toward the parent, e.g. 0.3 × parent + 0.7 × fine-tuned, following Goedel-V2 and viai957 [V].

### 7.3 EI2 (raise difficulty; about 15K statements, k=16)

| Rank | Source (pin) | Share | Filters | Est. p@16 |
|---|---|---:|---|---:|
| 1 | EI1-v2 *near-misses*: unsolved statements whose best candidate failed only on its final tactic or a timeout, plus statements solved 1–3/16 | 25% | Re-sample at k=32 | 10–25% |
| 2 | `Goedel-LM/RL_dataset_V2` @`5c99dce377`, `lean4_completion`, joined to the `formalmathatepfl/rl_data` / `EmpyreanAether/goedel-v2-lean4-curriculum` bands; take the **easy (≥7/8) and in-band** rows | 20% | Use the band labels only as metadata; S2/S3 | 5–15% |
| 3 | `project-numina/NuminaMath-LEAN` @`51fa67f1f6`, `win_rate ≥ 0.5`, source-filtered (D0), or the pre-ported `ChristianZ97/…-satp-v4.27` joined back by statement | 20% | **Aggressive D2/D3** | 8–20% |
| 4 | `m-a-p/OProofs` @`d3bb4410c8` *statements* (dedup against everything above) | 15% | Envelope; ignore its proofs (`native_decide`) | 10–20% |
| 5 | `openbmb/FormalVerse` @`8200c0e4ff`, `topic ∈ {Arithmetic, Algebra, Number Theory}`, source ≠ Lean-Workbook (dedup) | 10% | S1 (100% per-module imports) | 10–20% |
| 6 | Nemotron-4.34.1 `mathstack` (proved UUIDs) | 10% | Strict ProofNet and Lean-GAP MinHash | 2–6% |

Blended estimate: **≈7–15%** [U].

### 7.4 GRPO (after EI2; group size G = 8–16)

- **Prompt pool.** Use only statements with an **observed** F01-EI2 rate between 1/16 and 12/16: the in-band rows of EI1-v2 and EI2, about 3–6K prompts [U]. Top up with `davinci-prover/agentic-prover-RL-env` (easy and medium, re-verified on 4.34.1) and the Goedel RL-V2 in-band bands. Re-screen every prompt at k=8 before each GRPO epoch, because band drift is fast.
- **Reward.** Binary: elaboration on 4.34.1 with S8/S9, the `nanoda` replay and the 3-axiom allowlist. Use no partial credit for "99% solved" proofs. The Neon conclusion-drop failure mode belongs in SFT repair, not in reward shaping.
- **Exclude.** False and `disproved` statements (they give 0 reward and no gradient), Kimina-Promptset for the 1.5B (floor), and anything tagged `memorized`.
- **For `F02-REC`.** Use the same pools. Report both equal-candidate and equal-FLOP accounting, per the master portfolio. Multi-hypothesis "Tier-2" items, with 2–4 hypotheses and multi-step algebra, are the best probes of recurrent depth R=2/4.
- **For a 7B variant** (for example `F03-7B` with a Goedel-V2-class start): expect yields 2–4× higher. Kimina-Promptset, `HangHor` L4-5 and the RL-V2 hard band then become usable.

---

## 8. Differences from other lab documents

| Claim | Status from this audit |
|---|---|
| Sibling `wave11_hf_2025_2026_lean4_datasets_neon.md` ranks **NuminaMath-LEAN + Kimina #2** for F01 | **I demote both.** Kimina is RL-filtered hard (win_rate ≤0.5 for 72B; floor for 1.5B) [V card]. Numina carries `math_test`/`amc_aime`/`olympiads_ref` rows and 74/244 miniF2F-test [V, V-lab]. It belongs in EI2 only after D0–D3. |
| Sibling lists OProofs Lean as "v4.15–v4.27 mixed" | The OProver paper states verification on **Lean 4.15.0** (Kimina server) [V]. |
| Sibling lists CombiBench Lean as v4.15.0 | The GitHub HEAD `lean/lean-toolchain` is **v4.24.0** [V]. The HF copy may be older. |
| `davinci-prover` Lean version | The card says **4.35.0** (Mathlib `56a00585`); the paper says **v4.26** [V both]. Pin per row. |
| Master portfolio: "`FATE-M` (339/350 host-verified)" | FATE-M has **150** items; FATE M+H+X = 350 [V README]. The 339/350 count presumably refers to all of FATE. |
| Requested `FrenzyMath/STP_Lean`, `internlm/Lean-Workbook-Plus`, `Goedel-Pset-v1-solved`, `Goedel-Pset-v2`, DeepSeek-V2 subgoal sets | **Not public** [V HTTP 401 and org listings]. The correct locations are `kfdong/STP_Lean*` and the WB+ split inside `internlm/Lean-Workbook`. |
| Goedel-Pset / Lean-workbook-proofs license | The **MIT LICENSE file exists**; the card field is empty [V-lab Astra W8; file present in the repo listing, V]. Neon W8's "missing LICENSE" is superseded. |

---

## 9. Licensing quick reference (training use; not legal advice)

| Category | Datasets |
|---|---|
| **Permissive** | Lean-Workbook, NuminaMath-LEAN, Kimina-Promptset (prose), Herald, Lean-Github, Goedel SFT/RL-V2, OProofs, FormalVerse, StepFun 183K (Apache-2.0); Goedel-Pset-v1, Lean-workbook-proofs, STP (MIT); FineLeanCorpus (Apache-2.0 per README, with a request to respect upstream licenses) |
| **Share-alike** | Nemotron-Math-Proofs-v1, the robertboy18 port, Goedel-V3-train, viai957 (all CC-BY-SA-4.0). Training is commonly considered permissible. Redistributed *derived datasets* must remain SA. Get a lab policy decision before shipping EI harvests that include these proofs. |
| **Custom / unspecified** | DeepSeek-Prover-V1 ("other"); davinci (partly), formalmathatepfl, Leanabell statements, minimario, FineLeanCorpusProof (none); MathArena putnam_2025 (NC, eval only). |
| **Hard bans** (from the master portfolio, re-affirmed) | Lean4PHYS / LeanPhysBench (its license prohibits training and evaluation), plus §6.2 D0. |

---

## 10. Reproducibility pins (HF commit-SHA prefixes) [V]

`internlm/Lean-Workbook 2e066e310b` · `Goedel-LM/Lean-workbook-proofs b731852af8` · `Goedel-LM/Goedel-Pset-v1 79fc4fbe87` · `Goedel-LM/SFT_dataset_v2 da71b450f7` · `Goedel-LM/RL_dataset_V2 5c99dce377` · `Goedel-LM/MathOlympiadBench 1397f5ece2` · `PrincetonPLI/Goedel-Prover-V3-train 2205e19311` · `project-numina/NuminaMath-LEAN 51fa67f1f6` · `project-numina/Kimina-Prover-Promptset 3009c548d9` · `project-numina/CombiBench 882ba08bef` · `FrenzyMath/Herald_statements d8d849682e` · `FrenzyMath/Herald_proofs 2d31b459df` · `kfdong/STP_Lean 30a52fa0b6` · `kfdong/STP_Lean_0320 8759699c72` · `kfdong/STP_Lean_SFT 7166a1964c` · `deepseek-ai/DeepSeek-Prover-V1 1ee889f608` · `deepseek-ai/DeepSeek-ProverBench 3b9f067088` · `internlm/Lean-Github 22220a1073` · `m-a-p/OProofs d3bb4410c8` · `OProver/OProofs 3bae0c0615` · `m-a-p/FineLeanCorpus e32e721f08` · `openbmb/FormalVerse 8200c0e4ff` · `nvidia/Nemotron-Math-Proofs-v1 3b328da00f` · `robertboy18/Nemotron-Math-Proofs-Lean-v4.34.1 d0de90c015` · `stepfun-ai/StepFun-Formalizer-Training 298c1ea067` · `davinci-prover/agentic-prover-RL-env 6ec4281d22` · `formalmathatepfl/rl_data cbccf5628e` · `EmpyreanAether/goedel-v2-lean4-curriculum d670718aa2` · `viai957/lean-prover-data 0931c25213` · `banach1729/goedel-workbook-lean427 4049a8c4c2` · `ChristianZ97/NuminaMath-LEAN-satp-v4.27 3e5030a4b2` · `iiis-lean/NuminaMath-LEAN-Sol d205284157` · `HangHor/RL-Goedel-Pset-Level-4-5 0c5883005d` · `JWei05/olympiad-lean-geometry-combinatorics 3656c60208` · `SphereLab/FormalMATH-All 8eea2550f1` · `SphereLab/FormalMATH-Lite 75e91a8357` · `PAug/ProofNetSharp a8da405fbd` · `marcusm117/ProofNet-Verified d59f3966bd` · `roozbeh-yz/miniF2F_v2 065cb8057c` · `l3lab/miniCTX-v2 91bd27f994` · `elohn/miniCodeProps a11d7e216e` · `sunblaze-ucb/verina da39182947` · `nielsr/formal-conjectures 4e1a4aaba3` · `uw-math-ai/FormalArXiv 962166fd0b`.

**GitHub toolchains [V]:** PutnamBench `lean4/` v4.33.1 · FATE-M/H/X v4.28.0 · CombiBench `lean/` v4.24.0 · yangky11/miniF2F-lean4 v4.24.0 · google-deepmind/miniF2F v4.27.0 · ProofNet-Verified v4.34.0 · VERINA v4.18.0 · formal-conjectures v4.33.1 · compfiles v4.37.0-rc2 · IMOSLLean4 v4.35.0 · Goedel-Prover-V3 `lean_server/` v4.34.0 · atp-checkers v4.30.0-rc2.

**Key arXiv IDs [V]:** 2406.03847 (Lean Workbook) · 2502.07640 (Goedel) · 2508.03613 (Goedel-V2) · 2502.00212 (STP) · 2504.11354 (Kimina) · 2410.10878 (Herald) · 2407.17227 (Lean-GitHub) · 2405.14333 / 2408.08152 / 2504.21801 (DeepSeek-Prover V1 / V1.5 / V2) · 2605.17283 (**OProver/OProofs**) · 2608.14221 (**MathForm/FormalVerse**) · 2512.15489 (Nemotron-Math) · 2611.16433 (**daVinci-Prover**) · 2610.17331 (mini-Lean-agent / Goedel-V3 data) · 2507.06181 (CriticLean/FineLean) · 2505.02735 (FormalMATH) · 2505.03171 (CombiBench) · 2407.11214 (PutnamBench) · 2511.02872 (FATE) · 2406.11915 (miniCodeProps) · 2505.23135 (VERINA) · 2407.03203 (TheoremLlama) · 2406.01940 (FormL4) · 2511.03108 (miniF2F-v2) · 2605.13171 (Formal Conjectures) · 2606.29493 (Lean benchmark defects audit) · 2610.11605 (NanoProof) · 2610.18301 (AnnalsChallenge) · 2606.02588 (Lean-GAP) · 2603.19514 (Learning to Disprove) · 2505.12680 (Ineq-Comp).
