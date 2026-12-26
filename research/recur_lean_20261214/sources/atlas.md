# Atlas at World Labs

**The key result concerns view consistency.** The same model can reconstruct what cameras have constrained and generate plausible content for the unseen regions. A visually consistent completion can still depict a scene different from the original. The preprint explicitly describes long-rollout drift, high-frame-rate flicker and the need to supply camera poses (page 9). These limits matter when using a world model for planning.

[Atlas Team, 8 December 2026, arXiv:2612.12474v1](https://arxiv.org/abs/2612.12474v1) · [Technical report](https://arxiv.org/pdf/2612.12474v1) · [World Labs project page](https://worldlabs.ai/blog/atlas-paper) · [Gowthami Somepalli's post](https://x.com/gowthami_s/status/2132541442975543431)

## What is available on 15 December 2026

World Labs says it released access through its web apps and developer APIs in November and plans to release code and model weights in early 2027. The 73-page preprint is available now. Its downloaded PDF is 27,925,314 bytes with SHA-256 `453c9179c1fc677dc9ea9362816830e16a3cbb9ee3715fced5396a1ebe8d4bfe`.

A Hugging Face search by [paper identifier](https://huggingface.co/papers/2612.12474) returned a [third-party Qwen2.5-VL adapter for Blender](https://huggingface.co/focustiki/eigentiki-v7-atlas-blender) and [its dataset](https://huggingface.co/datasets/focustiki/eigentiki-blender-v7-atlas). The [tiny-atlas GitHub project](https://github.com/parallight/tiny-atlas) describes itself as independent teaching material. None is an official Atlas checkpoint. These are specific search results. Use the publisher's page for release updates.

## How the model works

Atlas samples frames in sequence. Inside one frame a diffusion model generates the content, conditioned on preceding observations or predictions. Text, images, time, depth and cameras control the constraints. The final model has 14 billion parameters. The paper also uses smaller models for ablations.

- **Geometry.** Rigid Invariant Camera Encoding (RICE) assigns a local coordinate frame to a patch along its camera ray. Relative transforms let attention compare evidence across views without depending on a chosen global origin. Optional depth samples help fix scale when one image leaves it ambiguous.
- **Training.** A noisy target sees clean earlier blocks through teacher forcing. The extra training work needs to be counted when comparing this with noisy history. Table 5 reports LPIPS of 0.311 with double-sequence teacher forcing and 0.319 with diffusion forcing. A bidirectional system using joint denoising achieves 0.280 but follows a different inference procedure.
- **Long sequences.** The model can first generate keyframes, cache them and fill each interval. With a 128-frame context this changes which previous observations are accessible. Each segment sees the inputs, keyframes and its own previous frames.

## What the reported numbers show

All measurements below come from the paper. Lower is better for all listed metrics. The comparisons are separate experiments.

| Question | Comparison | Reported change | Source |
| --- | --- | --- | --- |
| Can scale anchors disambiguate one view? | DL3DV single-view mean absolute log₂ scale error | 0.788 → 0.0682 | Table 7 |
| Do they help when four views already fix scale? | DL3DV four-view scale error | 0.0221 → 0.0195 | Table 7 |
| Does a keyframe schedule reduce drift? | London, 1,842 generated views, sequential → hierarchical MIND | 15.9 → 7.7 | Figure 9b |
| Can a compact scene representation benefit from generated views? | Atlas-3D Gaussian splats with ordinary → doubled view density, mean LPIPS | 0.293 → 0.284 | Table 3 |
| How large is the gap to direct rendering? | Densified splats → Atlas rendering without Gaussians, mean LPIPS | 0.284 → 0.188 | Table 3 |

Across the four Zip-NeRF scenes in Figure 9b the published sequential MIND scores are 6.6, 7.1, 12.8 and 15.9. The corresponding hierarchical scores are 5.2, 3.6, 4.7 and 7.7. The unweighted scene mean falls from 10.6 to 5.3. That 50% reduction is an arithmetic check on four rounded scene scores. It should not be extrapolated to other datasets or treated as an independent reproduction.

## Connection to RECUR

A proof analogue of a keyframe is a previously checked intermediate fact. Compare repeated end-to-end prediction with a system that stores checked facts and revisits the gaps. Keep the target immutable. Count the work of finding and checking the facts, use the same total search budget, and track false completions as well as success. This proposal borrows the scheduling idea. A proof checker has exact semantics that most world-model observations lack.

Atlas generates pixels and depth. The archived 360°-RECUR study uses ray alignment to predict latent representations. Evaluating them requires different tests. Measure camera consistency and drift for Atlas, representation transfer and invariance for 360°-RECUR, and accepted proofs for the prover.
