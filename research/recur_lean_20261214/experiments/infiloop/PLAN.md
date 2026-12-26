# Testing InfiLoop on Sudoku

We fixed this plan on December 15, 2026 UTC, before scoring any boards. This inference test uses a published model and a reproducible sample. Retraining, ARC and the effects of individual learned hyperparameters are outside its scope.

## Sources and units

* The [v2 paper](https://arxiv.org/abs/2610.11570v2) and [Sudoku weights](https://huggingface.co/pengxiang/InfiLoop-Sudoku/tree/4b6e8ad1f4f92e49290e73c514ff7329f79cc6b2). The weights have SHA-256 `ebcbffccb44a2dbf907454a5b2b183c12e114cc2dd0ec4aa2c44ab919394286a`.
* The [Sudoku-Extreme test split](https://huggingface.co/datasets/sapientinc/sudoku-extreme/tree/58942f96baeb572ca3127e2a9e9c70f330783d6b). The SHA-256 of `test.csv` is `a2fd52aea23d331d5b4ee723c856236e838a9fb9a70e66f4e0e0cf26c338c6a8`. Check reference answers before scoring. Publish indices and hashes without copying the dataset.
* The repository linked by the authors returned HTTP 404 when we checked. A [mirror on GitHub](https://github.com/mbrukman/InfiLoop/tree/63716a9c46723d3592c8ad4fc5819855f22aaa47/sudoku) links to the weights. Every tensor shape matched on strict loading. We use the mirror for the model implementation and measure each cycle independently. We cannot establish that the original code was identical.
* One outer cycle updates the inner state L times and the outer state once. Each block applies two layers. For S segments of H cycles, the layer count is 2 × S × H × (L + 1). In the fixed sweep, L = 12, so each cycle applies 26 layers. This count excludes connections, evaluation and output heads.

## Sample and comparisons

1. For each puzzle, hash the ASCII prefix `RECUR-InfiLoop-2610.11570-v1|` followed by the 81 cells, retaining the periods in the CSV. Use SHA-256. Keep the first zero-based row index of each distinct puzzle. Sort by hash and take the first 96. Score all selected rows without replacing failures.
2. Hold the checkpoint fixed and record all 72 outer cycles. Measure exact accuracy at cycles 18, 36 and 72 and the paired change from 36 to 72. Count boards gained, lost and retained. Among originally empty cells correct at cycle 36, measure the fraction that become incorrect at least once during the next 36 cycles. Also measure retention for 36 cycles after the first correct board whenever enough cycles remain. The two retention measures use different starting points.
3. Repeat on the first 24 boards with the same weights and budget, replacing the mixture at both connections with the latest proposal. This intervention tests a model trained with mixing. It cannot stand in for retraining TRM. Also test a mean that keeps learned decay while removing content weighting. If resources permit, evaluate a subset at another numerical precision.
4. On the first eight boards, extend the sweep to 960 cycles, or 24,960 layer applications, without restarts. Also report cycles 144 and 288. Do not choose a depth after inspecting answers. Intermediate states are correlated.
5. On those same eight boards, compare the published sequence of 39 configurations with restarts and a validator. A candidate passes only if it preserves the clues and satisfies row, column and box constraints. The validator cannot see the solution. Count the cost of every attempt. Report acceptance and exact agreement with the reference separately. Mark interrupted runs and report the actual denominator for every completed test.

Use one CPU thread in an isolated environment. Choose the faster of FP32 and BF16 by timing one cycle with L = 12 on six synthetic empty boards before looking at accuracy. Report 95% Wilson intervals for proportions. Bootstrap the change by resampling paired boards with seed 261011570. The small sample limits generalization, particularly at large depths and for rare regressions.

## Protocol history

This English translation preserves the design in the [original protocol](https://github.com/mateo627/ai-research-pretraining-datasets/blob/248f633283be4cb67759ae5e8c9c5cb68624437b/research/recur_lean_20261214/experiments/infiloop/PLAN.md). The SHA-256 of that version is `2ec8ff9838bcd47fcdf14ac6abd703c5ca1a4f39cbc54a89da277b0d6e481f33`.
