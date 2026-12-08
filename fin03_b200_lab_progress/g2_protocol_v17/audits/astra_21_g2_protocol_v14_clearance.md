# Audit 21 — G2 Controlled Experiment Protocol v14 (Codex `gpt-6.2-astra xhigh`)

- **Date (UTC):** `2026-12-08T23:34:56Z`
- **Auditor:** Codex `gpt-6.2-astra` (`reasoningEffort=xhigh`, `serviceTier=default`)
- **Delegated Thread:** `thread:delegated-task:command%3Amcp%3A5d9216ae-8ca0-471f-9126-a15dcd0df53c%3Adelegate-task%3Arsi-audit21-g2-protocol-v14-clearance-codex-astra-1`
- **Audited Protocol:** `reports/G2_CONTROLLED_EXPERIMENT_PROTOCOL.v14.md` (`661f9159f3d5657e58be147ae243ee8916ded492e39c411fd28b7d66d36e30af`)
- **Executive Verdict:** **`FAIL`** (`9 PASS · 3 FAIL [G2-03, G2-07, G2-11]`) — `23/23` artifact pins matched; Batch 10 producer/resume/Mode-A fixture passed 100% (`12/12` negative cases, 9 terminal rows / 10 comps / 15 targets); 90-spec ledger rollback passed; 90× single-read spec/manifest/ledger reads passed; zero real G2 execution confirmed.

## Remaining 4 Micro-Defects Closed in Protocol v15 (`g2_role3_evaluator.py` only; `run_v3_batch10_public_unseen.sh` untouched!)
1. **`G2-03`:** Synthetic CLI passed resolved `safe_out_dir` to writer, masking a symlinked output directory pointing inside an allowed fixture root.
2. **`G2-07`:** Positive replay reopened original bundle pathname instead of replaying an immutable snapshot of the single-read authenticated bytes, and did not check `rep.get("bundle_sha256") == bundle["bundle_sha256"]`.
3. **Runtime verifier subprocess adapter:** `admit_proof_bundle_in_lean4341` / `replay_proof_bundle_in_lean4341` could hash a local fallback and launch fixed `VERIFIER_V3_LINUX`.
4. **`G2-11`:** Nested handoff `fsync` failure left newly created parent dir (`receipts/`); writer opened registry twice (parse + hash) and `run_post_freeze_dual_evaluation` opened EV3 results JSON twice (parse + hash).
