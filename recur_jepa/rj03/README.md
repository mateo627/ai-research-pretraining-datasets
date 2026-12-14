# RJ-03 · Choosing a short proof over several steps

[Continue to RJ-03B Adaptive Halting and RJ-03C Recurrent Stability](../rj03bc/README.md)

Can a model still choose the cheaper opening when both branches are provable, the
decisive implication is several steps away, and the test proofs are longer?
Does predicting future proof goals add anything to a value objective with the same
transition and readout?

This is a small CPU experiment. The predictor has six learned scalars. It does
not load F02-REC, use the 1.5B checkpoint or require training data downloads.
The [pilot](PILOT.md) reports the first three-seed run and its limitations.

## Run locally

Use a checkout of this branch from the repository root with Python 3.12.
Use a fresh output path for each new run. All paths below are under the
repository's ignored `runs` folder.

```sh
python -m venv .venv
# Activate in bash
source .venv/bin/activate
# On Windows PowerShell use .\.venv\Scripts\Activate.ps1 instead
python -m pip install -r recur_jepa/requirements.txt
python -m recur_jepa.rj03 smoke --out runs/rj03-quick
python -m recur_jepa.rj03 smoke --full-fixture --out runs/rj03-full
python -m recur_jepa.rj03 check --refit --out runs/rj03-full
```

The quick check uses eight updates per stage and one seed. The full fixture
uses 60 updates per stage for each of 17, 29 and 43. Both use the Python
proof grammar. Only `run` invokes Lean.

### Replay every script in Lean

With elan installed, install the toolchain pinned in the parent directory.
The runner can also use a local binary via `--lean PATH`.

```sh
elan toolchain install leanprover/lean4:v4.34.1
python -m recur_jepa.rj03 run --out runs/rj03-lean
python -m recur_jepa.rj03 check --refit --out runs/rj03-lean
```

The default timeout is 300 seconds per compiler invocation. Increase it
with `--timeout 900` if necessary. Missing Lean, a version or commit mismatch,
diagnostics, missing or duplicate declarations, or unexpected axiom reports stop
the run before fitting. Inspect `Paths.lean` and any compiler logs in the run
directory. Retry in a new directory.

To generate the statements and Lean source using only the Python standard library,
run `python -m recur_jepa.rj03 prepare --out runs/rj03-sources`.
For the tests, run `python -m unittest discover -s tests -p test_rj03.py -v`.
Set the environment variable `RJ03_TEST_LEAN` to the Lean executable to include
live replay in that suite.

## What counts as a success

Each statement gives a fact, directed implications between 24 propositional atoms
and a goal of the form `A ∨ B`. A path costs one opening (`apply Or.inl` or
`apply Or.inr`), one `apply` per directed implication and one closing
`assumption`. The inserted `change` checks assert the expected open goals and
are excluded from cost. Only one path fits the budget. Unlimited Lean tactics
would change this problem.

For example, with paths of lengths four and six from the given fact, both
openings lead to proofs. A six-command budget admits only the four-edge path.
Swapping two internal edges reverses the optimal choice while preserving the goal,
fact, budget and final incoming implications. The model sees the graph and the two
options. The budget sets the number of recurrent applications. Family, switch,
renaming and oracle labels are excluded from the model inputs.

| Split | Families | Statements | Length of shortest path in edges | Use |
|---|---:|---:|---|---|
| Early | 8 | 64 | 4–5 | First fit |
| Later | 8 | 64 | 6–7 | Second fit or selection |
| Retention | 4 | 32 | 4–5 | Held-out gap of three at familiar depths |
| Transfer | 18 | 144 | 8–10 | Longer optimal paths |
| Fork | 8 | 128 | 6–9 | Two decisions, four paths |
| Total | 46 | 432 | | 1,120 generated scripts |

The first four splits use two renamings with shuffled rules, two internal
wirings and two option orders per family. Forks add a second rewiring that
exchanges the cost of the two incoming rules after the opening. Their four path
lengths are consecutive. The policy commits to an opening, computes the two
predecessor goals in rule order, subtracts one command from the budget, then
runs the same predictor again. The rest of each continuation is deterministic.
A separate forward breadth-first traversal checks the minimum costs against
backward script generation. All scripts are generated before evaluation. The
model selects a path, and never writes a free-form proof.

## What is learned

For every ordered node pair, a shared linear score combines six binary features
for staying, following an implication backwards or forwards, moving to the fact,
remaining there, and following a backward edge to the fact. All node pairs,
including disconnected pairs, compete in a row-wise softmax. Starting at each
option, the distribution evolves by repeated multiplication by this transition.
The opening with more probability mass at the fact after `budget - 2` steps
wins. Differences at most 1e-8 in magnitude break to the first option. This
readout is a proxy for feasibility. The learned transition can leave the fact.

The target path keeps the fact fixed after arrival. Training unrolls nine steps
and backpropagates through every use of the shared weights. The latent target
is a fixed random unit vector in 12 dimensions for the actual goal at each step.
This design isolates prediction with a fixed target encoder. It does not train a
general-purpose JEPA encoder. The value target is whether the path has already
reached the fact. All arms share the same inference score.

| Arm | Change |
|---|---|
| Joint | Equal weights on squared latent distance and squared arrival error |
| Value | Only the arrival objective |
| Latent | Only the goal embedding objective |
| Mismatch | Use the other opening's embedding at each step and keep the correct value target |
| Static | Refit the joint loss while restarting from the original goal at every step |
| Reset | Restart each step after fitting, using the exact joint weights |
| Rule | Hand-set weights of six on predecessor and staying at the fact, zero elsewhere |
| Random | Initial weights before any training |

The first fit uses both openings of every early case. Each second fit starts
from the corresponding first checkpoint and resets Adam. **Continue** uses both
paths on later cases. **Repeat** reuses the early cases for the same number of
updates. For **self** and **left**, the first joint model and an always-left
policy each make one choice on each later statement. Keep only in-budget choices
and take the same count from both pools in input-hash order. Train on those
single trajectories. This matches sample count and update count. The selected
examples can differ. This is one offline selection round on a fixed corpus.

## Read the outputs

- `REPORT.md` summarizes results across seeds. `results.json` contains per-seed scores, family counts, paired interventions and the capped depth sweep.
- `decisions.csv` records choices, scores for both options, any second decision, selected cost and success. Join on `key` with `panel.jsonl` and `paths.json`.
- `models.json` contains weights and training details, including selected input keys and slots. `manifest.json` identifies the protocol, runtime, source hashes and evidence type.
- `check` validates checksums, regenerates inputs and scripts, checks stored evidence and recomputes scores. Add `--refit` to reproduce the model parameters and training histories exactly in the original environment. Neither mode launches a compiler. For independent formal replay, use a fresh `run`.

**All views** counts a family only when every variant succeeds. **Future goals**
decodes each forecast by dot product against the fixed target vectors through
the allowed horizon, for both openings. Forks have multiple possible futures,
so this metric is omitted. **Brier** compares the opening scores with whether a
fitting continuation exists. Scores can rank the branches correctly while
being poorly calibrated. **Excess commands** averages the selected cost minus
the budget. Seeds reuse the same families. Variants and repeated evaluations
are dependent observations.

Lean can check the generated proof terms, the stated intermediate goals and
their axiom reports. The generator, optimality calculation, learned mechanism,
equivariance under all possible transformations and generalization claims
are outside that guarantee.
