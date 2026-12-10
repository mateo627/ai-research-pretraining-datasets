# Lean 4 retrieval, proof-repair/migration and prover-protocol benchmarks (as of 2026-12-09)

Three things matter most for your setup:

- **"Comparator v4.34.1" does not appear to exist.** Lean v4.34.1 is real (2026-09-24), but the standalone Comparator repo's tags go v4.34.0 (2026-09-14) then v4.35.0-rc1, and the repo was archived on 2026-10-20. Whether the v4.34.0 tag builds against Lean 4.34.1 is unverified.
- **No dedicated Lean/Mathlib version-migration repair benchmark turned up.** I also found nothing named "LeanFix" or "ProofRepair" for Lean 4. The closest assets are a compile-validated multi-version corpus at v4.27.0 and drift measurements on miniF2F proofs.
- **Published prover budgets are not on a common scale.** They are reported in pass@k, H20 GPU-days, dollars, tool calls or "one attempt" that hides 16–50 inner iterations.

Evidence grades: unmarked claims come from the primary page I read; "(snippet)" means a search summary or secondary source only.

## 1. Premise selection and Mathlib retrieval

**Lexical vs neural, proof-state premise selection**

| Benchmark | Lexical / symbolic | Neural | Source |
|---|---|---|---|
| LeanDojo Benchmark, random split | BM25 R@1 6.7, R@10 17.2 | ReProver R@1 13.5, R@10 38.4 | [2306.15626](https://www.alphaxiv.org/abs/2306.15626) (snippet, AI overview) |
| LeanDojo Benchmark, novel_premises | BM25 R@1 5.9 | ReProver R@1 9.1 | same (snippet) |
| LeanHammer Mathlib-test (500 theorems, Lean v4.16.0) | MePo R@16 38.4, R@32 42.1 | LeanPremise-large R@16 63.5, R@32 72.7; ReProver 35.1 / 38.7 (different ground-truth definition) | [2506.07477](https://arxiv.org/html/2506.07477v2) |
| Graph-augmented retrieval, LeanDojo Mathlib | none | ReProver 13.42 / 39.60 → 18.31 / 50.33 (R@1 / R@10) | [2510.23637](https://arxiv.org/html/2510.23637v2) (snippet) |
| CSLibPremiseBench (801 tasks, CSLib not Mathlib) | BM25 MRR 0.5061 | structure-guided rerank 0.5236, not a reliable margin | [2605.14549](https://arxiv.org/html/2605.14549) (snippet) |

- LeanHammer has no BM25 row; MePo and a random forest are its only non-neural baselines.
- In the hammer, proof rate in the cumulative setting is 16.9% with no premises, 27.5% with MePo, 33.3% with LeanPremise-large and 43.0% with ground-truth premises.
- MePo's parameters were tuned on the test data, per the paper's Appendix C.
- LeanDojo-v2 ([2611.09048](https://arxiv.org/abs/2611.09048)) reportedly contains no retrieval or proving numbers (snippet; I did not read the PDF).

**Declaration search (query → Mathlib declaration)**

| Benchmark | BM25 | Best neural | Notes |
|---|---|---|---|
| [LeanExplore Bench](https://arxiv.org/html/2612.00494) (3,200 queries, MRR@10, test split) | 31.4 | Lean Finder 83.4, LeanSearch 73.6, Octo Search 67.0, LeanExplore 48.4 | BM25 is a lower bound (not graded for alternative answers) |
| same, single-name queries (n=128) | 76.1 | Lean Finder 67.8 | the only form where BM25 wins |
| same, formal / goal queries | 50.7 / 39.9 | Lean Finder 91.5 / 92.9 | |
| [MathlibQR](https://arxiv.org/html/2605.13137v2) (810 queries, nDCG@10) | none | LeanSearch v2 + rerank 0.623, LeanFinder 0.533, LeanExplore 0.393 | corpus Mathlib v4.28.0-rc1 |
| MathlibMPR (69 theorems, premise-group R@10) | none | LeanSearch v2 reasoning 46.1; ReProver 5.5; LeanStateSearch 9.3 | authors call the gap a scope mismatch |

- LeanExplore Bench queries and grades were written by language models with no human review. Its "Lumen" row (92.5) was designed on the dev split by the benchmark's own authors.
- Counting alternative valid answers lifts hosted-engine scores by 8–12 points, so a new engine needs the same grading before comparison.

**Retrieval vs parametric solving**

| Setting | Without retrieval | With retrieval | Source |
|---|---|---|---|
| ReProver, LeanDojo random / novel | 47.6% / 23.2% | 51.2% / 26.3% | 2306.15626 (snippet) |
| Hilbert, miniF2F (Goedel-V2-32B prover) | 97.9%, 862 reasoner calls | 99.2%, 548 reasoner calls | [2509.22819](https://arxiv.org/html/2509.22819v2) |
| Sonnet 4.5 reflection loop, FATE-H (n=100) | 4% | 20% (LeanSearch v2 reasoning) | 2605.13137 |
| h1 + Gemini 3.1 Pro, FATE-X, $50 cap | 49 | 63 (all tools, not search alone) | [2610.35962](https://arxiv.org/html/2610.35962v2) |

- Competition-style problems are mostly solved parametrically; retrieval pays on library-heavy problems.
- Seed-Prover 1.5 makes about 10 search calls per trajectory on FATE-H against 1–2 on Putnam ([2512.17260](https://arxiv.org/html/2512.17260)).
- Lean Finder reports only "modest improvements" when plugged into whole-proof provers ([2510.15940](https://arxiv.org/html/2510.15940)); its Table 8 numbers were cut off.

## 2. Proof repair and version migration

**What exists**

| Asset | What it is | Use for a 4.34.1 migration |
|---|---|---|
| [iiis-lean/lean-math-formal-corpus](https://huggingface.co/datasets/iiis-lean/lean-math-formal-corpus/blob/main/README.md) | 2,877 rows from 10 benchmarks, 2877/2877 compiling at v4.27.0, with per-row `theorem_repairs` / `proof_repairs` logs | Best starting point: forward-port 7 minor versions instead of 16–27 |
| [Lean Refactor](https://arxiv.org/html/2605.20244) Table 6 | 194 miniF2F proofs written at v4.19.0, recompiled unchanged at later releases | Gives the expected rot rate |
| [Lean Pool](https://arxiv.org/html/2609.25199v1) Table 2 | Project-level breakage for six bumps, 4.30.0-rc2 → 4.34.0, repaired by agents with maintainer review | Breakage rate near your target version; no (broken, fixed) dataset released |
| [APRIL](https://arxiv.org/html/2602.02990v2) | 260,125 synthetic repair tuples at Lean 4.22.0-rc4 | Error-conditioned repair training only; no cross-version errors |
| [AXLE](https://arxiv.org/html/2606.26442) `repair_proofs` | Deterministic passes, including removing `set_option` names that no longer exist; multi-version environments | Cheap first pass before an LLM loop |
| [APE-Bench](https://arxiv.org/abs/2504.19110) | Proof-engineering tasks mined from Mathlib commits | Not repair-specific (100 tasks from 67 commits is snippet-only) |

- The corpus covers miniF2F_v2 (488), PutnamBench (672), ProofNet# (371), CombiBench (100), FATE-H/X (200), LeanCat (100), ProverBench (325), Herald, NuminaMath and IMO-Steps.
- Its back-ports left 160 rows unresolved at v4.15.0 and 31 at v4.9.0; repairs were manual, not automated.
- PutnamBench's own `lean4/lean-toolchain` on main reads `leanprover/lean4:v4.33.1`, one minor version below your pin.
- ProofNet-Verified reportedly ships a v4.34.0 environment plus an archived 4.28 one ([repo](https://github.com/marcusm117/ProofNet-Verified), snippet).

**How fast things rot**

| Measurement | Result |
|---|---|
| miniF2F proofs, v4.19.0 → v4.22.0 / v4.26.0 / v4.29.0 (originals) | 187 / 141 / 140 of 194 still compile |
| Lean Pool projects failing per bump | 44/59, 58/91, 100/143, 19/145, 3/148, 97/191 |
| Goedel-Prover-V2-32B, Mathlib 4.9 → 4.19, same checkpoint | miniF2F pass@64 90% → 80%; PutnamBench 86 → 75 |

The Goedel-Prover-V2 row is secondhand: [2608.28639](https://arxiv.org/html/2608.28639) attributes it to ProofOptimizer ([2510.15700](https://arxiv.org/html/2510.15700)), and the passage was in a truncated appendix I could not read. If it holds, scores on a migrated benchmark are not comparable to published ones for provers trained on 4.9-era Mathlib.

**Error-message-guided repair loops**

| System | Loop | Gain |
|---|---|---|
| Goedel-Prover-V2 | 2 revision rounds with compiler errors, 40k tokens | miniF2F pass@32 88.1 → 90.4; removing error messages "significantly lowers performance" |
| Kimina-Prover | 1 fix round | pass@32 84.0 → 86.4; on 59 hard problems 16+16 attempt-and-fix 35.6% vs 32 fresh samples 28.8% |
| APRIL fine-tunes | single-shot repair, no search | Goedel-8B 15.5% → 34.6%; with/without error message was not ablated |
| ProofOptimizer | Goedel-V2-32B repairs failed simplifications | 62.2% repaired on miniF2F, 17.4% on PutnamBench; underperforms resampling |

**Migration-specific cautions**

- Proofs that "passed" at Lean 4.9 must be re-verified, not trusted. An `apply?` bug before Lean 4.20.0 hid `sorry`; an audit found 31–44% of DeepSeek-Prover-V2-7B's PutnamBench successes depended on `sorryAx` (2608.28639).
- Published prover outputs are pinned to old toolchains: DeepSeek-Prover-V2 to 4.9.0, Seed-Prover to 4.14.0, Kimina to 4.15.0 ([SafeVerify branches](https://github.com/GasStationManager/SafeVerify)).
- Statement migration can change meaning. ProofNet# swapped a hand-rolled perfect-set definition for Mathlib's `Perfect`, which "changes the nature of the mechanization" ([2606.29493](https://arxiv.org/html/2606.29493v1)).
- Lean 4.34.1 itself fixes two kernel soundness holes (#15241, #15289) and one threading bug; nanoda is listed as unaffected by both ([release notes](https://lean-lang.org/doc/reference/latest/releases/v4.34.1/)).

## 3. Prover evaluation protocols and budgets

| System | Budget as reported | Headline result | Lean version | Final check described |
|---|---|---|---|---|
| [DeepSeek-Prover-V2](https://arxiv.org/html/2504.21801) 671B CoT | pass@32 / 1024 / 8192 | miniF2F-test 82.4 / 86.6 / 88.9%; PutnamBench 47/658 @1024 | 4.9.0-rc2 | compile only |
| [Kimina-Prover](https://huggingface.co/blog/AI-MO/kimina-prover) 72B | pass@32 / 1024; search "≈42,000 passes upper bound" | 84.0 / 87.7%; 92.2% with search | Mathlib v4.15 | not stated |
| [Goedel-Prover-V2](https://arxiv.org/html/2508.03613) 32B | pass@32 … 8192; self-correction to 1024 | 88.1% @32, 92.6% @1024 with self-correction; PutnamBench 86/644 @184 | 4.9.0-rc1 | compile only |
| [STP](https://arxiv.org/html/2502.00212) | pass@128 / 3200 / 25,600; 200 s, 15 GB per proof | miniF2F 61.2 / 65.0 / 67.6%; PutnamBench 8/644 @3200 | not visible | compile only |
| [Seed-Prover 1.0](https://www.alphaxiv.org/abs/2507.23726) | light / medium / heavy | miniF2F-test 99.6%; PutnamBench 331/657 | 4.14.0 (via SafeVerify branch) | not found |
| [Seed-Prover 1.5](https://arxiv.org/html/2512.17260) | 10 H20-days per problem | PutnamBench 580/660; FATE-H 80, FATE-X 33 | v4.22.0 | compile; no `native_decide` on Putnam; no axiom audit described |
| Aristotle ([2510.01346](https://arxiv.org/abs/2510.01346)) | not found | IMO 2025 5/6 | not found | not found |
| [Hilbert](https://arxiv.org/html/2509.22819v2) | adaptive; avg 548 reasoner + 391 prover calls on miniF2F | miniF2F 99.2%; PutnamBench 462/660 | v4.15.0, Kimina Lean Server | compile; no axiom audit described |
| [AxProverBase](https://arxiv.org/html/2602.24273v3) | "pass@1" = 50 iterations, Opus 4.5, 32k thinking | PutnamBench 54.7%, $12.6 per problem | 4.24 | no `sorry` / axioms / `apply?`, plus LLM reviewer |
| [Goedel-Architect](https://arxiv.org/html/2606.06468) | "pass@1" = 1 blueprint + up to 16 refinements | PutnamBench 75.6%; 597/672 at pass@4 with informal-proof seeding; $0.44 per problem | not stated | statement kept byte-for-byte; no independent final check |
| Aleph Prover | dollars per problem | PutnamBench 668/672 (≈$68), later 672/672 (≈$74) | not found | closed (snippet only) |
| [h1](https://arxiv.org/html/2610.35962v2) | cost cap per problem | PutnamBench 670/672 single run (GPT-5.5) | truncated appendix | SafeVerify against original statement |

- Seed-Prover 1.5's single run is a 64K sequence with at most 28 tool calls; each lemma gets Pass@3×3, and search depth goes 4 then 8.
- Seed-Prover 1.0's light/medium/heavy definitions come from secondary sources only: light is 8–16 refinement rounds, heavy uses a pool of about 5,000 conjectures over days. The 1.5 paper gives medium as both 18 and 20 H20-days per problem.
- Hilbert's worst case is 4.5K reasoner calls and 11.3K total calls; "avg pass@1840" is a leaderboard label, not the paper's.
- "pass@184" for Goedel-Prover-V2 is never defined in the paper, and it does not say whether revision rounds count as passes.
- Aristotle's search is Monte Carlo Graph Search with a model of over 200B parameters (AI-generated overview only); no compute or wall-clock figures surfaced.
- Verifier-call counts are almost never published. The exceptions are 2608.28639 (calls equal the pass budget) and Aleph's 637-problem run (23 to 27,161 Lean checks per problem, snippet).

## 4. Anti-cheat: Comparator and nanoda

- **What Comparator guarantees:** the solution proves the same statement as the trusted challenge (including transitively used definitions), uses only permitted axioms, and replays through the kernel from an export, with the build sandboxed ([README](https://github.com/leanprover/comparator)).
- **Version fit:** at 4.34.x you need the standalone repo plus `landrun`, a matching `lean4export`, and `nanoda_bin`. `lake comparator`, `--paranoid` and bundled nanoda only arrive in v4.35.0, which also swaps `landrun` for `bubblewrap` ([4.35.0 notes](https://lean-lang.org/doc/reference/latest/releases/v4.35.0/)).
- **Native evaluation:** since 4.29.0 `decide +native` and `bv_decide` add one axiom per computation, so they fail a three-axiom allow-list. External checkers cannot check such proofs at all ([reference](https://lean-lang.org/doc/reference/latest/ValidatingProofs/)).
- **nanoda config trap:** its README says `Lean.trustCompiler` is "often" permitted; leave it out.
- **Definition holes are gameable:** the Comparator README says such solutions "must always be checked with an additional (potentially human) verifier". This matters for PutnamBench's 346 answer-placeholder problems.
- **Cost:** on 1,000 production pairs at Lean 4.27.0, Comparator's median was 95.7 s and 62 timed out at 600 s; it agreed with AXLE on all 938 conclusive pairs (AXLE paper, by AXLE's authors).
- **Deployed patterns:** FrontierMath Erdős gates on Comparator with the Lean kernel only ([2609.25050](https://arxiv.org/html/2609.25050)). [bigospeedrun/verifier](https://github.com/bigospeedrun/verifier) runs Comparator as the blocking gate and nanoda as an advisory second pass, where a nanoda timeout does not block but a real rejection does.
- **What it does not cover:** statement fidelity. ProverBench had 199 axiom findings in its problem files, and an audit of 10,318 problems produced 4,833 static findings, 398 of them proven defects (2606.29493).

## Unverified claims for the auditors

1. "Comparator v4.34.1": not in the tags list I saw; the page was paginated, though ordered by date. Compatibility of tag v4.34.0 with Lean 4.34.1 is untested.
2. The Goedel-Prover-V2 90% → 80% toolchain drop: secondhand only.
3. Seed-Prover 1.0 setting definitions, the 99.6% and 331/657 figures: secondary sources; the arXiv HTML returned 404 and the PDF was unreadable.
4. Aristotle architecture details: AI-generated overview; budgets, Lean version and verification not found.
5. All Aleph Prover numbers: snippets, with conflicting cost figures ($40 vs $68 per problem; $300 vs $400 cap).
6. LeanDojo BM25 / ReProver numbers: AI-generated overview, not the paper's tables. LeanDojo Benchmark 4 numbers were not retrieved.
7. 2510.23637, CSLibPremiseBench, ProofNet-Verified, APE-Bench sizes, REAL-Prover and miniCTX retrieval findings: snippets only.
8. LeanDojo-v2 having no evaluation numbers: third-party summary.
9. PutnamBench leaderboard rows: the live table did not render; I used the January 2026 snapshot reproduced in 2602.24273. The page gave no verification policy.
10. Several primary pages were truncated at 100k characters, so appendices (Hilbert A.6 verifier calls, h1 C.1/C.2/C.7, Lean Refactor Table 9) are unread.
11. Mathlib having a `v4.34.1` tag: implied only by a third-party upgrade PR title (snippet).
12. Absence of a migration-repair benchmark is a negative result from six targeted searches, not proof none exists.

## Blocked on me

Nothing.

## Changed

No repos, checkpoints or project files were touched and no GPU jobs ran. One side effect: three PDF fetches (Seed-Prover 1.0, Seed-Prover 1.5, Hilbert) were auto-saved by the fetch tool into this session's `tool-results` folder under the Claude client's projects directory.

## Found

| Area | Finding | Confidence |
|---|---|---|
| Comparator pin | Lean v4.34.1 exists; Comparator tag v4.34.1 does not appear to; use tag v4.34.0 or move to ≥4.35.0 for `lake comparator --paranoid` | High on tags seen, untested on compatibility |
| Lexical vs neural | BM25 loses badly except on exact-name queries (76.1 vs 67.8); neural selectors roughly double recall over ReProver-era baselines | High for LeanExplore Bench and LeanHammer |
| Retrieval vs parametric | Small effect on competition math (−1.3 points for Hilbert), large on library-heavy sets (4% → 20% on FATE-H) | Medium; different harnesses |
| Migration benchmark | None dedicated; best substitute is the v4.27.0 multi-benchmark corpus with repair logs | Medium (negative result) |
| Rot rate | 28% of miniF2F proofs break across 10 minor versions; 2–75% of projects break per bump near 4.34 | High |
| Repair loops | One or two error-guided rounds add about 2 points at pass@32; fresh sampling can beat repair on long proofs | High |
| Budgets | No common unit; "pass@1" hides 16–50 inner iterations in agentic systems | High |
| Anti-cheat in papers | Most prover papers describe compile-only acceptance; only h1 and benchmark harnesses name SafeVerify or Comparator | High for pages read |