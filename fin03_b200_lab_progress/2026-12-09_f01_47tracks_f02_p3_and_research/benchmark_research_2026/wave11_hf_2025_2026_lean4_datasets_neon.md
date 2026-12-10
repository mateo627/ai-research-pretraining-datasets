# Wave 11 Live Census: 2025–2026 Open Lean 4 Theorem & Proof Datasets on Hugging Face and GitHub (for 1.5B–7B EI / GRPO on Lean 4.34.1)

**Audit Date:** 2026-12-09 (Live read-only census via Hugging Face Hub REST API, HF Datasets Server, GitHub REST API, and web verification; zero tokens/secrets read or printed; zero GPU/checkpoint mutations.)
**Target Environment:** Lean `v4.34.1` + Mathlib `v4.34.1`, targeting `F01` (1.5B) and 7B Expert Iteration (EI) / GRPO theorem provers.

---

## 1. Executive Summary & Key Live Findings

Between January 2025 and December 2026, the open Lean 4 data ecosystem expanded by over two orders of magnitude—from ~140K contest problems (`internlm/Lean-Workbook`) to **>15 million raw Lean 4 statement/proof/trajectory records** across Apache-2.0, MIT, and CC-BY-SA-4.0 repositories. However, live schema and sample-row verification exposes **five critical traps** that naive dataset scraping would miss:

1. **Exact Lean 4.34.1 Availability:** Most 2025 mega-pools were compiled on **Lean 4.9.0-rc1** (`Goedel-Pset-v1`, `RL_dataset_V2`, `STP_Lean_0320`), **4.11.0** (`Herald`), **4.12** (`nvidia/Nemotron-Math-Proofs-v1`), or **4.15.0** (`NuminaMath-LEAN`, `EPFL-LARA`). Crucially, live discovery found **`robertboy18/Nemotron-Math-Proofs-Lean-v4.34.1`** (2026-11-24), which already ported and kernel-verified **368,218 statements** and **421,675 axiom-checked proofs** natively on **exact Lean v4.34.1 / Mathlib v4.34.1 (`d13f23b`)**. Late-2026 agentic pools (`PrincetonPLI/Goedel-Prover-V3-train` on Lean `4.34.0`; `davinci-prover/agentic-prover-*` on Lean `4.35.0`) are also within one minor version, whereas 2025 pools require an automated Lean 4.34.1 elaboration screening pass.
2. **Organization Renames, Dead Ends & Non-Lean False Positives:**
   - **`AI-MO` $\rightarrow$ `project-numina`:** Live HF API redirects confirm `AI-MO/NuminaMath-LEAN` now resolves to `project-numina/NuminaMath-LEAN` (`author=AI-MO` returns 0 datasets).
   - **`ByteDance-Seed`:** 0 Lean 4 training datasets on HF (24 non-Lean/informal datasets); GitHub `ByteDance-Seed/Seed-Prover` publishes only papers, eval solution archives (`MiniF2F.zip`, `imo2025`, `Putnam2025.zip`), and a Lean runtime—**no training pool**.
   - **`deepseek-ai`:** No V2 training dataset released; only the 325-problem eval benchmark `deepseek-ai/DeepSeek-ProverBench` (2025-04) and legacy `DeepSeek-Prover-V1` (2024-09, custom DeepSeek license).
   - **`math-comp`:** Confirmed **Coq/Rocq** (`math-comp/math-comp`, CeCILL-B), **not Lean 4**.
   - **Informal Proof Traps:** `nvidia/Nemotron-Math-Proofs-v2`, `v3-SFT`, and `v3-RL`, plus `lm-provers/FineProofs-SFT/RL`, `FineEnvs/fineproof-envs-train`, and `internlm/AdvancedMathBench` are **natural-language / LLM-judge proof datasets**, NOT Lean 4 formal datasets.
3. **Severe Contamination Traps Found in Live Cards:**
   - `stepfun-ai/StepFun-Formalizer-Training` (`StepFun-Formalizer-RL-6K.parquet`) **explicitly bundles `MiniF2F`, `ProofNet`, `PutnamBench`, `Compfiles`, and `FormalMATH`**.
   - `m-a-p/OProofs` (6.80M pairs, Apache-2.0) contains **`native_decide`** proofs (observed in 1/10 of first-row samples; introduces unsound `Lean.ofReduceBool` axiom) and mixes Mathlib + competition pools without source tags.
   - `kfdong/STP_Lean_0320` (3.26M rows, MIT) includes `106,921` rows tagged `['mathlib']` that must be stripped if holding out Mathlib.
   - Nearly all AoPS/Numina-derived pools (`NuminaMath-LEAN`, `Goedel-Pset-v1`, `Nemotron-Math-Proofs-v1`, `FineLeanCorpus`) have **high latent overlap with `miniF2F` (AMC/AIME/IMO) and `PutnamBench`**, requiring mandatory 4-layer decontamination before F01 training.
4. **Top 5 Immediately Downloadable, Cleanly Licensed, Standalone Train-Only Pools for `F01` (1.5B) EI/GRPO:**
   1. `project-numina/NuminaMath-LEAN` (+ `project-numina/Kimina-Prover-Promptset`) — Apache-2.0, 104K statements / 24.4K RL-curated (proven at 1.7B scale).
   2. `robertboy18/Nemotron-Math-Proofs-Lean-v4.34.1` (upstream `nvidia/Nemotron-Math-Proofs-v1`) — CC-BY-SA-4.0, 368K statements + 422K proofs **natively verified on Lean 4.34.1**.
   3. `Goedel-LM/RL_dataset_V2` (+ `Goedel-LM/Goedel-Pset-v1` statement lake) — Apache-2.0 / MIT, 98.6K RL completion/revision prompts + 1.73M statements.
   4. `m-a-p/FineLeanCorpus` — Apache-2.0, 509K CriticLean-filtered statements with explicit `difficulty` and `domain` metadata.
   5. `kfdong/STP_Lean_0320` (filtered strictly to `tag in {['conjecture'], ['statement']}`) — MIT, 2.75M novel self-play conjectures + 404K Lean-Workbook statements (excluding all 107K Mathlib rows).

---

## 2. Target Organization & Repository Audit Status

Every organization explicitly requested in the census brief was verified live against Hugging Face API and GitHub API on 2026-12-09:

| Org / Entity | HF Datasets Status | GitHub Status | 2025–2026 Usable Lean 4 Train Data? | Notes |
|---|---|---|---|---|
| **`Goedel-LM`** (+ **`PrincetonPLI`**) | **Live** (5 repos + 1 under `PrincetonPLI`) | **Live** (`Goedel-LM/Goedel-Prover-V2`, `Princeton-PLI/Goedel-Prover-V3`) | **YES (Tier-1)** | `Goedel-Pset-v1` (1.73M, MIT), `SFT_dataset_v2` (1.75M, Apache-2.0), `RL_dataset_V2` (98.6K, Apache-2.0), `Lean-workbook-proofs` (29.8K, MIT), `Goedel-Prover-V3-train` (7.4K agentic traces, CC-BY-SA-4.0, Lean 4.34.0). `MathOlympiadBench` (360) is **eval-only**. |
| **`AI-MO`** $\rightarrow$ **`project-numina`** | **Redirected to `project-numina`** (18 repos; 6 Lean 4) | **Live** (`project-numina/kimina-lean-server`) | **YES (Tier-1)** | `AI-MO/NuminaMath-LEAN` HTTP-redirects to `project-numina/NuminaMath-LEAN` (104.2K, Apache-2.0) and `Kimina-Prover-Promptset` (24.4K, Apache-2.0). `CombiBench`, `GeometryLeanBench`, `minif2f_test`, `lean-explore-bench` are **eval-only**. |
| **`FrenzyMath`** | **Live** (7 Lean 4 repos) | **Live** (`frenzymath/LeanSearch-v2`) | **Auxiliary / Mathlib-derived** | `Herald_statements` (580K, Apache-2.0), `Herald_proofs` (44.6K, Apache-2.0), `state_tactic_pairs` (56.4K, Apache-2.0), `mathlib_informal_v4.16.0/v4.19.0`, `lsv2-mathlib-v4.28.0-rc1-jsonl` (310.6K). **100% Mathlib-derived.** |
| **`internlm`** | **Live** (28 repos; 2 Lean 4 from 2024) | **Live** (`InternLM/InternLM-Math`, stale since 2024-10) | **Legacy 2024 Baseline** | `Lean-Workbook` (57K+83K json / 25.2K parquet, Apache-2.0, Lean 4.8) & `Lean-Github` (218.9K tactic steps, Apache-2.0). `internlm/AdvancedMathBench` (2026-09) is **informal math**, not Lean 4. |
| **`ByteDance-Seed`** | **Live** (24 repos; **0 Lean 4**) | **Live** (`ByteDance-Seed/Seed-Prover`, pushed 2026-02) | **NO** | HF has only SWE / informal math (`BeyondAIME`, `ScienceOlympiad`). GitHub `Seed-Prover` holds papers, `MiniF2F.zip`, `imo2025`, `Putnam2025.zip`, `miniCTX-v2` outputs, and runtime—no train corpus. `ByteDance-Seed/BFS-Prover` GH is 404. |
| **`deepseek-ai`** | **Live** (2 repos) | **Live** (`deepseek-ai/DeepSeek-Prover-V2`) | **NO (2025–2026)** | `DeepSeek-ProverBench` (2025-04, 325 rows) is **eval-only**. `DeepSeek-Prover-V1` (2024-09, 27.5K rows) uses custom DeepSeek license. GH V2 repo has only paper + `minif2f-solutions.zip`. |
| **`google-deepmind`** (`formal-conjectures`) | **No official HF org** (community mirrors: `nielsr/formal-conjectures`, `phanerozoic/Lean4-FormalConjectures`) | **Live** (`google-deepmind/formal-conjectures`, 1,502 stars, Apache-2.0, pushed 2026-12-09) | **Eval / Discovery Only** | 9,740 statements across 2,190 files on Lean `v4.33.1`. Mostly open research conjectures + helper API lemmas; context-dependent on `FormalConjecturesForMathlib`. |
| **`Tonic`** | **Live** (68 repos; 1 Lean 4) | N/A | **NO (Eval-only)** | `Tonic/MiniF2F` (2025-02, 488 rows, MIT) is a repackaging of `miniF2F` valid+test. **DO NOT TRAIN.** |
| **`CMU`** / **`l3lab`** | **`CMU`: 0 repos**; **`l3lab`: Live** (11 repos) | **Live** (CMU L3 Lab) | **Eval / Premise / Legacy** | `miniCTX` (2025-02) & `miniCTX-v2` (2025-07) are **eval-only** context-dependent benchmarks. `lean-premises` (2025-05, Apache-2.0) is Mathlib premise retrieval. `ntp-mathlib*` (2024-09, Lean 4.4.0) is legacy. `KernelShift` (Arm kernels) & `far-explorer` (ProbXiv) are non-Lean. |
| **`EleutherAI`** | **Live** (100+ repos; **0 new 2025–2026 Lean 4**) | **Live** (`EleutherAI/math-lm`) | **NO (2025–2026)** | Only `proof-pile-2` (2023-10 pretraining mix) and informal `hendrycks_math`. |
| **`math-comp`** | **0 HF repos** | **Live** (`math-comp/math-comp`, 713 stars) | **NO (Not Lean 4)** | **Coq / Rocq** Mathematical Components library (CeCILL-B). Completely incompatible with Lean 4. |
| **`leanprover-community`** | **0 official HF repos** | **Live** (`leanprover-community/mathlib4`, 4,809 stars, Apache-2.0, `v4.37.0-rc2`) | **Mathlib Extraction Only** | Official source of Mathlib4. Community HF extractions: `mathlib-initiative/mathlib-tactics` (2.02M, Apache-2.0, 2026-11), `mathlib-types` (807K), `mathlib-const-dep` (807K), `MathlibPR/MathlibPR`. |
| **Newly Discovered 2025–2026 Orgs** | **Live** | **Live** | **YES (Major Pools)** | `nvidia` + `robertboy18`, `m-a-p` / `OProver`, `kfdong`, `EPFL-LARA` / `formalmathatepfl`, `davinci-prover` (GAIR-NLP), `stepfun-ai`, `SphereLab`, `iiis-lean`, `HyperCactus0`, `uw-math-ai`, `stoney0062`, `eth-sri`, `MathCorpus`, `BertilBraun`, `banach1729`, `formal-applied-math`, `yuanhezhang`, `MathArena`. |

---

## 3. Master Live Census of 2025–2026 Open Lean 4 Datasets

### 3.1 Large-Scale Trainable Theorem, Proof & RL/EI Pools (Standalone & Semi-Standalone)

| Exact Repo ID (HF / GH) | Last Mod | Rows / Theorems | License | Verified Schema Columns | Standalone vs Context | Orig. Lean Ver. | Contamination Risks (`miniF2F` / `ProofNet` / `PutnamBench` / `Mathlib`) |
|---|---|---|---|---|---|---|---|
| **`project-numina/NuminaMath-LEAN`** *(redir. from `AI-MO/NuminaMath-LEAN`)* | 2025-07-31 | **104,155** (20,152 human; 84,003 auto; 9,475 complete human proofs) | **Apache-2.0** | `uuid`, `problem`, `question_type`, `answer`, `author`, `formal_statement`, `formal_ground_truth`, `ground_truth_type`, `formal_proof`, `rl_data` (`n_correct_proofs`, `n_proofs`, `win_rate`), `source`, `problem_type`, `exam` | **Standalone** (`import Mathlib`) | `v4.15.0` | **HIGH vs miniF2F/Putnam** (`source` includes `olympiads`: 51.4K, `aops_forum`: 13.0K, `amc_aime`: 1.9K, `math_train`/`math_test`: 3.6K; `exam` includes `IMO`: 813, `USAMO`: 72, `HMMT`: 1,330). **LOW vs ProofNet/Mathlib.** |
| **`project-numina/Kimina-Prover-Promptset`** | 2025-08-13 | **24,418** (`synthetic`: 10,031; `autoformalizer`: 7,698; `human`: 6,689) | **Apache-2.0** *(README)* | `statement_id`, `natural_language`, `formal_statement`, `source`, `name` | **Standalone** (`import Mathlib`) | `v4.15.0` | **HIGH vs miniF2F/Putnam** (filtered hard slice of `NuminaMath-LEAN` with `win_rate <= 0.5` + Gemini variants + duplicated hard rows). **LOW vs ProofNet/Mathlib.** |
| **`nvidia/Nemotron-Math-Proofs-v1`** | 2026-12-08 *(created 2025-12)* | **219,516** `lean` split rows *(~550K statements / ~900K traces in full release)* | **CC-BY-SA-4.0** *(card; per-row `cc-by-4.0`)* | `problem`, `source`, `formal_statement`, `lean_header`, `url`, `user_name`, `user_url`, `sft_line_number`, `messages`, `uuid`, `used_in`, `tools`, `license` | **Standalone** (`lean_header` + `formal_statement`) | `v4.12` | **HIGH vs miniF2F/Putnam** (AoPS subset) & **MED vs ProofNet** (Math StackExchange undergraduate homework/textbook exercises, e.g., Rudin/Artin/Dummit-Foote). **LOW vs Mathlib.** |
| **`robertboy18/Nemotron-Math-Proofs-Lean-v4.34.1`** | 2026-11-24 | **`statements`: 368,218** (`mathstack`: 305,984; `aops`: 62,234); **`proofs`: 421,675** (over 121,586 unique stmts) | **CC-BY-SA-4.0** | `statements`: `uuid`, `name`, `source`, `lean`. `proofs`: `uuid`, `name`, `source`, `nemotron_turn`, `verified_by`, `statement_ported`, `axioms`, `lean` | **Standalone** (complete self-contained `.lean` file) | **`v4.34.1`** (Mathlib `d13f23b`) | Same upstream risk as `Nemotron-Math-Proofs-v1`: **HIGH vs miniF2F/Putnam** on `source == 'aops'`, **MED vs ProofNet** on `source == 'mathstack'`. **ZERO `sorry`/`native_decide`** (axiom-checked: `propext`, `Classical.choice`, `Quot.sound` only). |
| **`Goedel-LM/Goedel-Pset-v1`** | 2025-04-18 | **1,732,594** formal statements | **MIT** *(repo `LICENSE`)* | `problem_id`, `formal_statement`, `informal_statement` | **Standalone** (`import Mathlib`, `import Aesop`) | `v4.9.0-rc1` | **HIGH vs miniF2F/Putnam** (autoformalized from NuminaMath-CoT / AoPS / AMC / AIME / Olympiads). **LOW vs ProofNet/Mathlib.** |
| **`Goedel-LM/RL_dataset_V2`** | 2026-03-02 | **98,632** (`lean4_completion`: 49,994; `lean4_revision`: 48,638) | **Apache-2.0** | `subset`, `messages` (list of `{role, content}`) | **Standalone** (prompt embeds full Lean header + theorem) | `v4.9.0-rc1` | **HIGH vs miniF2F/Putnam** (drawn from Goedel-Pset-v1 + Numina + Lean-Workbook + scaffolded variants); **LOW-MED vs Mathlib/ProofNet**. |
| **`Goedel-LM/SFT_dataset_v2`** | 2026-03-02 | **1,745,010** SFT trajectories | **Apache-2.0** | `messages` | **Standalone** | `v4.9.0-rc1` | Same as `RL_dataset_V2` (**HIGH vs miniF2F/Putnam**; check for scaffolded eval-adjacent problems). |
| **`Goedel-LM/Lean-workbook-proofs`** | 2025-03-24 | **29,750** verified proofs | **MIT** *(repo `LICENSE`)* | `problem_id`, `full_proof` | **Standalone** (`import Mathlib`, `import Aesop`) | `v4.9.0-rc1` *(ported to `v4.27.0` in `banach1729/goedel-workbook-lean427`)* | **MED-HIGH vs miniF2F** (Lean-Workbook draws from AoPS/contest inequalities; authors decontaminated exact matches, near-dupes persist). **LOW vs ProofNet/Putnam/Mathlib.** |
| **`m-a-p/FineLeanCorpus`** | 2025-07-28 | **509,358** statements (CriticLean-verified, 79.19% human accuracy) | **Apache-2.0** *(README)* | `id`, `statement`, `lean_code`, `compile_result`, `eval_reasons`, `difficulty`, `difficulty_rationale`, `domain`, `domain_summary`, `source` | **Standalone** (`import Mathlib`) | `v4.15` *(est. mid-2025 Mathlib)* | **HIGH vs miniF2F/Putnam** (`source`: `AoPs`: 350.7K, `DeepMath-103k`: 45.9K, `NuminaMath-TIR`: 45.2K, `DeepTheorem`: 31.4K, `DeepScaleR`: 22.4K, `DAPO-Math-17k`: 8.9K, `Omni-MATH`: 1.2K, `Multi-Source_Math_Competition`: 1.0K). **LOW vs Mathlib.** |
| **`m-a-p/FineLeanCorpusProof`** *(gated=auto)* | 2025-08-25 | ~10+ shards of DeepSeek-Prover-V2-7B CoT-BoN proofs | **Unspecified** *(gated=auto)* | JSONL shards (`DeepSeek-Prover-V2-7B_lean_statement_part_*.jsonl`) | **Standalone** | `v4.15` | Same sources as `FineLeanCorpus`; **gated + unspecified license** — skip for clean F01 pool. |
| **`m-a-p/OProofs`** *(mirror: `OProver/OProofs`)* | 2026-05-19 | **6,804,694** theorem-proof pairs (~1.76M statements; 73 parquet shards) | **Apache-2.0** | `formal_statement`, `formal_proof`, `cot_proof`, `prompt` | **Mostly Standalone** (`import Mathlib`; some Mathlib-extracted) | `v4.15`–`v4.27` *(mixed public + OProver synth)* | **HIGH vs ALL FOUR (`miniF2F`, `PutnamBench`, `ProofNet`, `Mathlib`)** — aggregates public Lean repos (including Mathlib) + competition pools without a `source` column! **CRITICAL HAZARD:** verified sample contains `native_decide` (1/10 in first 10 rows). |
| **`kfdong/STP_Lean_0320`** *(and `STP_Lean`: 1.74M; `STP_Lean_SFT`: 235K)* | 2025-03-24 | **3,262,558** (`['conjecture']`: 2,751,225; `['statement']`: 404,412; `['mathlib']`: 106,921) | **MIT** | `prompt`, `target`, `weight`, `iteration`, `tag` | **Standalone** (for `conjecture` & `statement`); **Context/Mathlib** (for `mathlib`) | `v4.9.0-rc1` | **DIRECT MATHLIB CONTAMINATION** in `tag == ['mathlib']` (106,921 rows — **MUST DROP**). **MED vs miniF2F** on `['statement']` (Lean-Workbook). **VERY LOW** on `['conjecture']` (2.75M synthetic self-play conjectures!). |
| **`EPFL-LARA/lean-world-model-sft`** *(companion: `lean-compiler-training-corpus`: 4.84M)* | 2026-11-01 | **`train`: 2,763,895**; **`test` (unsolved catalog): 623,741** | **Apache-2.0** | `uuid`, `data_source`, `source_question`, `source_answer`, `source_answer_feedback`, `question`, `answer`, `proof_plan`, `valid`, `target_kind`, `proof_repair`, `lean_code`, `token_count`, `tactic_count`, `lean_score`, `lean_rank` | **Standalone** | `v4.15.0` | **HIGH vs miniF2F/Putnam** (inherits `Goedel-Pset-v1`, `NuminaMath-LEAN`, `Lean-Workbook`; provenance preserved in `data_source`!). |
| **`formalmathatepfl/rl_data`** | 2026-11-25 | **`train`: 65,221**; `train_filtered_qwen3_8b`: 21,825; `train_hard_qwen3_8b`: 36,858; `self_distillation`: 29,480 | **Unspecified** | `uuid`, `data_source`, `question`, `question_feedback` | **Standalone** | `v4.15.0` | Same upstream sources as `EPFL-LARA`; **unspecified license** — avoid as primary pool. |
| **`PrincetonPLI/Goedel-Prover-V3-train`** | 2026-12-04 | **`iter1`: 2,733** train / 53 val (536 tasks); **`iter2`: 4,693** train / 79 val (750 tasks) | **CC-BY-SA-4.0** | `messages`, `tools`, `task_id`, `key`, `task_source`, `kind`, `run`, `copy`, `qwen_proved`, `qwen_attempts`, `band`, `loss_model`, `segments`, `segment`, `summary`, `num_tokens`, `loss_tokens`, `group_id` | **Agentic Sandbox** (`/work/Main.lean` + `bash` tool; `statement` standalone + `palomar` `prefix`/`synthetic` context) | **`v4.34.0`** | **MED vs miniF2F/Putnam** (draws from `NuminaMath-LEAN` + `Nemotron-Math-Proofs-v1` + Palomar research repos). Trajectories are 55K–240K tokens (built for 27B agentic prover, too heavy for 1.5B single-shot EI/GRPO). |
| **`davinci-prover/agentic-prover-RL`** & **`agentic-prover-RL-env`** *(+ `SFT`: 35,291; `midtrain`: 1.79M `decompose-4.35-verified` + 329K `revision-4.35-verified`)* | 2026-11-16 | **4,030** RL tasks (`Nemotron-v3-RL` formalizations: 2,266; `oproof`: 1,525; `goedel`: 237; `RL_dataset_V2`: 2); 4,115 trajectories | **Unspecified / Mixed** (`NOTICE`: CC-BY-4.0 for 2,266 Nemotron tasks; unspecified for oProof/Goedel) | `task_id`, `task_type`, `theorem_statement`, `target_workspace`, `difficulty`, `source`, `source_id`, `source_license`, `successful_trajectories` | **Agentic Harbor Env** (Docker/workspace; standalone statements wrapped in `Challenge.lean`) | **`v4.35.0`** | **HIGH vs miniF2F/Putnam** (AoPS-derived `Nemotron-v3-RL` + `oProof` + `Goedel`). `source_license` is mixed/null on ~44% of tasks. |
| **`iiis-lean/NuminaMath-LEAN-Sol`** *(+ `NuminaMath-LEAN-Proof-Artifacts`: 36,679)* | 2026-01-23 / 2026-03-09 | **81,311** (`Sol`) / **36,679** (`Proof-Artifacts` w/ InfoTree & proof trees) | **Apache-2.0** | `uuid`, `problem`, `question_type`, `answer`, `formal_statement`, `formal_proof`, `source`, `statement_source`, `proof_source`, `solution`, `is_english`, `match_metadata` | **Standalone** | `v4.15.0` | Derivative enrichment of `project-numina/NuminaMath-LEAN` — identical contamination profile. Great if you want aligned NL solutions or InfoTree proof trees. |
| **`stepfun-ai/StepFun-Formalizer-Training`** | 2025-10-13 | **188,411** (`NuminaMath-Formal-SFT-183K` + `StepFun-Formalizer-RL-6K`) | **Apache-2.0** | `messages` (autoformalization chat format) | **Standalone** | `v4.15.0` | **CRITICAL CONTAMINATION:** `StepFun-Formalizer-RL-6K.parquet` **explicitly contains `MiniF2F`, `ProofNet`, `PutnamBench`, `Compfiles`, and `FormalMATH`**. Only `NuminaMath-Formal-SFT-183K.parquet` is usable (for autoformalization, not proof RL). |
| **`stoney0062/Leanabell-Prover-Formal-Statement`** *(+ `Traindata-SFT`: 218,988; `V2-Coldstart-DS`: 5,638)* | 2025-04-16 / 2025-08-22 | **1,133,283** statements / **218,988** SFT / **5,638** V2 coldstart | **Unspecified** (statements) / **Apache-2.0** (SFT & V2) | `problem`, `source`, `formal_statement` (statements); `prompt`, `output` (SFT) | **Standalone** | `v4.9.0-rc1` *(est.)* | **HIGH vs miniF2F/Putnam** (autoformalized from `numinamath_olympiads` + Lean-Workbook). Statements repo lacks explicit license. |
| **`BertilBraun/lean4-search-grpo-qwen3.5-4b`** | 2026-11-01 | **~59,000** verified statement pool + 15K search trees + 6,826 EI SFT blocks | **Mixed-source** (`LICENSE_SOURCES.md`) | JSONL (`verified_pool/verified.jsonl`, `search_trees/`, `expert_iteration_round_1/`) | **Standalone** | `v4.24`–`v4.34` *(check pool)* | Mixed upstream sources (includes `miniF2F-valid` in `evaluations/`). Valuable open reference recipe for 4B GRPO vs EI search trees, not primary license-clean pool. |
| **`banach1729/goedel-workbook-lean427`** | 2026-03-22 | **29,750** `.lean` files (**28,016** compiling on 4.27) + **60,341** traced tactic pairs | **Apache-2.0** | `theorem`, `state`, `tactic`, `depth`, `source` + individual `.lean` files | **Standalone** | **`v4.27.0`** | Port of `Goedel-LM/Lean-workbook-proofs` with 0 sorry/cheat verified; **MED-HIGH vs miniF2F**. |
| **`ricdomolm/numinamath-LEAN-trajs-850k`** | 2026-03-24 | **852,430** trajectories | **Unspecified** | `correct`, `response`, `n_in`, `n_out`, `name` | **Standalone** | `v4.15.0` | Unspecified license; derived from `NuminaMath-LEAN` (same contamination profile). |
| **`internlm/Lean-Workbook`** *(2024 baseline, active in 2025–2026)* | 2024-10-09 | **57,231** (WB) + **82,893** (WB+) = **140,124** JSON / **25,214** tactic parquet | **Apache-2.0** | `id`, `status`, `tactic`, `state_before`, `state_after`, `natural_language_statement`, `answer`, `formal_statement` | **Standalone** | `v4.8.0-rc1` | **MED-HIGH vs miniF2F** (AoPS/contest math). Heavily subsumed by `Goedel-Pset-v1`, `STP_Lean_0320`, and `FineLeanCorpus`. |

---

### 3.2 Mathlib-Derived, Tactic-Step, Proof-Repair & Raw GitHub Corpora (Context-Dependent / Auxiliary)

> **Warning:** Every Mathlib-derived dataset below has **100% direct overlap with `Mathlib`** and should **never** be mixed into a held-out Mathlib evaluation split. Several (`Herald_proofs`, `mathlib-tactics`, `APRIL`, `LeanTransitionCorpus`) are valuable for **tactic-level SFT, proof-repair SFT, or premise retrieval**, NOT standalone GRPO theorem pools.

| Exact Repo ID | Last Mod | Rows / Theorems | License | Verified Schema Columns | Standalone vs Context | Orig. Lean Ver. | Contamination Risks |
|---|---|---|---|---|---|---|---|
| **`FrenzyMath/Herald_statements`** | 2025-05-13 | **579,883** NL-FL statements | **Apache-2.0** | `id`, `informal_statement`, `formal_statement` | **Standalone** (extracted from Mathlib4 w/ `import Mathlib`) | `v4.11.0` | **100% Mathlib** (synthetically augmented + extracted from Mathlib4). Low vs miniF2F/Putnam. |
| **`FrenzyMath/Herald_proofs`** | 2025-05-13 | **44,553** annotated Mathlib proofs | **Apache-2.0** | `id`, `name`, `formal_theorem`, `informal_theorem`, `formal_proof`, `informal_proof`, `commented_proof`, `header` | **Context-dependent** (per-module Mathlib `header` + `variable` blocks) | `v4.11.0` | **100% Mathlib.** |
| **`FrenzyMath/state_tactic_pairs`** | 2025-07-11 | **56,407** EI state-tactic pairs (REAL-Prover) | **Apache-2.0** | `state`, `tactic` | **Tactic-step** (state-only) | `v4.11`–`v4.16` | **MED-HIGH vs Mathlib/miniF2F** (REAL-Prover EI traces). |
| **`FrenzyMath/lsv2-mathlib-v4.28.0-rc1-jsonl`** *(+ `mathlib_informal_v4.19.0`: 218K; `v4.16.0`: 188K)* | 2026-05-18 | **310,579** Mathlib declarations | **Apache-2.0** | `name`, `module_name`, `type`, `kind`, `index`, `signature`, `value`, `informal_name`, `informal_description` | **Context-dependent** (Mathlib retrieval index) | **`v4.28.0-rc1`** | **100% Mathlib.** Great for premise retrieval / informalization. |
| **`mathlib-initiative/mathlib-tactics`** *(+ `mathlib-types`: 807K; `mathlib-const-dep`: 807K)* | 2026-11-18 | **2,019,937** tactic transitions; **807,065** declarations | **Apache-2.0** | `module`, `startPos`, `endPos`, `nextStartPos`, `goals`, `goalsAfter`, `ppTac`, `elaborator`, `kind` | **Context-dependent** (Mathlib commit `fc4f59e5`) | **`v4.34`+ (Nov 2026 Mathlib)** | **100% Mathlib.** Cleanest up-to-date Mathlib tactic & dependency graph extraction. |
| **`HyperCactus0/LeanTransitionCorpus`** | 2026-10-01 | **530,124** train / 31,691 dev / 62,077 internal_test | **Apache-2.0** *(packaging; upstream mixed)* | `example_id`, `source_dataset`, `lean_version`, `mathlib_version`, `theorem_name`, `theorem_statement_raw`, `imports`, `state_before_raw`, `state_before_structured`, `tactic_raw`, `state_after_raw`, `terminal`, `available_context`, `provenance` | **Tactic-step** (rich elaborator AST/`Expr`) | Multi-version (pinned per row) | **100% Mathlib + DeepSeek-Prover + Goedel-Workbook + Numina + OProofs** (explicit `source_dataset` column allows filtering). |
| **`uw-math-ai/APRIL`** | 2026-02-27 | **~260,000** proof-repair tuples | **Apache-2.0** | JSONL splits (`lme`, `mlme`, `thme`, `tme` train/test) with error diagnostics & fixes | **Mixed** (Mathlib + competition repair) | `v4.15`–`v4.24` | **HIGH vs Mathlib.** Ideal for proof-repair SFT auxiliary mix, not theorem-pool GRPO. |
| **`EPFL-LARA/lean-compiler-training-corpus`** | 2026-11-01 | **4,836,380** compiler-labeled programs | **Apache-2.0** | `source_code`, `validation`, `isValid` | **Standalone** (verifier/critic training) | `v4.15.0` | **HIGH vs miniF2F/Putnam** (prover rollouts on Goedel/Numina). Useful for PRM/verifier training. |
| **`MathCorpus/lean-source`** | 2026-11-29 | **11,365** public Lean 4 repos / **6,093,601** unique blobs | **Per-repository** (`license_class` col) | `blobs`: `hash`, `size`, `content`; `repos`: `repo`, `commit`, `license`, `license_class`, `n_files` | **Raw Repo Source** (context-dependent) | Mixed Lean 4 | **CONTAINS ALL PUBLIC REPOS** (Mathlib4, miniF2F, PutnamBench, ProofNet, formal-conjectures). Use ONLY for CPT/mid-training after strict repo blocklisting! |
| **`formal-applied-math/formal-mathfin-theorems`** | 2026-12-09 | **1,026** sorry-free math finance theorems | **Apache-2.0** | `id`, `name`, `domain`, `formalization_status`, `description`, `lean_code`, `source_file`, `provenance` | **Context-dependent** (Mathlib + `BrownianMotion` pkg) | **`v4.36.0`** | **ZERO vs miniF2F/ProofNet/Putnam/Mathlib.** Novel domain (Itô calculus / Black-Scholes). |
| **`yuanhezhang/lean4-stat-learning-theory-corpus`** | 2026-02-07 | **470** files/entries | **Apache-2.0** | `path`, `imports`, `premises` | **Context-dependent** (custom SLT repo) | `v4.20`+ | **ZERO vs miniF2F/ProofNet/Putnam/Mathlib.** |
| **`l3lab/lean-premises`** *(+ `l3lab/ntp-mathlib`: 213K, 2024-09, Lean 4.4.0)* | 2025-05-21 | Mathlib + Batteries + Lean core premises & embeddings | **Apache-2.0** | Branch-per-Lean-version premise store | **Retrieval index** | Multi-branch | **100% Mathlib.** |
| **`internlm/Lean-Github`** *(2024 baseline)* | 2024-07-25 | **218,866** tactic steps (~29K theorems from 100+ repos) | **Apache-2.0** | `url`, `commit`, `file_path`, `full_name`, `tactic`, `state_before`, `state_after` | **Context-dependent** | `v4.7`–`v4.8` | **HIGH vs Mathlib & GitHub benchmarks** (contains popular Lean 4 repos). |

---

### 3.3 Evaluation Benchmarks & Discovery Corpora (DO NOT TRAIN — Use for Eval / Decontamination Blocklist)

| Exact Repo ID (HF / GH) | Last Mod | Size | License | Lean Ver. | Role / Notes |
|---|---|---|---|---|---|
| **`google-deepmind/formal-conjectures`** *(GH; HF mirror: `nielsr/formal-conjectures`)* | 2026-12-09 | **9,740** statements / 2,190 files | **Apache-2.0** | `v4.33.1` | Open & solved research conjectures (Erdős, OEIS, Hilbert, papers). Context-dependent on `FormalConjecturesForMathlib`. Zero-contamination discovery eval. |
| **`deepseek-ai/DeepSeek-ProverBench`** | 2025-04-30 | **325** problems (AIME 24/25 + undergraduate) | Unspecified | `v4.9.0-rc1` | **EVAL ONLY.** Standalone (`name`, `area`, `header`, `formal_statement`). |
| **`Goedel-LM/MathOlympiadBench`** | 2025-08-06 | **360** problems (Compfiles + IMOSLLean4) | **Apache-2.0** | `v4.9.0-rc1` | **EVAL ONLY.** High overlap with NuminaMath-LEAN IMO/USAMO rows—blocklist both ways. |
| **`SphereLab/FormalMATH-All`** / **`FormalMATH-Lite`** | 2025-05-04 | **5,560** (`All`) / **425** (`Lite`) | **MIT** | `v4.15` | **EVAL ONLY** (olympiad + undergraduate; includes `blue_prove`, Mathlib-adjacent, contest sources). |
| **`project-numina/CombiBench`** | 2025-07-13 | **100** test problems | **MIT** | `v4.15.0` | **EVAL ONLY.** Combinatorics benchmark (incl. fill-in-the-blank). |
| **`project-numina/GeometryLeanBench`** | 2025-07-23 | **122** problems | Unspecified | `v4.15.0` | **EVAL ONLY.** Formal Lean 4 geometry. |
| **`project-numina/minif2f_test`** / **`Tonic/MiniF2F`** / **`roozbeh-yz/miniF2F_v2`** / **`yangky11/miniF2F-lean4`** (GH) | 2025–2026 | **244** test / **488** full | Apache-2.0 / MIT | `v4.9`–`v4.24.0` | **PROTECTED EVAL SPLIT.** Must be in every decontamination index. |
| **`PAug/ProofNetSharp`** / **`PAug/ProofNetVerif`** / **`UDACA/proofnet-lean4`** | 2025-01..03 | **185** valid / **186** test (371 total) | MIT / Unspec. | `v4.7`–`v4.16.0-rc2` | **PROTECTED EVAL SPLIT.** Must be in every decontamination index (critical against `Nemotron` `mathstack`!). |
| **`trishullab/PutnamBench`** (GH) | 2026-12-08 | **~660+** Putnam problems | None (GH) | `v4.33.1` | **PROTECTED EVAL SPLIT.** Must be in every decontamination index (critical against AoPS/Numina!). |
| **`l3lab/miniCTX`** & **`l3lab/miniCTX-v2`** | 2025-02 / 2025-07 | **662** (`v1`) / **668** (`v2`: 7 repos) | **Apache-2.0** | `v4.8`–`v4.16` | **EVAL ONLY.** Context-dependent repository theorem proving (FLT, Carleson, ConNF, HepLean, Seymour, Foundation, Mathlib). |
| **`uw-math-ai/FormalArXiv`** | 2026-10-21 | **89** research theorems (Aug 2026 arXiv) | Other | `v4.33`+ | **EVAL ONLY.** Post-cutoff arXiv research benchmark. |
| **`MathArena/arxivlean-0326`** & **`arxivlean-0626`** | 2026-05 / 2026-09 | **41** + **46** = **87** problems | **CC-BY-SA-4.0** | `v4.28`+ | **EVAL ONLY.** Contamination-free monthly arXiv Lean 4 evals. |
| **`eth-sri/lean-lean`** | 2026-10-04 | **64** Lean 4 repositories | Mixed-upstream | Multi-version | **EVAL ONLY.** Agentic proof/codebase compression benchmark. |
| **`EPFL-LARA/lean-evaluation-benchmark`** | 2026-11-01 | **68,932** candidate proof programs | **Apache-2.0** | `v4.15.0` | **EVAL ONLY.** Verifier/critic evaluation benchmark. |
| **`m-a-p/CriticLeanBench`** | 2025-07-09 | **500** autoformalization critic items | Unspecified | `v4.15` | **EVAL ONLY.** Autoformalization semantic equivalence benchmark. |
| **`iiis-lean/lean-math-formal-corpus`** | 2026-03-16 | **2,877** aggregated eval/train items | Unspecified | `v4.9` / `v4.15` / `v4.27` | Multi-source benchmark aggregator (contains `CombiBench`, `DeepSeek_ProverBench`, `Herald`, `NuminaMath_LEAN`). **DO NOT TRAIN.** |

### 3.4 Verified Non-Lean-4 / False-Positive Datasets (Explicitly Excluded)

Confirmed via live schema & sample-row inspection to prevent accidental ingestion:
- **`nvidia/Nemotron-Math-Proofs-v2`** (23,799 rows), **`v3-SFT`** (414,890 samples / 15,818 problems), **`v3-RL`** (9,597 prompts) — **Informal natural-language proof/verification traces** (DeepSeekMath-V2 style), ZERO Lean 4 code.
- **`lm-provers/FineProofs-SFT`** (7,777), **`FineProofs-RL`** (5,227), **`ProofBench`** (145), and **`FineEnvs/fineproof-envs-train`** (5,073) — **Informal Olympiad proofs graded by LLM-judge rubrics**, NOT Lean 4.
- **`internlm/AdvancedMathBench`** (2026-09) — Informal natural-language prover/verifier benchmark.
- **`math-comp/math-comp`** (GH) — **Coq/Rocq**, NOT Lean 4.
- **`l3lab/KernelShift`** (Arm AArch64 kernels) & **`l3lab/far-explorer-2026-09-30`** (informal ProbXiv math) — NOT Lean 4.
- **`uw-math-ai/theorem-search-dataset-permissive`** — Informal arXiv LaTeX theorems, NOT Lean 4.

---

## 4. Top 5 Recommended Standalone Train-Only Theorem Pools for `F01` (1.5B) EI & GRPO on Lean 4.34.1

Selection criteria for a **1.5B** prover under EI/GRPO on **Lean 4.34.1**:
1. **Immediately downloadable** (non-gated Parquet/JSONL on HF).
2. **Clean, auditable license** (Apache-2.0 / MIT preferred; CC-BY-SA-4.0 acceptable for internal RL/EI training—note ShareAlike obligation only triggers if redistributing adapted dataset derivatives).
3. **Standalone** single-file `import Mathlib` theorems compatible with fast stateless Lean 4.34.1 kernel verification.
4. **Calibrated difficulty ladder for 1.5B:** Must supply high-density easy-to-medium problems (so pass@16/32 is non-zero from Iteration 0) scaling smoothly to olympiad/undergraduate problems (avoiding 0%-reward collapse on open research conjectures or 100K-token multi-turn agentic traces).

### Rank 1: `robertboy18/Nemotron-Math-Proofs-Lean-v4.34.1` (Upstream: `nvidia/Nemotron-Math-Proofs-v1`)
- **Why #1 for Lean 4.34.1:** The **only** large-scale standalone dataset already ported, type-checked (`pp.all`), and axiom-checked (`propext`, `Classical.choice`, `Quot.sound` only) on **exact Lean v4.34.1 + Mathlib v4.34.1 (`d13f23b`)**. Zero compiler-migration loss.
- **Scale & Composition:** `statements` config = **368,218** compiling theorems (`mathstack`: 305,984; `aops`: 62,234); `proofs` config = **421,675** verified proofs over 121,586 theorems (usable directly for F01 cold-start SFT warmstart before EI/GRPO!).
- **License:** `CC-BY-SA-4.0` (upstream `nvidia/Nemotron-Math-Proofs-v1` explicitly marked commercial-ready under CC-BY-SA-4.0; `mathstack` rows inherit StackExchange CC-BY-SA-4.0).
- **1.5B Role:** Primary **undergraduate + competition backbone** AND **zero-friction Lean 4.34.1 SFT warmstart** (start EI on the 246K unproven-by-Goedel-V2 `statements` + harder `mathstack` slice, and bootstrap SFT on short verified proofs `len < 1,500 chars` from `proofs`).
- **Exact Decontamination Filters:**
  1. Partition `source == 'aops'` vs `source == 'mathstack'`.
  2. Against **`ProofNet`** (`valid+test`, 371 problems): run strict **MathStackExchange-to-ProofNet** filter (13-gram informal `problem` overlap + cosine similarity $\ge 0.82$ on `problem` via `bge-large` / `text-embedding-3-small`, because `mathstack` frequently contains Rudin/Artin/Dummit-Foote textbook exercises!).
  3. Against **`miniF2F`** & **`PutnamBench`**: run 13-gram informal + normalized AST/type-signature hash + regex drop for Putnam/IMO/USAMO/AIME/AMC identifiers in `problem` metadata (join `uuid` back to `nvidia/Nemotron-Math-Proofs-v1` to inspect raw `problem` text!).

### Rank 2: `project-numina/NuminaMath-LEAN` + `project-numina/Kimina-Prover-Promptset`
- **Why #2:** Highest human-curated competition quality (**20,152 human-formalized** statements, **9,475 complete human proofs**) + **empirically proven at 1.7B scale** (`Kimina-Prover-RL-1.7B` trained on `Kimina-Prover-Promptset` reached 76.63% Pass@32 on miniF2F).
- **Scale & Composition:** **104,155** total statements (`NuminaMath-LEAN`) + **24,418** RL-hardened prompts (`Kimina-Prover-Promptset`, filtered for `win_rate <= 0.5` + synthetic variants).
- **License:** **Apache-2.0** (cleanest commercial/permissive license).
- **1.5B Role:** High-signal **GRPO core pool** using built-in `rl_data.win_rate` for adaptive curriculum (`0.1 <= win_rate <= 0.6` first, then `win_rate == 0.0` + `Kimina-Prover-Promptset`).
- **Lean 4.34.1 Porting Filter:** Originally Lean `v4.15.0`. Run single-pass `lake env lean` elaboration check on `formal_statement` + `:= by sorry` (with standard Mathlib v4.34.1 deprecation rewrites: e.g., `Finset.sum_comm`, `Nat.cast` coercions, `Real.rpow` namespace shifts); expect ~75–85% immediate compilation (~80K+ theorems).
- **Exact Decontamination Filters:**
  1. **Metadata hard-drop:** Exclude `source in {'amc_aime', 'math_test'}` and inspect/cross-check `source in {'olympiads', 'aops_forum', 'math_train'}` and `exam in {'IMO', 'USAMO', 'Putnam'}` (note: `IMO` has 813 rows and `USAMO` has 72 rows—high overlap with `miniF2F`, `PutnamBench`, and `MathOlympiadBench`).
  2. **Cross-hash:** Apply the 4-layer decontamination pipeline (Section 5) on both `problem` (NL) and `formal_statement` (FL).
  3. **Dedup `Kimina-Prover-Promptset`:** Deduplicate repeated rows (the card explicitly notes hard problems were duplicated for RL weighting) before mixing with `NuminaMath-LEAN`.

### Rank 3: `m-a-p/FineLeanCorpus`
- **Why #3:** **509,358** standalone Lean 4 statements that passed both Lean compilation AND **CriticLean** semantic-equivalence filtering (79.19% human-audited faithfulness—dramatically fewer vacuous/false formalizations than uncriticized autoformalizers). Uniquely provides **`difficulty` scores** and **`domain` taxonomy** per row.
- **Scale & Composition:** 509,358 statements across 12 sources (`AoPs`: 350.7K, `DeepMath-103k`: 45.9K, `NuminaMath-TIR`: 45.2K, `DeepTheorem`: 31.4K, `DeepScaleR`: 22.4K, `DAPO-Math-17k`: 8.9K, etc.).
- **License:** **Apache-2.0** (explicitly stated in `README.md`; respect upstream source attribution).
- **1.5B Role:** **Difficulty-stratified EI/GRPO curriculum engine**—select `difficulty in [1, 4]` for early 1.5B EI rounds where solve rates are 25–60%, then unlock `difficulty in [5, 7]` for late GRPO rounds.
- **Lean 4.34.1 Porting Filter:** Run Lean 4.34.1 `:= by sorry` elaboration check + drop any row where `compile_result` has non-sorry errors or vacuous hypotheses (add negation-disproof sanity filter: reject statements proved in `< 1s` by `exfalso; linarith`/`omega`/`aesop` on contradictory hypotheses!).
- **Exact Decontamination Filters:**
  1. **Metadata hard-drop:** Drop `source in {'Omni-MATH', 'Multi-Source_Math_Competition'}` (high overlap with recent olympiad/Putnam/ProverBench evals).
  2. Run Section 5 4-layer decontamination on `statement` (NL) and `lean_code` (FL) against `miniF2F`, `ProofNet`, `PutnamBench`, `DeepSeek-ProverBench`, `MathOlympiadBench`, and deduplicate against Pools #1 and #2.

### Rank 4: `Goedel-LM/RL_dataset_V2` (+ `Goedel-LM/Goedel-Pset-v1` Statement Lake)
- **Why #4:** Massive, permissive (**Apache-2.0** / **MIT**) dual-mode pool combining (a) **49,994** curated RL whole-proof prompts + **48,638** compiler-error self-revision prompts (`RL_dataset_V2`), and (b) **1,732,594** standalone statements (`Goedel-Pset-v1`) covering elementary-to-olympiad mathematics.
- **Scale & Composition:** 98,632 RL prompts (`RL_dataset_V2`) + 1,732,594 statements (`Goedel-Pset-v1`).
- **License:** **Apache-2.0** (`RL_dataset_V2`) and **MIT** (`Goedel-Pset-v1`, verified in repo `LICENSE`).
- **1.5B Role:**
  - `Goedel-Pset-v1` provides the **broadest easy/medium runway** for 1.5B Expert Iteration (preventing sample starvation across 5–10 EI rounds).
  - `RL_dataset_V2` (`subset == 'lean4_revision'`) enables **verifier-guided self-correction** training on a 1.5B model without needing 100K-token bash trajectories.
- **Lean 4.34.1 Porting Filter:** Originally `v4.9.0-rc1` (oldest among Top 5). Expect ~55–70% raw elaboration pass rate on Lean 4.34.1 (~1.0M+ compiling statements from `Goedel-Pset-v1`). Strip legacy `import Aesop` only if unnecessary or ensure `Aesop` is in `lakefile` (it is bundled in Mathlib4) and normalize deprecated `open BigOperators Real Nat Topology Rat` headers.
- **Exact Decontamination Filters:**
  1. Strip the `Complete the following Lean 4 code:` wrapper in `RL_dataset_V2` to extract raw theorem signature + docstring before hashing.
  2. Cross-deduplicate heavily against `NuminaMath-LEAN` and `FineLeanCorpus` (all three draw from NuminaMath/AoPS).
  3. Run Section 5 4-layer decontamination against all protected eval splits.

### Rank 5: `kfdong/STP_Lean_0320` (Strictly Filtered to `tag in {['conjecture'], ['statement']}`)
- **Why #5:** The **largest cleanly MIT-licensed synthetic conjecture pool** (**2,751,225** self-play conjectures + **404,412** Lean-Workbook statements) with **near-zero natural-language benchmark contamination** on the conjecture split—solving the #1 failure mode of multi-round GRPO on 1.5B models (memorizing finite AoPS prompt sets).
- **Scale & Composition:** **3,155,637** usable rows after **strictly dropping all 106,921 `tag == ['mathlib']` rows**.
- **License:** **MIT**.
- **1.5B Role:** **Anti-overfitting & OOD generalization fuel** for late-stage EI/GRPO + diverse proof-tactic exploration (statements are guaranteed provable in Lean 4.9.0-rc1 since every row has a verified `target` proof!).
- **Lean 4.34.1 Porting Filter:** Originally `v4.9.0-rc1`. Filter `prompt` (statement) + `target` (proof) through Lean 4.34.1; keep compiling statements for GRPO and axiom-checked compiling proofs for optional SFT replay. Drop degenerate/trivial conjectures (e.g., `target` solved solely by `rfl`, `trivial`, `simp`, or containing `native_decide`).
- **Exact Decontamination Filters:**
  1. **Mandatory tag gate:** `assert row["tag"] != ["mathlib"]` (eliminates 100% of direct Mathlib rows).
  2. **Sub-theorem / lemma deduplication:** Deduplicate by normalized goal AST so variants of the same Lean-Workbook theorem (`['statement']`) do not dominate sampling weight, and run Section 5 decontamination on `['statement']` vs `miniF2F`.

### Notable Runner-Up (Pool #6 — Auxiliary SFT / Proof-Harvest Only): `m-a-p/OProofs`
- **6,804,694** theorem-proof pairs, **Apache-2.0**, 73 parquet shards. Excluded from the Top 5 standalone GRPO pools because: (1) **no `source` column** makes Mathlib vs competition separation require full Mathlib AST/name matching; (2) **verified `native_decide` usage** (1/10 in first 10 rows) requires mandatory `#print axioms` re-verification before using any proof for SFT; (3) heavy duplication across Numina/Goedel/FineLean. Once filtered via `#print axioms` + Mathlib exclusion + deduplication, it is an excellent supplementary SFT cold-start proof harvest.

---

## 5. Exact 4-Layer Decontamination & Lean 4.34.1 Ingestion Protocol for `F01`

Before a single theorem enters the `F01` EI/GRPO prompt store, run this deterministic, zero-leakage pipeline against the **Protected Eval Blocklist** (`miniF2F` valid+test [488], `ProofNet` valid+test [371], `PutnamBench` [~660], `DeepSeek-ProverBench` [325], `MathOlympiadBench` [360], `CombiBench` [100], `FormalMATH-All` [5,560], `FormalArXiv` [89], `ArXivLean` [87], and the full `Mathlib v4.34.1` declaration table):

1. **Layer 1 — Source & Metadata Blocklist (Pre-Download / Streaming):**
   - Drop `kfdong/STP_Lean_0320` where `tag == ['mathlib']`.
   - Drop `stepfun-ai/StepFun-Formalizer-Training` file `StepFun-Formalizer-RL-6K.parquet` entirely.
   - Drop `project-numina/NuminaMath-LEAN` where `source in {'amc_aime', 'math_test'}` and flag `exam in {'IMO', 'USAMO', 'Putnam'}` for mandatory Layer 2–3 check (or hard-drop if strict zero-olympiad-overlap policy is enforced).
   - Drop `m-a-p/FineLeanCorpus` where `source in {'Omni-MATH', 'Multi-Source_Math_Competition'}`.
   - Drop any theorem whose declaration name matches `(?i)(minif2f|putnam|proofnet|imo_\d{4}|usamo_\d{4}|aime_\d{4}|amc\d+_\d{4}|mathd_|induction_|numbertheory_|algebra_\d+.*test)` when also overlapping eval years/IDs.

2. **Layer 2 — Formal Lean 4 Canonical Normalization & Exact/Near-Exact Hash:**
   - Strip all comments (`/- ... -/`, `-- ...`), imports, `open`, `set_option`, docstrings, theorem identifiers (`theorem <NAME>` $\rightarrow$ `theorem _`), and whitespace; alpha-rename bound variables canonically (or compare Lean 4.34.1 elaborated `Expr` / `pp.all` target type string after stripping binder names).
   - Drop any training candidate whose canonicalized formal statement has exact SHA-256 match OR Jaccard 5-token shingle similarity $\ge 0.80$ with ANY theorem in the Protected Eval Blocklist or `Mathlib v4.34.1` (for Mathlib holdout cleanliness).

3. **Layer 3 — Informal Natural-Language 13-Gram & Semantic Embedding Gate:**
   - For every pool carrying natural-language statements (`NuminaMath-LEAN`, `Nemotron-Math-Proofs-v1`, `FineLeanCorpus`, `Goedel-Pset-v1`), normalize LaTeX (lowercase, strip `\left`, `\right`, `$`, punctuation, whitespace) and compute:
     - **13-gram substring match** against all informal statements in `miniF2F`, `ProofNet`, `PutnamBench`, `DeepSeek-ProverBench`, `MathOlympiadBench`, and `CombiBench` $\rightarrow$ **hard drop** on any match.
     - **Dense embedding nearest-neighbor check** (`BAAI/bge-large-en-v1.5` or `Qwen3-Embedding`): **hard drop** any candidate with cosine similarity $\ge 0.85$ (`>= 0.82` for `Nemotron` `mathstack` vs `ProofNet` and `aops` vs `PutnamBench`) to any protected eval problem.

4. **Layer 4 — Lean 4.34.1 Kernel Soundness, Non-Vacuity & Anti-Cheat Gate:**
   - Compile `<header> + <formal_statement> := by sorry` on exact **`leanprover/lean4:v4.34.1` + Mathlib `v4.34.1`** with a 15s timeout and `maxHeartbeats 200000`. Keep ONLY clean-elaborating statements (zero errors; single expected `sorry` warning).
   - **Vacuity / False-Hypothesis Check:** Run a fast 2s disproof probe (`theorem _neg : False := by ...` / `by exfalso; first | omega | linarith | nlinarith | decide | simp_all`) on hypotheses; discard autoformalizations with contradictory hypotheses (eliminates ~5–12% of autoformalized garbage that causes GRPO reward hacking via `exfalso`).
   - **Axiom & Tactic Whitelist (for any SFT proof or GRPO reward verifier):** Require `#print axioms <thm>` $\subseteq \{\texttt{propext}, \texttt{Classical.choice}, \texttt{Quot.sound}\}$. Explicitly **ban** `sorry`, `admit`, `axiom`, `native_decide` (`Lean.ofReduceBool`), `implemented_by`, `unsafe`, `set_option ... false`, and metaprogramming escape hatches.

---

## 6. Recommended `F01` (1.5B) Mixing Recipe Summary

| Stage | Target Volume (Post-Filter on Lean 4.34.1) | Source Pool Mix | Purpose |
|---|---|---|---|
| **SFT Cold-Start** *(optional warmstart)* | 150K–250K verified short proofs (`< 2K tokens`, 0 `native_decide`) | 50% `robertboy18/Nemotron-Math-Proofs-Lean-v4.34.1` (`proofs`) + 20% `NuminaMath-LEAN` (human complete) + 20% `Goedel-LM/SFT_dataset_v2` (4.34.1 re-verified) + 10% `uw-math-ai/APRIL` (repair) | Native Lean 4.34.1 syntax, tactic fluency & compiler-error self-repair |
| **EI Rounds 1–3** *(1.5B bootstrap)* | ~400K easy/medium standalone theorems | 35% `Nemotron-Lean-v4.34.1` (`mathstack` + clean `aops`) + 30% `FineLeanCorpus` (`difficulty 1–4`) + 25% `Goedel-Pset-v1` (4.34.1 compiling) + 10% `NuminaMath-LEAN` (`win_rate > 0.2`) | High pass@16 yield (20–50%) for dense verified self-training signal |
| **GRPO / Online RL** *(1.5B Frontier)* | ~120K–180K medium/hard standalone theorems | 30% `NuminaMath-LEAN` + `Kimina-Prover-Promptset` + 25% `Nemotron-Lean-v4.34.1` (`statements` unsolved slice) + 20% `Goedel-LM/RL_dataset_V2` (`completion` + `revision`) + 15% `FineLeanCorpus` (`difficulty 4–7`) + 10% `STP_Lean_0320` (`['conjecture']` only) | Maximizes gradient variance (`0 < pass@k < 1`), prevents prompt memorization, transfers to Olympiad & undergrad evals |
