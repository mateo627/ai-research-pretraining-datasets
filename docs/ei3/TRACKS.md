# EI3 results by track

The new scoring rule got 19 more answers right out of 12,428. The score fell on Confirm and rose on Repeat. I kept the simpler rule.

[Study and methods](README.md) · [Paired counts](choices.csv) · [Offline HTML file](index.html) · [Python checker](../../scripts/check_ei3.py)

## Six comparisons

Choose a comparison, then a track to open the plot. Try [college physics](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_college_physics). Both rules scored 28 of 68, yet 20 answers changed.

Each column shows the change in correct answers. Confirm covers 6,273 questions and Repeat covers 6,155. All six comparisons use the same two splits from earlier runs.

| Change | Confirm | Repeat | Net |
|---|---:|---:|---:|
| [Previous rule to new rule](#scoring-rules) | −16 | +35 | **+19** |
| [Blind review to review with the first answer](#showing-the-first-answer) | +5 | +29 | **+34** |
| [One pass to review with the first answer](#review-after-answering) | −69 | −59 | **−128** |
| [One pass to blind review](#blind-review) | −74 | −88 | **−162** |
| [Original options to reordered options](#option-order) | −107 | −43 | **−150** |
| [One pass to new rule](#new-rule-against-one-answer) | +82 | +151 | **+233** |

Blind review hides EI3’s first answer. The other review shows it. Neither reveals the correct answer. BBH stands for BIG-Bench Hard. The [CSV guide](README.md#recount-the-published-results) explains the methods and counts.

## Scoring rules

**Previous rule** (7,467 correct) to **new rule** (7,486 correct). EI3 corrected 840 mistakes and lost 821 correct answers.

Across the two splits, 18 tracks gained on one and lost on the other. A bold track name marks each reversal.

| Track | Confirm | Repeat | Net |
|---|---:|---:|---:|
| [ARC Challenge](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=arc_challenge) | +5 | +4 | +9 |
| [BBH / Boolean expressions](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=bbh_boolean) | +5 | +5 | +10 |
| [BBH / Logical deduction (5 objects)](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=bbh_deduct5) | −5 | 0 | −5 |
| **[BBH / Tracking shuffled objects (5 objects)](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=bbh_track5)** | −3 | +1 | −2 |
| [BoolQ](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=boolq_1000) | −11 | −5 | −16 |
| [MMLU / Abstract algebra](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_abstract_algebra) | +2 | +4 | +6 |
| **[MMLU / Anatomy](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_anatomy)** | −3 | +2 | −1 |
| [MMLU / Astronomy](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_astronomy) | 0 | −2 | −2 |
| **[MMLU / Business ethics](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_business_ethics)** | +3 | −1 | +2 |
| [MMLU / College computer science](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_college_computer_science) | −4 | 0 | −4 |
| [MMLU / College mathematics](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_college_mathematics) | 0 | −3 | −3 |
| **[MMLU / College physics](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_college_physics)** | −1 | +1 | 0 |
| [MMLU / Conceptual physics](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_conceptual_physics) | +1 | +1 | +2 |
| [MMLU / Econometrics](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_econometrics) | +1 | +2 | +3 |
| [MMLU / Electrical engineering](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_electrical_engineering) | −1 | 0 | −1 |
| **[MMLU / Elementary mathematics](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_elementary_mathematics)** | +1 | −3 | −2 |
| [MMLU / Formal logic](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_formal_logic) | −2 | −1 | −3 |
| **[MMLU / Global facts](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_global_facts)** | +3 | −2 | +1 |
| **[MMLU / High school computer science](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_high_school_computer_science)** | −2 | +2 | 0 |
| [MMLU / High school European history](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_high_school_european_history) | −1 | −1 | −2 |
| **[MMLU / High school geography](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_high_school_geography)** | +3 | −1 | +2 |
| [MMLU / High school government and politics](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_high_school_government_and_politics) | +5 | +4 | +9 |
| [MMLU / High school macroeconomics](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_high_school_macroeconomics) | −10 | −3 | −13 |
| [MMLU / High school mathematics](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_high_school_mathematics) | +3 | +4 | +7 |
| **[MMLU / High school microeconomics](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_high_school_microeconomics)** | +1 | −5 | −4 |
| [MMLU / High school physics](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_high_school_physics) | −2 | 0 | −2 |
| [MMLU / High school psychology](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_high_school_psychology) | −1 | 0 | −1 |
| [MMLU / High school statistics](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_high_school_statistics) | 0 | +7 | +7 |
| **[MMLU / High school US history](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_high_school_us_history)** | −1 | +3 | +2 |
| **[MMLU / High school world history](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_high_school_world_history)** | −1 | +1 | 0 |
| [MMLU / Human aging](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_human_aging) | +1 | +1 | +2 |
| [MMLU / Human sexuality](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_human_sexuality) | −2 | −4 | −6 |
| [MMLU / International law](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_international_law) | −4 | −3 | −7 |
| [MMLU / Jurisprudence](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_jurisprudence) | −2 | −2 | −4 |
| **[MMLU / Logical fallacies](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_logical_fallacies)** | −1 | +3 | +2 |
| [MMLU / Machine learning](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_machine_learning) | 0 | +9 | +9 |
| [MMLU / Management](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_management) | −2 | −2 | −4 |
| [MMLU / Marketing](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_marketing) | −2 | 0 | −2 |
| [MMLU / Miscellaneous](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_miscellaneous) | +4 | +6 | +10 |
| [MMLU / Moral disputes](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_moral_disputes) | 0 | −8 | −8 |
| [MMLU / Moral scenarios](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_moral_scenarios) | +2 | +5 | +7 |
| **[MMLU / Nutrition](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_nutrition)** | −1 | +6 | +5 |
| **[MMLU / Philosophy](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_philosophy)** | +2 | −1 | +1 |
| [MMLU / Prehistory](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_prehistory) | +4 | 0 | +4 |
| [MMLU / Professional accounting](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_professional_accounting) | +2 | +5 | +7 |
| **[MMLU / Professional law](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_professional_law)** | −7 | +2 | −5 |
| **[MMLU / Professional psychology](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_professional_psychology)** | −7 | +3 | −4 |
| [MMLU / Public relations](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_public_relations) | +3 | +1 | +4 |
| **[MMLU / Sociology](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_sociology)** | −2 | +1 | −1 |
| [MMLU / US foreign policy](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_us_foreign_policy) | +1 | 0 | +1 |
| **[MMLU / World religions](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_world_religions)** | +1 | −1 | 0 |
| [MMLU-Pro / STEM](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=mmlu_pro_stem1000) | −2 | −6 | −8 |
| [OpenBookQA](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=openbookqa) | +4 | +5 | +9 |
| [SciQ](https://mateocaff.com/notes/ei3.html#pair=prior%3Aselected&split=all&track=sciq_1000) | +7 | +1 | +8 |

[Back to the six comparisons](#six-comparisons)

## Showing the first answer

**Blind review** (7,091 correct) to **review with the first answer** (7,125 correct). EI3 corrected 442 mistakes and lost 408 correct answers.

Across the two splits, 20 tracks gained on one and lost on the other. A bold track name marks each reversal.

<details>
<summary>Show all 54 tracks for showing the first answer</summary>

| Track | Confirm | Repeat | Net |
|---|---:|---:|---:|
| **[ARC Challenge](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=arc_challenge)** | −2 | +1 | −1 |
| [BBH / Boolean expressions](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=bbh_boolean) | +12 | +5 | +17 |
| [BBH / Logical deduction (5 objects)](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=bbh_deduct5) | 0 | 0 | 0 |
| [BBH / Tracking shuffled objects (5 objects)](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=bbh_track5) | 0 | 0 | 0 |
| [BoolQ](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=boolq_1000) | −13 | −7 | −20 |
| [MMLU / Abstract algebra](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_abstract_algebra) | −2 | 0 | −2 |
| **[MMLU / Anatomy](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_anatomy)** | −1 | +2 | +1 |
| [MMLU / Astronomy](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_astronomy) | 0 | +3 | +3 |
| **[MMLU / Business ethics](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_business_ethics)** | +2 | −1 | +1 |
| [MMLU / College computer science](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_college_computer_science) | +1 | +1 | +2 |
| [MMLU / College mathematics](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_college_mathematics) | −1 | −1 | −2 |
| [MMLU / College physics](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_college_physics) | −2 | −1 | −3 |
| [MMLU / Conceptual physics](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_conceptual_physics) | −1 | −5 | −6 |
| [MMLU / Econometrics](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_econometrics) | 0 | −2 | −2 |
| **[MMLU / Electrical engineering](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_electrical_engineering)** | +3 | −1 | +2 |
| **[MMLU / Elementary mathematics](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_elementary_mathematics)** | −3 | +1 | −2 |
| [MMLU / Formal logic](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_formal_logic) | −1 | −1 | −2 |
| [MMLU / Global facts](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_global_facts) | +2 | 0 | +2 |
| **[MMLU / High school computer science](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_high_school_computer_science)** | +1 | −3 | −2 |
| [MMLU / High school European history](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_high_school_european_history) | +2 | +1 | +3 |
| [MMLU / High school geography](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_high_school_geography) | 0 | +2 | +2 |
| [MMLU / High school government and politics](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_high_school_government_and_politics) | +1 | +3 | +4 |
| **[MMLU / High school macroeconomics](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_high_school_macroeconomics)** | −2 | +3 | +1 |
| **[MMLU / High school mathematics](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_high_school_mathematics)** | +2 | −2 | 0 |
| [MMLU / High school microeconomics](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_high_school_microeconomics) | +2 | +2 | +4 |
| [MMLU / High school physics](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_high_school_physics) | +5 | 0 | +5 |
| **[MMLU / High school psychology](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_high_school_psychology)** | −3 | +1 | −2 |
| **[MMLU / High school statistics](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_high_school_statistics)** | +7 | −4 | +3 |
| [MMLU / High school US history](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_high_school_us_history) | +2 | +1 | +3 |
| [MMLU / High school world history](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_high_school_world_history) | −3 | −4 | −7 |
| **[MMLU / Human aging](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_human_aging)** | −1 | +1 | 0 |
| **[MMLU / Human sexuality](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_human_sexuality)** | −2 | +1 | −1 |
| [MMLU / International law](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_international_law) | 0 | +2 | +2 |
| **[MMLU / Jurisprudence](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_jurisprudence)** | −1 | +1 | 0 |
| [MMLU / Logical fallacies](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_logical_fallacies) | +1 | 0 | +1 |
| **[MMLU / Machine learning](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_machine_learning)** | −2 | +1 | −1 |
| **[MMLU / Management](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_management)** | +1 | −1 | 0 |
| **[MMLU / Marketing](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_marketing)** | −2 | +1 | −1 |
| [MMLU / Miscellaneous](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_miscellaneous) | +7 | +4 | +11 |
| [MMLU / Moral disputes](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_moral_disputes) | −2 | −7 | −9 |
| [MMLU / Moral scenarios](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_moral_scenarios) | 0 | 0 | 0 |
| [MMLU / Nutrition](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_nutrition) | +1 | 0 | +1 |
| [MMLU / Philosophy](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_philosophy) | −1 | −1 | −2 |
| **[MMLU / Prehistory](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_prehistory)** | −3 | +1 | −2 |
| **[MMLU / Professional accounting](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_professional_accounting)** | −3 | +5 | +2 |
| [MMLU / Professional law](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_professional_law) | +8 | +12 | +20 |
| [MMLU / Professional psychology](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_professional_psychology) | −4 | −2 | −6 |
| [MMLU / Public relations](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_public_relations) | −1 | 0 | −1 |
| [MMLU / Sociology](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_sociology) | 0 | −2 | −2 |
| [MMLU / US foreign policy](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_us_foreign_policy) | 0 | −1 | −1 |
| **[MMLU / World religions](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_world_religions)** | +2 | −2 | 0 |
| **[MMLU-Pro / STEM](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=mmlu_pro_stem1000)** | −7 | +10 | +3 |
| [OpenBookQA](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=openbookqa) | +6 | +6 | +12 |
| [SciQ](https://mateocaff.com/notes/ei3.html#pair=blind%3Arevision&split=all&track=sciq_1000) | 0 | +6 | +6 |

</details>

[Back to the six comparisons](#six-comparisons)

## Review after answering

**One pass** (7,253 correct) to **review with the first answer** (7,125 correct). EI3 corrected 340 mistakes and lost 468 correct answers.

Across the two splits, 10 tracks gained on one and lost on the other. A bold track name marks each reversal.

<details>
<summary>Show all 54 tracks for review after answering</summary>

| Track | Confirm | Repeat | Net |
|---|---:|---:|---:|
| [ARC Challenge](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=arc_challenge) | −8 | −5 | −13 |
| [BBH / Boolean expressions](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=bbh_boolean) | +2 | 0 | +2 |
| [BBH / Logical deduction (5 objects)](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=bbh_deduct5) | 0 | 0 | 0 |
| [BBH / Tracking shuffled objects (5 objects)](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=bbh_track5) | 0 | 0 | 0 |
| [BoolQ](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=boolq_1000) | −1 | −1 | −2 |
| [MMLU / Abstract algebra](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_abstract_algebra) | −1 | −1 | −2 |
| **[MMLU / Anatomy](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_anatomy)** | −1 | +1 | 0 |
| [MMLU / Astronomy](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_astronomy) | 0 | −1 | −1 |
| [MMLU / Business ethics](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_business_ethics) | 0 | −2 | −2 |
| [MMLU / College computer science](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_college_computer_science) | 0 | 0 | 0 |
| **[MMLU / College mathematics](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_college_mathematics)** | +3 | −2 | +1 |
| [MMLU / College physics](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_college_physics) | 0 | +2 | +2 |
| [MMLU / Conceptual physics](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_conceptual_physics) | +1 | +1 | +2 |
| **[MMLU / Econometrics](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_econometrics)** | +1 | −1 | 0 |
| [MMLU / Electrical engineering](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_electrical_engineering) | 0 | −3 | −3 |
| [MMLU / Elementary mathematics](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_elementary_mathematics) | 0 | 0 | 0 |
| [MMLU / Formal logic](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_formal_logic) | −1 | 0 | −1 |
| **[MMLU / Global facts](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_global_facts)** | +1 | −2 | −1 |
| [MMLU / High school computer science](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_high_school_computer_science) | 0 | 0 | 0 |
| [MMLU / High school European history](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_high_school_european_history) | −1 | 0 | −1 |
| [MMLU / High school geography](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_high_school_geography) | +1 | 0 | +1 |
| **[MMLU / High school government and politics](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_high_school_government_and_politics)** | −2 | +1 | −1 |
| **[MMLU / High school macroeconomics](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_high_school_macroeconomics)** | −4 | +2 | −2 |
| [MMLU / High school mathematics](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_high_school_mathematics) | −1 | −5 | −6 |
| [MMLU / High school microeconomics](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_high_school_microeconomics) | 0 | 0 | 0 |
| [MMLU / High school physics](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_high_school_physics) | −1 | −3 | −4 |
| [MMLU / High school psychology](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_high_school_psychology) | −6 | −6 | −12 |
| [MMLU / High school statistics](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_high_school_statistics) | −2 | −1 | −3 |
| [MMLU / High school US history](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_high_school_us_history) | +1 | 0 | +1 |
| [MMLU / High school world history](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_high_school_world_history) | 0 | −1 | −1 |
| **[MMLU / Human aging](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_human_aging)** | −2 | +2 | 0 |
| [MMLU / Human sexuality](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_human_sexuality) | 0 | −2 | −2 |
| [MMLU / International law](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_international_law) | 0 | −1 | −1 |
| [MMLU / Jurisprudence](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_jurisprudence) | 0 | −1 | −1 |
| [MMLU / Logical fallacies](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_logical_fallacies) | −1 | 0 | −1 |
| [MMLU / Machine learning](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_machine_learning) | −4 | −1 | −5 |
| [MMLU / Management](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_management) | 0 | 0 | 0 |
| [MMLU / Marketing](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_marketing) | −2 | −6 | −8 |
| [MMLU / Miscellaneous](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_miscellaneous) | −5 | 0 | −5 |
| [MMLU / Moral disputes](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_moral_disputes) | −4 | −3 | −7 |
| [MMLU / Moral scenarios](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_moral_scenarios) | 0 | −1 | −1 |
| [MMLU / Nutrition](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_nutrition) | 0 | −1 | −1 |
| [MMLU / Philosophy](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_philosophy) | −5 | −3 | −8 |
| [MMLU / Prehistory](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_prehistory) | −2 | −1 | −3 |
| **[MMLU / Professional accounting](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_professional_accounting)** | −3 | +1 | −2 |
| [MMLU / Professional law](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_professional_law) | −4 | −4 | −8 |
| [MMLU / Professional psychology](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_professional_psychology) | −6 | −2 | −8 |
| [MMLU / Public relations](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_public_relations) | 0 | −1 | −1 |
| **[MMLU / Sociology](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_sociology)** | +1 | −2 | −1 |
| [MMLU / US foreign policy](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_us_foreign_policy) | 0 | −1 | −1 |
| **[MMLU / World religions](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_world_religions)** | +1 | −1 | 0 |
| [MMLU-Pro / STEM](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=mmlu_pro_stem1000) | 0 | 0 | 0 |
| [OpenBookQA](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=openbookqa) | −7 | 0 | −7 |
| [SciQ](https://mateocaff.com/notes/ei3.html#pair=direct%3Arevision&split=all&track=sciq_1000) | −7 | −4 | −11 |

</details>

[Back to the six comparisons](#six-comparisons)

## Blind review

**One pass** (7,253 correct) to **blind review** (7,091 correct). EI3 corrected 466 mistakes and lost 628 correct answers.

Across the two splits, 15 tracks gained on one and lost on the other. A bold track name marks each reversal.

<details>
<summary>Show all 54 tracks for blind review</summary>

| Track | Confirm | Repeat | Net |
|---|---:|---:|---:|
| [ARC Challenge](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=arc_challenge) | −6 | −6 | −12 |
| [BBH / Boolean expressions](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=bbh_boolean) | −10 | −5 | −15 |
| [BBH / Logical deduction (5 objects)](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=bbh_deduct5) | 0 | 0 | 0 |
| [BBH / Tracking shuffled objects (5 objects)](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=bbh_track5) | 0 | 0 | 0 |
| [BoolQ](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=boolq_1000) | +12 | +6 | +18 |
| **[MMLU / Abstract algebra](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_abstract_algebra)** | +1 | −1 | 0 |
| [MMLU / Anatomy](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_anatomy) | 0 | −1 | −1 |
| [MMLU / Astronomy](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_astronomy) | 0 | −4 | −4 |
| [MMLU / Business ethics](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_business_ethics) | −2 | −1 | −3 |
| [MMLU / College computer science](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_college_computer_science) | −1 | −1 | −2 |
| **[MMLU / College mathematics](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_college_mathematics)** | +4 | −1 | +3 |
| [MMLU / College physics](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_college_physics) | +2 | +3 | +5 |
| [MMLU / Conceptual physics](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_conceptual_physics) | +2 | +6 | +8 |
| [MMLU / Econometrics](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_econometrics) | +1 | +1 | +2 |
| [MMLU / Electrical engineering](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_electrical_engineering) | −3 | −2 | −5 |
| **[MMLU / Elementary mathematics](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_elementary_mathematics)** | +3 | −1 | +2 |
| [MMLU / Formal logic](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_formal_logic) | 0 | +1 | +1 |
| [MMLU / Global facts](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_global_facts) | −1 | −2 | −3 |
| **[MMLU / High school computer science](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_high_school_computer_science)** | −1 | +3 | +2 |
| [MMLU / High school European history](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_high_school_european_history) | −3 | −1 | −4 |
| **[MMLU / High school geography](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_high_school_geography)** | +1 | −2 | −1 |
| [MMLU / High school government and politics](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_high_school_government_and_politics) | −3 | −2 | −5 |
| [MMLU / High school macroeconomics](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_high_school_macroeconomics) | −2 | −1 | −3 |
| [MMLU / High school mathematics](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_high_school_mathematics) | −3 | −3 | −6 |
| [MMLU / High school microeconomics](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_high_school_microeconomics) | −2 | −2 | −4 |
| [MMLU / High school physics](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_high_school_physics) | −6 | −3 | −9 |
| [MMLU / High school psychology](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_high_school_psychology) | −3 | −7 | −10 |
| **[MMLU / High school statistics](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_high_school_statistics)** | −9 | +3 | −6 |
| [MMLU / High school US history](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_high_school_us_history) | −1 | −1 | −2 |
| [MMLU / High school world history](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_high_school_world_history) | +3 | +3 | +6 |
| **[MMLU / Human aging](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_human_aging)** | −1 | +1 | 0 |
| **[MMLU / Human sexuality](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_human_sexuality)** | +2 | −3 | −1 |
| [MMLU / International law](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_international_law) | 0 | −3 | −3 |
| **[MMLU / Jurisprudence](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_jurisprudence)** | +1 | −2 | −1 |
| [MMLU / Logical fallacies](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_logical_fallacies) | −2 | 0 | −2 |
| [MMLU / Machine learning](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_machine_learning) | −2 | −2 | −4 |
| **[MMLU / Management](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_management)** | −1 | +1 | 0 |
| [MMLU / Marketing](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_marketing) | 0 | −7 | −7 |
| [MMLU / Miscellaneous](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_miscellaneous) | −12 | −4 | −16 |
| **[MMLU / Moral disputes](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_moral_disputes)** | −2 | +4 | +2 |
| [MMLU / Moral scenarios](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_moral_scenarios) | 0 | −1 | −1 |
| [MMLU / Nutrition](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_nutrition) | −1 | −1 | −2 |
| [MMLU / Philosophy](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_philosophy) | −4 | −2 | −6 |
| **[MMLU / Prehistory](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_prehistory)** | +1 | −2 | −1 |
| [MMLU / Professional accounting](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_professional_accounting) | 0 | −4 | −4 |
| [MMLU / Professional law](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_professional_law) | −12 | −16 | −28 |
| [MMLU / Professional psychology](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_professional_psychology) | −2 | 0 | −2 |
| **[MMLU / Public relations](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_public_relations)** | +1 | −1 | 0 |
| [MMLU / Sociology](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_sociology) | +1 | 0 | +1 |
| [MMLU / US foreign policy](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_us_foreign_policy) | 0 | 0 | 0 |
| **[MMLU / World religions](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_world_religions)** | −1 | +1 | 0 |
| **[MMLU-Pro / STEM](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=mmlu_pro_stem1000)** | +7 | −10 | −3 |
| [OpenBookQA](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=openbookqa) | −13 | −6 | −19 |
| [SciQ](https://mateocaff.com/notes/ei3.html#pair=direct%3Ablind&split=all&track=sciq_1000) | −7 | −10 | −17 |

</details>

[Back to the six comparisons](#six-comparisons)

## Option order

**Original options** (7,253 correct) to **reordered options** (7,103 correct). EI3 corrected 1,278 mistakes and lost 1,428 correct answers.

Across the two splits, 21 tracks gained on one and lost on the other. A bold track name marks each reversal.

<details>
<summary>Show all 54 tracks for option order</summary>

| Track | Confirm | Repeat | Net |
|---|---:|---:|---:|
| [ARC Challenge](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=arc_challenge) | −2 | −9 | −11 |
| [BBH / Boolean expressions](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=bbh_boolean) | −3 | −2 | −5 |
| **[BBH / Logical deduction (5 objects)](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=bbh_deduct5)** | −2 | +6 | +4 |
| **[BBH / Tracking shuffled objects (5 objects)](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=bbh_track5)** | +4 | −1 | +3 |
| **[BoolQ](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=boolq_1000)** | −12 | +5 | −7 |
| **[MMLU / Abstract algebra](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_abstract_algebra)** | −5 | +6 | +1 |
| [MMLU / Anatomy](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_anatomy) | −3 | −3 | −6 |
| [MMLU / Astronomy](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_astronomy) | −1 | −2 | −3 |
| [MMLU / Business ethics](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_business_ethics) | +1 | +3 | +4 |
| [MMLU / College computer science](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_college_computer_science) | +1 | +2 | +3 |
| [MMLU / College mathematics](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_college_mathematics) | −2 | −2 | −4 |
| [MMLU / College physics](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_college_physics) | +2 | +4 | +6 |
| [MMLU / Conceptual physics](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_conceptual_physics) | −6 | −2 | −8 |
| **[MMLU / Econometrics](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_econometrics)** | −1 | +4 | +3 |
| **[MMLU / Electrical engineering](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_electrical_engineering)** | −1 | +5 | +4 |
| **[MMLU / Elementary mathematics](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_elementary_mathematics)** | −9 | +2 | −7 |
| [MMLU / Formal logic](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_formal_logic) | +5 | +4 | +9 |
| **[MMLU / Global facts](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_global_facts)** | +6 | −4 | +2 |
| **[MMLU / High school computer science](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_high_school_computer_science)** | −1 | +2 | +1 |
| **[MMLU / High school European history](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_high_school_european_history)** | −1 | +1 | 0 |
| [MMLU / High school geography](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_high_school_geography) | +3 | +2 | +5 |
| **[MMLU / High school government and politics](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_high_school_government_and_politics)** | +2 | −2 | 0 |
| [MMLU / High school macroeconomics](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_high_school_macroeconomics) | −10 | −13 | −23 |
| [MMLU / High school mathematics](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_high_school_mathematics) | −16 | −9 | −25 |
| [MMLU / High school microeconomics](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_high_school_microeconomics) | −1 | −4 | −5 |
| [MMLU / High school physics](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_high_school_physics) | −4 | −2 | −6 |
| [MMLU / High school psychology](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_high_school_psychology) | −4 | −2 | −6 |
| **[MMLU / High school statistics](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_high_school_statistics)** | −10 | +6 | −4 |
| [MMLU / High school US history](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_high_school_us_history) | +3 | 0 | +3 |
| [MMLU / High school world history](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_high_school_world_history) | +1 | +4 | +5 |
| **[MMLU / Human aging](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_human_aging)** | −7 | +5 | −2 |
| **[MMLU / Human sexuality](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_human_sexuality)** | +1 | −3 | −2 |
| [MMLU / International law](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_international_law) | 0 | −6 | −6 |
| [MMLU / Jurisprudence](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_jurisprudence) | −2 | −2 | −4 |
| [MMLU / Logical fallacies](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_logical_fallacies) | −2 | 0 | −2 |
| **[MMLU / Machine learning](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_machine_learning)** | −5 | +7 | +2 |
| [MMLU / Management](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_management) | 0 | −2 | −2 |
| [MMLU / Marketing](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_marketing) | +2 | +2 | +4 |
| **[MMLU / Miscellaneous](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_miscellaneous)** | +1 | −4 | −3 |
| [MMLU / Moral disputes](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_moral_disputes) | −3 | −1 | −4 |
| [MMLU / Moral scenarios](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_moral_scenarios) | −2 | −3 | −5 |
| [MMLU / Nutrition](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_nutrition) | −4 | −3 | −7 |
| [MMLU / Philosophy](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_philosophy) | −4 | −10 | −14 |
| [MMLU / Prehistory](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_prehistory) | +4 | +4 | +8 |
| **[MMLU / Professional accounting](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_professional_accounting)** | −4 | +2 | −2 |
| [MMLU / Professional law](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_professional_law) | −8 | −11 | −19 |
| **[MMLU / Professional psychology](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_professional_psychology)** | −9 | +1 | −8 |
| **[MMLU / Public relations](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_public_relations)** | −2 | +1 | −1 |
| [MMLU / Sociology](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_sociology) | 0 | −1 | −1 |
| **[MMLU / US foreign policy](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_us_foreign_policy)** | +1 | −2 | −1 |
| **[MMLU / World religions](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_world_religions)** | +2 | −3 | −1 |
| [MMLU-Pro / STEM](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=mmlu_pro_stem1000) | −5 | −13 | −18 |
| [OpenBookQA](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=openbookqa) | +7 | +2 | +9 |
| [SciQ](https://mateocaff.com/notes/ei3.html#pair=direct%3Arotated&split=all&track=sciq_1000) | −2 | −2 | −4 |

</details>

[Back to the six comparisons](#six-comparisons)

## New rule against one answer

**One pass** (7,253 correct) to **new rule** (7,486 correct). EI3 corrected 1,126 mistakes and lost 893 correct answers.

Across the two splits, 16 tracks gained on one and lost on the other. A bold track name marks each reversal.

<details>
<summary>Show all 54 tracks for new rule against one answer</summary>

| Track | Confirm | Repeat | Net |
|---|---:|---:|---:|
| [ARC Challenge](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=arc_challenge) | +6 | 0 | +6 |
| [BBH / Boolean expressions](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=bbh_boolean) | +18 | +10 | +28 |
| **[BBH / Logical deduction (5 objects)](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=bbh_deduct5)** | −2 | +17 | +15 |
| [BBH / Tracking shuffled objects (5 objects)](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=bbh_track5) | −1 | −2 | −3 |
| [BoolQ](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=boolq_1000) | +15 | +28 | +43 |
| [MMLU / Abstract algebra](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_abstract_algebra) | +2 | +3 | +5 |
| [MMLU / Anatomy](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_anatomy) | 0 | 0 | 0 |
| [MMLU / Astronomy](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_astronomy) | +6 | 0 | +6 |
| [MMLU / Business ethics](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_business_ethics) | +2 | +2 | +4 |
| **[MMLU / College computer science](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_college_computer_science)** | −1 | +3 | +2 |
| [MMLU / College mathematics](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_college_mathematics) | 0 | −1 | −1 |
| [MMLU / College physics](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_college_physics) | 0 | +3 | +3 |
| **[MMLU / Conceptual physics](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_conceptual_physics)** | −1 | +5 | +4 |
| [MMLU / Econometrics](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_econometrics) | +2 | +3 | +5 |
| [MMLU / Electrical engineering](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_electrical_engineering) | 0 | +4 | +4 |
| [MMLU / Elementary mathematics](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_elementary_mathematics) | +2 | +10 | +12 |
| **[MMLU / Formal logic](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_formal_logic)** | −1 | +3 | +2 |
| **[MMLU / Global facts](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_global_facts)** | +3 | −4 | −1 |
| **[MMLU / High school computer science](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_high_school_computer_science)** | −3 | +1 | −2 |
| [MMLU / High school European history](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_high_school_european_history) | −2 | 0 | −2 |
| [MMLU / High school geography](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_high_school_geography) | +3 | +1 | +4 |
| [MMLU / High school government and politics](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_high_school_government_and_politics) | +5 | +4 | +9 |
| [MMLU / High school macroeconomics](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_high_school_macroeconomics) | −10 | −8 | −18 |
| **[MMLU / High school mathematics](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_high_school_mathematics)** | −2 | +7 | +5 |
| **[MMLU / High school microeconomics](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_high_school_microeconomics)** | +3 | −2 | +1 |
| [MMLU / High school physics](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_high_school_physics) | −3 | −1 | −4 |
| [MMLU / High school psychology](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_high_school_psychology) | −4 | −3 | −7 |
| [MMLU / High school statistics](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_high_school_statistics) | +4 | +11 | +15 |
| **[MMLU / High school US history](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_high_school_us_history)** | +2 | −1 | +1 |
| [MMLU / High school world history](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_high_school_world_history) | 0 | +5 | +5 |
| **[MMLU / Human aging](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_human_aging)** | −2 | +2 | 0 |
| **[MMLU / Human sexuality](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_human_sexuality)** | +2 | −4 | −2 |
| [MMLU / International law](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_international_law) | −5 | −6 | −11 |
| [MMLU / Jurisprudence](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_jurisprudence) | −3 | −4 | −7 |
| **[MMLU / Logical fallacies](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_logical_fallacies)** | −1 | +2 | +1 |
| **[MMLU / Machine learning](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_machine_learning)** | −7 | +9 | +2 |
| [MMLU / Management](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_management) | −2 | −2 | −4 |
| [MMLU / Marketing](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_marketing) | −2 | −3 | −5 |
| **[MMLU / Miscellaneous](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_miscellaneous)** | −2 | +2 | 0 |
| [MMLU / Moral disputes](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_moral_disputes) | 0 | −5 | −5 |
| [MMLU / Moral scenarios](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_moral_scenarios) | +27 | +24 | +51 |
| [MMLU / Nutrition](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_nutrition) | −1 | 0 | −1 |
| [MMLU / Philosophy](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_philosophy) | −1 | −4 | −5 |
| [MMLU / Prehistory](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_prehistory) | +6 | +1 | +7 |
| [MMLU / Professional accounting](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_professional_accounting) | 0 | +4 | +4 |
| **[MMLU / Professional law](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_professional_law)** | −5 | +11 | +6 |
| **[MMLU / Professional psychology](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_professional_psychology)** | −8 | +6 | −2 |
| [MMLU / Public relations](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_public_relations) | +2 | +2 | +4 |
| [MMLU / Sociology](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_sociology) | 0 | +2 | +2 |
| [MMLU / US foreign policy](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_us_foreign_policy) | +1 | +1 | +2 |
| [MMLU / World religions](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_world_religions) | +2 | +1 | +3 |
| [MMLU-Pro / STEM](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=mmlu_pro_stem1000) | +10 | +1 | +11 |
| [OpenBookQA](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=openbookqa) | +19 | +11 | +30 |
| [SciQ](https://mateocaff.com/notes/ei3.html#pair=direct%3Aselected&split=all&track=sciq_1000) | +9 | +2 | +11 |

</details>

[Back to the six comparisons](#six-comparisons)
