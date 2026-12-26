# Four loops beat sixteen on the harder tracking task

The dual model tracked 16 permutations correctly **95.81%** of the time at four loops. At sixteen loops, accuracy fell to **85.78%**. Every seed lost accuracy. Across the same 2,048 cases run with eight seeds, the extra computation corrected 93 answers and spoiled 1,735.

The other two tasks showed much smaller changes. On the character task and on addition modulo five, we found no reliable improvement from increasing depth to sixteen. For the next experiment, I would keep the four-loop checkpoint as the default and test a way to preserve earlier answers before spending more computation on a single state.

![Four designs on held-out S4 sequences. The dual model loses 1,735 correct answers and gains 93 when it goes from four to sixteen iterations. All eight seeds have more losses than gains.](depth.svg)

The left panel shows four of the six designs. The full comparison is below. Each point averages eight models. The right panel counts changes in the top prediction for the same model and the same input. Seed 79 accounts for 708 losses. An exploratory check excluding this seed still gives a decline of 6.56 percentage points. We retained it in every reported test.

## What changed in the primary comparison

Training used one to four iterations of a shared block. The [dated protocol](protocol/LOOPS.md) specified three tests of the dual design at sixteen versus four iterations. This design attends to fixed initial keys and values, plus keys and values from nearby tokens at the current iteration. It corrects the attention scores where the two sets overlap. We kept the weights and test inputs fixed while changing the number of iterations.

| Task and outcome | 4 loops | 16 loops | Improvement and descriptive 95% interval | Seeds improved | Adjusted p |
| --- | ---: | ---: | ---: | ---: | ---: |
| Character prediction, nats per character | 1.713627 | 1.713802 | −0.000176 [−0.000282, −0.000069] | 1/8 | 0.0703 |
| C5, accuracy at 16 moves | 99.945% | 99.835% | −0.110 [−0.253, +0.033] pp | 0/8 | 0.7500 |
| S4, accuracy at 16 moves | 95.807% | 85.785% | −10.022 [−18.693, −1.351] pp | 0/8 | 0.0234 |

Positive improvement means lower negative log likelihood for characters or higher accuracy in percentage points (pp) for tracking. Five C5 seeds tied. There were only nine errors to fix among 16,384 predictions at four loops. The model corrected none of those nine and introduced 18 errors. For characters, there were 190 gains and 206 losses in top predictions across eight runs, each scoring 55,680 target characters.

The intervals describe the eight paired seed differences using a Student t critical value with seven degrees of freedom. For the primary tests we enumerated all 256 assignments of signs to the paired differences, compared absolute sums and multiplied the two-sided probabilities by three, capped at one. The three unadjusted probabilities were 0.02344, 0.25000 and 0.00781 in table order. The intervals are unadjusted. This explains why the character interval excludes zero while the adjusted test exceeds 0.05. The models share a test set. The intervals describe training variation on those cases. They cannot quantify variation across new corpora.

## Which design held up

Each cell reports the average at 4 → 16 iterations. Character loss is better when lower. Both tracking accuracies are percentages at 16 moves. The plain design has 4,096 fewer parameters. Comparisons in this section are descriptive.

| Design | Character loss | C5 accuracy | S4 accuracy |
| --- | ---: | ---: | ---: |
| Plain | 1.73602 → 2.13553 | 99.94 → 99.71 | 98.64 → 72.56 |
| Carry | 1.72537 → 1.85986 | 99.95 → 99.74 | 98.65 → 75.78 |
| Anchor | 1.70941 → 1.70942 | 99.95 → 94.13 | 99.26 → 90.57 |
| Frozen | 1.71949 → 1.71957 | 99.95 → 99.52 | 90.14 → 89.88 |
| Dual | 1.71363 → 1.71380 | 99.95 → 99.84 | 95.81 → 85.78 |
| Duplicate | 1.71864 → 1.71876 | 99.93 → 99.88 | 95.39 → 83.64 |

**Where the residual goes mattered.** Anchor adds a projected update to the initial representation. Carry adds it to the current state. At sixteen loops, anchor led carry by 14.79 points on S4 and lowered character loss by 0.15044 nats. On C5 it trailed carry by 5.61 points.

**The two attention banks helped at one depth and hurt at another.** Dual led frozen by 5.66 points on S4 at four loops and trailed it by 4.10 points at sixteen. Correcting the overlap gave dual a 2.15-point lead over duplicate at sixteen. This was smaller than the drop from changing dual's own depth.

**A stable hidden state can still give the wrong answer.** On S4 the dual model's mean relative state change fell from 0.198 at four loops to 0.014 at sixteen. Its negative log likelihood rose from 0.136 to 0.693. At 64 loops its average confidence was 91.95% and its accuracy was 82.42%.

## Input length and early stopping

C5 tracks a running sum modulo five. S4 tracks a permutation of four elements, where the order of actions matters. We trained on sequences of 16 actions. Extending a sequence and repeating the network on a given sequence are separate changes.

| Number of actions | C5 at 4 loops | C5 at 16 loops | S4 at 4 loops | S4 at 16 loops |
| ---: | ---: | ---: | ---: | ---: |
| 16 | 99.95% | 99.84% | 95.81% | 85.78% |
| 24 | 44.27% | 39.76% | 40.77% | 32.79% |
| 32 | 14.54% | 14.86% | 8.00% | 7.63% |
| 64 | 20.06% | 19.84% | 3.89% | 3.96% |

These are the dual models. A uniform guess has expected accuracy 20% on C5 and 4.17% on S4. Extra loops left both 64-move scores close to that level. The [full table](results/means.csv) includes every measured length.

We also selected a stopping rule for each tracking model using 1,024 development cases. We compared four fixed depths with eight thresholds for stopping after two consecutive top predictions agreed. Each adaptive rule could run to eight loops. We only considered rules averaging at most four loops on development cases of length 16.

On held-out 16-move cases, the selected rules for dual averaged **1.75 loops and 99.94%** accuracy on C5 and **3.42 loops and 95.66%** on S4. Seven of the eight S4 choices used fixed depth. Across all designs and lengths, 57 of 384 S4 evaluations exceeded the mean depth budget. All 57 were longer than 16 moves. None of the 384 C5 evaluations exceeded it. These are simulated stops on recorded trajectories. The scorer computes the full trajectory, so this experiment provides no measured inference speedup.

## Cost and scope

We trained 144 small causal models from scratch on CPU. The grid took 3,456,000 optimizer updates and 3,833,856,000 target positions, including repeated positions. The run logs sum to 29.42 CPU hours for training and 0.80 CPU hours for scoring. Jobs ran concurrently. The totals omit abandoned work and cannot be read as elapsed time. The original training driver finished 122 models. The restartable driver finished 22, including three that resumed from saved optimizer states. Six short interruption checks reproduced the reference parameters, losses and training streams. The [run records](results/runs.csv) identify the driver and restart points.

For a hypothetical incremental decoder at batch size one, a full key and value pair at width 64 in float32 takes 512 bytes per token. Suppose the context contains L tokens, the model executes d loops, and each moving window reserves w token slots. Keep the prelude's cache separately and share the identical first-loop bank in dual and duplicate. A full bank then holds L pairs and each local bank reserves min(w,L) pairs.

| Cache schedule | Pairs including prelude | 4 loops, L = 96, w = 8 | 16 loops, L = 96, w = 8 |
| --- | --- | ---: | ---: |
| Plain, carry or anchor | (1 + d) × L | 240 KiB | 816 KiB |
| Frozen | 2 × L | 96 KiB | 96 KiB |
| Dual or duplicate | 2 × L + (d − 1) × min(w,L) | 108 KiB | 156 KiB |

These counts exclude weights, activation buffers, metadata and temporary storage. The experiment used dense attention. The table estimates one possible storage schedule, without measuring resident memory.

The models have 82,880 to 94,656 parameters. The [FERN design](https://github.com/kongtou20070406/FERN-Looped-LM/tree/b67a88f85124f7d2ffed0cd86a7c0386976c23ac) motivated the two attention banks. This study used our own models and tasks. The findings apply to this grid and leave open how a larger language model or a proof system would behave.

[Reproduction steps and table guide](README.md) · [All paired contrasts](results/contrasts.csv) · [Fixed-depth observations](results/fixed.csv) · [Stopping choices](results/development.csv) · [Test policies](results/stopping.csv)
