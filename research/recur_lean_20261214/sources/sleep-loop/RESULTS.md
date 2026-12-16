# Extra passes on prediction or memory?

**At six block applications, the best of the three allocations spent all six on prediction.** On Tiny Shakespeare, all four paired seeds favored three causal passes per window. With two passes per window and two memory updates, the second window cost an additional 0.01022 nats per character on average. Retrieval saturated across all three allocations.

A different question is whether extra memory work helps when the number of prediction passes stays fixed. At two prediction passes, adding two memory updates cut loss by just 0.00033 nats on average. The distinction matters when choosing how to spend a fixed inference budget.

## What the model saw

The model reads two windows. A sleep pass revisits only the completed first window and updates its key and value cache before the model reads the second. The [training plan](PLAN.md) fixed the split, update counts, evaluation panels and parameter controls. We trained 15 variants on two tasks with seeds 17, 29, 43 and 61. Each task and seed used the same training batches across variants. All 120 runs contributed their final checkpoint.

### Three ways to spend six passes

All text models in this table have 41,089 parameters. The two loss columns report mean nats per character. Lower is better. The second window is the primary endpoint. Accuracy applies to its 32 targets per block, over 871 held-out blocks per seed.

| Passes per window | Sleep passes | First loss | Second loss | Second accuracy | Perfect 8-pair blocks | Perfect 12-pair blocks |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 0 | 2.12740 | 2.08832 | 38.72% | 100% | 100% |
| 2 | 2 | 2.13916 | 2.09854 | 38.54% | 100% | 100% |
| 1 | 4 | 2.16999 | 2.13289 | 37.47% | 100% | 99.99% |

Each retrieval panel has 2,048 examples per seed. We count a block only if every answer in the first query permutation is correct. At twelve pairs the last row missed one block out of 8,192. These examples repeat across seeds. The four independently trained models per condition supply the paired comparisons. A longer or harder retrieval task would be needed to distinguish the strongest variants.

### Paired changes in second-window text loss

Each entry is the baseline loss minus the intervention loss, in nats per character. A positive value favors the intervention. Values are rounded. The [paired table](tables/paired.csv) includes unrounded changes, ranges, ties and regressions for every comparison.

| Intervention | Baseline | 17 | 29 | 43 | 61 | Mean |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Two awake, two sleep | Three awake | −.01259 | −.00720 | −.01104 | −.01006 | −.01022 |
| One awake, four sleep | Three awake | −.05454 | −.03446 | −.04581 | −.04350 | −.04458 |
| Two awake, two sleep | Two awake | +.00064 | −.00017 | +.00055 | +.00029 | +.00033 |
| One awake, four sleep | One awake | +.00258 | +.00052 | +.00260 | +.00344 | +.00229 |
| Experts with sleep | Experts | +.00349 | −.00120 | −.00127 | +.00127 | +.00057 |
| Experts | Dense, equal active MLP width | +.02269 | +.03094 | +.03174 | +.02892 | +.02857 |
| Experts | Dense, equal total MLP width | −.00044 | +.00902 | +.00521 | −.00033 | +.00337 |
| Two attention sets | Shared attention in experts | +.01512 | +.01815 | +.00899 | +.00316 | +.01136 |
| Reinjection | Same design without reinjection | −.00739 | −.00815 | −.00486 | −.00675 | −.00679 |
| State mixture | Last state | −.01228 | −.01244 | −.00449 | −.00565 | −.00872 |

## What changed the result?

- **Expert capacity.** Each token activates two of four experts. The expert model has 50,497 parameters, compared with 41,089 for the dense model and 50,305 for its wider control. Its advantage shrank when compared with the wider model and reversed on two seeds. Mean routing shares across the four experts and four text seeds ranged from 21.5% to 28.0% in the shared-attention expert model. Giving each pass its own attention weights improved all four comparisons and increased the parameter count to 59,713.
- **Memory and experts.** The exploratory interaction was +0.00024 nats on average with two positive and two negative differences. Four seeds and one short text corpus give little support for a general synergy.
- **Stability.** Normalizing writes lowered the mean RMS of the mixed state from 1.275 to 0.961 across text seeds. The loss change favored that operation on three seeds. Adding value normalization improved loss on two seeds. In the component sequence, both the initial mixture and reinjection hurt text loss on all four seeds. The [run records](tables/runs.csv) include gradient peaks, clipping counts, active feedforward sizes and elapsed time.
- **Extra depth.** Applying eight awake passes at test time hurt the shared-weight text models. The three-awake model went from 2.08832 to 2.35892 nats. The two-awake, two-sleep model rose from 2.09854 to 2.87382. The last-state model reached 3.73282 at depth eight and its mixed counterpart reached 3.46997. The mixture reduced the damage at depth eight despite a worse score at training depth. The [full score table](tables/scores.csv) includes four-pass results and retrieval at four, eight and twelve pairs.

## Cache storage and measured time

We ran the [cache study](PLAN-CACHE.md) on 12 frozen models with sleep. Each model saw text plus retrieval at eight and twelve pairs, giving 36 panels and 252 mode evaluations. The separate dense implementation matched the reference logits exactly. The text results below average the ratios or changes within those 12 models. Time is end-to-end CPU time relative to the FP32 reference. Changes in the predicted token are counted across 334,464 text predictions, with the same evaluation inputs reused across models.

| Cache method | Retained bytes per text example | Changed predictions | Added nats | CPU time |
| --- | ---: | ---: | ---: | ---: |
| Final FP32 | 12,288 | 0 | 0 | 1.00× |
| Final 4-bit | 2,048 | 1,489 | .000180 | 1.11× |
| 4-bit base and residuals | 6,144 or 10,240 | 787 | .000061 | 1.32× |
| Half the tokens | 12,288 | 2,455 | .000863 | 1.11× |
| Half the tokens and columns | 12,288 | 2,529 | .000921 | 1.21× |
| Combined | 5,152 or 7,264 | 2,832 | .001010 | 1.57× |

**Packing just the final cache saved the most space.** It used one sixth of the retained bytes. With eight pairs it changed zero predictions out of 196,608. At twelve pairs it changed three out of 294,912. The combined method changed 22 and 60, respectively. The residual method preserved every retrieval prediction in both panels and required more cache storage. The [cache table](tables/cache.csv) separates values, scales, indices and additional working tensors.

All five modified paths increased average CPU time here. The prototype spends time on selection and reconstruction. Retained tensor storage excludes weights, working buffers and allocator overhead. These experiments cannot estimate GPU throughput or the performance of a released model. The six-pass comparison also allows differences in attention work, parameter reuse and gating.

## Reproducibility

The [evaluation records](evidence) contain the 120 training summaries and 36 cache panels without model weights or corpus text. The tables can be rebuilt with Python 3.11 and its standard library from this directory.

```sh
python analyze.py --input evidence --output reproduced
diff -r tables reproduced
(cd evidence && sha256sum -c ../tables/evidence.sha256)
```

To train again, install the [CPU environment](../../experiments/requirements-cpu.txt), set `CORPUS` to the pinned Tiny Shakespeare file in the training plan and use a fresh output folder. These scripts verify the corpus hash, run on one thread per model and record hashes for code, batches and checkpoint weights.

```sh
python blocks.py
python tasks.py
python run.py --dir out
python flash.py --dir out
python analyze.py --input out --output rerun
```

Time measurements and derived file hashes can change across runs. The test panels share one text corpus with the loop study. These results describe short-context learning in small, newly trained networks. They do not establish sample-efficiency gains in a large language model.
