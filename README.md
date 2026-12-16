# RECUR — Formal Verification & Multidisciplinary AI Research Lab

Source registry, reproducible corpus acquisition tooling, and full experimental record for mathematical pretraining, Lean 4 formal theorem proving (`F01`, `F02-REC`), Blackwell B200 kernel verification (`FSV-LKV-01`, `Nanoda`), and 47-track evaluation forensics.

> **Start with the consolidated technical report:** **[`EXPERIMENTS_REPORT.md`](EXPERIMENTS_REPORT.md)**
> - **F01 (`Qwen2.5-1.5B`, `13.26 h` B200):** `2 → 45/244 (18.44%, 22.5×)` on `miniF2F-v2s` (`SFT→EI1 p = 0.000066`), `0 → 11/327 (3.36%)` OOD multi-step `all327`, `1,780` verified harvested proofs, `59/59` final solutions independently replayed (`118/118`, `0` forbidden axioms).
> - **F02-REC (`InfiLoop + STARS + LoRA`, `+0.051%` params):** `51/244` peak (`55/244` 3-depth union), documented honestly alongside audited confounders (`top_k=0/50`, `grad_norm` collapse, `convex_norm_bound` counterexample in $\mathbb{R}$) and exact repair plan.
> - **Verification & Forensics:** `FSV-LKV-01` V1 PASS on B200 (`121/121` KIR negatives, `496/496` PTX, `4,800` live TMA descriptors), `Nanoda 0.4.17` (`8/8` controls, `884 checks/s`), `99.88%` Mathlib `.olean` extraction, 6 procedural depth families (`0/288` trivial closures), and 47-track evaluation + scorer forensics (`BigO +9.07 pp` vs `GSM8K -10.20 pp`; `-0.22 pp` clean balance).

**This repository is a catalogue, experimental record, and acquisition pipeline—not a mirror of raw third-party corpora.** Third-party data may be acquired into private quarantine after review; the public repository does not mirror the multidisciplinary archive. No third-party license or access terms are waived by inclusion.

## December 11, 2026 — Multidisciplinary research library

RECUR is expanding its research infrastructure beyond formal mathematics into computer science, machine learning, physics, chemistry, biology, engineering and other scientific domains. A sequential metadata observation recorded **476 file entries across 20 categories (approximately 9.6 GB stored)**. Multipart files count separately; this is not a count of unique repositories or usable training examples. The archive remains acquisition-stage, not a certified corpus.

- [Library manifest](RECUR_LIBRARY_MANIFEST.json): public aggregate metadata; raw archives and private storage locations are not published.
- [Research claims](RESEARCH_CLAIMS.json): historical results, evidence links and limitations, not new replications.
- [Acceptance policy](ACCEPTANCE_POLICY.json) and [research integrity](docs/RECUR_RESEARCH_INTEGRITY.md): quarantine, reserved datasets, evidence binding, local checks.
- [Research roadmap and protocols](docs/RECUR_RESEARCH_ROADMAP.md): planned work, with controls and explicit acceptance gates.

No external application, hosted dashboard, new dependency or third-party integration is required by this update.

## Start here

- `DATASET_REGISTRY.json`: dataset sources, subsets, provenance, overlaps and acquisition status.
- `UPSTREAM_REPOSITORIES.json`: GitHub projects for source acquisition and optional forks.
- `scripts/acquire.py`: inspect remote metadata, plan bounded downloads, and acquire explicitly approved files at pinned revisions.
- `scripts/fork_upstreams.py`: optional GitHub CLI fork workflow (public upstreams may produce public forks; dry run by default).
- [AutoRLBench](docs/AUTORLBENCH.md) evaluates agents on diagnosis and repair of recorded RL runs. Start with the [contribution guide](https://thinking-space.ai/AutoRLBench/contribute.html) or validate the pinned public tasks locally without an accelerator.
- [F02-MC-01 matched-compute evaluation](scripts/f02_mc01/README.md) compares R=2, R=4 and adaptive proof search under common GPU time, wall time and estimated FLOP budgets. It includes offline checks and a local Lean runner.
- [RECUR-JEPA · RJ-02B](recur_jepa/README.md) compares raw statements, proof-state tokens, Lean expression trees and dependency graphs in a local CPU experiment. It includes a fixture check and a separate Lean 4.34.1 replay.
- [RECUR-JEPA · RJ-03](recur_jepa/rj03/README.md) tests whether recurrent prediction helps choose a short proof across one or two decisions. It includes matched training controls and a separate Lean replay.
- [RJ-03B Adaptive Halting and RJ-03C Recurrent Stability](recur_jepa/rj03bc/README.md) test when to stop and why proof choices can reverse. See the [session archive](research/recur-jepa/2026-12-14/README.md) for the source posts, experiments and replay files.
- [Recursive self-improvement and the two F01 updates](docs/RECUR_RSI_FEEDBACK.md) connects the Anthropic Institute feedback model to EI1–EI3 and proposes a frozen-teacher comparison.
- `docs/QUALITY_PROTOCOL.md`: verification, license review, decontamination and split freezing.
- `TRAINING_MIXTURES.json`: proposed experimental mixtures, not validated optima.

## Matched F01 and F02 Lean evaluation

The panel and miniF2F drivers use [one sampler](f01_heavy_train_scripts/lean_sampling.py) for F01 and every F02 depth. Slot 1 is greedy. Later slots use temperature 0.7, top-p 0.95 and no top-k cutoff. Each target ID and slot has its own random stream, shared across models. The defaults are seed 2026 and batch size 64.

For a paired run, use the same parent, tokenizer, target order and hardware. Match `--seed`, `--batch-size`, `--max-new-tokens` and the candidate count on both arms. The panels default to 16 attempts and 256 new tokens. miniF2F defaults to four attempts and 224 new tokens (`--lean-k` on Wave 1.5, `--k-samples` on F02). Compare the recorded `sampling_policy` fields and check that the unmodified R=1 bypass reproduces the parent before interpreting deeper runs.

Use fresh output labels for both arms. Historical scores used different sampling settings and need a paired rerun. Run `python -m unittest discover -s tests` for offline checks. With PyTorch and Transformers installed, `python -m unittest discover -s f02_recurrent/tests -p test_sampling_parity.py` also checks token IDs on a small CPU model without downloading weights.

## Suggested first acquisitions

FineMath-4+, Mathlib4, UltraData-Math L2/L3 and AlgebraicStack, subject to approval. DeepMind Formal Papers and the reserved benchmark sources are NO_TRAIN; use only as isolated reference or evaluation material under the applicable protocol and license. Use small, independently sampled and checked shards first. Do not count nested subsets twice; hold out evaluations before any training. Never run downloaded upstream code without reviewing it.

Keep large files and local manifests under ignored `data/` and `runs/` directories, or on dedicated storage. Review dataset-specific license and redistribution terms before downloading or sharing any content. See individual dataset cards for attribution.

## Workstation pipeline v1

See [`docs/PIPELINE.md`](docs/PIPELINE.md) for the batch acquisition, corpus curation, held-out screening, token-budget mixing, and Lean audit workflows. Run `python -m unittest discover -s tests -v` for the local regression suite. Example configuration files are in `configs/`. The `corpora/quarantine/` directory contains selected original source files with pinned upstream hashes, not training-approved data.

## V3 advanced corpus refinement

See [docs/QUALITY_V3.md](docs/QUALITY_V3.md) for validation-preserving MinHash, quality features, corpus analytics and Parquet export. Scores do not certify mathematical correctness.
