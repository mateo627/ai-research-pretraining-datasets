# RECUR · Lean and latent reasoning

**What is worth more for a proof system, an extra reasoning loop, a better premise, or another verified training example?** This study starts with a reproduced two-choice pilot, public-source audits and two dated Lean catalogues. New experiments state how they sample generated and public cases and how they separate evaluation from training. No F02-REC weights or training pipelines change.

## Current evidence

- [Sleep and recurrent depth](sources/sleep-loop/RESULTS.md). Three causal passes per window beat both alternatives on all four text seeds at a fixed six-pass budget. Packing the final cache used one sixth of its original space and added 11% to CPU time in this prototype.
- [InfiLoop Sudoku results](experiments/infiloop/RESULTS.md). On 96 boards, the number solved rose from 80 to 86 between cycles 36 and 72. All 80 stayed solved throughout that interval. On the first eight boards, extending to cycle 960 and trying 39 restart schedules both left the same board unresolved.
- [FormalGen chain audit](sources/formalgen/README.md). The 59,653 counted chains include 46,180 with formal evidence for a starting state and 13,473 with external numerical checks. We compiled 27 base modules and identified 1,786 distinct theorem and proof strings.
- [Model and team scaling](sources/anthropic-scaling/README.md). Recompute five public charts and separate time to a target from the speedup of the resulting training step.
- [Lean selector results](sources/rsi-compass/RESULTS.md) · [Alternative proofs](sources/rsi-compass/repairs/README.md). Both final policies solved the same 13 of 21 held-out cases. The subsequent 42 repairs are outside that score.

- [OpenAI Math release audit](lean/update-20261215/openai/README.md). Beal and Fermat share 924 Lean modules. Import metadata differs from the parsed source in 18,657 Hugging Face rows. The audit separates the formal statements, computational searches and prize claim.

- [FaithformBench input matching](lean/update-20261215/faithform/README.md). Comparing the exact input text leaves 11,957 visibly different language-model edits and 1,840 rule-based edits across all available systems.

- [Historical Lean 2 projects](lean/update-20261215/hott/README.md). First-parent history adds 1,088 distinct file versions. Only 130 have no observed path or content connection to earlier matches.

- [Early Lean labels](lean/update-20261215/early/README.md). Looking between releases found 3,974 additional naming exercises and 650 earlier signatures that gained at least one other local name.

- [Mathlib migration](lean/update-20261215/migration/README.md). Of 78,687 candidate Lean 3 to Lean 4 theorem pairs, 65,684 survive a cross-split text screen. Short generic proofs account for most repeated bodies.

- [PureLean v2 audit](lean/update-20261215/purelean/README.md). Of 2,325,145 source rows, 551,836 were retained after comparing reconstructed proofs. The audit found 3,497 training candidates containing an entire validation example after removing whitespace.

- [Robustness of Lean proof choices](experiments/edits/README.md). Changing the presentation of the same two-action problems lowered raw prediction accuracy from 91.4% to 50.3%. A fresh replay and refit reproduced all 507,904 scores.

- [Cross-collection split checks](lean/update-20261215/OVERLAP.md). Two training collections together match 236 of 244 original miniF2F test questions by text. EcoLib matches 447 of 449 ecology benchmark signatures. In the cosmology trajectories, two metadata fields reveal every outcome.

- [Lean source updates and split audit](lean/update-20261215/README.md) · [Selection register](lean/update-20261215/selections.csv). An extraction puts 383 original benchmark test problems into a training split. Keep miniF2F and ProofNet separate when preparing training data.
- [Proof repair and compiler versions](lean/update-20261215/verification/README.md). Eight submitted proofs compiled but failed at the requested type. Twelve trial results changed on both newer compilers.
- [Repeated-block results](experiments/loops/RESULTS.md) · [Protocol](experiments/loops/protocol/LOOPS.md). In a study of 144 models, accuracy in the main S4 comparison fell from 95.81% at four loops to 85.78% at sixteen. All eight paired seeds lost accuracy.
- [RJ-02B reproduction](baseline/REPORT.md) · [Offline case reader](baseline/reader.html) · [Per-seed metrics](baseline/results.json). The fresh replay matched all 3,072 decisions in the [initial run](https://github.com/mateo627/ai-research-pretraining-datasets/blob/6fbb0b607d2d54201f993efea837bb54dddec762/recur_%6A%65%70%61/PILOT.md). Raw-text prediction got 351 of 384 choices right and the direct graph model got 350. These are three passes over the same 128 generated statements. The symbolic rule solved every one.
- [Lean 1–4 catalogues](lean/README.md) · [197 primary releases](lean/datasets.csv) · [Ten priority domains](lean/priority-update.csv). The catalogues track revisions, rights labels, intended use, counts and source URLs. The rows include evaluation data and unverified statements. Check upstream terms before reuse.
- [RSI, RECUR, 360°-RECUR, FERN, Atlas and DeepSeek](sources/README.md). This separates the authors’ results, checks on released files and unresolved claims.
- [Questions and controls](protocol/PLAN.md) · [Candidate literature](sources/literature-screen.csv) · [Discovery queries](sources/searches.csv). A paper in the candidate set is a search hit. Only specifically cited work supports a finding.

- [RSI-Compass and HyperAgents](sources/rsi-compass/README.md) · [Lean repair protocol](sources/rsi-compass/PROTOCOL.md). All 25 available changes agree with Table 5 at the published precision. The two losses among 15 near-transfer results occur on Mixed40K. The public table has no complete recursive comparison.

## Reproduce the checks

Run `python check_snapshot.py` in this directory using Python 3.10 or newer. The script checks cross-table counts, repeated-measure denominators, decision totals, candidate identifiers and the release manifest with the standard library. For a fresh baseline use the [pinned runner](https://github.com/mateo627/ai-research-pretraining-datasets/tree/6fbb0b607d2d54201f993efea837bb54dddec762/recur_%6A%65%70%61) and the commands in [its setup guide](https://github.com/mateo627/ai-research-pretraining-datasets/blob/6fbb0b607d2d54201f993efea837bb54dddec762/recur_%6A%65%70%61/README.md). The runner requires Lean 4.34.1 and NumPy 2.2.6. Compare `decisions.csv` and `results.json` with the [reference hashes](baseline/SHA256SUMS.txt).

The HTML reader can be saved locally and opened offline. Its first table is static. Selecting a pair and seed reveals the two Lean goals, both models’ choices and the patch diagnostic. All experiment outputs are separate from the historical evaluations. The catalogues provide source metadata, not copies of the upstream datasets or a grant of usage rights.
