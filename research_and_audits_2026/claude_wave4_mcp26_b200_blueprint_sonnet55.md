# Tier 1 + Tier 2 benchmark stack on one B200: engineering blueprint (research only, nothing written or run)

**Evidence tags.** **[V]** means I read it on the primary page or repo in this session. **[S]** means it comes from a search snippet or a secondary source. **[U]** means an estimate or judgment of mine that your auditors should check.

Every [V] came through a fetch tool that summarises pages, so figures could be mis-extracted. Re-check anything load-bearing against the primary page.

Because the Lean 4.34.1 verifier is the trust anchor, I locked the stack to one rule. Each benchmark runs in its own pinned environment (container or Lake workspace). Nothing is shared except the OpenAI-compatible vLLM endpoint and a lockfile receipt.

## 1. Pinned stack

### Serving and deterministic inference

| Component | Pin | Notes |
|---|---|---|
| vLLM | **0.34.0** (2026-11-16) [V] | PyTorch 2.14.0, CUDA 13.0 default, FlashInfer 0.7.3. Docker image `vllm/vllm-openai:v0.34.0`. |
| vLLM fallback | 0.32.0 with `cu129` | This is the last release with CUDA 12.9 wheels. Use it only if the host driver is below R580. Releases from 0.33.0 on ship CUDA 13 only. [V] |
| vLLM 0.35.0 | Not recommended | It was released yesterday (2026-12-08). Its Docker images move to Python 3.14 and CUDA 13.2.1, and it removes several backends. [V] 0.34.0 is my conservative pick. [U] |
| PyTorch | 2.14.0 | The CUDA 13.0.3 and 13.2.1 builds cover sm_100. It bundles Triton 3.8.0. [S] |
| SGLang | **1.0.0** (2026-12-01) [V] | Optional second engine, used only to cross-check determinism. Install it in a separate env. |
| `HF transformers` / custom `F02-REC` | Torch 2.14 env | Run these through HF eager PyTorch. Whether vLLM can serve the `F02-REC` architecture is **[U]**. |

**Driver.** vLLM docs say CUDA 13 releases need R580 or newer. A compatibility mode (`VLLM_ENABLE_CUDA_COMPATIBILITY=1`) covers R535 and R570 on select datacenter GPUs. [V] **Your host's driver version is unknown to me. Run `nvidia-smi` first.**

**Determinism settings.**
- vLLM: set `VLLM_BATCH_INVARIANT=1`. Qwen2.5 is on the validated-model list, and compute capability 8.0 or higher is supported. [V]
  - It is Beta, and the docs give no performance-cost figure. [V]
  - Use greedy decoding (temperature 0) plus a fixed seed.
- SGLang: set `--enable-deterministic-inference`. On SM100 it uses FlashInfer batch-invariant BF16 GEMM with FlashInfer 0.7.4 or newer. [V]
  - Radix cache is unavailable with the FlashInfer backend in this mode. [V]
- `F02-REC` and HF paths: these are standard PyTorch determinism practices from my own knowledge, not from this research. [U]
  - `torch.use_deterministic_algorithms(True)`
  - `CUBLAS_WORKSPACE_CONFIG=:4096:8`
  - TF32 off

**Acceptance test (E2E, repeatable).** Run the same 200 prompts three times at concurrency 1, 8 and 64. All three token-hash digests must be identical. Save the digest file and the image digests as the receipt. This test is **unrun**.

Qwen2.5-1.5B in bf16 is about 3 GB of weights (arithmetic [U]), so it uses a small share of the 183 GB. I suggest `--gpu-memory-utilization 0.2`. [U]

### Orchestration

| Tool | Pin | Notes |
|---|---|---|
| inspect-ai | **0.3.294** (2026-12-02) | 0.3.296 (released 2026-12-08/09) is too fresh. Python ≥3.11. [V] |
| inspect-evals | **0.30.0** (2026-11-23) [V] | Python 3.11 or 3.12 recommended. Of our portfolio, the only extra I saw is `swe-bench`. **Coverage of our other benchmarks is not confirmed, so assume custom Inspect tasks or wrappers.** |
| lm-eval | **0.4.13** (2026-08-31) [V] | Python ≥3.10. Do not use the `[vllm]` extra. Point it at the vLLM server with `local-completions` to avoid dependency coupling. [U] The SGLang extra doesn't exist. [V] |
| EvalPlus | v0.3.1 [V] | This is stale (Oct 2024). It runs in the `ganler/evalplus` image. MBPP+ has 378 tasks. [V] |
| LiveCodeBench | `release_v6` (1055 problems) | Python 3.11 via `uv`. The README says nothing about sandboxing, so wrap it in a no-network container. [V][U] A newer release may exist. **[U]** |

Inspect sandbox settings:
- `max_sandboxes` defaults to **2× processors, which is 60 on 30 vCPU**. Set it explicitly (about 12). [V]
- Auto-generated Compose uses `network_mode: none`. A custom Compose file silently drops that, so re-add it. [V]

### Lean 4.34.1 verifier

- **Lean 4.34.1** (2026-09-24) fixes three runtime bugs. Two could allow use-after-free or undefined behaviour in the **official kernel**, "extendable into a proof of False". nanoda is unaffected. [V] So use 4.34.1, not 4.34.0, on the checker host.
- **Comparator:**
  - The standalone repo was archived on 2026-10-20. It has tags up to v4.35.0, and **no `v4.34.1` tag** (v4.34.0 is d03acab). [V]
  - From Lean 4.35.0 it lives in core as `lake comparator` and `lake check`. [V]
  - So pin Comparator at **v4.34.0** and build it with a 4.34.1 toolchain override. Whether that works is **[U]**: oleans are version-sensitive and I did not test it.
  - Plan B: move only the verifier host to Lean ≥4.35. This gives up your 4.34.1 requirement.
- **landrun:** v0.2.0 is the latest tag. [V] Comparator's README says to build from `main`. lean-eval says pin a commit, because tags through v0.1.15 lack fixes comparator needs. [S]
  - Needs Linux ≥5.13 with Landlock. [V]
  - Wrap runs in `systemd-run --property=RestrictAddressFamilies=~AF_UNIX`, per the Comparator README. [V]
  - Unverified: whether Docker's default seccomp profile allows Landlock. Run the verifier on the host or with a relaxed profile. [U]
- **nanoda_lib:** master at v0.4.17 (2026-09-15). [S]
  - lean-action uses its `debug` branch for recent kernel changes. [S]
  - It rejects lean4export files outside format [3.1.0, 3.2.0). This comes from a fork README. [S]
  - `nat_extension` and `string_extension` default to off. [S]
  - **Unverified:** whether old-toolchain exports (4.7–4.16) fall inside the accepted format range.
- **lean4export:** it is also archived, with no published releases. Build the commit matching each toolchain. [V]
- Newer lean-eval configs use **bubblewrap 0.12.0**, not landrun. That only applies from Lean 4.35 on. [V]

### Defensive security and SWE

| Benchmark | Harness | Key facts |
|---|---|---|
| CWEval | `co1lin/cweval` Docker | Python 3.10, Go 1.23.3. The README example uses `--net host` and `--num_proc 20`. [V] Task count is only a search snippet: 119 tasks, 31 CWEs, 5 languages. [S] |
| SecCodePLT | `ucsb-mlsec/SecCodePLT` | Python 3.11. Run `executor_docker.server` on port 8666. The README lists `OPENAI_API_KEY` as required. [V] Whether our offline path avoids it is **[U]**. |
| PrimeVul | Data only | Files: `primevul_test_paired.jsonl`, `primevul_test.jsonl` and others. VD-S via `calc_vd_score.py`. About 7k vulnerable and 229k benign functions. Download is from Google Drive. [V] |
| PatchEval-230 | `ghcr.io/patcheval-cve/patcheval-cve:*` | Needs ≥**500 GB** for all images and 16+ cores. Patch-only mode: `run_evaluation.py --patch_file … --max_workers 4`, 600 s timeout per patch. [V] The bundled `fix.patch` may fail its own PoC. [V] |
| SEC-bench (patch-only) | `hwiwonlee/secb.eval.x86_64.*` | Needs >200 GB and Python ≥3.12. Run `secb.evaluator.eval_instances --type patch`. [V] Instance count not found. **[U]** |
| SWE-bench | `swebench` **5.0.2** (2026-08-18) [V] | Disk by cache level: ~100 GB (env), ~2,000 GB (instance). Keep `max_workers` below min(0.75·CPU, 24). [S] |
| SWT-bench | `logic-star-ai/swt-bench` | Fork of the SWE-bench harness. Recommends 120 GB, 16 GB RAM and 8 cores. [S] Whether it can reuse SWE-bench images is **[U]**. |

### Formal software verification

| Benchmark | Toolchain / facts |
|---|---|
| ProofNet-Verified | **Lean 4.34.0 native**, 367 statements. `verify_compilation.py` defaults to 48 workers; cap it at 12–16 here [U]. Lean-SMT is pinned to commit `2956f29`. A Lean 4.28 snapshot is archived. [V] |
| VERINA | Lean **4.18.0** default, or 4.24.0 via `setup_lean_v424.sh`. Needs a Prefect server; use Postgres, because the README warns against many workers on SQLite. 189 problems. [V][S] |
| miniCodeProps | `cmu-l3/minicodeprops-eval` with a bundled REPL. **Toolchain version not found.** 201 specs. [V][S] |
| miniF2F-v2 | Source context was Lean v4.9.0-rc1 [S]. One mirror has its valid/test split tags reversed [S]. A 2026 audit still flagged defects in v2c [S]. |
| FormalMATH-Lite | 425 problems. Repo is `Sphere-AI-Lab/FormalMATH-Bench`, with REPL commit `adbbfcb`. **Lean/Mathlib version not stated.** [V][S] The README script names are inconsistent. [V] |
| DafnyBench | 782 programs per the README. Another list says 1,326. No Dafny/Z3 version is given. [V][S] |

### Blackwell kernel slot

| Benchmark | Facts |
|---|---|
| KernelBench-Verified | Harness is `facebookresearch/kernel_bench_verified`. [V] Levels are L1=100, L2=97, L3=50, but the paper says "250", and 100+97+50=247. That is **unresolved**. fp32 tolerance 1e-3 (bf16 1e-2). Timing is 3 warmups plus 10 trials, mean. A hidden four-distribution correctness suite is included. All paper runs were on **H200, not B200**. [V] Regenerate baselines on B200. [V] |
| TritonBench | README pins **triton 3.1.0**, torch ≥2.5.1. [V] I believe that Triton predates Blackwell support, but that is my background knowledge, not something I checked. [U] Run it on torch 2.14's bundled Triton 3.8.0. Scores will then differ from published numbers. Problem count: 184 [S]. |
| ComputeEval | Release "2026-2" is the default. Python ≥3.12. Podman mode is recommended and uses a `compute-eval:13.1.0` image. `ncu` profiling needs ≤2 workers. [V] 232 problems [S]. |

**Isolation on a single B200:** run the timing phases with the vLLM server stopped, and no other GPU job running. Correctness-only phases can share the GPU. Clock locking and MIG are not covered by any source I read, so treat them as **[U]**.

## 2. Resource plan (all figures [U] unless tagged)

### Disk

| Item | Estimate | Basis |
|---|---|---|
| Lean workspaces | 40–80 GB | 5.4–11 GB per Mathlib workspace [S], plus ~0.4 GB per toolchain [S]. Likely 5–7 pins. Older Mathlib versions may be smaller. |
| PatchEval | ≤500 GB | README [V] |
| SEC-bench | >200 GB | README [V] |
| SWE-bench plus SWT-bench | 100–220 GB | SWE-bench docs [S]; overlap unknown |
| Other images and datasets | ~50 GB | Guess |
| **Total** | **≈0.9–1.1 TB free** | Sum of the rows above |

I don't know the host's disk size. If it is smaller, pull, evaluate and prune PatchEval and SEC-bench sequentially. Whether PatchEval's downloader supports subsets is unverified.

First pulls of the large image sets are bandwidth-bound. At line rate, 500 GB over 1 Gbps takes about 1.1 hours (arithmetic only).

### CPU and RAM (30 vCPU, 167 GB)

Keep **≤28 vCPU in flight** and use one global semaphore.

| Job | Workers |
|---|---|
| vLLM server | 2 vCPU |
| Lean REPL / `lake env lean` | 12–16 |
| SWE-bench / SWT-bench | 8 |
| PatchEval / SEC-bench | 4 each (PatchEval's README example is 4 [V]) |
| CWEval | 8 |

Per-worker RAM figures are unmeasured. Calibrate them in a pilot.

### Lean shim for older benchmarks (4.7–4.16 and others)

Do not port. Isolate instead.

1. Give each benchmark its own Lake workspace with its own `lean-toolchain` and `lake-manifest`. Install toolchains side by side with elan.
   - Examples from my findings: ProofNet# is compatible with Lean 4.7.0 to 4.16.0-rc2 [S], and VERINA uses 4.18 or 4.24.
   - Set `MATHLIB_NO_CACHE_ON_UPDATE=1` so `lake update` doesn't fetch a cache per workspace. [S]
2. Put one thin runner in front of all of them, keyed on `(toolchain, mathlib_rev, repl_rev)`.
3. Verify in this order of preference:
   - a version-matched Comparator build, if a tag exists for that version (**[U]**; I only saw tags v4.33.0 and later);
   - otherwise the native `lake env lean`, an axiom allowlist, and a version-matched lean4export piped into nanoda.
4. Don't use Kimina's default Lean v4.26.0 for anything else. [S]
5. ProofNet-Verified is the only benchmark here native to ~4.34. That includes the 4.34.1 verifier.

### Wall-clock per checkpoint (no source gives these)

The formula is Σ(tasks × samples × avg seconds ÷ workers). Calibrate with a ~5% pilot slice per benchmark. My rough guesses:

| Phase | Guess |
|---|---|
| Generation (all prompt-style benchmarks, 1.5B model on B200) | ≈0.5–1.5 h |
| Lean checking | ≈1–6 h, driven by samples per problem |
| Docker harnesses (SWE-bench/SWT-bench, PatchEval, SEC-bench, CWEval) | ≈2–6 h |
| Kernel phases | ≈1–2 h |

The first run per checkpoint is also dominated by image pulls and the Mathlib cache. FlashInfer kernels compile for several minutes on first start unless you run `vllm download-kernels`. [V]

## Blocked on me

- Host driver version (R580+ needed for vLLM 0.34 CUDA 13). Decides between 0.34.0 and the 0.32.0 `cu129` fallback.
- Free disk and Linux kernel version (≥5.13, Landlock). Also whether the verifier may run outside Docker.
- Is Plan B (verifier host on Lean ≥4.35, in-core `lake comparator`) acceptable if Comparator v4.34.0 won't build under 4.34.1?
- Network policy for first pulls of GHCR and Docker Hub images.

## Changed

Nothing. This was read-only: no files edited and no GPU jobs run.

## Found

| Finding | Tag |
|---|---|
| vLLM ≥0.33 is CUDA-13-only | [V] |
| Comparator is archived, with no 4.34.1 tag | [V] |
| Lean 4.34.1 fixes official-kernel UB that nanoda doesn't have | [V] |
| TritonBench pins triton 3.1.0 against a B200 | [V] pin; Blackwell support claim [U] |
| KernelBench-Verified counts don't add up (247 vs 250) | [V] |
| KernelBench-Verified results come from H200, not B200 | [V] |
| DafnyBench size conflict (782 vs 1,326) | [S] |
| SecCodePLT README lists `OPENAI_API_KEY` as required | [V] |
| CWEval README example uses `--net host` | [V] |
| Inspect's default `max_sandboxes` is 60 on this host | [V] |
| `inspect_evals` coverage of our portfolio: only `swe-bench` confirmed | [V] |
| miniCodeProps and FormalMATH-Lite Lean versions not found | gap |
| SEC-bench instance count not found | gap |
| Docker image sizes for vLLM, CWEval and ComputeEval not found | gap |

## Sources

- [vLLM PyPI](https://pypi.org/project/vllm/)
- [vLLM GPU install docs](https://docs.vllm.ai/en/latest/getting_started/installation/gpu/)
- [vLLM v0.34.0 release](https://github.com/vllm-project/vllm/releases/tag/v0.34.0)
- [vLLM v0.35.0 release](https://github.com/vllm-project/vllm/releases/tag/v0.35.0)
- [vLLM batch invariance](https://docs.vllm.ai/en/latest/features/batch_invariance/)
- [SGLang PyPI](https://pypi.org/project/sglang/)
- [SGLang deterministic inference](https://docs.sglang.io/advanced_features/deterministic_inference.html)
- [PyTorch 2.14 release blog](https://pytorch.org/blog/pytorch-2-14-release-blog/)
- [inspect-ai PyPI](https://pypi.org/project/inspect-ai/)
- [inspect-evals PyPI](https://pypi.org/project/inspect-evals/)
- [Inspect sandboxing](https://inspect.aisi.org.uk/sandboxing.html)
- [lm-eval PyPI](https://pypi.org/project/lm-eval/)
- [EvalPlus](https://github.com/evalplus/evalplus)
- [LiveCodeBench](https://github.com/LiveCodeBench/LiveCodeBench)
- [Lean 4.34.1 release notes](https://lean-lang.org/doc/reference/latest/releases/v4.34.1/)
- [Comparator](https://github.com/leanprover/comparator)
- [Comparator tags](https://github.com/leanprover/comparator/tags)
- [lean4export](https://github.com/leanprover/lean4export)
- [landrun](https://github.com/Zouuup/landrun)
- [landrun releases](https://github.com/Zouuup/landrun/releases)
- [lean-eval](https://reservoir.lean-lang.org/@leanprover/lean-eval)
- [nanoda_lib search results](https://github.com/ammkrn/nanoda_lib)
- [ProofNet-Verified](https://github.com/marcusm117/ProofNet-Verified)
- [ProofNet# paper](https://arxiv.org/pdf/2406.07222)
- [VERINA repo](https://github.com/sunblaze-ucb/VERINA)
- [VERINA paper](https://arxiv.org/html/2505.23135v1)
- [miniCodeProps eval](https://github.com/cmu-l3/minicodeprops-eval)
- [FormalMATH-Bench](https://github.com/Sphere-AI-Lab/FormalMATH-Bench)
- [miniF2F-v2 paper](https://arxiv.org/pdf/2511.03108)
- [Lean benchmark defects audit](https://arxiv.org/html/2606.29493v1)
- [DafnyBench](https://github.com/sun-wendy/DafnyBench)
- [Mathlib `.lake` disk-size notes](https://github.com/leanprover-community/mathlib4/wiki/Project-setup:-globally-shared-mathlib-installation)
- [CWEval](https://github.com/Co1lin/CWEval)
- [SecCodePLT](https://github.com/ucsb-mlsec/SecCodePLT)
- [PrimeVul](https://github.com/DLVulDet/PrimeVul)
- [PatchEval](https://github.com/bytedance/PatchEval)
- [SEC-bench](https://github.com/SEC-bench/SEC-bench)
- [SWE-bench Docker setup](https://www.swebench.com/SWE-bench/guides/docker_setup/)
- [swebench PyPI](https://pypi.org/project/swebench/)
- [SWT-bench](https://github.com/logic-star-ai/swt-bench)
- [KernelBench-Verified paper](https://arxiv.org/html/2607.16241)
- [KernelBench-Verified harness](https://github.com/facebookresearch/kernel_bench_verified)
- [KernelBench](https://github.com/ScalingIntelligence/KernelBench)
- [TritonBench](https://github.com/thunlp/TritonBench)
- [ComputeEval](https://github.com/NVIDIA/compute-eval)
- [SOL-ExecBench comparison table](https://arxiv.org/html/2603.19173v1)