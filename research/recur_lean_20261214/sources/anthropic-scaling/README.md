# Two feedback loops in AI research

**On Anthropic's task, a single Opus 5.5 agent achieved a larger training-step speedup than four Opus 5 agents.** A team of four running Opus 5.5 performed best among the four configurations. Two questions remain open. Do these changes improve successor models? Does a new way of coordinating the agents transfer to other tasks?

[Wang, Favaro and Clark, The Anthropic Institute, December 15, 2026](https://www.anthropic.com/institute/scaling-agents#how-agent-teams-scale-in-controlled-settings-of-ai-rd-and-science) · [Full report, pp. 15–16](https://assets.claude.com/0cc541ea7ca88ae952caee54060fba473d45947d.pdf#page=15) · [One-page summary](https://assets.claude.com/cf59910693c2c7a052a0ba62959907ca1ec2fcc3.pdf) · [Recomputed data](results.json)

## How long does the optimized step take?

The team modifies code to accelerate **one repeated operation in a training run**. The time allotted to the team differs from the duration of the optimized step. If the original operation took 100 ms, the rounded speedups in the text would imply the following illustrative times.

| Model | One agent | Four agents | Step time with one | Step time with four |
| --- | ---: | ---: | ---: | ---: |
| Opus 5 | ≈1.2× | ≈1.4× | 83 ms | 71 ms |
| Opus 5.5 | ≈1.9× | ≈2.2× | 53 ms | 45 ms |

Figure 12 follows four-agent teams for three hours. The chart data give final speedups of 1.0839× for Opus 4.8, 1.3934× for Opus 5 and 2.1782× for Opus 5.5. The paragraph accompanying the feedback diagram gives the single-agent values. The report does not publish individual replicates or uncertainty bars for the four-way comparison.

To estimate the impact on a full training run, we need to know how much of it the operation occupies. If it accounted for 40%, a 2.2× speedup on that part would yield 1 ÷ (0.6 + 0.4 ÷ 2.2) ≈ 1.28× overall.

## Do the improvements reinforce each other?

Increasing team size multiplies speedup by 1.167 with Opus 5 and 1.158 with Opus 5.5. Switching models multiplies speedup by 1.583 with one agent and 1.571 with four. The ratio of the two relative team effects is approximately **0.9925**. On an additive scale, the difference in differences between speedup factors is +0.1. The interpretation depends on the scale.

If the paragraph rounded each value to the nearest tenth, rounding alone could put the ratio anywhere between 0.874 and 1.126. This sensitivity range measures arithmetic uncertainty from rounding. It has no statistical confidence level.

The four cells vary model and team size. The diagram's second loop proposes that teams can build **better coordination software**. Varying headcount does not isolate software quality. A ratio close to one on a single task also leaves open the possibility of feedback across future model generations.

## Three more checks

- **Figure 9, Mythos 5.** Five agents achieved 1.5379× at three hours and twenty achieved 1.8877×. The twenty-agent team reached or exceeded 1.5379× at the 1.3833-hour observation. The five-agent team had reached that level by 2.625 hours. The ratio of times to that threshold is 1.90×. The ratio of final speedups is 1.23×. These answer different questions.
- **Figure 10, Fable 5.2.** The 14 exponents in the time–team size relationship range from 0.38 to 0.91 with a median of 0.67. The two mathematical proof tasks yielded 0.87 and 0.90. Those are useful precedents for studying how to divide the work, but two tasks are too few to set an exponent for Lean. The fitted relationship is T(n) = W / n^λ. The report also considers a fixed setup time.
- **Figure 11, Fable 5.2.** Moving from 10 agents to 100 cut time to 50% of the reference score from 12.32 hours to 2.90 hours while using 2.55× as many output tokens. At 95%, the corresponding times were 142.47 hours and 13.61 hours with 1.14× as many tokens. These ratios come from aggregate charts. Token counts alone do not establish dollar costs or GPU hours.

## What to test in RECUR

1. **Data and model.** Freeze a set of problems with disjoint families. Train a baseline selector and another on verified repairs. Hold the compiler, budget and evaluation set constant. Count original statements solved and check for leakage through equivalent versions.
2. **Software.** Hold the selector fixed. Compare isolated requests against a shared queue of lemmas and modules keyed by signature, toolchain and context digest. Two requests for the same name can have different dependencies. Count attempts, repeated modules, waiting time and CPU time to the same threshold.
3. **Joint effect.** Cross the two conditions and reserve a second project for transfer. Test whether gains persist in the next project and whether the system learns to change its own rule. The report describes a queue built during a proof task but gives no quantitative ablation of that queue. RECUR can first measure dependency overlap with one coordinator.
4. **Levels of improvement.** InfiLoop mixes states within one inference. Sleep refines memory over completed windows. New training data can improve a selector between runs. Anthropic's diagram describes research across model generations. A gain at one level gives no guarantee of a gain at another.

## Reproduction

Run `python audit_scaling.py > actual.json`. The program reads public data from five charts without running JavaScript, computes the ratios and reports the CSV digests. It also accepts a path to saved HTML. Presentation elements on the site may change without altering the series.

The SHA-256 of the full report we consulted is `30ed5f8a2457f4fdbbf52b45ae0c93336acbd25393e40c0ceb0501dd582afd88`. The calculations apply to that publication. We did not run Anthropic's internal infrastructure.
