# Recursive self-improvement and the two F01 updates

**F01 improved its first answer on miniF2F-v2s.** Greedy wins rose from 27 to 35 out of 244 over two updates. Seven of the nine new greedy wins came from problems EI1 had already solved by sampling. The open question is whether an updated teacher can make an identical student learn more than a frozen teacher at the same cost.

See [the paired theorem analysis and proposed frozen-weight experiment](RECUR_CONTINUAL_LEARNING.md) for the distribution of gains across families and a separate test of proof memory.

## What the feedback equation measures

Jones et al., [*Recursive Self-Improvement and the Pace of AI Progress*](https://www.anthropic.com/research/working-papers/2026-04), Anthropic Institute Working Paper 2026-04, 10 December 2026, model the rate at which AI helps researchers develop more capable AI.

[Equation (1), p. 4](https://www.anthropic.com/research/working-papers/2026-04/recursive-self-improvement-and-the-pace-of-ai-progress.pdf#page=4) summarizes the strength of feedback relative to the increasing difficulty of progress. Calling this ratio $F$ gives

$$
F = \frac{\lambda s_K \theta}{\beta}.
$$

| Symbol | Meaning in the paper |
| --- | --- |
| $\lambda$ | Elasticity of the flow of new ideas with respect to research inputs |
| $s_K$ | Elasticity of the research input with respect to compute |
| $\theta$ | Sensitivity of the slowest-improving research task to capability gains in the uneven-progress model |
| $\beta$ | How strongly existing capability makes further proportional improvements harder |

In the paper's stylized model, sustained feedback above the $F=1$ boundary produces explosive growth. Below it, automation can still speed up research. The threshold concerns the dynamics of research productivity. A benchmark win ratio such as $35/27$ cannot estimate $F$.

[Equation (14), p. 21](https://www.anthropic.com/research/working-papers/2026-04/recursive-self-improvement-and-the-pace-of-ai-progress.pdf#page=21) allows tasks to improve at different rates.

$$
\frac{d\ln g_{Q_t}}{dt}
= \lambda g_{\kappa_t}
+ \left(\lambda s_{K_t}\bar{\theta}_t - \beta\right)g_{Q_t}.
$$

Here $g_{Q_t} = \dot Q_t / Q_t$ is the growth rate of capability. The left side measures how fast **that growth rate** changes. The first term captures growth in external inputs such as compute and human research effort. The second combines automation gains with increasing difficulty. Positive automation effects can coexist with slowing progress.

The distinction between $\bar{\theta}_t$ and $\theta$ matters. For a task $i$ receiving compute $K_{it}$ out of total compute $K_t$, the current average is

$$
\bar{\theta}_t = \int_0^1 \frac{K_{it}}{K_t}\theta_i\,di.
$$

The weights can change as research shifts between tasks. In the paper's long-run case, compute shifts toward the slowest-improving tasks and $s_{K_t}$ approaches one. Equation (15) then gives the condition $\lambda\theta > \beta$.

## What the two updates measured

EI1 is the starting checkpoint. [EI2](../checkpoints_metadata/ei2_mega_training_summary.json) and [EI3](../checkpoints_metadata/ei3_mega_training_summary.json) each added 400 optimizer steps and 104,857,600 tokens across the full training mixture. The [harvest audit](../research_and_audits_2026/audit_wave10_final_ei1_ei2_ei3_proof_replay_astra_xhigh.md) identifies the teachers as flat EI1 for the first update and Loop-EI2 for the second. Training tokens matched, but generation and verification workloads differed.

| F01 scorecard | Greedy wins /244 | Greedy accuracy | Wins in up to four attempts /244 | Greedy wins outside the fixed tactic's coverage /217 |
| --- | ---: | ---: | ---: | ---: |
| [EI1](../checkpoints_metadata/external_eval_w15_ei1_mega/f01_wave15_extended_scorecard.json) | 27 | 11.07% | 40 | 13 |
| [EI2](../checkpoints_metadata/external_eval_w15_ei2_mega/f01_wave15_extended_scorecard.json) | 32 | 13.11% | 42 | 14 |
| [EI3](../checkpoints_metadata/external_eval_w15_ei3_mega/f01_wave15_extended_scorecard.json) | 35 | 14.34% | 45 | 16 |

- **First-answer reliability.** EI3 retained 26 of EI1's 27 greedy wins, gained nine and lost one. Seven gains moved from sampled to greedy. The other two had no recorded EI1 win within four attempts. All nine gains were in MathD algebra or number theory.
- **Sensitivity to the task set.** A separate Lean 4.34.1 run applied `decide +kernel` without a model to every pinned [miniF2F-v2s test statement](https://github.com/roozbeh-mohit/miniF2F_v2/blob/905eca84f37cf38a49ec54f0f03e7bf99b510168/datasets/miniF2F_v2s.jsonl). It closed 27 goals. The last column excludes those same 27 IDs at all three checkpoints, regardless of the tactic the model chose. Six statements produced syntax errors in this environment. All six stayed in the denominator and had no recorded win.
- **Why the direction changes.** The full-panel increments were +5 then +3. Outside the fixed tactic's coverage they were +1 then +2. Using greedy counts as a descriptive proxy gives $\ln(32/27) \approx 0.170$ and $\ln(35/32) \approx 0.090$ per update on the full panel. Two increments on a bounded benchmark cannot identify the paper's parameters or establish acceleration.

<details>
<summary>Recompute the table and paired changes from the checked-in scorecards</summary>

Run this Python snippet from the repository root. It uses the observed fixed-tactic IDs as input. It recomputes the aggregates without rerunning Lean or the models. The fixed-tactic check used Mathlib at `d13f23b723b8a846827a245b89c10fc7d3f11612` and a 200,000-heartbeat limit. A pass required no Lean errors and an axiom report limited to `propext`, `Classical.choice` and `Quot.sound`.

```python
import json
from math import comb
from pathlib import Path

fixed = {"amc12a_2009_p2", "mathd_algebra_190", "mathd_algebra_462"}
numbers = (30, 37, 45, 64, 81, 101, 102, 132, 149, 155, 169, 188,
           202, 211, 236, 252, 269, 403, 466, 629, 640, 690, 739, 961)
fixed.update(f"mathd_numbertheory_{n}" for n in numbers)
greedy, solved = {}, {}
for i in (1, 2, 3):
    folder = Path("checkpoints_metadata") / f"external_eval_w15_ei{i}_mega"
    file = folder / "f01_wave15_extended_scorecard.json"
    model = json.loads(file.read_text(encoding="utf-8"))["models"][f"F01_EI{i}_MEGA"]
    panel = model["minif2f_v2s_test"]
    greedy[i] = {r["id"] for r in panel["solved_records"] if r["greedy_solved"]}
    solved[i] = set(panel["solved_ids"])
    print(i, len(greedy[i]), f"{len(greedy[i])/panel['n']:.2%}",
          len(solved[i]), len(greedy[i] - fixed))

gained = greedy[3] - greedy[1]
print("Kept, gained, lost", len(greedy[1] & greedy[3]), len(gained),
      len(greedy[1] - greedy[3]))
print("Previously sampled only", len(gained & solved[1]))

# Compare paired wins using the exact two-sided McNemar test.

def paired(before, after):
    wins, losses = len(after - before), len(before - after)
    discordant = wins + losses
    tail = sum(comb(discordant, i) for i in range(min(wins, losses) + 1))
    p = min(1.0, 2 * tail / 2**discordant)
    return wins, losses, round(p, 4)

for label, excluded in [("All", set()), ("Outside tactic coverage", fixed)]:
    for metric, sets in [("Greedy", greedy), ("Within four", solved)]:
        print(label, metric, paired(sets[1] - excluded, sets[3] - excluded))

for sets in (greedy, solved):
    other = [{x for x in sets[i] if not x.startswith("mathd_")} for i in (1, 2, 3)]
    print("Outside MathD", list(map(len, other)), "Same IDs", other[0] == other[1] == other[2])
print("EI3 first-try wins first solved at EI2", sorted((greedy[3] - solved[1]) & solved[2]))
print("EI3 first-try wins missed by both earlier checkpoints", sorted(greedy[3] - solved[1] - solved[2]))
print("EI1 wins lost by EI3 within four", sorted(solved[1] - solved[3]))
print("EI2 wins lost by EI3 within four", sorted(solved[2] - solved[3]))
```

</details>

## Proposed RECUR test at matched cost

The [F04 teacher comparison](RECUR_ATTEMPTS.md#experiments-after-the-rerun) isolates the effect of a growing archive by keeping the reader and selector fixed. The broader experiment below allows the teacher and selector to change together.

This is a proposed experiment. The scorecards above do not contain the required control arm.

1. Clone the same student for each arm. In B, freeze the initial teacher and its example selector. In C, update the teacher and selector using only prior training evidence. Both arms generate new examples from the same fresh training pool. If the teachers initially coincide, use that step as a parity check.
2. Match the student optimizer, sampling budget, verification rules and total cost. Include teacher updates, rejected candidates, Lean checks and student training. Keep evaluation families separate from training and hide pre-update scores from the learners.
3. For each sealed family $f$ and arm $a$, define $\Delta_{a,f,t}$ as the change in greedy accuracy from before to after update $t$. At the same cumulative cost, average the paired differences equally across the $m$ families.

$$
D_t = \frac{1}{m}\sum_{f=1}^{m}
\left(\Delta_{C,f,t}-\Delta_{B,f,t}\right).
$$

A reproducibly positive $D_t$ across fresh families and training seeds would support an advantage for the updated teaching process. Report uncertainty across families and seeds. To study acceleration separately, track that advantage on difficulty-matched cohorts and measure the cost of reaching a fixed accuracy. $D_t$ is a local experimental contrast. It does not establish that the paper's feedback ratio exceeds one.
