Still read-only: I ran about 20 web searches and I'm now writing up the report. I made no file edits or GPU runs, and I didn't touch any worktree or checkpoint.

# Subagent #14 report: statistical power, cluster inference, adaptive subsetting, contamination forensics

**How to read this.** I tagged each claim by where it comes from:
- **[S]** appeared in a search result or abstract. I didn't open full PDFs, so these are abstract-level.
- **[K]** is standard statistics from my own knowledge, not confirmed by search.
- **[D]** is my own derivation or recommendation.

Section 4 lists everything the auditors should check first.

## 0. Premise corrections
- **CDD** is "Contamination Detection via output Distribution" (Dong et al. 2024). It is not "Context-Dependent Decoding." **TED** is "Trustworthy Evaluation via output Distribution," a mitigation method, not a detector [S].
- **BenchBench** is a benchmark-agreement-testing toolkit (Perlitz et al.), not a subsetting method [S]. Use it to validate a portfolio, not to shrink one.
- The partial-prompt completion probe is **"Time Travel in LLMs"** (Golchin & Surdeanu) [S].
- Many of the 2026 arXiv papers below came back as snippets only, so treat their numbers as provisional.

## 1. Rigorous inference for compact-model comparisons

### 1.1 Single-model intervals
- **Don't use CLT/Wald intervals below a few hundred items.** Bowyer et al. (ICML 2025 spotlight) report that CLT intervals "dramatically underestimate uncertainty" and that bootstrap intervals also perform poorly at small n. They recommend better frequentist methods or Bayesian credible intervals and ship `bayes_evals` [S]. I could not confirm which specific frequentist method they name [unverified].
- **Wilson interval** [K]: center = (p̂ + z²/2n)/(1 + z²/n); half-width = z/(1 + z²/n) · √(p̂(1−p̂)/n + z²/4n²).
- **Clopper-Pearson** is the conservative exact option. Both are valid only for i.i.d. items, so see 1.3.

### 1.2 Paired comparison, same items, two checkpoints
- Let b = items only A solves and c = items only B solves. Under H0, b ~ Bin(b+c, ½) given b+c. The **exact McNemar** p-value is the two-sided binomial tail [K, S]. Applied papers use the exact version below about 25 discordant pairs and the continuity-corrected χ² at or above that [S, weak source].
- Concordant items carry no information. Power is governed by the number of discordant pairs, not N.
- **Report an effect size, not just p:** δ = (b−c)/N, plus a CI. Newcombe's hybrid-Wilson paired-difference interval is the usual choice [K, unverified here]. The exact Clopper-Pearson interval on b/(b+c) gives a CI on the discordant odds ratio [K].
- Miller (arXiv 2411.00640; Anthropic write-up) says to analyze question-level paired differences and calls pairing a "free" variance reduction. He also recommends reporting the correlation between models' scores [S].
- **Power formula** for paired binary data, from Connor 1987 [K, unverified by search]:
  N ≈ (z₁₋α/₂·√π_d + z₁₋β·√(π_d − δ²))² / δ², where π_d is the discordant fraction.
  - **Worked example [D]:** π_d = 0.15, δ = +3 points, α = .05, power .80 gives N ≈ 1,306 i.i.d. items.
  - With a design effect of about 3 from clustering, that is about 3,900 items. Most single benchmarks cannot resolve a 3-point gain.
  - Miller's power-analysis section links n, effect size and power [S].

### 1.3 Clustering: Mathlib files, CVEs per repo
- **Cluster on the unit of dependence** [S]. Miller reports that on popular evals the clustered SEs were more than 3× the naive SEs.
- **Design effect** [K]: DEFF ≈ 1 + (m̄−1)ρ, where m̄ is mean cluster size and ρ the intra-cluster correlation.
- **Cluster-robust SE of a mean** [K]: SE = √(Σ_g (Σ_{i∈g}(s_i − s̄))²) / N. For paired differences, use d_i = s_i^A − s_i^B in the same formula.
- **Cluster definitions to pre-register [D]:**
  - Lean: the Mathlib/OAI file or module, or a coarser namespace if proofs reuse lemmas heavily.
  - CVE: the repo, or a vulnerability family if repos share code.
  - Document the clustering unit before seeing results.
- **Paired cluster bootstrap [D]:** resample whole clusters with replacement and keep both models' outcomes for every item in the cluster. Never resample items independently.
- **Hierarchical (cluster + run) bootstrap.** An Indeed engineering post found the plain cluster bootstrap had roughly nominal coverage, while the two-stage cluster-then-run version over-covered [S, blog simulation]. An ICML 2026 paper on agentic evaluation says non-hierarchical methods give biased inference, but also that cluster-bootstrap point estimates shift across data regimes [S].
- **Few clusters** (roughly under 30–50 repos or files) [K, unverified]: the cluster bootstrap undercovers. Use a wild-cluster bootstrap-t, or CR2 with Bell-McCaffrey degrees of freedom, per the econometrics literature (Cameron-Gelbach-Miller). The search did not confirm this, so the auditors should check it.
- **Where the sampling noise sits:** cluster, then item, then sample (the k generations). For a fixed benchmark, extra samples only shrink the within-item term (see 1.5).

### 1.4 Multiple testing across a 20+ benchmark portfolio
- **Holm-Bonferroni** controls FWER with no independence assumption [K]. **BH** controls FDR under independence or PRDS [K]. **BY** is valid under arbitrary dependence [K]. Applied LLM papers use Holm and BH in practice [S, weak sources].
- **Gate-structure insight [D]:**
  - "No regression on any of m benchmarks" is an intersection-union test. Each benchmark is tested at level α against a non-inferiority margin, and no multiplicity correction is needed for the conjunction.
  - "Improves on at least one" or "improves on average" is a union claim and needs Holm.
  - Pre-register which claim the gate makes.
- **Selection effects are the dominant risk** [S]:
  - A Sept 2026 paper audited the Open LLM Leaderboard and found 391 of 394 adjacent-rank claims lack statistical support even before selection.
  - "Leaderboard Lottery" (ICML 2026) found the reported winner is the true best only 0–58% of the time under prompt resampling.
  - "SOTA or Luck? Winner's Curse" (arXiv 2611.22227) exists. I only saw its title.
  - The same logic applies to picking the best of N checkpoints on a dev set.

### 1.5 pass@k vs hit@1 vs avg@k
- **Chen et al. unbiased pass@k** [S]: pass@k = E_problems[1 − C(n−c, k)/C(n, k)], which requires n ≥ k.
- **The plug-in estimator 1−(1−p̂)^k is biased** (underestimates) [S, from the Codex paper].
- **Numerically stable form** [K, not confirmed by search]: 1 − ∏_{i=n−c+1}^{n}(1 − k/i), with an early return of 1.0 when n − c < k.
- **Variance decomposition** [K/D]:
  - Var(pass-rate mean) ≈ Var_between-problems/N + E[Var_within]/(N·n).
  - Raising n shrinks only the second term. The between-problem term remains and is what paired/cluster analysis handles.
- **avg@k** is an unbiased estimate of expected sampled pass@1. It is lower variance than a single sample and reduces to the between-item floor as n grows [D].
- **Greedy hit@1** is deterministic. It is not an unbiased estimate of the sampled-policy pass@1, but it removes sampling noise.
  - Fine for paired A/B at a fixed decoding config.
  - Don't mix it with pass@k in one claim.
- **Pass@k has no closed-form variance**, so use the cluster bootstrap over problems [S via the Bayesian pass@k paper].
- **Bayesian alternative:** "Don't Pass@k" (ICLR 2026) gives a Bayesian treatment with credible intervals [S]. I didn't verify its modeling details.
- Miller also suggests variance reduction by resampling and by using next-token probabilities [S].

## 2. Adaptive and IRT subsetting

| Method | What it is | Reported result [S] |
|---|---|---|
| [Anchor Points](https://arxiv.org/abs/2309.08638) (Vivek, Ethayarajh, Yang, Kiela; EACL 2024) | Weighted cluster representatives, classification only | 1–30 anchors beat uniform sampling at ranking across 87 model-prompt pairs |
| [tinyBenchmarks](https://arxiv.org/abs/2402.14992) (Polo et al.) | Anchor clustering plus IRT++ | 100 items per scenario gives about 2% error (IRT++ about 1.9% on MMLU). Authors flag distribution shift as the main limitation, e.g. models that fail easy items but pass hard ones |
| [metabench](https://arxiv.org/abs/2407.12844) (ICLR 2025) | IRT item selection on 6 Open LLM Leaderboard benchmarks | 858 items, under 3% of the original; about 1.24% RMSE; one factor with r ≈ 0.93–0.94 |
| [Fluid Benchmarking](https://arxiv.org/abs/2509.11106) (Ai2, COLM 2025) | IRT latent ability plus adaptive item selection, aimed at pretraining checkpoints | Higher validity and lower step-to-step variance on MMLU with 50× fewer items; IRT calibrated on 102 LMs |
| [ATLAS](https://arxiv.org/abs/2511.04689) (ICML 2026) | 3PL IRT, Fisher-information selection, precision-based stopping, for post-training | 41 items match the full HellaSwag bank (MAE 0.157); 30–78 items across five benchmarks |
| [EssenceBench](https://arxiv.org/abs/2510.10457) (ICLR 2026) | Redundancy filter, genetic subset search, attribution-guided selection | 200× fewer samples on HellaSwag at about 95% ranking preservation within 5% |
| [Safety IRT](https://arxiv.org/abs/2606.20626) | Fluid extended to safety benchmarks | 80% or more cost cut; up to 99.7% on AIR-Bench 2024 |
| [Survey 2610.18248](https://arxiv.org/pdf/2610.18248) | Taxonomy of benchmark compression | Says reliability needs coverage, accurate recovery of omitted results, and valid adaptive decisions. A third-party summary says 119 studies [unverified] |

### Recommended protocol for a 20+ benchmark portfolio at 5–10× lower cost [D]
1. **Two tiers.**
   - Every checkpoint gets a cheap tier-1 subset, adaptively selected or anchor-weighted.
   - Tier-2 is the full or locked suite, run only at promotion candidates or when the tier-1 uncertainty band straddles a decision threshold.
2. **Calibrate on your own history.**
   - Public IRT banks come from large general LLMs. Lean/Mathlib and CVE tasks have no public response matrices.
   - With few of your own checkpoints (well under about 100), full IRT is unstable.
   - Prefer weighted anchor or stratified subsets with a measured subset-to-full residual.
3. **Bound the error empirically.**
   - Use leave-one-checkpoint-out prediction of the full-suite score from the subset.
   - Put a conformal-style interval on the residual.
   - Route to tier-2 whenever the interval overlaps the gate margin.
   - IRT SEs are model-based and assume correct specification and local independence. Clustered items (shared Mathlib files) violate that, so the SEs come out too small.
4. **Use control variates [K, unverified].**
   - Prediction-powered or control-variate estimators combine a cheap subset with a small full-run sample.
   - They give valid CIs without leaning on IRT correctness.
5. **Subsets screen, they don't certify.** A paired McNemar or cluster-bootstrap promotion claim needs real item-level outcomes on the locked set. A latent-ability estimate cannot substitute for it.
6. **Validate the portfolio with BenchBench-style agreement testing.** The BenchBench paper finds that the choice of model subset materially changes agreement scores [S]. Use a fixed, pre-registered reference model set.
7. **Refresh item banks periodically.** The tinyBenchmarks authors say to do this for distribution shift [S]. Compact models improving fast will shift your calibration.

## 3. Contamination forensics and integrity gates

### 3.1 Detectors
- **CDD/TED** (Dong et al., arXiv 2402.15938) detects contamination from the peakedness of the sampled output distribution [S].
- **Important caveat for compact models.** Sela (arXiv 2603.03203) tested CDD on 70M–410M models under LoRA fine-tuning. CDD performed at chance when fine-tuning didn't induce memorization. Perplexity and Min-K% beat it in every condition where any method beat chance [S, abstract level].
  - Treat CDD as an unreliable null for compact models.
  - A negative CDD result is not evidence of cleanliness.
- **Min-K%++** (ICLR 2025 spotlight) normalizes token log-prob against the vocabulary distribution. It gains 6.2–10.5 AUROC points over Min-K% on WikiMIA and matches reference-based methods on MIMIR [S].
  - Membership-inference methods are known to be weak on MIMIR-style settings [K, unverified]. Use them as indicators, not proof.
- **Partial-prompt completion** (Time Travel in LLMs):
  - It gives the model the dataset name, split and a partial instance, then compares the completion with the reference by ROUGE-L or BLEURT.
  - It compares against a general instruction without dataset or split.
  - It reports 92–100% agreement with human judgment [S].
  - Instruction-following compact base models may need a plain-prefix variant [D].
- **Recommended design [D]:**
  - Run completion probes on benchmark items versus matched fresh controls (paraphrased or post-cutoff items).
  - Test the difference with cluster-aware inference.
  - Treat Min-K%++ and perplexity ratio as secondary signals.

### 3.2 Perturbation and functional tests
- **MATH-Perturb** (ICML 2025): 279 simple and 279 hard variants of MATH level-5 problems. Eighteen LLMs dropped about 10–25% on the hard split. Giving the original problem and solution in context can backfire [S].
- **Putnam-AXIOM:** 522 problems plus 100 functional variants, with a 20–30% relative drop on the variants [S].
- **VarBench and VAR-MATH:**
  - VarBench re-instantiates templated variables.
  - VAR-MATH counts a problem as solved only if all sampled instantiations are correct [S].
- **GSM-Symbolic** (Apple): symbolic templates over GSM8K, where changing numbers or adding irrelevant clauses degrades performance. I cite this from a snippet in a different paper's summary, so verify the original [unverified].
- **Interpretation [D].** A drop on perturbed items conflates contamination with robustness and difficulty shift.
  - Use a clean-control model with a training cutoff before the benchmark.
  - Test the difference-in-differences between the original-to-perturbed drops of the test model and the control.
  - Prefer variants validated for equal difficulty.
- **Lean/Mathlib specifics [S]:**
  - miniCTX reports the original miniF2F repo contains full solutions for 72 of 244 test problems. It also says 12 IMO problems have full solutions in Mathlib and Compfiles.
  - Mathlib has existed since 2017 and is itself a contamination source.
  - A 2026 audit (arXiv 2606.29493) lists dataset defects: Nat subtraction truncation, division by zero, coercion and `native_decide` shortcuts, and Lean 3 to Lean 4 version drift.
  - Live Lean Triathlon (resilient to leakage) and private benchmarks (FormalProofBench) exist.
  - PutnamBench asks users not to publish generated proofs.
- **For CVEs [D]:** split by disclosure date relative to the model's training cutoff. Public patches are in repos and advisories.

### 3.3 Canary strings
- BIG-bench's GUID is meant to let trainers filter benchmark files. It also has a post-hoc diagnostic task [S].
- Limitations [S]:
  - It depends on trainers honoring it.
  - Pages that discuss the benchmark without the string escape filtering.
  - Community reports say GPT-4-base reproduces the canary and has memorized tasks (LessWrong/AF analysis). The same reports say Gemini 3 Pro and Claude Opus 4.5 reproduce it. These are secondary community claims.
- **For your locked set [D]:**
  - Embed a unique GUID.
  - Never publish the items.
  - Periodically probe your own checkpoints for GUID completion.
  - Add honeypot items whose answers are unique, so any memorization is detectable.

### 3.4 Pre-registered promotion gates
**Why a locked set is needed.**
- Ladder (Blum & Hardt, ICML 2015) limits holdout reuse drift in leaderboards, with leaderboard error around O(n^-1/3) up to O(n^-0.4) [S].
- Reusable holdout (Dwork et al.) addresses the same adaptivity [S, via the Google blog].
- Neither result is about pre-registration itself. The pre-registration protocol below is mine [D].

**Protocol to freeze before running [D]:**
1. **Split.** A dev-selection set and a locked confirmatory set, disjoint at the cluster level and disjoint in time or provenance. Lock the confirmatory set to a one-shot or budgeted-look policy, logging every evaluation.
2. **Pre-register:**
   - metrics and decoding configuration;
   - number of samples k and seed set;
   - clustering unit;
   - α, power and non-inferiority margins;
   - the multiplicity family and correction (see 1.4);
   - the exact decision rule.
3. **Gate logic.** Non-inferiority on every benchmark at a pre-set margin, using intersection-union with no α splitting, plus a Holm-corrected superiority claim if one is made.
4. **Contamination audit.** Pass the 3.1 and 3.2 checks before locked-set results count. Record the control model used.
5. **Selection accounting.** Report the number of candidates and checkpoints tried. Apply a selection-aware adjustment or re-test the winner on fresh locked data, because the winner's curse inflates the selected model's score.

## 4. Flags for the Gemini 4 Neon and GPT-6.2 Astra (xhigh) auditors

**Please verify first:**
1. **Connor 1987 power formula and my worked N ≈ 1,306** (1.2). Recompute independently.
2. **Few-cluster correction** (wild cluster bootstrap-t or CR2 with Bell-McCaffrey degrees of freedom, thresholds of about 30–50 clusters) (1.3). From econometrics, not confirmed by search.
3. **Numerically stable pass@k product form** (1.5). Cross-check against the HumanEval reference code.
4. **Which exact method Bowyer et al. recommend** (1.1). I could not extract it.
5. **Newcombe hybrid-Wilson paired CI, prediction-powered inference, and conformal error bounds** (1.2, 2). All from memory.
6. **The original GSM-Symbolic paper** (3.2). I never saw its primary source.
7. **MIA weakness on MIMIR and membership-inference limitations** (3.1). Recalled, not confirmed.
8. **Single-source or snippet-only 2026 papers**, whose numbers I could not check against full PDFs:
   - Sela, Sept-2026 hidden-model-selection paper, "Leaderboard Lottery" and "Winner's Curse" (2603.03203, 2609.28177, 2611.22227);
   - safety-IRT papers (2606.20626, 2608.05086);
   - the benchmark-compression survey, including the "119 studies" third-party figure (2610.18248);
   - the Lean defects audit (2606.29493);
   - the Indeed blog and the ICML 2026 hierarchical-evaluation paper, whose conclusions rest on simulations.
9. **Fluid's exact item-selection criterion.** I believe it is Fisher-information based, but the snippet only said "dynamic item selection." ATLAS explicitly uses Fisher information.
10. **Weak-source claims about applied McNemar practice**, such as the "25 discordant pairs" threshold. These come from applied papers, not a methods reference.
11. **Community claims about canary reproduction** by named frontier models. They are not peer-reviewed.

## Sources
- [tinyBenchmarks](https://arxiv.org/abs/2402.14992)
- [Anchor Points](https://arxiv.org/abs/2309.08638)
- [Fluid Language Model Benchmarking](https://arxiv.org/abs/2509.11106)
- [Ai2 Fluid blog](https://allenai.org/blog/fluid-benchmarking)
- [ATLAS](https://arxiv.org/abs/2511.04689)
- [metabench](https://arxiv.org/abs/2407.12844)
- [EssenceBench](https://arxiv.org/abs/2510.10457)
- [Efficient Safety Benchmarking via IRT](https://arxiv.org/abs/2606.20626)
- [Benchmark compression survey](https://arxiv.org/pdf/2610.18248)
- [BenchBench / Benchmark Agreement Testing Done Right](https://arxiv.org/abs/2407.13696)
- [Adding Error Bars to Evals](https://arxiv.org/abs/2411.00640)
- [Anthropic: statistical approach to model evals](https://www.anthropic.com/engineering/statistical-approach-to-model-evals)
- [Don't Use the CLT in LLM Evals](https://arxiv.org/abs/2503.01747)
- [Don't Pass@k (Bayesian)](https://arxiv.org/abs/2510.04265)
- [Codex / pass@k](https://arxiv.org/abs/2107.03374)
- [Indeed: bootstrap CIs for LLM evaluation](https://engineering.indeedblog.com/blog/2026/07/bootstrap-confidence-intervals-for-llm-evaluation/)
- [Hierarchical structure in agentic evaluation (ICML 2026)](https://icml.cc/virtual/2026/74534)
- [Hidden model selection](https://arxiv.org/pdf/2609.28177)
- [Leaderboard Lottery](https://icml.cc/virtual/2026/80012)
- [Winner's Curse](https://arxiv.org/pdf/2611.22227)
- [CDD/TED (Dong et al.)](https://arxiv.org/abs/2402.15938)
- [Sela: No Memorization, No Detection](https://arxiv.org/abs/2603.03203)
- [Min-K%++](https://arxiv.org/abs/2404.02936)
- [Time Travel in LLMs](https://arxiv.org/abs/2308.08493)
- [MATH-Perturb](https://arxiv.org/abs/2502.06453)
- [VarBench](https://arxiv.org/abs/2406.17681)
- [Putnam-AXIOM](https://arxiv.org/abs/2508.08833)
- [VAR-MATH](https://arxiv.org/abs/2507.12885)
- [BIG-bench canary in GPT-4 (LessWrong)](https://lesswrong.com/posts/kSmHMoaLKGcGgyWzs/big-bench-canary-contamination-in-gpt-4)
- [The Ladder](https://arxiv.org/abs/1502.04585)
- [Climbing a Shaky Ladder](https://arxiv.org/abs/1706.02733)
- [Reusable holdout (Google Research)](https://research.google/blog/the-reusable-holdout-preserving-validity-in-adaptive-data-analysis/)
- [miniCTX](https://arxiv.org/abs/2408.03350)
- [Faults in Our Formal Benchmarking](https://arxiv.org/pdf/2606.29493)