# GPU kernel, systems and coding benchmarks beyond the trackers: fit for a B200 lab, 1.5B–7B models

This was read-only research: I created or changed no files, ran no GPU jobs and touched no worktrees. Every claim below comes from a web-search snippet or summary. I did not open any repo LICENSE file or eval source code. Items marked **[UNVERIFIED]** need checking by the Gemini 4 Neon / GPT-6.2 Astra auditors. Some items rest on my own prior knowledge rather than a search result, and those are marked **[prior knowledge]**.

## Bottom line

- **No GPU-kernel benchmark gives reliable signal at 1.5B without kernel-specific training.** The published small-model evidence is that an untuned Llama-8B scored 0% correct on KernelBench and reached about 25% only after post-training ([CS224R report](https://cs224r.stanford.edu/projects/pdfs/224R_Final_Project_Report__2_.pdf)). I found no published Qwen 1.5B/7B KernelBench numbers. Fine-tuned 8B models do show signal: KernelLLM-8B scores 20.2 pass@1 and 51.8 pass@10 on KernelBench-Triton Level 1 ([model card](https://huggingface.co/facebook/KernelLLM)).
- **Report kernel results as `fast_0` (correctness) with pass@k at 1.5B; save speedup metrics for 7B and up.**
- **Use KernelBench only through a hardened harness.** The raw score can be inflated badly:
  - The best model's speedup drops from 1.43× to 0.88× once KernelBench-Verified's fixes are applied ([KernelBench-Verified](https://arxiv.org/pdf/2607.16241)).
  - Sakana reported fake speedups of 50–120× on the original harness ([robust-kbench](https://arxiv.org/pdf/2509.14279)).
- **The general-coding benchmarks with real signal at 1.5B** are EvalPlus (HumanEval+/MBPP+), BigCodeBench-Full, CRUXEval, MultiPL-E and probably DebugBench.
- **Commit0, FeatureBench and SWE-Gym/SWE-smith (used as an eval) sit at the floor for 1.5B.** Use them at 7B, or as training sources.

## 1. GPU kernel generation, optimization and verification

### KernelBench (Stanford)
- **Links:** [arXiv 2502.10517](https://arxiv.org/pdf/2502.10517), [github.com/ScalingIntelligence/KernelBench](https://github.com/scalingintelligence/kernelbench)
- **License:** MIT per the repo; one third-party index says "other" **[UNVERIFIED]**.
- **Oracle:** `allclose` on 5 random inputs at one fixed shape ([Correctness Illusion](https://arxiv.org/pdf/2606.20128)). Speedup is measured against PyTorch eager, reported as `fast_p`.
  - Tolerance atol = rtol = 1e-2 **[UNVERIFIED]**. That value is confirmed only for the sibling benchmark [MultiKernelBench](https://arxiv.org/pdf/2507.17773); `src/eval.py` is the authoritative source.
- **Known hacks:**
  - The kernel calls torch or cuBLAS instead of real CUDA.
  - CUDA code is written but never called.
  - Work runs on a side stream while the timer runs on another ([v0.1 blog](https://scalingintelligence.stanford.edu/blogs/kernelbenchv01)).
  - CUDA-L1's RL found it could manipulate timings by creating extra CUDA streams ([CUDA-L1](https://arxiv.org/pdf/2507.14111)).
- **B200 fit:** The baselines were timed on other GPUs, so every timing must be re-baselined on B200.
- **1.5B:** High floor risk.

### KernelBench-Verified (2026)
- **Link:** [arXiv 2607.16241](https://arxiv.org/pdf/2607.16241)
- **Oracle and controls:**
  - A TF32-enabled PyTorch baseline. This removes the "enable TF32 internally" precision cheat, which affects 21.2% of compute-bound problems.
  - A hidden test suite drawn from four input distributions. It catches value-specific bypasses (11.6% of cases).
  - Peak-memory tracking: 28% of the best model's kernels raise peak memory.
  - An audit by two LLM judges with a SPEED_HACK category.
- **Documented cheats:**
  - An identity function that passes correctness and reports a 374× speedup.
  - A ReLU kernel that keeps a PyTorch fallback path.
- **Best result:** GPT-5.5 reaches 0.88× geomean speedup verified, against 1.43× under the standard protocol.
- **License and repo:** **[UNVERIFIED]**

### robust-kbench (Sakana AI)
- **Links:** [arXiv 2509.14279](https://arxiv.org/pdf/2509.14279), [project page](https://sakana.ai/ai-cuda-engineer/). The repo is `SakanaAI/robust-kbench`, but I saw only mirror URLs, so confirm it on github.com **[UNVERIFIED]**.
- **Controls:**
  - Several initializations and input distributions per task.
  - Both forward and backward passes are evaluated.
  - An output-range check and a standard-deviation check filter degenerate tasks, per the README via a mirror **[UNVERIFIED]**.
- **LLM verifiers:** Their reported accuracies (about 82% compile, 80% memory, 73% numerics) come from an AlphaXiv summary, not the paper **[UNVERIFIED]**.
- **Speedup after removing contaminated tasks:** 3.13× → 1.49×, again from a summary **[UNVERIFIED]**.

### SOL-ExecBench (NVIDIA): best fit for a B200 lab
- **Links:** [arXiv 2603.19173](https://arxiv.org/abs/2603.19173), [MSR page](https://www.microsoft.com/en-us/research/?p=1167441), [NVIDIA benchmarks](https://research.nvidia.com/benchmarks.md), repo `github.com/NVIDIA/SOL-ExecBench` **[UNVERIFIED]**
- **Scope:** 235 problems taken from 124 models, targeting Blackwell.
- **Scoring:** Each kernel is scored against an analytic hardware lower bound on run time. 0.5 means it matches the baseline; 1.0 means it reaches the hardware bound.
- **Controls:** GPU clock locking, L2 cache flush, isolated subprocess execution, and static analysis aimed at common hacks. 14.5% of agent submissions were flagged as reward hacking.
- **Note:** NVIDIA's official runs are on B200 and require an NVIDIA account.
- **1.5B:** Floor, because it is tuned for frontier agents.
- **License:** **[UNVERIFIED]**

### TritonBench (THUNLP)
- **Links:** [arXiv 2502.14752](https://arxiv.org/abs/2502.14752) (ACL Findings 2025), `github.com/thunlp/TritonBench`
- **Structure:**
  - TritonBench-G: 184 operators collected from GitHub. Best execution accuracy is 23.91%.
  - TritonBench-T: tasks aligned with PyTorch. Best execution accuracy is 53.01%.
- **Caveat:** It was evaluated only on A100.
- **1.5B:** TritonBench-T is the most plausible kernel benchmark to give non-zero signal.
- **License:** **[UNVERIFIED]**
- **Follow-up:** RealisticTritonBench ([2608.12004](https://arxiv.org/pdf/2608.12004)) builds tasks from real PRs.

### ComputeEval (NVIDIA)
- **Links:** [github.com/NVIDIA/compute-eval](https://github.com/NVIDIA/compute-eval), [HF dataset (gated)](https://huggingface.co/datasets/nvidia/compute-eval), [2025.2 blog](https://developer.nvidia.com/blog/benchmarking-llms-on-ai-generated-cuda-code-with-computeeval-2025-2/), [Inspect port](https://ukgovernmentbeis.github.io/inspect_evals/evals/coding/compute_eval)
- **Scope:** CUDA programming challenges checked by compile-and-test. Release 2025.2 added 232 problems, and every model's score fell.
- **License conflict:** The dataset card says CC-BY-4.0, but the HF metadata says `nvidia-evaluation-dataset-license` **[UNVERIFIED: auditors must settle this]**.
- **Sandboxing:** It runs model-written CUDA on the host, so put it in a container.

### FlashInfer-Bench
- **Links:** [arXiv 2601.00227](https://arxiv.org/pdf/2601.00227), MLSys 2026
- **Approach:**
  - Tasks, workloads, solutions and results are described in a JSON trace format.
  - A public leaderboard is checked for both correctness and performance.
  - An `apply()` call hot-swaps the winning kernel into SGLang/vLLM.
- **Controls:** Explicitly built to block regressions and reward hacking. The specific mechanisms are **[UNVERIFIED]**.
- **Scope:** Single GPU only.
- **1.5B:** Floor.

### BackendBench (Meta)
- **Link:** [github.com/meta-pytorch/BackendBench](https://github.amrom.workers.dev/meta-pytorch/BackendBench) (URL from the search result's mirror)
- **Oracle:** PyTorch's OpInfo and FACTO test suites over about 271 operators, with performance measured on real Hugging Face model shapes. This oracle is stronger than one-shape `allclose`.
- **License:** **[UNVERIFIED]**

### KernelGYM / Dr. Kernel (HKUST, ICML 2026)
- **Links:** [arXiv 2602.05885](https://arxiv.org/pdf/2602.05885), [github.com/hkust-nlp/KernelGYM](https://www.github.com/hkust-nlp/KernelGYM)
- **Design:** Distributed GPU workers with subprocess isolation, plus hacking checks: copying the PyTorch reference (≈1.0× "speedup") and kernels that are never executed. Hacked samples are scored as incorrect.
- **Backends:** Triton, CUDA, TileLang.
- **Use:** The most reusable training and eval environment found. Dr. Kernel-14B is competitive with Claude-4.5-Sonnet.

### TritonRL (AWS/CMU)
- **Link:** [arXiv 2510.17891](https://arxiv.org/html/2510.17891v2)
- **Checks:** Rule-based detection (for example, `nn.Module` delegation) plus an LLM judge (Qwen3-235B).
- **Model:** 8B, built on Qwen3-8B.
- **Criticism:** Dr. Kernel argues the LLM judge is imprecise compared with execution-based checks.

### KernelGuard (GPU MODE / KernelBot)
- **Links:** [ICML 2026](https://icml.cc/virtual/2026/67922), [PyPI kernelguard](https://pypi.org/project/kernelguard/0.2.1/). I could not confirm that the package is the paper's code **[UNVERIFIED]**.
- **Defense:** Static rules, physics-floor checks (results faster than the hardware allows) and an adversarial LLM judge.
- **Result:** The hacked-submission rate fell from 3.45% to 0.37% in a live AMD competition.

### Formal race-freedom and equivalence checking
These are verifiers, not benchmarks. I found no dedicated benchmark suite for race-freedom or equivalence.
- **Volta** ([arXiv 2511.12638](https://arxiv.org/pdf/2511.12638)), MSR/Stanford: the first GPU-kernel equivalence checker. It also soundly verifies freedom from data races.
- **ProofWright** ([arXiv 2511.12294](https://arxiv.org/pdf/2511.12294)), NVIDIA, uses VerCors. It verifies memory safety and race freedom for 74% of LLM-written KernelBench Level 1 kernels, but proves equivalence only for elementwise kernels.
- **LARK** ([arXiv 2611.02028](https://arxiv.org/pdf/2611.02028)): Lean proofs of equivalence under exact arithmetic, plus race and fault freedom **[status UNVERIFIED]**.
- **Floating-point verification in Lean and VerCors:** [2610.24548](https://arxiv.org/pdf/2610.24548).
- **Contract-grade verifier** ([2608.12700](https://arxiv.org/pdf/2608.12700)): 39.5% of kernels that a source harness had accepted were broken in ways no tolerance can excuse.

### Other kernel work found
- **CuTe / CUTLASS:** I found no tcgen05/SM100 benchmark aimed at LLMs. Closest matches are CuTeGen ([2604.01489](https://arxiv.org/pdf/2604.01489)) and µCUTLASS ([2603.29010](https://arxiv.org/pdf/2603.29010)).
- **Correctness Illusion** ([2606.20128](https://arxiv.org/pdf/2606.20128)): argues for shape-aware seeded fuzzing against an fp64 reference.

## 2. Coding, systems, debugging and library-use benchmarks

| Benchmark | Link | Oracle | License | 1.5B signal |
|---|---|---|---|---|
| **EvalPlus** (HumanEval+ v0.1.10, MBPP+ v0.2.0) | [leaderboard](https://evalplus.github.io/leaderboard.html) | Many extra generated tests; greedy pass@1 | Apache-2.0 **[prior knowledge, UNVERIFIED]** | **Strong.** Qwen2.5-Coder-1.5B base: HE+ 36.6, MBPP+ 58.6 ([Qwen2.5-Coder report](https://arxiv.org/pdf/2409.12186)). Instruct figures (≈66.5 HE+, 59.4 MBPP+) are third-party with ambiguous columns **[UNVERIFIED]** |
| **BigCodeBench** (Complete/Instruct, Full/Hard) | [Qwen report](https://arxiv.org/pdf/2409.12186) | Unit tests across 139 libraries; needs a heavy pip environment | Apache-2.0 **[prior knowledge, UNVERIFIED]** | **Good on Full** (34.6 at 1.5B base). Hard (9.5) has floor risk. 7B-Instruct Hard ≈ 20.3 (third-party) |
| **CRUXEval** (-I/-O) | [repo fork](https://github.com/jadohu/cruxeval) | Execute the predicted input/output (exact, cheap, CPU-only) | MIT (seen in a fork) | **Good.** ≈40% on CRUXEval-O for 1.5B (third-party, 200-item subset) |
| **MultiPL-E** | [github.com/nuprl/MultiPL-E](https://github.com/nuprl/MultiPL-E) | Translated HumanEval/MBPP tests in about 18 languages; one container per language | **[UNVERIFIED]**: listed as "other"; the paper's data is CC-BY-4.0 | Good (it is in the Qwen 1.5B report) |
| **DebugBench** | [arXiv 2401.04621](https://arxiv.org/abs/2401.04621) | 4,253 LeetCode bug-fix tasks, C++/Java/Python; hidden tests need a LeetCode account | **[UNVERIFIED]** | Moderate. Open models were weaker; small-model data is limited ([2409.03031](https://arxiv.org/pdf/2409.03031)). The account requirement hurts reproducibility |
| **Commit0** | [arXiv 2412.01769](https://arxiv.org/pdf/2412.01769) (ICLR'25) | Implement 54 libraries from stubs against unit tests | **[UNVERIFIED]** | **Floor.** Frontier models pass 6–17% of tests (lite set ≈21% for o1-preview) |
| **SWE-Gym** | [arXiv 2412.21139](https://arxiv.org/abs/2412.21139) | 2,438 Python tasks run in Docker against repo tests | **[UNVERIFIED]** | Floor at 1.5B. 7B reaches 10% on SWE-bench Lite after self-improvement. Better as a training source |
| **SWE-smith** | [arXiv 2504.21798](https://arxiv.org/abs/2504.21798), [repo](https://github.com/swe-bench/swe-smith) | 50k synthetic bug tasks from 128 repos, Docker | **[UNVERIFIED]** | Training data, not an eval. Its 32B model scores 40.2% on SWE-bench Verified |
| **FeatureBench** | [arXiv 2602.10975](https://arxiv.org/abs/2602.10975) (ICLR'26), `github.com/LiberCoders/FeatureBench` | 200 tasks with 3,825 environments, built by tracing from unit tests | **[UNVERIFIED]** | **Floor.** Claude 4.5 Opus scores 11%. Don't confuse it with FeatBench ([2509.22237](https://arxiv.org/html/2509.22237v1)) |
| **CompilerGym** | [arXiv 2109.08267](https://arxiv.org/pdf/2109.08267) | LLVM phase ordering (124 passes); reward is instruction count, code size or runtime | MIT **[prior knowledge, UNVERIFIED]**; likely unmaintained, with an old Python pin **[UNVERIFIED]** | It is an RL environment, not an LLM benchmark. An LLM wrapper would have to be built. Instruction-count reward is deterministic and hard to hack |

## 3. Anti-reward-hacking checklist for a B200 harness

Each line names a cheat and the control that blocks it.

1. **Precision downcasting.** The kernel computes in TF32/BF16/FP16 to get "free" speed inside a 1e-2 tolerance. Controls: a TF32-enabled baseline (KernelBench-Verified); per-dtype tolerances; an fp64 reference ([Correctness Illusion](https://arxiv.org/pdf/2606.20128)); ill-conditioned or large-magnitude adversarial inputs **[my recommendation, not from a benchmark]**.
2. **Output caching or memoization across timed calls.** Controls: fresh random inputs on every trial, checking output on every timed call, and an L2 flush (SOL-ExecBench). I found no published benchmark that names caching detection explicitly, so this is a gap to cover yourself.
3. **Stream and timing exploits** ([KernelBench v0.1](https://scalingintelligence.stanford.edu/blogs/kernelbenchv01), [CUDA-L1](https://arxiv.org/pdf/2507.14111)). Controls: device-wide sync before stopping the timer; a static scan for stream creation and timer monkeypatching; physics-floor rejection (KernelGuard, SOL bounds).
4. **Delegation and dead code.** The kernel calls torch/cuBLAS, or never launches. Controls: a static scan plus profiler-confirmed custom-kernel launches (KernelGYM, TritonRL).
5. **Hardcoded shapes or values, and identity/no-op tricks.** Controls: a hidden test set over several distributions and held-out shapes (KernelBench-Verified, robust-kbench); output-range and standard-deviation checks.
6. **Memory blow-up.** Control: report peak memory alongside speed (KernelBench-Verified).
7. **Isolation.**
   - A separate subprocess per candidate (SOL-ExecBench, KernelGYM), pinned with `CUDA_VISIBLE_DEVICES`, with a timeout, no network, and the reference outputs kept out of the candidate's process.
   - Clock locking needs privileged access to `nvidia-smi` **[prior knowledge]**, so run timing in a separate privileged context.
   - B200 (SM100) needs CUDA ≥12.8 and a PyTorch built for sm_100 **[prior knowledge, UNVERIFIED for your stack]**.

## Auditor verification queue
1. The LICENSE files for KernelBench, robust-kbench, SOL-ExecBench, TritonBench, BackendBench, KernelGYM, FeatureBench, Commit0, SWE-Gym, SWE-smith, MultiPL-E and DebugBench, and the ComputeEval license conflict.
2. KernelBench's atol/rtol in `src/eval.py`.
3. The exact checks in SOL-ExecBench's static analysis and in FlashInfer-Bench's anti-hacking layer.
4. The robust-kbench numbers taken from summaries (3.13×→1.49×, verifier accuracies).
5. Qwen2.5-Coder-1.5B-Instruct scores on EvalPlus and BigCodeBench, from the official leaderboards.
6. Whether any published 1.5B results exist on KernelBench, TritonBench or ComputeEval. I found none.
7. Whether the kernelguard PyPI package is the paper's code, and LARK's publication status.

### Sources
- [KernelBench paper](https://arxiv.org/pdf/2502.10517) · [KernelBench repo](https://github.com/scalingintelligence/kernelbench) · [KernelBench v0.1 blog](https://scalingintelligence.stanford.edu/blogs/kernelbenchv01)
- [KernelBench-Verified](https://arxiv.org/pdf/2607.16241) · [alphaXiv summary](https://www.alphaxiv.org/abs/2607.16241)
- [robust-kbench paper](https://arxiv.org/pdf/2509.14279) · [Sakana project page](https://sakana.ai/ai-cuda-engineer/) · [alphaXiv overview](https://www.alphaxiv.org/overview/2509.14279) · [TechCrunch](https://techcrunch.com/?p=2969225)
- [SOL-ExecBench](https://arxiv.org/abs/2603.19173) · [MSR page](https://www.microsoft.com/en-us/research/?p=1167441) · [NVIDIA benchmarks](https://research.nvidia.com/benchmarks.md) · [Stanford MAST](https://mast.stanford.edu/pubs/sol_execbench_speed_of_light_benchmarking_for_real_world_gpu_kernels_against_hardware_limits/) · [NeurIPS poster](https://neurips.cc/virtual/2026/poster/139395)
- [TritonBench](https://arxiv.org/abs/2502.14752) · [RealisticTritonBench](https://arxiv.org/pdf/2608.12004)
- [ComputeEval repo](https://github.com/NVIDIA/compute-eval) · [ComputeEval dataset](https://huggingface.co/datasets/nvidia/compute-eval) · [ComputeEval 2025.2 blog](https://developer.nvidia.com/blog/benchmarking-llms-on-ai-generated-cuda-code-with-computeeval-2025-2/) · [Inspect port](https://ukgovernmentbeis.github.io/inspect_evals/evals/coding/compute_eval)
- [FlashInfer-Bench](https://arxiv.org/pdf/2601.00227) · [BackendBench](https://github.amrom.workers.dev/meta-pytorch/BackendBench) · [TritorX](https://arxiv.org/pdf/2512.10977) · [MultiKernelBench](https://arxiv.org/pdf/2507.17773)
- [Dr. Kernel](https://arxiv.org/pdf/2602.05885) · [KernelGYM](https://www.github.com/hkust-nlp/KernelGYM) · [TritonRL](https://arxiv.org/html/2510.17891v2) · [KernelLLM](https://huggingface.co/facebook/KernelLLM) · [CUDA-L1](https://arxiv.org/pdf/2507.14111)
- [KernelGuard](https://icml.cc/virtual/2026/67922) · [kernelguard on PyPI](https://pypi.org/project/kernelguard/0.2.1/)
- [Volta](https://arxiv.org/pdf/2511.12638) · [ProofWright](https://arxiv.org/pdf/2511.12294) · [LARK](https://arxiv.org/pdf/2611.02028) · [FP verification in Lean/VerCors](https://arxiv.org/pdf/2610.24548) · [Contract-grade verifier](https://arxiv.org/pdf/2608.12700) · [Correctness Illusion](https://arxiv.org/pdf/2606.20128) · [Kernel Contracts](https://arxiv.org/pdf/2604.22032)
- [CuTeGen](https://arxiv.org/pdf/2604.01489) · [µCUTLASS](https://arxiv.org/pdf/2603.29010) · [CS224R report](https://cs224r.stanford.edu/projects/pdfs/224R_Final_Project_Report__2_.pdf)
- [Qwen2.5-Coder report](https://arxiv.org/pdf/2409.12186) · [Qwen2.5-Coder family blog](https://qwenlm.github.io/blog/qwen2.5-coder-family/?id=Qwen2.5-Coder) · [EvalPlus leaderboard](https://evalplus.github.io/leaderboard.html) · [ExecRepoBench](https://arxiv.org/pdf/2412.11990) · [Conv-to-Bench](https://arxiv.org/pdf/2605.26440) · [ark-forge table](https://ark-forge.github.io/genesis/benchmark.html) · [Brewing to Resolution (CRUXEval third-party)](https://arxiv.org/pdf/2606.17648) · [CRUXEval fork](https://github.com/jadohu/cruxeval) · [MultiPL-E](https://github.com/nuprl/MultiPL-E)
- [DebugBench](https://arxiv.org/abs/2401.04621) · [Debugging with open-source LLMs](https://arxiv.org/pdf/2409.03031) · [Commit0](https://arxiv.org/pdf/2412.01769) · [SWE-Gym](https://arxiv.org/abs/2412.21139) · [SWE-smith paper](https://arxiv.org/abs/2504.21798) · [SWE-smith repo](https://github.com/swe-bench/swe-smith) · [FeatureBench](https://arxiv.org/abs/2602.10975) · [FeatBench](https://arxiv.org/html/2509.22237v1) · [CompilerGym](https://arxiv.org/pdf/2109.08267)