# Formal Conjectures · 16 December 2026

The 13 Lean files in the [Google DeepMind source diff](https://github.com/google-deepmind/formal-conjectures/compare/6d4b1f312c615f635929deee443bc13ca01d6110...a7990fd952c136995473b4196aeb42fbe4eed81b) contain **80 theorem and lemma declarations** at the newer commit. This count includes unchanged declarations in those files. Lean 4.36 accepted **42 statements** after checking type equality, transitive axioms and module replay. Thirty already had proofs, three have local proofs for [Erdős 635](FcCases635.lean) and nine use proofs from six independent projects. The [catalog](statements.csv) links every statement to its original line and records the domain, subdomain and proof source. The remaining 38 have no checked replacement here.

| Changed file | Original proofs | Local proofs | External proofs | Unfilled here |
| --- | ---: | ---: | ---: | ---: |
| van Dam–Haemers | 0 | 0 | 0 | 1 |
| Erdős 1085 | 0 | 0 | 2 | 5 |
| Erdős 117 | 7 | 0 | 0 | 3 |
| Erdős 357 | 0 | 0 | 0 | 17 |
| Erdős 635 | 2 | 3 | 0 | 1 |
| Erdős 837 | 0 | 0 | 0 | 1 |
| Open Quantum Problem 18 | 2 | 0 | 0 | 1 |
| Non-inner automorphisms | 3 | 0 | 2 | 2 |
| Prime divisors | 2 | 0 | 0 | 0 |
| Erdős 80 | 3 | 0 | 1 | 1 |
| Graph packing | 3 | 0 | 1 | 3 |
| Casas–Alvero | 4 | 0 | 3 | 1 |
| Conjugacy class sizes | 4 | 0 | 0 | 2 |
| **Total** | **30** | **3** | **9** | **38** |

A status such as “research solved” can refer to a paper or a separate formalization. Here “unfilled” means that the source declaration uses a placeholder and we have no checked replacement in this package. See [audit.json](audit.json) for each source line and its original axiom set, and [certificates.json](certificates.json) for the 42 accepted statements. Keep this evaluation material outside training mixtures.

## What the three local proofs establish

For $A \subseteq \{1,\ldots,N\}$, call $A$ admissible at threshold $t$ when $a,b \in A$ and $b-a \ge t$ imply that $b-a$ does not divide $b$. [Fc635.lean](Fc635.lean) retains the upstream definitions of admissibility and maximum size.

- [Threshold one](FcCases635.lean#L38). The maximum is $\lfloor(N+1)/2\rfloor$. At most one number from each consecutive pair can occur. All odd numbers together attain the bound.
- [Threshold two](FcCases635.lean#L158). For $N \ge 4$, take all odd numbers and add $2,8,32,\ldots$ up to a suitable cutoff. Their positive differences obey the divisibility constraint. This gives at least $N/2+\log(N)/(2\log 4)$ elements.
- [Part II](FcCases635.lean#L370). For every fixed $t \ge 1$ and every $\varepsilon>0$, all sufficiently large $N$ satisfy $|A| \le (1/2+\varepsilon)N$ for every admissible $A$.

The first two constructions follow the upstream comments. Part II is an existing mathematical result. The contribution here is an executable Lean proof. Part I asks for the general exact maximum and remains unfilled.

### Why the asymptotic argument works

Choose finitely many primes $p\ge t$ whose reciprocal sum $\mu$ is at least $k^2$, where $k=2/\varepsilon$. Round $N$ up to a multiple $B$ of twice their product. The rounding cost depends only on $t$ and $\varepsilon$.

For each integer from 1 to $B$, let $w(x)$ count how many selected primes divide it. Its mean is $\mu$. Distinct prime divisibility indicators have zero covariance on this interval, so the sum of squared deviations is at most $B\mu$. On the other hand, dividing the multiples of any selected prime in $A$ by that prime gives a threshold-one set. Thus $\sum_{x\in A}w(x) \le B\mu/2$.

Sum $2k(\mu-w(x))\le(w(x)-\mu)^2+k^2$ over $A$. Combining the bounds gives $|A|\le(1/2+1/k)B$. The fixed rounding cost fits inside the remaining $\varepsilon N/2$ once $N$ is large enough.

## Nine external proofs

- [Drew Garman and BeaconLight Research](https://github.com/BeaconLight-Research/palomar-erdos-1085/tree/8482a3e2da5a0a25f77283475a01d1fdf9fc0bf5) prove the [planar lower bound](Erdos1085/LowerD2.lean) and [Lenz's lower bound in dimension four or higher](Erdos1085/LowerD4Lenz.lean) for the maximum number of unit-distance pairs. The [Palomar record](https://palomar-registry.org/entry.html?id=PALOMAR-2026-12-11-000002) uses Lean 4.35.0. The port uses the natural number multiplicity API and imports Google's identical Euclidean notation. The original [MIT license](Erdos1085/LICENSE) applies.
- [Alp Albayrak](https://github.com/alpalbayrak91-boop/gaschutz-non-inner-automorphism-palomar/tree/cd2e1b10951332cc0f533d8eee903f7e3f3f5f07) formalizes [Gaschütz's theorem and its corollary](PalGaschutz.lean). A non-abelian finite $p$-group has a non-inner automorphism of $p$-power order. Every finite $p$-group of order greater than $p$ has a non-inner automorphism. The stronger order-exactly-$p$ statement remains unfilled here. The [Palomar record](https://palomar-registry.org/entry.html?id=PALOMAR-2026-12-16-000028) uses Lean 4.37.0-rc1. The port changes the namespace to avoid collisions and uses the corresponding Lean 4.36 order lemma. The original [Apache 2.0 license](LICENSE-APACHE-1) applies.
- [nyapicom](https://github.com/nyapicom/erdos80-books/tree/183e09574ef78698bcb6ebf122024bab07c2e0cb) supplies [Erdős 80 part I](Pal80Solution.lean). The theorem negates the proposed polynomial lower bound for all densities in the specified interval. Part II is a separate question.
- [Wentao Li](https://github.com/VictorLiwentao/fc-palomar-proofs/tree/b452164b17ccd6ed00110e9610a3cc023611d326) formalizes the [Sauer–Spencer packing criterion](PalPacking.lean). Two graphs on the same finite vertex set can be packed if twice the product of their maximum degrees is strictly less than the vertex count.
- [Skyler Niedzielski](https://github.com/ChironTheCentaur/formal-conjectures-proofs/tree/552bee2e566a8321f057abaec9b8db381177a40c) proves the [prime power and twice prime power cases](PalCasasPrime.lean) of Casas–Alvero in characteristic zero. The port adds a simplification of a coefficient expression. The general conjecture remains unfilled.
- [Eonwoo Yoo](https://github.com/yooeonwoo/casas-alvero-lean/tree/f73d9ed237c4411922628a9a533c1895023e2e69) proves a [counterexample in each prime characteristic](PalCounter/Counterexample.lean). This result concerns a different field characteristic from the previous two.

The last four projects use [Apache 2.0](LICENSE-APACHE-1). The [second license copy](LICENSE-APACHE-2) preserves the original formatting of the two middle projects. Their Lean modules use distinct namespaces to separate the authors' definitions from the original definitions. [CheckFC03.lean](CheckFC03.lean) covers their five results and 14 original proofs.

[CheckFC02.lean](CheckFC02.lean) restates the four source statements with their original definitions in independent namespaces. It imports Google's metric-space definition and checks the definitions of the maximum and the automorphism predicate against the ones used by the proof authors. Lean checks both group results at their full universe generality. The audit preserves the original source status even where a separate proof exists.

## Comparing the statements

An extra argument can change a statement even when a proof still compiles. In Erdős 80, for example, the source lemma about a zero book number omits a local decidable equality instance. We preserved that omission in both the proof and its test.

Two separate Lean processes elaborated the adapted original files and the checked references. The comparison removed binder names and expression metadata, kept binder visibility, constant names and universe structure, and matched two renamed definitions from the second check module by their bodies. [The recorded expression hashes](terms.json) agree for all 42 theorem types and 26 definition checks. The comparison supplements Lean's type checks. An offline checksum check alone cannot establish theorem validity.

## Reproduce the checks

This directory pins Lean 4.36.0 and [Mathlib at fc4f59e5](https://github.com/leanprover-community/mathlib4/commit/fc4f59e577feb1a4956671bc04ac18aaaf8cd842). The upstream project targets Lean 4.34.1. For these focused checks we replaced the umbrella import with Mathlib and the required support modules, removed catalogue annotations, and marked the spectral set definition as noncomputable in the source audit. The proof build omits unfinished declarations and their answers. The original Git history stays unchanged.

From this directory, use Python 3.10+ to check the packaged hashes, counts, build order and recorded axiom sets. An optional full Git clone of Formal Conjectures lets you check the 13 upstream blobs and the source lines too.

~~~sh
python3 verify.py
python3 verify.py --source /path/to/formal-conjectures.git
python3 verify.py --source /path/to/formal-conjectures.git \
  --erdos-source /path/to/palomar-erdos-1085.git \
  --gaschutz-source /path/to/gaschutz-non-inner-automorphism-palomar.git \
  --erdos80-source /path/to/erdos80-books.git \
  --packing-source /path/to/fc-palomar-proofs.git \
  --prime-source /path/to/formal-conjectures-proofs.git \
  --counter-source /path/to/casas-alvero-lean.git
~~~

With Elan installed, initialize the pinned dependency and run the actual Lean checks. The first two commands may download dependencies. The Python script uses a temporary build directory.

~~~sh
lake update
lake exe cache get
lake env python3 verify.py --lean
~~~

[CheckFC01.lean](CheckFC01.lean) covers the 16 original proofs and three local proofs. All three check modules apply the candidate proofs to the source statements, compare their types with Lean's `Kernel.isDefEq` and collect transitive axioms. The verifier requires an exact match to all 42 certificates. The only permitted axioms are `propext`, `Classical.choice` and `Quot.sound`. It also runs `leanchecker` on each module. To additionally reconstruct the entire import closure in a fresh kernel, run `lake env python3 verify.py --fresh`. This last step can take hours. The inventory records that stronger check only after it has finished.

## Provenance

The [Formal Conjectures Authors](https://github.com/google-deepmind/formal-conjectures/blob/a7990fd952c136995473b4196aeb42fbe4eed81b/AUTHORS) released the upstream software under [Apache 2.0](LICENSE). The source headers and audit identify the adapted files. The three local Lean proofs, all three check modules and the reproduction script in this directory are also available under Apache 2.0. No upstream acceptance or endorsement is implied.
