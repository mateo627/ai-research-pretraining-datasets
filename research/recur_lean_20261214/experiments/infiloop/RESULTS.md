# InfiLoop on 96 Sudoku boards in a single pass

**Between cycles 36 and 72, InfiLoop solved six more boards and lost none.** All 80 boards correct at cycle 36 stayed correct at every one of the next 36 cycles. Ten boards remained unsolved. We used one model, a sample selected by hash and depths fixed before scoring. Checkpoint 71,610 has 6,833,154 parameters. We ran it on CPU with PyTorch 2.8.0 and BF16.

| Outer cycle | Layer applications | Solved | Accuracy | 95% Wilson interval |
| ---: | ---: | ---: | ---: | ---: |
| 18 | 468 | 79/96 | 82.29% | 73.46–88.64% |
| 36 | 936 | 80/96 | 83.33% | 74.63–89.47% |
| 72 | 1,872 | 86/96 | 89.58% | 81.88–94.24% |

The gain from cycle 36 to cycle 72 was **6.25 percentage points**. Resampling the 96 pairs 20,000 times gave an interval of +2.08 to +11.46 points. This captures variation across boards. The descriptive Wilson interval for 80/80 retained solutions is 95.42–100%. All 80 cases with sufficient follow-up also stayed solved for 36 cycles after their first correct answer. This sample is small enough that a positive failure rate on other boards remains plausible.

## What the final score misses

At cycle 36 the model had correctly filled 4,893 originally empty cells. Of these, 161 (3.29%) became incorrect at least once by cycle 72. The errors touched 14 boards. At the end, 38 of those cells were still wrong. Cells on the same board share constraints, so the board is the unit of inference.

The state carried between cycles occupied 397,700 bytes per board in this environment. The count excludes weights, intermediate states and memory reserved by the allocator. The 12 batches of eight took a total of 1,014.18 CPU seconds to reach cycle 72. Wall time depends on how the machine is shared.

## Which comparisons are valid?

The [paper](https://arxiv.org/abs/2610.11570v2) reports 97.9% for a procedure that can restart on different schedules and stop when a validator accepts a board. Its fixed sweep of 24,960 layer applications corresponds to 960 outer cycles with 12 inner updates and two layers. The authors report 92.74% for that sweep and 13.6% pass@2 on ARC-AGI-2. Our calculation above covers 72 fixed cycles on Sudoku only. The paired difference within this sample is the relevant comparison.

## Reproduce the test

The [plan](PLAN.md) identifies the weights, CSV and code mirror. We verified the hashes and strict compatibility of every tensor. The repository linked in the announcement returned HTTP 404 when checked. We used mbrukman's mirror at the pinned revision. We cannot confirm that both copies were identical.

1. In an isolated directory with PyTorch CPU 2.8.0, place the weights at `model.pt`, the test data at `test.csv` and the cited revision's `sudoku` directory at `src/sudoku`. Review third-party code before use.
2. Run `python probe.py full --out out`, then `python analysis.py out`. The second command uses only the Python standard library and writes `observed.json`.
3. Compare the order in `cases.json` and the counts for each cycle. Batch hashes include CPU time, which may vary even if every score matches. The published [boards.csv](boards.csv) lets readers check the primary count without downloading the weights. It contains indices, hashes and binary outcomes for the 72 cycles. It omits puzzles and answers.

We report the last-proposal, decay, precision, restart and greater-depth comparisons separately. Changing a trained model tests its sensitivity. Isolating the effect of this memory during learning would require training the controls from scratch.
