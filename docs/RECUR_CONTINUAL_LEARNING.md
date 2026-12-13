# From reliable first answers to continual mathematical learning

**Historical finding.** Across two updates, F01 improved its first answer on miniF2F-v2s. Every additional solve within four attempts came from MathD. The other 114 targets had exactly the same winning IDs at all three checkpoints.

**Open question.** Can a frozen 1.5B prover use its own past, verified proofs to solve new theorem families and retain earlier skills? F03 below proposes a controlled experiment. No F03 scores have been measured here.

[Downloadable proof explorer](RECUR-EI1-EI3.html) · [Recompute the paired counts](RECUR_RSI_FEEDBACK.md#what-the-two-updates-measured) · [Independent replay audit](../research_and_audits_2026/audit_wave10_final_ei1_ei2_ei3_proof_replay_astra_xhigh.md)

Download the HTML with GitHub's **Download raw file** button and open it locally. Filter by change, search a theorem ID or exclude the fixed tactic's wins. Expand any row to inspect the recorded winning scripts, candidate slots and a link to the benchmark statement. The analysis uses the [archived repository revision](https://github.com/mateo627/ai-research-pretraining-datasets/tree/94c2b01a9e500c76431f13dff7b6f8b05c2ab4bb) and [pinned test split](https://github.com/roozbeh-mohit/miniF2F_v2/blob/905eca84f37cf38a49ec54f0f03e7bf99b510168/datasets/miniF2F_v2s.jsonl). It requires no model weights or inference.

## What changed over two updates?

Each cell gives **greedy wins / wins within four attempts**. The four attempts comprise one greedy candidate and three sampled candidates. The last row overlaps the other rows.

| Panel | Targets | [EI1](../checkpoints_metadata/external_eval_w15_ei1_mega/f01_wave15_extended_scorecard.json) | [EI2](../checkpoints_metadata/external_eval_w15_ei2_mega/f01_wave15_extended_scorecard.json) | [EI3](../checkpoints_metadata/external_eval_w15_ei3_mega/f01_wave15_extended_scorecard.json) |
| --- | ---: | ---: | ---: | ---: |
| Full test split | 244 | 27 / 40 | 32 / 42 | 35 / 45 |
| MathD | 130 | 24 / 35 | 29 / 37 | 32 / 40 |
| Outside MathD | 114 | 3 / 5 | 3 / 5 | 3 / 5 |
| Outside fixed tactic coverage | 217 | 13 / 20 | 14 / 22 | 16 / 23 |

The 35 first-try wins at EI3 break down into four disjoint groups.

- **26** were already first-try wins at EI1.
- **7** were solved only by sampling at EI1. For example, `mathd_algebra_15` moved from sampled to greedy with the same winning script, `simp [h₀ 2 6]`.
- **1**, `mathd_algebra_119`, first succeeded through sampling at EI2 and succeeded greedily at EI3.
- **1**, `mathd_numbertheory_211`, had no earlier recorded win. Lean's fixed `decide +kernel` tactic also closed it.

EI3 retained 26 of EI1's 27 greedy wins and all 40 of its four-attempt wins. Yet it missed two targets solved at EI2, `mathd_algebra_37` and `mathd_algebra_123`. Endpoints alone can hide losses between adjacent checkpoints.

On the [other evaluation panels](../research_and_audits_2026/audit_wave10_final_ei1_ei2_ei3_proof_replay_astra_xhigh.md#six-stage-scorecard-and-checkpoint-lineage), all327 dev totals moved from 9 to 11 to 11 out of 327 with 16 attempts. ProofNet-Verified moved from 2 to 2 to 3 out of 364 with four attempts. The audit reports two successful fresh Lean replays of each of the 59 final EI3 winners across the three panels. The present comparison reuses the recorded results.

### Sensitivity to the evaluation set

The exact two-sided McNemar tests below use the IDs whose outcome changed between EI1 and EI3. The restricted comparison removes the same 27 targets solved by a fixed tactic in a separate run, irrespective of the model's script. Six statements with syntax errors remain in the denominator.

| Outcome | Gained | Lost | Unadjusted p |
| --- | ---: | ---: | ---: |
| Greedy | 9 | 1 | 0.0215 |
| Within four attempts | 5 | 0 | 0.0625 |
| Greedy outside tactic coverage | 4 | 1 | 0.3750 |
| Within four outside tactic coverage | 3 | 0 | 0.2500 |

These retrospective comparisons share targets and have no multiple-testing correction. Related theorems can be correlated. Four misses leave open whether a larger search would succeed. The most defensible interpretation is improved first-answer reliability concentrated in MathD. The [training audit](../EXPERIMENTS_REPORT.md) also reports concentrated tactic templates and heavy example reuse. Testing transfer requires new, sealed families.

## What can recurrent exploration contribute?

The [attempt-by-attempt audit](RECUR_ATTEMPTS.md) separates the two recurrent runs from the pool that includes flat EI3. It includes a [local paired rerun](RECUR_ATTEMPTS.md#local-ei3-rerun) and a separate [LeanNTBench transfer check](RECUR_ATTEMPTS.md#leanntbench-transfer).

Two experiments involve different checkpoints and answer different questions.

| Evidence | Observed outcome | Limit |
| --- | --- | --- |
| [Loop-EI3 evaluation](../EXPERIMENTS_REPORT.md) | The flat parent solved 45/244, R=2 solved 51 and R=4 solved 47. Their union covered 55. | The historical parent and recurrent samplers differed. The union uses multiple runs. A paired R=1 bypass run with the same settings is still needed. |
| [Loop-EI2 as a teacher for EI3](../research_and_audits_2026/audit_wave10_final_ei1_ei2_ei3_proof_replay_astra_xhigh.md#round-3-depth-attribution) | Of 979 targets, 339 had a verified proof. Of these, 283 had an R=1 proof and 56 succeeded only at recurrent depths, including 18 only at R=4. | The recorded slates contained 6, 6 and 4 candidates at R=1, 2 and 4. These counts describe the sampled slates. A cost-matched flat teacher could find additional proofs. |

The distinction matters. Recurrence could help generate diverse examples even if a deployed solver gains little from extra depth. Comparing only the two retained proofs per target would have counted 70 recurrent-only targets. Rechecking the raw candidates found 14 additional R=1 successes. Preserve every attempt and its provenance before filtering.

## Proposed F03 experiment · frozen weights and proof memory

### Nicholas Gannon on in-context learning

> Weight updates are not required for effective continual learning. In context learning is sufficient.

— [Nicholas Gannon (@NicholasGanno12)](https://x.com/NicholasGanno12), X, 12 December 2026. The wording and date come from a screenshot of the post. The link opens the author’s profile.

Gannon’s personal hypothesis motivates F03. See [Related work](#related-work) for Google DeepMind’s published studies. EI1–EI3 involved weight updates, so those results cannot establish either claim.

F03 tests whether a frozen prover can use past experience to solve unfamiliar theorem families while retaining earlier skills. An external archive stores verified proofs across sessions, and a retriever selects examples for each prompt. A positive result would support continual learning without weight updates in this system. It would leave open whether in-context learning alone suffices without that archive and retriever.

**Primary question.** Does a growing archive of verified experience improve first-try generalization over a static archive at a fixed prompt budget? A second question asks whether the benefit changes with recurrent depth.

### Where the AlphaGo analogy applies

In a separate exchange on X, Jerry Tworek asks about starting from scratch. Noam Brown questions whether that would be desirable. Demis Hassabis suggests trying an AlphaGo-like approach first and urges caution about going further. This paraphrases the supplied screenshot. Their exchange motivates a comparison and makes no claim about RECUR.

[DeepMind's account](https://deepmind.google/research/alphazero-and-muzero/) distinguishes AlphaGo's use of human games from AlphaZero's learning through self-play from the rules. Gannon's hypothesis asks a different question. Where does experience persist once a trained model starts solving new problems?

| Change one thing | What stays fixed | Evidence to look for |
| --- | --- | --- |
| Increase R within a proof attempt | Checkpoint, prompt and random draws | Additional verified wins and losses at measured cost |
| Grow the proof archive between sessions (F03) | Weights, retriever and example budget | New families solved more often, with earlier skills retained |
| Train a student on verified proofs | Initial student, training budget and evaluation prompts | Gains that survive removing the archive |
| Improve the writer's access to experience (F04) | Fresh reader, selection rule and teaching budget | The writer supplies better examples for unseen reader tasks |

RECUR inherits a pretrained model, human-authored statements and a mathematical library. Its closest parallel to AlphaGo is the use of prior knowledge followed by feedback. Lean checks a candidate against a supplied goal. It does not act as an opponent, select a useful curriculum or certify that a later solver learned from the proof. A frozen reader can benefit from an archive even if the writer never improves. The [teacher comparison](RECUR_ATTEMPTS.md#experiments-after-the-rerun) tests that distinction. Starting from random weights would be a separate project.

### A. Establish a paired baseline

1. Pin the EI3 parent, Loop-EI3 adapter, tokenizer, [wrapper](../f02_recurrent/architecture.py), [sampler](../f01_heavy_train_scripts/lean_sampling.py), verifier and hardware. Freeze all weights, including adapters. Verify that the public R=1 bypass reproduces the parent with the same prompts, order and candidate slots. Stop on a mismatch.
2. Run every condition at R=1, R=2 and R=4. The four-layer block in the 28-layer model gives 28, 32 and 40 layer visits. Measure actual cost. Repeat visits activate trained adapters, so include an adapter-disabled ablation before attributing a change to depth alone.
3. Compare both equal candidate counts and equal total cost. For the former, use one greedy answer and three samples, temperature 0.7, top-p 0.95 and no top-k cutoff for samples. Pair target and slot random streams across arms. For the latter, count archive construction, retrieval, prompt processing, decoding, rejections and verification. Predefine the budget and stopping rule before scoring.

| Context condition | R=1 | R=2 | R=4 | Purpose |
| --- | :---: | :---: | :---: | --- |
| No examples | ✓ | ✓ | ✓ | Parent and depth baselines |
| Unrelated verified proofs | ✓ | ✓ | ✓ | Control for format and added tokens |
| Static relevant proofs | ✓ | ✓ | ✓ | Measure retrieval from a fixed archive |
| Growing verified archive | ✓ | ✓ | ✓ | Measure the incremental value of new experience |

### B. Separate learning from lookup

- Freeze disjoint experience and evaluation families before selection under the [quality protocol](QUALITY_PROTOCOL.md). Screen statement variants, aliases, near duplicates and equivalent reformulations. Keep all evaluation outcomes out of the archive and retrieval policy. Treat the historical panel as exploratory.
- Start the static and growing conditions from the same archive. Use one frozen writer and a predetermined experience stream to create read-only snapshots shared across depths. Admit only verified training proofs. Freeze the selector, preserve the target prompt, check for truncation and match example-token budgets across nonempty conditions. Keep Lean imports and definitions identical. Prior proofs appear only as examples, without adding callable lemmas.
- Evaluate fresh sessions before and after each block. One possible order is arithmetic, algebra, number theory, combinatorics, analysis and abstract algebra. Counterbalance the order across runs. Revisit earlier families and test unseen families. Include removal and restoration of the same memory snapshot in clean sessions. Restoration tests dependence on stored experience. Transfer requires gains on fresh tasks.
- Keep compiler repair and multi-turn search in separate conditions. Score the first complete proof before exposing any verifier feedback. Count timeouts and invalid attempts. Require the pinned Lean checker, independent replay and an explicit axiom allowlist.

### C. Measure the memory benefit at each depth

Let $P(R,M)$ be first-try verified accuracy averaged equally across held-out families at depth $R$ with memory condition $M$. Let $G_t$ be the growing archive after block $t$ and $S$ its initial static snapshot.

$$
B_t(R) = P(R,G_t) - P(R,S)
$$

$$
I_t(R) = B_t(R) - B_t(1), \qquad R \in \{2,4\}.
$$

A positive $B_t(R)$ supports a benefit from accumulated examples over fixed retrieval. A positive $I_t(R)$ means the recurrent configuration obtained a larger benefit than R=1. Also report the original no-memory contrast by substituting the empty archive for $S$. That contrast includes the effect of having any examples at all.

Before running, fix the primary depth, endpoint, seeds, family weights, minimum meaningful effect, cost cap and uncertainty procedure. Report paired outcomes and uncertainty across families and seeds, retention on earlier families, forward transfer, verified solves per GPU-hour and proof diversity. Include negative results and full cost accounting.

## What would justify a stronger claim?

A memory effect on held-out families with sustained retention would support continual learning by the system. A separate [frozen-teacher comparison](RECUR_RSI_FEEDBACK.md#proposed-recur-test-at-matched-cost) tests whether an updated teacher can train an identical student more effectively under the same total budget. That question remains open even if F03 succeeds.

## Related work

- [Algorithm Distillation](https://arxiv.org/abs/2210.14215) and [Many-Shot In-Context Learning](https://deepmind.google/research/publications/88349/) motivate learning from interaction histories and examples.
- [In-context proof learning in Lean](https://arxiv.org/abs/2509.14274) and [LeanContext](https://arxiv.org/abs/2611.08277) motivate comparing relevant examples with matched alternatives in a fixed verification environment.
- [Sample-Efficient In-Context Adaptation via Sleep](https://arxiv.org/abs/2611.32802) studies a separately pretrained recurrent mechanism. Its reported efficiency gains cannot be assumed for Loop-EI3.
- [Are Self-Evolving Agents Continual Learners?](https://arxiv.org/abs/2610.25858) motivates testing how well earlier skills survive changes in the task stream.
