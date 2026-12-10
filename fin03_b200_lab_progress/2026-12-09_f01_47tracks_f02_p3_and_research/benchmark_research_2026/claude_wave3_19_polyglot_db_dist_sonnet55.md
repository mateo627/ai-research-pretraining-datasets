# Wave 3 · Sub #19: multilingual SWE, SQL/data, TLA+/concurrency benchmarks

I ran web searches only and changed no files, started no GPU jobs and touched no worktrees or checkpoints. Licenses were read from raw LICENSE files and dataset cards by a web-fetch sub-agent, so they are second-hand. Everything under "Flags for Neon & Astra" is unverified.

Labels used below:
- **[V]** means a primary page was read, or the claim appears in several search results.
- **[S]** means a search snippet only.
- **[J]** means my own judgment, with no source behind it.

## Short verdict (all [J])

| Tier | Benchmarks | Why |
|---|---|---|
| Best 1.5B–7B signal | MultiPL-E, McEval (generation part), BIRD dev, FullStackBench | Cheap unit-test or execution oracles. Published 7B numbers sit well above zero and below saturation. |
| Usable, with caveats | BigCodeBench-Hard, Aider Polyglot, LiveSQLBench-Lite, SysMoBench early phases | Signal exists, but a floor, saturation or leakage risk is large. |
| Floor risk at this scale | Multi-SWE-bench, SWE-PolyBench, SWE-bench Multilingual, Spider 2.0-Snow/Lite, DABStep Hard, BIRD-Interact, TLA+-Bench, TLC "pass" on real systems, GoBench-style bug repair | A 1.5B–7B model without an agent scaffold will likely score near 0%. |
| Not ready or unsuitable | ConcurBugBench (unreleased), SQL-RewriteBench (new, no results found) | Check again later. |

## 1. Multilingual and polyglot software engineering

| Benchmark | Source | Oracle | License | Container cost | 1.5B–7B signal vs floor |
|---|---|---|---|---|---|
| **Multi-SWE-bench** (ByteDance Seed) | [arXiv 2504.02605](https://arxiv.org/abs/2504.02605), [repo](https://github.com/multi-swe-bench/multi-swe-bench), [HF](https://huggingface.co/datasets/ByteDance-Seed/Multi-SWE-bench) | Run the repo's tests before and after the patch (FAIL_TO_PASS and PASS_TO_PASS). Covers Java, TS, JS, Go, Rust, C, C++. | Repo Apache-2.0 [V]. HF header says `other`, and the card says CC0 plus Bytedance IP rights [V]. Underlying projects keep their own licenses [V]. | Heavy: per-instance Docker build and test across 7 toolchains [J]. | **High floor risk.** The paper says average non-Python success is below 10% for LLMs [V, via search]. I found no 7B number. |
| **SWE-PolyBench** (Amazon) | [arXiv 2504.08703](https://arxiv.org/abs/2504.08703), [GitHub](https://github.com/amazon-science/SWE-PolyBench), [HF](https://huggingface.co/datasets/AmazonScience/SWE-PolyBench) | Test execution, plus file-level and CST-node retrieval metrics. | MIT [V]. | Heavy: Docker per repo. Uses Java, JS, TS and Python [V]. | Floor risk on pass rate [J]. The localization metrics are a cheaper partial signal for small models [J]. |
| **SWE-bench Multilingual** (300 tasks, 42 repos, 9 languages) | [swebench.com/multilingual](https://www.swebench.com/multilingual), [HF](https://huggingface.co/datasets/SWE-bench/SWE-bench_Multilingual) | SWE-bench harness (unit tests in Docker). | MIT [V]. | Heavy: per-instance Docker images. Quick to run at 300 tasks. | Floor risk. The only small-ish results are fine-tuned agents. SWE-Hero-32B gets 44.1% [S], and a 3B-active MoE fine-tune gets 57.1% [S]. No dense ≤7B number found. |
| **Aider Polyglot** (225 Exercism exercises in C++, Go, Java, JS, Python, Rust) | [aider.chat blog](https://aider.chat/2024/12/21/polyglot.html), [leaderboard](https://aider.chat/docs/leaderboards) | Exercism unit tests, two attempts, with edit-format compliance required. | **Repo declares none** (LICENSE returns 404). It defers to Exercism's open-source licenses [V]. Treat it as unresolved. | Light to moderate: toolchains for 6 languages. | Mixed. The leaderboard has no sub-10B entries as far as I can tell [S]. A third-party run of Qwen3.5-9B got 19.1% on all 225 [S, blog]. Small models fail partly on edit-format errors rather than coding ability [J]. |
| **MultiPL-E** | [arXiv 2208.08227](https://arxiv.org/abs/2208.08227), [GitHub](https://github.com/nuprl/MultiPL-E) | Unit tests from translated HumanEval and MBPP, run in per-language containers. | **Conflict.** GitHub says BSD-3 with a clause banning use as ML training data [V]. HF says MIT [V]. | Light (container per language). | **Best fit for this scale.** Qwen2.5-Coder-7B-Instruct averages 76.5 across 8 languages, with Python 87.8 and Bash 48.7 [S, from the OpenCoder paper]. Saturating for the upper 7B end, but still informative at 1.5B [J]. |
| **McEval** (40 languages, 16K samples) | [arXiv 2406.07436](https://arxiv.org/abs/2406.07436), [GitHub](https://github.com/MCEVAL/McEval) | Execution tests for generation and completion. Explanation is scored by a model, which I would exclude [J]. | Code MIT, data CC-BY-SA-4.0 [V]. | Moderate: 40 toolchains. | Good for low-resource-language spread [J]. I found no 7B score (see flags). |
| **FullStackBench** (16 languages, about 3K samples) | [arXiv 2412.00535](https://arxiv.org/abs/2412.00535), [GitHub](https://github.com/bytedance/FullStackBench) | Unit tests run in a SandboxFusion Docker server [V]. | Apache-2.0 on repo and HF. README badge also lists data as CC-BY-SA-4.0 [V]. | Moderate: one SandboxFusion service, 23 languages [V]. | Good: a mix of easy and hard tasks [J]. Best published score is o1-preview at 65.62% [S via alphaXiv, unverified]. I found no 7B result. |
| **BigCodeBench-Hard** (148 tasks) | [HF blog](https://huggingface.co/blog/terryyz/bigcodebench-hard), [GitHub](https://github.com/bigcode-project/bigcodebench) | Python unit tests with many library dependencies. | Code Apache-2.0 [V]. The `bigcodebench-hard` HF page showed no license [V]. The repo was archived on 2026-07-20 [V]. | Light to moderate (Docker, many pip libraries). | Python only, so not polyglot. 7B models are probably low but nonzero [J]. I found no 7B Hard number. |

## 2. Databases, SQL and data engineering

| Benchmark | Source | Oracle | License | Cost | 1.5B–7B signal vs floor |
|---|---|---|---|---|---|
| **BIRD** (12,751 pairs, 95 DBs, 33.4 GB) | [arXiv 2305.03111](https://arxiv.org/abs/2305.03111), [site](https://bird-bench.github.io) | Execution accuracy (EX): same result set as gold. VES adds relative execution time [V]. | CC BY-SA 4.0 since April 2024, research use [V]. | Light (SQLite). The 33 GB download is the main cost. | **Strong signal.** Arctic-Text2SQL-R1-7B (Qwen2.5-7B with GRPO) gets 68.9% on dev and 68.5% on test [V, model card]. Dev is public and has known annotation noise, so contamination is possible [J]. |
| **Spider 2.0** (Lite 547 tasks, Snow 547, DBT 68) | [arXiv 2411.07763](https://arxiv.org/abs/2411.07763), [repo](https://github.com/xlang-ai/Spider2) | Result-set match, or dbt project outputs. Snow and BigQuery need live cloud accounts. | Repo MIT [V]. No separate data license stated [V]. | **High.** Snow and BQ need credentials. The repo notes the Snowflake eval account is suspended (dated 2026-08-12) [V]. The SQLite subset (135 tasks) runs locally. | Floor risk. o1-preview solved 17.1% [S]. Arctic-7B gets 15.6% on Spider2.0-DK, which is a different split [V]. Use only the 135 SQLite tasks. |
| **DABStep** | [arXiv 2506.23719](https://arxiv.org/abs/2506.23719), [HF](https://huggingface.co/datasets/adyen/DABstep) | Exact-match answer scorer, with the hidden answer set scored server-side [J]. | CC-BY-4.0 [V]. | Light for data, but agents need a Python sandbox. | **Floor on Hard.** The best model reached only 14.55% on Hard, and Llama 3.2 1B struggled most [S]. The HF page shows 460 tasks, with 450 in the default split and 10 in dev [V]. The v1 validated board is closed, with a v2 coming [S]. Easy tasks (76% best) give a usable signal [S]. |
| **LiveSQLBench / BIRD-Interact** | [GitHub](https://github.com/bird-bench/livesqlbench), [arXiv 2510.05318](https://arxiv.org/abs/2510.05318) | Test cases and gold SQL, **withheld** and sent by email on request [V]. | **Conflict:** repo sidebar says MIT, README badge says CC BY-SA 4.0 [V]. | Moderate: PostgreSQL. Lite is 18 DBs and 270 tasks, of which 180 are SELECT-only and 90 are Management [V]. | The 180 SELECT-only slice is the plausible target for small models [J]. Gold is gated, so it cannot be used for local reward. GPT-5 completes only 8.67% and 17% of BIRD-Interact tasks [S]. |
| **SQL-RewriteBench** (180 instances, 4 pools) | [arXiv 2607.09251](https://arxiv.org/abs/2607.09251) | Checker contract: equivalence is verified first, then speedup is scored (CGOQ). | Unknown. | Moderate (DB engines, plan evidence). | No results found. Treat it as a candidate only. |
| **Other rewrite work** (LITHE, QUITE, E3-Rewrite) | [LITHE](https://arxiv.org/abs/2502.12918), [QUITE](https://arxiv.org/abs/2506.07675), [E3-Rewrite](https://arxiv.org/abs/2508.09023) | Equivalence checks plus latency on TPC-DS, DSB. | Per-paper. | Moderate to high: full TPC-DS data. | These are methods, not a shared benchmark. QUITE reports that strong LLMs make syntax or semantic errors in about 20% of rewrites [S]. |

For rewrite tasks, any latency reward must be gated on result equivalence. Speedup claims are otherwise easy to game [J].

## 3. Concurrency and formal specification

**Correction to the premise.** SpecGen is not a TLA+ benchmark. It generates Java JML specs checked by OpenJML, built on SV-COMP Java plus SpecGenBench (279 of 385 programs verified in the paper) [S, [arXiv 2401.08807](https://arxiv.org/abs/2401.08807)]. I found no repository. I also found nothing named "TLA-Bench". The real TLA+ benchmarks are in the table below.

| Benchmark | Source | Oracle | License | Cost | 1.5B–7B signal vs floor |
|---|---|---|---|---|---|
| **SysMoBench** (Microsoft Research and others) | [arXiv 2509.23130](https://arxiv.org/abs/2509.23130), [GitHub](https://github.com/specula-org/SysMoBench) | Four phases: SANY syntax, TLC runtime, conformance to implementation traces, invariants [V]. | Apache-2.0 [V]. | **Moderate to high.** 11 systems: spin, mutex, rwmutex, ringbuffer, etcd, redisraft, curp, zookeeper, dqueue, locksvc, raftkvs [V]. Needs Java 11+ and Go 1.26+, Maven for zookeeper and redisraft, and Docker for the Asterinas tasks [V]. The harness calls a coding-agent CLI [V]. | Syntax: most LLMs near 100%. Runtime: 30–92%. Invariants: 16% for the weakest model, 81% for Gemini 3.1 [S]. Phase 1 is nearly saturated. Phases 2–4 are probably floor for ≤7B [J]. |
| **NL→TLA+ study (205 specs, "FormaLLM" lineage)** | [arXiv 2606.05792](https://arxiv.org/abs/2606.05792) | SANY plus TLC on TLA+ Foundation specs. | Paper CC BY 4.0 [S]. Data license unknown. | Light: Java, TLC. | The best TLC pass is 8.6% and the best SANY pass is 26.6% across 25 open-weight models [S]. DeepSeek-R1 8B got 14/26 TLC passes under progressive prompting, and the 70B variant got none [S]. Floor-adjacent, but real prompting variance. |
| **TLA+-Bench** | [arXiv 2607.23425](https://arxiv.org/abs/2607.23425) | Exact model-checker oracle with a vacuity check, 1,614 candidate specs from 13 repos [S]. | Unknown. | Light. | Strongest model correct 16%, or 26% with interface names. Open models at most 1% [S]. **Floor.** |
| **ALIAS** | [arXiv 2610.29767](https://arxiv.org/abs/2610.29767) | Memorization study of GitHub-sourced TLA+ specs. | — | — | Raises the concern that the public TLA+ specs were seen in training. Read this before trusting any score. |
| **Other TLA+ work** | [Model-Bench 2604.01851](https://arxiv.org/abs/2604.01851), [TLA-Prover 2606.06133](https://arxiv.org/abs/2606.06133), [TLAPS-Bench 2611.02849](https://arxiv.org/abs/2611.02849), [EQUINOX (NeurIPS 2026)](https://neurips.cc/virtual/2026/172937) | TLC, a bounded-trace-equivalence check, and the TLAPS proof checker. | Unknown. | — | TLA-Prover is the only fine-tuned model I saw: gpt-oss-20b LoRA reaches 9/30 (30%) on a held-out 30-problem set [S]. Model-Bench has 400 Python programs and is the most trainable of the set [S]. |
| **GoBench** (GoReal 82 bugs, GoKer 103 kernels) | [paper](https://ieeexplore.ieee.org/document/9370317), [Go runtime testdata copy](https://tip.golang.org/src/runtime/testdata/testgoroutineleakprofile/goker/README) | Detector or reproduction runs. It is a tool benchmark, not an LLM repair benchmark [J]. | None found [V]. The related [go-concurrency-bugs](https://github.com/system-pclub/go-concurrency-bugs) dataset (171 bugs) also lists no license [V]. | Moderate. | Small and nondeterministic. Use GoKer only, as a held-out detection check. |
| **ConcurBugBench** (Columbia DAPLab) | [page](https://daplab.cs.columbia.edu/benchmarks/concurbugbench/) | Per-bug oracle across discovery, reproduction and repair. | Not stated [V]. | Unreleased, "in progress" (July 2026). Nearly 200 bugs in Go, Rust, C and C++ [V]. | Not usable yet. Re-check later. |
| **DataRaceBench / DRB-ML** | [arXiv 2308.07505](https://arxiv.org/abs/2308.07505), [arXiv 2308.08473](https://arxiv.org/abs/2308.08473) | Labelled race presence, variable names, line numbers. | Unknown. | Light. | LLMs trail traditional tools when variable-pair detail is needed [S]. Small and OpenMP-centric. |
| **CONCUR** | [arXiv 2603.03683](https://arxiv.org/abs/2603.03683) | 43 base Java concurrency problems plus 72 mutants (115 total). Generation, not repair [S]. | Unknown. | Light. | Plausible small-model target, but Java-only. |

I found no LLM Rust deadlock or race-fix benchmark. The sources are bug studies and static detectors (Lockbud, RcChecker, [arXiv 2401.01114](https://arxiv.org/abs/2401.01114)). I also found no LLM-repair benchmark that uses ThreadSanitizer as its oracle.

## Flags for Neon & Astra xhigh auditors (unverified)

1. **Qwen2.5-Coder-7B-Instruct numbers.** A search extraction labelled 83.5 as "BigCodeBench (instruct)". From memory, 88.4 / 84.1 / 83.5 / 71.7 look like HumanEval, HumanEval+, MBPP and MBPP+, so the label is probably wrong. Do not use 83.5 as a BigCodeBench figure.
2. **MultiPL-E 76.5 average** comes from a search snippet of the OpenCoder paper, which has two tables with different headers. Re-read the primary table.
3. **No McEval, BigCodeBench-Hard, FullStackBench or Multi-SWE-bench score for any ≤7B model was found.** Any figure for these in downstream docs needs a primary citation.
4. **MultiPL-E license conflict.** GitHub bans ML-training use, and HF says MIT. Resolve this before putting any of its data in a training mix.
5. **LiveSQLBench license conflict** (MIT vs CC BY-SA 4.0). Its gold SQL and tests are gated by email, so it cannot supply a local reward.
6. **Aider Polyglot and the Go concurrency datasets declare no license of their own.** BigCodeBench-Hard's HF page also showed none.
7. **Multi-SWE-bench sizes disagree.** arXiv v1 says 1,632 instances. The NeurIPS version says 2,132 [S]. Pin a dataset revision.
8. **Spider 2.0-Snow depends on a Snowflake account that the repo says is suspended.** The 632 vs 547+68 task count mismatch is unexplained.
9. **Newer arXiv IDs** (2604–2611.x: TLA+-Bench, ALIAS, TLAPS-Bench, SQL-RewriteBench, Model-Bench, TLA-Prover) and the BigCodeBench repo archival came only from search snippets or sub-agent reports. I could not cross-check them against anything I knew beforehand.
10. **SysMoBench counts differ:** 9 artifacts in one search result, 11 in the README the sub-agent read. FullStackBench's 65.62% top score and the Aider 19.1% figure are third-party and unverified.
11. **My signal and floor ratings, and all container-cost remarks marked [J],** are judgments. No source measured them.
12. **DABStep v1 is closed to new validated entries and v2 is pending.** The "100% Hard" aggregator entry is unvalidated and should be ignored.

Sources:
- [Multi-SWE-bench arXiv](https://arxiv.org/abs/2504.02605)
- [SWE-PolyBench arXiv](https://arxiv.org/abs/2504.08703)
- [SWE-bench Multilingual](https://www.swebench.com/multilingual)
- [Aider polyglot post](https://aider.chat/2024/12/21/polyglot.html)
- [MultiPL-E arXiv](https://arxiv.org/abs/2208.08227)
- [McEval arXiv](https://arxiv.org/abs/2406.07436)
- [FullStackBench arXiv](https://arxiv.org/abs/2412.00535)
- [BigCodeBench-Hard blog](https://huggingface.co/blog/terryyz/bigcodebench-hard)
- [BIRD arXiv](https://arxiv.org/abs/2305.03111)
- [BIRD site](https://bird-bench.github.io)
- [Spider 2.0 arXiv](https://arxiv.org/abs/2411.07763)
- [Spider2 repo](https://github.com/xlang-ai/Spider2)
- [DABStep arXiv](https://arxiv.org/abs/2506.23719)
- [DABStep HF](https://huggingface.co/datasets/adyen/DABstep)
- [LiveSQLBench](https://github.com/bird-bench/livesqlbench)
- [BIRD-Interact arXiv](https://arxiv.org/abs/2510.05318)
- [Arctic-Text2SQL-R1-7B](https://huggingface.co/Snowflake/Arctic-Text2SQL-R1-7B)
- [SQL-RewriteBench arXiv](https://arxiv.org/abs/2607.09251)
- [SysMoBench arXiv](https://arxiv.org/abs/2509.23130)
- [SysMoBench repo](https://github.com/specula-org/SysMoBench)
- [NL→TLA+ study arXiv](https://arxiv.org/abs/2606.05792)
- [TLA+-Bench arXiv](https://arxiv.org/abs/2607.23425)
- [ALIAS arXiv](https://arxiv.org/abs/2610.29767)
- [SpecGen arXiv](https://arxiv.org/abs/2401.08807)
- [ConcurBugBench](https://daplab.cs.columbia.edu/benchmarks/concurbugbench/)
- [go-concurrency-bugs](https://github.com/system-pclub/go-concurrency-bugs)
- [DataRaceBench-ML arXiv](https://arxiv.org/abs/2308.07505)
- [CONCUR arXiv](https://arxiv.org/abs/2603.03683)