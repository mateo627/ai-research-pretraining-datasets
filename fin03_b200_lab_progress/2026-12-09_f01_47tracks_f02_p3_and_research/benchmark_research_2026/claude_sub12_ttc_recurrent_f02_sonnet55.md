# Research report: test-time compute, recurrent depth and algorithmic benchmarks for F02-REC (Subagent #12)

I changed no files and ran no GPU jobs. Every finding comes from web-search result summaries. I opened no paper PDFs, and I mark each unverified item below.

I know nothing about F02-REC's internals (which layers recur, whether recurrence is trained or only applied at inference, any adaptive halting). The protocol advice in §3 is my own design reasoning and is not drawn from the cited papers.

---

## 1. Benchmarks that separate recurrent/latent depth from flat depth

### Scorecard

| Evidence tier | Meaning |
|---|---|
| **A** | Trained-from-scratch comparison at matched FLOPs or iso-depth, from a primary paper (directionally verified from abstract or summary). |
| **B** | Looped model beats a parameter-matched baseline only, so the extra FLOPs are confounded. |
| **C** | The benchmark is relevant, but I found no looped-vs-flat comparison on it. |

| Benchmark / task family | Looped result | Tier | Source |
|---|---|---|---|
| p-hop induction, n-ary addition (synthetic) | A k-layer model looped L times nearly matches a kL-layer non-looped model, and clearly beats a k-layer model. | **A** (synthetic) | [Saunshi et al., ICLR'25](https://arxiv.org/abs/2502.17416) |
| 1B LM on 250B Pile tokens, 19 downstream tasks | Perplexity is worse than the iso-FLOP baseline. Reasoning tasks come out close to the baseline, sometimes better, with L× fewer parameters. Gains are larger on reasoning than on memorization. | **A** | same paper |
| Parity, copy, addition length generalization | Looped models with an adaptive loop count generalize to longer inputs, with end-to-end supervision only. | **A** (small models, synthetic) | [Fan et al., ICLR'25](https://arxiv.org/abs/2409.15647) |
| Knowledge manipulation and multi-hop fact composition | Looping does not raise storage, which stays at about 2 bits per parameter. It does improve fact composition and multi-hop. | **B** | [Ouro, 2510.25741](https://arxiv.org/abs/2510.25741) |
| GSM8K / MATH (retrofitted recurrence) | Converted TinyLlama, OLMo and Llama beat their base models on GSM8K and MATH. The compute-matched comparison is in FLOPs-axis plots, and the MATH one is in appendix Figure 21. | **A/B** | [McLeish et al., 2511.07384](https://arxiv.org/abs/2511.07384) |
| Sudoku-Extreme, Maze-Hard, ARC-AGI-1/2 (tiny recursive models) | TRM (7M): Sudoku-Extreme 87%, Maze-Hard 85%, ARC-1 45%, ARC-2 8%. InfiLoop (7M): Sudoku-Extreme 97.9%, ARC-2 13.6% pass@2. | Not LM-scale | [TRM](https://arxiv.org/abs/2510.04871), [InfiLoop 2610.11570](https://arxiv.org/pdf/2610.11570) |
| Huginn-3.5B on ARC-C, GSM8K-CoT, OpenBookQA | Accuracy rises with recurrence steps. OpenBookQA saturates early and GSM8K keeps using more compute. | A for the scaling curve, but there is no flat baseline at the same pretraining | [Geiping et al.](https://arxiv.org/pdf/2502.05171) |
| ProsQA / ProntoQA (Coconut) | ProsQA (the paper's planning set): about 97% vs about 77.5% for CoT. GSM8K is worse than CoT (about 34% vs 43%). | **B** (latent tokens, not weight-tied depth) | [Coconut](https://arxiv.org/abs/2412.06769) |
| ZebraLogic | No looped-vs-flat result found. It gives complexity axes: search-space size and Z3 conflicts. Accuracy collapses beyond about 10^6 search space, and pass@128 does not fix it. | **C** | [Lin et al.](https://arxiv.org/abs/2502.01100) |
| Knights-and-Knaves | No looped result found. It is a good memorization-vs-reasoning probe, since puzzles are generated dynamically and locally perturbed with a changed solution. | **C** | [Xie et al.](https://arxiv.org/abs/2410.23123) |
| KOR-Bench | No looped result found. It tests newly defined rules (Operation, Logic, Cipher, Puzzle, Counterfactual). | **C** | search summary only |
| Reasoning Gym | No looped result found. It has 100+ procedural generators with tunable difficulty and verifiers, so it is useful as an extrapolation axis. | **C** | [Stojanovski et al.](https://arxiv.org/abs/2505.24760) |
| BBEH | No looped result found. Best general model 23.9%, best reasoning model 54.2% (ACL'25 version). Too hard for a 1.5B model, so expect floor effects. | **C** | [Kazemi et al.](https://arxiv.org/abs/2502.19187) |
| Countdown / Game24 | I found no looped-vs-flat evidence for either. | **C** | n/a |
| Parity, graph reachability, shortest path | The parity evidence is Fan et al. only. I found no graph-reachability or shortest-path looped study in these searches. Note that "k-hop" in my search did not return the k-hop results I expected from Saunshi, only p-hop. | **C** (graph) | n/a |

### Cautions for the auditors

1. **The capacity tax is real.** [Schwethelm et al., 2604.21106](https://arxiv.org/abs/2604.21106) ran 116 pretraining runs at r ∈ {1,2,4,8} and report φ ≈ 0.46. Each recurrence is worth about 0.46 of a unique block's parameters.
   - At r=4, a 410M looped model matches a 580M flat model but costs the training compute of a 1B flat model.
   - So at equal FLOPs the looped model loses on validation loss. Any claimed win must come from reasoning-type tasks, and that is where the Saunshi result fits.
   - Reported from the abstract and project page only.
2. **Many looped-win claims use parameter-matched baselines.** A search summary of SMELT ([2609.01343](https://arxiv.org/pdf/2609.01343)) states this explicitly. Treat Tier B results as upper bounds on the benefit.
3. **Huginn's latent reasoning is contested.** [Lu et al., 2507.02199](https://arxiv.org/abs/2507.02199) find weak evidence of interpretable latent chain-of-thought. More recurrence on GSM8K gives only marginal gains, far below explicit CoT.
4. **More loops can hurt.** InfiLoop's premise is that extra iterations can overwrite correct intermediate state. [Training-Free Looped Transformers](https://arxiv.org/abs/2605.23872) report naive block reapplication usually degrades a frozen model. Report accuracy at every R, not only the best R.
5. **InfiLoop is a 7M model on grid puzzles.** It is not a language model. It does not support claims at 1.5B, and its ARC-2 number is pass@2 against a baseline (URM) that reports pass@1. The "20,000+ steps" claim is author-reported and I found no replication.
6. **"UpLoop" is two different papers.** [2610.25004](https://arxiv.org/pdf/2610.25004) (gated-loop post-training upcycling of Qwen3-4B) and [2610.41720](https://arxiv.org/pdf/2610.41720) (growth-stage pretraining) share the name. Confirm which one your team means.
7. **Recipe sensitivity.** One search summary of a training-recipe study ([2610.00673](https://arxiv.org/pdf/2610.00673)) says its LoopLM trails Ouro-1.4B, trained on 25× more tokens, on every benchmark except GSM8K. Treat Ouro's headline claims ("matches up to 12B") as dependent on 7.7T tokens of pretraining.

### Recommended suite for a 1.5B recurrent model

I rank these by how likely they are to show a real signal and how cleanly they can be controlled:

1. **Synthetic with tunable depth:** p-hop induction, parity, n-ary addition, graph reachability and shortest path (self-generated), and Reasoning Gym tasks with a difficulty knob. Their value is controllable depth and verifiable answers.
2. **Dynamic puzzle sets:** K&K (generator plus perturbed variants), ZebraLogic binned by search-space or Z3-conflict count, KOR-Bench.
3. **GSM8K and MATH.** Report both direct-answer and CoT. Huginn and Ouro evidence suggests recurrence interacts strongly with CoT.
4. **Floor-risk benchmarks (BBEH, ARC-AGI-2).** Likely at floor for a 1.5B model. Use them only as sanity checks and report the zero-shot baseline floor.

---

## 2. Interactive and step-level Lean 4 benchmarks

| Tool / benchmark | What it measures | Notes and flags |
|---|---|---|
| **[LeanDojo](https://arxiv.org/pdf/2306.15626)** | Tactic prediction with premise retrieval. Built from 98,734 theorems/proofs in mathlib. Splits: `random` and `novel_premises`. | ReProver Pass@1 was 51.2% (random) vs 26.3% (novel_premises), taken from a search summary and a secondary benchmark listing. A maintainer caveat: novel_premises still permits a test theorem to use a premise that appears in other test theorems. Use novel_premises, not random. |
| **[LeanDojo-v2](https://arxiv.org/pdf/2611.09048)** | A library supporting both step-by-step tactic generation and whole-proof generation. | Only seen as a search hit. I did not verify its API or metrics. |
| **[miniCTX](https://arxiv.org/abs/2408.03350)** | Lean 4 theorem proving that depends on in-file context (definitions and lemmas) not seen in training. 762 theorems from six projects, including PNT+, PFR and Mathlib. Updated over time to limit contamination. Dataset on HuggingFace (Apache 2.0), evaluation code built on the Lean REPL. | The project page reports a file-tuned model at 35.94% average vs 19.53% for a state-tactic model. I could not map these to pass@1 and the table was garbled in my search results, so check the paper. GPT-4o was evaluated as whole-proof with pass@8, so it is not comparable with pass@1 numbers. |
| **[Pantograph](https://arxiv.org/abs/2410.16429)** (TACAS'25) | Machine-to-machine Lean 4 interface. Supports MCTS-style search, metavariable coupling, `have`/`let`/`conv`/`calc`, and resuming a proof that contains `sorry`. | A tool, not a benchmark. It does expose before/after goal states, so you can compute step-level metrics yourself. Each version is tied to a Lean toolchain version, so pin it. |
| **Lean-Gym** ([Polu et al., 2202.01344](https://arxiv.org/abs/2202.01344)) | Early REPL over stdin/stdout built for many parallel proof-search workers. | Historic reference. Reported 36.6% pass@64 on miniF2F-test. |
| **"ProofSearch step-efficiency metrics"** | I found no benchmark or paper with this name. | **Unverified.** You will probably need to define the metric yourself. |

**On "multi-step depth rather than whole-proof memorization":** I found no direct study that compares tactic-level search with whole-proof generation at matched compute and reports pass@k against LLM or verifier calls. Related hits are [DeepSeek-Prover-V1.5](https://arxiv.org/html/2408.08152v1) (truncate-and-resume tree search on top of whole-proof) and [LeanTree](https://arxiv.org/html/2507.14722v1). LeanTree argues white-box tree search has improved comparatively little. That is a preliminary claim from a search snippet.

**Metrics I would define for recurrence:**
- Pass rate against the number of model calls, or tokens, and against verifier (Lean REPL) calls. Report all three.
- Pass rate by true proof length (human tactic count), which measures planning depth.
- Median tactics-to-success and the fraction of proofs that are shorter or longer than the reference.
- Failure split: tactic error, goal-state timeout, or search budget exhausted.

---

## 3. Evaluation protocol: equal-candidate vs equal-FLOP, R=1/2/4

### Definitions

Let R be the number of recurrence steps, with the recurrent block applied R times per forward pass. Let c be forward-pass cost. A model that spends R times the block FLOPs per token is not on equal footing with R=1 at the same sample count.

- **Equal-candidate:** the same number of sampled outputs (the same k in pass@k) for every R. R=2 and R=4 consume more FLOPs. This shows whether depth helps at all.
- **Equal-FLOP:** total inference FLOPs are fixed. R=1 gets about R× as many candidates or tokens as R=R. This is the operationally relevant comparison, and it is where the iso-depth scaling result (φ≈0.46) says looped models are disadvantaged.

Report both. Never report only the one that favors recurrence.

### Concrete design

1. **FLOP accounting.** Count forward FLOPs per generated token, including prefill, for each R. Use the same analytic formula for every arm.
   - Per-token cost ≈ c_nonloop + R·c_loop.
   - Decide up front whether KV-cache or memory differences count. For weight-tied recurrence, KV cache usually scales with R when each loop iteration has its own cache. Confirm this for F02-REC's architecture.
2. **Candidate budgets.** For each R, run k_R = round(k_ref · C_ref / C_R). Include a "same wall-clock" arm only as a secondary view, since implementation efficiency confounds it.
3. **Trained vs inference-only R.** If F02-REC was trained at one R and evaluated at others, run R=1/2/4 at all of them. Then separate three effects: trained at R and tested at R, trained at R_train and tested at a different R_test, and a flat baseline trained with an equal-FLOP budget. Do not attribute gains to "depth" if the model was trained with R=4 and R=1 is out of distribution.
4. **Flat baselines.** Include (a) a parameter-matched flat model, (b) an iso-FLOP flat model with about R× the layers, and (c) the same model with explicit CoT where the task allows. The Saunshi framing is the cleanest template.
5. **Seeds and statistics.** At least 3 seeds for any trained arms. For benchmark pass rates, report bootstrap confidence intervals, and use paired comparisons on the same item set.

### Prompt-length confounders

Recurrence and prompt length interact through attention and KV cost, so control for these:
- Keep prompt templates and few-shot examples identical across arms. Do not give the R=1 arm a longer CoT scaffold to "use up" the FLOPs unless that is a declared arm.
- For equal-FLOP comparisons that give R=1 more tokens, state clearly whether the extra budget is spent on more samples or on longer reasoning. These test different things.
- Bucket results by prompt length and report per-bucket accuracy, so a win is not just a length-handling difference.
- Use the same tokenizer, decoding temperature, and stop conditions everywhere.
- In Lean tasks, the file-context length varies a lot (see miniCTX). Fix a context truncation rule and report results per context-length bucket.

### Length and depth generalization

- Train on a bounded size (for example p ≤ 16, n ≤ 20 digits). Test on strictly larger sizes in held-out buckets. This follows [Fan et al.](https://arxiv.org/abs/2409.15647), who adjust the loop count with input length.
- Add an adaptive-R arm (choose R from a fixed rule such as R ∝ problem size) and a fixed-R arm, so you can tell whether gains need loop-count adaptation.
- For puzzles, bin by ZebraLogic search-space size or Z3 conflicts, and by K&K number of people and perturbation. Plot accuracy against complexity for each R. The slope matters more than a single average.
- Report accuracy at each R without selecting the best R per item, which would be an oracle.
- Include a **negative control:** a task that does not need depth, such as a lookup or retrieval task. If R=4 improves it, suspect a confound.

### Lean-specific protocol

- Use miniCTX's newer, post-cutoff problems and the novel_premises split to limit contamination. Track the date of each problem against F02-REC's training cutoff.
- Compare whole-proof sampling with tactic-level search under the same totals of model calls and verifier calls, for each R.
- Pin the Lean toolchain, Mathlib version and Pantograph version. Version drift will change pass rates.

---

## Unverified items for the Neon & Astra xhigh auditors

1. All numbers come from search summaries, not from the papers' full tables. In particular: TRM and InfiLoop scores, the Ouro R4 comparisons, the miniCTX conditions, the Coconut table (the search tool said the extraction was garbled), and the BBEH scores. The BBEH figures differ between paper versions and use different metrics.
2. Several arXiv IDs with a 26xx prefix (UpLoop, InfiLoop, SMELT, the survey, and others) are from search results only. I could not independently confirm their authorship or peer-review status. Verify each against arxiv.org before citing.
3. I found nothing on Countdown/Game24 or graph reachability/shortest-path looped-vs-flat comparisons, and nothing on looped models for KOR-Bench, ZebraLogic, BBEH or Reasoning Gym.
4. "ProofSearch step-efficiency metrics" could not be matched to any source.
5. The iso-depth law (φ≈0.46) and the Ouro "about 2 bits per parameter" claim are author-reported. I did not see the fits or the knowledge-capacity experiments.
6. ARC Prize 2025 third-place score was inconsistent across sources (12.64% vs 15.42%).
7. No source was found that tests the specific combination of a 1.5B model, recurrence R∈{1,2,4}, and Lean 4 tactic search. The protocol in §3 is my own design and needs audit.

## Sources

- [Geiping et al., recurrent depth (Huginn)](https://arxiv.org/pdf/2502.05171)
- [Ouro / LoopLM](https://arxiv.org/abs/2510.25741)
- [Saunshi et al., looped transformers](https://arxiv.org/abs/2502.17416)
- [Fan et al., length generalization](https://arxiv.org/abs/2409.15647)
- [Retrofitted recurrence](https://arxiv.org/abs/2511.07384)
- [Iso-depth scaling laws](https://arxiv.org/abs/2604.21106)
- [SMELT](https://arxiv.org/pdf/2609.01343)
- [Training-free looped transformers](https://arxiv.org/abs/2605.23872)
- [InfiLoop](https://arxiv.org/pdf/2610.11570)
- [UpLoop (gated loop)](https://arxiv.org/pdf/2610.25004)
- [UpLoop (growth stages)](https://arxiv.org/pdf/2610.41720)
- [Tiny Recursive Model](https://arxiv.org/abs/2510.04871)
- [Lu et al., decoding Huginn](https://arxiv.org/abs/2507.02199)
- [Coconut](https://arxiv.org/abs/2412.06769)
- [Reasoning Gym](https://arxiv.org/abs/2505.24760)
- [ZebraLogic](https://arxiv.org/abs/2502.01100)
- [K&K memorization](https://arxiv.org/abs/2410.23123)
- [BBEH](https://arxiv.org/abs/2502.19187)
- [ARC Prize 2025 technical report](https://arxiv.org/html/2601.10904)
- [LeanDojo](https://arxiv.org/pdf/2306.15626)
- [LeanDojo-v2](https://arxiv.org/pdf/2611.09048)
- [miniCTX](https://arxiv.org/abs/2408.03350)
- [Pantograph](https://arxiv.org/abs/2410.16429)
- [Lean-Gym / curriculum learning](https://arxiv.org/abs/2202.01344)
- [DeepSeek-Prover-V1.5](https://arxiv.org/html/2408.08152v1)
- [LeanTree](https://arxiv.org/html/2507.14722v1)