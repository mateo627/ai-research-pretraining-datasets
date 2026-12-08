# Pre-Registered Controlled Generational Learning Protocol: `G1 -> G2` (v15 — Post-Astra-21 Complete 12/12 Closure)

> **Status:** `PRE-REGISTERED v15 — ZERO REAL G2 EXECUTION PERFORMED` (supersedes v1–v14; preserves ALL 19 untouched v11 carry-forward artifacts AND Audit-21-verified `run_v3_batch10_public_unseen.sh` byte-identically, closing ALL 4 remaining Audit 21 micro-defects in `g2_role3_evaluator.py`!).
> **Execution Gate:** Requires (1) GPT-6.2 Astra Extra High (`codex / gpt-6.2-astra`, `reasoningEffort=xhigh`, `serviceTier=default`) clearance of v15 (Audit 22), and (2) explicit Director written execution sign-off passing `--director-authorized`. Mode B (`DM-C04 v2` confirmatory `EV2` + parsed Batch 8 5-component exploratory `EV3`) is eligible upon Audit 22 clearance + Director sign-off; Mode A remains explicitly gated on an independently executed real terminal Batch 10 summary JSON produced by `run_v3_batch10_public_unseen.sh` at `E:/AI_RESEARCH_DATA/runs/v952_comparator_v3_batch10/v3_batch10_summary.json`.
> **Strict Claim Scope (`G2-12` PASS):** Supports **only one controlled `G1 -> G2` generational transition**, reporting **DeepMind `DM-C04 v2` `EV2` zero-shot premise retrieval** and **OpenAI Math `EV3` live proof reconstruction** strictly separately. Does **not** claim RSI, DeepMind proof verification, or Lean `4.36.0` V3 certification.

---

## 0. Complete Cryptographic Artifact & Live Verification Registry (`23/23` Artifacts Pinned)

All 19 carry-forward artifacts from v11 AND `run_v3_batch10_public_unseen.sh` (passed in Audit 21) are **byte-for-byte unchanged**. Only `g2_role3_evaluator.py` was updated for v15, accompanied by the v15 verification & fault-injection script and live certificate.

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
| `research_v952/run_v3_batch10_public_unseen.sh` | **Audit-21-verified (unchanged from v14):** Batch 10 comparator runner (`12/12` negative resume cases rejected; NOT EXECUTED ON REAL BATCH 10; **G2-07**) | `e8e05d002e09a88068fec79b8ae0e4fb726b210241892d09494459729bb7a69f` |
| `research_v952/g2_role3_evaluator.py` | **UPDATED (v15):** Closes all 4 Audit 21 micro-defects: **G2-03** (rejects direct & intermediate symlinks inside synthetic roots BEFORE `realpath` resolution), **G2-07** (replays private `0400` snapshot of the single-read authenticated bundle bytes AND enforces `rep["bundle_sha256"] == bundle["bundle_sha256"]`), **Runtime verifier subprocess adapters** (strictly hash & execute the exact same `VERIFIER_V3_SCRIPT_P` path with zero fallback mismatch), and **G2-11** (`_mkdir_tracking` cleans up newly created nested handoff parent dirs on rollback + single-read registry in writer + single-read EV3 results in `run_post_freeze_dual_evaluation`) | `e4a654b7241f0605bc343c0f622b5fd9363a03a3b163dcb5f59814825320ec24` |
| `research_v952/verify_g2_v15_closure.py` | **NEW (v15):** End-to-end verification & fault-injection suite exercising all 4 Audit 21 micro-defects (CLI output-dir symlink & intermediate symlink rejection, nested `receipts/sub` handoff `fsync` rollback + retry with 1 positive + 89 failures, single-open writer registry + evaluator EV3 results + positive bundle, `0400` private snapshot replay & wrong `bundle_sha256` rejection, exact-path subprocess adapter pin) | `375cdb1dce9510354da004a64b9cb3e438e7f328f576e18b1a618d592f76ce3a` |
| `state/g1_v952/g2_v15_closure_verification_certificate.json` | **NEW (v15):** Live execution certificate from `verify_g2_v15_closure.py` (`all_v15_closure_checks_pass: true`, zero real G2 execution) | `b6fe3168ff285071ebf3f67de3b885e0e09aad3aa594cba3ab69a2e65570db01` |

---

## 1. Exact Closure of All Four Audit 21 Micro-Defects

1. **`G2-03` CLI Output-Directory Symlink Rejection Before Resolution:**
   - `_assert_safe_synthetic_fixture_path` rejects `raw_p.is_symlink()` BEFORE `os.path.realpath()` AND walks every ancestor beneath the matched synthetic root rejecting any intermediate directory symlink (`SYNTHETIC_FIXTURE_SYMLINK_FORBIDDEN`). Verified via CLI subprocess with a symlink pointing inside an allowed fixture root.

2. **`G2-07` Single-Read Authenticated Bundle Snapshot Replay & Digest Check:**
   - `verify_ev3_solve_replay_evidence` reads each positive bundle ONCE (`_read_verified_bytes_single_read`), writes those exact authenticated bytes to a private `0400` temporary snapshot (`ev3_replay_snap_*/verified_bundle.json`), passes ONLY the immutable snapshot to `replay_verifier_fn` (so the verifier never reopens the original pathname), and enforces `rep.get("bundle_sha256") == bundle["bundle_sha256"]` alongside `ok`, `status == "REPLAY_EXACT_MATCH"`, `axioms`, and `retrieved_premises_used_in_proof`.

3. **Runtime Verifier Subprocess Adapter Exact-Path Identity:**
   - `admit_proof_bundle_in_lean4341` and `replay_proof_bundle_in_lean4341` hash `VERIFIER_V3_SCRIPT_P` directly (no fallback to a different file) and pass `_to_linux_path(VERIFIER_V3_SCRIPT_P)` to the launched command so the hashed path and executed path are strictly identical.

4. **`G2-11` Nested Handoff Directory Rollback & Single-Read Registry / EV3 Results:**
   - Added `_mkdir_tracking(dir_path)` in both `_write_once_readonly` and `run_production_ev3_panel_and_write_receipt` Phase 2 so any failure (verified via injected `fsync` error on `receipts/sub/ev3_receipt_handoff.json`) unlinks every published file AND removes every newly created directory (`receipts/sub`, `receipts`, `bundles`, `_admit_specs`) in reverse order, leaving `out_panel_dir` completely empty for clean retry.
   - `run_production_ev3_panel_and_write_receipt` reads `g2_registry_path` ONCE into `reg_bytes` and computes both `reg_sha` and `reg` from that exact buffer (`open_count == 1`).
   - `run_post_freeze_dual_evaluation` reads `ev3_results_json_path` ONCE into `ev3_res_bytes` and computes both `ev3_results_file_sha` and `ev3_data` from that exact buffer (`open_count == 1`).

---

## 2. Zero-Execution Declaration & Host Deployment Boundary

- **Zero Real G2 Execution Confirmed:** Zero real G2 harvests, training runs, Batch 10 comparator runs, or protected `DM-C04 v2` evaluations were performed.
- **Host Deployment Boundary:** All 4 MCP bundles, `Qwen/Qwen2.5-1.5B`, `mateo627/ai-research-pretraining-datasets` (private), and the pinned Lean `4.34.1` + Mathlib cache (`/mnt/rsi-lab/cache/oai_kernel_v4341`, `Basic.olean` SHA-256 `3401cd026447514de8b674e9fde2d1f5d88e50a78ea7a763f398ad923f4bfbb2`) are staged on `loud-tree-closes-fin-03`; mapping legacy `/mnt/e`, `/mnt/f`, `/home/researcher`, `/opt/research_cache/oai_kernel_v4341` paths for authorized live execution remains a separate post-Audit-22 host deployment step.
