# F02-MC-01 · Depth versus proof attempts

With the same Loop-EI3 checkpoint and the same budget per theorem, does deeper
generation verify more theorems than spending the budget on more attempts?

The primary comparison is **R=4 versus R=2 at 4× the median R=2 greedy GPU
time**. Secondary comparisons use the other caps, end-to-end wall time, estimated
matrix FLOPs and an adaptive policy. The miniF2F test set has been inspected in
previous experiments. Treat these comparisons as exploratory and reserve fresh
theorem families for confirmation.

## Try it without model weights

From the repository root with Python 3.10 or later, use new paths for each run.

```bash
python -m scripts.f02_mc01 smoke --out runs/mc01-smoke
python -m scripts.f02_mc01 check --out runs/mc01-smoke
python -m scripts.f02_mc01 historical --out runs/mc01-history
python -m unittest discover -s tests -p test_f02_mc01.py -v
```

The first command exercises scheduling and scoring with invented outcomes and
costs. The historical command reads the [archived scorecard](../../checkpoints_metadata/external_eval_loop_ei3_minif2f/loop_ei3_minif2f_scorecard.json)
and [training record](../../f02_rec_summaries/loop_ei3_r32/loop_ei3_infiloop_channel_stars_r32_1000s/p3_training_summary.json).
It reconstructs first-success prefixes for 244 cases. In `prefixes.csv`, a row
with two nonzero prefixes counts their union. The column for the paired test
compares the two individual prefixes.

| Total candidates including the greedy one | R=2 | R=4 |
|---:|---:|---:|
| 1 | 36 | 37 |
| 2 | 42 | 39 |
| 3 | 49 | 46 |
| 4 | 51 | 47 |

At four candidates, 45 successes overlap. Six were unique to R=2 and two to
R=4. These historical counts lack equal-cost timing. They contain no fifth
R=2 attempt. A new live run is required for the primary comparison.

## Run the local model

Use Linux or WSL2 with a BF16 CUDA GPU, Python 3.10+, NumPy and the PyTorch and
Transformers environment that loads your F02 wrapper. The runner uses serial,
batch-one decoding. It does not download data, weights or packages. Keep input
paths outside the output directory. Use a trusted local panel and an isolated,
unprivileged environment for executing generated Lean tactics.

Set these five paths to your existing local artifacts.

```bash
export PARENT=/path/to/EI3
export LOOP=/path/to/loop_ei3_infiloop_channel_stars_r32_1000s
export PANEL=/path/to/miniF2F_v2s.jsonl
export LEAN=/path/to/leanprover--lean4---v4.34.1/bin/lean
export CACHE=/path/to/oai_kernel_v4341

mc01_run() {
    python -m scripts.f02_mc01 run \
        --parent-dir "$PARENT" --f02-ckpt-dir "$LOOP" \
        --panel "$PANEL" --lean-bin "$LEAN" --lean-root "$CACHE" "$@"
}

mc01_run --limit 2 --calibration-size 2 --maximum 5 --out runs/mc01-pilot
python -m scripts.f02_mc01 check --out runs/mc01-pilot
mc01_run --out runs/mc01-full
python -m scripts.f02_mc01 check --out runs/mc01-full
```

- The parent directory needs the local Hugging Face model and tokenizer.
  The wrapper directory needs `f02_wrapper_meta.json` and `f02_wrapper_state.pt`.
  The [checkpoint loader](../../f02_recurrent/architecture.py) checks the parent
  and adapter state. This experiment expects the rank-32 InfiLoop channel
  wrapper with a native first visit, layers 12 through 15 and depths 2 and 4.
- Use the actual pinned Lean executable. The runner checks hashes of Lean,
  its shared library and two Mathlib artifacts against the
  [F02 manifest](../../f02_recurrent/evaluator/manifest.py), builds the local
  Lean path and runs positive and negative controls. A mismatched setup stops.
- Supply one JSONL file with distinct `name`, `split`, `formal_statement`
  and optional `header` fields. Provide development cases labeled `valid`,
  `validation`, `val` or `dev` and cases labeled `test`. Calibration uses the
  first eight development rows by default. Test rows stay in file order.
  Duplicate IDs or exact proposition overlap across the two panels stop the run.
  Use independent families when assembling a new panel.
- The prompt follows the miniF2F Wave 1.5 format. For verification the runner
  translates named theorem binders into a universally quantified type and
  supplies introductions before the generated tactics. It handles simple named
  binders and standard instance binders. It is a restricted parser. Inspect
  declarations before using other Lean corpora. The local headers are trusted.
- To continue an interrupted run, add `--resume` to the same command with the
  same options. Completed theorem records are retained. An interrupted theorem
  starts again. Keep the same machine, session conditions and runtime.
  Use a new directory for a new seed or a larger attempt limit. The default
  seed is 2026. Record seeds separately.

## Policies and controls

| Policy | Rule |
|---|---|
| R2 | Use R=2 for every attempt. |
| R4 | Use R=4 for every attempt. |
| adaptive | Start at R=2. Switch permanently to R=4 after an empty first answer or two failed attempts. |

The adaptive policy is a preset heuristic. No evaluation labels select a policy.
Every policy gets one greedy opening. Subsequent attempts use the repository's
[shared sampler](../../f01_heavy_train_scripts/lean_sampling.py) at temperature
0.7, top-p 0.95 and top-k 0. Streams are paired by seed, theorem ID and global
attempt slot, including after a depth change. Each attempt starts with an empty
KV cache. Prompt lengths above 1,024 stop the run, and the default generation
limit is 224 tokens. Policy order varies deterministically by seed and theorem.

The runner charges every generated attempt, including invalid answers and
duplicates. Identical cleaned proof bodies within a policy skip repeat checking.
The [F02 verifier](../../f02_recurrent/evaluator/lean_verifier.py) must return two
matching fresh checks before success. Timeouts are charged. Infrastructure
errors abort collection. No other policy receives credit for that proof.

## Read the results

Open `REPORT.md` and `summary.json`. Count a theorem once, only if an accepted
proof fits the selected cumulative cap. The three sets of curves apply separate
caps of 1, 2, 4 and 8 times the median R=2 greedy development cost for that
metric. Add `--check-cap N` to require a common ceiling of N actual Lean
invocations per theorem in addition to each cap. A successful proof itself
takes two invocations.

| Metric | Accounting |
|---|---|
| gpu_ms | CUDA events surrounding generation, including elapsed stream gaps. This is device timeline time, not a count of executed hardware FLOPs. |
| wall_ms | Serial elapsed time for prompt encoding, generation, output cleaning and replay, including failures. Loading, warm-up, calibration and writing logs are excluded. |
| flops_est | Analytical matrix operations using actual prompt and generation lengths. Includes Q/K/V/O, gated MLP, causal QK and AV, repeated Q/O adapters and one vocabulary projection per output token. Counts two FLOPs per multiply-add. Excludes elementwise work, aggregation, cache traffic, sampling and Lean. |

For P prompt tokens and G generated tokens the cached decoder processes
P + G − 1 positions. The layer count is 28 + 4(R − 1). Each input is charged
again on a new attempt. The opening diagnostic compares five R=2 attempts to
four R=4 attempts. Both execute 160 layer visits per token under equal lengths.
The diagnostic ignores timing and optional check caps.

**Budgets are enforced during scoring.** Collection intentionally runs past
smaller budgets to measure the full curve. It stops at a verified success,
after exceeding all largest caps and collecting the diagnostic prefixes, or
at `--maximum` (default 16 attempts per policy per theorem). The first
over-budget attempt cannot earn credit. If unsolved logs end early the report
flags them as short. Do not infer a winner from a cell with short logs.
Raise the ceiling and rerun. For 244 theorems the default ceiling permits
11,712 evaluation attempts plus calibration and warm-up. Plan for Lean time.

The per-theorem files in `records/` store attempt-level costs, depths, cleaned
proofs, child CPU time, peak CUDA allocated bytes and replay receipts. The
manifest records the calibration, model and code hashes, input identity and
settings. The paired results include discordant counts and unadjusted exact
two-sided p-values. These assume independent theorem pairs. Avoid treating
related theorems, budgets or seeds as independent replications.

`check` verifies stored file hashes, policy order, costs, receipt consistency
and regenerated scores. It cannot authenticate a fabricated run or replace
independent replay. Only `run` loads the model and launches Lean. The runner
has no automatic fixture fallback.
