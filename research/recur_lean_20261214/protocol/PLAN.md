# Research questions and controls

This programme has a 48-hour planning horizon. Results are reported only for completed work. A second day is an extension plan unless supported by a run log. Independent CPU experiments may overlap. CPU time and elapsed time are different quantities.

| Area | Comparison or diagnostic | Evidence needed |
| --- | --- | --- |
| Proof-state representations | Frozen raw, tokens, expression trees and graphs under equivalent rewrites | Original and altered Lean states with the same successful continuation |
| Inverse dynamics | Infer which opening produced a successor | Counterbalanced candidates and a symbolic baseline |
| Recurrent prediction | Learn intermediate proof progress and compare to direct prediction | Same train and test instances, budgets and held-out families |
| Looped language modelling | Reuse a tied block at depths below and beyond training | Likelihood, correct answers and regressions at each depth |
| Adaptive stopping | Select a depth on development cases | Accuracy and actual loop cost on separate cases |
| Retrieval | Spend effort on supporting premises or on extra depth | Effort, recall and proof completion |
| Verification | Freeze the theorem before scoring | Reject weaker targets, missing checks and unsupported axioms |
| Curriculum | Compare training order and selective replay | Match the number of updates and report exposure |
| Memory | Compare live cache and history requirements | Bytes and scope of each estimate, separate from observed peak |
| Conjecture generation | Propose reusable intermediate lemmas | Validity, novelty relative to existing facts and saved proof steps |
| Counterexamples | Look for witnesses to false statements | Independently check each witness and state the bounded domain |
| Autoformalization | Compare intended meaning to a Lean specification | Semantic tests alongside successful compilation |
| Continual learning | Compare new skills against retention of old skills | Paired gains and losses over updates |
| Independent checking | Use a second implementation for a restricted certificate language | Keep independent semantic checks separate from Lean kernel replay |
| Transfer | Move to unseen syntax, depths or subject matter | Report precisely which dimension changed |
| Calibration | Predict which choices are likely to fail | Reliability, Brier score and selective coverage |
| Repair | Exploit information from a failed attempt | Compare against another attempt with the same budget |
| Contamination | Compare exact identities, renamed statements and shared templates | Estimate how the split affects measured accuracy |
| Library change | Check a frozen proof against a controlled interface change or second toolchain | Identify whether the theorem, proof or dependency changed |
| Proof quality | Reduce proof length and assumptions | Verify the same target and account for helper lemmas |
| Compute allocation | Compare search, extra loops, retrieval and training | Report cost in measured units with a fixed budget |
| Self-improvement | Fixed versus updated teachers | Same proposal pool and student updates, held-out targets and rejected examples |

Keep the historical evaluations, the reproduced baseline and the new generated tasks separate. The experiment suite uses no pretrained model checkpoint. Do not extrapolate a CPU pilot to GPU memory, general theorem proving or recursive acceleration.
