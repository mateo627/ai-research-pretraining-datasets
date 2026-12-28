# Formal mathematics sources

The [20 December 2026 inventory](../configs/formal_sources.json) pins 47 public repositories. It records the default branch, commit, tree, number of reachable commits and a digest of all advertised branch and tag refs. Across these repositories, Git advertised 100 branch heads and 26 tags. The five primary entries also appear in [the upstream registry](../UPSTREAM_REPOSITORIES.json).

| Source | Pinned commit | Scope |
| --- | --- | --- |
| [OpenAI Math](https://github.com/openai/math) | [25d68c07](https://github.com/openai/math/commit/25d68c071b4859f800ddbe07a3d51f37830104d2) | The [December 19 release](https://github.com/openai/math/pull/10) adds four papers and six formal targets. |
| [Anthropic Formal Math](https://github.com/anthropics/formal-math) | [6bb031d7](https://github.com/anthropics/formal-math/commit/6bb031d7ecd6f25331359cd20e5d4333f389da9b) | All 14 branch heads and the tag match the December 19 snapshot. |
| [Anthropic Fermat](https://github.com/anthropics/fermats-last-theorem) | [6e837e75](https://github.com/anthropics/fermats-last-theorem/commit/6e837e75355538c7f80bab5b956861e86c4eacc2) | A separate repository with three commits and 60,478 Lean files. The release pins Lean 4.33.1. |
| [Google DeepMind Formal Papers](https://github.com/google-deepmind/formal-papers) | [6fbdced1](https://github.com/google-deepmind/formal-papers/commit/6fbdced1be1cb1154052f19f5ca64052e32dc819) | The central repository and 42 time-based repositories match the earlier snapshot. The 42 pins are listed individually. |
| [Google DeepMind Formal Conjectures](https://github.com/google-deepmind/formal-conjectures) | [ecc6eb8f](https://github.com/google-deepmind/formal-conjectures/commit/ecc6eb8fff91580c0a16ad135adae1d1323b2c35) | [162 commits since December 16](https://github.com/google-deepmind/formal-conjectures/compare/a7990fd952c136995473b4196aeb42fbe4eed81b...ecc6eb8fff91580c0a16ad135adae1d1323b2c35) affect 270 files. |

## December 20 source audit

Of the 46 repositories already tracked, OpenAI Math and Google Formal Conjectures changed. This inventory adds Anthropic Fermat as the 47th source. Its [entry point](https://github.com/anthropics/fermats-last-theorem/blob/6e837e75355538c7f80bab5b956861e86c4eacc2/FinalCheck.lean) imports a large proof graph. A check of individual dependencies establishes only the results in those modules. The Fermat target still requires an end-to-end replay before it can qualify for training.

The [Google change audit](../benchmarks/formal-conjectures/2026-12-20/README.md) covers the full interval from December 16. The latest 41 commits touched 76 Lean files, including 23 in the Erdős collection. Of 1,337 named public theorem declarations over the full interval, 431 have only standard axioms, 905 depend on an admission and one depends on a native computation assumption. All 558 modules in the build passed under Lean 4.37.0, including 17 files with local compatibility edits. These records are for evaluation only.

OpenAI added 23,600 Lean files and revised 28. The [scope of release 386](https://github.com/openai/math/blob/25d68c071b4859f800ddbe07a3d51f37830104d2/lean/docs/386.md) matters when interpreting the six targets. For elliptic curves over the rationals, the rank statement leaves the leading coefficient formula open. The results for function fields and divisors have their own hypotheses. The challenge files contain admissions by design. The solution modules require separate proof checks before any change in training status.

## December 19 source audit

Between the December 16 and 19 snapshots, only Formal Conjectures changed among the 46 pinned repositories. Its [change audit](../benchmarks/formal-conjectures/2026-12-19/README.md) tracks 193 changed Lean files and 288 local dependencies. All 481 modules compiled with Lean 4.37.0 after changes to 16 files. The patch is confined to the audit package.

For the 822 public theorem declarations in the changed files, the dependency audit found 269 with standard axioms, 552 using an admission and one with a native computation assumption. These counts describe the compiled source files only. A citation to a separate proof does not change a source declaration's dependencies. All rows remain reserved for evaluation.

## December 16 source history

**OpenAI.** For [PR 9](https://github.com/openai/math/pull/9), both [the PR head](https://github.com/openai/math/commit/b114a055eff859a44125453ac48797b1e16702db) and the merge point to Git tree `10bec7c9ae370a59b5ba05ada2f4cabc77687e1a`. Keep the original revision on existing verification records. The merge changes history without creating a second copy of any training example.

**Google DeepMind.** The first nine Formal Conjectures commits changed nine Lean files and the authors list. Four new files cover the van Dam–Haemers conjecture, Erdős problems 117 and 635, and Open Quantum Problem 18. Other changes concern the weak monotone variant of Erdős 357, a boundary case in 837, references to proofs for 1085 and non-inner automorphisms, and the definition of the number of distinct prime divisors of a group order. A link to an external proof requires its own verification. Keep conjecture statements and unfinished proofs out of verified training pairs.

The [following three commits](https://github.com/google-deepmind/formal-conjectures/compare/e7cc25ef7907e85531f9d50f775cf9f341359c46...a7990fd952c136995473b4196aeb42fbe4eed81b) preserve those nine files byte for byte. They update four other Lean files, linking a proof of Erdős 80 part I and revising references for graph packing, Casas–Alvero and conjugacy class sizes. The revised Casas–Alvero note describes a result conditional on Hypothesis L. The conjugacy class sizes note cites a preprint. Neither note supplies a complete formal proof of the corresponding conjecture.

## Lean results for the changed Google files

The [declaration audit](../benchmarks/formal-conjectures/2026-12-16/README.md) covers all **80 declarations** in the 13 changed Lean files. Thirty had complete proofs. The three [local proofs for Erdős 635](../benchmarks/formal-conjectures/2026-12-16/FcCases635.lean) cover part II and two variants. [Six other projects](../benchmarks/formal-conjectures/2026-12-16/README.md#nine-external-proofs) supplied nine proofs for Erdős 1085, Gaschütz, Erdős 80, graph packing and special cases of Casas–Alvero. All 42 passed Lean 4.36 type, axiom and module checks. The [catalog](../benchmarks/formal-conjectures/2026-12-16/statements.csv) lists the remaining 38 as unfilled and reserves every entry for evaluation.

## Check for drift

Run from the repository root using Python 3.10 or newer. The first command validates the inventory and the cross-references to the registries offline. The second queries public GitHub refs with Git and reports any changes, including changes to branches other than the default branch.

```sh
python scripts/check_formal_sources.py
python scripts/check_formal_sources.py --live
```

The live check is read-only. It returns a nonzero exit code for changed or unreachable sources. An unavailable repository has its own status. The digest includes HEAD, all branch heads and all tags. An annotated tag contributes its own object ID once. The comparison excludes pull request refs and peeled copies of annotated tags.

The archive audit checked the Git objects, branch and tag refs, commit counts and root trees. A matching revision establishes source identity. Lean verification also requires the pinned dependencies, the declaration's exact type and an audit of its transitive axioms. Verify the statement against the paper before using a formal result as evidence for a mathematical claim. Project license review and training approval remain separate.
