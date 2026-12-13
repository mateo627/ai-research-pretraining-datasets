# How much did a fourth proof attempt add?

**One more distinct theorem across the two recurrent runs.** The first three attempts at each depth covered 52 of 244 targets. Four attempts at each depth covered 53. The extra target was `mathd_numbertheory_149`. Its winning script was `decide +kernel`, which also succeeded in a [separate fixed-tactic run](RECUR_RSI_FEEDBACK.md#what-the-two-updates-measured).

These are historical miniF2F-v2s test results. A [four-problem CPU check](#four-problem-cpu-check) exercises the local runner. The full paired rerun and the [memory and teacher experiments](#experiments-after-the-rerun) remain open.

## Reproduce the comparison

From the repository root, run either command with Python 3.10 or newer. They read the archived scorecards offline.

```sh
python scripts/recur_attempts.py
python scripts/recur_attempts.py --json
```

Each column counts the targets solved at least once by that attempt. Attempt one is greedy. Attempts two through four are sampled. The [scorer](../f01_heavy_train_scripts/score_f01_extended_wave15_cpu.py) retains the greedy winner if present, otherwise the first accepted sample. The analysis uses `winner.idx + 1` and merges pooled results by the earliest winning attempt per ID.

| Run | 1 | 2 | 3 | 4 |
| --- | ---: | ---: | ---: | ---: |
| Base | 1 | 1 | 2 | 2 |
| F01_CPT_6h | 9 | 14 | 17 | 20 |
| F01_SFT_5p5h | 12 | 17 | 19 | 21 |
| F01_SFT_CTRL | 12 | 15 | 17 | 19 |
| EI1 | 27 | 32 | 37 | 40 |
| EI2 | 32 | 37 | 41 | 42 |
| EI3 | 35 | 38 | 44 | 45 |
| R2 | 36 | 42 | 49 | 51 |
| R4 | 37 | 39 | 46 | 47 |
| R2+R4 | 40 | 44 | 52 | 53 |

[Base through SFT](../checkpoints_metadata/external_eval_w15/f01_wave15_extended_scorecard.json) · [EI1](../checkpoints_metadata/external_eval_w15_ei1_mega/f01_wave15_extended_scorecard.json) · [EI2](../checkpoints_metadata/external_eval_w15_ei2_mega/f01_wave15_extended_scorecard.json) · [EI3](../checkpoints_metadata/external_eval_w15_ei3_mega/f01_wave15_extended_scorecard.json) · [Loop-EI3 R2 and R4](../checkpoints_metadata/external_eval_loop_ei3_minif2f/loop_ei3_minif2f_scorecard.json)

The pooled row spends up to **six** candidates per problem in column three and **eight** in column four. Including flat EI3 in the four-attempt pool raises 53 to the previously reported 55. The historical flat sampler differed from the recurrent sampler. Treat these counts as descriptions of the saved draws. They cannot establish a causal effect of recurrent depth or a stable stopping rule.

### Where did the gains come from?

- R2 alone gained `mathd_algebra_536` and `mathd_numbertheory_149` on its fourth attempt. R4 had already solved the first greedily. R4's fourth attempt added `mathd_algebra_462`, already solved by R2 on attempt three.
- Excluding the 27 fixed-tactic wins leaves **31 of 217** pooled targets solved at either budget. The six statements with syntax problems remain in the denominator.
- Five targets were absent from all seven flat scorecards and the fixed-tactic set. The first appeared greedily (`mathd_algebra_104`), another on attempt two (`amc12a_2008_p2`), and three on attempt three (`algebra_sqineq_36azm9asqle36zsq`, `amc12a_2017_p2`, `mathd_algebra_101`). This is a retrospective shortlist. Keep it out of training and retrieval.
- EI3, R2 and R4 solved 30, 28 and 29 targets respectively in both decoding modes. A sample can repeat the greedy script. Agreement within one run gives no estimate of reproducibility across seeds.

## Four-problem CPU check

On 12 December 2026, the local EI3 parent and Loop-EI3 adapter ran on the first four miniF2F-v2s test problems in file order. **All three depths solved the same single theorem**, `mathd_algebra_182`, on the first attempt with `ring_nf`. The three AMC problems remained unsolved. The [compact result record](RECUR_SMOKE_CPU.json) contains the IDs, file fingerprints, generation settings, verification counts and winning proof hashes.

| Depth | Sequences identical to flat EI3 | Reached the 224-token limit | Greedy wins | Wins within four |
| --- | ---: | ---: | ---: | ---: |
| R=1 | 16/16 | 6/16 | 1/4 | 1/4 |
| R=2 | 8/16 | 10/16 | 1/4 | 1/4 |
| R=4 | 6/16 | 8/16 | 1/4 | 1/4 |

R=1 reproduced the parent token for token, including sampled candidates. R=2 and R=4 changed many sequences without adding a verified win in this subset. These four IDs test the implementation. They are too few to rank depths, measure transfer or establish a stopping rule.

To reproduce this check, use the [generation](#check-generation-without-lean) and [replay](#verify-all-244-problems) commands below. Generation used BF16, PyTorch 2.15.0+cpu and Transformers 5.27.0 with six OpenMP and MKL threads. A verifier probe timed out during concurrent inference. After generation finished, Lean 4.34.1 replayed the saved candidates with two workers, two Lean threads per worker and a 120-second timeout. The verifier checks accepted proofs twice in fresh processes. The initial timeout is excluded from the proof counts.

## Local EI3 rerun

[The runner](../scripts/run_recur_minif2f.py) uses the shared sampler and Wave 1.5 verifier on local files. It makes no cluster submissions or checkpoint downloads. Run from the repository root in the lab's Linux environment with compatible PyTorch, Transformers and a built Lean 4.34.1 project. The default invocation only checks the input files and needs no ML packages.

### Prepare the model files

For a split backup, point `PARTS` at the folder of EI3 weights and `CONFIG_ZIP` and `ADAPTER_ZIP` at the local F01 and F02 archives. The [preparation script](../scripts/prepare_recur_ei3.py) streams the 31 numbered parts, reads only the required archive members and verifies the resulting files before publishing the directory. It skips optimizer state. Choose a fresh destination and keep it private.

```bash
python scripts/prepare_recur_ei3.py --parts "$PARTS" --configs "$CONFIG_ZIP" \
    --adapters "$ADAPTER_ZIP" --out runs/ei3-inputs
EI3=runs/ei3-inputs/parent
LOOP_EI3=runs/ei3-inputs/adapter
```

If the model is already assembled, skip that step. The runner checks the following inputs independently.

- Set `EI3` to the local parent directory containing model.safetensors, the configuration files and tokenizer. It must match the [EI3 receipt](../checkpoints_metadata/ei3_mega_hf_backup_receipt.json). No optimizer files are needed.
- Set `LOOP_EI3` to the checkpoint directory with `f02_wrapper_meta.json` and `f02_wrapper_state.pt`. The runner checks them against the [rank-32 training summary](../f02_rec_summaries/loop_ei3_r32/loop_ei3_infiloop_channel_stars_r32_1000s/p3_training_summary.json).
- Set `MINIF2F` to the exact [miniF2F-v2s JSONL](https://github.com/roozbeh-mohit/miniF2F_v2/blob/905eca84f37cf38a49ec54f0f03e7bf99b510168/datasets/miniF2F_v2s.jsonl) from the [replay audit](../research_and_audits_2026/audit_wave10_final_ei1_ei2_ei3_proof_replay_astra_xhigh.md). Preserve LF bytes.

### Check generation without Lean

For a short CPU check, generate one greedy and three sampled attempts for each of the first four test IDs in file order. This checks loading, token parity and recurrent execution. The reported matches count identical token sequences. The command never assigns proof scores.

```bash
OMP_NUM_THREADS=6 MKL_NUM_THREADS=6 python -m scripts.run_recur_minif2f --parent "$EI3" --adapter "$LOOP_EI3" \
    --panel "$MINIF2F" --smoke --device cpu --seed 2026 --batch-size 12 --out runs/ei3-smoke
```

### Verify all 244 problems

Set `LEAN_BIN` to the actual Lean executable and `LEAN_PROJECT` to the built project root containing `.lake/packages/mathlib`. The runner checks the [pinned binary and tuple file](../f01_heavy_train_scripts/verify_f01_lean_candidates_cpu.py) and the [Mathlib root import](../research_and_audits_2026/wave11_lean4341_soundness_and_decontam_astra_xhigh.md).

```bash
inputs=(--parent "$EI3" --adapter "$LOOP_EI3" --panel "$MINIF2F"
        --lean-bin "$LEAN_BIN" --project "$LEAN_PROJECT")
python -m scripts.run_recur_minif2f "${inputs[@]}"
```

Run generated Lean code in an isolated, unprivileged environment without network access or private credentials. Use a fresh output directory. The default device is CUDA with BF16. A separate CPU run can use `--device cpu`. Keep the device and batch size fixed across comparisons.

```bash
python -m scripts.run_recur_minif2f "${inputs[@]}" --run \
    --out runs/ei3-seed-2026 --seed 2026 --batch-size 4 --workers 4
```

To verify an existing smoke test separately, use the same input pins. A replay checks the hashes, slot counts, problem IDs and theorem prefixes against the pinned panel. Only replay your own trusted dumps. It writes scorecards to a new directory and omits the full coverage report for a four-problem subset.

```bash
LEAN_NUM_THREADS=2 python -m scripts.run_recur_minif2f "${inputs[@]}" --replay runs/ei3-smoke \
    --out runs/ei3-smoke-replay --workers 2 --timeout 120
```

The full run checks Lean with a trivial proof, then generates a flat control and R=1 with the same prompts, tokenizer and paired draws. The runner compares every token through the first EOS and the cleaned candidates. Any difference stops the run before R=2 or R=4. The identical flat and R=1 dumps share one verification pass. Repeat visits use trained adapters, so a depth-only attribution still requires an adapter-disabled control.

The run keeps four slots per target, a 1,024-token input limit, a 224-token output limit, temperature 0.7, top-p 0.95 and no top-k cutoff. `generation.json` records input and dump hashes, runtime versions and timing. The local JSONL dumps retain token IDs, theorem prefixes and candidate text. `R1.json`, `R2.json` and `R4.json` contain the scorecards. `coverage.json` reports all four prefixes and gains and losses relative to R=1. Keep raw outputs in the ignored `runs/` directory.

### Decision for three versus four attempts

Keep all four attempts for replication. Before collecting new data, freeze seeds, budget and an acceptable loss in coverage. Record paired losses by ID and family per seed. A three-attempt policy would request 1,464 candidates across R=2 and R=4 instead of 1,952. The 25% reduction applies to slots. Measure actual wall time, GPU time, generated tokens and Lean verification cost in separate timed runs before changing the default. The historical winner records cannot reconstruct arbitrary subsets of the three samples.

## Experiments after the rerun

These proposals use fresh training problems and sealed evaluation families. Keep the five retrospective candidates and all benchmark answers out of the archive, training stream and model-selection loop.

1. **F03, frozen reader.** Follow the [four memory conditions](RECUR_CONTINUAL_LEARNING.md#a-establish-a-paired-baseline) at R=1, 2 and 4. Share the same archive snapshots across depths. Measure changes in first-try performance, retention and transfer after removing and restoring memory. Track newly solved and lost IDs separately, as motivated by [ErrorBook-RSI](https://arxiv.org/abs/2612.16674).
2. **Recurrent teacher distillation.** Clone the same flat student for each teacher. Generate training proofs with R=1, R=2 and R=4 on the same new problems. Use the same verifier, deduplication, selector, optimizer and training tokens. Match total cost separately from sample count. Compare students at R=1 with no examples. [Echo Distillation](https://arxiv.org/abs/2612.10980) motivates the matched teacher control. Its intervention was prompt repetition, so a recurrent teacher benefit remains an open question.
3. **Independent transfer.** Lock the student and prompts before the [LeanNTBench evaluation](#leanntbench-transfer). Do not reuse transfer scores to select the next checkpoint.
4. **F04, teacher improvement.** At each writer depth compare a static archive with a growing one under equal budgets. Each writer supplies only its newly generated, distinct, verified training examples to an identical fresh frozen R=1 reader. Keep the teaching prompt, retrieval rule and reader token budget fixed. Give the reader no ancestor history or extra callable lemmas. Count empty packets as no examples. Report both end-to-end yield and a size-matched comparison. Average paired differences in greedy accuracy equally across held-out families and repeat across seeds and rounds. This adapts the same-target comparison from [Waiting for Gödel](https://arxiv.org/abs/2612.06167). A positive difference supports a local teaching advantage. The [longer-term feedback question](RECUR_RSI_FEEDBACK.md#proposed-recur-test-at-matched-cost) requires further evidence.

## LeanNTBench transfer

Use the [answer-free paper release](https://github.com/MechMath/LeanNTBench/releases/tag/paper-v1.0) in its own [Lean 4.29.1 environment](https://github.com/MechMath/LeanNTBench/blob/f71bae912c22d1f1f5c0601b9daad8d8dba4daee/lean-toolchain). The [paper](https://arxiv.org/abs/2612.16713) requires every public obligation for a problem to pass. Keep reference solutions out of the model environment. Audit overlap and licenses under the [quality protocol](QUALITY_PROTOCOL.md). No benchmark material is added to the training registry.

Use the exact [problem metadata](https://github.com/MechMath/LeanNTBench/blob/f71bae912c22d1f1f5c0601b9daad8d8dba4daee/metadata/problems.jsonl) for offline scoring. The inventory command checks the release hash and counts 122 easy, 197 medium and 155 hard problems, with 707 obligations in total.

```sh
python scripts/recur_leanntbench.py "$NT_METADATA"
python scripts/recur_leanntbench.py "$NT_METADATA" --compare runs/before.jsonl runs/after.jsonl
```

The second command consumes two independently verified result exports. It performs no inference or Lean checks. Each JSONL file must contain exactly one record per problem. For example, `{"id":"NT-0006","verified_targets":["statement"]}` is a partial result because this problem also requires `statement_e`. Use `[]` for an attempted miss. Report only targets accepted in one consistent submission. Resolve infrastructure failures separately before comparing. Missing problems, duplicate IDs and unknown targets invalidate the comparison.
