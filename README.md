# AI Research Pretraining Datasets & B200 Lean 4 Formal-Proving Lab

Source registry, reproducible corpus acquisition tooling, and full experimental record for mathematical pretraining, Lean 4 formal theorem proving (`F01`, `F02-REC`), Blackwell B200 kernel verification (`FSV-LKV-01`, `Nanoda`), and 47-track evaluation forensics.

> **Start with the consolidated technical report:** **[`EXPERIMENTS_REPORT.md`](EXPERIMENTS_REPORT.md)**
> - **F01 (`Qwen2.5-1.5B`, `13.26 h` B200):** `2 → 45/244 (18.44%, 22.5×)` on `miniF2F-v2s` (`SFT→EI1 p = 0.000066`), `0 → 11/327 (3.36%)` OOD multi-step `all327`, `1,780` verified harvested proofs, `59/59` final solutions independently replayed (`118/118`, `0` forbidden axioms).
> - **F02-REC (`InfiLoop + STARS + LoRA`, `+0.051%` params):** `51/244` peak (`55/244` 3-depth union), documented honestly alongside audited confounders (`top_k=0/50`, `grad_norm` collapse, `convex_norm_bound` counterexample in $\mathbb{R}$) and exact repair plan.
> - **Verification & Forensics:** `FSV-LKV-01` V1 PASS on B200 (`121/121` KIR negatives, `496/496` PTX, `4,800` live TMA descriptors), `Nanoda 0.4.17` (`8/8` controls, `884 checks/s`), `99.88%` Mathlib `.olean` extraction, 6 procedural depth families (`0/288` trivial closures), and 47-track evaluation + scorer forensics (`BigO +9.07 pp` vs `GSM8K -10.20 pp`; `-0.22 pp` clean balance).

**This repository is a catalogue, experimental record, and acquisition pipeline—not a mirror of raw third-party corpora.** All third-party data remains at its original source until acquired locally after review. No third-party license or access terms are waived by inclusion.

## Start here

- `DATASET_REGISTRY.json`: dataset sources, subsets, provenance, overlaps and acquisition status.
- `UPSTREAM_REPOSITORIES.json`: GitHub projects for source acquisition and optional forks.
- `scripts/acquire.py`: inspect remote metadata, plan bounded downloads, and acquire explicitly approved files at pinned revisions.
- `scripts/fork_upstreams.py`: optional GitHub CLI fork workflow (public upstreams may produce public forks; dry run by default).
- `docs/QUALITY_PROTOCOL.md`: verification, license review, decontamination and split freezing.
- `TRAINING_MIXTURES.json`: proposed experimental mixtures, not validated optima.

## Suggested first acquisitions

FineMath-4+, Mathlib4, DeepMind Formal Papers (audit custom axioms), UltraData-Math L2/L3 and AlgebraicStack. Use small, independently sampled and checked shards first. Do not count nested subsets twice; hold out evaluations before any training. Never run downloaded upstream code without reviewing it.

Keep large files and local manifests under ignored `data/` and `runs/` directories, or on dedicated storage. Review dataset-specific license and redistribution terms before downloading or sharing any content. See individual dataset cards for attribution.

## Workstation pipeline v1

See [`docs/PIPELINE.md`](docs/PIPELINE.md) for the batch acquisition, corpus curation, held-out screening, token-budget mixing, and Lean audit workflows. Run `python -m unittest discover -s tests -v` for the local regression suite. Example configuration files are in `configs/`. The `corpora/quarantine/` directory contains selected original source files with pinned upstream hashes, not training-approved data.

## V3 advanced corpus refinement

See [docs/QUALITY_V3.md](docs/QUALITY_V3.md) for validation-preserving MinHash, quality features, corpus analytics and Parquet export. Scores do not certify mathematical correctness.
