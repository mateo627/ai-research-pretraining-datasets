# Do equivalent Lean statements lead to the same choice?

**The raw-text model lost 41.1 percentage points after four harmless edits.** Its mean confidence rose from 66.3% to 90.6%. A policy that reads the two alternatives and matches the available fact solved every case. For this grammar, use the rule and treat the learned scores as a test of sensitivity to presentation.

## The decision

In one family the goal has the form `A ∨ B`. The opening selects a side and the next step is `assumption`. In another family two implications lead to the goal and the opening chooses which implication to use. Exactly one of the two prescribed continuations succeeds. The other opening can leave a goal that is solvable by a different script. All results are about this two-action task.

The [protocol](protocol/RENAMING.md) records the split, edits and primary comparison. Lean 4.34.1 checked 512 states under eight conditions, 4,096 replays and 8,192 one-step transitions in total. Some variants repeat source text. The 3,584 distinct statements come from one generator. The original training split has 384 states, with the other 128 grouped into eight operator and association families. In every condition 64 test states favor each action index. A fixed index therefore scores 50%.

## Frozen models

The baseline provided 24 frozen models. Their 3,072 original pairs of scores matched the earlier run exactly. The primary policy takes raw bytes and was trained to predict a successor representation. The joint edit changes spacing, proposition and fact names, declaration order, and the number of irrelevant tautologies. The correct action index stays fixed. For reversal conditions, compare after exchanging the two coordinates.

| Condition | Correct across three seeds | Accuracy |
|---|---:|---:|
| Original | 351 / 384 | 91.4% |
| Formatting | 186 / 384 | 48.4% |
| Renaming | 184 / 384 | 47.9% |
| Declaration order | 210 / 384 | 54.7% |
| Irrelevant facts | 192 / 384 | 50.0% |
| Reverse the alternatives | 349 / 384 | 90.9% |
| Four edits together | 193 / 384 | 50.3% |
| Four edits and reversal | 185 / 384 | 48.2% |

Of the 186 changed choices on the joint edit, 172 lost a correct choice and 14 gained one. Mean binary Brier score increased from 0.136 to 0.438. This uses an unscaled pairwise softmax, so the confidence values are sensitive to the units of the score. Both partners were correct for 82.8% of the original pairs and 9.9% after the edit. The direct graph baseline also fell, from 91.1% to 46.9%.

The three runs share the same 128 test states. After averaging within each family the change was negative for all eight families, from −50.0 to −33.3 points. A paired family bootstrap gave a descriptive 95% range of −45.1 to −37.5 points. An independent calculation enumerated the distribution over all 8⁸ resamples by convolution and obtained the same endpoints. The two-sided family sign sensitivity value is 0.0078125. There are only two underlying operator pairs, with changes of −40.6 and −41.7 points. This dependence limits any inference to new grammars. See [per-family differences](results/contrast_families.csv).

## Matched refits

Eight seeds crossed four input views, two training objectives and three preprocessing policies. Each fit used the same 576 updates. The predictive target is expressed in pre-state coordinates for this comparison. These 192 new fits answer a different question from the frozen primary test.

| Inputs | Joint accuracy across eight view and objective combinations | What changed |
|---|---:|---|
| Ordinary | 46.8–51.3% | Original training states only |
| Augmented | 46.6–50.4% | Six separate variants cycled during fitting |
| Canonical | 97.2–100% | Normalize names and order and remove identity implications |

Canonicalization carries substantial prior knowledge. It made every original test input equal to its joint counterpart, collapsing 128 test states to 122 distinct canonical texts. None matched a canonical training input. This control demonstrates how far a grammar-specific representation can go. It supplies no evidence that the same parser works on arbitrary Lean.

A further 32 inverse fits tried to infer the opening after seeing its result. With both states, the token model recovered 76.7% of openings on the original cases and 50.0% on the joint edit. With the successor alone, it reached 60.2% on the originals. The symbolic inverse compares the resulting goal with both candidate premises. An inverse fit sees information unavailable at decision time.

## Inspect or reproduce

From this directory, run `python src/audit_edits.py` with Python 3.10 or newer to check the recorded evidence with the standard library. It reads [507,904 individual scores](results/scores.csv), validates every run digest and recomputes paired outcomes. Columns are in [state order](results/states.csv) with two action scores per state. [Policies](results/policies.csv), [inverse results](results/inverse.csv) and [split overlaps](results/overlap.json) give the detailed results.

For a fresh run, check out the [baseline at 6fbb0b6](https://github.com/mateo627/ai-research-pretraining-datasets/tree/6fbb0b607d2d54201f993efea837bb54dddec762) in a separate directory. Install NumPy 2.2.6 and the Lean 4.34.1 toolchain. Pass the baseline root containing `recur_jepa`, the full compiler path and a fresh output location. The reference used Python 3.12 and single-threaded CPU math.

```sh
python src/reproduce.py --baseline /path/to/baseline --lean /path/to/lean --out /path/to/fresh-run
python src/normalized.py /path/to/fresh-run/work/edits
```

A [second run](results/repeat.json) regenerated the Lean evidence and refit every control from a fresh directory. The feature and score exports were byte-identical. Timing and raw diagnostic hashes can vary. The compiler writes absolute file paths in its logs. Keeping the base filename and comparing normalized JSON gave the [same hashes](results/portable-checks.json) for all eight conditions.
