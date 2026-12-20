# Google Formal Conjectures on December 20, 2026

The [161 commits since December 16](https://github.com/google-deepmind/formal-conjectures/compare/a7990fd952c136995473b4196aeb42fbe4eed81b...e688457d92e4b8e29c5b1d9929df72c01d00191a) changed 269 paths. There are 105 new Lean files, 160 edited Lean files and four other edits. The Erdős collection accounts for 118 Lean files, including 28 additions.

The [40 commits since the December 19 audit](https://github.com/google-deepmind/formal-conjectures/compare/3398ce7d03baf15a42d6c7b022ba0d7d003138d5...e688457d92e4b8e29c5b1d9929df72c01d00191a) touched 75 Lean files. Fourteen of these are new. The 22 affected Erdős files include [problem 265](https://github.com/google-deepmind/formal-conjectures/blob/e688457d92e4b8e29c5b1d9929df72c01d00191a/FormalConjectures/ErdosProblems/265.lean). The most recent edit makes the pairwise coprimality hypothesis explicit in the Darmon–Granville variant of Fermat–Catalan.

## What Lean checked

All 265 changed Lean files and 292 local dependencies compiled with Lean 4.37.0. The upstream version is 4.34.1. The [compatibility patch](compatibility.patch) adjusts six changed files and eleven dependencies. The [module table](modules.tsv) records both source hashes for every module.

| Dependencies of named public theorems in the changed files | Count |
| --- | ---: |
| Only standard axioms, including proofs with no axioms | 430 |
| At least one admission through sorryAx | 900 |
| A native computation assumption | 1 |
| Total | 1,331 |

The [catalog](targets.tsv) includes nonprivate, noninternal theorem declarations with a name location. Line numbers refer to the compiled sources. A row may refer to a supporting lemma or a test case. Several rows can cover one research question. Each record is for evaluation only. The standard set consists of propext, Classical.choice and Quot.sound. The hypotheses in a theorem's type still apply.

For example, the [order bound in Erdős 338](https://github.com/google-deepmind/formal-conjectures/blob/e688457d92e4b8e29c5b1d9929df72c01d00191a/FormalConjectures/ErdosProblems/338.lean#L100) cites a separate formal proof and carries the solved tag. Its local declaration depends on sorryAx. In contrast, the t = 1 case of Erdős 635 has a proof with standard axioms in the source. Its general first question still contains an admission. The extra computation assumption belongs to the 1729 test in Erdős 829.

The [December 16 audit](../2026-12-16/README.md) retains 42 Lean 4.36 certificates and 38 unfilled declarations. Two of its source files changed again, Erdős 635 and NonInnerAutomorphism. The [December 19 snapshot](../2026-12-19/README.md) overlaps this release. Its command-line check was tied to its own inventory at that revision. The repository tests still validate that snapshot against its original pins. Use the current table for the cumulative counts.

## Reproducibility

* [snapshot.json](snapshot.json) pins the two source revisions, the Lean and mathlib commits, the inspected module groups and the hashes of the evidence files.
* [paths.tsv](paths.tsv) lists additions and edits with the previous and current Git blob IDs and the current SHA-256.
* [modules.tsv](modules.tsv) gives the compile order and the original and compiled SHA-256 digests. Each edit has a short explanation.
* [Inspect.lean.in](Inspect.lean.in) expands into a Lean program per batch. It reads declarations and asks Lean for transitive axioms. The checker compares the public names, their modules, name locations and axiom sets.

Run from this directory using Python 3.10 or later. The first command needs no network, Git checkout of the source project or Lean installation. The second requires a local repository containing both commits and Git with support for disabling lazy fetches.

~~~sh
python3 -IB verify.py
python3 -IB verify.py --git /path/to/formal-conjectures
~~~

To reproduce the build, use an isolated workspace with the exact compiler and mathlib revisions in snapshot.json. Inspect the sources before executing Lean code. Make a separate source copy at revision e688457d92e4b8e29c5b1d9929df72c01d00191a, apply compatibility.patch with git apply from that copy's root, and verify its hashes against modules.tsv. Expose the mathlib libraries and their pinned dependencies on LEAN_PATH. In the copy, begin with an empty output directory and prepend its absolute path to LEAN_PATH. For each path in the table order, create its output subdirectory and run the following command, substituting the file path and the corresponding output path.

~~~sh
lean -j1 -DautoImplicit=false -DrelaxedAutoImplicit=false -Dpp.unicode.fun=true -o OUTPUT.olean INPUT.lean
~~~

Return to this directory to run the inspection. The output and source directories must match one another. This step queries already compiled modules. It does not rebuild them or rerun the kernel from an empty environment.

~~~sh
python3 -IB verify.py --build /path/to/objects --sources /path/to/compatible-sources
~~~

The upstream project and patch excerpts retain their authors' notices under [Apache 2.0](../2026-12-16/LICENSE). The patch contains local compatibility edits and is not an upstream release.
