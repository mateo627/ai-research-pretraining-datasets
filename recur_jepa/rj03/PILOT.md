# RJ-03 · CPU pilot

**Evidence is fixture-only.** Two fresh runs used Python 3.12.16 and NumPy
2.3.5 on CPU with seeds 17, 29 and 43. The shared requirements file pins
NumPy 2.2.6. Exact byte reproduction across versions or platforms is untested.
Lean 4.34.1 was unavailable in this environment. No script here has a live
Lean verdict from this pilot.

## What changed the decision

Keeping the trained joint weights and removing state feedback dropped the
longer-path score from 144/144 to 72/144. On forks the opening fell to 64/128
and the entire two-decision path fell to 32/128. Both match the always-first
baseline. The fixed rule reached the same ceiling as the learned model.

| Policy | Retention | Longer paths | Forks, both decisions | Future goals on longer paths |
|---|---:|---:|---:|---:|
| Joint, first stage | 32/32 | 144/144 | 128/128 | 100% |
| Joint, continued | 32/32 | 144/144 | 128/128 | 100% |
| Value only, continued | 32/32 | 144/144 | 128/128 | 100% |
| Latent only, continued | 32/32 | 144/144 | 128/128 | 100% |
| Mismatched goals, continued | 32/32 | 144/144 | 128/128 | 24.90% |
| Fixed rule | 32/32 | 144/144 | 128/128 | 100% |
| Static, refitted | 16/32 | 72/144 | 32/128 | 5.56% |
| Joint, continued with feedback disabled at evaluation | 16/32 | 72/144 | 32/128 | 11.11% |

Counts in each row held separately for all three seeds. The last column
averages seeds. The 144 longer cases represent 18 families with eight views
each. The 128 forks represent eight families with 16 views each. Forks were
added after seeing the initial ceiling and are exploratory.

Capping the joint continuation at 1, 2, 4, 8 and 10 recurrent applications
gave 50%, 50%, 50%, 75% and 100% respectively on longer paths. The model
has dense transitions. These scores measure sensitivity to computation depth
and do not imply that each application executed a particular logical step.

**Ranking can hide an inaccurate forecast.** Switching the two latent targets
during training preserved all 144 choices while reducing goal recovery to
24.90%. Mean opening Brier error increased from about 0.00005 to 0.26262.
Success at branch selection alone is weak evidence that the predicted proof
state is correct.

**The second fit showed no accuracy gain.** The first joint model selected
64 of 64 in-budget later trajectories. Always-left selected 32 of 64. Both
second fits used 32 trajectories. Repeating the early data, continuing with
both later paths, self-selection and always-left selection all left accuracy
at the first checkpoint's ceiling. This experiment cannot distinguish their
effects on accuracy or support a claim of sustained self-improvement.

The conclusion is limited to this grammar. Feedback mattered for the tested
readout. There was no measured accuracy advantage from the latent target.
Explicit graph features already expose the edge relation and the given fact.
A stronger follow-up would hold out inference rules that introduce multiple
simultaneous subgoals, with a fresh test set and a symbolic solver for those
rules.

## Reproduction

Run the [full fixture command](README.md#run-locally) twice with fresh paths.
Each run produced 21,888 logged decisions across policies, stages, seeds and
evaluation splits. The complete output directories matched byte for byte.
A separate `check --refit` reproduced all training histories and weights.
These hashes identify the observed files.

| File | SHA-256 |
|---|---|
| panel.jsonl | `d525526c1c1a4aeb32ba6fe4a63ada43ec3eb02cd9ea576273e5b28f9e92884e` |
| Paths.lean | `3470b740d6f1f50e7b506c3a585e08b9d9b5640aaaee3334d2e211197d26c252` |
| models.json | `1dc81e0039d60a7ec499a47f6490aceda7e3a681ba5dc8f701748f04bbe6106a` |
| decisions.csv | `3c8f0c2f341d15399a1e747fcd3fcde844f7fceab5fb7e46633c096e4902ca20` |
| results.json | `7ac42cd8ee8221826b92d0f8280bcaa2057cbd031930cfafed93a3c12c83aa2f` |
