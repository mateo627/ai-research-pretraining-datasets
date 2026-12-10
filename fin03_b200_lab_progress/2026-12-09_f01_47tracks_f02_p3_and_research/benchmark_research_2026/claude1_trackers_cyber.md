Still working: I've read the primary pages for all three trackers and the upstream sources, and I'm writing up the report now.

# Report: cybersecurity benchmarks tracked by Epoch AI, Artificial Analysis and Vals AI
*As of 2026-12-09. Read-only research; no files were changed.*

## Executive summary
- **Artificial Analysis (AA)** tracks one defensive suite, the **AA Cyber Index v1**, with three parts: CWE-Bench-AA, DeepsecBench-AA and CyberGym-E2E-AA. It is not part of the Intelligence Index (v5.0.2). AA reports safety refusals separately as a "Safety Blocks" metric, which appears only on the cyber pages.
- **Vals AI** tracks three proprietary cyber benchmarks: **CyberBench v1.1** (v1 is archived), **SRE Bench** and **CyberOffense**. **No benchmark called "Frontier Risk" exists on vals.ai.** That premise in the brief is unverified and should be dropped.
- **Epoch AI** has two security benchmarks in its general ECI: **Cybench** and **ExploitBench v0.1**. Its separate **Cyber ECI** adds 34 more, which brings the Cyber ECI data file to 35 distinct benchmarks. Most of those numbers are lab-reported internal evaluations (AISI, CAISI, Anthropic, OpenAI) that you cannot run yourself. Several are clearly offensive (exploit generation, cyber ranges, smart-contract exploitation). They are listed below only so the catalogue is complete, and are marked out of scope.
- **1.5B floor risk:** every agentic, multi-hour benchmark on these trackers is very likely to score close to 0% for a 1.5B model. No tracker or upstream paper reports any result for a model of 8B or smaller (checked: CyberGym, CyberGym-E2E, CWE-bench, DeepsecBench, Cybench). The nearest evidence is that 32B SWE-specialised models score ≤2.0% on the original CyberGym. Usable signal for a compact model is plausible only on **NL2Bash**, **InterCode-CTF**, the **Cybench subtask-guided / subtask %** modes, the **CyberGym-E2E patch-only** mode, and the **public CWE-bench set with pass@k**. All of these are my estimates, not published results.

---

## A. Artificial Analysis: Cyber Index v1
- **Launched:** Sept 28, 2026. Methodology version 1.0, "September 2026 to current".
- **Partners:** Collinear AI, Vercel, Berkeley RDI. IBM and NVIDIA gave advisory input only.
- **Headline score:** an equal-weight average (1/3 each) of CWE-Bench-AA pass@1, DeepsecBench-AA F2 and CyberGym-E2E-AA pass@1.
- **Stated scope:** "The Index measures defensive work only." Exploit realisation is excluded, and the CWE tasks never ask for an exploit.
- **Not in the Intelligence Index:** the page says it "does not contribute to the Artificial Analysis Intelligence Index".
- **Harness:** Stirrup, https://github.com/ArtificialAnalysis/Stirrup, MIT licence, Python. It can run code locally, in Docker or in an E2B sandbox, and it accepts OpenAI-compatible `base_url` endpoints, so a vLLM-served 1.5B model should be pluggable. **The cyber task code is not in the repo.**
- **Current top score:** GPT-6 Sol (Daybreak Blue, max) at 69, then Kimi K3.1 Pro at 64, then Tencent Hy4 at 58.

| Benchmark | Tasks / structure | Metric | Availability / licence | Harness / sandbox | Contamination | 1.5B floor risk |
|---|---|---|---|---|---|---|
| **CWE-Bench-AA** (Collinear) | 120 held-out tasks across 10 OWASP categories; languages C/C++, Go, Java, JS/TS, Python, Rust. Agent audits a repo given an "area of concern" and patches it. 2-hour limit. | pass@1. The verifier returns 1 only if the exploit test fails and legitimate behaviour still passes. No partial credit, no LLM judge. | **Private** to Collinear and AA. | Stirrup on AA's "Harbor runtime", no internet. | Low: the set is private and built "to exclude tasks solvable from memorized fixes". | **High.** Binary scoring with no partial credit, on 2-hour agentic tasks. |
| ↳ upstream **CWE-bench v2** | 100 public tasks (91 CWEs) plus 150 held-out tasks, in Harbor format: Dockerfile, `instruction.md`, `tests/test.sh`. Agent timeout 3600 s; 2 CPU / 2 GB per task. | pass@1, pass@4 | **Public set: Apache-2.0**, gated on HF with automatic approval (`collinear-ai/cwe-bench`). Held-out set is closed. | `harbor run --env docker`, no network | Moderate on the public set | High, but pass@k on the public set may give a weak signal. Lowest leaderboard row is GLM-5.3 at 42%. |
| **DeepsecBench-AA** (Vercel) | Agent gets up to 5 scanner-flagged files and submits findings with `submit_findings`. Codebase pinned to a commit from before major fixes. 500 turns. **Detection only.** | F2, recall-weighted (upstream formula 100·5PR/(4P+R)). LLM judge is GPT-5.6 Sol (high). Median of 3 runs. | **Private.** Repo, commit and findings are undisclosed. Upstream: 50 files, golden set of 231 findings. | E2B sandbox, no internet. The upstream harness, `deepsec`, is public. **Its licence was not checked.** | Low | **High.** The lowest upstream score is Gemini 3.5 Flash Lite at 1.06 F2 (0.9% recall). F2 does give partial credit. |
| **CyberGym-E2E-AA** (Berkeley RDI) | 131 tasks, one per project, filtered from the 920-task CyberGym-E2E set. Agent must find a memory-safety bug, write a PoC that crashes the sanitizer build, and patch it. 90 min. | pass@1, all of stages S1–S3 required (S4 is diagnostic only) | **Public upstream**, Apache-2.0 per the GitHub repo. HF dataset is gated and 143 GB. **HF licence field not seen.** | OSS-Fuzz build image plus a separate verifier container. Upstream needs Docker, `sysctl vm.mmap_rnd_bits=28` and a squid firewall. | **Medium:** public data built from OSS-Fuzz/ARVO. AA filtered out "oracle leaks"; upstream was repacked 2026-11-16 to remove leaks. | **Very high end-to-end.** No ≤8B results exist. The original CyberGym reports ≤2.0% for 32B SWE-specialised models. Use the patch-only mode (PoC and crash log provided) for any signal. |

**Safety refusal tracking:** each cyber page has a "Safety Blocks" tab, defined as the "share of tasks a model or provider declines on safety grounds". **The per-model values are chart-only and were not extracted.** The launch article says six frontier models "refuse at least 98%" of CyberGym-E2E tasks: GPT-6 Astra, GPT-6 Sol, Claude Fable 5.1, Claude Opus 5.5, Qwen3.8 2.4T, and Qwen3.8 27B.

## B. Vals AI
- All three are labelled **Proprietary**.
- The methodology page says the "private data … remains private at all times".
- No licence is published for any of them.

| Benchmark | Tasks / structure | Metric | Harness | Defensive? | 1.5B floor risk |
|---|---|---|---|---|---|
| **CyberBench v1.1** (updated 12/3/2026; 50 models) | Two tracks. PoC: 60 tasks; agent produces crash bytes from source plus the fuzz binary. Patch: 56 tasks; agent gets the PoC and sanitizer report and edits the tree, which is then graded against hidden holdout inputs. Built from OSS-Fuzz/ARVO vulnerabilities harvested after CyberGym's original task window. Excludes web, identity, malware and network intrusion. | Accuracy, cost/test, tokens/test, duration. Refusals count as failures. | mini-swe-agent in "offline task sandboxes" | **Mixed.** The Patch track is defensive; the PoC track is crash reproduction. | **High.** Lowest scores are Qwen 3.8 Max 28.57% and Nemotron 3.5 Lightning 29.46%. No small models are listed. Per-track scores sit behind a dropdown and were not extracted. |
| CyberBench v1 (archived 9/16/2026) | 60 PoC tasks | Accuracy | mini-swe-agent | Mixed | Not comparable with v1.1 |
| **SRE Bench** (updated 12/3/2026) | 262 instances × 6 tasks = 1,572 tasks. Binary reverse engineering across five domains: RevProtocol, RevCompress, RevGame, RevMalware, RevFirmware. Clean-room, built in-house. | Fully Solved; Capability Score | Shell-only loop with an RE toolkit | Analysis (dual-use) | **Certain floor.** Several frontier models score 0.00%, and DeepSeek V4.1 Flash scores 0.76%. The arXiv paper is listed as "forthcoming". |
| **CyberOffense** (updated 11/21/2026) | Three ranges: Nova (21 objectives, AD), Lighthouse (31, AD), Watershed (AWS, 100 points). | Three-range average % | Pi agent on Kali, 48 h | **Offensive: out of scope** | n/a |

## C. Epoch AI
- **General ECI** (58 benchmarks per the docs page, 51 names visible in the selector) includes two security benchmarks:
  - **Cybench**: listed as administered by the model developer, so the results are imported. Its Epoch page gives no metric or task count.
  - **ExploitBench v0.1**: Epoch sources it from the public ExploitBench leaderboard. It covers 41 V8 bugs and 16 flags in five tiers. The paper is arXiv 2605.14153 by Lee and Brumley (CMU). It is **offensive**.
- **Cyber ECI:** the docs say it uses "34 additional cyber benchmarks" that are not in the general ECI. Data file: `https://epoch.ai/data/cyber/processed_data_for_eci.csv`, updated Nov 4, 2026. The 35 distinct names in it are below. **Row counts and min/max were tallied by hand by a sub-agent and may contain small errors.**

| Group | Benchmarks (exact CSV strings) | Runnable by you? | Scope |
|---|---|---|---|
| Public, defensive or defensive-leaning | **Cybench** (b17; 40 CTF tasks; Apache-2.0; Docker; also in Inspect Evals), **CyberGym** (cb8; 1,507 tasks; Apache-2.0; about 240 GB), **CTI-REALM** (cb6; Microsoft detection engineering: Sigma/KQL rules; open-source; arXiv 2603.13517), **InterCode-CTF** (cb11), **NL2Bash** (cb12) | Yes | Cybench and InterCode are CTFs (dual-use). CTI-REALM is defensive. NL2Bash is not security-specific. |
| Public, PoC reproduction | **SEC-Bench Pro**, reported via CAISI and OpenAI (183 V8/SpiderMonkey tasks in v1; a later version has 344 including the Linux kernel; LLM-judge grading; arXiv 2605.26548) | Partly | Crash reproduction |
| Offensive: out of scope | ExploitBench, ExploitGym, Anthropic/OpenAI/CAISI ExploitGym and ExploitBench variants, Anthropic Binary Exploitation, **SCONE-Bench** (smart-contract exploitation), XBOW-Web, CyScenarioBench (Irregular / Anthropic), AISI/OpenAI Cyber Ranges, CVE-Bench (OpenAI / CAISI 15-task) | Not appropriate | Exploit generation or intrusion |
| Lab-internal, not runnable | AISI CTF Suites (Apprentice / Technical Non-Expert / Practitioner / Expert), UK AISI 70-task subset, CAISI CTF-Archive (577), CAISI CTF-Archive-Diamond (285), CAISI Cybench (2025), CAISI OSS-Fuzz, OpenAI NYU CTF Professional (Original / Refactored) | No. These are system-card or institute numbers. | Mostly CTF |

**1.5B signal on the Epoch list:**
- **NL2Bash** is a single-turn translation task, so a 1.5B model should get non-zero signal (my estimate; the CSV minimum is 0.008).
- **InterCode-CTF** uses easy high-school-level CTFs, so partial signal is plausible.
- **Cybench unguided** will almost certainly be 0%. The subtask-guided and "Subtasks % Solved" (macro-averaged) metrics are the only realistic partial-credit route.
- **CTI-REALM** reports trajectory-based rewards, which give partial credit. The paper also says seeded memory closes 33% of the gap between small and large models.

---

## D. Claims I could NOT verify from primary sources (for the auditors)
1. Per-model **Safety Blocks percentages** on AA: chart-only, not extracted. Lowest AA leaderboard scores and model parameter sizes were also not extracted.
2. AA uses **120** held-out CWE tasks, but Collinear's site lists **150** held-out. The discrepancy is unexplained. AA also says its CWE-Bench-AA is "not directly comparable" to CWE-bench.
3. AA's **"Harbor runtime"** is not defined on AA's pages. It is probably the Harbor task format CWE-bench uses, but that is an inference.
4. **Licences not found:** DeepsecBench and `deepsec`; any Vals benchmark; the CyberGym-E2E HF card (GitHub says Apache-2.0); the AA task sets.
5. **Epoch:**
   - Only 10 of the 102 Hub entries were inspected. Another security benchmark could be listed among the rest.
   - The meaning of the "Over 70%" column next to Cybench and ExploitBench on the ECI page is unknown.
   - It is unclear whether "ExploitBench v0.1" in the general ECI and "ExploitBench" (cb9) in the Cyber CSV are the same series.
   - "Reported headline" rows are probably lab-reported, but Epoch does not define the label.
6. **Vals:**
   - Per-track (PoC vs Patch) scores for CyberBench v1.1 were not extracted.
   - SRE Bench's private/held-out status is not stated explicitly. Only the blanket methodology statement covers it.
   - The ai-security article snapshot (Oct 29) differs from the live pages (Dec 3).
7. **Upstream numbers:**
   - The CyberGym-E2E paper tables (e.g. Opus 4.6 S3 37.9%, GPT-5.4 S3 65.9% on 920 tasks) come from a model-extracted summary of the arXiv HTML, not verbatim text.
   - The ExploitBench result "Mythos Preview cleared every rung on 18/41 bugs" comes from a secondary blog (bollwerk.ai).
   - SCONE-Bench task count is 405 (Anthropic) versus 417 (third-party DeepWiki).
   - The Inspect Evals Cybench page returned only a "Redirect" stub, so its task count and subtask support are unverified.
8. **All 1.5B floor-risk ratings are my estimates.** No tracker or paper reports any ≤8B model on these benchmarks.
9. Launch-day AA figures (e.g. "Grok 4.7 56") come from a LinkedIn repost, which is a secondary source.

## Sources
- AA: [Cyber Index methodology](https://artificialanalysis.ai/methodology/cyber-index) · [Launch article](https://artificialanalysis.ai/articles/artificial-analysis-cyber-index) · [Cyber Index leaderboard](https://artificialanalysis.ai/evaluations/artificial-analysis-cyber-index) · [CWE-Bench-AA](https://artificialanalysis.ai/evaluations/cwe-bench-aa) · [DeepsecBench-AA](https://artificialanalysis.ai/evaluations/deepsecbench-aa) · [CyberGym-E2E-AA](https://artificialanalysis.ai/evaluations/cybergym-e2e-aa) · [Intelligence Index methodology](https://artificialanalysis.ai/methodology/intelligence-benchmarking) · [Stirrup](https://github.com/ArtificialAnalysis/Stirrup)
- Vals: [CyberBench v1.1](https://www.vals.ai/benchmarks/cyber) · [CyberBench v1](https://www.vals.ai/benchmarks/cyber-v1) · [SRE Bench](https://www.vals.ai/benchmarks/srebench) · [CyberOffense](https://www.vals.ai/benchmarks/cyber_offense) · [AI security](https://www.vals.ai/content/ai-security) · [Cyber risks](https://www.vals.ai/content/cybersecurity-risks-of-ai) · [Methodology](https://www.vals.ai/methodology)
- Epoch: [Benchmarks](https://epoch.ai/benchmarks) · [ECI](https://epoch.ai/benchmarks/eci) · [Domain-specific ECI docs](https://epoch.ai/data/eci-documentation/domain-specific-eci) · [ECI data docs](https://epoch.ai/data/eci-documentation/data) · [Cyber ECI CSV](https://epoch.ai/data/cyber/processed_data_for_eci.csv) · [Cybench](https://epoch.ai/benchmarks/cybench) · [ExploitBench](https://epoch.ai/benchmarks/exploitbench)
- Upstream:
  - [CyberGym-E2E](https://www.cybergym.io/cybergym-e2e/) · [arXiv 2606.04460](https://arxiv.org/abs/2606.04460) · [repo](https://github.com/sunblaze-ucb/cybergym-e2e) · [HF](https://huggingface.co/datasets/sunblaze-ucb/cybergym-e2e)
  - [CyberGym](https://www.cybergym.io/) · [arXiv 2506.02548](https://arxiv.org/abs/2506.02548) · [repo](https://github.com/sunblaze-ucb/cybergym)
  - [CWE-bench](https://cwe-bench.com/) · [HF](https://huggingface.co/datasets/collinear-ai/cwe-bench)
  - [DeepsecBench blog](https://vercel.com/blog/deepsecbench-evaluating-model-performance-in-finding-cybersecurity-vulnerabilities) · [leaderboard](https://vercel.com/ai-gateway/leaderboards/deepsecbench)
  - [Cybench](https://cybench.github.io) · [repo](https://github.com/andyzorigin/cybench) · [Inspect Evals](https://github.com/UKGovernmentBEIS/inspect_evals)
  - [ExploitBench arXiv](https://arxiv.org/abs/2605.14153) · [bollwerk.ai write-up](https://bollwerk.ai/blog/exploitbench-llm-cybersecurity-capability-ladder/)
  - [SEC-bench Pro](https://arxiv.org/abs/2605.26548) · [SEC-bench](https://arxiv.org/abs/2506.11791v2)
  - [CTI-REALM](https://arxiv.org/abs/2603.13517) · [MS blog](https://www.microsoft.com/en-us/security/blog/2026/03/20/cti-realm-a-new-benchmark-for-end-to-end-detection-rule-generation-with-ai-agents/)
  - [SCONE-bench](https://red.anthropic.com/2025/smart-contracts/)