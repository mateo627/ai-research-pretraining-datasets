# RECUR-JEPA research · 14 December 2026

[Run the two new experiments](../../../recur_jepa/rj03bc/README.md) · [Lean replay report](records/RJ03BC-REPORT.md) · [Conversation record](conversation.md) · [X posts and excerpts](sources/posts.md) · [Links](sources/links.txt)

## Main finding

The same frozen model can favor opposite openings at different steps. A first absolute score gap of 0.10 with a 16-step cap selected the shorter route in every one of 1,872 generated graph views for each seed. The value-only model and fixed rule also reached that ceiling. The strongest evidence here is for the timing of a decision on this graph grammar. The contribution of latent prediction remains unsettled.

On a new 384-view panel balanced across which branch gains a detour, the joint model selected 144 correct openings at a fixed 16 updates versus 384 with the 0.10 threshold. Raising the threshold to 0.50 reduced that result to 272. On the original 144 longer cases, the last-step rule lost all 144 choices at step 13. Making the fact absorbing recovered them at that step. Thresholds were explored on earlier panels. These are repeated variants of a limited set of families.

Lean 4.34.1 accepted 3,744 generated proofs, two per statement, and reported no axioms for each. Both opening choices have proofs. The shorter route is the scoring target. Python checks distances by graph traversal and independent topological relaxation. No GPU evaluation, new 1.5B results, general proof-search gain or recursive self-improvement follows from this comparison.

## Browse the evidence

| Question | Materials |
|---|---|
| What drove this research? | [35 user entries in order](conversation.md), [recoverable updates](replies.md), [supplied posts, links and six images](sources/posts.md) |
| Can a readable feature influence behavior under a declared guard? | [Gate experiment](reports/JEPA-Gate-Study.html) · [Lab and exact checks](packages/JEPA-Gate-Lab.zip) |
| What is available from earlier training? | [Pilot and 43-pair inventory](packages/RECUR-JEPA-Pilot.zip) · [First-step replay preparation](packages/RECUR-Lean-Replay.zip) |
| Does the representation track a logical action? | [Local RJ-02B](https://github.com/mateo627/ai-research-pretraining-datasets/pull/4) · [RJ-02C Formal Equivariance](https://github.com/mateo627/ai-research-pretraining-datasets/pull/5) · [Structured RJ-02B](https://github.com/mateo627/ai-research-pretraining-datasets/pull/6) |
| Do formatting and readout affect accuracy? | [Rendering experiment](packages/RJ02B-render-audit.zip) · [Census, training and composition](packages/RJ02B-depth-study.zip) · [Interactive report](reports/RJ02B-deep-dive.html) |
| What does a loop buy? | [Grok graph analysis](reports/Grok-looping.html) · [State feedback study](packages/RECUR-loop-study.zip) · [Multi-step RJ-03](https://github.com/mateo627/ai-research-pretraining-datasets/pull/7) |
| How should cost be matched? | [Fixed-work schedules and protocol](packages/Matched-depth-study.zip) · [F02-MC-01 on main](https://github.com/mateo627/ai-research-pretraining-datasets/pull/8) · [Historical comparison and standalone parser patch](packages/F02-MC-01-update.zip) |
| When does reasoning reverse? | [Earlier interactive audit](reports/RJ03-loop-audit.html) · [CPU reproduction](packages/RJ03-reproduction.zip) · [RJ-03B/C live run](records/RJ03BC-Lean-results.zip) · [Selected results](records/RJ03BC-summary.csv) |
| How was this checked? | [75 tests](records/tests.txt) · [Earlier result files](records/earlier-study-records.zip) · [File digests](SHA256SUMS) |

The archive preserves original reports at the time each was written. Download HTML files and open locally for the controls. Follow each study’s pinned revision for reproduction. The older fixture outputs in earlier-study-records.zip cover the two RJ-02B versions, five RJ-02C objectives, the RJ-03 pilot and the historical F02 allocation table. It includes result tables and manifests, omitting large intermediate arrays. The current results archive is self-contained as run evidence. The full local source kit includes the runner separately.

## Interpretation and next checks

- **Views and actions.** Test whether a transformed decision follows the same logical action, and whether both answers are correct. In the five-arm synthetic RJ-02C run the aligned joint-correct rate under composition was 63/128, versus 65/128 for the direct arm. The physical-ray analogy prompted a testable question about action correspondence.
- **Mechanism.** A patch can alter a readout while the feature remains sensitive to formatting. Repeat on new rules with a norm-matched sham. Freeze the exit threshold before inspecting new outcomes.
- **Compute.** Distinguish repeated transformer passes per token, predictor updates per decision, proof length and independent candidates. A measured wall-time or GPU cap is still needed for the large model. The F02 parser change is included as a standalone patch against 070ccac6. This branch leaves that runner unchanged.
- **Continual learning.** Test each specialist, both orders of prompt concatenation, interference and held-out retention. The composition study here tests readouts. It does not reproduce the CSPD paper.
- **Provenance.** External claims, forecasts, anecdotes and satire appear as supplied. No robot demonstration was provided as a playable file. The cited posts' authors retain attribution. Private working documents and third-party reference collections remain outside the public source tree.
