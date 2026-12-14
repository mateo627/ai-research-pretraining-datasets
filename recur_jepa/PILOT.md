# RJ-02B · First Lean replay

**The effect of predicting a successor depended on the input.** It improved tactic choice for the byte, token and tree encoders. The graph encoder favored direct training. The strongest predictive model (raw text, 351 correct) and the strongest direct model (graph, 350 correct) differed by one choice across the same 128 held-out statements and three seeds. This pilot gives no reason to prefer one of those two models overall.

## What succeeded

A choice succeeds when Lean accepts the selected opening followed by `assumption`. Each model had one attempt per statement. The counts are repeated measurements on the same statements. The delta is predictive minus direct in percentage points. The interval resamples eight held-out syntax families, keeping seeds and paired statements together.

| Input | Predictive | Direct | Delta, pp | Family bootstrap 95% | Predictive solved both in pair |
| --- | ---: | ---: | ---: | ---: | ---: |
| Raw bytes | 351/384 (91.4%) | 233/384 (60.7%) | +30.7 | +27.6 to +33.3 | 82.8% |
| State tokens | 247/384 (64.3%) | 211/384 (54.9%) | +9.4 | +0.8 to +16.4 | 37.5% |
| Expression tree | 255/384 (66.4%) | 192/384 (50.0%) | +16.4 | +8.3 to +24.7 | 40.6% |
| Dependency graph | 264/384 (68.8%) | 350/384 (91.1%) | −22.4 | −27.6 to −18.0 | 41.7% |

The paired score uses 64 pairs per seed. A constant opening solved 50% of statements and a symbolic comparison of premises solved 100%. The task rewards recognizing a match. The surface layout is regular, and graph features explicitly expose shared references. The experiment cannot tell whether a model would retain its performance under different layouts or more varied proof search.

## What the predictor learned

Successor ranking tests whether a predicted goal is closer to the actual next goal than to the other possible goal. The patch moves a prediction toward its paired statement in a subspace fitted on training data. The sham moves it by the same distance in a random subspace. The original, patched and sham columns measure how often the policy prefers the **partner’s** successful tactic. That is the wrong tactic for the original state.

| Input | Successor ranking | Original | Patched | Sham | Patch minus sham, pp |
| --- | ---: | ---: | ---: | ---: | ---: |
| Raw bytes | 84.4% | 8.6% | 59.9% | 19.2% | +40.7 |
| State tokens | 62.8% | 35.7% | 55.5% | 39.6% | +15.9 |
| Expression tree | 71.6% | 33.6% | 55.2% | 36.4% | +18.8 |
| Dependency graph | 62.2% | 31.2% | 56.8% | 37.3% | +19.5 |

These interventions changed the readout more than the shams in every view. They use the paired state at evaluation time. They do not show that the selected directions encode a general reasoning mechanism. The predictive and direct objectives also have different readouts. No recurrence, pretrained model or F02-REC checkpoint was tested.

## Reproduce the measurement

Follow the [local setup and protocol](README.md), then run from the repository root.

```sh
python -m recur_jepa.rj02b run --out runs/rj02b-replica
python -m recur_jepa.rj02b check --out runs/rj02b-replica
```

The initial measurement used code commit `06ef957ca4a51e96faae63f9dc60aa99ca02053b`, Linux x86-64, CPython 3.12.14, NumPy 2.2.6 and Lean 4.34.1. Lean reported no axioms for any of the 512 named proofs and rejected all 512 alternative openings with the fixed suffix. Each of the 24 fits used 36,728 trainable parameters and 576 updates. Seeds 17, 29 and 43 were fixed before scoring.

Two fresh executions on the same machine produced identical statements, transitions, decisions, scores and all 168 saved model arrays. Recomputing each choice from those arrays and comparing it with the Lean traces confirmed all 3,072 decision records. Floating-point outputs may differ across platforms. The panel and solver choices can be checked separately.

| Run file | SHA-256 |
| --- | --- |
| `panel.jsonl` | `c5c5b7b99c5b3d0c893f31b6b0324cd3acff3bf78e11f5359935f76f960493b8` |
| `transitions.json` | `1f513ee202c657216edaa3ed81fb2e3fe2a110178590cd9d22dd07015c5155a2` |
| `decisions.csv` | `63c79fac385b7c1bbf9a8bd91b1515062fc7c2b801b6fda47b7cbe8ae0fc4bd5` |
| `results.json` | `a8cc626a8d5cc3b28813a03b1f48524b74ee1505c32c9a251085766072c6bd75` |
