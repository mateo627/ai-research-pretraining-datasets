# Repeated attention blocks on three tasks

This CPU study tests what happens at more iterations than a model sees in training. One task asks for the next character. Two tasks track the state of a sequence of actions in finite groups.

Read the [dated protocol](protocol/LOOPS.md) before interpreting the variants. The [frozen hashes](protocol/loop-freeze.sha256) and [UTC record](protocol/loop-freeze.utc) identify the training code and corpus. The protocol uses eight paired seeds and compares six designs on all three tasks. Extra iterations at evaluation reuse the same weights. No published FERN checkpoint or external teacher is used.

## Reproduce the training

Use Python 3.12 with the [CPU environment](../requirements-cpu.txt). Install PyTorch 2.8.0 from its CPU wheel index and use NumPy 2.2.6. Run in this directory. Fetch the pinned Tiny Shakespeare input as exact bytes. The hash check covers both the corpus and the training source.

```sh
mkdir -p work
curl --fail --location https://raw.githubusercontent.com/karpathy/char-rnn/6f9487a6fe5b420b7ca9afb0d7c078e37c1d1b4e/data/tinyshakespeare/input.txt --output work/shakespeare.txt
sha256sum -c protocol/loop-freeze.sha256
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python src/check_loops.py --text work/shakespeare.txt
python src/fit_loops.py --text work/shakespeare.txt --out work/smoke --smoke 16 --first 1
```

Use a separate output location for the full run. This command trains the 144 models in sequence and may take tens of CPU hours. To divide the same grid between two processes, run it twice concurrently with `--workers 2 --index 0` and `--workers 2 --index 1`. The index partitions the grid. Both workers write to the same directory.

```sh
python -u src/fit_loops.py --text work/shakespeare.txt --out work/loop
```

The script saves NumPy parameter arrays and a JSON training record for each model. Retain both. The training code checks the run identity and hashes on restart. Use the final updates for the primary comparisons. The two group tasks and the character corpus have different targets, so report their metrics separately.

## Read or reproduce the evaluation

Read [the results](RESULTS.md) and [the paired changes](results/contrasts.csv). The [training records](results/runs.csv) give each model's hash and data stream. The test data come from the same held-out panels across the six designs. All tests within an arm reuse the final trained parameters.

Check the published numbers without installing PyTorch or downloading a corpus. Python 3.12 suffices.

~~~sh
python src/review_tables.py
python src/plot_loops.py --out verified-depth.svg
~~~

To run the scorer after training, use the environment and corpus above. Keep the raw logs and arrays in work/loop. Each saved score is tied to the training record, model digest and scorer. Pick a new scores directory to force a new evaluation. Fresh timing records change the files' hashes, even if the predictions match.

~~~sh
python -u src/score_loops.py --text work/shakespeare.txt --models work/loop --out work/loop-scores --complete
python src/analyze_loops.py --models work/loop --scores work/loop-scores --output rebuilt
python src/review_tables.py rebuilt
~~~

The optional [restart driver](src/resume_loops.py) runs the same update schedule and writes local progress files every 500 steps. Use it in place of fit_loops.py if you need to resume interrupted jobs. Use a separate directory for each experiment and assign each model to one worker at a time. Resume only your own trusted progress files. Final model parameters are NumPy arrays that load with pickle disabled.

## Table guide

| File | Contents |
| --- | --- |
| [Summary](results/summary.json) | Totals, code hashes, training and scoring time and the three primary tests. |
| [Runs](results/runs.csv) | Seed, design, parameter count, optimization steps, training stream digest, driver and original file hashes. |
| [Fixed-depth scores](results/fixed.csv) | One row per task, design, seed, input length and evaluation depth. Each evaluation records the number correct and changes relative to four loops. |
| [Means](results/means.csv) | Averages across the eight paired seeds. Gains and losses in this file are mean counts per seed. |
| [Paired changes](results/contrasts.csv) | Changes for each seed and the corresponding mean with a descriptive interval. Positive values favor the variant. |
| [Development choices](results/development.csv) | All twelve candidate rules per tracking model on 1,024 development sequences. |
| [Held-out stopping results](results/stopping.csv) | Score, actual depth distribution and budget overruns after applying the selected rule to 2,048 test sequences at each length. |

The fixed tables show the eleven planned depths. The scorer also computes depths five and seven on tracking tasks to evaluate the stopping rules. NLL is mean negative log likelihood in nats. The multiclass Brier score is the sum of squared class-probability errors per case. Confidence is the top predicted probability. Movement is the size of the latest hidden-state change relative to the preceding state. A gain changes an incorrect prediction to a correct one. A loss reverses a correct answer. A change between wrong answers affects agreement but counts as neither.

The example text file, trained arrays, binary progress files and raw per-run logs are excluded from Git. The published tables include the hashes needed to match the recorded runs.
