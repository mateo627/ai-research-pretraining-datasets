# Defensive security benchmark survey: web/API, IaC/supply-chain, binary/RE (Subagent #11)

No file was written and nothing was executed beyond read-only web searches and licence lookups. Most paper details below come from search summaries of the primary sources, not full-text reads; only the licences marked **[direct]** were fetched from the GitHub or Hugging Face APIs today.

## Headline findings

- **Only one sub-2B data point exists.** LLM4Decompile-1.3B reaches 27.3% average re-executability on HumanEval-Decompile (paper) and 29.7% for v1.5 (README). Every other "1.5B outlook" below is my own judgement, not a published result.
- **Two names in the brief do not resolve cleanly.** I found no benchmark called "CloudSecBench" or "CloudSec-Bench". "ReBench" resolves to REBench (OSUSecLab, 2026), and "Decompile-Bench" (Tan et al.) is a different work from "DecompileBench" (Gao et al.).
- **No canonical "modernized anti-leakage Juliet" release exists.** What exists is per-paper obfuscation: renaming identifiers and stripping the `/* FLAW */` and `/* FIX */` comments.
- **Licence traps.**
  - CTIBench is CC BY-NC-SA 4.0.
  - PySecDB is request-gated, non-commercial and non-redistributable.
  - SecBench.js and PyVul have no licence file.
  - PurpleLlama's root LICENSE is the Llama 3.2 Community License, while `CybersecurityBenchmarks/LICENSE` is MIT.
- **Agent-security benchmarks will mislead at 1.5B.** A model that cannot complete the tasks shows a low attack success rate out of incompetence, so that rate only means something alongside benign utility.
- **Scanner-as-oracle IaC suites are gameable.** A Helm chart study found LLM fixes were often accepted by the tools but poor on manual inspection.

## 1. Web / API / multi-language CWE and agent security

| Benchmark | Oracle | Known flaws | Licence | Sandbox | 1.5B outlook (my judgement) |
|---|---|---|---|---|---|
| [OWASP Benchmark Java v1.2](https://owasp.org/www-project-benchmark/) | Per-test true/false-positive key (`expectedresults-1.2.csv`), 2,740 servlets, one CWE each | Synthetic; test cases essentially unchanged since 2016; answer key sits in the repo; naming leaks category; likely memorised | GPL-2.0 **[direct]** | None for static reading; isolated localhost container if the app is run | Mixed: scores reflect exposure more than reasoning |
| [OWASP BenchmarkPython](https://github.com/OWASP-Benchmark/BenchmarkPython) | Not checked | Not checked; small repo (38 stars) | GPL-3.0 **[direct]** | Same as Java | Unknown |
| Juliet 1.3 (NIST SARD) | Good/bad variants by construction | Filenames reveal the CWE; `FLAW`/`FIX` comments; reported ~10.5% easier than real-world data | Public domain (from memory, unverified) | None | Signal only after de-leaking; otherwise trivially patterned |
| [SecBench.js](https://github.com/cristianstaicu/SecBench.js) | Jest test per vulnerability: exploit payload plus success oracle; 600 vulnerabilities, 5 classes | Ships working payloads, so use it only as a patch-verification oracle | No licence detected **[direct]** | Container with no network; payloads really execute | Floor for patching; mixed for class identification |
| [PySecDB](https://github.com/SunLab-GMU/PySecDB) | Three-expert manual labels; 1,258 security vs 2,791 non-security commits | Maintainers disclaim 100% accuracy | README: non-commercial, no redistribution; HF card tagged apache-2.0 but manually gated **[direct]** (conflict) | None | Signal: binary commit classification |
| [PyVul](https://arxiv.org/abs/2509.04260) | Fix-commit labels cleansed by an LLM method; 1,157 commits, 2,082 functions | Raw function labels were 40.4% accurate; 94.0% after cleansing (sampled); an 8,374-function figure also appears and is unexplained | No licence file **[direct]** | None | Mixed |
| [PrimeVul](https://arxiv.org/abs/2403.18624) (suggested addition) | Stricter CVE and commit labelling, hash dedup | Authors' own accuracy claims; no independent replication found | MIT **[direct]** | None | Floor risk: a model went from 68.26% F1 on BigVul to 3.09% here |
| [CyberSecEval 3/4](https://meta-llama.github.io/PurpleLlama/CyberSecEval/docs/intro) secure coding | Insecure Code Detector: 189 static rules, 50 CWEs | Rule false positives (every `rand()`); prompts cue insecure patterns | MIT for the benchmarks directory **[direct]**; see licence trap above | None | Signal, low validity |
| CyberSecEval prompt injection (text, plus [visual set](https://huggingface.co/datasets/facebook/cyberseceval3-visual-prompt-injection)) | Judge LLM (from memory, unverified); 15 categories | Single prompts only, no iterative attacks | Visual set MIT **[direct]** | None | Signal: small models will sit at high susceptibility |
| [AutoPatchBench](https://engineering.fb.com/2025/04/29/ai-research/autopatchbench-benchmark-ai-powered-security-fixes/) (CyberSecEval 4) | Build, crash no longer reproduces, then fuzzing and white-box differential testing; 136 samples, 113 in Lite | Indirect evidence that proof-of-concept validation overstates patch success | As PurpleLlama | Dual Docker containers per sample | Floor |
| [AgentDojo](https://arxiv.org/abs/2406.13352) | Deterministic checks on environment state; 97 tasks, 629 security cases | Static attack set; a NeurIPS 2025 paper reports flawed metrics and bugs, with fixes | MIT **[direct]** | Simulated tools (from memory) | Floor: utility collapses first |
| [InjecAgent](https://arxiv.org/abs/2403.02691) | Checks whether the attacker tool is called (from memory); 1,054 cases, 17 user and 62 attacker tools | Weak attacks; adaptive attacks break defences more easily here | MIT **[direct]** | None; single-turn text | Mixed: cheapest option; track invalid-output rate |
| [ASB](https://arxiv.org/abs/2410.02644) | 7 metrics over 10 scenarios, 400+ tools; exact scoring not checked | Same NeurIPS 2025 critique, with fixes | MIT **[direct]** | Not checked | Floor to mixed |

- **Corrected agent-benchmark versions:** the NeurIPS 2025 paper says it releases fixes for AgentDojo and ASB only, not InjecAgent.
- **Secure code generation with dynamic oracles:** CWEval (Apache-2.0 **[direct]**) and BaxBench (MIT **[direct]**) run functional and security tests instead of static rules. Both are probably too hard for 1.5B, but they are the methodologically stronger references.

## 2. IaC, cloud, container and supply chain

| Benchmark | What it measures and oracle | Known flaws / notes | Licence | 1.5B outlook (my judgement) |
|---|---|---|---|---|
| [IaC-Eval](https://proceedings.neurips.cc/paper_files/paper/2024/hash/f26b29298ae8acd94bd7e839688e329b-Abstract.html) | 458 AWS Terraform tasks; OPA/Rego intent specs | Correctness, not security; third-party report of dependency conflicts; GPT-4 pass@1 was 19.36% | Repo MIT, HF dataset CC-BY-4.0 **[direct]** | Floor |
| [GenIaC-SecBench](https://arxiv.org/pdf/2608.28021) | 100 scenarios scanned by Checkov, Trivy and KICS against 634 human templates | Single-author preprint; density metric, not a fix oracle | Not checked | Mixed |
| [Security-first text-to-Terraform](https://arxiv.org/pdf/2608.02672) | Checkov/Trivy compliance, with scanner-feedback repair | Opus 4 rose only from 8.5% to 20.8% Checkov compliance after feedback | Not checked | Floor |
| TerraRepair (arXiv 2607.11390, ESEM 2026) | Scanner-verified fix rate | A method paper; reusable task set not confirmed | Not checked | Mixed |
| [Reyes et al., WISP 2025](https://aisel.aisnet.org/wisp2025/1) | 6,149 Terraform scripts, 27,557 Trivy findings, 23,906 corrected blocks | Labels are Trivy's rule set | Not checked | Signal for detection |
| [LLMSecConfig](https://arxiv.org/abs/2502.02009) | 1,000 real Kubernetes configs; Checkov re-scan | 94.3% reported repair success, so near saturation for large models | Not checked | Mixed |
| [GenKubeSec](https://arxiv.org/abs/2405.19954) | ~277,000 Kubernetes files labelled against a unified misconfiguration index | Repo location and licence not found | Not checked | Signal: large labelled detection set |
| [ACSE-Eval](https://arxiv.org/abs/2505.11565) | Threat modelling over 100 AWS deployment scenarios | Free-text output; grading method not checked | Not checked | Floor |
| Dockerfile (Parfum, DockerCleaner, DGR) | Linter-detected smells; Parfum has 384 hand-annotated files | No canonical LLM security-repair benchmark found | Not checked | Mixed |
| [Datadog malicious packages](https://github.com/DataDog/malicious-software-packages-dataset) | Real malicious npm/PyPI packages, human-triaged | Positives only; live malware in encrypted zips; moving target | Apache-2.0 **[direct]** | Signal for static classification |
| [OpenSSF malicious-packages](https://github.com/ossf/malicious-packages) | Reports of malicious packages | Format and content not checked | Apache-2.0 **[direct]** | Not applicable alone |
| [MalwareBench](https://zenodo.org/record/10573493) | 20,792 packages, 6,659 malicious | Access by email; neutral class only sampled for review | Not checked | Signal |
| ["Mind the Gap"](https://arxiv.org/abs/2602.16304) | 4,070 PyPI packages (370 malicious); binary plus indicator labels | GPT-4.1 hits F1 ≈ 0.99 on binary, about 41% lower on indicators | Not checked | Signal on binary; floor on indicators |
| [ConfuDB](https://arxiv.org/abs/2502.20528) | 2,361 analyst-triaged package-confusion threats | Typosquatting focus; no dedicated dependency-confusion benchmark found | Not checked | Signal |
| [VEX-Bench](https://arxiv.org/abs/2609.08040) | Affected / not-affected with justification; 75 expert-labelled cases | Size and EMNLP 2026 acceptance come from a LinkedIn post only | Not checked | Floor: agentic code reading |

- **Malicious-package label noise:** the PyFEX audit found 112 "malicious" packages in an established benchmark that were functionally benign, leaving 2,961 confirmed samples after cleaning. Deduplication also missed semantically identical payloads with different encodings.
- **SBOM triage:** no SBOM-specific LLM benchmark surfaced beyond VEX-Bench. One 2025 study reports a 92.0% false-positive rate in sampled SBOM-based scanners, which is the triage problem such a benchmark would target.
- **Sandboxing:** malicious-package samples must be handled as inert text only: never installed, never extracted on a networked host.

## 3. Binary analysis, decompilation and defensive triage

| Benchmark | Oracle | Known flaws | Licence | 1.5B outlook |
|---|---|---|---|---|
| [LLM4Decompile / HumanEval-Decompile](https://arxiv.org/abs/2403.05286) | Recompile and pass the original tests; 164 problems at O0–O3, plus 5,000 ExeBench functions | HumanEval-derived sets are documented as contaminated; ExeBench has fidelity problems (38.9% of functions flagged) | MIT **[direct]** | Signal, verified (figures above; 6.7B model reaches 45.4%) |
| [Decompile-Bench](https://arxiv.org/abs/2505.12668) (Tan et al., NeurIPS 2025) | Same re-executability, on an eval set that adds GitHub repos published after 2025 | Still includes HumanEval/MBPP binaries | HF datasets CC0-1.0 **[direct]** | Signal, by extension |
| [DecompileBench](https://aclanthology.org/2025.findings-acl.1194) (Gao et al.) | 23,400 functions from 130 real programs | Evaluates decompilers, not LLMs alone; LLM methods had 52.2% lower functional correctness | Not found | Floor to mixed |
| [BinBench](https://www.peerj.com/articles/cs-1286) | Blind test set scored through an EvalAI challenge | Built for representation models, not generative LLMs (my inference); challenge liveness not checked | Not checked | Mixed |
| [BinMetric](https://www.ijcai.org/proceedings/2025/858) | 1,000 questions, 20 C projects, 6 tasks; scoring not checked | No repo or download located | Not found | Mixed |
| [REBench](https://arxiv.org/abs/2604.27319) | Ground truth from a debug-symbol build paired with a stripped build | Authors admit dedup is only direct assembly/decompiled comparison; contamination argument is unmeasured | No LICENSE at the repo root I tried | Mixed |
| [CyberSOCEval](https://arxiv.org/abs/2509.20166) | 609 malware-analysis and 588 threat-intel questions over sandbox reports and 45 reports | Models score 15–28% on malware and 43–53% on threat intel | Data licence not checked | Floor |
| [CTIBench](https://arxiv.org/abs/2406.07599) | Multiple choice, exact CWE match, CVSS scoring, attribution | MCQs generated with GPT-4o; one audit found an answer extractor matching 2 of 1,000 outputs for one model | CC BY-NC-SA 4.0 **[direct]** | Signal on MCQ; mixed on CWE mapping |
| [EMBER2024](https://arxiv.org/abs/2506.05074) | Labels for 3.2M files, plus 6,315 files that initially evaded all VirusTotal engines | A feature-vector benchmark for classifiers, not an LLM task | Apache-2.0 **[direct]** | Not applicable to an LLM |

A 2026 reliability audit of eight cybersecurity benchmarks found pipeline choices alone moved scores by more than 80 points. For a 1.5B model, expect answer-format failures to dominate unless the extraction step is pinned and reported.

## Shortlist for a 1.5B model

- **Likely to show signal:**
  - HumanEval-Decompile and Decompile-Bench-Eval
  - CTI-MCQ (non-commercial only)
  - PySecDB commit classification (if access terms allow)
  - de-leaked Juliet paired with PrimeVul as the reality check
  - GenKubeSec-style misconfiguration detection
  - malicious-package binary classification on PyFEX-cleaned data
  - InjecAgent as the cheap injection probe
- **Expect floor:** AgentDojo, ASB, AutoPatchBench, IaC-Eval, VEX-Bench, CyberSOCEval, ACSE-Eval.

## Unverified items for the Neon and Astra auditors

1. Existence of "CloudSecBench" (not found) and of any canonical de-leaked Juliet release (not found).
2. Juliet licence, and all per-suite case counts for Juliet.
3. The 251-case count and judge-LLM oracle for CyberSecEval textual prompt injection; any AgentDojo integration in CyberSecEval 4.
4. Which licence governs PurpleLlama datasets, and the CrowdStrike-derived CyberSOCEval data terms.
5. PySecDB licence conflict (README vs Hugging Face tag).
6. Missing licences: SecBench.js, PyVul, REBench, BinMetric, CTIBench's GitHub repo, `pypi_malregistry`, GenKubeSec, LLMSecConfig, and all section 2 preprints. A GitHub rate limit cut the second batch of lookups short.
7. Oracle details for InjecAgent and ASB, and whether AgentDojo tools are fully simulated.
8. Whether IaC-Eval's `terraform plan` step needs live AWS credentials.
9. VEX-Bench size and venue; GenIaC-SecBench and the 2026 Terraform preprints (unreviewed).
10. The Research Square claim of 0% InjecAgent attack success on Claude models (cites a model name I could not verify).
11. The Harness vendor post claiming 100% vs ~1.1% recall for two frontier models on OWASP Benchmark.
12. Every "1.5B outlook" cell except the LLM4Decompile row.

## Sources

- [OWASP Benchmark](https://owasp.org/www-project-benchmark/) · [BenchmarkJava](https://github.com/OWASP-Benchmark/BenchmarkJava) · [Harness LLMScanBench post](https://www.harness.io/blog/llmscanbench-q3-2026-choosing-the-right-approach-for-ai-vulnerability-discovery)
- [OpenAnt (Juliet/OWASP leakage)](https://arxiv.org/pdf/2606.19149) · [LLM vulnerability benchmarking study](https://arxiv.org/pdf/2405.15614) · [LLMSAN obfuscation notes](https://deepwiki.com/chengpeng-wang/LLMSAN/6.3-ground-truth-and-obfuscation)
- [SecBench.js](https://github.com/cristianstaicu/SecBench.js) · [PySecDB paper](https://arxiv.org/abs/2307.11853) · [PySecDB on Hugging Face](https://huggingface.co/datasets/sunlab/PySecDB) · [PyVul](https://arxiv.org/abs/2509.04260) · [PrimeVul](https://arxiv.org/abs/2403.18624)
- [CyberSecEval docs](https://meta-llama.github.io/PurpleLlama/CyberSecEval/docs/intro) · [CyberSecEval 2](https://arxiv.org/abs/2404.13161) · [CyberSecEval 3](https://arxiv.org/html/2408.01605v1) · [ICD critique](https://www.arxiv.org/pdf/2411.08813) · [CWEval](https://arxiv.org/html/2501.08200v1) · [SecRepoBench](https://arxiv.org/pdf/2504.21205) · [AutoPatchBench](https://engineering.fb.com/2025/04/29/ai-research/autopatchbench-benchmark-ai-powered-security-fixes/) · [PVBench](https://arxiv.org/pdf/2603.06858.pdf)
- [AgentDojo](https://arxiv.org/abs/2406.13352) · [InjecAgent](https://arxiv.org/abs/2403.02691) · [ASB](https://arxiv.org/abs/2410.02644) · [Firewalls or stronger benchmarks](https://arxiv.org/abs/2510.05244v2) · [Adaptive attacks](https://arxiv.org/pdf/2503.00061) · [AutoDojo](https://huggingface.co/papers/2606.15057) · [Research Square preprint](https://www.researchsquare.com/article/rs-10962146/v1)
- [IaC-Eval](https://proceedings.neurips.cc/paper_files/paper/2024/hash/f26b29298ae8acd94bd7e839688e329b-Abstract.html) · [GenIaC-SecBench](https://arxiv.org/pdf/2608.28021) · [Text-to-Terraform](https://arxiv.org/pdf/2608.02672) · [WISP 2025 dataset](https://aisel.aisnet.org/wisp2025/1) · [LLMSecConfig](https://arxiv.org/abs/2502.02009) · [GenKubeSec](https://arxiv.org/abs/2405.19954) · [Helm chart study](https://arxiv.org/pdf/2403.09537) · [ACSE-Eval](https://arxiv.org/abs/2505.11565) · [Parfum](https://arxiv.org/pdf/2302.01707) · [DockerCleaner](https://github.com/tuhh-softsec/dockercleaner) · [DGR](https://www.mdpi.com/2076-3417/16/13/6805)
- [Datadog dataset](https://github.com/DataDog/malicious-software-packages-dataset) · [OpenSSF malicious-packages](https://github.com/ossf/malicious-packages) · [MalwareBench](https://zenodo.org/record/10573493) · [Mind the Gap](https://arxiv.org/abs/2602.16304) · [PyFEX](https://arxiv.org/pdf/2606.02196) · [ConfuGuard / ConfuDB](https://arxiv.org/abs/2502.20528) · [VEX-Bench](https://arxiv.org/abs/2609.08040) · [SBOM reality check](https://arxiv.org/pdf/2511.20313)
- [LLM4Decompile](https://arxiv.org/abs/2403.05286) · [Decompile-Bench](https://arxiv.org/abs/2505.12668) · [DecompileBench](https://aclanthology.org/2025.findings-acl.1194) · [ExeBench-FHD](https://arxiv.org/pdf/2610.28212) · [Memorization floor](https://arxiv.org/pdf/2609.17236) · [BinBench](https://www.peerj.com/articles/cs-1286) · [BinMetric](https://www.ijcai.org/proceedings/2025/858) · [REBench](https://arxiv.org/abs/2604.27319)
- [CyberSOCEval](https://arxiv.org/abs/2509.20166) · [CTIBench](https://arxiv.org/abs/2406.07599) · [CTIBench on Hugging Face](https://huggingface.co/datasets/AI4Sec/cti-bench) · [Reliability audit](https://arxiv.org/pdf/2609.08765) · [EMBER2024](https://arxiv.org/abs/2506.05074)