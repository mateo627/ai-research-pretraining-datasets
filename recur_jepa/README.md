# RECUR-JEPA · RJ-02B

[Continue to RJ-03B Adaptive Halting and RJ-03C Recurrent Stability](rj03bc/README.md)

**Does learning the next Lean proof state help choose a tactic?** This local CPU pilot compares four representations of the same problems. For each representation it compares a predictor of the next state with a model trained directly on successful tactics. F02-REC stays unchanged. The runner never downloads a checkpoint or reads the historical harvest, miniF2F, Mathlib, quarantine files or private corpora.

[Read the first Lean replay results](PILOT.md) for all four views, the intervention and reproducibility checks.

## First run

Use CPython 3.10–3.13 and a fresh virtual environment. Run from the repository root. On Windows, use `.venv\Scripts\Activate.ps1` in PowerShell for the activation step.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r recur_jepa/requirements.txt
python -m recur_jepa.rj02b smoke --out runs/rj02b-smoke
```

The smoke run tests all four inputs and both objectives with synthetic fixtures. It records `fixture_only`. Its accuracy is a software check. It supplies no proof evidence.

### Run with Lean

Install [elan](https://github.com/leanprover/elan) and the pinned Lean release. The pin lives under `recur_jepa/` and leaves the rest of the repository alone.

```sh
elan toolchain install leanprover/lean4:v4.34.1
python -m recur_jepa.rj02b run --out runs/rj02b-01
python -m recur_jepa.rj02b check --out runs/rj02b-01
```

Already have the compiler? Skip the installation and add `--lean /absolute/path/to/lean` to `run` if needed. The runner checks version 4.34.1 and commit `5045d0056413266e57c625dcd7c365b10e377c52`. It uses only the Lean distribution. Missing or incompatible Lean, a timeout, a diagnostic, a missing transition or a proof that depends on any axiom stops the run. No automatic switch to fixtures is possible. Use `--timeout 480` for a slower machine. The timeout is per compiler process, in seconds.

**Read `REPORT.md` in the run directory first.** Every new run requires a fresh directory, including after failure. `check` reads hashes and trace evidence without running Lean. To replicate, run the experiment again in another directory. A checksum does not authenticate a run from another person.

For a source-only preview with the Python standard library, use `python -m recur_jepa.rj02b prepare --out runs/rj02b-sources`. The real run regenerates the same panel from the generator. It never executes a supplied trace, edited output file or downloaded proof.

## What is held fixed

The default protocol, `RJ-02B-v1`, fixes 256 pairs, 512 distinct statements, 1,024 action transitions, 48 epochs and seeds 17, 29 and 43. That makes 24 fits. To repeat explicitly, use

```sh
python -m recur_jepa.rj02b run --pairs-per-family 8 --epochs 48 --seeds 17 29 43 --out runs/rj02b-02
```

Changing these flags creates a different run. Use separate output paths and report all changes. All arms share the split, candidates, example order, starting weights per seed, fixed steps, trainable parameter count and forward matrix sizes. Each ranks two candidates and gets one attempt per statement. Featurization, diagnostics and verification have separate costs. Equal model budgets do not imply equal wall time.

### A pair by hand

Given `h : (p0 ∧ p1) → p2`, prove `((p0 ∧ p1) → p2) ∨ ((p0 ∧ p3) → p2)`. The opening `apply Or.inl` leaves a goal matching `h` and `assumption` finishes it. Swap the two disjuncts and `apply Or.inr` works instead. In the other task, the conclusion stays fixed, two implications `lh` and `rh` offer different premises, and only the type of `h` changes.

Each pair contains one winner for each opening. The 32 families combine two nested binary connectives and two bracketings. The test split reserves both orders and bracketings of {`And`, `Or`} and {`Iff`, implication}. This leaves 24 training and eight test families. The default split has 384 training and 128 held-out states. The grammar, tactics and some subexpressions recur across families. This is a small test of recombination.

### Where proof evidence comes from

1. `panel.jsonl` freezes statements, pairing, splits and candidate order before training. No proof text, outcome, ID, pair label or split label enters the state encoder.
2. `Transitions.lean` uses [Probe.lean](rj02b/Probe.lean) to snapshot the original goal, try each opening independently and record its open successor **before** trying `assumption`. It restores the state after each probe. The enclosing example then closes separately. A fallback in that example never scores an opening.
3. A fresh Lean process runs `Replay.lean` without the probe. Each named theorem directly executes the expected winner, checks that the alternative followed by `assumption` fails, and reports its transitive axioms. Both files together contain 1,024 declarations. The parser checks exact identities, contexts, expression trees, verdicts and an empty axiom set against the generator. Both passes use the same Lean kernel.
4. After the models commit their choices, scoring looks them up in that frozen two-action table. Top-1 counts one successful opening plus the fixed suffix. A failed alternative can still be solvable with other tactics. This does not measure free-form proof generation.

## The four views

| Input | Visible to the predictor before its action |
| --- | --- |
| `raw` | Positioned UTF-8 bytes of the anonymous Lean statement |
| `tokens` | Ordered identifiers and punctuation from Lean’s pretty-printed goal with local context |
| `ast` | Named declaration roots and ordered paths through elaborated `Expr` applications, constants, local references and nondependent binders |
| `graph` | Typed expression edges, references to shared local declarations and two-hop paths between occurrences that use the same declaration |

These are fixed featurizers for a bounded grammar. Signed hashing maps each to 512 inputs. The graph uses explicit edges and shared-node paths. No graph neural network or pretrained tokenizer is required. The runner rejects collisions between complete input vectors. It cannot rule out collisions between individual hashed features.

## How prediction becomes a tactic choice

A 64-unit tanh encoder has a learned multiplicative gate for each opening and a 56-dimensional output. Adam uses a batch of 64 and a learning rate of 0.004. Each fit has 36,728 trainable parameters, 576 default updates and 36,352 dense matrix multiply-accumulates per forward example. Centering and scaling use training rows alone.

- **Predictive objective.** A common frozen target encoder embeds the observed successor subgoal and the available fact `h` in two 28-dimensional slots. It encodes the three ordered atoms, two connectives and bracketing, then applies the same fixed orthogonal rotation to both slots. The model minimizes squared prediction error. At inference, prefer the opening with the smaller squared distance between its two **predicted** slots. No observed successor or closure bit enters this choice.
- **Direct control.** The same network predicts two opposite constant vectors of matched norm for success and failure. Prefer the higher mean coordinate. The direct model gets training verdicts and no future-state target.
- **References.** A fixed opening wins half the statements. A grammar-specific symbolic rule compares the required premise with `h` directly. This deliberately easy ceiling shows why high accuracy here alone would be insufficient evidence of general theorem proving. Ties in tactic choice go to the first candidate.

The predictive objective is a limited JEPA-style probe with an explicit frozen teacher and a task-specific readout. The contrast changes the training signal and readout together. It does not isolate an effect of recurrence or justify replacing F02-REC.

### Diagnostics and uncertainty

- Successor ranking asks whether the predicted goal is closer to the observed post-action goal than to the other opening’s goal. Ties count half. It uses both actions only for evaluation.
- Pair success requires both edited states to be solved. A switch alone may be wrong in both directions.
- For each edit type, fit a rank-four subspace to the **training** differences between predicted successors of paired states. At test time, patch a prediction toward its edited partner for the same action along that subspace. Compare the rate of choosing the partner’s answer with 16 seeded sham rotations of the same coefficients. Shams preserve the dimension and norm of each patch. No outcome selects the direction. This diagnostic uses access to both states and never changes the scored top-1 policy. It measures the effect of changing this representation on this readout, without establishing mechanistic understanding.
- The top-1 contrast is predictive minus direct, in percentage points. Average paired differences over seeds within each family, then resample the eight held-out families 2,000 times. Percentile bounds are descriptive. Families share a grammar and there is only one split.

### Files and tests

`manifest.json` records settings and source hashes. `transitions.json` stores states and outcomes. Lean runs also retain both compiler logs. `results.json` gives scores by seed, family and edit. `decisions.csv` links each choice to the panel ID and distinguishes fixtures from replay. `timing.json` separates the common replay time, feature construction, training and forward calls. `models/*.npz` holds fitted arrays including training means and scales. `checksums.json` binds the files. Keep generated data under ignored `runs/`.

```sh
python -m unittest discover -s tests -p test_rj02b.py -v
RJ02B_TEST_LEAN=lean python -m unittest discover -s tests -p test_rj02b.py -v
```

The first command skips live integration. On Windows set `$env:RJ02B_TEST_LEAN = "lean"` before repeating the first command to opt in. The repository’s offline suite can run without NumPy and skips the model checks in that setting.
