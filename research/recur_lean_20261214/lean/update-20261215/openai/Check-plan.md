# Beal release checks

This is an exploratory audit of public source material. I fixed the following scope before attempting to compile OpenAI’s Lean solutions. The Git and source comparisons and conditional descent proof have already run. The independent finite searches are under way. There is no statistical hypothesis test or claim of priority.

## Source identity

Use openai/math commit b114a055eff859a44125453ac48797b1e16702db. The December 15 merge and this pull request head have the same file tree. Resolve the prior edition at 0a7d702ba75db81ba09de7600adeefcd637588c1. Archive every path changed by PR 9, including the four manuscripts, build metadata, computation records, and proofs. Eliminate repeated bytes by storing aliases. Check the Git identity of the reconstructed tree and of the earlier archive separately.

## Lean

Use the pinned Lean 4.34.1 Linux build and Mathlib d13f23b723b8a846827a245b89c10fc7d3f11612. Check the public cache keys against the matching Mathlib source and declared dependencies. State whether upstream Mathlib binaries or source builds enter the trusted base. Work in a network-isolated temporary compilation directory with read-only inputs. Never run upstream project scripts. Derive an order from source imports, use the project’s autoImplicit setting and record all extra settings.

The three milestones are OAI.NumberTheory.Beal.conjecture, BealConjecture.beal_conjecture and OAI.NumberTheory.Beal.fermatLastTheorem. Check the types against independently named comparison propositions and report the transitive axioms that Lean returns. Keep the two challenge stubs separate. The declared allowed axioms are propext, Quot.sound and Classical.choice. Report any additional axioms, errors, unresolved imports, changes to source files, and partial coverage explicitly. Distinguish stock Lean type checking, any additional kernel replay, and Lean Comparator. A lexical screen offers no substitute for these tests. No result here establishes that a prize was claimed or awarded.

## Finite arithmetic

Compare independent exact enumerations with the two finite-search logs in the Beal paper. Distinguish the section 2 search from the two cases in section 7. For the powerful progression paper, check witness arithmetic and prime certificates, recorded multiplicities, and job coverage. Keep a verified table separate from any assertion that the search was exhaustive. Report exact cutoffs and any unreproduced computation. The larger height reductions require additional mathematics.

## Limits

Neither availability nor successful compilation settles agreement with all informal arguments. The Lean route can differ from the manuscript. In particular, the scope notes list no Lean formalization of the other three new papers’ main results. Research data from a publication are unsuitable for evaluation on the same publication without strict leakage controls.
