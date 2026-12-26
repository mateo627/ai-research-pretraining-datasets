# Primary sources and checks

## Recursive self-improvement

The [RECUR scorecard analysis](https://github.com/mateo627/ai-research-pretraining-datasets/blob/94c2b01a9e500c76431f13dff7b6f8b05c2ab4bb/docs/RECUR_RSI_FEEDBACK.md) traces greedy wins on 244 miniF2F-v2s statements from 27 to 32 to 35. Seven of the nine EI1-to-EI3 gains had already appeared in EI1 sampling. One earlier greedy win was lost. This distinguishes first-answer reliability from a new ability to find any proof. The historical updates used different teachers and generation workloads. Without a matched frozen teacher these scores cannot identify a recursive teaching benefit.

## RECUR

The [Junhan Sun announcement](https://x.com/DavidSunok47/status/2132123317746499813) states an intention to open-source a system. An announcement cannot establish that multimodal prediction has been solved. Forward state prediction, inference of actions from transitions and safeguards against representation collapse are testable questions for proof research. The RJ-02B pilot uses an explicit frozen target encoder. It is an independent experiment.

The [360°-RECUR project](https://deepcybo-physai.github.io/360-%4A%45%50%41/) by Yao Zhang and colleagues matches physical rays between rotations of a panorama. The reported 1.5 GPU-hours cover adaptation of a pretrained encoder. The authors used 85,000 panoramas. See the [pinned site and paper](https://github.com/DeepCybo-PhysAI/360-%4A%45%50%41/tree/b57919861f9b4344502efd27fc83ba00594bb87b). The archived revision contains 409 site files including the paper. It describes 360RepBench and PanoEnhance-10K without supplying the full data, training code or weights. A useful proof-domain analogue is to vary representation while preserving the underlying statement.

## Looped language models

[FERN preprint and source](https://github.com/kongtou20070406/FERN-Looped-LM/tree/b67a88f85124f7d2ffed0cd86a7c0386976c23ac) by Jiajun Xu. The [released depth log](https://github.com/kongtou20070406/FERN-Looped-LM/blob/b67a88f85124f7d2ffed0cd86a7c0386976c23ac/results/125m_fern_bare/stress_2n.json) reaches 1,024 loops at 2,048 tokens. Negative log likelihood is 3.79560 at both 4 and 1,024 loops. The 32,768-token row uses 16 loops. The paper separately reports 32,768 loops. That endpoint cannot be reconstructed from this log.

In the [extracted measurements](fern-log-extract.csv), analytical key–value cache size is 21.5 at depths 2–1,024 under the authors’ MB label. This says nothing by itself about training activation memory or runtime. At length 16 the separate 50M tracking model improves from 3.91% to 55.47% on S4 between 4 and 16 loops, then stays flat at 32. A5 stays at 3.12% from 4 to 32. These are published measurements, without a fresh 50M or 125M training replication.

## Atlas

[Atlas at World Labs](atlas.md) covers camera-conditioned frame synthesis, scale anchors, view scheduling, explicit reconstruction and long-horizon drift. World Labs announced a release window in early 2027 for code and weights. Four scene scores in Figure 9b yield an unweighted mean MIND of 10.6 for sequential generation and 5.3 with hierarchical generation. This is an arithmetic check on published numbers.

## DeepSeek

The [pinned official V4.1-Flash-1214 release](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214/tree/1589ebaad349c28fa53ee02584ff0b48c1728522) lists 85 files totalling 510,311,320,090 bytes. The [release metadata](deepseek-release.json) and [per-shard header checks](deepseek-headers.json) cover 48 weight shards and 37 supporting files. The 96,085 indexed tensors agree with the names, offsets, sizes and shape-based byte widths in the headers. Header checks do not certify all payload bytes, benchmark claims or a complete local copy. No weights are embedded here.

## Literature discovery

[Search terms](searches.csv) and [deduplicated candidates](literature-screen.csv) record a bounded search of Hugging Face Papers. On 14 December, 20 queries returned 360 slots and 269 unique arXiv identifiers. Relevance ranking can return unrelated papers. This file documents discovery only. Use the cited sources above for the specific findings.
