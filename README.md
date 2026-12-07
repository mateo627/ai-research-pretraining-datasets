# AI Research Pretraining Datasets

Private source registry and reproducible acquisition tooling for mathematical, formal-proof, scientific, general-language and code pretraining / continued pretraining.

**This repository is a catalogue and acquisition pipeline, not a mirror of the raw corpora.** All third-party data remains at its original source until acquired locally after review. No third-party license or access terms are waived by inclusion.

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
