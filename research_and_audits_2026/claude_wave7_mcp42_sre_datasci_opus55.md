# Wave 7 · #42 report: SRE/AIOps, Bash, and verifiable data-science benchmarks

**Bottom line:** two benchmarks give `Qwen2.5-1.5B` the strongest verified non-zero signal: **NL2SH-ALFA** for Bash and **DataSciBench** for data science. **DABStep-easy**, **InfiAgent-DABench** and **TableBench-PoT** are the best deterministic numerical-pipeline suites that can run without Docker. None of them has a verified published 1.5B score. On the SRE side, every benchmark that needs no cluster works on recorded telemetry: OpenRCA, RCAEval, ITBench-Lite/AA and Loghub. AIOpsLab, full ITBench and DevOps-Gym all need Kubernetes or Docker. Nothing in the SRE family has published small-model numbers.

I set a higher bar than listing benchmarks: every claim carries a provenance tag so the Neon and Astra auditors can check each one.

**Tags:**
- **[V]** I read the primary page myself (repo README, HF card, arXiv HTML, or leaderboard).
- **[S]** Only a search-engine summary supports it. Treat it as unverified until someone opens the primary source.
- **[U]** Unconfirmed, or my own engineering inference.

No files were edited and nothing was executed.

## 1. SRE / AIOps / systems-ops benchmarks

| Benchmark | Repo / paper | License | Needs cluster/Docker? | Deterministic grading | Small-model data |
|---|---|---|---|---|---|
| **AIOpsLab** (Microsoft) | [microsoft/AIOpsLab](https://github.com/microsoft/AIOpsLab), arXiv [2501.06706](https://arxiv.org/abs/2501.06706) | MIT [V] | **Full cluster.** Kubernetes via kind, remote cluster or Azure VMs, plus Helm; Docker for some fault injectors. No offline or replay mode is documented [V]. | Detection, localization, RCA (system level + fault type) and mitigation. The paper says 48 problems [S]; the repo gives no count [V]. | None found [U] |
| **ITBench** (IBM), full | [itbench-hub/ITBench](https://github.com/itbench-hub/ITBench), arXiv [2502.05352](https://arxiv.org/abs/2502.05352) | Not confirmed [U] | Live Kubernetes scenarios for SRE and CISO [S] | v1 had 94 scenarios: 13.8% SRE, 25.2% CISO, 0% FinOps solved [S] | None found |
| **ITBench-Lite** | HF [`ibm-research/ITBench-Lite`](https://huggingface.co/datasets/ibm-research/ITBench-Lite) | Apache-2.0 [S] | **No cluster.** 35 SRE scenarios exported as offline snapshots (`k8s_events_raw.tsv`, alerts, metrics, OTel logs/traces) plus 15 FinOps [S] | Identify the responsible entity. The evaluation toolkit is **LLM-as-judge** ([ITBench-Evaluations](https://github.com/itbench-hub/ITBench-Evaluations)) [S]. | None |
| **ITBench-AA** (Artificial Analysis + IBM) | [HF blog](https://huggingface.co/blog/ibm-research/itbench-aa), `ArtificialAnalysis/ITBench-AA` | Blog states no license [V]. CC-BY-4.0 per search [S]. | Offline snapshot, shell-only Stirrup harness, sandboxed file system; 59 tasks (40 public, 19 held out) [V] | **Deterministic set scoring** ("average precision at full recall": missing any true root cause scores 0) [V] | Smallest model named is Gemma 4 31B at **37%**. Top score 47% [V]. No ≤7B models. |
| **OpenRCA** (ICLR'25) | [microsoft/OpenRCA](https://github.com/microsoft/OpenRCA) | MIT [V] | **No cluster.** Pre-collected telemetry on Google Drive; needs about 80 GB disk and 32 GB RAM. Docker is only for the RCA-agent's code sandbox [V]. | JSON fields `datetime/component/reason` checked by `main.evaluate` [V]. Exact matching rules not confirmed [U]. | Claude 3.5 + RCA-agent scored **11.34%** on 335 cases [S]. ⚠️ [Issue #23](https://github.com/microsoft/OpenRCA/issues/23): a constant predictor that never reads telemetry scores **7.46%** [S]. |
| **RCAEval** (WWW'25/FSE'26) | [phamquiluan/RCAEval](https://github.com/phamquiluan/RCAEval) | MIT for code and data. Some bundled baselines have no license [V]. | **Fully offline.** 735 cases (RE1/RE2/RE3), 3.4 GB parquet on HF; a BARO run takes under a minute [V] | AC@k / Avg@k ranking metrics [V] | No LLM baselines; an optional agent extra was added Oct 2026 [V] |
| **Loghub-2.0** | [logpai/loghub-2.0](https://github.com/logpai/loghub-2.0), [Zenodo](https://zenodo.org/records/8275861) | CC-BY-4.0 on Zenodo; the GitHub license is custom, research use [S] | Offline: 14 datasets, about 3.5k templates [S] | Parsing metrics GA/PA/FGA/FTA. It has **no anomaly labels** (use the original Loghub HDFS/BGL for those) [S]. | — |
| **OpsEval** | arXiv [2310.07637](https://arxiv.org/abs/2310.07637) | [U] | None. Multiple choice plus QA [S] | Multiple-choice accuracy (about 7.2k questions) [S] | Qwen-14B tier only [S] |
| **DevOps-Gym** (ICLR'26) | [ucsb-mlsec/DevOps-Gym](https://github.com/ucsb-mlsec/DevOps-Gym), arXiv [2601.20882](https://arxiv.org/abs/2601.20882) | MIT per badge, but the LICENSE file wasn't visible [V] | **Docker + Terminal-Bench harness, required.** 704 tasks: build/config 48, monitoring 30, issue resolving 310, test generation 310, end-to-end 14 [V] | `evaluate.sh` per task [V] | None on the README |
| **"SRE-Bench"** | — | — | ⚠️ **Name collision.** The only "SRE-Bench" found is a *reverse-engineering* benchmark (arXiv 2608.11469), since renamed ReverseEngBench [S]. No site-reliability benchmark by that name was found. | — | — |

**Bash / shell benchmarks:**

| Benchmark | Source | License | Runtime | Small-model signal |
|---|---|---|---|---|
| **NL2SH-ALFA / InterCode-ALFA** (NAACL'25) | [arXiv 2502.06858](https://arxiv.org/html/2502.06858), HF `westenfelder/NL2SH-ALFA`, PyPI `icalfa` | **MIT** for benchmark and data [V] | Docker. Model and gold commands run in identical containers and are compared by git-diff of state, MD5 hashes and stdout. The fallback check uses the mxbai-embed model, so grading is partly non-deterministic [V]. | **Best Bash signal at 1.5B [V]:** see section 3 |
| **InterCode-Bash** | arXiv 2306.14898 | [U] | Docker; 224 tasks [S] | — |
| **BashBench** (Redwood, Ctrl-Z) | arXiv [2504.10374](https://arxiv.org/abs/2504.10374) | [U] | Docker; 257 sysadmin tasks graded by Python tests, some needing package downloads [S]. The project site says 100 tasks, which conflicts [S]. | None |
| **ShellBench** | arXiv [2611.32946](https://arxiv.org/abs/2611.32946) | [U] | 100 everyday tasks in messy workspaces (median 188 files); a harness comparison [S]. Not an NL2Bash benchmark. | [U] |

## 2. Verifiable data-science / numerical-pipeline benchmarks

| Benchmark | Source | License | Grading | Runtime dependencies | Contamination |
|---|---|---|---|---|---|
| **DS-1000** (ICML'23) | [xlang-ai/DS-1000](https://github.com/xlang-ai/DS-1000), HF `xlangai/DS-1000` | **CC-BY-SA-4.0** [V] | **Fully deterministic.** `test_execution` plus `test_string` in `code_context`. Per library: Pandas 291, NumPy 220, Matplotlib 155, Sklearn 115, SciPy 106, PyTorch 68, TF 45 [V/S]. | Python 3.10 conda env. The 04/2024 format is 3.4 MB. Each problem should run in **its own process** (TF and Matplotlib keep state). The sandbox must allow file writes for plots [V]. | **High.** Public since 2022 and taken from StackOverflow, though more than half the problems were perturbed [S]. DSCodeBench reports "irregular scaling" for Qwen2.5-Coder [S]. |
| **DABStep** (Adyen + HF) | [arXiv 2506.23719](https://arxiv.org/html/2506.23719v1), HF [`adyen/DABstep`](https://huggingface.co/datasets/adyen/DABstep) | **CC-BY-4.0** [V] | **Deterministic hybrid scorer, no LLM judge** [V]. Numbers get a tolerance, but the paper's text says 1e-4 while its pseudocode uses 1e-2. Lists are sorted. Strings are exact, or Levenshtein ratio > 0.95. The scorer agreed with humans on 75 of 75 samples. Scorer code: `dabstep_benchmark/evaluation/scorer.py` in the Space [V]. | Python kernel with 7 context files: `payments.csv` (~138k rows), `fees.json`, `manual.md` and others [V]. Easily sandboxed. | **Low.** The 450 test answers are hidden. ⚠️ Only **10 dev tasks** come with answers [V], so you can't compute a local reward on the test set; scoring goes through the leaderboard. Tasks come from 95 parameterized core questions [V]. |
| **InfiAgent-DABench** (ICML'24) | [InfiAgent/InfiAgent](https://github.com/InfiAgent/InfiAgent), [site](https://infiagent.github.io/) | Code Apache-2.0. **Data CC BY-NC 4.0** [V]. | Closed-form `@answer_name[value]` checked by regex. The paper runs a **gpt-3.5 reformat step** on every model's output [S]; you can drop it by enforcing the format yourself [U]. | CSV + Python | Validation has 311 questions over 55 CSVs. The test set is private ("to avoid data leakage") [V]. |
| **DataSciBench** | [THUDM/DataSciBench](https://github.com/THUDM/DataSciBench), [arXiv 2502.13897](https://arxiv.org/html/2502.13897) | **Repo license not found** [V]. The paper is CC BY 4.0. | ⚠️ **Not fully deterministic.** Ground truth came from LLM self-consistency plus human checks. GPT-4o-mini wrote the eval code and is the VLM judge [V]. | Needs the bundled MetaGPT / Data Interpreter [V] | 167 of 222 prompts are adapted from BigCodeBench, so contamination is inherited [V] |
| **DSBench** (ICLR'25) | [LiqiangJing/DSBench](https://github.com/LiqiangJing/DSBench) | Code **MIT** [V]. Data is **non-commercial only** [V]. | ⚠️ Data analysis is graded via an **OpenAI-API `compute_answer.py`**, so it uses an LLM judge [V]. | Multi-sheet Excel, images; 466 analysis + 74 modeling tasks [S] | [U] |
| **TableBench** (AAAI'25) | [TableBench/TableBench](https://github.com/TableBench/TableBench), HF `Multilingual-Multimodal-NLP/TableBench` | Code **MIT**, data **Apache-2.0** [V] | EM; EM within ±10% for correlation, trend and statistics questions; ROUGE-L for open-ended analysis (not verifiable); Pass@1 for visualization; `ecr@1` for code that runs [V] | The PoT method executes Python [V] | Public test set of 886 items; metrics were revised on 2025-04-18, so older numbers aren't comparable [V] |

### Can these run under `unshare` + Landlock with no Docker? [U: engineering inference, not tested]

- **Tier A: plain Python, files in and an answer out.**
  - DABStep, InfiAgent-DABench, TableBench-PoT (EM metrics only), and DS-1000.
  - DS-1000 limited to its NumPy, Pandas, SciPy, Sklearn and Matplotlib problems (887 of 1000) avoids the PyTorch and TF footprint.
  - Requirements:
    - one process per problem
    - writable `MPLCONFIGDIR`/tmp
    - `/proc` and `/dev/shm` mounted for any multiprocessing
    - no network, via `unshare -n`. Landlock TCP rules alone would need ABI v4 (kernel ≥6.7).
- **Tier B: read-only telemetry trees plus a shell or Python agent.**
  - OpenRCA, RCAEval, ITBench-Lite/AA, Loghub.
  - OpsEval needs no execution at all.
  - ⚠️ RCAEval case directories are *named after the root cause* [V]. Use its "blind task view" or rename them, or the answer leaks.
- **Tier C: needs filesystem-diff semantics.**
  - NL2SH-ALFA and BashBench.
  - Probably reproducible with an unprivileged userns plus overlayfs (kernel ≥5.11) instead of Docker. This is unverified, and BashBench also needs network access for package installs.
- **Tier D: impossible without containers or clusters.**
  - AIOpsLab, full ITBench, DevOps-Gym, Terminal-Bench.

## 3. Realistic scores from 1.5B to 7B

| Benchmark | ~1.5B | 3–4B | 7B | Tag / source |
|---|---|---|---|---|
| **NL2SH-ALFA** (accuracy: base / constrained decoding / parse / ICL / in-weight learning) | Qwen2.5-Coder-1.5B-Inst: **0.21 / 0.06 / 0.50 / 0.44 / 0.19**; Llama-3.2-1B: 0.12 → 0.37 IWL | Coder-3B: 0.26 / 0.06 / 0.58 / 0.50 / 0.51 | Coder-7B: 0.61 / 0.08 / 0.62 / 0.62 / 0.51; GPT-4o base: 0.74 | [V] [Table 5](https://arxiv.org/html/2502.06858) |
| **DataSciBench** (success rate / final score) | Qwen2.5-Coder-1.5B-Inst: **22.74 / 25.87**; Qwen2-1.5B-Inst: 3.96 / 4.78; DS-Coder-1.3B: 15.50 / 16.39 | — | Qwen2.5-7B-Inst: 43.83 / 45.99; Coder-7B: 45.18 / 47.67 | [V] Table 2 |
| **DABStep** (easy / hard) | Llama-3.2-1B: **1.39 / 0.00**. No Qwen 1.5B number. | Qwen3-4B-Inst: 58.33 / 2.9; Qwen3-4B-DSGym-SFT: 77.78 / **33.07** ⚠️ | Qwen2.5-7B-Inst: **47.22 / 2.38** | [V] [DABStep paper](https://arxiv.org/html/2506.23719v1), [DSGym](https://arxiv.org/html/2601.16344) ⚠️ The DSGym SFT data was *seeded from DABStep*, a leakage risk, and how DSGym scored hidden-answer tasks is unconfirmed [U]. |
| **InfiAgent-DABench** (accuracy by questions) | Qwen2.5-Coder-1.5B Q4 via Ollama: **0.70** one-shot program vs 0.55 agent, on a **40-question subset** | Qwen3-4B: 64.47 (DAEval-Verified) | Qwen2.5-7B-Inst: 43.97 [S, Jupiter]; 50.56 on DAEval-Verified [V] | 1.5B is from an informal [DEV.to post](https://dev.to/protechscacademy/our-data-analyst-agent-lost-to-a-single-prompt-055-vs-070-on-dabench-with-a-15b-model-ohk) [S]. Small n and a wide confidence interval. |
| **TableBench** (overall, TCoT) | None found [U] | Table-R1 on Qwen2.5-3B: 48.90 overall, but that average includes WikiTQ/SQL [S] | Qwen2.5-7B-Inst: **22.14**; Coder-7B: 35.12 (the leaderboard size may be mislabeled 32B) | [V] [leaderboard](https://tablebench.github.io/) |
| **DS-1000** | **No Qwen2.5 1.5B number found** [U]. DS-Coder-1.3B: 16.2 overall. | StarCoder2-3B: 25.0 overall | Qwen2.5-Coder-7B-Inst: **0.005** in DSCodeBench, almost certainly a format or extraction artifact | [S] StarCoder2 Table 11; per-library column mapping unconfirmed |
| **OpenRCA / ITBench-AA / AIOpsLab** | None | None | None. The smallest ITBench-AA model is Gemma-4-31B at 37%. | Expect ≤7B results to sit near OpenRCA's 7.46% constant baseline [U]. That makes it a poor discriminator. |

**Where 1.5B gets strong non-zero signal:**
- **Verified:** NL2SH-ALFA at 0.50 with parsing, and DataSciBench at 22.7% success rate.
- **Likely, not verified:** DABStep-easy, InfiAgent-DABench, and DS-1000 restricted to NumPy/Pandas/SciPy. These are inferred from the 1.3B–7B brackets above.
- **Effectively zero at 1.5B:** DABStep-hard (even 7B scores about 2%) and every SRE RCA suite.

## Flags for the Neon & Astra auditors

1. The DABStep numeric tolerance contradicts itself (1e-4 in text vs 1e-2 in pseudocode) [V]. Read `scorer.py` before using it as a reward.
2. The OpenRCA constant-predictor result (7.46% vs 11.34%) comes from a GitHub issue, not the paper [S].
3. The DSBench Llama3-8B figures conflict: 61 vs 79 solved, against "GPT-3.5 solves 64.21% of Llama's" [S].
4. The ITBench-Lite Apache-2.0 license and ITBench-AA CC-BY-4.0 license are from search summaries only [S].
5. The DataSciBench repo has no visible LICENSE [V], so treat its license as unknown.
6. The InfiAgent question counts vary by paper version (257 / 311 / 603) [S].
7. The TableBench Coder-7B row may actually be a 32B model [V-flagged by the fetch].
8. The BashBench task count conflicts: 257 vs 100 [S].
9. Many sources are dated 2026 (ITBench-AA, ShellBench, DevOps-Gym). I accepted their dates as given.

**Where I looked:** GitHub READMEs and LICENSE files (AIOpsLab, OpenRCA, RCAEval, DS-1000, DSBench, InfiAgent, DataSciBench, TableBench, DevOps-Gym), HF dataset cards and Space trees (DABStep, ITBench-AA blog), arXiv HTML (DABStep, DataSciBench, DSGym, NL2SH-ALFA), the TableBench and InfiAgent leaderboards, and web-search summaries. The OpenRCA PDF and the ALFA PDF wouldn't render here.

## Blocked on me
Nothing.

## Changed
Nothing. This was read-only: no files edited, nothing executed, no GPU use.

## Found
- **NL2SH-ALFA** (MIT) and **DataSciBench** have verified Qwen2.5-Coder-1.5B numbers: 0.21–0.50 and 22.7% success rate respectively.
- **DABStep** has the cleanest deterministic scorer, but only 10 dev answers are public.
- **DS-1000** (CC-BY-SA) is fully deterministic and runs without Docker, but has high contamination risk and no 1.5B Qwen score was found.
- On the SRE side, only the offline-telemetry suites can run without a cluster: OpenRCA, RCAEval, ITBench-Lite/AA and Loghub. None has small-model data, and OpenRCA's trivial baseline of about 7.5% is close to the frontier score.
- There is no site-reliability "SRE-Bench": the name belongs to a reverse-engineering benchmark.

**Sources:** [AIOpsLab](https://github.com/microsoft/AIOpsLab) · [AIOpsLab paper](https://arxiv.org/abs/2501.06706) · [ITBench](https://github.com/itbench-hub/ITBench) · [ITBench paper](https://arxiv.org/abs/2502.05352) · [ITBench-Lite](https://huggingface.co/datasets/ibm-research/ITBench-Lite) · [ITBench-AA](https://huggingface.co/blog/ibm-research/itbench-aa) · [ITBench-Evaluations](https://github.com/itbench-hub/ITBench-Evaluations) · [OpenRCA](https://github.com/microsoft/OpenRCA) · [OpenRCA issue #23](https://github.com/microsoft/OpenRCA/issues/23) · [OpenRCA paper](https://proceedings.iclr.cc/paper_files/paper/2025/file/d29b8d53678015079e1d245c023e49d2-Paper-Conference.pdf) · [RCAEval](https://github.com/phamquiluan/RCAEval) · [Loghub-2.0](https://zenodo.org/records/8275861) · [OpsEval](https://arxiv.org/abs/2310.07637) · [DevOps-Gym](https://github.com/ucsb-mlsec/DevOps-Gym) · [DevOps-Gym paper](https://arxiv.org/abs/2601.20882) · [ReverseEngBench ("SRE-Bench")](https://arxiv.org/abs/2608.11469) · [NL2SH-ALFA paper](https://arxiv.org/html/2502.06858) · [NL2SH-ALFA dataset](https://huggingface.co/datasets/westenfelder/NL2SH-ALFA) · [InterCode-ALFA](https://github.com/westenfelder/InterCode-ALFA) · [Ctrl-Z/BashBench](https://arxiv.org/abs/2504.10374) · [ShellBench](https://arxiv.org/abs/2611.32946) · [DS-1000](https://github.com/xlang-ai/DS-1000) · [StarCoder2](https://arxiv.org/pdf/2402.19173) · [DSCodeBench](https://arxiv.org/pdf/2505.15621) · [DABStep paper](https://arxiv.org/html/2506.23719v1) · [DABStep dataset](https://huggingface.co/datasets/adyen/DABstep) · [DABStep Space](https://huggingface.co/spaces/adyen/DABstep) · [InfiAgent](https://github.com/InfiAgent/InfiAgent) · [InfiAgent site](https://infiagent.github.io/) · [Jupiter](https://arxiv.org/pdf/2509.09245) · [DEV.to 1.5B post](https://dev.to/protechscacademy/our-data-analyst-agent-lost-to-a-single-prompt-055-vs-070-on-dabench-with-a-15b-model-ohk) · [DataSciBench](https://arxiv.org/html/2502.13897) · [DataSciBench repo](https://github.com/THUDM/DataSciBench) · [DSBench](https://github.com/LiqiangJing/DSBench) · [DSBench paper](https://arxiv.org/abs/2409.07703) · [DSGym](https://arxiv.org/html/2601.16344) · [TableBench](https://github.com/TableBench/TableBench) · [TableBench leaderboard](https://tablebench.github.io/) · [Table-R1](https://arxiv.org/html/2505.12415v1)