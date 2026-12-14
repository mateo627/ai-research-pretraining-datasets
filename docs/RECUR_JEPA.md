# RECUR-JEPA · RJ-02B

The next experiment, [RJ-02C Formal Equivariance](RJ02C.md), adds a learned encoder, a moving-average teacher and explicit Lean equivalence certificates. It runs independently of RJ-02B outputs.

**Does the representation of a Lean proof state affect which action a small predictor chooses?** RJ-02B compares four views on a controlled one-step task. It is the representation ablation for RJ-02, before adding recurrence or adapting F02-REC. Each predictor maps a current state and a candidate action to an embedding of the next goal. The target encoder is fixed. This is a CPU baseline for joint-embedding prediction, with no trainable target encoder, neural pretraining or model downloads.

## Local run

Start in the repository root with Python 3.10 or newer. On an existing checkout, fetch the branch and switch to it if you have not already merged this change.

```sh
git fetch origin recur/rj-02b-local
git switch recur/rj-02b-local
```

Use an existing Python environment or create one. On Windows PowerShell, use the virtual environment's executable directly.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-rj02b.txt
.\.venv\Scripts\python.exe -m scripts.recur_jepa.rj02b smoke
```

On Linux or macOS, run these commands.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-rj02b.txt
python -m scripts.recur_jepa.rj02b smoke
```

Use that same Python executable for all commands below. No CUDA, Mathlib, historical proofs or private checkpoints are needed. The experiment runs offline with NumPy and a local [Lean](https://lean-lang.org/install/) 4.34.1 installation. If using elan, install the pinned toolchain once with `elan toolchain install leanprover/lean4:v4.34.1`. Point the current shell at it. An existing standalone binary also works with `--lean`.

| Mode | What runs | Default output |
| --- | --- | --- |
| `smoke` | Python fixtures for at most 16 families, all four fits and all metrics except verification | `runs/rj02b-smoke` |
| `smoke --full-fixture` | Python fixtures for all configured families, with verification disabled | `runs/rj02b-full-fixture` |
| `prepare` | Standard library only, generate the full Lean sources and split manifest for inspection | `runs/rj02b-prepare` |
| `run` | Check the Lean version, capture both branches, replay each batch twice, then fit and score | `runs/rj02b-run` |

Run a small real Lean test first. It uses eight declarations with both action types. The test is opt-in via `RJ02B_LEAN`. Check that `test_local_lean` passes. Without that variable it is skipped. The full runner always requires Lean.

**PowerShell**

```powershell
$env:ELAN_TOOLCHAIN = "leanprover/lean4:v4.34.1"
$env:RJ02B_LEAN = (Get-Command lean -CommandType Application).Source
lean --version
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_recur_jepa.py -v
.\.venv\Scripts\python.exe -m scripts.recur_jepa.rj02b prepare
.\.venv\Scripts\python.exe -m scripts.recur_jepa.rj02b run --lean "$env:RJ02B_LEAN"
```

**Linux or macOS**

```sh
export ELAN_TOOLCHAIN=leanprover/lean4:v4.34.1
export RJ02B_LEAN="$(command -v lean)"
lean --version
python -m unittest discover -s tests -p test_recur_jepa.py -v
python -m scripts.recur_jepa.rj02b prepare
python -m scripts.recur_jepa.rj02b run --lean "$RJ02B_LEAN"
```

Each mode creates its own directory. For a retry, supply a new path such as `--out runs/rj02b-run-02`. Each full run regenerates the source from [the configuration](../configs/rj02b.local.json) and [the probe](../scripts/recur_jepa/Probe.lean). It never executes edits in a previous output directory. A missing or mismatched Lean installation stops the run before creating outputs. On compilation failure inspect `batch_*.jsonl` and `*.stderr`. Timeouts, unexpected goals, missing theorem receipts and inconsistent replays stop scoring. A completed run has `summary.json`.

## What is held constant

The default seed is 2026. Each of 128 families has a distinct ordered five-leaf tree with ∧ and ∨ nodes. A pair of formulas A and B differs by swapping two distinct propositional variables. Both contain the same multiset of leaves. The split holds out every fourth family in seeded order. All eight variants of a family stay together, giving **768 training cases and 256 test cases**.

| Task | Parent state | Candidate actions | Fixed continuation |
| --- | --- | --- | --- |
| Disjunction | `h : A` or `h : B`, goal `A ∨ B` | `left`, `right` | `exact h` |
| Application | `fa : A → T`, `fb : B → T`, `h : A` or `h : B`, goal `T` | `apply fa`, `apply fb` | `exact h` |

Both tasks vary the type of `h` and the order of A and B independently. The Lean probe saves and restores the same parent around each candidate, capturing its pretty-printed goal and a restricted serialization of `Lean.Expr`. It checks that the other action fails with this continuation, then completes the successful script. Each theorem must have an empty `#print axioms` receipt. The checker compares all captured contexts and targets to the generator and requires identical decoded observations in two fresh processes per batch. Each process has a 180-second timeout by default. Only the generated propositional fragment is supported.

All views have the same choices, training examples, width, regularization and target. The predictors never receive case names, split indicators, proof bodies or outcomes as inputs. The raw input includes the complete statement after the declaration name and before the proof.

| View | Features from the parent |
| --- | --- |
| `raw` | Source characters, positions and local n-grams |
| `tokens` | Regex tokens of Lean's rendered state, positions and local n-grams |
| `ast` | Ordered paths through elaborated local types and the goal |
| `graph` | The expression trees with links to local declarations and two rounds of directed neighborhood aggregation |

Feature hashing uses signed BLAKE2s buckets and unit normalization. Each view fits four centered multi-output ridge maps, one per task and action, with a total of **263,168 coefficients** including intercepts at width 256. All fits use training cases only. Actual successor embeddings use a common frozen encoding of goal paths and ordered leaves. The readout selects the prediction closest in cosine similarity to the embedding of the type of `h`, which is known before either action. A tie within 1e-10 abstains and counts as a miss. The two candidates and at most one selection are matched across views. Runtime is measured separately.

## How to read the output

Start with `summary.json`. Only `kind = lean_controlled` is eligible for a proof-completion claim. Smoke results carry `kind = fixture_only` and a null `verified_at_1`.

- **Primary endpoint** — `verified_at_1` counts held-out selections whose exact script passed Lean. Divide by `test_cases` for the rate. The runner scores against the prechecked two-script table. This is a closed-choice task. A constant action gets 50%. The separate `structural_rule_rate` is a hand-coded parent-only reference that directly matches the type of `h` with the two options.
- **Prediction** — `assignment_credit` compares the predicted pair with the true successor pair in the correct and reversed order, giving a tie half credit. `mean_successor_cosine` measures absolute agreement. True successors enter these diagnostics only after selection at test time.
- **Sensitivity** — `changed_h_both_correct` and `reversed_options_both_correct` require both members of a controlled pair to succeed. See `by_task` for separate results.
- **Subgoal alignment** — When A and B trade places, the action slot for the same subgoal flips. For each pair with fixed `h`, compare cosine similarity across opposite slots (same formula) with similarity across the same slot (different formula). `alignment.margin` is the mean difference, including mistakes and abstentions, counting each pair once. A constant embedding can have matched cosine 1 and margin 0. A positive margin alone does not establish correct predictions. This diagnostic adapts the matched-ray versus opposite-meridian comparison in [360°-JEPA, Table 7](https://deepcybo-physai.github.io/360-JEPA/360-JEPA.pdf) to action permutations. It does not change the training objective.
- **Intervention** — Rank output coordinates by mean squared change when reversing options on training cases. Patch the top 10% (rounded down) of both predictions from the order-reversed donor, normalize again and rerun the same readout. Count both directions only for held-out pairs originally solved on both sides. Compare the donor-choice flip rate with 32 seeded random masks of equal size, which can overlap the top set. Check `eligible` before interpreting `excess_flip`. Zero eligible observations yield null effects. This measures a causal effect at the readout. Coordinates depend on the chosen hash basis and do not identify a neural circuit.
- **Uncertainty** — `paired_vs_raw` gives each view's selection-rate difference from raw and the 2.5th and 97.5th percentiles from 2,000 paired resamples of held-out families. These descriptive intervals condition on one fitted model and split. They do not cover training variability or adjust for multiple comparisons.

The manifest stores the effective configuration, SHA-256 hashes of source files and the panel, and split membership. `states.json` contains the observations, `held_out.jsonl` has per-case decisions and interventions, and each `.npz` holds a view's fitted maps. Keep outputs under the ignored `runs/` folder. Use `--config` with a separate JSON file for exploratory changes. Keep the original split fixed for comparisons.

### Limits and follow-up

The goal encoding and shared readout give every arm structured information about `h`. The fixed target could favor tree features. Hash collisions and feature counts also vary by view. This panel is deliberately solvable by a syntax rule. It measures how well the predictors recover this rule on unseen tree families. The EI harvest was exposed to training and is excluded. A positive result here warrants an independent panel with new theorem families, a second target encoding and matched time and Lean-call budgets before any conclusion about open-ended proof search, F02-REC depth or self-improvement.
