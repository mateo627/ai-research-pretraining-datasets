# From HyperAgents and RSI-Compass to a Lean experiment

**The most useful question for RECUR is how to choose the next attempt.** In the RSI-Compass report, changing the workflow used with GLM 5.3 Flash raised the Decision20K score by 8.27 points. Transferring that workflow to Mixed40K cost 2.82 points. That makes it worth retaining alternatives and measuring the cost of committing to a single strategy. The reported results cover one round of improvement to the researcher.

We checked the sources on December 15, 2026. [RSI-Compass v1](https://arxiv.org/abs/2612.18769v1) was submitted on December 11. The PDF is dated December 14. The framework is v0.1. Individual tasks have their own versions.

## What we verified

The data file behind the [public leaderboard](https://hypervolve-ai.github.io/rsi-compass/) matched [data.js at revision 00e8ae5](https://github.com/hypervolve-ai/rsi-compass/blob/00e8ae5f1a7087c909fd7343215ca272b1e0c40f/leaderboard/site/data.js) byte for byte. Its JSON also agreed with `data.json` and 155 fields in the three [evolution entries](https://github.com/hypervolve-ai/rsi-compass/tree/00e8ae5f1a7087c909fd7343215ca272b1e0c40f/leaderboard/entries/evolution). These files represent the same results. We recomputed the published aggregates without rerunning training or auditing individual trajectories.

* [60 static results](recalculated/tier0.csv) cover six systems and ten tasks. Gemini 4 Neon led six tasks. Opus 5.5 and DeepSeek V4.1 Flash 1017 tied on BioHarness-Omics, giving eleven first-place finishes when ties count.
* [25 computable changes](recalculated/tier1.csv) agree with Table 5 of the report to two decimal places. All five Skills Evolve scores on the original tasks were missing. We left those cells empty.
* [Second-round status](recalculated/check.json) lists HyperAgents and Skills Evolve as pending. Hill Climb has no entry at this level. No recursive comparison provides all four required values.

| Family | HyperAgents change on base task | HyperAgents change on neighboring task | Skills Evolve on neighboring task | Hill Climb on neighboring task |
| --- | ---: | ---: | ---: | ---: |
| Post-training | +5.61 | +10.00 | +6.40 | +7.60 |
| JEV | +8.27 | −2.82 | +3.60 | −5.59 |
| Protein modeling | +3.41 | +11.89 | +6.11 | +11.79 |
| DualBrain | +13.15 | +5.09 | +0.27 | +6.09 |
| BioAnalysis | +13.33 | +1.58 | +0.78 | +1.84 |

Each change uses unmodified GLM on **the same task and version** as the baseline, starting from the target's initial state. On Mixed40K, for example, the difference is 52.96 − 55.78. The 15 transfer cells cover five families and three methods. Thirteen are positive. The methods share problems and controls, so that fraction cannot estimate the probability of success on new problems. Each family uses its own metric. We do not average across families.

On Decision20K, GLM rose from 43.94 ± 4.21 to 52.21 ± 0.21. Gemini scored 51.35 ± 0.52 and GPT-6.2 Sol scored 48.34 ± 2.83. The mean advantage over Gemini was 0.86. With eight replicates per condition, the published standard deviation fell by a factor of about twenty. We lack the seed-level pairs needed to estimate a paired advantage. On BioHarness-Omics the score of 93.33 belongs to **Hill Climb**. HyperAgents scored 91.11 and the strongest static systems scored 88.89.

## How the optimization works

In [Hyperagents v2](https://arxiv.org/abs/2603.19461v2), Zhang and colleagues describe DGM-H. A task agent attempts the problem. A meta-agent proposes changes based on previous runs. An archive of variants lets the system explore several development paths. The meta-agent itself can be edited. In the main experiments, the authors supply the parent-selection rule and keep the evaluator outside the editing process. [Meta's execution loop](https://github.com/facebookresearch/HyperAgents/blob/59a68f672dfb92c74aeb7e61535d776fb36e172d/generate_loop.py) includes controls that disable components.

The most informative ablation transferred agents from paper review and reward design to **grading** olympiad solutions. At 50 iterations the authors report an imp@50 improvement of 0.620 for transferring only the meta-agent, 0.630 for both agents, 0.100 for the task agent and 0.000 without transfer. They held the transferred meta-agent fixed. This supports evaluating the contribution of the improvement procedure itself. Grading solutions and proving theorems require different skills.

RSI-Compass tests another setting. It freezes the researcher model's weights while changing skills or workflows. In a training task, the **target model** may change. Section 3 and the [Skills Evolve design](https://github.com/hypervolve-ai/rsi-compass/blob/00e8ae5f1a7087c909fd7343215ca272b1e0c40f/docs/design/skills-evolve.md) describe the isolated container and reference method's 60-minute budget, reduced to 45 minutes on ProteinGym. The public HyperAgents entry does not specify that budget. The published scores alone cannot rule out all leakage.

## A test for RECUR

The [local Lean protocol](PROTOCOL.md) compares a fixed suggestion with a memory of successes by statement type. The selector cannot edit the verifier, statements, splits or attempt limit. To measure a second update, we compare two branches using the same D2 set and evaluate four versions on a held-out set E.

```text
control gain   = E(R2 starting from R0) − E(R0)
treatment gain = E(R2 starting from R1) − E(R1)
difference     = treatment gain − control gain
```

Strict improvement along the treatment path also matters. A positive difference might reflect available memory or changes in task difficulty. Attributing it to the policy update algorithm requires controls that separate those effects. This experiment does not run DGM-H or certify an official Tier 2 result.

## Versions, access and reproduction

Five version identifiers in the results differ from the catalog. The leaderboard declares them compatible. Both JEV tasks were measured on 0.1.1 while the catalog lists 0.2.0. [RSI-Compass code](https://github.com/hypervolve-ai/rsi-compass/blob/00e8ae5f1a7087c909fd7343215ca272b1e0c40f/LICENSE) is distributed under Apache-2.0. The [Hugging Face assets](https://huggingface.co/datasets/hypervolve-ai/rsi-compass-assets) are gated and carry separate terms. [Meta's implementation](https://github.com/facebookresearch/HyperAgents/blob/59a68f672dfb92c74aeb7e61535d776fb36e172d/LICENSE.md) uses CC BY-NC-SA 4.0, which restricts commercial use. We excluded that code from the training set.

From this directory with Python 3.10 or later, run `python audit_compass.py --fetch verification` and compare `verification` with `recalculated`. A local copy of `data.js` can replace `--fetch`. The script verifies SHA-256 before parsing the data as JSON. It never executes JavaScript. See [sources.json](sources.json) for revisions, sources and hashes.

## Experimental check

In the [local proof-repair trial](RESULTS.md), the two final policies solved exactly the same 13 of 21 cases. This comparison distinguishes recovery after a first-round decline from a lasting benefit of accumulating experience.
