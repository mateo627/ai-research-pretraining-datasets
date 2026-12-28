# Lean 4 proof search and pretraining datasets

This repository collects source records, acquisition tools and experiments on training and evaluating Lean 4 provers. I ran the F01 training study on one NVIDIA B200. The scorecards separate proofs found on the first try from those found with more attempts.

[Read the technical report](EXPERIMENTS_REPORT.md) &nbsp; / &nbsp; [Check all nine runs](docs/LEAN_EVALUATION.md) &nbsp; / &nbsp; [Browse the dataset registry](DATASET_REGISTRY.json)

[![F01 on miniF2F-v2s. Across three iterations, first attempts solved 27, 32 and 35 of 244 problems. With up to four attempts, the totals were 40, 42 and 45.](docs/figures/f01.svg)](docs/RECUR_RSI_FEEDBACK.md#L42-L88)

## [Did the model improve?](https://mateocaff.com/notes/sampler.html)

The same frozen checkpoint solved **4 and 7 of 327** Lean problems in two historical evaluations. Two wins carried over. Five appeared and two disappeared. The code path, sampling cutoff, batch size and seeding all changed, so the comparison cannot establish a model gain.

[Reproduce the counts](docs/SAMPLER_AUDIT.md) &nbsp; / &nbsp; [Inspect the shared sampler](f01_heavy_train_scripts/lean_sampling.py) &nbsp; / &nbsp; [Read the regression tests](f02_recurrent/tests/test_sampling_parity.py)

## What the experiments found

| Study | Result | How to interpret it |
|---|---|---|
| F01, Qwen2.5-1.5B | From 2 to 45 of 244 miniF2F-v2s problems in up to four attempts. The final score was 18.44%, a 22.5× increase. On the separate multi-step `all327` set the count rose from 0 to 11 (3.36%). | The run used 13.26 B200 hours. The supervised-to-first-iteration comparison had `p = 0.000066`. Of nine new first-attempt wins at EI3, seven had already been solved through sampling at EI1. |
| F02-REC, InfiLoop with STARS and LoRA | The recurrent model added 0.051% parameters and peaked at 51/244. Pooling three depths covered 55/244. | Different `top_k` settings (0 and 50), a collapse in gradient norms and a counterexample to `convex_norm_bound` over the reals limit the claim. The [matched-compute plan](scripts/f02_mc01/README.md) specifies the next comparison. |
| Proof verification | The pipeline harvested 1,780 verified proofs. All 59 final solutions passed independent replay, with 118 checks and no forbidden axioms. | The experiment report separates harvesting, final solutions and replay checks. |

<details>
<summary>Kernel verification, extraction and evaluation audits</summary>

- FSV-LKV-01 V1 passed on B200 with 121/121 KIR negatives, 496/496 PTX checks and 4,800 live TMA descriptors.
- Nanoda 0.4.17 passed 8/8 controls at 884 checks per second. Mathlib `.olean` extraction reached 99.88%.
- Across six procedural depth families, 0 of 288 cases closed trivially.
- The 47-track evaluation and scorer audit found a gain of 9.07 percentage points on BigO and a drop of 10.20 points on GSM8K. The clean balance was −0.22 points.

</details>

**[Why did four loops solve fewer problems?](https://mateocaff.com/notes/four-loops.html)** Four loops led 37 to 36 on the first attempt. Three samples added 10 more solves at four loops and 15 at two, reversing the result. [See all eight changes and run the comparison](docs/FOUR_LOOPS.md).

## Run locally

From the repository root with Python 3.10 or newer, run these checks offline with the standard library.

```sh
python scripts/check_lean_results.py
python scripts/compare_loop_depths.py --example mathd_algebra_35
python scripts/compare_sampler_runs.py
```

The first checks 287 winning records against the report. The second shows a problem that two loops solved and four missed. The third compares the two frozen-model runs on the separate 327-problem panel. All three read recorded outputs without rerunning inference or Lean.

[Download the nine-run evaluation](https://github.com/mateo627/ai-research-pretraining-datasets/releases/tag/lean-eval-v1.0.0) &nbsp; / &nbsp; [Inspect the checks](docs/LEAN_EVALUATION.md) &nbsp; / &nbsp; [Cite the evaluations](CITATION.cff)

The small ZIP includes the first command. The other two were added after that release.

## Explore the experiments

Each report runs in a browser and includes its data. Download the [proof comparison](f02_rec_artifacts_reports/results.html) or the [four study reports](research/recur/2026-12-14/reports/) for offline use.

| Question | What you can change |
|---|---|
| [Do more loops solve more problems?](https://mateocaff.com/notes/results.html) | Compare nine runs on the same 244 problems, then inspect the winning Lean tactics and their axioms. |
| [Which signal makes the ball move?](https://mateocaff.com/notes/gate.html) | Swap the gate or lamp signal and compare 15 frozen models. |
| [Does the predictor use names or logic?](https://mateocaff.com/notes/predictor.html) | Hold the variables fixed, change the expression and compare readouts. |
| [When should proof search stop?](https://mateocaff.com/notes/loops.html) | Vary the loop limit and exit threshold on the RJ-03 panels. |
| [Does looping reduce cost?](https://mateocaff.com/notes/compute.html) | Compare hypothetical training budgets and the cost of a successful run. |

The catalogue records upstream sources. Acquire data locally after reviewing the terms for each dataset. Third-party licenses and access restrictions still apply.

## Start here

- `DATASET_REGISTRY.json`: dataset sources, subsets, provenance, overlaps and acquisition status.
- `UPSTREAM_REPOSITORIES.json`: GitHub projects for source acquisition and optional forks.
- `scripts/acquire.py`: inspect remote metadata, plan bounded downloads, and acquire explicitly approved files at pinned revisions.
- `scripts/fork_upstreams.py`: optional GitHub CLI fork workflow (public upstreams may produce public forks; dry run by default).
- [Singularity Index](docs/SINGULARITY_INDEX.md) checks the published model scores and compares models on shared tests.
- [Formal mathematics repositories](docs/FORMAL_SOURCES.md) pins OpenAI Math, Anthropic Formal Math and 44 Google DeepMind repositories.
- [AutoRLBench](docs/AUTORLBENCH.md) evaluates agents on diagnosis and repair of recorded RL runs. Start with the [contribution guide](https://thinking-space.ai/AutoRLBench/contribute.html) or validate the pinned public tasks locally without an accelerator.
- [F02-MC-01 matched-compute evaluation](scripts/f02_mc01/README.md) compares R=2, R=4 and adaptive proof search under common GPU time, wall time and estimated FLOP budgets. It includes offline checks and a local Lean runner.
- [RECUR · RJ-02B](recur/README.md) compares raw statements, proof-state tokens, Lean expression trees and dependency graphs in a local CPU experiment. It includes a fixture check and a separate Lean 4.34.1 replay.
- [RECUR · RJ-03](recur/rj03/README.md) tests whether recurrent prediction helps choose a short proof across one or two decisions. It includes matched training controls and a separate Lean replay.
- [RJ-03B Adaptive Halting and RJ-03C Recurrent Stability](recur/rj03bc/README.md) test when to stop and why proof choices can reverse. See the [session archive](research/recur/2026-12-14/README.md) for the source posts, experiments and replay files.
- [Recursive self-improvement and the two F01 updates](docs/RECUR_RSI_FEEDBACK.md) connects the Anthropic Institute feedback model to EI1–EI3 and proposes a frozen-teacher comparison.
- `docs/QUALITY_PROTOCOL.md`: verification, license review, decontamination and split freezing.
- `TRAINING_MIXTURES.json`: proposed experimental mixtures, not validated optima.

## Matched F01 and F02 Lean evaluation

The panel and miniF2F drivers use [one sampler](f01_heavy_train_scripts/lean_sampling.py) for F01 and every F02 depth. Slot 1 is greedy. Later slots use temperature 0.7, top-p 0.95 and no top-k cutoff. Each target ID and slot has its own random stream, shared across models. The defaults are seed 2026 and batch size 64.

For a paired run, use the same parent, tokenizer, target order and hardware. Match `--seed`, `--batch-size`, `--max-new-tokens` and the candidate count on both arms. The panels default to 16 attempts and 256 new tokens. miniF2F defaults to four attempts and 224 new tokens (`--lean-k` on Wave 1.5, `--k-samples` on F02). Compare the recorded `sampling_policy` fields and check that the unmodified R=1 bypass reproduces the parent before interpreting deeper runs.

Use fresh output labels for both arms. Historical scores used different sampling settings and need a paired rerun. Run `python -m unittest discover -s tests` for offline checks. With PyTorch and Transformers installed, `python -m unittest discover -s f02_recurrent/tests -p test_sampling_parity.py` also checks token IDs on a small CPU model without downloading weights.

## Suggested first acquisitions

FineMath-4+, Mathlib4, DeepMind Formal Papers (audit custom axioms), UltraData-Math L2/L3 and AlgebraicStack. Use small, independently sampled and checked shards first. Do not count nested subsets twice; hold out evaluations before any training. Never run downloaded upstream code without reviewing it.

Keep large files and local manifests under ignored `data/` and `runs/` directories, or on dedicated storage. Review dataset-specific license and redistribution terms before downloading or sharing any content. See individual dataset cards for attribution.

## Workstation pipeline v1

See [`docs/PIPELINE.md`](docs/PIPELINE.md) for the batch acquisition, corpus curation, held-out screening, token-budget mixing, and Lean audit workflows. Run `python -m unittest discover -s tests -v` for the local regression suite. Example configuration files are in `configs/`. The `corpora/quarantine/` directory contains selected original source files with pinned upstream hashes, not training-approved data.

## V3 advanced corpus refinement

See [docs/QUALITY_V3.md](docs/QUALITY_V3.md) for validation-preserving MinHash, quality features, corpus analytics and Parquet export. Scores do not certify mathematical correctness.
