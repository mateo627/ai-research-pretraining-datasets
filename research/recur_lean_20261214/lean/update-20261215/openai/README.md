# Beal, Fermat and the OpenAI Math release

The [15 December pull request](https://github.com/openai/math/pull/9) added formal statements and proposed Lean proofs for Beal’s conjecture and Fermat’s Last Theorem. The [scope notes](https://github.com/openai/math/blob/b114a055eff859a44125453ac48797b1e16702db/lean/docs/385.md) distinguish the Lean route from the proof in the manuscript. The accompanying three papers’ main results lie outside those two formal targets.

## What changed

| Item | Measurement | What it tells us |
| --- | ---: | --- |
| Lines added across the pull request | 155,503 | Includes preprints, verification material and documentation |
| Lines added in 669 Lean files | 98,716 | 661 new files and eight edits |
| Lines added in the Beal directory | 98,128 | 655 new files |
| Total paths in the current tree | 226,409 | 223,487 before this release |
| Time between merges | 62 h 17 min 39 s | [PR 8](https://github.com/openai/math/pull/8) on 12 December at 17:28:30 UTC and PR 9 on 15 December at 07:46:09 UTC |

For positive integers satisfying $a^i+b^j=c^k$, Beal’s conjecture says that $a,b,c$ share a prime whenever all three exponents are at least three. The public Lean files give the [common prime statement](https://github.com/openai/math/blob/b114a055eff859a44125453ac48797b1e16702db/lean/OAI/NumberTheory/Beal/Main.lean#L31-L44) and [a greatest common divisor version](https://github.com/openai/math/blob/b114a055eff859a44125453ac48797b1e16702db/lean/OAI/NumberTheory/Beal/GCD.lean#L33-L47). Setting all three exponents equal would force a common prime. Dividing it out would produce a smaller positive solution. Repeating this contradicts the existence of a smallest solution. See [the project’s Fermat proof](https://github.com/openai/math/blob/b114a055eff859a44125453ac48797b1e16702db/lean/OAI/NumberTheory/Beal/FermatLastTheorem.lean#L32-L38). Fermat’s Last Theorem was already known. The relevant claim is an alternative route to it.

The Beal manuscript also treats the Nagell–Ljunggren equation and the signed Catalan equation over the rationals. The other manuscripts address powerful progressions, including the Erdős–Mollin–Walsh conjecture, simultaneous adelic comparison, and absolute spectral height inequalities. They do not acquire formal status from the existence of neighboring Lean code.

The [donor’s page](https://www.bealbankusa.com/who-we-are/our-founder/the-beal-conjecture/) documents a $1 million prize. Neither that page nor either pull request establishes that anyone submitted a prize claim, that an adjudicator accepted a solution or that money was awarded. The donor page can lag a new release.

## Where the data overlap

We read 212,302 module paths, omitting the Lake configuration file. These contain 212,262 unique byte strings. Every repeated occurrence keeps its module identity. All declared headers were read with [the Lean 4.34.1 parser](Imports.lean) without running project commands. A separate text scanner agreed on the import sets. The graph has 502,869 distinct internal edges. A graph traversal from each challenge and each solution agreed with an independent propagation through a topological ordering. The challenge files with `sorry` placeholders are separate from the intended proofs.

| Solution | Local files including the root | Files shared with the Fermat solution |
| --- | ---: | ---: |
| Fermat’s Last Theorem | 925 | 925 |
| Beal, greatest common divisor form | 924 | 924 |
| Classical abc | 507 | 251 |
| Effective abc | 569 | 251 |
| Extended Riemann hypothesis | 1,081 | 248 |

**Keep the Beal and Fermat examples together when splitting a dataset.** At repository level, 39,098 files belong to more than one solution closure. Shared files may only provide tactics or definitions. Their presence alone cannot establish that one proof logically depends on an earlier conclusion. See [all configurations](Challenges.csv), [pairwise overlap](Overlap.csv) and the [summary](Summary.json). The overlap_group column connects tasks sharing a source hash anywhere in their local prompt or solution closures. This strict rule yields 279 components, the largest containing 84 configurations. It does not detect semantic equivalence across differently written proofs.

The [pinned Hugging Face dataset](https://huggingface.co/datasets/Omega-Factory/openai-math-dec2026-verified/tree/82a163ea06cf0f7921a10eec49bc1ee287da254c) represents the earlier GitHub tree. I compared the UTF-8 bytes of 210,925 modules and both sources in each of 455 challenge pairs to that tree. Every field matched its source blob. Three module sources and five challenge sources changed in the next release. The nested Hodge challenge and the two new targets lack corresponding pairs. [Shard digests](Hugging-Face-parts.csv) and [matching results](matched.json) preserve the comparison.

The import lists tell a different story. Comparing explicit Lean header imports as sets on the earlier code, 18,657 rows had a mismatch. There were 45,547 omitted dependencies, of which 39,973 were internal, plus 250 entries found only in metadata. For example, the array for [DiscreteMoment](https://github.com/openai/math/blob/0a7d702ba75db81ba09de7600adeefcd637588c1/lean/OAI/Algebra/DiscreteMoment.lean) misses both public imports at the top. Parsing the headers again protects against underestimating overlap.

## Independent bounded checks

[Our enumeration](finite40.cpp) matched every published line for three finite searches in the Beal supplement.

| Search | Input pairs | Sum hits | Difference hits | Coprime hits |
| --- | ---: | ---: | ---: | ---: |
| Section 2, powers, 57-bit bound | 271,433,350 | 167 | 258 | 0 |
| Section 7, 57-bit bound | 15,585,392,628 | 1,258,883 | 2,271,445 | 0 |
| Section 7, 65-bit bound | 20,737,102,464 | 226,264 | 427,429 | 0 |

The second and third rows include all eight reported coordinate sums modulo $2^{64}$. These are hit counts, so a pair can contribute in more than one column. The bounds, input construction and threshold inclusions are explicit in the code. This reproduction covers the two specific search logs only. It cannot prove the reductions to bounded searches.

For the powerful progression supplement, 137 step-one hits collapse to 46 distinct pairs and 43 step-two hits to 15. [The integer audit](progression.py) checks prime certificates, the recorded partitions and 2,198 step-two jobs. [The Lean witness argument](Witness.lean) and [generated proof terms](generate.py) exclude all 61 recorded center–step combinations as powerful triples. Each case exhibits a prime dividing a number once. The result was checked in Lean 4.34.1 and replayed from a fresh environment using Lean’s own kernel. This validates the supplied witnesses and leaves open whether the finite lists are exhaustive. A separate replay with the same implementation has common failure modes.

## Reproduction

Use Python 3.10 or later. The first test reads only these tables. The Git option checks the original diff and tree identities using a local clone of openai/math with both release histories.

    python audit_public.py
    python audit_public.py --git /path/to/math
    g++ -O3 -std=c++17 finite40.cpp -o finite
    ./finite > results.csv
    python check_finite.py results.csv /path/to/Beal-preprint/verification

In an empty output directory run `python /path/to/progression.py /path/to/EMW-preprint/verification/computations`. Then run `python /path/to/generate.py . RecordedCenters.lean`. The generator can also use the small checked tables alongside this report. In the project’s pinned Lean environment, make a local copy of Mathlib/NumberTheory/LucasPrimality.lean named ReviewLucas.lean. Keep the original notice and Apache 2.0 license. Build that file, Witness.lean and RecordedCenters.lean in order on an isolated search path. The original mathlib commit is `d13f23b723b8a846827a245b89c10fc7d3f11612`.

[Descent.lean](Descent.lean) gives a separate conditional descent argument. It assumes a common divisor property explicitly. [CheckTargets.lean](CheckTargets.lean) specifies three checks on the published modules. [The verification plan](Check-plan.md) separates source provenance, formal rechecking, numerical reproduction and prize status. This report records the source and finite checks. A full upstream formal run requires its own completion record.
