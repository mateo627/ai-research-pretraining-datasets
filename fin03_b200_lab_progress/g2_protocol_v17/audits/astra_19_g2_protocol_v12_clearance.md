# Audit 19 — G2 Controlled Experiment Protocol v12 (Codex `gpt-6.2-astra xhigh`)

- **Date (UTC):** `2026-12-08T23:12:01Z`
- **Auditor:** Codex `gpt-6.2-astra` (`reasoningEffort=xhigh`, `serviceTier=default`)
- **Delegated Thread:** `thread:delegated-task:command%3Amcp%3A5d9216ae-8ca0-471f-9126-a15dcd0df53c%3Adelegate-task%3Arsi-audit19-g2-protocol-v12-clearance-codex-astra-1`
- **Audited Protocol:** `reports/G2_CONTROLLED_EXPERIMENT_PROTOCOL.v12.md` (`5e1fc4e6020f4959a45362569b2135668761cae3ce6294bf43c06af4f324781b`)
- **Executive Verdict:** **`FAIL`** (`9 PASS · 3 FAIL [G2-03, G2-07, G2-11]`) — Both Mode A and Mode B remain blocked.
- **Artifact Pinning:** `23/23` matched (including `19/19` untouched v11 carry-forward artifacts). Zero real G2 execution confirmed.

## Gate Scoreboard
- `G2-01` PASS | `G2-02` PASS | `G2-03` **FAIL** | `G2-04` PASS
- `G2-05` PASS | `G2-06` PASS | `G2-07` **FAIL** | `G2-08` PASS
- `G2-09` PASS | `G2-10` PASS | `G2-11` **FAIL** | `G2-12` PASS

## Blocking Defects Identified for Protocol v13 Closure
1. **`G2-03` (Regression):** `--synthetic-run-panel` CLI branch ran before guard release with `guard=None`, opening/hashing caller-selected `--synthetic-pool` without fixture-root containment or forbidden-path checks, and could occupy default `EVAL_PANELS_ROOT`.
2. **`G2-07` (a):** Failed-attempt `proposed_premises_sha256` was not cross-checked against the saved admit spec on disk; `PROOF_TIMEOUT` was advertised in `ADMIT_VALID_UNSOLVED_STATUSES` even though untouched `g2_stripped_lean_verifier_v3.py`'s inner 60s `TimeoutExpired` propagates as a process failure (`rc=1`).
3. **`G2-07` (b):** Child exit code `124` (`timed_out=False`) produced `FAILED` in producer but was rejected by Role 3 as `BATCH10_FAILED_ROW_HAS_TIMEOUT_RC`; Role 3 accepted omitted or factually wrong `nonpass_reasons`.
4. **`G2-07` (c):** Batch 10 resume validation accepted matching-stamp rows with missing terminal evidence, contradictory flags, or an unplanned challenge; Role 3's final Batch 10 reader accepted summaries with per-row provenance stamps removed.
5. **`G2-11`:** Checkpoint proposer hashed weights then reopened path lazily (TOCTOU) and used `strict=False` without checking missing trainable tensors; `_write_once_readonly` did not loop on short `os.write`, swallowed `chmod`/`fsync` errors, and partial bundles could remain on later outage; external `--handoff-out` contradicted production reader's `assert_within_dir(EVAL_PANELS_ROOT)`.
6. **Non-blocking hardening:** `_load_verifier_proof_tactic()` did not verify pinned `EXPECTED_VERIFIER_V3_SHA256` before import/AST compilation.
