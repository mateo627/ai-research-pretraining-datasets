# Why did four loops solve fewer problems?

[Switch the attempt budget in the interactive study](https://mateocaff.com/notes/four-loops.html) · [Inspect the original scorecard](https://github.com/mateo627/ai-research-pretraining-datasets/blob/fb738dbf563dfcae39d462d2e0812717d3a11dc7/checkpoints_metadata/external_eval_loop_ei3_minif2f/loop_ei3_minif2f_scorecard.json)

I ran the same Loop-EI3 model at two depths on the same 244 miniF2F-v2s test problems. The first attempt used greedy decoding. I then counted how many *additional* problems the three sampled attempts solved.

| Depth | First try | Extra solves from samples | Up to four tries |
|---|---:|---:|---:|
| Two loops | 36 | 15 | 51 |
| Four loops | 37 | 10 | 47 |
| Change | +1 | −5 | −4 |

Four loops led on the first try. The samples at two loops added five more distinct solves than the samples at four loops. That explains the reversal in the score. It does not establish why the samples differed.

## Three examples

- **[Lost at four loops](https://mateocaff.com/notes/four-loops.html#mathd_algebra_35)** · The question asks for the value of one function applied to another. The second sample at two loops rewrites both functions with `rw [h₀, h₁]` and finishes with `norm_num`. The result is −7. Four loops had no accepted proof.
- **[Gained at four loops](https://mateocaff.com/notes/four-loops.html#mathd_algebra_123)** · Given a + b = 20 and a = 3b, the difference is 10. The first sample at four loops closes with `omega`. Two loops had no accepted proof.
- **[Solved at both depths](https://mateocaff.com/notes/four-loops.html#induction_sum_odd)** · Both proofs use induction to sum the first n odd numbers. The two-loop run needed a sample. The four-loop run solved it on the first try. Compare the two uses of `Finset.sum_range_succ` in the [two-loop winner](https://github.com/mateo627/ai-research-pretraining-datasets/blob/fb738dbf563dfcae39d462d2e0812717d3a11dc7/checkpoints_metadata/external_eval_loop_ei3_minif2f/loop_ei3_minif2f_scorecard.json#L610-L625) and [four-loop winner](https://github.com/mateo627/ai-research-pretraining-datasets/blob/fb738dbf563dfcae39d462d2e0812717d3a11dc7/checkpoints_metadata/external_eval_loop_ei3_minif2f/loop_ei3_minif2f_scorecard.json#L1352-L1367).

The scorecard saves one winning proof per solved problem. A missing winner means no recorded success in the four attempts. The file does not show the failed scripts or the Lean errors.

## Every change

The links in the first column open the example. Each attempt label links to its exact source lines. A dash links to that run’s list of solved IDs.

| Problem | Two loops | Four loops | Pinned benchmark |
|---|---|---|---|
| [mathd_algebra_35](https://mateocaff.com/notes/four-loops.html#mathd_algebra_35) | [Sample 2](https://github.com/mateo627/ai-research-pretraining-datasets/blob/fb738dbf563dfcae39d462d2e0812717d3a11dc7/checkpoints_metadata/external_eval_loop_ei3_minif2f/loop_ei3_minif2f_scorecard.json#L283-L298) | [—](https://github.com/mateo627/ai-research-pretraining-datasets/blob/fb738dbf563dfcae39d462d2e0812717d3a11dc7/checkpoints_metadata/external_eval_loop_ei3_minif2f/loop_ei3_minif2f_scorecard.json#L835-L883) | [Statement](https://github.com/roozbeh-mohit/miniF2F_v2/blob/905eca84f37cf38a49ec54f0f03e7bf99b510168/datasets/miniF2F_v2s.jsonl#L313) |
| [mathd_algebra_101](https://mateocaff.com/notes/four-loops.html#mathd_algebra_101) | [Sample 2](https://github.com/mateo627/ai-research-pretraining-datasets/blob/fb738dbf563dfcae39d462d2e0812717d3a11dc7/checkpoints_metadata/external_eval_loop_ei3_minif2f/loop_ei3_minif2f_scorecard.json#L179-L194) | [—](https://github.com/mateo627/ai-research-pretraining-datasets/blob/fb738dbf563dfcae39d462d2e0812717d3a11dc7/checkpoints_metadata/external_eval_loop_ei3_minif2f/loop_ei3_minif2f_scorecard.json#L835-L883) | [Statement](https://github.com/roozbeh-mohit/miniF2F_v2/blob/905eca84f37cf38a49ec54f0f03e7bf99b510168/datasets/miniF2F_v2s.jsonl#L292) |
| [mathd_algebra_37](https://mateocaff.com/notes/four-loops.html#mathd_algebra_37) | [First try](https://github.com/mateo627/ai-research-pretraining-datasets/blob/fb738dbf563dfcae39d462d2e0812717d3a11dc7/checkpoints_metadata/external_eval_loop_ei3_minif2f/loop_ei3_minif2f_scorecard.json#L477-L492) | [—](https://github.com/mateo627/ai-research-pretraining-datasets/blob/fb738dbf563dfcae39d462d2e0812717d3a11dc7/checkpoints_metadata/external_eval_loop_ei3_minif2f/loop_ei3_minif2f_scorecard.json#L835-L883) | [Statement](https://github.com/roozbeh-mohit/miniF2F_v2/blob/905eca84f37cf38a49ec54f0f03e7bf99b510168/datasets/miniF2F_v2s.jsonl#L384) |
| [mathd_numbertheory_149](https://mateocaff.com/notes/four-loops.html#mathd_numbertheory_149) | [Sample 3](https://github.com/mateo627/ai-research-pretraining-datasets/blob/fb738dbf563dfcae39d462d2e0812717d3a11dc7/checkpoints_metadata/external_eval_loop_ei3_minif2f/loop_ei3_minif2f_scorecard.json#L91-L106) | [—](https://github.com/mateo627/ai-research-pretraining-datasets/blob/fb738dbf563dfcae39d462d2e0812717d3a11dc7/checkpoints_metadata/external_eval_loop_ei3_minif2f/loop_ei3_minif2f_scorecard.json#L835-L883) | [Statement](https://github.com/roozbeh-mohit/miniF2F_v2/blob/905eca84f37cf38a49ec54f0f03e7bf99b510168/datasets/miniF2F_v2s.jsonl#L259) |
| [mathd_numbertheory_211](https://mateocaff.com/notes/four-loops.html#mathd_numbertheory_211) | [First try](https://github.com/mateo627/ai-research-pretraining-datasets/blob/fb738dbf563dfcae39d462d2e0812717d3a11dc7/checkpoints_metadata/external_eval_loop_ei3_minif2f/loop_ei3_minif2f_scorecard.json#L357-L372) | [—](https://github.com/mateo627/ai-research-pretraining-datasets/blob/fb738dbf563dfcae39d462d2e0812717d3a11dc7/checkpoints_metadata/external_eval_loop_ei3_minif2f/loop_ei3_minif2f_scorecard.json#L835-L883) | [Statement](https://github.com/roozbeh-mohit/miniF2F_v2/blob/905eca84f37cf38a49ec54f0f03e7bf99b510168/datasets/miniF2F_v2s.jsonl#L341) |
| [amc12a_2008_p2](https://mateocaff.com/notes/four-loops.html#amc12a_2008_p2) | [Sample 1](https://github.com/mateo627/ai-research-pretraining-datasets/blob/fb738dbf563dfcae39d462d2e0812717d3a11dc7/checkpoints_metadata/external_eval_loop_ei3_minif2f/loop_ei3_minif2f_scorecard.json#L267-L282) | [—](https://github.com/mateo627/ai-research-pretraining-datasets/blob/fb738dbf563dfcae39d462d2e0812717d3a11dc7/checkpoints_metadata/external_eval_loop_ei3_minif2f/loop_ei3_minif2f_scorecard.json#L835-L883) | [Statement](https://github.com/roozbeh-mohit/miniF2F_v2/blob/905eca84f37cf38a49ec54f0f03e7bf99b510168/datasets/miniF2F_v2s.jsonl#L312) |
| [mathd_algebra_123](https://mateocaff.com/notes/four-loops.html#mathd_algebra_123) | [—](https://github.com/mateo627/ai-research-pretraining-datasets/blob/fb738dbf563dfcae39d462d2e0812717d3a11dc7/checkpoints_metadata/external_eval_loop_ei3_minif2f/loop_ei3_minif2f_scorecard.json#L9-L61) | [Sample 1](https://github.com/mateo627/ai-research-pretraining-datasets/blob/fb738dbf563dfcae39d462d2e0812717d3a11dc7/checkpoints_metadata/external_eval_loop_ei3_minif2f/loop_ei3_minif2f_scorecard.json#L1432-L1446) | [Statement](https://github.com/roozbeh-mohit/miniF2F_v2/blob/905eca84f37cf38a49ec54f0f03e7bf99b510168/datasets/miniF2F_v2s.jsonl#L450) |
| [algebra_sqineq_36azm9asqle36zsq](https://mateocaff.com/notes/four-loops.html#algebra_sqineq_36azm9asqle36zsq) | [—](https://github.com/mateo627/ai-research-pretraining-datasets/blob/fb738dbf563dfcae39d462d2e0812717d3a11dc7/checkpoints_metadata/external_eval_loop_ei3_minif2f/loop_ei3_minif2f_scorecard.json#L9-L61) | [Sample 2](https://github.com/mateo627/ai-research-pretraining-datasets/blob/fb738dbf563dfcae39d462d2e0812717d3a11dc7/checkpoints_metadata/external_eval_loop_ei3_minif2f/loop_ei3_minif2f_scorecard.json#L1234-L1249) | [Statement](https://github.com/roozbeh-mohit/miniF2F_v2/blob/905eca84f37cf38a49ec54f0f03e7bf99b510168/datasets/miniF2F_v2s.jsonl#L389) |

## How the same problems moved

Each row describes the two-loop result and each column the four-loop result. “Sample only” means that the first try missed and a later sample solved the problem.

| Two loops ↓ / Four loops → | First try | Sample only | No win | Total |
|---|---:|---:|---:|---:|
| First try | 33 | 1 | 2 | 36 |
| Sample only | 4 | 7 | 4 | 15 |
| No win | 0 | 2 | 191 | 193 |
| Total | 37 | 10 | 197 | 244 |

Both depths solved 45 problems and missed 191. Of the other eight, six were solved only at two loops and two only at four. The counts apply to these runs with this attempt budget. The same number of attempts at two depths can cost different amounts of compute.

## Reproduce the comparison locally

From the root of the current repository, use Python 3.10 or newer with no dependencies. Pick any ID from the table with `--example`.

```sh
python scripts/compare_loop_depths.py
python scripts/compare_loop_depths.py --example mathd_algebra_35
python scripts/compare_loop_depths.py --example mathd_algebra_123
python scripts/compare_loop_depths.py --example induction_sum_odd
python scripts/compare_loop_depths.py --json
```

The [script](../scripts/compare_loop_depths.py) checks the file hash, recomputes the counts from the saved winners and prints a direct link to the selected comparison. JSON output uses `null` for a missing win. The [tests](../tests/test_loop_depths.py) check the eight IDs, the transition table and the example output. These commands do not run inference or Lean. The [earlier nine-run release](https://github.com/mateo627/ai-research-pretraining-datasets/releases/tag/lean-eval-v1.0.0) supplies the same raw scorecard. The comparison script was added afterward.

## What I’d test next

My hypothesis is that four loops repeat more of the same attempts on first-try misses. I’d first restrict the diagnostic to the problems missed on the first try at **both** depths. I’d use the same checkpoint, prompts, sampler and seed schedule, save every candidate and verifier response, and compare distinct proof texts and repeated errors per problem over several seeds. Similar repetition rates would weaken that explanation.

For a fairer performance comparison, I’d use the [matched-compute plan](../scripts/f02_mc01/README.md) and reserve fresh problem families for confirmation. I’ve already inspected this test set.
