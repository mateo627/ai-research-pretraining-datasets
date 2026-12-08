# Audit 22 — G2 Controlled Experiment Protocol v15 (Codex `gpt-6.2-astra xhigh`)

- **Date (UTC):** `2026-12-08T23:41:54Z`
- **Auditor:** Codex `gpt-6.2-astra` (`reasoningEffort=xhigh`, `serviceTier=default`)
- **Delegated Thread:** `thread:delegated-task:command%3Amcp%3A5d9216ae-8ca0-471f-9126-a15dcd0df53c%3Adelegate-task%3Arsi-audit22-g2-protocol-v15-clearance-codex-astra-1`
- **Audited Protocol:** `reports/G2_CONTROLLED_EXPERIMENT_PROTOCOL.v15.md` (`606203259e7956a9f2d5ca51316e2e531d18fa694732b8ddaed3f47d097c439e`)
- **Executive Verdict:** **`FAIL`** (`9 PASS · 3 FAIL [G2-03, G2-07, G2-11]`) — `23/23` artifact pins matched; runtime verifier subprocess adapters PASSED; both `fsync` rollback cases and both single-read checks PASSED; zero real G2 execution confirmed.

## Final 3 Micro-Defects Closed in Protocol v16 (`g2_role3_evaluator.py` only; `run_v3_batch10_public_unseen.sh` untouched!)
1. **`G2-03`:** Intermediate ancestor symlink check occurred after `os.path.realpath(leaf)` instead of before `os.path.realpath()`.
2. **`G2-07`:** Replay cache key omitted `bundle["bundle_sha256"]`, causing two distinct positive bundles for the same theorem (e.g., seeds 42 and 43) to reuse seed 42's digest-bearing replay response and reject seed 43.
3. **`G2-11`:** `_mkdir_tracking` did not roll back already-created parent directories (e.g., `receipts/`) when a subsequent nested `mkdir` (e.g., `receipts/sub`) failed with `ENOSPC`.
