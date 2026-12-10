# Self-repair, execution feedback and verifier-guided test-time scaling for 1.5B–8B models (research report, Wave 10 · Sub #60)

**Mode:** read-only. No files, repos or GPUs were touched.

**How claims are tagged:**
- **[V-full]**: I read the number in the paper's full text (arXiv HTML, through fetch subagents).
- **[V-abs]**: confirmed from the abstract or an official page only.
- **[S]**: from a search snippet or secondary summary only; not checked against the paper.
- **[M]**: my own derivation or memory; not checked in this session.

**Where I looked:** arXiv abstract and HTML pages, ICLR/ICML/NeurIPS/ACL proceedings pages, GitHub and Hugging Face pages found through web search. There were 4 full-text fetches (RLEF, SCoRe, Huang, Olausson, Goedel-Prover-V2, UFO). The PAG HTML page returned 404.

**Bottom line:**
- **Repair loses or ties when the model isn't trained for it.** Even with real execution feedback, an untrained 1.5B–8B model rarely beats the same number of fresh samples. In RLEF, base Llama-3.1-8B scores 11.8% with 3 fresh samples versus 10.5% with 3 repair turns.
- **Repair pays off when three things hold:**
  1. The verifier gives rich, specific feedback: Lean compiler errors, or stack traces from public tests.
  2. The model has been trained to use it (RLEF, Goedel-V2, UFO, CoCoS).
  3. Most of the budget still goes to diverse first attempts (Olausson's finding that one repair per program is best).
- **Self-correction without a verifier doesn't work at any scale tested,** and it is worst for weaker models. Llama-2-70B on GSM8K drops from 62.0 to 36.5.
- **Lean 4 is the best place to test this.** The kernel is a perfect verifier and the error messages are rich. Goedel-V2-8B gains +2.1 points from 2 repair rounds, while sampling 32× more gains only +3.3 points (my arithmetic, detail in §2.4).

---

## 1. Multi-turn debugging and repair benchmarks

| Benchmark | arXiv / venue | What it tests | Size | License | Works without Docker? | Status |
|---|---|---|---|---|---|---|
| **DebugBench** | [2401.04621](https://arxiv.org/abs/2401.04621), Findings ACL 2024 | Fix injected bugs in C++, Java and Python (4 major categories, 18 minor bug types) | 4,253 | Apache-2.0 for the data, per the paper [V-abs] | ⚠️ I believe it scores by submitting to the LeetCode online judge, not locally [M]. Unless that's wrong, it isn't usable natively. | [V-abs] |
| **InterCode** | [2306.14898](https://arxiv.org/abs/2306.14898), NeurIPS 2023 Datasets & Benchmarks | Interactive Bash, SQL and CTF tasks with execution feedback, run as a reinforcement-learning environment | built from NL2Bash and Spider | MIT for the repo ([github](https://github.com/princeton-nlp/intercode)) [S] | ❌ Built on Docker containers by design [V-abs] | [V-abs] |
| **"SWE-Debug"** | — | — | — | — | — | ❌ **No benchmark by this name found.** Nearest matches: debug-gym ([2503.21557](https://arxiv.org/abs/2503.21557)), RepoDebug ([2509.04078](https://arxiv.org/abs/2509.04078)), PDB ([2604.17338](https://arxiv.org/abs/2604.17338)). All are repo-level and usually need Docker [S]. |
| **LiveCodeBench, self-repair scenario** | [2403.07974](https://arxiv.org/abs/2403.07974), ICLR 2025 | Fix a wrong program given the problem, the code, the failing test and the error | v2: 511 problems; `code_generation_lite` release_v5: 880 | Dataset card says only "cc", with no variant named ([HF](https://huggingface.co/datasets/livecodebench/code_generation_lite)) ⚠️ | ✅ Python subprocess execution | [V-abs], license [S] |
| **CodeContests** (RLEF setup) | RLEF [2410.02089](https://arxiv.org/abs/2410.02089), ICML 2025 | Repair across up to 3 turns: feedback from public tests, scoring on private tests | valid 117 / test 165 [M] | Not confirmed ⚠️ | ✅ with your own Python runner. The official harness is a heavyweight C++ sandbox [M]. | numbers [V-full] |
| **HumanEval+ / MBPP+** (EvalPlus) | used as RLEF's held-out sets | Feedback from the original ("base") tests, scoring on the extended ("plus") tests | 164 / 378 [M] | Apache-2.0 per an aggregator page ([repo](https://github.com/evalplus/evalplus)) [S] | ✅ Docker is optional [M] | [S] |
| **Rust compiler-error repair** | RustAssistant [2308.05177](https://arxiv.org/abs/2308.05177) (cited as ICSE'25) | Fix `rustc` errors | 270 micro-benchmarks covering 270 of the 506 Rust error codes, plus 50 real-world cases. About 74% peak accuracy (GPT-4 era) | Unverified | ✅ native `cargo` | [S]. **No standard public 1.5B–8B Rust repair benchmark exists.** Related work: Rust-doctor/LLaRRA (EMNLP Findings 2025), AkiraRust ([2602.21681](https://arxiv.org/abs/2602.21681)), CRUST-Bench ([2504.15254](https://arxiv.org/abs/2504.15254); C→Rust, 32–48% with a repair loop versus 13–22% one-shot for frontier models) [S] |
| **Lean error repair: APRIL** | [2602.02990](https://arxiv.org/abs/2602.02990), ICLR 2026 | Single-shot repair from compiler diagnostics | 260k training tuples; test set of 1,835 broken proofs | Not confirmed ([HF uw-math-ai/APRIL](https://huggingface.co/datasets/uw-math-ai/APRIL)) | ✅ but pinned to **Lean 4.22.0-rc4**, so it needs re-porting to 4.34.1 | [S]. Qwen3-4B-Instruct goes from 1.1% to 27.4% after fine-tuning. Author lists differ between the arXiv page and the PDF ⚠️ |
| **Lean, verifier in the loop:** miniF2F, ProofNet, PutnamBench | Goedel-V2 [2508.03613](https://arxiv.org/abs/2508.03613), ICLR 2026 | Proof search plus compiler-guided revision | miniF2F-test 244 | Model license not confirmed | ✅ elan + Mathlib + REPL | [V-full], evaluated under **Lean 4.9.0-rc1** |
| **Lean step-level repair** | "Fix, Not Just Resample" [2610.26942](https://arxiv.org/abs/2610.26942) | Bounded per-tactic repair compared against pure resampling | 1,990 theorems, plus Lean Workbook | ? | ✅ | [S]. +2.3 to +4.1 points pass@1 at every budget, McNemar p < 1e-11 |

---

## 2. Self-correction with and without a verifier: exact numbers

### 2.1 No verifier: self-correction fails

**Huang et al., "Large Language Models Cannot Self-Correct Reasoning Yet"** ([2310.01798](https://arxiv.org/abs/2310.01798), ICLR 2024) [V-full]

Table 3, intrinsic self-correction, GSM8K / CommonSenseQA / HotpotQA:

| Model | Standard | Round 1 | Round 2 |
|---|---|---|---|
| GPT-3.5 | 75.9 / 75.8 / 26.0 | 75.1 / 38.1 / 25.0 | 74.7 / 41.8 / 25.0 |
| GPT-4 | 95.5 / 82.0 / 49.0 | — | 89.0 / 80.0 / 43.0 |

Table 4, GSM8K / CommonSenseQA:

| Model | Standard | Round 2 |
|---|---|---|
| Llama-2-70b-chat | 62.0 / 64.0 | **36.5 / 36.5** |

The weaker model collapses hardest.

- **Oracle labels (Table 2):** GPT-3.5 on GSM8K goes 75.9 → 84.3. The authors call this unfair, because the label tells the model when to stop. This matters for us: **pass@k with an oracle check is exactly this "oracle" setting.**
- **Same number of responses (Table 7, GSM8K, gpt-3.5-0301):**

  | Responses | Self-consistency | Multi-agent debate |
  |---|---|---|
  | 6 | **85.3** | 83.2 |
  | 9 | **88.2** | 83.0 |

  Independent sampling plus voting beats sequential revision at the same response count.

**Kamoi et al.** (TACL 2024, vol. 12, pp. 1417–1440; [2406.01297](https://arxiv.org/abs/2406.01297)) [V-abs]
- No prior work shows prompted LLMs successfully self-correcting on general tasks.
- Self-correction works when there is **reliable external feedback**.
- Large-scale fine-tuning can enable it.
- The paper also gives a checklist against unfair baselines, chiefly comparing against single-turn with fewer samples.

### 2.2 With a verifier, without training: modest and uneven gains

**Olausson et al., "Is Self-Repair a Silver Bullet for Code Generation?"** ([2306.09896](https://arxiv.org/abs/2306.09896), ICLR 2024) [V-full]
- **Smallest model is CodeLlama-13B-Instruct.**
  - HumanEval: up to +10% over i.i.d. sampling at the same pass@k.
  - APPS: mostly behind or equal to i.i.d.
- **Small budgets:** gains are "very marginal or non-existent".
- **GPT-4 on APPS:**
  - n_p=10, n_fr=1 gives 1.05× pass@20.
  - n_p=2, n_fr=10 gives 0.97× pass@22, i.e. worse.
- **Feedback quality is the bottleneck.** CodeLlama's repair success on HumanEval:

  | Feedback source | Repair success |
  |---|---|
  | Itself | 9.1% |
  | GPT-3.5 | 20.1% |
  | GPT-4 | 39.3% |

  Human feedback lifts GPT-4's repair rate from 33.3% to 52.6% (1.58×).
- **Recommendation:** "n_fr=1 appears to be the best overall choice". Spend the budget on diverse initial programs.
- **Token-matched metric:** pass@t, counting program plus feedback tokens (Appendix A). The sequential variant shows "somewhat less" benefit.

**Snell et al.** ([2408.03314](https://arxiv.org/abs/2408.03314), ICLR 2025) [S]
- Easier questions benefit from sequential revision.
- Hard questions need a mix of sequential and parallel, or parallel and tree search.
- Compute-optimal allocation is about 4× more efficient than best-of-N.

**Stroebl et al., "Inference Scaling fLaws"** ([2411.17501](https://arxiv.org/abs/2411.17501), ICLR 2026) [S]
- An imperfect verifier caps what resampling can reach.
- Weaker models produce more false positives.
- The optimal number of attempts is often below 10 once false positives carry a cost.
- The gaps are invisible if base HumanEval/MBPP serve as both verifier and benchmark.

### 2.3 With a verifier and training: compact models gain (the key evidence)

**RLEF** (Gehring et al., [2410.02089](https://arxiv.org/abs/2410.02089), ICML 2025) [V-full]

CodeContests test, 3 independent samples (single-turn) versus one rollout of up to 3 turns with public-test feedback (Table 2):

| Model | Single-turn | Multi-turn |
|---|---|---|
| Llama-3.1-8B-Instruct base | **11.8** | 10.5 |
| 8B + RLEF | 9.7 | **16.0** |
| 70B base | 26.2 | 27.4 |
| 70B + RLEF | 30.3 | **40.1** |

Other RLEF results:
- **Table 1, 8B, 1@3 (valid / test):** 8.9/10.5 → 17.2/16.0. At 10@100: 21.7/24.8 → 29.8/28.7.
- **HumanEval+ / MBPP+, 8B, multi-turn:** HumanEval+ 63.9 → 69.5; MBPP+ 60.5 → 63.1.
- **Training ablations, 8B, valid / test:**
  - Training without feedback: 12.2 / 10.9.
  - Single-turn RL: 10.2 / 10.9.
  - Single-turn RL plus a separate repair model: 14.8 / 12.6.
  - Full RLEF: 17.2 / 16.0.
- **Random-feedback ablation:** pass@1 is "severely impaired", while pass@10 only suffers slightly. The model really uses what the feedback says. These results are in figures only, with no numbers.
- **Turn limit:** 5 turns is best at a fixed budget; 10 adds nothing (Fig. 4b, figure only).
- ⚠️ **Internal inconsistency:** 70B test is 40.1 in the tables but 38.0 in the text and §B.2.

**SCoRe** (Kumar et al., [2409.12917](https://arxiv.org/abs/2409.12917), ICLR 2025) [V-full], Gemini models, **not compact**

MATH500, Gemini 1.5 Flash (Table 2):

| Model | Acc@t1 | Acc@t2 | Δ(t1,t2) | Δ i→c | Δ c→i |
|---|---|---|---|---|---|
| Base | 52.6 | 41.4 | **−11.2** | 4.6 | 15.8 |
| SCoRe | 60.0 | 64.4 | **+4.4** | 5.8 | 1.4 |

Δ i→c is the share of problems wrong at turn 1 and right at turn 2; Δ c→i is the reverse.

HumanEval, Gemini 1.0 Pro (Table 3):

| Model | Acc@t1 | Acc@t2 | Δ |
|---|---|---|---|
| Base | 53.7 | 56.7 | +3.0 |
| SCoRe | 52.4 | 64.6 | +12.2 |

- **Compute comparison:** at a 32-solution budget, parallel sampling gives +7.4%; sequential plus parallel gives +10.5%. The paper doesn't state the reference point.
- ⚠️ The "14.5% vs 9.5%" in the text doesn't match the table; it appears to be normalized by the share of wrong first attempts.

**UFO, "A Simple 'Try Again'…"** ([2507.14295](https://arxiv.org/abs/2507.14295)) [V-full]

5-turn success rate on MMQ-Math, after single-turn RL versus after UFO multi-turn RL (Table 1):

| Model | After single-turn RL | After UFO | Gain |
|---|---|---|---|
| Qwen2.5-1.5B | 74.8 | 83.6 | +8.8 |
| Qwen2.5-3B | 79.7 | 88.5 | +8.8 |
| Qwen2.5-7B | 85.1 | 93.0 | +7.9 |
| Llama3.2-1B | 53.9 | 64.8 | +10.9 |
| Llama3.2-3B | 86.7 | 92.2 | +5.5 |

- The feedback is only a "try again" signal, not a verifier message.
- There are regressions: Llama3.2-3B on HotpotQA goes 44.5 → 39.8.
- ⚠️ It isn't stated whether the baseline rows use parallel pass@5 or 5 sequential turns.
- The claim that single-turn accuracy is preserved has no table behind it.
- **Disputed by** [2510.21339](https://arxiv.org/abs/2510.21339) [V-abs]: on GSM8K, multi-turn training with basic feedback "helps little" and *degrades* single-turn reasoning. That paper says earlier comparisons used mismatched evaluation settings.

**Other papers:**
- **PAG** ([2506.10406](https://arxiv.org/abs/2506.10406), NeurIPS 2025) [S]: Qwen2.5-1.5B/7B. Verifier accuracy on MATH500 rises by >50 points (1.5B) and >40 points (7B). Sequential K=8 reportedly beats parallel K=32, about 4× compute efficiency. **The HTML page returned 404, so the matching method is not confirmed.**
- **CoCoS** ([2505.23060](https://arxiv.org/abs/2505.23060), Findings EMNLP 2025) [S]: 1B-scale models, +35.8% MBPP and +27.7% HumanEval over baselines. Whether these are absolute or relative, and which models were used, is not confirmed. It also reports that prompting and existing training methods don't transfer to small models.
- **LeDex** ([2405.18649](https://arxiv.org/abs/2405.18649), NeurIPS 2024) [V-abs]: CodeLlama-7B/13B and StarCoder-15B. SFT gives up to +15.92% pass@1 and RL a further +3.54%. Prompted self-debugging works poorly on small open models.
- **Zheng et al.** ([2410.08105](https://arxiv.org/abs/2410.08105), ICLR 2025) [V-abs]: multi-turn alone gives modest gains and is "sometimes worse than single-turn under equal sampling budgets". Adding CoT and multi-turn fine-tuning helps.

### 2.4 Lean: perfect verifier, informative errors

**Goedel-Prover-V2** [V-full]

miniF2F pass@32:

| Model | Without self-correction | With self-correction |
|---|---|---|
| 8B | 84.6 | **86.7** |
| 32B | 88.1 | 90.4 |

- Self-correction here means 2 revision rounds, with a 30k-token first pass and a 40k-token total.
- **8B without self-correction at higher budgets:** 87.9 at pass@1024 and 90.2 at pass@8192.
- **[M] arithmetic:** 2 repair rounds (≤1.33× tokens per sample) gain +2.1 points, while 32× more fresh samples gain +3.3 points. That is strong evidence that repair is token-efficient for an 8B model with a perfect verifier.
- ⚠️ The paper doesn't say how a revision counts against "pass@32". The 40k is a cap, not an average.
- Removing error messages "significantly lowers" performance ([S]; figure only).

**Other Lean results:**
- **Leanabell-Prover-V2** ([2507.08649](https://arxiv.org/abs/2507.08649)) [S]: 7B. +3.2% on miniF2F and +6.4% on ProofNet at pass@128 over Kimina-Distill-7B.
- **APOLLO** ([2505.05758](https://arxiv.org/abs/2505.05758), NeurIPS 2025) [S]: 75.0% miniF2F for models ≤8B at a budget under 1,000 samples. Lifts Goedel-SFT to 65.6% while cutting samples from 25,600 to a few hundred. Numbers differ across arXiv versions ⚠️.
- **Compile to Compress** ([2604.18587](https://arxiv.org/abs/2604.18587), ICML 2026) [S]: tree search over local fixes conditioned on compiler feedback. Claims SOTA on PutnamBench among ~8B and ~32B models at comparable budgets.

### 2.5 When each approach wins, for 1.5B–8B models

| Condition | Better choice | Evidence |
|---|---|---|
| Untrained or instruct-only model, code with test feedback | **Parallel** (or a tie) | RLEF 8B base 11.8 vs 10.5; Olausson on APPS; Zheng 2410.08105 |
| No external verifier (intrinsic self-correction) | **Parallel plus voting**, always | Huang Tables 3, 4 and 7 |
| Trained for repair (RLEF, multi-turn RL, SCoRe-style), informative feedback | **Sequential**, about +5–6 points at the same call count for 8B | RLEF 9.7 → 16.0 |
| Perfect verifier with rich errors (Lean) | **Hybrid:** wide parallel first attempts plus 1–2 repair rounds | Goedel-V2; Fix-Not-Resample; APOLLO |
| Hard problems needing different strategies | **Parallel or tree search** | Snell [S] |
| Imperfect verifier (weak public tests) | Few attempts; watch for false positives | Stroebl [S] |
| Fixed budget split | Large n_p, 1 repair per program; about 5 turns max | Olausson; RLEF Fig. 4b |

---

## 3. Protocol for comparing k independent samples against k repair turns on equal compute

This is designed for one B200 for inference and 30 vCPUs for Lean 4.34.1 and Python verification.

**Arms.** Each problem gets the same budget B in every arm.

| Arm | What it does |
|---|---|
| **P (parallel)** | k i.i.d. single-turn samples, scored as pass@k with the oracle. Also scored as 1@k, choosing the first that passes public tests. |
| **S (sequential)** | One chain of up to k turns. Feedback comes from **public** tests or Lean errors. Stops early on success. |
| **H (hybrid)** | n_p = k/(1+d) chains, each with d repair turns, d ∈ {1, 2} (the Olausson/Goedel shape). |
| **S-null (control)** | Same as S, but the feedback is only "try again". Shows whether the *content* of the feedback matters. |
| **S-rand (control)** | Same as S, but the feedback comes from an unrelated problem (RLEF's ablation). |

**Budget accounting.** Report all three; the headline comparison uses (b).
- (a) Number of model calls.
- (b) **Generated tokens**, including thinking tokens.
- (c) Prefill tokens. Repair chains grow their context; with prefix caching in vLLM or SGLang this is cheap, but it isn't free.

Plot solve rate against cumulative generated tokens per problem. For P, place samples in a random order and add up their tokens until the budget runs out; average over many orderings. For S, solve rate after t turns against the tokens used up to turn t.

**Verifier fairness.**
- Code: feedback from public tests only, scoring on hidden tests. Use HumanEval+/MBPP+ base → plus; on LiveCodeBench, split the provided tests.
- Lean: the kernel is both feedback and oracle. Reject `sorry`, `admit`, new `axiom`s and `native_decide` if you choose to ban it. Check with `#print axioms`.
- Count verifier CPU-seconds for every arm; P calls the verifier k times too.

**Sampling settings.**
- Tune temperature for each arm, e.g. P ∈ {0.6, 0.8, 1.0} and S ∈ {0.2, 0.6} as in RLEF, and report the best of each plus a fixed shared setting.
- Use the same max tokens per turn in every arm.
- For thinking models, state whether earlier reasoning is removed from the history.

**Statistics.**
- Use **paired** per-problem outcomes: McNemar's test for pass/fail and a bootstrap over problems for 95% confidence intervals.
- Run R ≥ 3 seeds and use the unbiased pass@k estimator with n ≥ 2k samples.
- Rough standard error of one accuracy number, at p≈0.5 [M]:

  | Benchmark | Problems | Standard error |
  |---|---|---|
  | HumanEval+ | 164 | about 3.9 points |
  | miniF2F | 244 | about 3.2 points |
  | LiveCodeBench release_v5 | 880 | about 1.7 points |

  You need the paired design to resolve the 2–6 point differences reported in the literature.

**Report.**
- Δ i→c and Δ c→i for every turn transition, i.e. problems a turn fixes and problems it breaks (SCoRe's metrics).
- Solve rate by difficulty bucket.
- The budget at which S and P cross over.

**Full grid (the escalated target).**
- Grid: k ∈ {1, 2, 4, 8, 16, 32, 64} × depth ∈ {1, 2, 3, 5} × model ∈ {1.5B, ~4B, 7–8B} × benchmark.
- Output: a table of the best compute split per model and difficulty, every cell with a 95% interval. That replaces a single "repair helps or not" bit.
- **Invariant:** the same hidden tests or kernel, the same per-turn token caps, and the same verifier version in every arm.

**Capacity on 30 vCPUs [M, estimate].**
- Each Mathlib-loaded REPL uses several GB of RAM, so plan about 20–26 concurrent Lean workers.
- Reuse imports through a REPL pool with an import cache (the Kimina Lean Server approach, [2504.21230](https://arxiv.org/abs/2504.21230)).
- S needs the verifier inside the generation loop. To keep the GPU busy, interleave many chains asynchronously rather than running turns in lockstep.
- Python test execution is cheap by comparison. Use subprocesses with `resource` limits (CPU time, memory, no network) instead of Docker.

---

## 4. Recommended benchmarks: native Linux, no Docker, best signal-to-noise at 1.5B–8B

| Rank | Benchmark | Why | Caveats |
|---|---|---|---|
| 1 | **Lean: miniF2F-test (corrected statements) + ProofNet-test + PutnamBench** | Perfect verifier, rich errors; the cleanest test of repair versus resampling | 8B miniF2F is near its ceiling (84.6 at pass@32), so lean on PutnamBench and ProofNet for range. Use the corrected statements from [2511.03108](https://arxiv.org/abs/2511.03108) (>300 fixed). Published numbers use Lean 4.9 (Goedel), 4.15 (Kimina) and 4.22 (APRIL); **4.34.1 needs a re-port, and `simp`/API drift will shift baselines.** |
| 2 | **LiveCodeBench code_generation_lite (post-cutoff windows) + self-repair scenario** | ~880+ problems; mid-range pass rates at 1.5B–8B; limits contamination | License only listed as "cc" ⚠️; you must split public and hidden tests yourself |
| 3 | **HumanEval+ / MBPP+ (base → plus split)** | Direct match to RLEF's held-out setup; cheap | Small sets with high variance; 8B scores near the ceiling; Stroebl warns about false positives |
| 4 | **CodeContests valid/test** | Exact RLEF replication target | 117 / 165 problems; 1.5B scores near zero, so it has low signal for small models |
| 5 | **APRIL test set** (1,835 proofs) | Isolates Lean *repair* skill in a single shot | Needs re-porting from 4.22.0-rc4; license not confirmed |
| Skip | InterCode (Docker); DebugBench (LeetCode judge [M]); SWE-style suites (Docker, too hard for 1.5B); Rust (no standard benchmark; build one from `rustc` error codes if needed) | | |

---

## 5. Verification flags for the independent auditors (Gemini 4 Neon and GPT-6.2 Astra at xhigh)

| # | Claim | Status | What to check |
|---|---|---|---|
| F1 | RLEF Table 2 single-turn vs multi-turn (8B base 11.8/10.5; RLEF 9.7/16.0) | V-full | 70B test is 40.1 in tables vs 38.0 in text. Base 8B test is 10.5 vs 10.2 (§B.4). |
| F2 | SCoRe MATH Δ −11.2 → +4.4; HumanEval +3.0 → +12.2 | V-full | Is "14.5% vs 9.5%" normalized? What is the reference point for the 7.4% / 10.5% compute gains? |
| F3 | Huang Tables 2/3/4/7 | V-full | Table 7 uses gpt-3.5-0301, Table 3 uses 0613. |
| F4 | Olausson: CodeLlama-13B +10% HumanEval; n_fr=1 best; 0.97× / 1.05× | V-full | Absolute pass rates exist only in figures. |
| F5 | Goedel-V2-8B 84.6 → 86.7 with self-correction; Lean 4.9.0-rc1 | V-full (partial page) | **How revisions count toward pass@32**; numbers for the no-error-message ablation; model license. |
| F6 | My arithmetic "+2.1 at ≤1.33× tokens vs +3.3 at 32×" | M | Average tokens per self-correction chain. |
| F7 | UFO Table 1 gains +5.5 to +10.9 | V-full | Is the baseline parallel or sequential? Single-turn preservation has no table. |
| F8 | PAG: sequential K=8 beats parallel K=32 at 1.5B | **S only** | The HTML returned 404. Fetch the PDF and confirm how compute was matched. |
| F9 | CoCoS +35.8% MBPP / +27.7% HumanEval | S | Absolute or relative? Which 1B models? |
| F10 | "Fix, Not Just Resample" +2.3 to +4.1 pass@1, p<1e-11 | S | Model sizes; token accounting. |
| F11 | APRIL 1.1 → 27.4% (Qwen3-4B), Lean 4.22.0-rc4 | S | Author list conflict; license; any 8B result. |
| F12 | DebugBench uses the LeetCode online judge | **M (memory)** | Check the repo README for an offline evaluator. |
| F13 | "SWE-Debug" | **Not found** | Possibly misnamed; ask the requester for its source. |
| F14 | Licenses: EvalPlus Apache-2.0 [S]; LiveCodeBench "cc" (variant unknown); CodeContests (not confirmed); InterCode MIT [S]; Goedel and Kimina model licenses (not confirmed) | mixed | Read the LICENSE files and dataset cards directly. |
| F15 | Snell "4× more efficient than best-of-N" vs a "44×" figure caption | S | Which comparison each number refers to. |
| F16 | Compile to Compress, Leanabell-V2, APOLLO numbers | S | APOLLO numbers vary across v1–v5. |
| F17 | NeurIPS 2026 titles "Repair, Retry, and the Cost of Hindsight" and "When Verifier Feedback Hides Repair Progress" | **Title only** | Possibly the most directly relevant 2026 papers; worth pulling. |
| F18 | Whether Kimina Lean Server runs without Docker on Lean 4.34.1 | Not confirmed | Check the repo README. |

---

### Blocked on me
Nothing. Two items need a source from the requester: what "SWE-Debug" refers to (F13), and whether the PAG PDF should be pulled again (F8).

### Changed
Nothing. This was strictly read-only: no files, repos, checkpoints or GPUs touched.

### Found
- With an untrained 1.5B–8B model, fresh sampling matches or beats repair (RLEF 8B: 11.8 vs 10.5).
- Training plus informative feedback flips it (RLEF 8B: 9.7 → 16.0 multi-turn).
- Lean is the best place to test the question; Goedel-V2-8B gains +2.1 points from 2 repair rounds.
- Self-correction without a verifier fails, and fails worst for weak models (Llama-2-70B: 62.0 → 36.5).
- Every published Lean result uses an older toolchain (4.9–4.22), so baselines must be re-measured on 4.34.1.