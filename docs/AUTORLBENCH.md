# AutoRLBench

[Public benchmark](https://thinking-space.ai/AutoRLBench/) · [Contribution guide](https://thinking-space.ai/AutoRLBench/contribute.html) · [Pinned source](https://github.com/Thinking-Space/AutoRLBench/tree/d5e48021b5f7aa0368d95a6ccfad616e9551afbe)

AutoRLBench measures whether an agent can diagnose a recorded RL run and, where supported, repair it. Use it to evaluate the agent investigating a failed training run. Keep these scores separate from F02-REC proof success, RECUR-JEPA prediction accuracy and Lean verification. Keep task workspaces, reference fixes, grading rubrics and traces out of training, retrieval and agent context.

## Start with local checks

Use Python 3.11+ and recent Git on Linux or WSL2 from this repository's root. The first command fetches the public harness and task snapshots into the ignored `runs/AutoRLBench/` directory. Allow about 1.5 GiB for this checkout. It contains third-party code and logs. Review the source before running it. The harness is Apache-2.0 and individual workspaces retain their upstream licenses.

```bash
python scripts/auto_rl_bench.py fetch
python scripts/auto_rl_bench.py list --domain math
python scripts/auto_rl_bench.py validate > runs/autorlbench-validation.json
```

The last two commands work offline without Docker, weights, an API key or an accelerator. Validation invokes upstream's strict validator on every selected package. Check the exit code and the JSON fields `valid` and `total`. A valid package says nothing about an agent's performance.

To select a different location, put `--checkout /path/to/AutoRLBench` **before** the command. Use a fresh destination or a clean checkout at the [registered revision](../UPSTREAM_REPOSITORIES.json). The runner checks the commit, tracked inputs and unexpected files, including ignored files outside the upstream model, dataset and output directories. It never resets an existing checkout. Keep your Python environment outside that directory.

## Hardware and task selection

There is no default GPU limit. The following counts come from `task.toml` and the evaluation directories at the pinned revision. The Solution column is a subset of Issue.

| Declared GPUs | Issue | Solution |
| --- | ---: | ---: |
| 0 | 6 | 0 |
| 1 | 20 | 13 |
| 2 | 6 | 2 |
| 4 | 4 | 3 |
| 8 | 8 | 3 |
| Unspecified | 1 | 1 |
| **Total** | **45** | **22** |

```bash
python scripts/auto_rl_bench.py list --level issue --max-gpus 0
python scripts/auto_rl_bench.py list --level solution --domain math
python scripts/auto_rl_bench.py validate --task data/qwen25_gsm8k_grpo
```

`--max-gpus` filters by the task's declared GPU count. It excludes unknown counts and does not resize a recipe, reserve a device or check VRAM. Each listing includes the stack and pinned image. Review the launch script for unspecified counts before using upstream directly. Even tasks declaring zero GPUs may download models during preparation.

**Agent and judge inference.** Choose hardware supported by your serving stack. In particular, the saved-answer path below can use any accelerator behind a compatible Chat Completions endpoint. The provider must support the evaluator's JSON responses. Keep model, judge, task revision, prompt, vote count and budget fixed when comparing hardware.

**Training and reruns.** The pinned [Harbor integration](https://github.com/Thinking-Space/AutoRLBench/blob/d5e48021b5f7aa0368d95a6ccfad616e9551afbe/autorlbench/evaluation/harbor_evaluator.py#L97-L109) requests the NVIDIA Docker driver for positive GPU counts. The official images constrain CUDA and framework versions. Record any port to different training hardware as a separate reproduction, with its own environment and results.

## Plan or run one public evaluation

The following examples print the exact launch arguments. Replace `example/model` with a model supported by your Harbor agent. Keep the checkout outside the evaluated agent's visible context. Task names, metadata and solutions can disclose the defect. Let Harbor stage the task.

```bash
python scripts/auto_rl_bench.py evaluate --level issue --task data/qwen25_gsm8k_grpo --agent codex --model example/model
python scripts/auto_rl_bench.py evaluate --level solution --task algorithm/trl_dapo_accumulation_normalization --agent codex --model example/model
```

Append `--execute` only for a live run. It requires Docker with Compose, [Harbor](https://github.com/Thinking-Space/AutoRLBench/tree/d5e48021b5f7aa0368d95a6ccfad616e9551afbe#quick-start), the agent's credentials and matching compute. It can download large assets, consume inference credits and run training for Solution. For Issue, configure the verifier's `OPENAI_API_KEY` and `OPENAI_BASE_URL` in the environment. The upstream default endpoint is OpenAI if the URL is absent. A local endpoint must be reachable from the verifier container. Use `--judge-model` to override the upstream judge. Keep credentials out of commands and source control.

- **Issue** asks for a diagnosis in `agent_answer.md`. The upstream structured evaluator reports `strict_pass`. Track unavailable judge calls separately.
- **Solution** asks the agent to edit the workspace and supply `report.md`. The harness owns the fresh training run and applies the task's metric threshold. Frozen logs provide historical evidence only.

Read the upstream `report.json` under `runs/AutoRLBench/outputs/harbor-evaluate/` and inspect trial validity before reporting any pass rate. Keep Issue and Solution denominators separate. Record hardware, software, runtime and costs alongside the results.

## Regrade a saved diagnosis on another accelerator

If you already have a genuine Issue answer, you can run just the [official Issue evaluator](https://github.com/Thinking-Space/AutoRLBench/tree/d5e48021b5f7aa0368d95a6ccfad616e9551afbe/autorlbench/issue_eval) without the task image or Harbor. Use a trusted judge process separate from the agent. Pass the same task ID used to generate the answer.

```bash
python scripts/auto_rl_bench.py grade --task data/qwen25_gsm8k_grpo --answer runs/agent_answer.md --out runs/review-01 --judge-model example/judge
```

This previews grading. To execute, explicitly set `OPENAI_BASE_URL` and `OPENAI_API_KEY` for a trusted endpoint and append `--execute`. The judge receives answer content and reference material. Choose a fresh output directory outside the checkout. It will hold the source revision, judge results and private cache. Only count `metrics.status == "judged"` as a completed regrade. An unavailable service is an infrastructure failure. A new judge or a regrade alone cannot establish a comparable end-to-end agent result.

## Prepare a private contribution

Follow the [official checklist](https://github.com/Thinking-Space/AutoRLBench/blob/d5e48021b5f7aa0368d95a6ccfad616e9551afbe/CONTRIBUTING.md) in a separate private workspace. This public repository contains no submission.

1. Record a genuine RL run in one of the [shared environments](https://github.com/Thinking-Space/AutoRLBench/blob/d5e48021b5f7aa0368d95a6ccfad616e9551afbe/ENVIRONMENTS.md). Preserve source, effective configuration, launch script, stdout, stderr, offline trackers, step metrics and representative rollouts. Document seeds, inputs, resource use and held-out outcomes.
2. Document the defect, competing explanations and evidence. For repair candidates, keep a second workspace with just the fix and measured rerun outcomes. Include the diff and a defensible threshold. Separate single-seed observations from replicated effects. Rebuild weights and assets during preparation.
3. Use a separate private copy of upstream including its packaging tools. Check that the declared environment starts via `python -m autorlbench rerun tasks/TYPE/TASK_ID`. That command can launch training. Keep the startup log for upstream review, inspect the archive for secrets and sharing rights, and follow the private submission route in the guide.

An F02-REC or RECUR-JEPA experiment would need its own qualifying run and evidence before submission. No submissions, uploads or leaderboard changes occur in the local runner.
