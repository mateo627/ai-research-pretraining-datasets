# Check nine Lean 4 proof-search runs

[Compare the proofs in your browser](https://mateocaff.com/notes/results.html) or [download version 1.0.0](https://github.com/mateo627/ai-research-pretraining-datasets/releases/tag/lean-eval-v1.0.0). Use the asset named `lean-eval-v1.0.0.zip` for the small, self-contained bundle.

**Did more loops help?** On the same 244 miniF2F-v2s test problems, the four-loop run solved one more on its first try. With up to four tries, it lost six problems the two-loop run solved and picked up two others. The viewer lets you open each of those eight problems and inspect the recorded tactics.

## Recompute the scores offline

From the repository root or the extracted bundle, run this command with Python 3.10 or newer. It uses only the standard library and needs no model, Lean installation, GPU or network connection.

```sh
python scripts/check_lean_results.py
```

| Run | First attempt | Up to four attempts |
|---|---:|---:|
| Qwen2.5-1.5B | 1 | 2 |
| F01 pretraining | 9 | 20 |
| F01 fine-tuning | 12 | 21 |
| F01 replay control | 12 | 19 |
| F01 iteration 1 | 27 | 40 |
| F01 iteration 2 | 32 | 42 |
| F01 iteration 3 | 35 | 45 |
| F02 two loops | 36 | 51 |
| F02 four loops | 37 | 47 |

The first column counts greedy successes. The second counts problems solved by the greedy attempt or any of three samples. Each problem counts at most once per row. There are **287 winning records on 56 distinct problems** across the nine rows. Pooling only iteration 3 and the two recurrent runs covers 55 problems. No single run reached 55.

The checker reads [five original scorecards](https://github.com/mateo627/ai-research-pretraining-datasets/tree/fb738dbf563dfcae39d462d2e0812717d3a11dc7/checkpoints_metadata). It recomputes totals, checks IDs, attempts and recorded axiom lists, then compares the table, source links and proof viewer against those records. A mismatch exits with a nonzero status.

- Add `--json` to print the totals as JSON.
- Add `--report path/to/results.html` to compare a saved report with the local scorecards.
- Open `f02_rec_artifacts_reports/results.html` locally to compare any pair of runs.
- Run `python -m unittest discover -s tests -p "test_lean_results.py" -v` to check the report and deliberate corruptions.

## What the evidence supports

This is a check of recorded evaluations. It does not generate new proofs, execute Lean or certify the original verifier. An axiom list records what the evaluation logged. The checker allows `propext`, `Classical.choice` and `Quot.sound` in that list.

Sampling settings differed across parts of the experiment. These scores describe the recorded runs. They cannot isolate the effect of recurrence. See the [experiment report](https://github.com/mateo627/ai-research-pretraining-datasets/blob/lean-eval-v1.0.0/EXPERIMENTS_REPORT.md) and the [matched-compute plan](https://github.com/mateo627/ai-research-pretraining-datasets/blob/lean-eval-v1.0.0/scripts/f02_mc01/README.md) for the limits of the comparison.

## Provenance and reuse

The release includes `SOURCE.json` with the exact source commits and packaging environment. Compare the downloaded ZIP with `SHA256SUMS.txt` on the release page. The archive contains a separate `SHA256SUMS` for the unpacked files. Use `CITATION.cff` to cite these evaluations.

The bundle contains recorded evaluation outputs, the comparison, the checker and documentation. It excludes model weights and training corpora. The embedded fonts include their license notices. This release grants no additional rights to third-party material. Review the terms of the original works before reuse. The [repository license registry](https://github.com/mateo627/ai-research-pretraining-datasets/blob/lean-eval-v1.0.0/LICENSE_REGISTRY.json) tracks source reviews and does not grant permission for training or redistribution.
