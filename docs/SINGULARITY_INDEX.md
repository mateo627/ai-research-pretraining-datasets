# Singularity Index

[Singularity Index](https://singularityindex.xyz/) combines public benchmark results into an estimate of model capability. This integration checks the 16 December 2026 release and supports comparisons on the same tests. It runs offline once the [seven pinned files](../configs/singularity_index.json) are available. No model weights or API keys are needed.

## What the comparison changes

The difference between GPT-6.3 Astra and Fable 5.2 falls from **1.31 to 0.42 points** when both models and Gemini 4 Neon are compared on the 40 tests they share. The published 90% intervals overlap. Coverage and calibration matter when interpreting a small gap.

| Model | Tests used by SI | Published SI | Published 90% interval | SI on the 40 shared tests | Largest shift from dropping one test |
| --- | ---: | ---: | ---: | ---: | ---: |
| GPT-6.3 Astra | 56 | 173.65 | 172.50–174.40 | 173.71 | 0.68 |
| Fable 5.2 | 111 | 172.34 | 171.55–173.05 | 173.29 | 0.28 |
| Gemini 4 Neon | 98 | 171.69 | 170.75–172.90 | 171.84 | 0.55 |

A separate comparison uses the 17 tests shared by the two models below. Shared-test scores are our recalculations. They use the published benchmark curves and global weights. Comparisons across tables use different test sets.

| Model | Tests used by SI | Published SI | Published 90% interval | SI on the 17 shared tests |
| --- | ---: | ---: | ---: | ---: |
| DeepSeek V4.1 Flash 1214 | 26 | 163.58 | 162.05–165.00 | 161.70 |
| Inkling 2 Mini | 36 | 152.11 | 150.75–153.45 | 151.90 |

The DeepSeek row refers only to the model ID `deepseek-v4.1-flash-1214`. The snapshot has no separate entry for the OpenUncensored derivative. The Inkling row likewise applies only to Mini. None of these numbers measures local inference, Lean proof success or recursive self-improvement.

## Reproduce the audit

Use Python 3.10 or newer from the repository root. The source website updates its downloads in place. The fetch command checks the length and SHA-256 of every download. If the files have changed, use an archived copy matching the manifest. Keep the original names under `data/`, including `models.csv` and `benchmarks.csv`.

```sh
python scripts/singularity_index.py fetch --data data
python scripts/singularity_index.py audit --data data --sensitivity
python scripts/singularity_index.py compare gpt-6.3-astra claude-fable-5.2 gemini-4-neon --data data
python scripts/singularity_index.py compare deepseek-v4.1-flash-1214 inkling-2-mini --data data
```

The audit cross-checks the JSON, CSV and ZIP exports, recomputes the global weights and refits every model on the published normalized scores. With `--sensitivity`, it also drops each observed category in turn. A test tagged with several categories is removed whenever any one of its tags is withheld. The comparison command uses exact model IDs, reports the test intersection and suppresses the shared-only estimate if fewer than five tests overlap.

### Checks on the pinned release

- The snapshot lists 830 models, 565 benchmarks, 23 alternate sources and 46,231 raw observations. The ZIP contains 586 CSVs. Two sources, `blind-hard` and `swe-sweep`, have zero raw rows but contribute normalized scores. The public raw files alone cannot reconstruct every input.
- Of the 16,803 normalized model–benchmark pairs, 7,037 enter the fit across 178 benchmarks and 46 category tags. All 384 numeric scores and all 446 unscored cases matched. Of the scored models, 201 met the five-result ranking rule.
- For the 91 models with at least 20 results, 70 moved less than one point in every category omission. The median largest shift was 0.69 points. The largest was 4.25 points.
- The [audit output](../benchmarks/singularity-index/2026-12-16/audit.json), [three-model comparison](../benchmarks/singularity-index/2026-12-16/frontier.json) and [two-model comparison](../benchmarks/singularity-index/2026-12-16/open-models.json) are machine-readable.

### How the fit works

Each benchmark uses a sigmoid curve with its published ECI difficulty and slope. The initial weight is the square of its quality fraction, discounted by a factor of four for older versions. The [methodology](https://singularityindex.xyz/#method) adjusts the weights by category and publisher, preserving total weight at each stage. We independently recompute those factors and then minimize the weighted squared error on each model's available results over 0–300, refining to hundredths around the best integer. A boundary optimum has no score. Missing results stay missing.

The checks keep published curves fixed. They do not reconstruct private anchors, estimate benchmark difficulty from scratch, rerun model evaluations or independently estimate the published bootstrap intervals. Related tests can move together. The overlap calculation measures sensitivity to coverage and does not establish a statistically significant difference.

## Source and permitted use

This is an evaluation reference outside the training registry and mixtures. The script downloads the original exports only on request. The repository contains checksums, code and derived summaries. The [publisher](https://singularityindex.xyz/#method) credits [Mypriors](https://mypriors.com/benchmarks), [LatchBio](https://benchmarks.bio/results/), individual benchmark owners, and modified data from [Epoch AI, Capabilities & benchmarking](https://epoch.ai/benchmarks) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We recalculated weights, point estimates, omission effects and common-test comparisons. The underlying sources retain their own terms.
