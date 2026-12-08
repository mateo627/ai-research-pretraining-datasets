# Audit 20 — G2 Controlled Experiment Protocol v13 (Codex `gpt-6.2-astra xhigh`)

- **Date (UTC):** `2026-12-08T23:24:37Z`
- **Auditor:** Codex `gpt-6.2-astra` (`reasoningEffort=xhigh`, `serviceTier=default`)
- **Delegated Thread:** `thread:delegated-task:command%3Amcp%3A5d9216ae-8ca0-471f-9126-a15dcd0df53c%3Adelegate-task%3Arsi-audit20-g2-protocol-v13-clearance-codex-astra-1`
- **Audited Protocol:** `reports/G2_CONTROLLED_EXPERIMENT_PROTOCOL.v13.md` (`569134f181792399ec0a83668a8051c4790cdae7a7fd3a70023b1c50cc4b3729`)
- **Executive Verdict:** **`FAIL`** (`9 PASS · 3 FAIL [G2-03, G2-07, G2-11]`) — Artifact pinning `23/23` matched; Batch 10 terminal flag agreement `1,152/1,152` passed; checkpoint single-read loader & `_write_once_readonly` fault tests passed; zero real G2 execution confirmed.

## Exact Remaining Micro-Defects Closed in Protocol v14
1. **`G2-03`:** `/mnt/rsi-lab/cache` was too broad as a synthetic root (included Lean cache); raw path forbidden-token check should precede `os.path.realpath()`; empty `bundles`/`_admit_specs` symlinks in `out_panel_dir` were not rejected.
2. **`G2-07` (a):** `guard.read_json(admit_sp, expected_sha256=...)` hashed then reopened the file (read-twice TOCTOU).
3. **`G2-07` (c):** Batch 10 resume accepted `inf` `elapsed_s` and mismatched `theorem_names`; Role 3 did not compare `git_commit` to frozen `231fff3d84657fd4e36282e32c099d048bbe6b68`.
4. **`G2-11`:** Phase 2 ledger-write failure left 90 published specs without rollback, blocking clean retry.
5. **Runtime verifier pinning:** `_load_verifier_proof_tactic()` reopened/imported after hashing; production replay could run before frozen verifier digest check.
6. **Non-blocking:** Built-in Mode A fixture in `run_e2e_synthetic_fixture` lacked new mandatory v13 Batch 10 fields.
