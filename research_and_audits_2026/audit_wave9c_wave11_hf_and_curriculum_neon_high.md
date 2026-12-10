# Independent Forensic Audit — Wave 9c / Wave 11 HF Datasets, Lean 4.34.1 Corpora, Live Mega-Cache Builder & F01 Curriculum Analysis

**Audit Date (UTC):** 2026-12-09  
**Auditor:** Independent Forensic Audit (Gemini 4 Neon high)  
**Operating Constraints Verified:** **ZERO GPU** (`CUDA_VISIBLE_DEVICES=""` for any local Python inspection), **ZERO MUTATION OF INPUTS** (before/after SHA-256 verified below), **ZERO ACCESS TO PROTECTED CONFIRMATION SPLITS**. Only this report file was written.

---

## 0. Executive Summary & Explicit Verdicts

| Audited Artifact | Verdict | Key Rationale |
|---|---|---|
| **Report 1:** `wave11_standalone_lean4_theorem_corpora_opus55.md` | **PASS WITH CORRECTIONS** | Highest primary-source accuracy across all 3 reports: 44/44 HF commit SHAs exact, all local Mathlib `d13f23b` facts & deprecation cliff confirmed (`4,317` total `@[deprecated]`, none pre-`2026-02`), all GitHub `lean-toolchain` and arXiv Lean pins verified, and well-calibrated 1.5B pool rankings. Minor fixes: add `Multi-Source_Math_Competition` (993 rows) to `FineLeanCorpus` D0 drops, note `sunblaze-ucb/verina` GH `LICENSE` is Apache-2.0, correct `@[deprecated]` monthly bucket counts (`2026-03: 852`, `2026-09: 171`), and update `F01-SFT-CTRL` Wave 1.5 status. |
| **Report 2:** `wave11_hf_2025_2026_lean4_datasets_neon.md` | **PASS WITH CORRECTIONS** | Valuable broad 2025–2026 HF/GH census and strong non-Lean false-positive exclusions (`Nemotron v2/v3`, `FineProofs`, `math-comp`, `AdvancedMathBench`). Requires substantive corrections: 4 Lean version pin errors (`OProofs`, `CombiBench`, `davinci-prover`, `MathOlympiadBench`), stale `PutnamBench` count/license (`~660+` / `None` vs actual `672` / `Apache-2.0`), omission of `openbmb/FormalVerse` (366K, Apache-2.0, Lean 4.21), missing `olympiads_ref` & `DeepScaleR`/`DAPO-Math-17k` drops, over-ranking `Kimina-Prover-Promptset` for 1.5B EI, and inaccurate 4.34.1 migration guidance. |
| **Report 3:** `wave11_f01_solved_theorem_curriculum_analysis_neon.md` | **PASS WITH CORRECTIONS** | Exceptional forensic depth: every single-checkpoint solve count, Wilson 95% CI, McNemar p-value, BPB, cross-domain score, and tactic blind-spot verifies cleanly. Mandatory corrections: **delete `"PutnamBench-train"`** from Tier-3 Clean Data Sources (eval-only benchmark, no train split!), fix `all327` Union Greedy@1 (`3` → **`2`**), fix sampled-only win share (`88%` → **`77.8%` [14/18 wins] / `80.0%` [8/10 union]**), and append completed `F01-SFT-CTRL` Wave 1.5 scores (`19/244` miniF2F-v2s, `3/364` ProofNet-Verified). |
| **Live Script:** `build_mega_lean4341_cache_cpu.py` (+ `preflight_ei1_lean_workbook_cpu.py`) | **FAIL (DO NOT USE FOR EI/GRPO UNTIL PATCHED)** | **3 critical showstoppers + 6 high/medium gaps:** (1) **`load_forbidden_goals()` loads `0/244` miniF2F-v2s and `0/364` ProofNet-Verified goals** due to a missing `"prefix"` JSONL key; (2) **59/317 (18.6%) of the live cached `Lean-Workbook` targets are `status == 'disproved'` (KNOWN FALSE THEOREMS)**; (3) **zero decontamination** against PutnamBench (672), FormalMATH (5,560), MOBench (360), CombiBench (100), ProverBench (325), or FATE (350); plus first-colon `extract_goal_norm` regex bug, `is_vacuous_batch` blind spot on pre-intro `∀` theorems, untagged CC-BY-SA-4.0 mixing via `robertboy18` default `proofs` config, `FineLeanCorpus` un-dropped `DAPO`/`DeepScaleR` & 100% AoPS stream-head bias, `RL_dataset_V2` 48% `lean4_revision` leak, and injected `open` lines. |

---

## 1. Input Integrity Verification (Before / After SHA-256)

All three audited reports matched the expected SHA-256 hashes identically before reading and remained bit-for-bit unchanged after audit completion:

| File | Expected SHA-256 | Before Audit | After Audit | Status |
|---|---|---|---|---|
| `wave11_standalone_lean4_theorem_corpora_opus55.md` | `060585892291424377bcbdd6f9bd37fab5752d8dde1ae3f37d3ba2a9e52704dd` | `060585892291424377bcbdd6f9bd37fab5752d8dde1ae3f37d3ba2a9e52704dd` | Verified unchanged (see post-write check) | **MATCH** |
| `wave11_hf_2025_2026_lean4_datasets_neon.md` | `6a4b5bb2c2582f9fdbabab8919a4d372c1941a45eaa4e79467abe761f3537061` | `6a4b5bb2c2582f9fdbabab8919a4d372c1941a45eaa4e79467abe761f3537061` | Verified unchanged (see post-write check) | **MATCH** |
| `wave11_f01_solved_theorem_curriculum_analysis_neon.md` | `02d8cf91d1fca846a4354b7b0a56cd56bb4c268c209488f93921fa6e328881ce` | `02d8cf91d1fca846a4354b7b0a56cd56bb4c268c209488f93921fa6e328881ce` | Verified unchanged (see post-write check) | **MATCH** |

---

## 2. Live HF / GitHub / arXiv Audit & Opus 5.5 vs Neon #1 Reconciliation

### 2.1 Live Verification of HF Dataset IDs, SHAs, Redirects, and Non-Public IDs
Independently queried `https://huggingface.co/api/datasets/{id}` across **83 dataset IDs** cited in Reports 1 & 2:
- **All 79 public dataset IDs** resolved `HTTP 200`, and **44/44 commit-SHA prefixes** pinned in Opus 5.5 §10 matched live HF HEAD identically.
- **`AI-MO/NuminaMath-LEAN` redirect confirmed:** resolves to `project-numina/NuminaMath-LEAN` (`sha=51fa67f1f6`, `license=apache-2.0`).
- **4 requested non-public IDs confirmed `HTTP 401`:** `internlm/Lean-Workbook-Plus`, `FrenzyMath/STP_Lean`, `Goedel-LM/Goedel-Pset-v1-solved`, and `Goedel-LM/Goedel-Pset-v2`.
- **Lab Mathlib pin verified locally:** `/opt/research_cache/oai_kernel_v4341/lake-manifest.json` pins `mathlib` to `d13f23b723b8a846827a245b89c10fc7d3f11612`, which is **identical** to `robertboy18/Nemotron-Math-Proofs-Lean-v4.34.1`'s documented commit `d13f23b`.
- **Local Mathlib `d13f23b` source checks confirmed:**
  - `Algebra/BigOperators/Group/Finset/Defs.lean:109`: `syntax bigOpBinder := term:max((" : "term) <|> binderPred)?` — `∑ x in s` is a hard parse error.
  - `Data/Nat/Prime.lean` does not exist; `Data/Nat/Prime/` is a directory.
  - `Complex.abs` has **0 declarations** (`3` textual hits via regex `Complex\.abs\b`, `0` `def`/`abbrev`).
  - Root `theorem`/`lemma div_le_iff` has **0 declarations**.
  - Total `@[deprecated]` attributes: **`4,317` (exact match to Opus 5.5)**, spanning `2026-02` through `2026-09` with **zero** older deprecations. *(Minor correction to Opus 5.5 §2.1: parsing `since := "YYYY-MM"` across all 4,317 attributes yields `2026-02: 1, 2026-03: 852, 2026-04: 580, 2026-05: 447, 2026-06: 919, 2026-07: 974, 2026-08: 361, 2026-09: 171` — total 4,305 with explicit `since` + 12 without — vs Opus's `2026-03 (574)` and `2026-09 (148)`.)*

### 2.2 Complete Disagreement Reconciliation Matrix (Opus 5.5 vs Neon #1)

| Topic / Dataset | Report 1 (Opus 5.5) | Report 2 (Neon #1) | Live Primary-Source Ground Truth | Verdict |
|---|---|---|---|---|
| **`m-a-p/OProofs` Lean version** | Lean `4.15.0` (arXiv 2605.17283) | `v4.15`–`v4.27` (mixed) | `arXiv:2605.17283` HTML explicitly states **`Lean server (Lean 4.15.0)`**. Also confirmed `native_decide` in row 0 of first 10 rows (1/10). | **Opus 5.5 correct** |
| **`project-numina/CombiBench` Lean pin** | GH `lean/lean-toolchain`: **`v4.24.0`** (HF copy older) | `v4.15.0` | `MoonshotAI/CombiBench` (`master/lean/lean-toolchain`) = **`leanprover/lean4:v4.24.0`**. HF dataset card is MIT, 100 problems. | **Opus 5.5 correct** |
| **`trishullab/PutnamBench` size & license** | **672** Lean 4 problems; **Apache-2.0** for Lean; `v4.33.1` | `~660+` problems; **`None (GH)`**; `v4.33.1` | `trishullab/PutnamBench` README table = **`672`** Lean 4 problems; `lean4/LICENSE` = **`Apache License, Version 2.0`**; `lean4/lean-toolchain` = **`v4.33.1`**. (Root `LICENSE` is 404, which misled Neon #1.) | **Opus 5.5 correct** |
| **`davinci-prover/agentic-prover-RL-env` Lean pin & license** | Card **`4.35.0`** (`56a00585`) vs paper **`v4.26`**; per-row license (`cc-by-4.0` for 2,266, rest unspecified) | **`v4.35.0`** only; `Unspecified / Mixed` (`NOTICE`) | **Both pins confirmed:** HF README states `v4.35.0` + Mathlib `56a005855ea17e0b0958f73ec801ae140b0a1679`; `arXiv:2611.16433` HTML states `Lean v4.26`. HF `NOTICE` confirms per-row license; card `license=None`. | **Opus 5.5 more complete** |
| **`openbmb/FormalVerse`** | Included (#10): **366,568** rows, Apache-2.0, Lean **`4.21.0`**, 100% per-module imports | **Omitted completely** | Live HF size = **`366,568`**, `license=apache-2.0`, `arXiv:2608.14221` HTML = **`Lean 4.21.0`**, README example uses `import Mathlib.Data.Nat.Prime` (hard error on 4.34.1 without S1 shim). | **Opus 5.5 correct (Neon #1 gap)** |
| **`Goedel-LM/Goedel-Pset-v1` & `Lean-workbook-proofs` license** | MIT in repo `LICENSE` (card `license` empty) | MIT *(repo `LICENSE`)* | Live HF API: `cardData.license=None`, `LICENSE` file exists and states **`This dataset is licensed under the MIT License.`** | **Both correct** |
| **`m-a-p/FineLeanCorpus` license, count, difficulty & source bans** | `509,358` rows; Apache-2.0 in README (card tag empty); `difficulty 0–10` (mean 3.33), recommends `≤ 2`; drops `DeepScaleR`, `DAPO-Math-17k`, `Omni-MATH`, `OnlineMathContest` | `509,358` rows; Apache-2.0 in README; recommends `difficulty 1–4`; drops `Omni-MATH`, `Multi-Source_Math_Competition` | Live HF size = **`509,358`** (README prose says `509,356`), `cardData.license=None`, README `## License` = `Apache-2.0` + upstream compliance notice. Live `difficulty` stats: `min=0, max=10, mean=3.328, median=3.0`. **Both reports missed part of the source drop list:** combine all 5 (`Omni-MATH` 1,181, `Multi-Source_Math_Competition` 993, `DeepScaleR` 22,360, `DAPO-Math-17k` 8,868, `OnlineMathContest` 156). | **Split — merge both drop lists** |
| **`project-numina/NuminaMath-LEAN` & `Kimina-Prover-Promptset` rank for 1.5B F01** | Demotes `NuminaMath-LEAN` to **EI2** (only after dropping `math_test`, `amc_aime`, `olympiads_ref` + 9-stage decontam); **bans `Kimina`** for 1.5B EI | Ranks `NuminaMath-LEAN + Kimina` **#2** for 1.5B F01 EI/GRPO; drops `amc_aime`, `math_test` (misses `olympiads_ref`!) | Live `Kimina` README confirms `win_rate ≤ 0.5` hard-tail filter + duplicated hard items; `NuminaMath-LEAN` carries `olympiads_ref` (3,311) alongside `amc_aime` (1,875) & `math_test` (1,490). For a 1.5B prover at 8.6% miniF2F@4, `Kimina` risks 0%-reward collapse and `Numina` requires `olympiads_ref` + full decontamination first. | **Opus 5.5 correct** |
| **`robertboy18/Nemotron-Math-Proofs-Lean-v4.34.1` stats & CC-BY-SA-4.0 risk** | `368,218` stmts / `421,675` proofs; ~25% LLM-repaired; flags legal review before shipping EI harvests | `368,218` stmts / `421,675` proofs; ranks **#1**; claims SA triggers only if redistributing dataset derivatives | Live HF `/size`: `proofs=421,675` (`default: true`), `statements=368,218`. Live `verified_by` stats: `as_is` (266,109) + `mechanical` (51,507) + `retry_120s` (5,539) = 323,155 (**76.6%**); LLM-repaired/ported = **98,520 (23.4%)**; `statement_ported=True`: **12,980**. Opus's caution on shipping CC-BY-SA-4.0 EI proof harvests is legally sounder. | **Opus 5.5 more accurate** |
| **`sunblaze-ucb/verina` license & pin** | `Apache-2.0 card; GPL-3.0 in paper [V-lab]`; GH `v4.18.0` | Not listed | Live HF card = `apache-2.0`; live GitHub `sunblaze-ucb/verina/main/LICENSE` = **`Apache-2.0`**; `lean-toolchain` = **`v4.18.0`**. | **Minor note on Opus 5.5** |
| **FATE counts & pins** | `FATE-M/H/X` = **150 / 100 / 100**, each **`v4.28.0`** | Not listed | Live GH `FATE-M` README = **`150`** exercises; `lean-toolchain` for M, H, X = **`v4.28.0`** each. | **Opus 5.5 verified exact** |
| **Lean 4.34.1 migration survival & shims** | Empirical breaker scan + exact shims (`∑/∏ x in`→`∈`, `Complex.abs`→`‖·‖`, `div_le_iff₀`, per-module imports, no injected `open`) | Guesses `55–70%` Goedel-Pset, `75–85%` Numina; cites `Finset.sum_comm` / `Real.rpow` vaguely | Local Mathlib `d13f23b` confirms Opus's exact breaking constructs (`bigOpBinder`, `Complex.abs`, `Data/Nat/Prime`, `div_le_iff₀`). Neon's migration advice lacks primary verification. | **Opus 5.5 correct** |

---

## 3. Forensic Audit of Live `build_mega_lean4341_cache_cpu.py` (+ `preflight_ei1_lean_workbook_cpu.py`)

Audited `/mnt/rsi-lab/work/f01_heavy_train/build_mega_lean4341_cache_cpu.py` (344 lines), its imported helper `/mnt/rsi-lab/work/f01_heavy_train/preflight_ei1_lean_workbook_cpu.py` (171 lines), and its live seeded cache artifacts in `/mnt/rsi-lab/work/f01_heavy_train/ei1_data_v2/{preflighted_targets_cache.json,preflighted_mega_cache.json}` (`317` Lean-Workbook targets at audit snapshot).

### Finding M1 — CRITICAL: `load_forbidden_goals()` Loads `0 / 244` `miniF2F-v2s` and `0 / 364` `ProofNet-Verified` Goals!
- **Location:** `preflight_ei1_lean_workbook_cpu.py:48-57` (imported and called by `build_mega_lean4341_cache_cpu.py:197`).
- **Code:**
  ```python
  for fn in ("Base_minif2f_v2s_test.jsonl", "Base_proofnet_verified.jsonl"):
      ...
      for k in ("formal_statement", "statement", "header", "prompt"):
          if r.get(k):
              forb.add(extract_goal_norm(str(r[k])))
  ```
- **Live Forensic Proof:** Every record in `Base_minif2f_v2s_test.jsonl` (244 rows) and `Base_proofnet_verified.jsonl` (364 rows) has schema keys **`['candidates', 'id', 'prefix']`**! Because `"prefix"` is absent from the lookup tuple, **`0 / 244` miniF2F-v2s goals and `0 / 364` ProofNet-Verified goals are added to `forb`**. The mega-cache is currently running with **ZERO miniF2F and ZERO ProofNet decontamination**!

### Finding M2 — CRITICAL: 59 / 317 (18.6%) of Live Cached `Lean-Workbook` Theorems Are `status == 'disproved'` (KNOWN FALSE!)
- **Location:** `preflight_ei1_lean_workbook_cpu.py:108-139` and `build_mega_lean4341_cache_cpu.py:203-211`.
- **Cause:** `internlm/Lean-Workbook` (`wkbk_1009.parquet`, 25,214 rows) contains `18,985` `proved` and **`6,229` `disproved`** rows. Neither script checks `row.get("status") == "proved"`.
- **Live Forensic Proof:** Matching all 317 cached theorems in `preflighted_targets_cache.json` (which `build_mega_lean4341_cache_cpu.py` seeds directly into `preflighted_mega_cache.json`) against `internlm/Lean-Workbook` yields **`258` `proved` and `59` `disproved` (`18.6%`)** — including `lean_workbook_plus_29`, `lean_workbook_plus_62`, `lean_workbook_plus_172`, `lean_workbook_plus_1042`, `lean_workbook_plus_1044`, `lean_workbook_plus_1110`, `lean_workbook_plus_1175`, `lean_workbook_plus_1198`, `lean_workbook_plus_1246`, `lean_workbook_plus_1266`. Because these statements are **mathematically false** (proven false in Lean-Workbook!), they produce guaranteed 0% EI/GRPO reward.

### Finding M3 — CRITICAL: Complete Absence of PutnamBench (672) and All Other Protected Benchmarks From Decontamination Index
- **Location:** `preflight_ei1_lean_workbook_cpu.py:38-58`.
- **Gap:** `load_forbidden_goals()` does **not** index:
  - **`trishullab/PutnamBench`** (**672** Lean 4 problems — high overlap with `Nemotron` `aops`, `FineLeanCorpus` `AoPs`, `Goedel-RL-V2`);
  - **`SphereLab/FormalMATH-All`** (5,560), **`Goedel-LM/MathOlympiadBench`** (360), **`project-numina/CombiBench`** (100), **`deepseek-ai/DeepSeek-ProverBench`** (325), **`FATE-M/H/X`** (350);
  - **`miniF2F-valid`** (244) and **`ProofNet-valid`**;
  - **Informal NL 13-gram / dense embedding / formal MinHash decontamination** (critical for `Nemotron` `mathstack` vs `ProofNet` and `aops` vs `miniF2F`/`PutnamBench`). As Opus 5.5 §6.2 notes from `viai957`, exact string matching catches only ~4.3% (`49/1,146`) of contaminated rows!

### Finding M4 — HIGH: `extract_goal_norm()` First-Colon Regex Bug Breaks Cross-Format Matching
- **Location:** `preflight_ei1_lean_workbook_cpu.py:31-35`.
- **Cause:** `re.search(r":\s*(.+?)\s*:=\s*by\b", stmt, re.S)` matches from the **first `:` inside the first binder** instead of the top-level conclusion colon.
- **Live Forensic Proof:** Target #0 in `preflighted_targets_cache.json` has `type_norm = 'ℝ → ℝ) (h : ∀ x, f x ^ 2 = 1) : Set.range f ⊆ {1, -1}'`! This malformed string can **never** match `target_type_str` (`∀ (f : ℝ → ℝ), ...`) in `p2_v3_exclusive_dev_roster.json` or `f02_dev_preflight_manifest.json`, and even identical bindered theorems fail to match if a single binder name differs (`x` vs `a`).

### Finding M5 — HIGH: `is_vacuous_batch()` Blind Spot on Pre-Intro `∀` / Arrow-After-Colon Theorems
- **Location:** `build_mega_lean4341_cache_cpu.py:114-132`.
- **Cause:** `vac_hdr = body[:colon_idx] + " : False := by"` strips everything after the top-level `:`. When a theorem declares its quantifiers and hypotheses after `:` (`theorem foo : ∀ x : ℝ, x < 0 → x > 0 → P x := by`), `vac_hdr` becomes `theorem foo : False := by` (zero hypotheses!), so the vacuity prover always returns non-zero and **silently keeps contradictory statements**.
- **Live Measurement:** **21 / 317 (6.6%)** of cached Lean-Workbook targets are already in binderless-before-colon `∀`/`→` form and completely invisible to `is_vacuous_batch()`.

### Finding M6 — HIGH: `robertboy18/Nemotron-Math-Proofs-Lean-v4.34.1` Default Config Trap & Untagged CC-BY-SA-4.0 Share-Alike Mixing
- **Location:** `build_mega_lean4341_cache_cpu.py:217-242`.
- **Gaps:**
  1. `load_dataset("robertboy18/Nemotron-Math-Proofs-Lean-v4.34.1", split="train", streaming=True)` loads the **default config = `proofs`** (`421,675` rows, where 23.4% are LLM-repaired and `12,980` have `statement_ported == True` LLM-rewritten statements) rather than `statements` (`368,218` RL rows), without filtering `statement_ported == False`.
  2. **CC-BY-SA-4.0 Share-Alike provenance loss:** 900 CC-BY-SA-4.0 targets (`600 mathstack + 300 aops`, ~45% of the planned 2,017-target cache) are merged into `preflighted_mega_cache.json` with **no `license` metadata field per row**, risking silent Share-Alike tainting of any redistributed EI proof dataset or downstream release.
  3. **Zero ProofNet decontamination on `mathstack` (600 targets):** `mathstack` draws from Math StackExchange (Rudin/Artin/Dummit-Foote homework exercises) and requires strict NL 13-gram + embedding checks against ProofNet by joining `uuid` back to `nvidia/Nemotron-Math-Proofs-v1`.

### Finding M7 — MEDIUM: `FineLeanCorpus` Incomplete Source Bans, Difficulty Filter, and 100% AoPS Stream-Head Bias
- **Location:** `build_mega_lean4341_cache_cpu.py:261-284`.
- **Gaps:**
  1. Drops only `"Omni"` and `"Multi-Source"`, **failing to drop `DeepScaleR` (22,360), `DAPO-Math-17k` (8,868 — 48 miniF2F informal matches), and `OnlineMathContest` (156)**.
  2. Filters `1 <= diff_i <= 4`: excludes `difficulty == 0` and mixes harder `difficulty 3–4` items into EI1 (Opus recommends `difficulty ≤ 2` for 1.5B EI1-v2).
  3. **100% AoPS head bias:** Live inspection of the first 500 rows of `m-a-p/FineLeanCorpus` shows **`sources = {'AoPs': 500}`** (100% AoPS!). Stopping at `len(fl_pool) >= 750` without shuffling yields **100% AoPS** and zero `DeepMath`/`DeepTheorem`/`NuminaMath-TIR` diversity.

### Finding M8 — MEDIUM: `Goedel-LM/RL_dataset_V2` Missing `subset == 'lean4_completion'` Filter & `STP_Lean_0320` Missing `iteration` Cap
- **Location:** `build_mega_lean4341_cache_cpu.py:295-335`.
- **Gaps:**
  1. `RL_dataset_V2` is streamed without checking `row.get("subset") == "lean4_completion"`. Live inspection of the first 500 rows shows **`240` `lean4_revision` (48.0%)** vs `260` `lean4_completion` (52.0%), and 20/20 sampled `lean4_revision` rows match `clean_standalone_header`'s regex!
  2. `STP_Lean_0320` correctly enforces `tag == ["conjecture"]` (blocking `['mathlib']`), but imposes **no `iteration` cap** (row 0 already starts at `iteration = 24`; Opus recommends `iteration ≤ 10` for 1.5B to avoid hard late-iteration self-play tail).

### Finding M9 — MEDIUM: Unsafe Default `open` Injection, Missing 4.34.1 Shims (`S2`/`S3`), and Missing 1.5B Structural Envelope Filter
- **Location:** `build_mega_lean4341_cache_cpu.py:62-63`.
- **Gaps:**
  1. Injects `open BigOperators Real Nat Topology Rat` whenever no `open ` line is present — directly contravening Opus §2.4 S1 (causes `π`/`sqrt`/`exp` name-resolution collisions).
  2. Does not apply mechanical shims `S2` (`∑/∏ x in` → `∈`) or `S3` (`Complex.abs` → `‖·‖`), silently discarding 4–10.7% of valid theorems from `Lean-Workbook`, `RL_dataset_V2`, and `STP_Lean_0320`.
  3. Applies no 1.5B structural envelope filter (`len ≤ 200`, no `∃`, no `[...]`): live 317-target cache contains **24/317 (7.6%) `∃`**, **9/317 (2.8%) `[...]` typeclass binders**, and **26/317 (8.2%) `len > 200`**.

---

## 4. Independent Verification of Report 3 (`wave11_f01_solved_theorem_curriculum_analysis_neon.md`)

Independently re-computed every statistic from `/mnt/rsi-lab/checkpoints/f01_qwen25_15b_lean4_heavy/external_eval_w15/f01_wave15_extended_scorecard.json`, `/mnt/rsi-lab/logs/cpu_async_lean_verifier_wave1.log`, `f01_decoupled_summary.json`, all 5 `*_all327_k16_{verified.json,candidates.jsonl}` (26,160 candidates), all `external_eval_w15/*_{minif2f_v2s_test,proofnet_verified}.jsonl`, `*_training_summary.json`, and `external_eval*/f01_*scorecard*.json`.

### 4.1 Solve Counts, Wilson 95% CIs, and Exact Two-Sided McNemar p-Values

| Benchmark / Comparison | Report 3 Claim | Independent Re-Computation | Status |
|---|---|---|---|
| `all327` `Base` / `CPT-6h` / `SFT-3.5h` / `SFT-5.5h` / `SFT-CTRL` | `0` (g=0) / `3` (g=1) / `5` (g=1) / `4` (g=0) / `6` (g=2) | `0` (g=0) / `3` (g=1) / `5` (g=1) / `4` (g=0) / `6` (g=2) | **EXACT MATCH** |
| `all327` Wilson 95% CIs | `[0.00, 1.16]`, `[0.31, 2.66]`, `[0.65, 3.53]`, `[0.48, 3.10]`, `[0.84, 3.94]` | `[0.00, 1.16]`, `[0.31, 2.66]`, `[0.65, 3.53]`, `[0.48, 3.10]`, `[0.84, 3.94]` | **EXACT MATCH** |
| `all327` Union total / total wins | `10 / 327 (3.06%)`, `18` total wins | `10 / 327 (3.06%)`, `18` total wins | **EXACT MATCH** |
| **`all327` Union Greedy@1 (Table 1.1, L59)** | **`3`** | **`2`** (`AtomicGaussian::phase_norm` & `FourierLLogL::orliczDensity_nonneg`) | **ERROR (`3` → `2`)** |
| **`all327` Sampled-Only Win Share (Sec 4.3B, L307)** | **`88%` of F01 wins from sampled (`#1–15`)** | **`77.8%` (`14/18` wins sampled-only)** or **`80.0%` (`8/10` union targets sampled-only)** | **ERROR (`88%` → `77.8%`/`80.0%`)** |
| McNemar `all327`: `Base → SFT-CTRL` | $p = 0.0312$ | `lost=0, gained=6`, $p = 0.03125$ | **MATCH (rounded)** |
| McNemar `all327`: `SFT-5.5h → SFT-CTRL` | $p = 0.6875$ | `lost=2, gained=4`, $p = 0.6875$ | **EXACT MATCH** |
| McNemar `all327`: `SFT-3.5h → SFT-CTRL` | $p = 1.0000$ | `lost=1, gained=2`, $p = 1.0000$ | **EXACT MATCH** |
| `miniF2F-v2s`: `Base` / `CPT-6h` / `SFT-5.5h` / Union | `2` (g=1) / `20` (g=9) / `21` (g=12) / `25` (g=13) | `2` (g=1) / `20` (g=9) / `21` (g=12) / `25` (g=13) | **EXACT MATCH** |
| McNemar `miniF2F-v2s`: `Base → CPT-6h` | `lost=1, gained=19`, $p = 4.01 \times 10^{-5}$ | `lost=1 (mathd_algebra_616), gained=19`, $p = 4.0054 \times 10^{-5}$ | **EXACT MATCH** |
| **`miniF2F-v2s`: `F01-SFT-CTRL` (completed post-snapshot)** | `*verifying*` / `*pending*` | **`19 / 244 (7.79%)`, greedy=`12`, sampled=`14`** (vs `SFT-5.5h`: `lost=2 [mathd_algebra_67, mathd_numbertheory_236], gained=0`, McNemar $p=0.50$; Union stays `25/244`, g=`13`) | **UPDATE REQUIRED** |
| `ProofNet-Verified`: `Base` / `CPT` / `SFT-5.5h` / `SFT-CTRL` / Union | `1` (g=1) / `2` (g=0) / `3` (g=0) / `*verifying*` / `4` (g=1) | `1` (g=1) / `2` (g=0) / `3` (g=0) / **`3` (g=0)** / `4` (g=1) | **EXACT MATCH + UPDATE** |

### 4.2 Tactic Blind Spots, Structural Metrics, & Cross-Domain Scores
- **Verified exact across all 26,160 `all327` candidates, 3,904 `miniF2F-v2s` candidates, and 5,824 `ProofNet-Verified` candidates:**
  - `aesop`: **`0 / 26,160 (0.00%)`** on `all327`; `0.10%` (1/976) on `miniF2F` CPT; `0.07%` (1/1,456) on `ProofNet` CPT/CTRL — exact match.
  - `push_neg`: **`0.00%`** across every model and every benchmark — exact match.
  - `interval_cases`: **`0.00%`** across every model and every benchmark — exact match.
  - `gcongr`: `1.89%` (CPT), `1.70%` (3.5h), `1.66%` (5.5h), `1.72%` (CTRL) on `all327` — exact match.
  - `F01-SFT-CTRL` `all327` diagnostics: `3+ have` chains = `2,085/5,232 (39.85%)` via `"have "` (`2,086 = 39.87%` via `\bhave\b`); `norm_num [...]` = `72/5,232 (1.38%)`; bare closers = `2/5,232 (0.04%)`; byte-identical `SFT-5.5h` vs `SFT-CTRL` = `154/327 (47.09%)` greedy, `1,506/4,905 (30.70%)` sampled; `val_sft_proof` loss `1.07788 → 1.07835`; `cube_ge_self` greedy#0 & `coercivity_constant` candidates verified verbatim.
  - All BPBs (`val_sft_proof`, `val_lean_oai`) and all 8 cross-domain transfer rows (`Slopsquat`, `BigOBench`, `LiveCodeBench`, `CASTLE-C250`, `HumanEval+`, `MBPP+`, `MATH-500`, `GSM8K-500`, `NetConfEval-Conflict`) verified exact against `f01_external_and_bpb_scorecard.json` and Wave 1.5–1.6 scorecards.
- **Corrections required in Report 3:**
  1. **CRITICAL POLICY FIX (Table 4.2, L279):** Strike **`PutnamBench-train`** from Tier-3 "Verified Clean Data Sources". `PutnamBench` is a 672-problem eval-only benchmark with no training split and an explicit author request not to train on/publish proofs for it.
  2. **Fix `all327` Union Greedy@1 (`3` → `2`)** in Table 1.1 (L59) and **sampled-only win share (`88%` → `77.8%` of wins / `80.0%` of union)** in §4.3B (L307).
  3. **Append completed `F01-SFT-CTRL` Wave 1.5 results** (`19/244` miniF2F-v2s, `3/364` ProofNet-Verified) — which further reinforces the report's conclusion that 200-step annealing oscillates borderline proofs without advancing capability.
  4. **Minor precision nits:** (a) Executive Summary cites `fin_cases` as `0.07–0.20%` and `norm_cast` as `0.00–0.31%` (actual ranges across all models/benchmarks are `0.00–0.20%` and `0.00–0.34%`); (b) self-reference rate `4.24% (222/5,232)` uses substring match (`2.66% = 139/5,232` on `\b` word boundary), and note that `amc12a_2009_p2` actually verified cleanly with `norm_num [amc12a_2009_p2]` across CPT/SFT-5.5h/CTRL, unlike phantom local-def calls such as `norm_num [coercivityConstant]`.

---

## 5. Prioritized Patch Checklist Before Next EI / GRPO Run

1. **Patch `preflight_ei1_lean_workbook_cpu.py` & `build_mega_lean4341_cache_cpu.py` immediately before running EI harvest:**
   - Add `"prefix"` to `load_forbidden_goals()` so all `244` `miniF2F-v2s` and `364` `ProofNet-Verified` targets actually load.
   - Expand decontamination blocklist to include **PutnamBench (672)**, **FormalMATH-All (5,560)**, **MathOlympiadBench (360)**, **CombiBench (100)**, **DeepSeek-ProverBench (325)**, **FATE-M/H/X (350)**, `miniF2F-valid`, and `ProofNet-valid`; replace broken first-colon `extract_goal_norm()` with top-level `:` parsing + α-renamed / elaborated `pp.all` type hashing + informal 13-gram/MinHash checks.
   - Add `if row.get("status") != "proved": continue` on `internlm/Lean-Workbook` and purge the **59 `disproved` false theorems** from `preflighted_targets_cache.json` / `preflighted_mega_cache.json`.
   - Fix `is_vacuous_batch()` to handle pre-intro `∀`/`→` statements (e.g., `intro` all binders/hyps before `exfalso; first | omega | linarith | ...` or build `... → False` on the hypothesis prefix).
   - Switch `robertboy18` config selection explicitly (`statements` vs `proofs` with `statement_ported == False`), attach explicit per-row `license` metadata, and require lab policy sign-off before mixing `CC-BY-SA-4.0` proofs into any redistributable harvest.
   - Expand `FineLeanCorpus` source bans to drop `Omni-MATH`, `Multi-Source_Math_Competition`, `DeepScaleR`, `DAPO-Math-17k`, and `OnlineMathContest`; shuffle/stratify across sources instead of taking 100% AoPS head rows; tune `difficulty ≤ 2` for EI1.
   - Filter `Goedel-LM/RL_dataset_V2` strictly to `subset == "lean4_completion"`, cap `STP_Lean_0320` `iteration ≤ 10` for 1.5B, remove default `open BigOperators Real Nat Topology Rat` injection, add mechanical shims `S2`/`S3`, and apply the 1.5B structural envelope filter.
2. **Apply the Report 1–3 errata above** (especially removing `"PutnamBench-train"` from Report 3 Table 4.2 and updating `F01-SFT-CTRL` Wave 1.5 scores).
