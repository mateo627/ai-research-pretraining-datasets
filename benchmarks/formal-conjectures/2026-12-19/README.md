# Formal Conjectures on December 19, 2026

The [121-commit update](https://github.com/google-deepmind/formal-conjectures/compare/a7990fd952c136995473b4196aeb42fbe4eed81b...3398ce7d03baf15a42d6c7b022ba0d7d003138d5) touched **197 paths**. Of the 193 Lean files, 91 are new and 102 changed in place. The Erdős collection accounts for 97 files, including 27 additions. The four other changed paths are repository documentation or metadata. A changed file can contain many statements.

The last addition is [Kourovka 21.28](https://github.com/google-deepmind/formal-conjectures/blob/3398ce7d03baf15a42d6c7b022ba0d7d003138d5/FormalConjectures/Kourovka/21_28.lean). Its bound on the fraction of derangements in a finite transitive simple group still uses an admission.

## What the build established

All 193 changed Lean files and 288 local dependencies compiled under Lean 4.37.0. The [compatibility patch](compatibility.patch) adjusts five changed files and eleven dependencies. The upstream project requests Lean 4.34.1. The results below apply to the ported sources, with both source hashes recorded for each module.

| Dependencies of public theorem declarations in the 193 changed files | Count |
| --- | ---: |
| Only standard axioms, including proofs with no axioms | 269 |
| At least one use of an admission through sorryAx | 552 |
| An additional native computation assumption | 1 |
| Total | 822 |

The [catalog](targets.tsv) lists named, nonprivate, noninternal theorem declarations with a source location. The line refers to the name in the compiled source. The count includes supporting lemmas and test cases. It is not a count of solved research problems. The standard set is propext, Classical.choice and Quot.sound. Proofs can depend on assumptions stated in their theorem type. Independent proofs from other repositories are outside these source counts.

Erdős 635 is an example. The t = 1 result now has a checked proof in the source. The general first question still uses an admission. The single extra assumption belongs to the native computation in the 1729 test of Erdős 829. All 822 records are evaluation only.

The [December 16 audit](../2026-12-16/README.md) retains its original sources, 42 Lean 4.36 certificates and 38 unfilled declarations. Two of its 13 source files changed again, Erdős 635 and NonInnerAutomorphism. Their old certificates remain tied to their historical revision. Do not add counts from those files to this snapshot.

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

To reproduce the build, use an isolated workspace with the exact compiler and mathlib revisions in snapshot.json. Inspect the sources before executing Lean code. Make a separate source copy at revision 3398ce7d03baf15a42d6c7b022ba0d7d003138d5, apply compatibility.patch with git apply from that copy's root, and verify its hashes against modules.tsv. Expose the mathlib libraries and their pinned dependencies on LEAN_PATH. In the copy, begin with an empty output directory and prepend its absolute path to LEAN_PATH. For each path in the table order, create its output subdirectory and run the following command, substituting the file path and the corresponding output path.

~~~sh
lean -j1 -DautoImplicit=false -DrelaxedAutoImplicit=false -Dpp.unicode.fun=true -o OUTPUT.olean INPUT.lean
~~~

Return to this directory to run the inspection. The output and source directories must match one another. This step queries already compiled modules. It does not rebuild them or rerun the kernel from an empty environment.

~~~sh
python3 -IB verify.py --build /path/to/objects --sources /path/to/compatible-sources
~~~

The upstream project and patch excerpts retain their authors' notices under [Apache 2.0](../2026-12-16/LICENSE). The patch contains local compatibility edits and is not an upstream release.
