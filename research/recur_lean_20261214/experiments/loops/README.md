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
