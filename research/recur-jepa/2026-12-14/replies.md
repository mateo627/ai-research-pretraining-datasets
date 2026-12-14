# Two recoverable research updates

Earlier replies were unavailable as a continuous transcript. These two updates preserve the accessible answer text, with links redirected to this archive and layout normalized. They describe the state at the time of each reply. The [current implementation](../../../recur_jepa/rj03bc/README.md) includes later work.

## Reply to “update” · December 14, 2026

Mateo, I found something interesting in your archived experiments that changes what I would research next.

**Recurrent depth appears to improve first-attempt performance and provide some complementary proof-search capability. Its compute efficiency remains unproven.**

### 1. New findings from F02-REC

I reanalyzed your [Loop-EI3 scorecard](https://github.com/mateo627/ai-research-pretraining-datasets/blob/main/checkpoints_metadata/external_eval_loop_ei3_minif2f/loop_ei3_minif2f_scorecard.json), excluding the 27 problems already solvable by a fixed Lean tactic without a model.

| Attempts per depth | R=2 | R=4 | Combined |
|---|---:|---:|---:|
| 1 | 17 | **19** | 21 |
| 2 | **22** | 20 | 24 |
| 3 | **28** | 27 | 31 |
| 4 | **29** | 27 | 31 |

All counts are out of 217 problems. The combined column uses both candidate budgets.

Three discoveries stand out.

- **Every additional greedy win from R=4** was recovered by R=2 within four attempts.
- R=4 uniquely solved two problems that R=2 never solved. Both required sampling.
- Three attempts at each depth recovered the same 31 problems as four attempts each, using 25% fewer maximum candidate slots.

The difference between depths remains statistically inconclusive (*p* = 0.6875). Actual GPU costs were unavailable in these historical records.

### 2. GitHub status

| Experiment | Status |
|---|---|
| [F02-MC-01 — Matched compute](https://github.com/mateo627/ai-research-pretraining-datasets/pull/8) | Merged, CI passed |
| [RJ-02B — Structured states](https://github.com/mateo627/ai-research-pretraining-datasets/pull/6) | Open, README conflict |
| [RJ-02C — Formal equivariance](https://github.com/mateo627/ai-research-pretraining-datasets/pull/7) | Open, depends on #6 |
| Live matched-compute evaluation | Pending |

I also discovered a malformed miniF2F declaration that prevents the merged experiment from starting.

I prepared and tested a local fix that preserves all 244 benchmark cases.

- 62 tests passed, one optional test skipped.
- Full benchmark loading succeeded.
- All 12 simulated budget configurations passed.
- GPU and Lean execution remain pending.

[Download F02-MC-01-update.zip](packages/F02-MC-01-update.zip) — includes the patch, updated research report, reproducible analysis and CSV results. GitHub remains unchanged by this update.

### 3. What we should research next

I would prioritize these six experiments.

| Priority | Proposed experiment | Research question |
|---|---|---|
| 1 | F02-MC-01 | Does recurrent depth outperform additional sampling at matched compute? |
| 2 | F02-MC-02 | When should the model switch from R=2 to R=4? |
| 3 | RJ-02C | Does the representation preserve mathematical meaning under equivalent transformations? |
| 4 | RJ-03 | Can JEPA predict which proof action will produce a useful successor state? |
| 5 | RJ-04 | Can causal interventions identify the internal mechanism responsible for successful reasoning? |
| 6 | RECUR-RSI-01 | Can an improved teacher produce a stronger student than a frozen teacher under identical budgets? |

The identifiers beyond existing experiments are proposed.

### 4. The architecture I would pursue

```mermaid
flowchart TD
    A[Lean proof state] --> B[RECUR-JEPA encoder]
    B --> C[Latent successor prediction]
    C --> D[Adaptive compute controller]
    D --> E[F02-REC R=2]
    D --> F[F02-REC R=4]
    E --> G[Lean verification]
    F --> G
    G -->|Rejected| C
    G -->|Accepted| H[Verified proof memory]
    H --> I[Continual post-training]
    I --> B
    C --> J[Mechanistic interpretability]
    J --> D
```

The most interesting research question is now **whether a learned mathematical world model can predict when additional internal computation will be useful, with Lean independently verifying the outcome.**

That would connect your five research directions into one experimentally testable architecture.

- Recurrent reasoning
- Joint embedding prediction
- Adaptive compute allocation
- Mechanistic interpretability
- Verified self-improvement

**My recommendation is to run F02-MC-01 before training another checkpoint.** Your existing 1.5B model still has unanswered scientific questions that we can investigate locally without paying for additional training.

**Archive correction.** The earlier status table misidentified #7. [PR #5](https://github.com/mateo627/ai-research-pretraining-datasets/pull/5) is RJ-02C, based on #4. [PR #7](https://github.com/mateo627/ai-research-pretraining-datasets/pull/7) already implemented RJ-03 on top of #6. The second reply used the correct RJ-03 link.

## Reply to “UPDATE” · December 14, 2026

Mateo, **I found a significant failure mode in your recurrent architecture.** I also tested a potential solution without retraining the model.

### 1. More loops can destroy correct decisions

I reproduced your existing [RJ-03 experiment](https://github.com/mateo627/ai-research-pretraining-datasets/pull/7) and extended its evaluation to 32 recurrent steps.

When every problem receives the same number of loops, the joint predictor behaves surprisingly.

| Recurrent steps | Correct decisions | Accuracy |
|---:|---:|---:|
| 4 | 72/144 | 50.0% |
| 8 | 108/144 | 75.0% |
| 9 | 132/144 | 91.7% |
| 10 | 112/144 | 77.8% |
| 12 | 16/144 | 11.1% |
| 13 | 0/144 | 0.0% |
| 16 | 0/144 | 0.0% |
| 24 | 128/144 | 88.9% |

The complete reversal at step 13 reproduced across all three seeds and both FP32 and FP64.

Your original 144/144 result remains valid under its original per-problem stopping rule.

### 2. I tested adaptive early stopping

I implemented an experimental decision rule that stops when one candidate establishes a sufficiently large probability advantage.

| Test panel | Fixed 16 loops | Adaptive stopping |
|---|---:|---:|
| Original longer paths | 0/144 | 144/144 |
| New, longer paths | 0/192 | 192/192 |
| Additional alternative proofs | 576–584/1,152 | 1,152/1,152 |

I independently reproduced all **4,464 decisions and stopping times** across three seeds.

The important limitation is that the value-only model and a fixed symbolic rule also achieved perfect accuracy using this stopping criterion. We have evidence supporting adaptive computation, while JEPA's independent contribution remains unresolved.

These are synthetic CPU experiments with your six-parameter RJ-03 predictor. The 1.5B F02-REC checkpoint and live Lean verification remain untested in this extension.

### 3. Updated research priorities

| Priority | Experiment | Research question |
|---|---|---|
| 1 | F02-MC-01 | Does recurrence improve performance under matched compute? |
| 2 | RJ-03B — Adaptive halting | Can the model determine when to stop reasoning? |
| 3 | RJ-03C — Recurrent stability | Why does additional computation reverse correct decisions? |
| 4 | RJ-04 — Mechanistic interpretability | Which internal states causally control convergence? |
| 5 | RJ-05 — Verified planning | Can Lean feedback improve latent planning? |
| 6 | RECUR-RSI-01 | Can successive teachers produce increasingly capable students? |

RJ-03B onward are proposed extensions.

### 4. Deliverables

- [Interactive experiment dashboard](reports/RJ03-loop-audit.html) — change recurrent depth, training objective, seed and stopping threshold.
- [Reproducible experiment package](packages/RJ03-reproduction.zip) — Python scripts, measurements and reproduction instructions.

**GitHub status:** No new commits on main since PR #8. The previously identified loader fix remains pending. I haven't pushed these new experiments.

My strongest recommendation is to investigate **adaptive recurrent depth as a learned scaling axis**. Your experiment now gives us a concrete reason to study both how much computation a model receives and when it should stop.
