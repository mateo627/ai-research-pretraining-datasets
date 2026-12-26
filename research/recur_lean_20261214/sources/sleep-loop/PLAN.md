# Should a model spend its extra passes on the current prediction or on memory?

We fixed this design on December 15, 2026 UTC, before training or scoring the models. This small study is independent of the Sudoku and FERN experiments. We train our own networks from scratch.

## Primary comparison

Each example has two windows of W tokens. A block makes A passes with causal attention on each window to predict the output. After predicting the first window, the model makes S extra passes over that window alone. During these **sleep passes**, attention can run in both directions within the window the model has already read. Changes to memory can affect only the second window. We update the weights once at the end of each batch. Future answers never enter the first window. We test causality by perturbing inputs and include a control that detects a faulty mask.

The budget is six block applications per example. We compare three ways to spend it.

| Awake passes per window (A) | Sleep passes after the first window (S) | Total (2A + S) |
| ---: | ---: | ---: |
| 3 | 0 | 6 |
| 2 | 2 | 6 |
| 1 | 4 | 6 |

All three variants use the same single-block adaptation of InfiLoop's state mixture, normalization of writes and attention values, input injection on repeated passes, normalization before and after residual additions, and a dense MLP. During sleep, separate sigmoid gates interpolate the keys and values in the cache. We include the same gates in the parameter count for variants without sleep even though they are unused. The number of passes matches. Exact FLOPs vary because the second window attends to more keys and the refinement step uses gates.

A separate comparison crosses two awake passes, with and without two extra sleep passes, with the use of experts. We include an expert model with distinct attention weights for each of the two passes and dense controls. Routing is simplified. The comparison does not reproduce the training procedure, complete architecture or distributed software of Foil or Inkling.

## Tasks and measurements

- **In-context retrieval.** The first window holds eight key–value pairs. Keys are distinct and drawn from 16 symbols. Values come from a separate set of 16 symbols. The second window contains two independent permutations of the eight keys. We never supply their answers. Report accuracy per query in the first permutation and the fraction of examples with all eight answers correct. Treat each example as an independent unit. Repeat with four and twelve pairs to probe other lengths. This task measures association in context. It cannot establish general reasoning ability.
- **Character modeling.** Use the public Tiny Shakespeare text with two windows of 32 characters each. Split by byte position at 90% and 95%. Keep every evaluation target within its split. Report negative log-likelihood in nats per character for each window separately, with the second window as the primary measure, and report accuracy. Train on both windows. Text recurs across plays, and this evaluation shares a corpus with the earlier study.
- **Paired runs.** Use seeds 17, 29, 43 and 61. All variants see identical batches for a given seed and task. Assignment depends only on configuration. Use the final training state without retrospective checkpoint selection. Record RMS values before and after mixing, expert utilization, gradient norm before clipping, total parameters and an explicit count of active parameters per block. CPU timings do not predict GPU speed.
- **Component tests.** At A = 2 and S = 0, isolate the contributions of carrying the last state, mixing with memory, normalizing the proposed update, normalizing attention values, reinjecting the input and applying post-normalization. Include controls that remove each of the last two operations. Compare experts at matched active MLP width and at matched total MLP width.
- **Reporting.** Orient differences so that positive values mean improvement. Give all four paired differences, their mean and range, and describe regressions. The interaction between sleep and experts is exploratory. Retain losses and negative results. Limit conclusions to these small models.

## Controls and limits

Evaluate the FlashLoop-inspired changes separately from training. With weights fixed, test compression of cache differences and selective updates. A decision that sees future tokens in the same window would invalidate a causal prediction score. Selection over a complete window is allowed only while preparing memory for the next window. Count the bytes used by values, indices and scales. We have no CUDA GPU to validate the paper's reported speedups. Distinguish estimated savings from measured speed.

Test additional passes beyond training depth for variants with shared weights. Greater depth can degrade performance. For variants with unshared attention, fix the two sets of weights and their order in advance. Their architecture does not specify indefinite extrapolation.

## Training budget

Train all 15 designs in [blocks.py](blocks.py) with width 48, four heads and batches of 16. Run 1,536 updates for retrieval and 1,024 for character modeling. Use AdamW, gradient clipping at norm 1, 70 warmup steps and cosine decay. Retrieval uses 512 development examples and 2,048 final examples per length. Character modeling uses successive blocks with nonoverlapping targets.

The SHA-256 of [Karpathy's text](https://github.com/karpathy/char-rnn/blob/6f9487a6fe5b420b7ca9afb0d7c078e37c1d1b4e/data/tinyshakespeare/input.txt) is `86c4e6aa9db7c042ec79f339dcb96d42b0075e16b8fc2e86bf0ca57e2dc565ed`. The causality tests used synthetic tensors and untrained weights. Evaluate quantization separately after training. Run each network on one CPU thread and resume an interrupted run at the same batch.

## Protocol history

This English translation preserves the design in the [original protocol](https://github.com/mateo627/ai-research-pretraining-datasets/blob/d8fa417c05dfc686eece4c92a78dc4d860bd24bc/research/recur_lean_20261214/sources/sleep-loop/PLAN.md). The SHA-256 of that version is `bcf6d1ef4b74513d2564da8a1e59b6c5d3970b5db32d6b6c25ef2155bdd395d4`.
