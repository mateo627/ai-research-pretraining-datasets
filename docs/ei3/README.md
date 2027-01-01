# Would you switch for 19 more correct answers?

I kept the previous scoring rule for EI3, my 1.5B-parameter Lean prover. I tried 1,891 ways to combine EI3’s answers on 2,067 development questions. On 12,428 evaluation questions, the winner corrected 840 mistakes and introduced 821. It took more model calls and improved 25 tracks, tied on four and fell behind on 25.

[Try the interactive plot](https://mateocaff.com/notes/ei3.html) · [Browse every track on GitHub](TRACKS.md) · [Inspect the paired counts](choices.csv) · [Check the arithmetic](../../scripts/check_ei3.py)

To use the report offline, save [the HTML file](index.html) with GitHub’s **Download raw file** control and open it locally. It includes all six comparisons, both splits, a keyboard-accessible plot and a CSV download. It makes no network requests when opened. Choose **Link to this view** to save a comparison, split and track. When you open a saved link, the address follows your selection so you can reload or share it.

[![Across 54 tracks, 25 improved, four tied and 25 declined. Each tile shows one net answer. Open the split comparison.](../figures/ei3.svg)](TRACKS.md#scoring-rules)

## Where the extra answers came from

| Evaluation split | Questions | Previous rule | New rule | Gained | Lost | Net |
|---|---:|---:|---:|---:|---:|---:|
| Confirm | 6,273 | 3,773 | 3,757 | 397 | 413 | −16 |
| Repeat | 6,155 | 3,694 | 3,729 | 443 | 408 | +35 |
| Both | 12,428 | 7,467 | 7,486 | 840 | 821 | +19 |

Another 1,004 decisions changed from one wrong option to another. In total, 2,665 choices changed. [Eighteen tracks](TRACKS.md#scoring-rules) went in opposite directions on the two splits. The largest decline was on BoolQ, where the new rule corrected 19 mistakes and introduced 35, a net loss of 16.

Select a track in the [GitHub tables](TRACKS.md) to open that exact comparison. The plot groups changed answers by outcome. Each mark counts one changed answer. Their positions do not identify individual questions. For instance, [college physics](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_college_physics) tied at 28 of 68 despite 20 changed answers.

The net difference was **+0.15 percentage points**. A paired 95% bootstrap interval ran from −0.49 to +0.83 points. The two-sided sign test on the 50 tracks with a change gave *p* = 1. I wanted improvement on both splits, a positive lower confidence bound, *p* below 0.05 and no track regressions. The rule met none of those criteria.

### What I held fixed

I used the same EI3 weights at native depth (R1, with no repeated layers), in BF16 on one RTX 4080 SUPER. EI3 produced every answer and every model proposal. I used Gemini Neon for independent scoring and coverage checks. There were no training steps.

The 54 tracks cover subsets of ARC, BIG-Bench Hard, BoolQ, MMLU, MMLU-Pro, OpenBookQA and SciQ. Track sizes range from 68 to 1,053. Larger tracks contribute more questions to the total. Both splits appeared in earlier experiments. The 12,428 items correspond to 12,253 distinct question-stem groups. These are repeated measurements on a local panel. They cannot establish generalization to fresh questions or a full benchmark score.

### What I changed

The previous rule (Round 58) uses one checked example from EI3. It subtracts a quarter of each label’s average development score and a further 0.125 from the demonstrated label.

For Round 60 I combined five views of the question. I tried every set of nonnegative weights in sixths summing to one, with nine levels of label adjustment, plus the previous rule. I chose the first maximum on development data, then locked it before scoring either split. The winner got 1,232 of 2,067 development questions right. It subtracts each track’s full mean development score for each label and weights three views.

| View | Weight |
|---|---:|
| One checked example | 2/6 |
| Reordered choices | 3/6 |
| Review with the first answer visible | 1/6 |

Direct answers and blind review got zero weight. I reversed the display order of two answer labels on 906 questions and rotated the choices on 10,726. I used the original decision on 796 questions where a change might disrupt the meaning or parsing. Some implicit order references may remain. The comparison measures accuracy with different inference costs.

## Does it help to show EI3 its first answer?

This was the primary feedback comparison. I gave EI3 two otherwise identical review prompts. One contained its first answer. The other contained “unknown” in the same token position. Neither included the correct answer.

| Comparison | Correct before | Correct after | Change in percentage points | 95% interval in points |
|---|---:|---:|---:|---:|
| Blind review to review with first answer | 7,091 | 7,125 | +0.27 | −0.38 to +0.91 |
| Answer once to review with first answer | 7,253 | 7,125 | −1.03 | −1.39 to −0.70 |

[Showing the answer](TRACKS.md#showing-the-first-answer) produced 34 more correct decisions than blind review. The evidence was inconclusive (*p* = 0.883 on track signs). Compared with answering once, the second pass corrected 340 errors and introduced 468.

## Can EI3 choose its own scoring rule?

I gave EI3 eight strategies per track. Every search started from the previous rule. EI3 proposed three distinct alternatives, each time seeing either the development scores so far or equally long placeholders. The controller masked previously tried actions and kept the first rule with the best development count. It never showed EI3 the evaluation results.

| Alternatives tried | Scores visible | Scores hidden | Random order |
|---|---:|---:|---:|
| One | 7,461.81 | 7,469.38 | 7,461.00 |
| Two | 7,451.19 | 7,455.63 | 7,447.56 |
| Three | 7,442.81 | 7,443.38 | 7,434.44 |

Each value is the mean number correct out of 12,428 across 16 shuffled menus. The 54 tracks give 864 paired search paths. Their questions are reused. Showing the scores changed the final strategy on 23 paths. After three proposals the mean difference was −0.56 answers compared with hidden scores. Keeping the previous rule scored 7,467. Selecting from all eight by development score gave 7,400.

A subsequent check required stronger evidence before switching. No alternative met that threshold in any track, even with all eight options available. The check behaved exactly like always retaining the previous rule. Its ability to recognize a true gain remains unknown. This experiment tests a bounded choice among existing rules. It provides no evidence of recursive self-improvement.

## Recount the published results

Run from the repository root with Python 3.10 or later. Only the standard library is required.

```sh
python scripts/check_ei3.py
python scripts/check_ei3.py --json
```

The [checker](../../scripts/check_ei3.py) verifies the two CSV digests after normalizing line endings. It checks the offline page’s embedded data and the [GitHub tables](TRACKS.md). It recomputes the six paired contrasts, split scores, track signs, bootstrap intervals and search means. It operates on aggregates. It cannot regenerate model predictions or verify the original answer keys.

To rebuild the GitHub tables from the verified aggregates, run `python scripts/check_ei3.py --write-tables`. The [table generator](../../scripts/ei3_tables.py) highlights tracks where the net change has opposite signs on the two splits.

In the paired counts, `control` names the starting method and `candidate` names the alternative. `prior` and `selected` are the previous and new rules. `direct` answers once and `rotated` changes the option order. `blind` hides the first choice during review and `revision` shows it. A track ID ending in `1000` does not indicate how many questions reached evaluation. For example, BoolQ contributes 710.

- [choices.csv](choices.csv) has one row per track, split and comparison. The four disjoint outcomes are correct under both rules (`kept`), newly correct (`gained`), newly incorrect (`lost`) and wrong under both (`missed`). The `changed_wrong` column is a subset of `missed`. Never add it to the denominator. Each comparison reuses the same questions.
- [search.csv](search.csv) sums 16 menu orders per track, split and step. To recover the table, sum each strategy across both splits and all tracks at one step, then divide by 16. The `exhaustive` column is a separate reference repeated for each step.
- The [script](../../scripts/check_ei3.py) draws 54 tracks with replacement 10,000 times per comparison using Python’s `Random(60000)`, sorted track IDs and ranks 250 and 9,750. It computes the pooled change within each draw. The sign test gives each track one vote and excludes ties. The intervals are descriptive and unadjusted for multiple comparisons.

The source decision ledger had SHA-256 `ddd5809baf437511111dcf5b1b83c3bbf263cfa7bd2ec7652dc5f7ee4760d274`. The search ledger had SHA-256 `9c68132287b20673027aad7cd9d7fb46ac35459396114b97609fbb31bea6982e`. These fingerprints identify the original local inputs. This release contains only their aggregates.

[Return to the lab](../../README.md) · [Compare the earlier training iterations](../RECUR_RSI_FEEDBACK.md) · [Audit the Lean sampler](../SAMPLER_AUDIT.md)
