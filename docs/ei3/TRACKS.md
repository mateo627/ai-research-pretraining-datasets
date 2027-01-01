# EI3 results by track

The new rule scored 19 more correct answers overall. The net change was −16 on Confirm and +35 on Repeat. I kept the previous rule. The two splits come from earlier runs, and each comparison reuses the same 12,428 questions.

[Study and methods](README.md) · [Paired counts](choices.csv) · [Offline HTML file](index.html) · [Python checker](../../scripts/check_ei3.py)

## Six comparisons

Select a comparison to see all 54 tracks. Each number shows how many more or fewer answers EI3 got right after the change. Confirm has 6,273 questions and Repeat has 6,155.

In blind review, EI3 sees the question again with its first answer hidden. In the other review, EI3 can see its first choice. Neither prompt reveals the correct answer.

BBH stands for BIG-Bench Hard. The [CSV guide](README.md#recount-the-published-results) explains the method names and how to count questions per track.

| Change | Confirm | Repeat | Net |
|---|---:|---:|---:|
| [Previous rule to new rule](#scoring-rules) | −16 | +35 | **+19** |
| [Blind review to review with the first answer](#showing-the-first-answer) | +5 | +29 | **+34** |
| [One pass to review with the first answer](#review-after-answering) | −69 | −59 | **−128** |
| [One pass to blind review](#blind-review) | −74 | −88 | **−162** |
| [Original options to reordered options](#option-order) | −107 | −43 | **−150** |
| [One pass to new rule](#new-rule-against-one-answer) | +82 | +151 | **+233** |

## Scoring rules

**Previous rule** (7,467 correct) to **new rule** (7,486 correct). EI3 corrected 840 mistakes and lost 821 correct answers.

Across the two splits, 18 tracks gained on one and lost on the other. A bold track name marks each reversal.

| Track | Confirm | Repeat | Net |
|---|---:|---:|---:|
| ARC Challenge | +5 | +4 | +9 |
| BBH / Boolean expressions | +5 | +5 | +10 |
| BBH / Logical deduction (5 objects) | −5 | 0 | −5 |
| **BBH / Tracking shuffled objects (5 objects)** | −3 | +1 | −2 |
| BoolQ | −11 | −5 | −16 |
| MMLU / Abstract algebra | +2 | +4 | +6 |
| **MMLU / Anatomy** | −3 | +2 | −1 |
| MMLU / Astronomy | 0 | −2 | −2 |
| **MMLU / Business ethics** | +3 | −1 | +2 |
| MMLU / College computer science | −4 | 0 | −4 |
| MMLU / College mathematics | 0 | −3 | −3 |
| **MMLU / College physics** | −1 | +1 | 0 |
| MMLU / Conceptual physics | +1 | +1 | +2 |
| MMLU / Econometrics | +1 | +2 | +3 |
| MMLU / Electrical engineering | −1 | 0 | −1 |
| **MMLU / Elementary mathematics** | +1 | −3 | −2 |
| MMLU / Formal logic | −2 | −1 | −3 |
| **MMLU / Global facts** | +3 | −2 | +1 |
| **MMLU / High school computer science** | −2 | +2 | 0 |
| MMLU / High school European history | −1 | −1 | −2 |
| **MMLU / High school geography** | +3 | −1 | +2 |
| MMLU / High school government and politics | +5 | +4 | +9 |
| MMLU / High school macroeconomics | −10 | −3 | −13 |
| MMLU / High school mathematics | +3 | +4 | +7 |
| **MMLU / High school microeconomics** | +1 | −5 | −4 |
| MMLU / High school physics | −2 | 0 | −2 |
| MMLU / High school psychology | −1 | 0 | −1 |
| MMLU / High school statistics | 0 | +7 | +7 |
| **MMLU / High school US history** | −1 | +3 | +2 |
| **MMLU / High school world history** | −1 | +1 | 0 |
| MMLU / Human aging | +1 | +1 | +2 |
| MMLU / Human sexuality | −2 | −4 | −6 |
| MMLU / International law | −4 | −3 | −7 |
| MMLU / Jurisprudence | −2 | −2 | −4 |
| **MMLU / Logical fallacies** | −1 | +3 | +2 |
| MMLU / Machine learning | 0 | +9 | +9 |
| MMLU / Management | −2 | −2 | −4 |
| MMLU / Marketing | −2 | 0 | −2 |
| MMLU / Miscellaneous | +4 | +6 | +10 |
| MMLU / Moral disputes | 0 | −8 | −8 |
| MMLU / Moral scenarios | +2 | +5 | +7 |
| **MMLU / Nutrition** | −1 | +6 | +5 |
| **MMLU / Philosophy** | +2 | −1 | +1 |
| MMLU / Prehistory | +4 | 0 | +4 |
| MMLU / Professional accounting | +2 | +5 | +7 |
| **MMLU / Professional law** | −7 | +2 | −5 |
| **MMLU / Professional psychology** | −7 | +3 | −4 |
| MMLU / Public relations | +3 | +1 | +4 |
| **MMLU / Sociology** | −2 | +1 | −1 |
| MMLU / US foreign policy | +1 | 0 | +1 |
| **MMLU / World religions** | +1 | −1 | 0 |
| MMLU-Pro / STEM | −2 | −6 | −8 |
| OpenBookQA | +4 | +5 | +9 |
| SciQ | +7 | +1 | +8 |

[Back to the six comparisons](#six-comparisons)

## Showing the first answer

**Blind review** (7,091 correct) to **review with the first answer** (7,125 correct). EI3 corrected 442 mistakes and lost 408 correct answers.

Across the two splits, 20 tracks gained on one and lost on the other. A bold track name marks each reversal.

<details>
<summary>Show all 54 tracks for showing the first answer</summary>

| Track | Confirm | Repeat | Net |
|---|---:|---:|---:|
| **ARC Challenge** | −2 | +1 | −1 |
| BBH / Boolean expressions | +12 | +5 | +17 |
| BBH / Logical deduction (5 objects) | 0 | 0 | 0 |
| BBH / Tracking shuffled objects (5 objects) | 0 | 0 | 0 |
| BoolQ | −13 | −7 | −20 |
| MMLU / Abstract algebra | −2 | 0 | −2 |
| **MMLU / Anatomy** | −1 | +2 | +1 |
| MMLU / Astronomy | 0 | +3 | +3 |
| **MMLU / Business ethics** | +2 | −1 | +1 |
| MMLU / College computer science | +1 | +1 | +2 |
| MMLU / College mathematics | −1 | −1 | −2 |
| MMLU / College physics | −2 | −1 | −3 |
| MMLU / Conceptual physics | −1 | −5 | −6 |
| MMLU / Econometrics | 0 | −2 | −2 |
| **MMLU / Electrical engineering** | +3 | −1 | +2 |
| **MMLU / Elementary mathematics** | −3 | +1 | −2 |
| MMLU / Formal logic | −1 | −1 | −2 |
| MMLU / Global facts | +2 | 0 | +2 |
| **MMLU / High school computer science** | +1 | −3 | −2 |
| MMLU / High school European history | +2 | +1 | +3 |
| MMLU / High school geography | 0 | +2 | +2 |
| MMLU / High school government and politics | +1 | +3 | +4 |
| **MMLU / High school macroeconomics** | −2 | +3 | +1 |
| **MMLU / High school mathematics** | +2 | −2 | 0 |
| MMLU / High school microeconomics | +2 | +2 | +4 |
| MMLU / High school physics | +5 | 0 | +5 |
| **MMLU / High school psychology** | −3 | +1 | −2 |
| **MMLU / High school statistics** | +7 | −4 | +3 |
| MMLU / High school US history | +2 | +1 | +3 |
| MMLU / High school world history | −3 | −4 | −7 |
| **MMLU / Human aging** | −1 | +1 | 0 |
| **MMLU / Human sexuality** | −2 | +1 | −1 |
| MMLU / International law | 0 | +2 | +2 |
| **MMLU / Jurisprudence** | −1 | +1 | 0 |
| MMLU / Logical fallacies | +1 | 0 | +1 |
| **MMLU / Machine learning** | −2 | +1 | −1 |
| **MMLU / Management** | +1 | −1 | 0 |
| **MMLU / Marketing** | −2 | +1 | −1 |
| MMLU / Miscellaneous | +7 | +4 | +11 |
| MMLU / Moral disputes | −2 | −7 | −9 |
| MMLU / Moral scenarios | 0 | 0 | 0 |
| MMLU / Nutrition | +1 | 0 | +1 |
| MMLU / Philosophy | −1 | −1 | −2 |
| **MMLU / Prehistory** | −3 | +1 | −2 |
| **MMLU / Professional accounting** | −3 | +5 | +2 |
| MMLU / Professional law | +8 | +12 | +20 |
| MMLU / Professional psychology | −4 | −2 | −6 |
| MMLU / Public relations | −1 | 0 | −1 |
| MMLU / Sociology | 0 | −2 | −2 |
| MMLU / US foreign policy | 0 | −1 | −1 |
| **MMLU / World religions** | +2 | −2 | 0 |
| **MMLU-Pro / STEM** | −7 | +10 | +3 |
| OpenBookQA | +6 | +6 | +12 |
| SciQ | 0 | +6 | +6 |

</details>

[Back to the six comparisons](#six-comparisons)

## Review after answering

**One pass** (7,253 correct) to **review with the first answer** (7,125 correct). EI3 corrected 340 mistakes and lost 468 correct answers.

Across the two splits, 10 tracks gained on one and lost on the other. A bold track name marks each reversal.

<details>
<summary>Show all 54 tracks for review after answering</summary>

| Track | Confirm | Repeat | Net |
|---|---:|---:|---:|
| ARC Challenge | −8 | −5 | −13 |
| BBH / Boolean expressions | +2 | 0 | +2 |
| BBH / Logical deduction (5 objects) | 0 | 0 | 0 |
| BBH / Tracking shuffled objects (5 objects) | 0 | 0 | 0 |
| BoolQ | −1 | −1 | −2 |
| MMLU / Abstract algebra | −1 | −1 | −2 |
| **MMLU / Anatomy** | −1 | +1 | 0 |
| MMLU / Astronomy | 0 | −1 | −1 |
| MMLU / Business ethics | 0 | −2 | −2 |
| MMLU / College computer science | 0 | 0 | 0 |
| **MMLU / College mathematics** | +3 | −2 | +1 |
| MMLU / College physics | 0 | +2 | +2 |
| MMLU / Conceptual physics | +1 | +1 | +2 |
| **MMLU / Econometrics** | +1 | −1 | 0 |
| MMLU / Electrical engineering | 0 | −3 | −3 |
| MMLU / Elementary mathematics | 0 | 0 | 0 |
| MMLU / Formal logic | −1 | 0 | −1 |
| **MMLU / Global facts** | +1 | −2 | −1 |
| MMLU / High school computer science | 0 | 0 | 0 |
| MMLU / High school European history | −1 | 0 | −1 |
| MMLU / High school geography | +1 | 0 | +1 |
| **MMLU / High school government and politics** | −2 | +1 | −1 |
| **MMLU / High school macroeconomics** | −4 | +2 | −2 |
| MMLU / High school mathematics | −1 | −5 | −6 |
| MMLU / High school microeconomics | 0 | 0 | 0 |
| MMLU / High school physics | −1 | −3 | −4 |
| MMLU / High school psychology | −6 | −6 | −12 |
| MMLU / High school statistics | −2 | −1 | −3 |
| MMLU / High school US history | +1 | 0 | +1 |
| MMLU / High school world history | 0 | −1 | −1 |
| **MMLU / Human aging** | −2 | +2 | 0 |
| MMLU / Human sexuality | 0 | −2 | −2 |
| MMLU / International law | 0 | −1 | −1 |
| MMLU / Jurisprudence | 0 | −1 | −1 |
| MMLU / Logical fallacies | −1 | 0 | −1 |
| MMLU / Machine learning | −4 | −1 | −5 |
| MMLU / Management | 0 | 0 | 0 |
| MMLU / Marketing | −2 | −6 | −8 |
| MMLU / Miscellaneous | −5 | 0 | −5 |
| MMLU / Moral disputes | −4 | −3 | −7 |
| MMLU / Moral scenarios | 0 | −1 | −1 |
| MMLU / Nutrition | 0 | −1 | −1 |
| MMLU / Philosophy | −5 | −3 | −8 |
| MMLU / Prehistory | −2 | −1 | −3 |
| **MMLU / Professional accounting** | −3 | +1 | −2 |
| MMLU / Professional law | −4 | −4 | −8 |
| MMLU / Professional psychology | −6 | −2 | −8 |
| MMLU / Public relations | 0 | −1 | −1 |
| **MMLU / Sociology** | +1 | −2 | −1 |
| MMLU / US foreign policy | 0 | −1 | −1 |
| **MMLU / World religions** | +1 | −1 | 0 |
| MMLU-Pro / STEM | 0 | 0 | 0 |
| OpenBookQA | −7 | 0 | −7 |
| SciQ | −7 | −4 | −11 |

</details>

[Back to the six comparisons](#six-comparisons)

## Blind review

**One pass** (7,253 correct) to **blind review** (7,091 correct). EI3 corrected 466 mistakes and lost 628 correct answers.

Across the two splits, 15 tracks gained on one and lost on the other. A bold track name marks each reversal.

<details>
<summary>Show all 54 tracks for blind review</summary>

| Track | Confirm | Repeat | Net |
|---|---:|---:|---:|
| ARC Challenge | −6 | −6 | −12 |
| BBH / Boolean expressions | −10 | −5 | −15 |
| BBH / Logical deduction (5 objects) | 0 | 0 | 0 |
| BBH / Tracking shuffled objects (5 objects) | 0 | 0 | 0 |
| BoolQ | +12 | +6 | +18 |
| **MMLU / Abstract algebra** | +1 | −1 | 0 |
| MMLU / Anatomy | 0 | −1 | −1 |
| MMLU / Astronomy | 0 | −4 | −4 |
| MMLU / Business ethics | −2 | −1 | −3 |
| MMLU / College computer science | −1 | −1 | −2 |
| **MMLU / College mathematics** | +4 | −1 | +3 |
| MMLU / College physics | +2 | +3 | +5 |
| MMLU / Conceptual physics | +2 | +6 | +8 |
| MMLU / Econometrics | +1 | +1 | +2 |
| MMLU / Electrical engineering | −3 | −2 | −5 |
| **MMLU / Elementary mathematics** | +3 | −1 | +2 |
| MMLU / Formal logic | 0 | +1 | +1 |
| MMLU / Global facts | −1 | −2 | −3 |
| **MMLU / High school computer science** | −1 | +3 | +2 |
| MMLU / High school European history | −3 | −1 | −4 |
| **MMLU / High school geography** | +1 | −2 | −1 |
| MMLU / High school government and politics | −3 | −2 | −5 |
| MMLU / High school macroeconomics | −2 | −1 | −3 |
| MMLU / High school mathematics | −3 | −3 | −6 |
| MMLU / High school microeconomics | −2 | −2 | −4 |
| MMLU / High school physics | −6 | −3 | −9 |
| MMLU / High school psychology | −3 | −7 | −10 |
| **MMLU / High school statistics** | −9 | +3 | −6 |
| MMLU / High school US history | −1 | −1 | −2 |
| MMLU / High school world history | +3 | +3 | +6 |
| **MMLU / Human aging** | −1 | +1 | 0 |
| **MMLU / Human sexuality** | +2 | −3 | −1 |
| MMLU / International law | 0 | −3 | −3 |
| **MMLU / Jurisprudence** | +1 | −2 | −1 |
| MMLU / Logical fallacies | −2 | 0 | −2 |
| MMLU / Machine learning | −2 | −2 | −4 |
| **MMLU / Management** | −1 | +1 | 0 |
| MMLU / Marketing | 0 | −7 | −7 |
| MMLU / Miscellaneous | −12 | −4 | −16 |
| **MMLU / Moral disputes** | −2 | +4 | +2 |
| MMLU / Moral scenarios | 0 | −1 | −1 |
| MMLU / Nutrition | −1 | −1 | −2 |
| MMLU / Philosophy | −4 | −2 | −6 |
| **MMLU / Prehistory** | +1 | −2 | −1 |
| MMLU / Professional accounting | 0 | −4 | −4 |
| MMLU / Professional law | −12 | −16 | −28 |
| MMLU / Professional psychology | −2 | 0 | −2 |
| **MMLU / Public relations** | +1 | −1 | 0 |
| MMLU / Sociology | +1 | 0 | +1 |
| MMLU / US foreign policy | 0 | 0 | 0 |
| **MMLU / World religions** | −1 | +1 | 0 |
| **MMLU-Pro / STEM** | +7 | −10 | −3 |
| OpenBookQA | −13 | −6 | −19 |
| SciQ | −7 | −10 | −17 |

</details>

[Back to the six comparisons](#six-comparisons)

## Option order

**Original options** (7,253 correct) to **reordered options** (7,103 correct). EI3 corrected 1,278 mistakes and lost 1,428 correct answers.

Across the two splits, 21 tracks gained on one and lost on the other. A bold track name marks each reversal.

<details>
<summary>Show all 54 tracks for option order</summary>

| Track | Confirm | Repeat | Net |
|---|---:|---:|---:|
| ARC Challenge | −2 | −9 | −11 |
| BBH / Boolean expressions | −3 | −2 | −5 |
| **BBH / Logical deduction (5 objects)** | −2 | +6 | +4 |
| **BBH / Tracking shuffled objects (5 objects)** | +4 | −1 | +3 |
| **BoolQ** | −12 | +5 | −7 |
| **MMLU / Abstract algebra** | −5 | +6 | +1 |
| MMLU / Anatomy | −3 | −3 | −6 |
| MMLU / Astronomy | −1 | −2 | −3 |
| MMLU / Business ethics | +1 | +3 | +4 |
| MMLU / College computer science | +1 | +2 | +3 |
| MMLU / College mathematics | −2 | −2 | −4 |
| MMLU / College physics | +2 | +4 | +6 |
| MMLU / Conceptual physics | −6 | −2 | −8 |
| **MMLU / Econometrics** | −1 | +4 | +3 |
| **MMLU / Electrical engineering** | −1 | +5 | +4 |
| **MMLU / Elementary mathematics** | −9 | +2 | −7 |
| MMLU / Formal logic | +5 | +4 | +9 |
| **MMLU / Global facts** | +6 | −4 | +2 |
| **MMLU / High school computer science** | −1 | +2 | +1 |
| **MMLU / High school European history** | −1 | +1 | 0 |
| MMLU / High school geography | +3 | +2 | +5 |
| **MMLU / High school government and politics** | +2 | −2 | 0 |
| MMLU / High school macroeconomics | −10 | −13 | −23 |
| MMLU / High school mathematics | −16 | −9 | −25 |
| MMLU / High school microeconomics | −1 | −4 | −5 |
| MMLU / High school physics | −4 | −2 | −6 |
| MMLU / High school psychology | −4 | −2 | −6 |
| **MMLU / High school statistics** | −10 | +6 | −4 |
| MMLU / High school US history | +3 | 0 | +3 |
| MMLU / High school world history | +1 | +4 | +5 |
| **MMLU / Human aging** | −7 | +5 | −2 |
| **MMLU / Human sexuality** | +1 | −3 | −2 |
| MMLU / International law | 0 | −6 | −6 |
| MMLU / Jurisprudence | −2 | −2 | −4 |
| MMLU / Logical fallacies | −2 | 0 | −2 |
| **MMLU / Machine learning** | −5 | +7 | +2 |
| MMLU / Management | 0 | −2 | −2 |
| MMLU / Marketing | +2 | +2 | +4 |
| **MMLU / Miscellaneous** | +1 | −4 | −3 |
| MMLU / Moral disputes | −3 | −1 | −4 |
| MMLU / Moral scenarios | −2 | −3 | −5 |
| MMLU / Nutrition | −4 | −3 | −7 |
| MMLU / Philosophy | −4 | −10 | −14 |
| MMLU / Prehistory | +4 | +4 | +8 |
| **MMLU / Professional accounting** | −4 | +2 | −2 |
| MMLU / Professional law | −8 | −11 | −19 |
| **MMLU / Professional psychology** | −9 | +1 | −8 |
| **MMLU / Public relations** | −2 | +1 | −1 |
| MMLU / Sociology | 0 | −1 | −1 |
| **MMLU / US foreign policy** | +1 | −2 | −1 |
| **MMLU / World religions** | +2 | −3 | −1 |
| MMLU-Pro / STEM | −5 | −13 | −18 |
| OpenBookQA | +7 | +2 | +9 |
| SciQ | −2 | −2 | −4 |

</details>

[Back to the six comparisons](#six-comparisons)

## New rule against one answer

**One pass** (7,253 correct) to **new rule** (7,486 correct). EI3 corrected 1,126 mistakes and lost 893 correct answers.

Across the two splits, 16 tracks gained on one and lost on the other. A bold track name marks each reversal.

<details>
<summary>Show all 54 tracks for new rule against one answer</summary>

| Track | Confirm | Repeat | Net |
|---|---:|---:|---:|
| ARC Challenge | +6 | 0 | +6 |
| BBH / Boolean expressions | +18 | +10 | +28 |
| **BBH / Logical deduction (5 objects)** | −2 | +17 | +15 |
| BBH / Tracking shuffled objects (5 objects) | −1 | −2 | −3 |
| BoolQ | +15 | +28 | +43 |
| MMLU / Abstract algebra | +2 | +3 | +5 |
| MMLU / Anatomy | 0 | 0 | 0 |
| MMLU / Astronomy | +6 | 0 | +6 |
| MMLU / Business ethics | +2 | +2 | +4 |
| **MMLU / College computer science** | −1 | +3 | +2 |
| MMLU / College mathematics | 0 | −1 | −1 |
| MMLU / College physics | 0 | +3 | +3 |
| **MMLU / Conceptual physics** | −1 | +5 | +4 |
| MMLU / Econometrics | +2 | +3 | +5 |
| MMLU / Electrical engineering | 0 | +4 | +4 |
| MMLU / Elementary mathematics | +2 | +10 | +12 |
| **MMLU / Formal logic** | −1 | +3 | +2 |
| **MMLU / Global facts** | +3 | −4 | −1 |
| **MMLU / High school computer science** | −3 | +1 | −2 |
| MMLU / High school European history | −2 | 0 | −2 |
| MMLU / High school geography | +3 | +1 | +4 |
| MMLU / High school government and politics | +5 | +4 | +9 |
| MMLU / High school macroeconomics | −10 | −8 | −18 |
| **MMLU / High school mathematics** | −2 | +7 | +5 |
| **MMLU / High school microeconomics** | +3 | −2 | +1 |
| MMLU / High school physics | −3 | −1 | −4 |
| MMLU / High school psychology | −4 | −3 | −7 |
| MMLU / High school statistics | +4 | +11 | +15 |
| **MMLU / High school US history** | +2 | −1 | +1 |
| MMLU / High school world history | 0 | +5 | +5 |
| **MMLU / Human aging** | −2 | +2 | 0 |
| **MMLU / Human sexuality** | +2 | −4 | −2 |
| MMLU / International law | −5 | −6 | −11 |
| MMLU / Jurisprudence | −3 | −4 | −7 |
| **MMLU / Logical fallacies** | −1 | +2 | +1 |
| **MMLU / Machine learning** | −7 | +9 | +2 |
| MMLU / Management | −2 | −2 | −4 |
| MMLU / Marketing | −2 | −3 | −5 |
| **MMLU / Miscellaneous** | −2 | +2 | 0 |
| MMLU / Moral disputes | 0 | −5 | −5 |
| MMLU / Moral scenarios | +27 | +24 | +51 |
| MMLU / Nutrition | −1 | 0 | −1 |
| MMLU / Philosophy | −1 | −4 | −5 |
| MMLU / Prehistory | +6 | +1 | +7 |
| MMLU / Professional accounting | 0 | +4 | +4 |
| **MMLU / Professional law** | −5 | +11 | +6 |
| **MMLU / Professional psychology** | −8 | +6 | −2 |
| MMLU / Public relations | +2 | +2 | +4 |
| MMLU / Sociology | 0 | +2 | +2 |
| MMLU / US foreign policy | +1 | +1 | +2 |
| MMLU / World religions | +2 | +1 | +3 |
| MMLU-Pro / STEM | +10 | +1 | +11 |
| OpenBookQA | +19 | +11 | +30 |
| SciQ | +9 | +2 | +11 |

</details>

[Back to the six comparisons](#six-comparisons)
