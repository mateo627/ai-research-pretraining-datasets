Searches are done and I'm writing up the report now. It's drawn from search snippets only. I didn't open the papers or repos, so every claim below should be treated as secondary-source until the auditors check it.

# Beyond-tracker formal verification and Lean math benchmarks for a Lean 4.34.1 lab with a 1.5B model

**Epistemic status:** None of the licenses and none of the toolchain pins below was confirmed from a LICENSE file, `lean-toolchain` or `lakefile`. These are the open items for the Neon and Astra auditors.

## 0. Lean 4.34.1 context

- **Lean 4.34.1:** Lean 4.34.1 (2026-09-24) is a patch release with runtime fixes. The notes tell 4.34.0 and earlier users to upgrade. [4.34.1 notes](https://lean-lang.org/doc/reference/4.36.0/releases/v4.34.1/)
- **Kernel hardening (4.34.0):**
  - Three soundness issues found by AI adversarial testing were fixed. One was a union-find cache that made results depend on call order, which let a crafted input derive `False`.
  - `is_prop` now requires a sort.
  - Generated recursors are type-checked.
  - Objects whose 32-bit reference count overflows are now frozen.
  - **Relevance:** if a benchmark's published pass-rates were produced on an older kernel, there is a small chance that some "proofs" exploited one of these bugs. [4.34.0 notes](https://lean-lang.org/doc/reference/4.34.0/releases/v4.34.0/)
- **Nat literal cap:** The kernel now caps Nat numerals it evaluates at 128 MB (#14849). `LEAN_NAT_MAX_SIZE` raises the cap. This could affect `decide` and `norm_num` proofs with huge literals.
- **Build requirements:** GMP 6.3.0 or newer is required. `@[bv_normalize]` is now a Sym.simp set, so `bv_decide` preprocessing behaves differently.
- **Not found:** I did not find Mathlib v4.34 compatibility information. Check Mathlib's own changelog.
- **Version sensitivity of results:** Goedel-Prover-V2-32B was reported at about 90% pass@64 on miniF2F under one Mathlib version and about 80% under another. The snippet labels these "Mathlib 4.9" and "4.19", which is ambiguous. If this holds, **every benchmark pinned to an old toolchain has a version-sensitive floor**. [Reward-Oracle MCTS](https://arxiv.org/pdf/2608.28639) (unverified)
- **Migration practice:** Lean 3→4 version drift and mathlib API rot are listed as benchmark decay faults. The remedy is to pin the toolchain and Mathlib commit per run. [Faults in Our Formal Benchmarking](https://arxiv.org/pdf/2606.29493)

## 1. Formal software verification and verified code synthesis

| Benchmark | Source | Scale | Verifier and compat risk | Metric | License | 1.5B signal |
|---|---|---|---|---|---|---|
| **VERINA** | [arXiv 2505.23135](https://arxiv.org/abs/2505.23135), [GitHub](https://github.com/sunblaze-ucb/verina), [HF](https://huggingface.co/datasets/sunblaze-ucb/verina) | 189 Lean tasks (code, spec, proof, plus compositions) | Lean. README default is **v4.18.0**. An optional `setup_lean_v424.sh` enables `grind`. **Migration to 4.34.1 is untested and 16 minor versions away.** [Reservoir mirror](https://reservoir.lean-lang.org/@sunblaze-ucb/verina) | pass@1 per sub-task. v2 abstract: o4-mini 61.4% code, 51.0% spec, **3.6% proof**. An ICLR poster page reports o3 at 72.6%, 52.3% and 4.9%. | Not found | Code and spec sub-tasks give signal. **Proofs are at floor for a 1.5B model.** |
| **CLEVER** | [arXiv 2505.13938](https://arxiv.org/abs/2505.13938) (NeurIPS D&B 2025) | 161 of 164 HumanEval problems | Lean. Pin not found. | End-to-end pass needs both the spec-equivalence proof and the implementation proof. SOTA LLMs few-shot solved at most 1 of 161. | Not found | **Hard floor at 1.5B (about 0/161).** Useful as a ceiling-style canary only. |
| **FVAPPS** | [arXiv 2502.05714](https://arxiv.org/abs/2502.05714), [HF](https://huggingface.co/datasets/quinn-dougherty/fvapps) | 4,715 Lean files (4,712 in the ICSE listing) | Lean 4. Theorem statements ship with `sorry`, so the file compiles before any proof exists. Pin not found. | Fraction of theorems proved. Baseline on a 100-sample, 406-theorem subset: Sonnet 30%, Gemini about 18%. | Not found | Large, so graded. The easy tier may give a non-floor signal at 1.5B. Quality-assured samples are a tagged subset. |
| **miniCodeProps** | [arXiv 2406.11915](https://arxiv.org/abs/2406.11915), [GitHub](https://github.com/cmu-l3/minicodeprops-eval) | **201 in v2** (177 in v1) | Lean 4, an early-2024 vintage. **High migration risk** (Mathlib and core drift). Pin not found. | Pass@k. Best LLM prover reaches about 25%. | Not found | Easy tier is learnable. Medium and hard are near floor. |
| **VeriBench** | [ICML 2025](https://icml.cc/virtual/2025/52376), [NeurIPS 2026 preprint](https://cs.stanford.edu/people/brando9/professional_documents/papers/NeurIPS_2026_VeriBench.pdf) | **Unsettled.** 113 (2025), 452/602/884/896 (2026 listings) | End-to-end Python→Lean 4. Version drift is likely. | SCSC, a geometric mean over compile, proof closure and theorem equivalence. Claude 3.7 Sonnet compiled only 12.5% in 2025. | Not found | The geometric mean means one zero stage gives a zero score, so **1.5B is likely at floor**. |
| **VeriBench-FTP** | [NeurIPS 2025](https://neurips.cc/virtual/2025/131044) | 857 theorems from 140 problems | Lean 4 theorem proving for code verification | Proof success | Not found | Possibly graded. Not separately verified. |
| **VeriSoftBench** | [arXiv 2602.18307](https://arxiv.org/abs/2602.18307) | 500 proof obligations, 23 Lean repos (a 100-task Aristotle subset) | Repo-scale Lean. **Needs per-project toolchains. High migration cost.** | Pass@8, with curated or full-repo context | Not found | Needs long context. Likely floor at 1.5B. |
| **Vericoding benchmark** | [arXiv 2509.22908](https://arxiv.org/abs/2509.22908), [Reservoir](https://reservoir.lean-lang.org/@Beneficial-AI-Foundation/Vericoding) | 12,504 specs: Dafny 3,029, Verus 2,334, **Lean 7,141** | Three verifiers. Lean toolchain not confirmed. | Success rate. Off-the-shelf LLMs: Lean 27%, Verus 44%, Dafny 82%. | **Not confirmed** | Large Lean slice, with 27% at the frontier. **Best candidate for a graded 1.5B curve**, with a Dafny slice as a higher-rate proxy. |
| **AlgoVeri** | [arXiv 2602.09464](https://arxiv.org/abs/2602.09464), [GitHub](https://github.com/haoyuzhao123/algoveri) | 77 algorithms in Dafny, Verus and Lean with identical contracts | Three verifiers. Lean slice at 7.8% for Gemini-3 Flash. | Pass rate per language | Not found | Too small and hard for 1.5B. Cross-language comparison is its main value. |
| **DafnyBench** | [arXiv 2406.08467](https://arxiv.org/abs/2406.08467), [GitHub](https://github.com/sun-wendy/DafnyBench), [HF](https://huggingface.co/datasets/wendy-sun/DafnyBench) | 782 programs | Dafny, **not Lean**. Dafny version not found. | Solved if it passes the verifier **without editing requires/ensures** and without `assume false`. | HF card says apache-2.0. GitHub not confirmed. | Frontier is about 96% per the vericoding paper, so **ceiling risk for strong models**. Reasonable for a small-model slope. |
| **Clover / CloverBench** | [arXiv 2310.17807](https://arxiv.org/abs/2310.17807) | 60–66 Dafny programs | Dafny | Closed-loop consistency | Not found | Too small. |
| **VerusBench / AutoVerus** | [arXiv 2409.13082](https://arxiv.org/abs/2409.13082), [leaderboard](https://microsoft.github.io/verus-proof-synthesis/about.html) | 150 Verus proof tasks | Verus (Rust). Has its own toolchain pin. | Proof completion | Not found | AutoVerus reports over 90% with GPT-4o plus agents. It has a higher base rate than the Lean suites. |
| **VeruSAGE-Bench / RVBench** | [VeruSAGE](https://www.microsoft.com/en-us/research/publication/verusage-a-study-of-agent-based-verification-for-rust-systems/), [RVBench](https://arxiv.org/html/2509.25197v1) | 849 tasks / 755 tasks | Verus | Proof completion | Not found | Harder and repo-level. Likely floor. |
| **VeriContest** | [arXiv 2605.08553](https://arxiv.org/abs/2605.08553) | 946 or 1,006 problems. The count differs by commit. | Rust/Verus. A Lean-backed verifier follow-up exists. | Best of 10 models: 92.18% NL→code, 48.31% spec, 13.95% proof, **5.29% end-to-end** | Not found | Spec-generation slice might be non-floor. Proof is at floor. |
| **VerifyThisBench** | [arXiv 2505.19271](https://arxiv.org/abs/2505.19271) | Not found | Mixed-language | Not found | Not found | Not assessed. |
| **Coq/Rocq (CoqGym), Isabelle (PISA)** | [CoqGym via a 2409.14274 summary](https://arxiv.org/pdf/2409.14274) | CoqGym: about 71K proofs, 123 projects, 13,137 test theorems | **Targets old Coq versions.** Later work keeps only the 10,842 theorems compatible across versions. | Fraction proved | Not found | Off-target for a Lean lab. Use only as a cross-prover sanity check. |

**Not found:** I found nothing on F*, FVEL or SV-COMP benchmarks.

## 2. Graduated Lean 4 formal math benchmarks

| Benchmark | Source | Scale | Compat and soundness notes | Metric and 1.5B signal |
|---|---|---|---|---|
| **miniF2F-v2 (v2s/v2c)** | [arXiv 2511.03108](https://arxiv.org/abs/2511.03108), [GitHub roozbeh-yz/miniF2F_v2](https://github.com/roozbeh-yz/miniF2F_v2) | Over 300 Lean 4 statements corrected | v2s simplifies informal statements. v2c keeps the harder, corrected problems. Prover accuracy generally falls on v2. | **Best default for a graded signal at small scale.** Best autoformalization-plus-proving pipeline: about 69.7% on v2s vs 34.8% on v1. This is a full-pipeline number, not prover-only. The abstract says 70% vs 40%, so the sources differ. |
| **miniF2F (v1, Lean 4 port)** | (see Zulip threads) | 488 problems (standard split, not re-verified) | Known statement errors, partly inherited from Lean 3 and partly from the port. One study claims about 40% of formal statements contain an error (unverified). | Contamination and saturation risk. Goedel-V2-8B gets 84.6% pass@32. [Goedel-Prover-V2](https://arxiv.org/abs/2508.03613) |
| **ProverBench** | [DeepSeek-Prover-V2 paper 2504.21801](https://arxiv.org/abs/2504.21801), [GitHub](https://github.com/deepseek-ai/DeepSeek-Prover-V2) | 325 problems, including 15 AIME 24-25 | A Zulip thread exists on its issues. The category table in the snippet didn't sum to 325. | Mixed difficulty. The 671B model solves 6 of the 15 AIME problems. |
| **ProofNet#** | [arXiv 2406.07222](https://arxiv.org/abs/2406.07222) | Corrected ProofNet in Lean 4. The original Lean 4 ports had 118 mistakes (about 31.8%). | **Claims compatibility with Lean v4.7.0 through v4.16.0-rc2.** This **pre-dates 4.34.1 by a wide margin.** | Undergraduate level. DeepSeek-Prover-V2 reports 37.1% on ProofNet-test at pass@1024. Likely floor at 1.5B. |
| **FormalMATH** | [arXiv 2505.02735](https://arxiv.org/abs/2505.02735) | 5,560 problems. FormalMATH-Lite has **425 problems per alphaxiv only** (unverified). | Built with an LLM autoformalization pipeline plus filtering. A Zulip participant (Jason Rute) reported errors, including a statement false at x = 2. | Kimina-Prover single-pass: 16.46%. STP on Lite: 53.17%. **Large, so it has a noisy but graded floor.** |
| **CombiBench** | [arXiv 2505.03171](https://arxiv.org/abs/2505.03171), [MoonshotAI/CombiBench](https://github.com/MoonshotAI/CombiBench), [HF AI-MO/CombiBench](https://huggingface.co/datasets/AI-MO/CombiBench) | 100 problems, 45% fill-in-the-blank scored with Fine-Eval | **License conflict:** README says Apache 2.0 and LICENSE says MIT. | v1: Kimina-Prover 7/100. An ICML listing says 48%. **Treat the version as unresolved.** Floor at 1.5B. |
| **PutnamBench** | [GitHub trishullab](https://trishullab.github.io/PutnamBench), [arXiv 2407.11214](https://arxiv.org/abs/2407.11214) | **672 Lean 4 problems** per the official page (a 657 snapshot also exists) | Apache 2.0 for Lean/Isabelle, MIT for Coq. Repo toolchain pin not found. | The Lean leaderboard is saturated by vendor claims (Aleph reports 672/672). **Floor at 1.5B.** |
| **Lean Workbook** | Not directly verified | Large set from an autoformalization pipeline | No license found. | Low-level problems. Possibly the best fit for small-model training and eval, but I did not verify this. |
| **FIMO** | arXiv 2309.04295 | Not found | One source claims about 20 misalignments (unverified). | Not assessed. |
| **LeanCat, FATE** | [LeanCat](https://arxiv.org/abs/2512.24796), [FATE](https://arxiv.org/abs/2511.02872) | Not read | Not assessed | Appear in search results. Untouched. |

## 3. Anti-cheating soundness checks

- **Trust gap:** The kernel confirms that a proof matches a statement. It does not confirm the statement is faithful, and it does not confirm the harness is robust. [Faults in Our Formal Benchmarking](https://arxiv.org/pdf/2606.29493) (ICML 2026) audited 5 benchmarks and reported 4,833 static findings, of which 398 were mechanically certified (counterexamples, vacuous theorems, unsound axioms). Checkers are at [Shashi456/atp-checkers](https://github.com/Shashi456/atp-checkers).
- **Standard axiom whitelist:** The usual set is `propext`, `Classical.choice` and `Quot.sound`. [SafeVerify](https://reservoir.lean-lang.org/@GasStationManager/SafeVerify) checks that submitted theorems use only those three. It compares the submission against a reference and rejects `sorry` and extra axioms. It is adapted from lean4checker.
- **Replay checks:** [lean4checker](https://lean-lang.org/doc/reference/4.29.0/ValidatingProofs/) replays `.olean` declarations through the kernel. It does not validate the `.olean` format itself. [LeanParanoia](https://reservoir.lean-lang.org/@oOo0oOo/paranoia) does dependency analysis plus replay.
- **Known bypass (high priority for the auditors):** A January 2026 Zulip thread reported a malformed declaration sent to the kernel that passed lean4checker and SafeVerify. A maintainer said it appears to pass SafeVerify. [Zulip thread](https://leanprover-community.github.io/archive/stream/270676-lean4/topic/SafeVerify-passing.20kernel.20soundness.20exploit.html). I did not confirm whether 4.34.x fixes it. The 4.34.0 notes mention soundness fixes but don't say these are the same issue.
- **Recommended hardening:**
  - Ban `implemented_by` and `extern`.
  - Ban `unsafe` and `native_decide`.
  - Ban `sorry` and `axiom`.
  - Use a fresh replay.
  - Print axioms for every theorem.
  - Compare the theorem statement to the reference by syntactic hash.
- **Spec-equivalence scoring is itself contested:** The paper ([Agentic Proving for Program Verification, arXiv 2605.23772](https://arxiv.org/abs/2605.23772)) finds that CLEVER's isomorphism scoring is structurally weak. Claude Code produced arguably valid specs for 98.8% of problems, but only 81.3% were accepted by isomorphism scoring on the portion with correct ground truth. It also reports near-saturation of agentic systems on the verified-correct portions of CLEVER and Verina. I could not find the exact title "Isomorphism Is Not Enough".
- **Dafny/Verus:** DafnyBench rules out editing requires/ensures and `assume false`. For Verus, check each repo for `assume`, `admit` and `external_body` rules. I did not verify these.

## 4. Recommendations for a 1.5B model

1. **Primary graded math probes:** miniF2F-v2s and v2c, plus FormalMATH-Lite if the 425 count holds. Run these on a pinned Lean and Mathlib pair.
2. **Primary graded code-verification probes:** the Lean slice of the vericoding benchmark (7,141 specs). Also use FVAPPS's easy tier and the miniCodeProps easy tier.
3. **Verina sub-tasks:** use code-generation and spec-generation only. Skip the proof task.
4. **Floor canaries (expect about 0):** CLEVER, PutnamBench, CombiBench, VeriSoftBench, VeriBench and AlgoVeri. They tell you little until the model is much stronger.
5. **Migration risk ranking (highest first):** miniCodeProps, ProofNet#, VERINA, CLEVER, then the Verus and Dafny suites (a different toolchain, no Lean migration).
6. **Run hygiene:** record the Lean toolchain, Mathlib commit, benchmark variant and verifier version for every run.

## 5. Flags for Neon and Astra

1. **VeriBench size:** 113, 452, 602, 884 and 896 all appear. Fix a version first.
2. **FormalMATH-Lite size:** 425 is from alphaxiv only.
3. **miniF2F-v2 headline numbers:** 69.7% / 34.8% vs 70% / 40%. Read the tables.
4. **CombiBench results:** 7/100 vs 48%. Read the version history.
5. **VERINA headline results:** o4-mini vs o3 numbers differ between the arXiv v2 abstract and the ICLR page.
6. **Licenses not found:** VERINA, CLEVER, FVAPPS, miniCodeProps, VeriBench, VeriSoftBench, AlgoVeri, Clover, VeruSAGE, VeriContest, ProverBench, Lean Workbook, FIMO, vericoding. Check each repo.
7. **Lean toolchain pins not found:** miniCodeProps, CLEVER, FVAPPS, PutnamBench (official), FormalMATH, CombiBench, ProverBench, vericoding Lean slice. Read each `lean-toolchain`.
8. **Dafny version for DafnyBench:** not found.
9. **Reward-Oracle MCTS "Mathlib 4.9 vs 4.19" claim:** ambiguous in the snippet. Read the paper.
10. **Zulip SafeVerify bypass:** does 4.34.1 close it? Test with the thread's exploit under 4.34.1.
11. **arXiv IDs and dates:** several IDs found (2606.x, 2608.x, 2610.x) and the Aleph 672/672 claim post-date my knowledge and are vendor-reported. I took them from search results and have not verified them.

**Sources:**
- [VERINA arXiv](https://arxiv.org/abs/2505.23135)
- [VERINA Reservoir](https://reservoir.lean-lang.org/@sunblaze-ucb/verina)
- [miniCodeProps](https://arxiv.org/abs/2406.11915)
- [FVAPPS](https://arxiv.org/abs/2502.05714)
- [VeriBench NeurIPS 2026 preprint](https://cs.stanford.edu/people/brando9/professional_documents/papers/NeurIPS_2026_VeriBench.pdf)
- [VeriBench-FTP](https://neurips.cc/virtual/2025/131044)
- [DafnyBench](https://arxiv.org/abs/2406.08467)
- [Clover](https://arxiv.org/abs/2310.17807)
- [AutoVerus/VerusBench](https://arxiv.org/abs/2409.13082)
- [Verus leaderboard](https://microsoft.github.io/verus-proof-synthesis/about.html)
- [RVBench](https://arxiv.org/html/2509.25197v1)
- [VeruSAGE](https://www.microsoft.com/en-us/research/publication/verusage-a-study-of-agent-based-verification-for-rust-systems/)
- [VeriContest](https://arxiv.org/abs/2605.08553)
- [CLEVER](https://arxiv.org/abs/2505.13938)
- [Agentic Proving for Program Verification](https://arxiv.org/abs/2605.23772)
- [VeriSoftBench](https://arxiv.org/abs/2602.18307)
- [Vericoding benchmark](https://arxiv.org/abs/2509.22908)
- [Vericoding Reservoir](https://reservoir.lean-lang.org/@Beneficial-AI-Foundation/Vericoding)
- [AlgoVeri](https://arxiv.org/abs/2602.09464)
- [miniF2F-Lean Revisited](https://arxiv.org/abs/2511.03108)
- [FormalMATH](https://arxiv.org/abs/2505.02735)
- [CombiBench](https://arxiv.org/abs/2505.03171)
- [DeepSeek-Prover-V2](https://arxiv.org/abs/2504.21801)
- [ProofNet#](https://arxiv.org/abs/2406.07222)
- [PutnamBench](https://trishullab.github.io/PutnamBench)
- [Aleph Prover](https://logicalintelligence.com/aleph-prover-final.html)
- [Goedel-Prover-V2](https://arxiv.org/abs/2508.03613)
- [Faults in Our Formal Benchmarking](https://arxiv.org/pdf/2606.29493)
- [Reward-Oracle MCTS](https://arxiv.org/pdf/2608.28639)
- [SafeVerify](https://reservoir.lean-lang.org/@GasStationManager/SafeVerify)
- [LeanParanoia](https://reservoir.lean-lang.org/@oOo0oOo/paranoia)
- [lean4checker docs](https://lean-lang.org/doc/reference/4.29.0/ValidatingProofs/)
- [Zulip SafeVerify exploit thread](https://leanprover-community.github.io/archive/stream/270676-lean4/topic/SafeVerify-passing.20kernel.20soundness.20exploit.html)
- [Lean 4.34.0 release notes](https://lean-lang.org/doc/reference/4.34.0/releases/v4.34.0/)
- [Lean 4.34.1 release notes](https://lean-lang.org/doc/reference/4.36.0/releases/v4.34.1/)