# Why I held back a model improvement claim

[Explore the nine problems](https://mateocaff.com/notes/sampler.html) · [Read the original report](https://github.com/mateo627/ai-research-pretraining-datasets/blob/62e2228746ce64082a69228c7fda381837f83cb5/EXPERIMENTS_REPORT.md#L95-L98)

A score of 4 became 7 on the same 327 Lean problems. The report identifies the same frozen F01-SFT-5.5h weights in both runs. Run B used the one-pass F02 bypass and is marked provisional. I cannot attribute the difference to training, extra loops or a single sampling parameter.

## Replay the comparison

[Download the replay kit (ZIP)](https://mateocaff.com/downloads/Sampler-replay.zip) for both scorecards, the checker and five tests. Run these commands from the extracted folder or the repository root with Python 3.10 or newer. The standard library is enough.

The ZIP has SHA-256 digest `52465320011e1799f8f6d7604407f0a9b505113baf7366026c816cb73435178c`.

```sh
python scripts/compare_sampler_runs.py
python scripts/compare_sampler_runs.py --json > all327-comparison.json
python -m unittest discover -s tests -p "test_sampler_comparison.py" -v
```

The [script](../scripts/compare_sampler_runs.py) reads saved scorecards. You can run it offline without model weights or Lean. Its JSON contains the nine target IDs, statements, proof bodies and winning modes. A null entry means that the run recorded no winning candidate for that target.

| Up to 16 attempts per problem | B solved | B missed | Total |
| --- | ---: | ---: | ---: |
| A solved | 2 | 2 | 4 |
| A missed | 5 | 318 | 323 |
| Total | 7 | 320 | 327 |

The difference was 3/327, or 0.92 percentage points. Only `ratio_le_exp` and `orliczDensity_nonneg` were solved by both runs. Two of B’s wins, `atom_phase_norm` and `phase_norm`, share a component but have different target IDs. Counting components would change the result.

| Setting | [Run A](https://github.com/mateo627/ai-research-pretraining-datasets/blob/62e2228746ce64082a69228c7fda381837f83cb5/lean_all327_verifications/decoupled_lean_all327/F01_SFT_5p5h_all327_k16_verified.json) | [Run B](https://github.com/mateo627/ai-research-pretraining-datasets/blob/62e2228746ce64082a69228c7fda381837f83cb5/lean_all327_verifications/decoupled_f02_lean_all327/F02_P3_600s_infiloop_R1_all327_k16_verified.json) |
| --- | --- | --- |
| Inference path | F01 | F02 with R = 1 |
| Historical top-k | 50 | 0 (disabled) |
| Batch size | 128 | 64 |
| Random seeding | Once per run | Once per batch |
| Greedy solves | 0 | 1 |
| Greedy plus 15 samples | 4 | 7 |

A solved `orliczDensity_nonneg` with a sample. B solved it on the greedy attempt. Sampling alone cannot account for a change in greedy decoding. These records do not identify why that attempt changed.

## Evidence and limits

The [historical report](https://github.com/mateo627/ai-research-pretraining-datasets/blob/62e2228746ce64082a69228c7fda381837f83cb5/EXPERIMENTS_REPORT.md#L97) supplies the sampler settings and the frozen-weight claim. The scorecards identify a common parent path. Only A carries a model-file hash. The comparison cannot independently verify equality of the weight files.

The checker pins both JSON files by SHA-256 after CRLF normalization. It compares manifest, Lean and mathlib hashes, checks target IDs and types for shared winners, and recomputes the counts. It checks the saved proof hashes, replay flags and reported axioms. It does not re-run the prover or the Lean kernel. The 318 unsolved outcomes follow from the shared denominator and the nine distinct winners.

This study uses the **all327** panel. The [nine-run evaluation](LEAN_EVALUATION.md) and [loop-depth comparison](FOUR_LOOPS.md) use 244 miniF2F-v2s statements. Keep their results separate.

## What changes next

Both generation scripts now import the [same sampler](../f01_heavy_train_scripts/lean_sampling.py). Random draws depend on the problem and attempt, so reordering a batch preserves the draw stream. The [CPU sampler tests](../f02_recurrent/tests/test_sampling_parity.py) also compare a tiny parent model and its one-pass bypass. Those tests require the model dependencies.

For a new comparison, first check weight fingerprints, tokenized inputs and token-by-token agreement between the full parent and the bypass. Then vary loop depth under a matched compute budget with paired seeds, report gains and losses by target, and retain failed cases. The historical scores remain unchanged.
