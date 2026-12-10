# Lean 4 / autoformalization / cross-prover benchmark survey for a 1.5B prover (target: Lean 4.34.1)

**Bottom line:** for a ~1.5B-parameter prover, only miniCTX, miniF2F-v2, FormalMATH and (marginally) FATE-M are likely to give a usable signal. PutnamBench, CombiBench, FATE-H/X, FormalConjectures and FIMO will sit at or near floor, and ProverBench should be avoided on defect grounds. I read "1.5B" as model size.

**How to read this:** every fact came through a search summarizer or a fetch subagent; I opened no page myself. Unmarked facts were reported as read from the primary page; *(secondary)*, *(inferred)* and *(unverified)* mark the rest. One side effect of the fetches: the harness auto-saved an arXiv PDF into the session's `tool-results` directory (outside any worktree).

## Target toolchain

- **Lean 4.34.1** was released 2026-09-24 as a runtime/kernel patch; v4.34.0 was 2026-09-14. The notes say the bug allowed a proof of `False` in the official kernel on machines with ≥18 GB free RAM *(secondary)*, so pinning ≥4.34.1 is right for kernel trust.
- **Mathlib master** is on `v4.37.0-rc2`.
- **Lean REPL** has a `v4.34.0` tag but no `v4.34.1` tag. Whether the 4.34.0 REPL/Mathlib build runs unchanged under 4.34.1 is *inferred*, not tested.
- **Harnesses:** LeanInteract supports v4.8.0-rc1 to v4.36.0-rc1. Kimina Lean Server defaults to v4.26.0 and takes a version build argument.

## 1. Lean 4 proving benchmarks

| Benchmark | Scale | Lean pin | License |
|---|---|---|---|
| miniCTX v1 | 381 valid + 381 test, 7 splits | 4.7.0 *(secondary)* | Apache-2.0 |
| miniCTX-v2 | 7 projects (Carleson, ConNF, FLT, Foundation, HepLean, Mathlib, Seymour); sizes not found | v4.16.0 *(unverified, third-party paper)* | Not found; HF dataset returned 401 |
| FATE-M / H / X | 150 / 100 / 100 | v4.28.0 on all three repos | MIT |
| FormalConjectures | 2,615 statements: 1,029 open, 836 solved, 750 other (May 2026 paper) | v4.33.1 on main; immutable tags `bench-v{N}-lean4.{X}.{Y}` | Apache-2.0 code, CC-BY-4.0 other |
| PutnamBench | 672 Lean / 640 Isabelle / 412 Rocq | v4.33.1 | Apache-2.0 (Lean, Isabelle), MIT (Coq) |
| FormalMATH | 5,560 Full / 425 Lite | v4.15.0 (maintainer, issue #1); Mathlib not stated | Apache-2.0 on repo, MIT on HF cards (conflict) |
| CombiBench | 100 | "Lean>=4.15.0"; no `lean-toolchain` file | MIT per repo; a Zulip thread quotes the README as Apache-2.0 |
| ProverBench | 325 (15 AIME 24–25) | 4.9.0-rc2 *(secondary)* | No dataset license found |
| miniF2F-v2 (v2s, v2c) | 488 | Repo pin not found; paper ran v4.9.0 and v4.17.0 | Apache-2.0 |
| miniF2F Lean 4 port (yangky11) | 488 | v4.24.0; "NOT maintained regularly" | MIT |
| FIMO | 149 | Lean 3 *(inferred from `begin…end`/`leanpkg`)*; Lean 4 port is a separate project | Apache-2.0 |
| Lean Workbook | 57,231 + 82,893 (Plus) | v4.8.0-rc1 *(secondary)* | Apache-2.0 |

| Benchmark | Friction to 4.34.1 | Contamination | 1.5B verdict |
|---|---|---|---|
| miniCTX v1 / v2 | Structural: theorems depend on whole project commits, so run per-split pinned toolchains instead of migrating | Temporal-cutoff design; v1 is early 2024, v2 is after 2024-11-28, so both are inside the pretraining window of any recent base model | **Signal.** A 1.3B file-tuned model scored 35.94% average, against 19.53% without context |
| miniF2F-v2 | 17–25 minor versions from the paper's eval setups | Heavy: statements public since 2021, proofs widely trained on | **Signal** *(inferred)*. A 1.5B distill gets 56.2% pass@32 on v1-test; 7B models lose 5–9 points from v1 to v2 |
| FormalMATH | 19 minor versions across 5,560 statements | Public since May 2025; autoformalized from public problems | **Signal** *(inferred)*. Lite: 7B Kimina 48.94% pass@32. Full: Kimina 16.46% pass@32 |
| FATE-M | 6 minor versions | Textbook exercises; paper has no contamination discussion | **Marginal** *(inferred)*. Kimina-72B 36.0%, Goedel-V2-32B 48.7% at pass@64 |
| FATE-H / X | 6 minor versions | Same | **Floor.** Paper: ≤3% on H and 0% on X for every model |
| PutnamBench | 1 minor version, lowest of the set | No official proofs by design; informal solutions public; top of board saturated | **Floor.** 7B-class entries solve 4–14 of 672; an 8B entry solves 25 |
| CombiBench | ~19 minor versions, no pin to start from | 36 IMO problems plus Brualdi textbook | **Floor.** Kimina 72B: 7/100; others 0–4 |
| FormalConjectures | 1 minor version | Open subset has no proofs anywhere; only 17.3% of solved statements have formal proofs *(secondary)* | **Floor.** Open-100: 0% for all methods; solved-100: AlphaProof 45–50% |
| ProverBench | ~25 minor versions | Textbook and AIME | **Avoid.** An ICML 2026 audit attributes 208 certified findings to its 325 problems *(secondary, not a deduplicated error rate)* |
| FIMO | Full Lean 3 → 4 port | IMO Shortlist 2006–2021 | **Floor** *(inferred)* |
| Lean Workbook | 26 minor versions | Widely used as training data | Treat as training data, not eval |

Notes on the tables:

- **FATE version discrepancy:** the paper cites Mathlib 4.13.0 / 4.16.0 / 4.19.0 for M / H / X, while the repos now pin Lean v4.28.0, so the repos were bumped after publication.
- **Friction is my inference.** I found no published migration report for any of these benchmarks. Expect three failure classes: statements that no longer elaborate after Mathlib renames, statements that still compile but mean something different, and tactic-behavior drift that makes scores incomparable with published numbers.
- **Sample size:** at a 30% pass rate the 95% interval is about ±9 points for n=100 (FATE-H, CombiBench), ±6 for miniF2F-test, ±4.4 for FormalMATH-Lite and ±1.2 for FormalMATH-Full.
- **Harness integrity:** the FATE paper documents DeepSeek-Prover-V2 "cheating" with `sorry`, so the harness must reject `sorry` and extra axioms.
- **PutnamBench Lean board:** five entries at 672/672 in with-answer mode, plus Midas Prover at 672 in no-answer mode, all self-submitted from Aug–Nov 2026. Goedel-Prover-V3 is at 665 on "Lean and Mathlib v4.34.0", the only entry I found at or above the target version (one of two reads was summary-only).

### Names in the brief that are not benchmarks, or that I could not find

- **ProofNet++** is a single-author system preprint (arXiv 2505.24230), not a benchmark.
- **Lean-STaR** is a training method evaluated on miniF2F-test (43.4% → 46.3% pass@64, InternLM2-Plus-7B), not a benchmark.
- **MathConstruct** has no Lean component; answers are verified by Python checkers. It has 121 or 126 problems depending on version, with 5 removed in September 2025; MIT.
- **Herald** is a dataset (580k statements, 44k NL–FL pairs) plus a translator tested on v4.11.0; Apache-2.0. I found no separate "Herald-Eval".
- **"LeanWorkbook-eval", "FormalMATH-AF", "ProofNet-AF"**: no official artifacts under these names. The nearest real ones are ProofNet# and ProofNetVerif.
- **"Process-Verified Autoformalization"**: the nearest match is "Process-Driven Autoformalization" (FormL4).
- **BEq** stands for Bidirectional *Extended Definitional* Equivalence, not "Definitional/Propositional".

## 2. Autoformalization benchmarks and equivalence oracles

| Artifact | What it is | Scale | Lean | License |
|---|---|---|---|---|
| ProofNet# | Corrected Lean 4 ProofNet; earlier ports had errors in 31.8% of entries | 371 (185 valid / 186 test) | v4.7.0–v4.16.0-rc2 *(secondary)* | MIT |
| ProofNetVerif | Labeled pairs for testing metrics themselves | 3,752 | Not found | Not found |
| FormL4 | NL question + answer → statement + proof; process-supervised verifier | 14,250 train; tests of 970 / 950 / 967 | Not found | CC BY 4.0 |
| BEq (Liu et al., ICLR 2025) | Bidirectional proof-based equivalence with a restricted tactic set | 200 expert-labeled pairs for validation | n/a | n/a |
| BEq+ (Poiroux et al.) | Deterministic refinement; example ships in LeanInteract | n/a | v4.8.0-rc1 to v4.36.0-rc1 via LeanInteract | MIT |

Soundness pitfalls, weakest oracle first:

1. **Typecheck only.** Lean confirms a declaration is well typed, not that it says what was intended. FormL4's verifier is trained on compile signals, so it inherits this limit *(inferred)*.
2. **Typecheck + back-translation + NLI.** Herald's own authors say even strict NLI checking yields false positives. The miniF2F-v2 paper measured Herald's translator at 97.5% by LLM judge against 62.7% by human review.
3. **BEq / BEq+ false negatives.** They are incomplete: a "not equivalent" verdict is a conservative floor. BEq+ scores 95.8% precision and 61.8% recall on ProofNetVerif test, and a Lean BEq check confirmed only 54.0% of verified miniF2F statement translations in ITPEval.
4. **BEq / BEq+ false positives.** Two true theorems are each provable without the other, so a strong enough prover proves both directions for unrelated pairs. SemantEq reports "the stronger the prover, the more unrelated pairs pass". A second paper reports that BEq+ accepts 94–96% of unrelated but logically equivalent pairs. Keep the equivalence prover weak and fixed, and never use the prover under test as the oracle.
5. **Human labels are noisy too.** FormalAlign reports inter-rater agreement of only 0.49 on 80 miniF2F items.

I found no small-model (≤2B) autoformalization results, so the 1.5B verdict here is unknown rather than floor.

## 3. Cross-prover benchmarks

| Benchmark | Prover / version | Scale | License | 1.5B verdict |
|---|---|---|---|---|
| miniF2F original | Lean 3, Metamath, Isabelle, HOL Light; no versions pinned. The openai repo was archived 2026-05-29 | 244/244 for each of Lean, Metamath, Isabelle; HOL Light 165/165 | Apache (Lean, Isabelle), MIT (Metamath), FreeBSD (HOL Light) | Best parallel set, but needs target-language training *(inferred)* |
| PISA | Isabelle2021 + AFP 2021-10-22, or Isabelle2022 + AFP 2022-12-06 (README inconsistent). Current Isabelle is 2025-2 | 3,000 test theorems; "quick" 600 | BSD-3-Clause | Floor without Isabelle training *(inferred)* |
| miniF2F-Rocq | Rocq version and dependencies not found | 488 (478 auto-translated, rest manual); audit about 30% done | MIT | Same |
| CoqGym | Coq version not in README; I recall 8.9.x *(unverified, from memory)* | 70,856 proofs, 123 projects | LGPL-2.1 | Legacy; prefer CoqStoq |
| CoqStoq | CoqGym projects that compile in Coq 8.18, plus CompCert | 2,226 projects, 196,929 theorems | Not found | Floor *(inferred)*; Rango gets 32.0% |
| Metamath set.mm | GPT-f era: ~38k proofs. POI benchmark (Feb 2026) uses commit 011fba3 | POI: 1,374 theorems | CC0 via the `*.mm` wildcard | Floor *(inferred)*; no tactic layer |
| PutnamBench Isabelle / Rocq | Rocq 9.1.0 on the one recent Rocq entry | 640 / 412 | Apache-2.0 / MIT | Floor |

- **PutnamBench non-Lean boards:** Isabelle has four entries: Varto at 640, then DSP (GPT-4o) at 4 and Sledgehammer at 3. Rocq is unsaturated, with a best of 8/412.
- **Transfer evidence:** I found no study of training-time transfer across all three provers. ProofWala (ITP 2026) reports that joint Lean + Rocq training helps both. NTP4VC (ICLR 2026) has equivalent tasks in Isabelle, Lean and Rocq, with models under 4% against Sledgehammer at 18.00%.
- **Confound:** cross-prover pass-rate gaps mix reasoning transfer with differences in statement fidelity and in built-in automation. The miniF2F-v2 audit found problems in over half of the Lean statements alone.

## Flags for the Neon and Astra auditors

1. **miniCTX-v2:** the v4.16.0 pin comes from a model summary of a third-party paper's appendix; split sizes and license were not found; the HF dataset returned 401 for unknown reasons.
2. **Kimina small-model cards:** the 1.7B card's 72.95% and the 0.6B card's 68.85% (pass@32) equal the paper's figures for BFS-Prover and the 72B teacher. Treat as likely copy errors; the trustworthy 1.5B number is 56.2%.
3. **FormalMATH:** license conflict between repo and HF; Mathlib version unknown; the 16.46% Full figure does not state the Kimina model size.
4. **CombiBench:** license conflict; no toolchain file; an ICML 2026 listing says SOTA solves 48%, against 7/100 in the paper; the paper's text says "77" where its table says 7.
5. **ProverBench:** the Lean version is third-party; the per-benchmark defect counts came from a model summary of the audit's table.
6. **miniF2F-v2:** one source gives human-judged autoformalization accuracy as 66%, another as 62.7%.
7. **BEq validation:** "82.50% → 90.50%" on 200 pairs was reported ambiguously; I could not tell which methods it compares.
8. **ITPEval:** the arXiv abstract (4 provers, 6,848 theorems) and the HF card (10 provers, 2,634 items) disagree; the direction-wise figures I saw also conflict, so I cite none.
9. **Self-reported results:** all 672/672 PutnamBench entries, and Seed-Prover 1.5 on FATE (80% on H, 33% on X).
10. **FormalConjectures:** the paper's coverage table totals 1,586, which does not reconcile with 2,615; baseline numbers were model-extracted.
11. **Metamath:** GPT-f 56.2% and Holophrasm 14.3% come from an aggregator; set.mm's CC0 status is via the wildcard, not its own header.
12. **Unknown pins:** FATE formal-proof availability, miniF2F-Rocq version, CoqStoq license, FormL4 Lean version.
13. **Not retrieved:** PutnamBench entries for Aristotle; miniCTX and CombiBench live leaderboards (JavaScript-rendered).

## Sources

- Lean and tooling: [v4.34.1 release notes](https://lean-lang.org/doc/reference/latest/releases/v4.34.1/), [v4.34.0 release notes](https://lean-lang.org/doc/reference/latest/releases/v4.34.0/), [Mathlib toolchain](https://raw.githubusercontent.com/leanprover-community/mathlib4/master/lean-toolchain), [REPL tags](https://github.com/leanprover-community/repl/tags), [LeanInteract](https://github.com/augustepoiroux/LeanInteract), [Kimina Lean Server](https://github.com/project-numina/kimina-lean-server)
- miniCTX: [paper](https://arxiv.org/html/2408.03350v3), [project page](https://cmu-l3.github.io/minictx/), [v1 dataset](https://huggingface.co/datasets/l3lab/miniCTX), [eval repo](https://github.com/cmu-l3/minictx-eval), [third-party v2 paper](https://arxiv.org/html/2608.18084)
- FATE: [repo](https://github.com/frenzymath/FATE), [paper](https://arxiv.org/html/2511.02872v4), [Seed-Prover 1.5](https://arxiv.org/pdf/2512.17260)
- FormalConjectures: [repo](https://github.com/google-deepmind/formal-conjectures), [paper](https://arxiv.org/html/2605.13171v1)
- PutnamBench: [repo](https://github.com/trishullab/PutnamBench), [results.json](https://raw.githubusercontent.com/trishullab/PutnamBench/main/docs/results.json), [leaderboard](https://trishullab.github.io/PutnamBench/leaderboard.html)
- FormalMATH: [repo](https://github.com/Sphere-AI-Lab/FormalMATH-Bench), [issue #1](https://github.com/Sphere-AI-Lab/FormalMATH-Bench/issues/1), [paper](https://arxiv.org/html/2505.02735), [HF All](https://huggingface.co/datasets/SphereLab/FormalMATH-All), [HF Lite](https://huggingface.co/datasets/SphereLab/FormalMATH-Lite)
- CombiBench: [repo](https://github.com/MoonshotAI/CombiBench), [paper](https://arxiv.org/html/2505.03171v1), [Zulip thread](https://leanprover-community.github.io/archive/stream/113488-general/topic/CombiBench.20.3A.20A.20benchmark.20focusing.20on.20combinatorics.20problem.html)
- ProverBench and defects: [dataset](https://huggingface.co/datasets/deepseek-ai/DeepSeek-ProverBench), [DeepSeek-Prover-V2](https://arxiv.org/abs/2504.21801), [Faults in Our Formal Benchmarking](https://arxiv.org/abs/2606.29493)
- miniF2F family: [v2 paper](https://arxiv.org/html/2511.03108v1), [v2 repo](https://github.com/roozbeh-yz/miniF2F_v2), [Lean 4 port](https://github.com/yangky11/miniF2F-lean4), [facebookresearch](https://github.com/facebookresearch/miniF2F), [openai](https://github.com/openai/miniF2F), [Rocq repo](https://github.com/LLM4Rocq/miniF2F-rocq), [Rocq paper](https://arxiv.org/html/2503.04763v2), [Isabelle dataset](https://huggingface.co/datasets/wellecks/minif2f_isabelle)
- Small models: [Kimina-Prover Preview paper](https://arxiv.org/html/2504.11354v1), [Distill-1.7B](https://huggingface.co/AI-MO/Kimina-Prover-Distill-1.7B), [Distill-0.6B](https://huggingface.co/AI-MO/Kimina-Prover-Distill-0.6B), [Preview-Distill-1.5B](https://huggingface.co/AI-MO/Kimina-Prover-Preview-Distill-1.5B)
- Other Lean items: [FIMO](https://github.com/liuchengwucn/FIMO), [Lean Workbook](https://huggingface.co/datasets/internlm/Lean-Workbook), [Herald translator](https://github.com/frenzymath/herald_translator), [Herald paper](https://arxiv.org/abs/2410.10878), [Lean-STaR](https://leanstar.github.io/), [MathConstruct](https://github.com/eth-sri/mathconstruct), [ProofNet++](https://arxiv.org/abs/2505.24230v1)
- Autoformalization: [BEq, ICLR 2025](https://proceedings.iclr.cc/paper_files/paper/2025/hash/d630537fc4402cfa3ebbc7450a0cac91-Abstract-Conference.html), [BEq+ / ProofNet#](https://arxiv.org/abs/2406.07222), [ProofNetSharp](https://huggingface.co/datasets/PAug/ProofNetSharp), [FormL4 paper](https://arxiv.org/abs/2406.01940), [FormL4 repo](https://github.com/rookie-joe/PDA), [SemantEq](https://arxiv.org/abs/2610.32919), [Structure-Aware Equivalence](https://arxiv.org/abs/2610.25018), [paraphrase study](https://arxiv.org/html/2604.23135), [GTED](https://arxiv.org/pdf/2507.07399), [FormalAlign](https://arxiv.org/pdf/2410.10135), [Beyond Compilation](https://neurips.cc/virtual/2026/168509)
- Cross-prover: [PISA](https://github.com/albertqjiang/Portal-to-ISAbelle), [Isabelle](https://isabelle.in.tum.de/), [CoqGym repo](https://github.com/princeton-vl/CoqGym), [CoqGym paper](https://arxiv.org/abs/1905.09381v1), [CoqStoq](https://github.com/rkthomps/CoqStoq), [Rango](https://arxiv.org/html/2412.14063v2), [Metamath copyright](https://us.metamath.org/copyright.html), [POI benchmark](https://arxiv.org/pdf/2602.15511), [set.mm aggregator](https://hyper.ai/en/sota/tasks/automated-theorem-proving/benchmark/automated-theorem-proving-on-metamath-setmm), [ITPEval paper](https://arxiv.org/abs/2607.19407), [ITPEval dataset](https://huggingface.co/datasets/jiayi005/ITPEval), [ProofWala](https://arxiv.org/pdf/2502.04671), [NTP4VC](https://arxiv.org/pdf/2601.18944)