# FIN-03 NVIDIA B200 Lab Qualification & G2 Protocol v17 Clearance (`12/12 PASS`)

Recorded on `loud-tree-closes-fin-03` (1× NVIDIA B200 SXM6 183 GiB, 30 vCPUs Xeon 6960P, 167 GiB RAM, 500 GiB `/mnt/rsi-lab` ext4 volume) under `MASTER_RESEARCH_ORCHESTRATOR_V10_0.md` (`fd31faaf...`).

## Highlights
- **G2 Controlled Experiment Protocol v17 (`CLEARANCE — 12/12 PASS`):** Independently audited and cleared by Codex `gpt-6.2-astra` (`reasoningEffort=xhigh`, Audit 24) with **23 / 23** SHA-256 artifacts verified and **zero real G2 execution performed**.
  - Protocol: `g2_protocol_v17/reports/G2_CONTROLLED_EXPERIMENT_PROTOCOL.v17.md` (`3797ca91...`)
  - Audit 24 Clearance Report: `g2_protocol_v17/audits/astra_24_g2_protocol_v17_clearance.md`
  - Hardened Role 3 & Batch 10 Scripts: `g2_protocol_v17/scripts/g2_role3_evaluator.py` (`ee79896d...`), `g2_protocol_v17/scripts/run_v3_batch10_public_unseen.sh` (`e8e05d00...`)
- **B200 Scientific Stack Qualification (`PASS`, zero root-disk growth):**
  - Venv-isolated `torch==2.14.1+cu130`, `nvidia-cudnn-cu13==9.24.0.43`, `triton==3.8.0` (`ptxas-blackwell V13.3.33`), FP32/BF16/FP16-AMP parity, and measured FP8 negative result at Qwen2.5-1.5B MLP shape recorded in `state/NEGATIVE_RESULTS.jsonl`.
  - Lean `4.36.0` + Nanoda `0.4.17` structural NDJSON 3.1.0 alpha-invariant type-AST soundness (`8/8` controls), Lean `4.34.1` + Mathlib cache (`Mathlib/Data/Fin/Tuple/Basic.olean` SHA-256 `3401cd02...` exact match), and CPU scaling benchmarks (`state/HARDWARE_BENCHMARKS.json`).
  - Public upstream repo inventory & C01/C02 provenance manifests (`state/C01_UPSTREAM_REPO_INVENTORY.json`, `state/C02_CANDIDATE_MANIFEST.json`).
- **Explicit Exclusions:** Zero protected evaluation holdouts (`DM-C04 v2` stays isolated `0750 root:rsi-eval` on `/mnt/rsi-lab/frozen-eval`), zero credentials/tokens, and zero model weights/checkpoints are committed here.
