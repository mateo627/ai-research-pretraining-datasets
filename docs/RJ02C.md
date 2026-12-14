# RECUR-JEPA · RJ-02C Formal Equivariance

**Can a predictor follow a logical subgoal when the notation, context and action order change together?** Train on six transformations separately, then measure how often both the original problem and its combined transformation are solved on a held-out family. A consistent wrong answer receives zero credit.

This is a local CPU experiment with a trainable NumPy encoder, two action heads and an exponential moving average (EMA) teacher. It shares utilities with [RJ-02B](RECUR_JEPA.md). No RJ-02B outputs, checkpoints, Mathlib, historical proofs, GPU or external training jobs are needed. F02-REC stays unchanged.

## Quick start

From an existing checkout, switch to the experiment branch if needed.

```sh
git fetch origin
git switch recur/rj-02c-formal-equivariance
```

Use Python 3.10+ and the RJ-02B environment if available. For a fresh setup on Windows PowerShell, run the following from the repository root.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-rj02c.txt
.\.venv\Scripts\python.exe -m scripts.recur_jepa.rj02c smoke
.\.venv\Scripts\python.exe -m scripts.recur_jepa.rj02c smoke --full-fixture
```

On Linux or macOS use these commands.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-rj02c.txt
python -m scripts.recur_jepa.rj02c smoke
python -m scripts.recur_jepa.rj02c smoke --full-fixture
```

Both commands above use Python fixtures. Only `run` enables verified counts. Install [Lean](https://lean-lang.org/install/) 4.34.1 locally for `check` and `run`. With elan, install that toolchain once using `elan toolchain install leanprover/lean4:v4.34.1`. Alternatively pass `--lean` with the path to a standalone executable. The runner does not install software. After setup it runs offline.

**PowerShell**

```powershell
$env:ELAN_TOOLCHAIN = "leanprover/lean4:v4.34.1"
lean --version
.\.venv\Scripts\python.exe -m scripts.recur_jepa.rj02c prepare
.\.venv\Scripts\python.exe -m scripts.recur_jepa.rj02c check
if ($LASTEXITCODE -eq 0) {
    .\.venv\Scripts\python.exe -m scripts.recur_jepa.rj02c run
}
```

**Linux or macOS**

```sh
export ELAN_TOOLCHAIN=leanprover/lean4:v4.34.1
lean --version
python -m scripts.recur_jepa.rj02c prepare
python -m scripts.recur_jepa.rj02c check && python -m scripts.recur_jepa.rj02c run
```

| Mode | Default directory under `runs/` | Work performed |
| --- | --- | --- |
| `smoke` | `rj02c-smoke` | At most 16 families and four epochs. Synthetic scores only. |
| `smoke --full-fixture` | `rj02c-full-fixture` | All five models on the full synthetic panel. |
| `prepare` | `rj02c-prepare` | Emit Lean batches and SHA-256 hashes using only Python's standard library. |
| `check` | `rj02c-check` | Replay 16 declarations from one family twice, including the composition. No fitting. |
| `run` | `rj02c-run` | Replay all 1,856 declarations twice, then train and score all five models. |

Always supply a new directory on retries, for example `--out runs/rj02c-retry`. `check` and `run` regenerate their own sources from the [config](../configs/rj02c.local.json). They ignore previous outputs. If Lean fails, inspect the batch source, `.jsonl` and `.stderr`. A version mismatch, timeout, error, incomplete receipt set, duplicate, use of sorry or nonempty axiom report stops scoring. The default timeout is 180 seconds per process. The offline tests run with `python -m unittest discover -s tests -p test_rj02c.py -v`. To include the Lean integration test, set `RJ02C_LEAN` to your executable.

## Panel and certificates

Each original has goal `A ∨ B`. The hypothesis `h` supplies one option and a second, independent hypothesis is a distractor. Each option is a five-leaf formula with mixed ∧ and ∨ nodes. Both formulas use the same three propositional variables and two natural number equalities. A truth table rejects swaps that leave the Boolean function unchanged. This is a generator check. The formal checks certify positive correspondences and specific tactic executions.

| Transformation | What changes | Correct action mapping |
| --- | --- | --- |
| `rename` | Rename propositional, numeric and witness binders | Preserve slot |
| `reorder` | Exchange two independent hypotheses | Preserve slot |
| `associate` | Rewrite both equalities using natural number addition associativity | Preserve slot |
| `commute` | Exchange the two disjuncts | Swap left and right |
| `decompose` | Replace `left` and `right` with constructor refinements through `id` | Preserve slot |
| `fold` | Wrap the options in a transparent definition | Preserve slot |
| `composition` | Apply all six together, exclusively on test families | Swap left and right |

The [generator](../scripts/recur_jepa/equivariance.py) emits one theorem per family, orientation and view. Each theorem proves both mapped subgoals equivalent under the binder correspondence and constructs the induced equivalence of the two disjunctions. It checks the tactic and exact-witness continuation for each possible witness. `change` checks the residual goal up to definitional equality. `fail_if_success` checks that the opposite choice fails with the same continuation. Another continuation could succeed. The two replays use fresh Lean processes and require a separate empty `#print axioms` report for each declaration.

The default seed 2026 selects 128 distinct ordered tree and connective patterns. Every fourth family is held out. The 96 training families provide 2,304 pairs (two orientations × two witnesses × six variants). The 32 test families provide 896 pairs, including **128 composition pairs**. Each pair shares a source with other transformations. Uncertainty is grouped by family. This is syntactic family separation, with shared logic and rewriting rules across splits.

## Models and controls

The [student](../scripts/recur_jepa/latent.py) encodes hashed token positions for the two visible disjuncts, ordered context and proposed tactics. A 256-to-48 tanh encoder feeds two linear action heads. The teacher encodes the expected residual formula for each action using the EMA encoder with decay 0.99. A shared variance floor and off-diagonal covariance penalty act on student encodings of parents and formulas. All arms have 16,896 trainable parameters, the same initialization, training-only centering, batches, 40 epochs and 720 Adam steps. Inspect `training.json` for the realized losses and update counts.

Write `P` for both views' predicted successor embeddings, `Y` for the stopped teacher targets and `T` for exchanging views and permuting slots according to the correspondence. All arms use the local loss `MSE(P,Y)`. For the four augmented arms the objective is 65% local and 35% auxiliary. The spread penalty has weight 0.2 in every arm.

| Arm | Auxiliary loss |
| --- | --- |
| `successor_only` | None. The local loss has weight 1. |
| `aligned` | `MSE(P,T(Y))` |
| `misaligned` | Same cross-view target, with the other subgoal deliberately substituted |
| `direct` | `0.5 × MSE(P,T(P))`, differentiating both sides |
| `direct_misaligned` | Same direct comparison with the incorrect slot mapping |

On `reorder`, `commute` and `decompose` the transported teacher target is identical to the local one. The direct comparison measures whether explicitly coupling the predictions helps. The direct arms were added after inspecting the initial fixture run and are exploratory. Use fresh families for confirmatory follow-up.

## Evaluation

Start with `summary.json`. `kind = fixture_only` means all verified counts are null. `kind = lean_checked` means the generated script table passed Lean before fitting. The policy picks the largest cosine between a predicted subgoal and the EMA encoding of the witness type available before acting. Margins within 1e-10 abstain. The model receives neither the mapping nor the theorem key. True successor embeddings enter the held-out diagnostics after selection.

- **Primary endpoint** — `arms.aligned.by_transform.composition.both_correct` is the fraction of pairs solved on both views. `verified_both` is the checked count out of `pairs`. The paired differences against the baseline and incorrect mapping appear in `composition_contrasts`, with percentile intervals from 2,000 family bootstrap samples. `exploratory_contrasts` holds the direct comparisons. These intervals condition on one training seed.
- **Equivariance** — `consistent` measures action agreement after applying the permutation. `margin` subtracts the opposite-subgoal cosine from matched cosine. Check these alongside correctness, feature standard deviation and covariance participation ratio. A constant representation can produce high cosine with zero margin.
- **Intervention** — Rank hidden coordinates by sensitivity to disjunction reversal on training pairs. In a held-out variant, patch the top 10% from the opposite orientation with identical witness. Compare flips against 32 equal-size random masks, only where both orientations initially succeeded. `eligible` counts directed cases. Null effects indicate no eligible cases. This tests readout dependence on hidden coordinates and does not identify a unique reasoning circuit.

`held_out.jsonl` records each decision (0, 1, or −1 for abstention), the two certificate keys and controls. Each `.npz` stores the student, teacher, heads, training centers and masks. `manifest.json` records the effective configuration, code hashes and split. `lean.json` records source hashes and checked counts in Lean modes. Retain outputs under ignored `runs/`.

The witness type is visible, so direct syntactic matching can solve these templates perfectly. This experiment measures the behavior of learned predictors in a closed choice task. Lean verifies generated equivalences and scripts. It makes no claim about learned weights, unrestricted theorem proving, recurrence or self-improvement.
