# Pre-Registered Controlled Generational Learning Protocol: `G1 -> G2` (v13 — Post-Astra-19 Complete 12/12 Closure)

> **Status:** `PRE-REGISTERED v13 — ZERO REAL G2 EXECUTION PERFORMED` (supersedes v1–v12; preserves ALL 19 untouched v11 carry-forward artifacts byte-identically, closes the `G2-03` synthetic CLI isolation regression, AND closes EVERY Audit 19 finding across `G2-07` (a/b/c), `G2-11`, and runtime verifier SHA-256 pinning!).
> **Execution Gate:** Requires (1) GPT-6.2 Astra Extra High (`codex / gpt-6.2-astra`, `reasoningEffort=xhigh`, `serviceTier=default`) clearance of v13 (Audit 20), and (2) explicit Director written execution sign-off passing `--director-authorized`. Mode B (`DM-C04 v2` confirmatory `EV2` + parsed Batch 8 5-component exploratory `EV3`) is eligible upon Audit 20 clearance + Director sign-off; Mode A remains explicitly gated on an independently executed real terminal Batch 10 summary JSON produced by `run_v3_batch10_public_unseen.sh` at `E:/AI_RESEARCH_DATA/runs/v952_comparator_v3_batch10/v3_batch10_summary.json`.
> **Strict Claim Scope (`G2-12` PASS):** Supports **only one controlled `G1 -> G2` generational transition**, reporting **DeepMind `DM-C04 v2` `EV2` zero-shot premise retrieval** and **OpenAI Math `EV3` live proof reconstruction** strictly separately. Does **not** claim RSI, DeepMind proof verification, or Lean `4.36.0` V3 certification.

---

## 0. Complete Cryptographic Artifact & Live Verification Registry (`23/23` Artifacts Pinned)

All 19 carry-forward artifacts from v11 remain **byte-for-byte unchanged**. Only `run_v3_batch10_public_unseen.sh` and `g2_role3_evaluator.py` were hardened for v13, accompanied by the v13 verification & fault-injection script and live certificate.

| Artifact | Role / Finding Closed | SHA-256 Digest |
|---|---|---|
| `state/full_corpus_v952/non_sealed_family_allowlist.v2.json` | Strict 339-family allowlist (37 sealed excluded; G2-02 PASS; unchanged from v11) | `9b3c28bef1d42d29a402a8397486086154f3273ee1edc12e74b85e8446de64b0` |
| `state/deepmind_v952/dm_c04_protected_family_exclusion_manifest.v3.json` | Explicit 72+120=192 DeepMind exclusions (G2-03; unchanged from v11) | `89d3f3a8115f221fd7cb1376153d96f444c631f98de9643df3c4741ae7641ac6` |
| `research_v952/g2_worker_isolation_guard_v2.py` | Cross-OS guard + exact-file Qwen loaders preserving FP32 RoPE inv_freq buffers + manifest_sha256 release gate + `evaluator_ev3` scope (G2-02, G2-03; unchanged from v11) | `19764894fcc3c7917e9f32a027b59318c970b571fcf3d924a25acb64e59646c2` |
| `state/g1_v952/g2_worker_isolation_canary_certificate.v2.json` | Live 24/24 POSIX mediated-open, symlink, direct-bypass, containment-before-read & drift-boundary cert (G2-02, G2-03; unchanged from v11) | `66fe6b1218bedaea7290e781f536326900545a7b76bee154e3151be502479f85` |
| `research_v952/g2_build_train_b_statement_roster.py` | Exact symmetric Lean 4.34.1 kernel whnf+ppExpr normalizer on ALL 64/64 Train-A modules + 27 Train-B targets (G2-01 PASS; unchanged from v11) | `6b10809e5ab802fe58683c7db4e59e81d890589d114b5940956600fd60f56669` |
| `state/g1_v952/g2_train_b_frozen_manifest.json` | Frozen post-Batch-9 Train-B survivors (28 ch / 27 comps, 28/28 export SHAs; G2-01 PASS; unchanged from v11) | `c39a466d32445e75c1e12b5e4dfbdca47a67255b2d768783c1914a1375b13995` |
| `state/g1_v952/g2_train_b_statement_roster.json` | Frozen exact-symmetric Lean 4.34.1 roster (42,849 Train-A thms whnf-normalized; 27/27 retained / 26 comps; G2-01 PASS; unchanged from v11) | `6dab1c7ddc6343c33b61afdde72932511be450d8be3df3a69047ad7f485f302d` |
| `research_v952/g2_stripped_lean_verifier_v3.py` | Guard-mediated stripped Lean 4.34.1 verifier with transitive pinnedTy statement-dep axiom audit + Aesop/Qq foundation modules (`27/27` Train-B + `15/15` public EV3 clean; G2-04 PASS; unchanged from v11) | `21d0cb7b696f13da7b792b3386c9095adbc640ca2d5b62b7094b6b9df24e1f05` |
| `state/g1_v952/g2_stripped_verifier_real_replay_certificate.v3.json` | Live 26/26 Appendix-A + 27/27 Train-B PINNED_TYPE_CLEAN + BoundedTreewidthL1 rc=0 + ParityLifts replay cert (G2-04 PASS; unchanged from v11) | `818791068ec437081ea5ab7c87b8d9aeffb986377e781ab9a256fe1d0dee3eb5` |
| `state/g1_v952/g2_real_target_proof_bundle_paritylifts.v3.json` | Content-addressed proof bundle with 4 exact retrieved-used positives (G2-04 PASS; unchanged from v11) | `99014f6b454b83ffbfeff7e355aa2e4ad8bcebebc14d05f638a27fdcbad07d61` |
| `state/g1_v952/g1_base_model_and_checkpoint_sha256_manifest.json` | Qwen2.5-1.5B all 10 files + 7 checkpoints + 86 historical bindings (G2-05, G2-10 PASS; unchanged from v11) | `06bb56beced16d4fff1a55f293758f824b7973062ede0d524f6f9f0524c56727` |
| `state/g1_v952/g2_fp8_initializer_mask_sampler_certificate.json` | Live production FP8 initializer, 187M trainable mask & sampler RNG check (G2-05 PASS; unchanged from v11) | `f054e1d731b04d0f2c1237d3aef4006c3747d25e6233502a6e8cbfb6d963de65` |
| `research_v952/eval_g2_deepmind_transfer.py` | Dedicated G2 hybG_VERIFIED scorer (exact-file Qwen loader w/ FP32 RoPE parity, max_deg=613, measured per-arm wall_s, strict arm/seed rejection; G2-08, G2-09 PASS; unchanged from v11) | `664be1ead15efe640244ab463dbd5794a69b934087474118f82a320739cca904` |
| `state/g1_v952/g2_dm_evaluator_selftest_certificate.json` | Live 613-deg graph + strict surplus/ambiguous arm/seed rejection + MECE + joint IUT selftest cert (G2-08, G2-09 PASS; unchanged from v11) | `151a190047a4595fc1902841eda0057b647f1d7ee98af3b5078ef48069e0079c` |
| `research_v952/g2_role1_harvester.py` | Production Role 1 harvester (exact-file Qwen loader + explicit arm/seed + shared_g1_rank_reused_by_unver_wall_s; locked; unchanged from v11) | `817028176970db54e41edfe961bc2ea783fe154843bea858f3c58fdff119d993` |
| `state/g1_v952/g2_role1_harvester_e2e_synthetic_certificate.json` | Live Lean 4.34.1 Role 1 v11 E2E synthetic harvest & 4-teacher auth cert (G2-01..G2-06; unchanged from v11) | `c5cd8898e3cbbc50754ca3580997927026ad3c514e49b790c18d69e3da52758a` |
| `research_v952/g2_role2_trainer.py` | Production Role 2 5-arm FP8 trainer (manifest_sha256 + parse_exact_seed + source-stream arm + 1-to-1 blind join + HEX64; locked; G2-03, G2-05, G2-06; unchanged from v11) | `a7fbbc9c4f02e22d954e1397570f0b6b7803e519fbf8cbde6036b125c7e00ab1` |
| `state/g1_v952/g2_role2_trainer_e2e_synthetic_certificate.json` | Live Role 2 v11 E2E cert (28,212 Train-A + 8 negative controls + manifest_sha256 + 18 ckpts; G2-03, G2-05, G2-06; unchanged from v11) | `6b1728188092c77ed20edae03c9fec43b00cf8ba2bc6b66fd673969b14dc4831` |
| `state/g1_v952/g2_role3_evaluator_e2e_synthetic_certificate.json` | Prior Role 3 v11 live Lean 4.34.1 theorem-bound admit->replay & ParityLifts replay cert (unchanged from v11) | `f35335bea262f665f25ec35667c4d9bb9e1b8df82d4251a7f5927727c1f219a7` |
| `research_v952/run_v3_batch10_public_unseen.sh` | **UPDATED (v13):** Hardened Batch 10 comparator runner with explicit `export_ok`, `pinned_comparator_timed_out`, `direct_nanoda_timed_out` (sentinel `-124` iff timed out; child self-exit `124` -> `FAILED`), full terminal & planned-challenge validation inside `load_verified_resume_runs`, and `--self-test-resume` (`10/10` negative cases rejected; NOT EXECUTED ON REAL BATCH 10; **G2-07**) | `37e9eead0e24822d55c7fe2c6221b138998ac73d74fed6f251fc8a6b503cc205` |
| `research_v952/g2_role3_evaluator.py` | **UPDATED (v13):** Hardened Role 3 EV3 runner + dual evaluator closing all Audit 19 findings across **G2-03** (guarded `--synthetic-run-panel` with fixture-root containment, forbidden-token check before open, `guard != None`, production root exclusion), **G2-07** (a/b/c: two-phase staging with zero artifacts on mid-panel outage, unproducible `PROOF_TIMEOUT` removed, per-attempt immutable admit spec verification on pass AND fail, 1-to-1 `compute_batch10_terminal_flags` with child-124 agreement and mandatory per-row provenance & `nonpass_reasons`), **G2-11** (single-read TOCTOU-free `_load_verified_checkpoint_state_dict` rejecting missing trainable tensors, looping/fail-closed `_write_once_readonly` with cleanup on partial write/chmod/fsync error, and production handoff path consistency inside `EVAL_PANELS_ROOT`), and runtime `EXPECTED_VERIFIER_V3_SHA256` pinning before import/AST load | `205831431a82860349888667567b0996eeed62af4850e8ee441aed138d30312c` |
| `research_v952/verify_g2_v13_closure.py` | **NEW (v13):** End-to-end verification & fault-injection suite exercising every Audit 19 finding (`G2-03`, `G2-07` a/b/c, `G2-11`, runtime verifier SHA pin) | `196ed5348cb58fb057e9eff7cb9e3462da50bb36b96cde6217d6f56cffb272da` |
| `state/g1_v952/g2_v13_closure_verification_certificate.json` | **NEW (v13):** Live execution certificate from `verify_g2_v13_closure.py` (`all_v13_closure_checks_pass: true`, 90 attempts + 90 immutable specs authenticated, zero real G2 execution) | `ceda0a8e9fc8d633a89fdb1fa271bdf96e80f560ca726b74ce8d41d2b43f8695` |

---

## 1. Closure of `G2-03` (Post-Freeze Isolation of Synthetic CLI Entry Point)

- `_assert_safe_synthetic_fixture_path` resolves realpaths (preventing symlink escapes) and **forbids** all production roots (`EVAL_PANELS_ROOT`, `G2_CKPT_ROOT`, `HARVEST_OUT_ROOT`, `G1_CKPT_ROOT`, `MODEL_DIR`) and protected benchmark tokens (`b01_deepmind`, `dm_c04`, `frozen-eval`, `sealed_test`, `formal-papers`, `paperlib`, `openai-math`, `v952_wave22_b01`, `v952_wave24_g2_eval_panels`) **before opening or hashing any file**, requiring paths to live strictly inside isolated synthetic temp roots.
- `_build_synthetic_panel_guard` verifies `dm_c04_protected_family_exclusion_manifest.v3.json` against its pinned SHA-256 (`89d3f3a8...`) and constructs a real pre-freeze `RoleFileGuard(role="evaluator", evaluator_released=False)` blocking all 192 DeepMind paper IDs.
- `build_checkpoint_backed_ev3_proposer` **forbids `guard=None`** (`PermissionError`), calls `guard.authorize_read(w_file)` before `is_file()`, routes every read/hash through `guard`, and requires `reg["is_synthetic_fixture"] is True` in synthetic mode.
- Omitting `--out-panel-dir` under `--synthetic-run-panel` defaults to `EVAL_PANELS_ROOT` and is immediately blocked (`SYNTHETIC_FIXTURE_PRODUCTION_PATH_FORBIDDEN`).

---

## 2. Closure of `G2-07` (All Three Audit 19 Sub-Items)

1. **(a) Verifier Outage, Two-Phase Staging & Failed-Attempt Spec Integrity:**
   - `ADMIT_VALID_UNSOLVED_STATUSES` is narrowed strictly to `frozenset({"PROOF_SEARCH_FAILED"})` matching what untouched `g2_stripped_lean_verifier_v3.py:cmd_admit` actually emits; any inner 60s Lean `TimeoutExpired` crash (`rc=1`) or `PROOF_TIMEOUT` status aborts fail-closed.
   - `run_production_ev3_panel_and_write_receipt` executes all attempts in a private `.ev3_staging_*` directory and cleans it up on any outage, leaving **zero** published bundles, specs, ledger, manifest, results, or handoff on mid-panel failure so a clean retry succeeds.
   - On zero-outage completion, every attempt's admit spec (`_admit_specs/spec_*.json`) is published via `_write_once_readonly` and bound into the ledger (`admit_spec_path`, `admit_spec_sha256`). `load_authenticated_ev3_attempt_ledger` loads and verifies EVERY attempt's on-disk spec (both `solved == 0` and `solved == 1`) against `admit_spec_sha256`, `target_id`, `theorem_name`, and `proposed_premises_sha256`.

2. **(b) 1-to-1 Batch 10 Terminal Row Contract (Including Child Self-Exit `124` & Mandatory `nonpass_reasons`):**
   - `run_v3_batch10_public_unseen.sh` records explicit `export_ok`, `pinned_comparator_timed_out`, and `direct_nanoda_timed_out` flags on every row, where timeout is strictly defined by wrapper timeout sentinel `-124` (`pc_to == (pc_rc == -124)`, `pn_to == (direct_nanoda_rc == -124)`). A child self-exiting with positive `124` (`timed_out=False`) emits `FAILED` (`["pinned_comparator_failed"]`) and is accepted identically by both producer and Role 3.
   - `derive_panel_from_terminal_summaries` runs the exact mirror `compute_batch10_terminal_flags(...)` on every Batch 10 row and requires exact equality on `pinned_comparator_ok`, `certified_pass`, `terminal_outcome`, and `nonpass_reasons` (rejecting omitted or factually wrong `nonpass_reasons`).

3. **(c) Fail-Closed Batch 10 Resume & Final Reader Per-Row Provenance:**
   - `load_verified_resume_runs` invokes `validate_batch10_run_row(...)` checking top-level AND per-row provenance, planned-challenge membership, all terminal fields, downstream consistency, and exact `compute_terminal_flags` agreement (`10/10` negative cases rejected in `--self-test-resume`).
   - `derive_panel_from_terminal_summaries` rejects unplanned challenges (`seen_ch != BATCH10_EXPECTED_CANDIDATE_CHALLENGES`) and requires every row to carry matching `producer_script_sha256`, `git_commit`, `raw_manifest_sha256`, `env_pins`, and `tool_sha256s`.

---

## 3. Closure of `G2-11` & Runtime Verifier Pinning

- **TOCTOU-Free Checkpoint Loader (`_load_verified_checkpoint_state_dict`):** Reads raw `.safetensors` bytes **once** via `guard.open_read(..., mode="rb")`, verifies SHA-256 on those exact in-memory bytes, deserializes with `safetensors.torch.load(raw_bytes)`, and rejects both unexpected keys (`EV3_PROPOSER_UNEXPECTED_STATE_KEYS`) and missing trainable (`requires_grad=True`) tensors (`EV3_PROPOSER_MISSING_TRAINABLE_KEYS`).
- **Fail-Closed Write-Once Helper (`_write_once_readonly`):** Loops `os.write` until all bytes are written (failing on zero/short write), calls `os.fsync` on file and parent directory (never swallowing POSIX errors), enforces `chmod 0444` and verifies zero write bits on POSIX, and unlinks any partial file on error.
- **Consistent Production Handoff:** Production `--run-ev3-panel` enforces `--handoff-out` (if given) inside `EVAL_PANELS_ROOT`, matching `load_authenticated_ev3_attempt_ledger`'s `assert_within_dir(EVAL_PANELS_ROOT)` and Role 3's untouched `g2_worker_isolation_guard_v2.py`. Independent non-repudiation remains anchored by passing the out-of-band `--ev3-runner-manifest-sha256` recorded from `--run-ev3-panel` stdout.
- **Runtime Verifier Pinning:** `_load_verifier_proof_tactic()`, `run_production_ev3_panel_and_write_receipt`, and `load_authenticated_ev3_attempt_ledger` all verify `g2_stripped_lean_verifier_v3.py` against frozen `EXPECTED_VERIFIER_V3_SHA256 = "21d0cb7b696f13da7b792b3386c9095adbc640ca2d5b62b7094b6b9df24e1f05"` before import, AST extraction, or receipt validation.

---

## 4. Zero-Execution Declaration & B200 Linux Host Deployment Boundary

- **Zero Real G2 Execution Confirmed:** No real G2 harvest, no real G2 training, no real Batch 10 execution, and no protected `DM-C04 v2` evaluation were performed during v13 hardening or verification.
- **Host Deployment Boundary (Separate from Protocol v13 Logic Clearance):** All 4 MCP bundles, `Qwen/Qwen2.5-1.5B`, and the pinned Lean `4.34.1` + Mathlib cache (`/mnt/rsi-lab/cache/oai_kernel_v4341`, `Mathlib/Data/Fin/Tuple/Basic.olean` SHA-256 `3401cd026447514de8b674e9fde2d1f5d88e50a78ea7a763f398ad923f4bfbb2` verified) are staged on `loud-tree-closes-fin-03`; mapping legacy `/mnt/e`, `/mnt/f`, `/home/researcher`, `/opt/research_cache/oai_kernel_v4341` paths for authorized live execution remains a separate post-Audit-20 host deployment step.
