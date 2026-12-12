# RECUR research roadmap

## Scope

RECUR organizes prior work in formal mathematics, software verification, evaluation integrity, model research and scientific formalization. The multidisciplinary archive is research infrastructure, not evidence of cross-domain competence.

## Proposed research lines

| Line | Research question | Required control |
| --- | --- | --- |
| Mathematics | Can a small model improve verified formal reasoning? | Frozen held-out problems, matched sampling and compute |
| Software | Can a model produce correct implementations? | Independent specification audit and executable negative cases |
| Evaluation integrity | Are measurement systems robust to false positives? | Mutation and negative controls |
| ML systems | Are architectural changes beneficial? | Matched parent, tokenizer, compute and random streams |
| Science | Does formal reasoning transfer across disciplines? | Held-out theorem families, baseline and domain review |

## Protocol template

Before a run, freeze a versioned protocol with hypothesis, candidate and control definitions, source and evaluation hashes, toolchain and checker identities, compute cap, sampling seeds, stopping criteria, primary metrics and negative controls. Record failed candidates as well as successful candidates. Keep held-out materials out of training. For comparisons, report uncertainty and compute per verified result. Report lack of evidence and confounding without rewriting previous outcomes.

A result may be reported as historical, reproduced in a documented run, or independently replicated only when evidence supports that level. Publication-ready claims need a pinned artifact index and an external replication path.

## Implementation milestones

- Acquisition-stage: aggregate snapshot and local inventory; no admission.
- Integrity-stage: machine-readable policy, offline tests and artifact bindings.
- Replication-stage: small independently runnable evidence capsules.
- Research-stage: approved controlled experiments and negative results.
- Publication-stage: reviewable methods and replication by independent researchers.

A roadmap is not a completed release. No hosted third-party service is required.
