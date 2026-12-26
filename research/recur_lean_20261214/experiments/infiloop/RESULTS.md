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

The state carried between cycles occupied 397,700 bytes per board in this environment. The count excludes weights, intermediate states and memory reserved by the allocator. The [initial 12 batches](primary.json) of eight took a total of 1,014.18 CPU seconds to reach cycle 72. The [extended measurements](observed.json) include extra cycles in the first batch and therefore have a different time total. Wall time depends on how the machine is shared.

## Does memory matter for these weights?

We repeated the 72-cycle test on the first 24 boards in the fixed hash order. All three conditions used the same weights.

| State update | Cycle 18 | Cycle 36 | Cycle 72 |
| --- | ---: | ---: | ---: |
| Learned mixture | 23/24 | 23/24 | 23/24 |
| Learned decay with content weighting disabled | 18/24 | 19/24 | 20/24 |
| Carry only the latest proposal | 0/24 | 0/24 | 0/24 |

At cycle 72 the decay-only change lost three solutions and gained none. The paired change was −12.5 percentage points with a bootstrap interval from −25 to 0 points. Bypassing both mixture operations lost 23 solutions. The model was trained with those operations. Their removal tests its sensitivity to a change at inference. Estimating the benefit of training with them needs a separately trained control.

## What happens at 24,960 layer applications?

The first eight boards had seven solutions at cycle 72. Those seven stayed solved at every cycle through 960. The eighth never became correct during that interval. Exact success stayed at 7/8 at cycles 144, 288, 480, 720 and 960. At 7/8 the Wilson interval spans 52.91% to 97.76%. These eight examples cannot establish how frequently extra depth helps across the full test set.

Switching the same eight boards from BF16 to FP32 gave identical board-level correctness at cycles 18, 36 and 72. Carried state rose from 397,700 to 596,356 bytes per board. We did not test FP32 past cycle 72.

## Which boards consumed the restart budget?

The validator checked the clues and Sudoku constraints without reading the answer key. It accepted seven boards, and all seven also matched the reference. Five finished on the first schedule. One took two attempts and one took five. The board at rank 1 exhausted all 39 schedules. It was the same board that remained incorrect at cycle 960.

| Schedule | Solved | Total layer applications | Mean per board |
| --- | ---: | ---: | ---: |
| Fixed 72 cycles | 7/8 | 14,976 | 1,872 |
| Fixed 960 cycles | 7/8 | 199,680 | 24,960 |
| Stop on validation or exhaust 39 schedules | 7/8 | 254,640 | 31,830 |

One unresolved board accounted for 251,496 applications, or 98.77% of the restart cost. The median was only 192. Report both the tail and the mean when sizing a validator budget. Interrupted runs were resumed or rerun on the same fixed inputs. The final tables count one completed trajectory or attempt per configuration and board. Counts of layer applications exclude work lost to interruptions and do not measure elapsed time.

## Which comparisons are valid?

The [paper](https://arxiv.org/abs/2610.11570v2) reports 97.9% for a procedure that can restart on different schedules and stop when a validator accepts a board. Its fixed sweep of 24,960 layer applications corresponds to 960 outer cycles with 12 inner updates and two layers. The authors report 92.74% for that sweep and 13.6% pass@2 on ARC-AGI-2. Our primary result covers 72 fixed cycles on 96 Sudoku boards. The extended and restart results cover the first eight boards. The paired difference within this sample is the relevant comparison.

## Reproduce the test

The [plan](PLAN.md) identifies the weights, CSV and code mirror. We verified the hashes and strict compatibility of every tensor. The repository linked in the announcement returned HTTP 404 when checked. We used mbrukman's mirror at the pinned revision. We cannot confirm that both copies were identical.

1. In an isolated directory with PyTorch CPU 2.8.0, place the weights at `model.pt`, the test data at `test.csv` and the cited revision's `sudoku` directory at `src/sudoku`. Review third-party code before use.
2. Run `python probe.py full last decay adaptive long fp32 --out out`, then `python analysis.py out`. To rebuild the supplementary tables, run `python contrasts.py --export out`. The second command uses only the Python standard library and writes `observed.json`.
3. Compare the order in `cases.json` and the counts for each cycle. Batch hashes include CPU time, which may vary even if every score matches. The published [boards.csv](boards.csv) lets readers check the primary count without downloading the weights. It contains indices, hashes and binary outcomes for the 72 cycles. It omits puzzles and answers.

Run `python contrasts.py` without weights to verify the paired counts, solution retention and restart costs from the [88 trajectories](trajectories.csv) and [51 attempts](attempts.csv). Ranks are zero-based. The supplementary panels overlap with the primary 96 boards.
