# Formal Conjectures · 16 December 2026

The nine Lean files in the [Google DeepMind source diff](https://github.com/google-deepmind/formal-conjectures/compare/6d4b1f312c615f635929deee443bc13ca01d6110...e7cc25ef7907e85531f9d50f775cf9f341359c46) contain **54 theorem declarations** at the newer commit. This count includes unchanged declarations in those files. Sixteen already had proofs. Three additional declarations in [Erdős 635](https://github.com/google-deepmind/formal-conjectures/blob/e7cc25ef7907e85531f9d50f775cf9f341359c46/FormalConjectures/ErdosProblems/635.lean) now have local proofs. All 19 passed type equality, transitive axiom checks and module replay. Thirty-five remain unfilled in this package.

| Changed file | Original proofs | Local proofs | Unfilled here |
| --- | ---: | ---: | ---: |
| van Dam–Haemers | 0 | 0 | 1 |
| Erdős 1085 | 0 | 0 | 7 |
| Erdős 117 | 7 | 0 | 3 |
| Erdős 357 | 0 | 0 | 17 |
| Erdős 635 | 2 | 3 | 1 |
| Erdős 837 | 0 | 0 | 1 |
| Open Quantum Problem 18 | 2 | 0 | 1 |
| Non-inner automorphisms | 3 | 0 | 4 |
| Prime divisors | 2 | 0 | 0 |

A status such as “research solved” can refer to a paper or a separate formalization. Here “unfilled” means that the source declaration uses a placeholder and we have no checked replacement in this package. See [audit.json](audit.json) for each source line and its original axiom set, and [certificates.json](certificates.json) for the 19 accepted statements. Keep this evaluation material outside training mixtures.

## What the three proofs establish

For $A \subseteq \{1,\ldots,N\}$, call $A$ admissible at threshold $t$ when $a,b \in A$ and $b-a \ge t$ imply that $b-a$ does not divide $b$. [Fc635.lean](Fc635.lean) retains the upstream definitions of admissibility and maximum size.

- [Threshold one](FcCases635.lean#L38). The maximum is $\lfloor(N+1)/2\rfloor$. At most one number from each consecutive pair can occur. All odd numbers together attain the bound.
- [Threshold two](FcCases635.lean#L158). For $N \ge 4$, take all odd numbers and add $2,8,32,\ldots$ up to a suitable cutoff. Their positive differences obey the divisibility constraint. This gives at least $N/2+\log(N)/(2\log 4)$ elements.
- [Part II](FcCases635.lean#L370). For every fixed $t \ge 1$ and every $\varepsilon>0$, all sufficiently large $N$ satisfy $|A| \le (1/2+\varepsilon)N$ for every admissible $A$.

The first two constructions follow the upstream comments. Part II is an existing mathematical result. The contribution here is an executable Lean proof. Part I asks for the general exact maximum and remains unfilled.

### Why the asymptotic argument works

Choose finitely many primes $p\ge t$ whose reciprocal sum $\mu$ is at least $k^2$, where $k=2/\varepsilon$. Round $N$ up to a multiple $B$ of twice their product. The rounding cost depends only on $t$ and $\varepsilon$.

For each integer from 1 to $B$, let $w(x)$ count how many selected primes divide it. Its mean is $\mu$. Distinct prime divisibility indicators have zero covariance on this interval, so the sum of squared deviations is at most $B\mu$. On the other hand, dividing the multiples of any selected prime in $A$ by that prime gives a threshold-one set. Thus $\sum_{x\in A}w(x) \le B\mu/2$.

Sum $2k(\mu-w(x))\le(w(x)-\mu)^2+k^2$ over $A$. Combining the bounds gives $|A|\le(1/2+1/k)B$. The fixed rounding cost fits inside the remaining $\varepsilon N/2$ once $N$ is large enough.

## Reproduce the checks

This directory pins Lean 4.36.0 and [Mathlib at fc4f59e5](https://github.com/leanprover-community/mathlib4/commit/fc4f59e577feb1a4956671bc04ac18aaaf8cd842). The upstream project targets Lean 4.34.1. For these focused checks we replaced the umbrella import with Mathlib and the required support modules, removed catalogue annotations, and marked the spectral set definition as noncomputable in the source audit. The proof build omits unfinished declarations and their answers. The original Git history stays unchanged.

From this directory, use Python 3.10+ to check the packaged hashes, counts, build order and recorded axiom sets. An optional full Git clone of Formal Conjectures lets you check the nine upstream blobs and the source lines too.

~~~sh
python3 verify.py
python3 verify.py --source /path/to/formal-conjectures.git
~~~

With Elan installed, initialize the pinned dependency and run the actual Lean checks. The first two commands may download dependencies. The Python script uses a temporary build directory.

~~~sh
lake update
lake exe cache get
lake env python3 verify.py --lean
~~~

[CheckFC01.lean](CheckFC01.lean) restates each selected type from the pinned source, applies the corresponding proof, compares the types with Lean's `Kernel.isDefEq` and collects transitive axioms. The verifier requires an exact match to the 19 certificates. The only permitted axioms are `propext`, `Classical.choice` and `Quot.sound`. It also runs `leanchecker` on each module. To additionally reconstruct the entire import closure in a fresh kernel, run `lake env python3 verify.py --fresh`. This last step can take hours. The inventory records that stronger check only after it has finished.

## Provenance

The [Formal Conjectures Authors](https://github.com/google-deepmind/formal-conjectures/blob/e7cc25ef7907e85531f9d50f775cf9f341359c46/AUTHORS) released the upstream software under [Apache 2.0](LICENSE). The source headers and audit identify the adapted files. The new Lean proofs, check module and reproduction script in this directory are also available under Apache 2.0. No upstream acceptance or endorsement is implied.
