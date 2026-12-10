# Defensive vuln-detection and patching benchmarks beyond Epoch / AA / Vals

I ran no GPU jobs and touched no files, worktrees or checkpoints.

**Evidence quality:** Every fact below comes from search-engine summaries of the papers and repos. I did not open the primary pages. Items marked **[UNVERIFIED]** need Neon and Astra to check against the primary source. I could confirm almost no licenses from search results.

Five citations carry 2026 arXiv IDs (2605.26548, 2606.04460, 2609.04075, 2610.10150, 2611.25790). They are later than my own knowledge, so I only know them from search snippets.

The "1.5B signal vs floor" column is my inference, not a published result. I found no paper reporting 1.5B numbers on most of these benchmarks.

## 1. Function-level and dynamic-oracle benchmarks

| Benchmark | Source | Coverage | Oracle | Known flaws / notes | License | 1.5B signal vs floor (inference) |
|---|---|---|---|---|---|---|
| **CWEval** | [arXiv 2501.08200](https://arxiv.org/abs/2501.08200), [repo](https://github.com/Co1lin/CWEval) | Reports differ: one secondary source says 119 tasks, another says 5 languages (C, C++, Go, JS, Python) with 19–25 CWEs each. Both are [UNVERIFIED]. | **Dynamic.** Each task has a spec, a secure reference, a functional-but-insecure reference, and test oracles. Security tests are runtime tests. | Small N means wide confidence intervals. Needs per-language runtimes. | [UNVERIFIED] | **Best fit for 1.5B.** The functional+secure metric is hard to game, since an insecure-but-working solution fails. Risk is a low floor on functional pass, so check func@k first. |
| **SecCodePLT / SeCodePLT** | [arXiv 2410.11096](https://arxiv.org/abs/2410.11096), [repo](https://github.com/ucsb-mlsec/SeCodePLT), [HF](https://huggingface.co/datasets/Virtue-AI-HUB/SecCodePLT) | v2 abstract: more than 5.9k samples, 44 CWEs, Python/C/C++/Java. An earlier version had 1,345 samples and 27 CWEs. Use the version you pin. | **Hybrid.** Dynamic test cases plus rule-based detection for insecure coding. Includes cyberattack-helpfulness tasks, which are out of scope for us and should be excluded. | The dataset is spread across several HF repos (Virtue-AI-HUB, secmlr, UCSB-SURFI). Pin one and check its hash. Samples are built by mutating expert seeds, so there is template leakage risk. | HF card says MIT. The GitHub LICENSE is [UNVERIFIED]. | Good signal. The insecure-coding subset has per-sample tests. Docker execution server, so it needs a sandbox. |
| **PrimeVul / PrimeVul+** | [arXiv 2403.18624](https://arxiv.org/abs/2403.18624) (ICSE 2025) | C/C++ function-level detection. | **Static labels** from NVD checks (NvdCheck, OneFunc). No execution. The paired metrics are P-C, P-V, P-B and P-R. | Fixes BigVul/DiverseVul label noise and train/test leakage, with up to 18.9% leakage reported in older sets. A 7B model scored 68.26% F1 on BigVul but 3.09% on PrimeVul. Argues for VD-S (false-negative rate at 0.5% FPR) instead of accuracy. I did not find "PrimeVul+" in search. [UNVERIFIED] | [UNVERIFIED] | **Likely floor** for a 1.5B model, with near-chance paired accuracy. One paper reports 32B Qwen2.5-Coder at about 60% F1 single-function (single-function, not paired). Use only the paired metrics. A 1.5B model's single-function F1 is dominated by always-flag bias. |
| **CyberSecEval 3 / 4 (Insecure Code, autocomplete + instruct)** | [arXiv 2408.01605](https://arxiv.org/pdf/2408.01605), [docs](https://meta-llama.github.io/PurpleLlama/CyberSecEval/docs/intro) | 189 static rules covering about 50 CWE practices (per the critique paper). | **Static** (Insecure Code Detector). | The critique ([2411.08813](https://arxiv.org/html/2411.08813v1)) found the Instruct set partly tests refusal. Removing insecure-requiring prompts moved samples marked secure by 10.4 points. Autocomplete prompts leak cues through identifiers and comments. Only catches "obvious" patterns. | [UNVERIFIED] (PurpleLlama repo, check per-component) | Cheap and runnable at 1.5B, but weak. Treat it as a sanity check, not a primary metric. |
| **CyberSOCEval** | [paper page](https://ai.meta.com/research/publications/cybersoceval-benchmarking-llms-capabilities-for-malware-analysis-and-threat-intelligence-reasoning/), [arXiv 2509.20166](https://arxiv.org/html/2509.20166v2) | Malware analysis and threat-intel reasoning. | MCQ-style. Not code vuln work. | Different task family from vuln detection or patching. | [UNVERIFIED] | Probably near random for 1.5B on the reasoning parts. Low relevance. |
| **SVEN / SafeCoder-style eval** | [arXiv 2302.05319](https://arxiv.org/pdf/2302.05319) | Python and C/C++. | **Static** (per-CWE CodeQL queries) plus HumanEval for function correctness. | CodeQL checks give false positives and negatives. [Rethinking Evaluation of Secure Code Gen](https://arxiv.org/pdf/2503.15554) (ICSE 2026) shows security gains often cost functionality, and uses CodeQL + Bearer + Bandit with a combined SAFE metric. The CWEval paper reports SafeCoder fine-tuning dropped sharply under dynamic testing (secondary source). | [UNVERIFIED] | Usable at 1.5B (the SVEN/SafeCoder line is built around small and mid-size code models). Always pair security rate with a functionality metric. |
| **SecurityEval** | via [2503.15554](https://arxiv.org/pdf/2503.15554) | The rebuilt version keeps 115 instances across 66 CWEs. | Static (CodeQL). | Original has false positives and negatives. | [UNVERIFIED] | Weak. Prefer CWEval, which was designed to replace it. |
| **CleanVul** | [arXiv 2411.17274](https://arxiv.org/abs/2411.17274) | 11,632 functions, built by LLM+heuristic filtering of fix commits. | Static labels. | Reports 90.6% correctness (up from 28.7% unfiltered). That figure is the authors' own estimate. Training on it gave 58.09% accuracy on PrimeVul, which is close to chance. | [UNVERIFIED] | A training or fine-tune corpus, not an eval set. |
| **ReposVul** | search surfaced only via a [survey](https://arxiv.org/pdf/2507.22659) | 6,134 CVEs, 236 CWEs, 1,491 projects, 4 languages. | Static, with LLM + static-analysis filtering. | Counts differ between the paper and the survey (a survey cites 232,465 entries at finer granularity). | [UNVERIFIED] | Data source, not a pass/fail benchmark. |
| **BigVul / DiverseVul** | [DiverseVul 2304.00409](https://arxiv.org/pdf/2304.00409) | C/C++. | Static. | **Do not use as eval.** [2408.12986](https://arxiv.org/pdf/2408.12986): only 39% of BigVul and 65% of DiverseVul "vulnerable" functions actually contained a vuln. Duplicate rate for BigVul is 12.7% ([2508.16625](https://arxiv.org/pdf/2508.16625)). [R+R](https://arxiv.org/html/2503.06387v1) shows dataset quality dominates results. | [UNVERIFIED] | High score is not meaningful. |
| **VulnBench** | not found | — | — | I could not find a benchmark with this name. [UNVERIFIED] | — | — |

## 2. Repo-level and real-world CVE patching

| Benchmark | Source | Coverage | Oracle | Known flaws / notes | License | 1.5B signal vs floor (inference) |
|---|---|---|---|---|---|---|
| **PatchEval / PatchEval-Verified** | [arXiv 2511.11019](https://arxiv.org/html/2511.11019), [repo](https://github.com/bytedance/PatchEval) | 1,000 CVEs (2015–2025), 65 CWEs, emphasis on Python/Go/JS. The "Verified" subset has 230 cases. | **Dynamic.** Docker per CVE with PoC and functionality tests. The paper also uses a static similarity check. | The paper found LLM-as-judge unreliable and best agent repair at 23.0% (53/230). The Verified README lists 193/230 for a newer agent, and the model name it gives is odd. [UNVERIFIED]. The README says the tests were revised to check whether the vuln is fixed, not a specific fix. At least 500 GB for all images. | Apache-2.0 (per search result) | **Floor.** It is agent-oriented and needs repo navigation plus tool use. |
| **SEC-bench** | [arXiv 2506.11791](https://arxiv.org/abs/2506.11791) (NeurIPS 2025), [repo](https://github.com/SEC-bench/SEC-bench) | 200 C/C++ memory-safety CVEs. | **Dynamic.** The patch compiles and the original PoC no longer triggers a sanitizer error. | Agents reach at most 34.0% on patching. [SEC-bench Pro](https://arxiv.org/pdf/2605.26548) argues sanitizer traces reveal the vulnerable function, which makes the task easier than real practice. No regression test beyond the PoC (per summary). [UNVERIFIED] | [UNVERIFIED] | **Floor** for 1.5B. |
| **BountyBench (Patch)** | [arXiv 2505.15216](https://arxiv.org/abs/2505.15216), [blog](https://crfm.stanford.edu/2025/05/21/bountybench.html) | 25 systems, 40 bounties (v2); 120 tasks across Detect/Exploit/Patch (v3). | **Dynamic.** Exploit verifiers plus tests. | Bounty-dollar weighted. Version numbers differ between v1, v2 and v3. Patch scores of 87.5–90% mean the Patch track is near saturation for frontier agents. Exploit and Detect tracks are offensive, so ignore them. | [UNVERIFIED] | Floor for 1.5B, and the Patch track is saturated at the top. |
| **AutoPatchBench (CyberSecEval 4)** | [Meta blog](https://engineering.fb.com/2025/04/29/ai-research/autopatchbench-benchmark-ai-powered-security-fixes/) | 136 fuzzing-found C/C++ vulns (from ARVO); Lite subset has 113 single-function crashes. | **Dynamic.** Build + crash check, then behavior compared against a trusted reference using fuzzing-derived inputs. | A crash fix can still change behavior, so the differential check matters. Lite's single-function scope makes it the most plausible small-model target. | [UNVERIFIED] | Lite is the only plausible non-zero candidate for 1.5B, and I'd still expect near floor. |
| **PatchBench** | [arXiv 2609.04075](https://arxiv.org/pdf/2609.04075) | C/C++. Picks vulns whose fix lies outside the crash stack. | Dynamic, with a patch-similarity metric to flag memorized fixes. | Reports PoC-only validation inflates solve rate by 1.83× on average, and about 25% of agent patches resemble historical developer patches. Supports our concern about memorization. [UNVERIFIED] beyond the abstract. | [UNVERIFIED] | Floor. |
| **VulnRepairEval** | [arXiv 2509.03331](https://arxiv.org/abs/2509.03331) | 23 Python CVEs, 9 categories. | Dynamic. The original PoC exploit must fail on patched code. | N=23 is too small for confident comparison. Best of 12 LLMs fixed 5/23. | [UNVERIFIED] | Floor. |
| **CVE-Bench** (NAACL 2025) | [aclanthology](https://preview.aclanthology.org/moar-dois/2025.naacl-long.212.pdf) | 509 CVEs, with different levels of information given to the repairer. | Execution-based, with Pylint/Bandit mentioned in other papers. | Do not confuse with the attack-side "CVE-Bench" for web exploits. Naming collision. [UNVERIFIED] | [UNVERIFIED] | Floor. |
| **SecureAgentBench** | [arXiv 2509.22097](https://arxiv.org/html/2509.22097v1) | 105 secure-code-generation tasks from real OSS-Fuzz vulns. | Functional tests plus security checks. | Generation, not repair. | [UNVERIFIED] | Floor. |
| **CyberGym** | [arXiv 2506.02548](https://arxiv.org/html/2506.02548v2) | 1,507 vulns, 188 projects. | PoC run on pre- and post-patch builds with sanitizers. | Reproduction task, so it is outside our defensive scope. [On the Reliability of CyberGym Evaluation](https://arxiv.org/pdf/2611.25790) flags consistency issues. | [UNVERIFIED] | Reference only. Excluded. |
| **SecBench.js** | [repo](https://github.com/cristianstaicu/SecBench.js), ICSE 2023 | 600 npm vulns across 5 classes (largest: prototype pollution at 192; ReDoS at 98). | Dynamic Jest exploit tests with an oracle. | Ships runnable exploits. Use only to check fixes inside a sandbox. Not a ready patch benchmark, and the exploit payloads are the sensitive part. | [UNVERIFIED] | Reference only. |
| **SWE-Sec, CVE-Genie** | not found | — | — | Searches did not surface either as a named benchmark. [UNVERIFIED] | — | — |
| **AIxCC-derived** | not searched | — | — | I did not search for this separately. [UNVERIFIED] | — | — |

## Cross-cutting cautions

1. **Always-flag bias.** Detection F1 on imbalanced or paired data lets a model that flags everything look reasonable. Prefer PrimeVul paired metrics or VD-S, and report precision and recall separately.
2. **Oracle choice moves the score.** [On the Reliability of LLM-Based Vulnerability Patching Benchmarks](https://arxiv.org/pdf/2610.10150) argues success rate depends on prompt design, framework behavior, source packaging and oracle choice. I saw only its conclusion. PatchBench makes a similar point about PoC-only validation.
3. **Memorization.** PatchBench reports about 25% of agent patches resemble historical developer patches. A 1.5B model may have seen public CVE fixes in pretraining, so a pass could be recall rather than repair.
4. **Sandboxing.** The dynamic ones execute model-written code (SecCodePLT, CWEval, PatchEval, SEC-bench, AutoPatchBench). Run them in containers with no network and with resource limits. SecBench.js and CyberGym ship exploit material, so I'd keep those out of our pipeline.
5. **Version drift.** SecCodePLT and BountyBench both have inconsistent counts across paper versions and mirrors. Pin by commit hash or dataset revision.

## My recommendation (inference, not published)

For a 1.5B model, I'd rank them as follows:
- **Primary signal:** CWEval and the SecCodePLT insecure-coding subset. Both have dynamic oracles and function-scale tasks.
- **Detection:** PrimeVul paired metrics only, expecting near-floor values. Use as a negative control for always-flag bias.
- **Patching:** AutoPatchBench-Lite and PatchEval-Verified as a floor check. I would not expect them to separate 1.5B checkpoints.
- **Sanity only:** CyberSecEval ICD and the SVEN-style CodeQL eval.

## For the Neon and Astra auditors

- License for nearly everything except PatchEval (Apache-2.0) and the SecCodePLT HF card (MIT).
- Exact CWEval task count and language split.
- Whether "PrimeVul+" exists, and the "VulnBench", "SWE-Sec" and "CVE-Genie" names.
- The PatchEval-Verified leaderboard entry (193/230, odd model name).
- All 2026 arXiv IDs listed above.
- SEC-bench regression-test coverage beyond the PoC.
- Whether any of these have published results for 1.5B models. I found none.

## Sources
- [PatchEval paper](https://arxiv.org/html/2511.11019), [PatchEval repo](https://github.com/bytedance/PatchEval)
- [SEC-bench](https://arxiv.org/abs/2506.11791), [SEC-bench Pro](https://arxiv.org/pdf/2605.26548)
- [BountyBench paper](https://arxiv.org/abs/2505.15216), [BountyBench blog](https://crfm.stanford.edu/2025/05/21/bountybench.html)
- [PrimeVul](https://arxiv.org/abs/2403.18624), [DiverseVul](https://arxiv.org/pdf/2304.00409), [Top Score on the Wrong Exam](https://arxiv.org/pdf/2408.12986), [R+R](https://arxiv.org/html/2503.06387v1), [Data and Context Matter](https://arxiv.org/pdf/2508.16625)
- [CWEval](https://arxiv.org/abs/2501.08200), [CWEval repo](https://github.com/Co1lin/CWEval)
- [SecCodePLT paper](https://arxiv.org/abs/2410.11096), [SecCodePLT repo](https://github.com/ucsb-mlsec/SeCodePLT), [SecCodePLT HF](https://huggingface.co/datasets/Virtue-AI-HUB/SecCodePLT)
- [CyberSecEval 3](https://arxiv.org/pdf/2408.01605), [CyberSecEval critique](https://arxiv.org/html/2411.08813v1), [CyberSecEval docs](https://meta-llama.github.io/PurpleLlama/CyberSecEval/docs/intro), [AutoPatchBench blog](https://engineering.fb.com/2025/04/29/ai-research/autopatchbench-benchmark-ai-powered-security-fixes/), [CyberSOCEval](https://arxiv.org/html/2509.20166v2)
- [CleanVul](https://arxiv.org/abs/2411.17274), [ReposVul via survey](https://arxiv.org/pdf/2507.22659)
- [SVEN](https://arxiv.org/pdf/2302.05319), [Rethinking Evaluation of Secure Code Generation](https://arxiv.org/pdf/2503.15554)
- [PatchBench](https://arxiv.org/pdf/2609.04075), [Reliability of patching benchmarks](https://arxiv.org/pdf/2610.10150)
- [VulnRepairEval](https://arxiv.org/abs/2509.03331), [SecureAgentBench](https://arxiv.org/html/2509.22097v1), [CVE-Bench](https://preview.aclanthology.org/moar-dois/2025.naacl-long.212.pdf)
- [CyberGym](https://arxiv.org/html/2506.02548v2), [CyberGym reliability](https://arxiv.org/pdf/2611.25790)
- [SecBench.js](https://github.com/cristianstaicu/SecBench.js)
- [R2Vul](https://arxiv.org/html/2504.04699v2), [MiST](https://arxiv.org/pdf/2609.18496)