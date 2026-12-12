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

## Matched F01 and F02 Lean evaluation

The panel and miniF2F drivers use [one sampler](f01_heavy_train_scripts/lean_sampling.py) for F01 and every F02 depth. Slot 1 is greedy. Later slots use temperature 0.7, top-p 0.95 and no top-k cutoff. Each target ID and slot has its own random stream, shared across models. The defaults are seed 2026 and batch size 64.

For a paired run, use the same parent, tokenizer, target order and hardware. Match `--seed`, `--batch-size`, `--max-new-tokens` and the candidate count on both arms. The panels default to 16 attempts and 256 new tokens. miniF2F defaults to four attempts and 224 new tokens (`--lean-k` on Wave 1.5, `--k-samples` on F02). Compare the recorded `sampling_policy` fields and check that the unmodified R=1 bypass reproduces the parent before interpreting deeper runs.

Use fresh output labels for both arms. Historical scores used different sampling settings and need a paired rerun. Run `python -m unittest discover -s tests` for offline checks. With PyTorch and Transformers installed, `python -m unittest discover -s f02_recurrent/tests -p test_sampling_parity.py` also checks token IDs on a small CPU model without downloading weights.

### Paired decisions without decoding

[The decision probe](f02_recurrent/decision_probe.py) runs one forward call per item at each of R=1, R=2 and R=4. R=1 must return the native parent output directly. Higher depths must visit the recurrent core in the expected order. The probe rejects a first-visit adapter, unsupported depths, changed token boundaries and incomplete pairs. It leaves model weights and the generation samplers unchanged.

Freeze the options and their order before inference. Supply UTF-8 JSONL with exactly `id` and `prefix` per row. The prefix includes the entire question, the four options labelled A through D and the final answer delimiter. For example:

```json
{"id":"demo-1","prefix":"Which number is even?\nA. 3\nB. 4\nC. 5\nD. 7\nAnswer:"}
```

Keep the evaluator's key in a separate JSONL file. Each row needs the same `id`, a `family`, a single certified `answer` (A, B, C or D) and `prefix_sha256` computed from the exact decoded prefix with `hashlib.sha256(prefix.encode("utf-8")).hexdigest()`. This probe assumes the options were checked independently. It never invokes Lean. Put each rotation or hidden-goal control in a separate development panel.

```bash
python -m f02_recurrent.decision_probe predict --parent-dir PARENT --f02-ckpt-dir CHECKPOINT --panel panel.jsonl --out predictions.json
python -m f02_recurrent.decision_probe score --predictions predictions.json --key key.jsonl
python -m unittest f02_recurrent.tests.test_decision_probe
```

Use the local parent and tokenizer paired with the checkpoint. The prefix limit is 2,048 tokens or the model limit, whichever is smaller. The probe takes the largest of four next-token logits, breaking exact ties in A–D order. Each item consumes three prefills and zero generated tokens. Recorded forward times include instrumentation. A repeated four-layer block in a 28-layer model gives 28, 32 and 40 layer visits respectively.

Scoring reports accuracy averaged within each family and then across families, plus paired changes in percentage points from R=1. Report each depth separately. This measures recognition with extra computation. Isolating the learned adapters requires a same-depth ablation. Efficiency claims require a compute-matched baseline.

## Suggested first acquisitions

FineMath-4+, Mathlib4, DeepMind Formal Papers (audit custom axioms), UltraData-Math L2/L3 and AlgebraicStack. Use small, independently sampled and checked shards first. Do not count nested subsets twice; hold out evaluations before any training. Never run downloaded upstream code without reviewing it.

Keep large files and local manifests under ignored `data/` and `runs/` directories, or on dedicated storage. Review dataset-specific license and redistribution terms before downloading or sharing any content. See individual dataset cards for attribution.

## Workstation pipeline v1

See [`docs/PIPELINE.md`](docs/PIPELINE.md) for the batch acquisition, corpus curation, held-out screening, token-budget mixing, and Lean audit workflows. Run `python -m unittest discover -s tests -v` for the local regression suite. Example configuration files are in `configs/`. The `corpora/quarantine/` directory contains selected original source files with pinned upstream hashes, not training-approved data.

## V3 advanced corpus refinement

See [docs/QUALITY_V3.md](docs/QUALITY_V3.md) for validation-preserving MinHash, quality features, corpus analytics and Parquet export. Scores do not certify mathematical correctness.
