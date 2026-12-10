# Coding, SWE, terminal and agentic-code benchmarks tracked by Epoch AI, Artificial Analysis and Vals AI (status on 2026-12-09)

**Scope and method.** This was read-only research. I wrote no files and ran no jobs. Sources were:
- The trackers' own pages, read through fetch subagents.
- Epoch's official data export (`https://epoch.ai/data/benchmark_data.zip`, CC BY 4.0, "Updated Dec. 9, 2026"). I read it in memory only.
- The GitHub and Hugging Face APIs, for licenses.

Model names and scores are as the tracker pages showed them on 2026-12-09. Each item marked ⚠ needs an auditor's attention.

---

## 0. Bottom line: what is actively tracked

| Tracker | Actively updated coding/SWE/terminal benchmarks | Retired, legacy or frozen |
|---|---|---|
| **Artificial Analysis** | Intelligence Index **v5.0.2**, Coding category (25%): **FrontierCode-AA 2.0 (15%)** and **Terminal-Bench 4.1 (10%)**. Science category: **Terminal-Bench-Science 0.1 (15%)**. Coding Agent Index **v2.1** = equal-weight average of FrontierCode-AA 2.0, Terminal-Bench 4.1 and **SWE-Atlas-QnA-AA**. Tagged "Coding" on the evaluations index but outside the Intelligence Index: ITBench-AA, Code2Video-AA, AA-3D, APEX-Agents-AA, CritPt v2, FrontierPhysics | Tagged *Legacy*: **SciCode** (also "Under review"), **LiveCodeBench**, Terminal-Bench 2.1, Terminal-Bench 4.0, Terminal-Bench Hard, FrontierCode 1.1. Removed from the Coding Agent Index: SWE-Bench-Pro-Hard-AA, DeepSWE v1.1 |
| **Epoch AI** | Run by Epoch: **MirrorCode** (counts toward ECI). Imported from external leaderboards: **FrontierCode** (Cognition), **FrontierSWE**, **CursorBench 4.0**, **DeepSWE v1.1**, **SciCode** (from AA), **WebDev / Text Arena (Coding)**, GSO, ALE-Bench, WeirdML v3, PostTrainBench, METR Time Horizons | **SWE-bench Verified**: Epoch-run, but the newest model in the export was released 2026-06-16, it is not in ECI, and it was reviewed as *Flawed*. **Terminal-Bench**: imported from the **2.0** leaderboard, last run 2026-05-14. **Aider Polyglot**: last evaluation 2025-10-03. Cybench, AlgoTune, LiveBench and TheAgentCompany are stale. **SWE-bench Pro**: reviewed only, with no data (page 404s) |
| **Vals AI** | **Terminal-Bench 4.0**, **Vibe Code Bench v1.1.1**, **Vibe Code Bench 1-100 v1.1**, **Code Migration v1.1**, **ProgramBench**, **SkillsBench**, **IOI v2**, **SWE-bench Multimodal**. Also **Terminal-Bench-Science** and **CyberBench v1.1**. The Vals Index v2.2 Coding sector (36.6% weight) = TB 4.0 + VCB v1.1.1 + Code Migration v1.1 | *Archived*: **SWE-bench Verified** ("saturated… no longer run", 9/1/2026), **LiveCodeBench** (9/1/2026), Terminal-Bench 2.0 and 2.1, VCB v1.1, VCB 1-100 v1, Code Migration v1. IOI v1 is superseded |

**None of the three tracks these (the auditors should strike them if they appear):**
- **SWE-bench Multilingual.** Epoch's page 404s, and it is on neither the AA nor the Vals index.
- **SWE-Lancer.** Epoch lists it only as future work ("will add… such as SWE-Lancer"), and the page 404s.
- **SWE-bench Pro as a scored leaderboard.** Epoch has a review but no data. AA dropped its SWE-Bench-Pro-Hard-AA variant in Coding Agent Index v1.1 (June–July 2026). Vals does not list it.
- **"MirrorCode" on AA or Vals.** It is Epoch's benchmark only. Vals' *ProgramBench* is a different, related task.

---

## 1. Per-benchmark details

**How to read the floor-risk ratings.** The *1.5B floor* column estimates the risk that a 1.5B model scores at or near 0 with no resolution between checkpoints. The anchors are the smallest real models on each leaderboard.

### A. Artificial Analysis

| Benchmark | Task and verifier | Metric | Data availability and license | Contamination resistance | Sandbox | 1.5B floor |
|---|---|---|---|---|---|---|
| **FrontierCode-AA 2.0** (AA Intelligence Index 15% + Coding Agent Index) | 132 tasks, the same as Cognition's FrontierCode 2.0. Verified by tests plus a rubric judge (GPT-6 Luna, medium) plus a trajectory scanner: a failed blocking check or a "looked up the solution" flag scores 0. Stirrup harness, 500-turn cap, 3 attempts | Rubric-weighted score. The Coding Agent page says passing attempts score 70–100% | **Private**: "not publicly released" | High (held out) | e2b. ⚠ The Coding Agent page says agents have internet access; the Intelligence Index page is silent | **Extreme.** The top score is 49.1%. On Epoch's copy of Cognition's leaderboard the floor is about 8% (mistral-medium) |
| **Terminal-Bench 4.1** (AA, 10%) | 66 tasks, the same as 4.0, with updated verifiers. mini-swe-agent, bash only, 500 steps, 3 repeats. A task passes only if every test passes, in a separate verifier container; a verifier timeout counts as a fail | pass@1 averaged over 3 runs | Public. Repo `harbor-framework/terminal-bench` is **Apache-2.0** | Low (public, static versions) | Docker/Harbor containers, e2b | **Extreme.** On the TB 2.0 data in Epoch's export, gpt-oss-20b scores 3.1% and Qwen3.5-9B 9.2% |
| **Terminal-Bench-Science 0.1** (AA Science, 15%; Vals) | 70 tasks: 19 life, 17 physical, 17 math, 9 engineering and 8 earth sciences. Verifier tests written by each task's author. AA caps runs at 1,000 steps with a 30 s per-command timeout | pass@1 over 3 runs | Public. Repo **Apache-2.0** | Low | Harbor containers. Vals allows up to 4 vCPU / 16 GB, an 8 h limit, and some multi-container tasks | **Extreme.** On Vals, 4 models score **0.00%**, including Qwen 3.8 27B |
| **SWE-Atlas-QnA-AA** (Coding Agent Index only) | 124 tasks and 1,306 rubric criteria (127 reworded) over 11 repos taken from SWE-Bench Pro. GPT-6 Luna (xhigh) judges with 5 votes per criterion. A task fails if the agent modifies tracked files | Task Resolve Rate (binary), pass@1, 3 attempts | Public. HF `ArtificialAnalysis/SWE-Atlas-QnA-AA` is **apache-2.0**; the upstream `scaleapi/SWE-Atlas` code is Apache-2.0. ⚠ The upstream HF dataset has no license tag | Low to medium | Docker repo snapshot | Very high. The top score at release was about 30% |
| **SciCode** (Legacy, "Under review") | 80 main problems split into 338 subproblems (288 test + 50 validation). The generated code must pass scientist-written tests. ⚠ The SciCode-Verified audit (arXiv 2608.04975) flagged dataset errors | Subproblem pass@1 | Public. Code Apache-2.0; HF `SciCode1/SciCode` apache-2.0 | Low (static, from 2024) | Python executor with a 300 s timeout. Needs a test-data HDF5 file and numpy/scipy | High. Phi-4-mini (3.8B) scores 10.8% and Llama-3.1-8B 13.2% (AA data via Epoch). A 1.5B model is likely in the 0–8% range |
| **LiveCodeBench** (Legacy) | Problems from LeetCode, AtCoder and Codeforces, run against hidden tests. AA used `code_generation_lite` | pass@1 | Public. Code MIT; the HF dataset is tagged "cc" (variant unspecified ⚠) | Designed to be rolling (date windows), but **AA's snapshot is frozen**. The top entries are Gemini 3 and DeepSeek V3.2 models, so it is no longer updated | Code-execution sandbox only; no Docker needed | **Moderate (lowest risk on this list).** From memory, not re-verified ⚠: the DeepSeek-R1-Distill-Qwen-1.5B paper reports about 16.9% |
| ITBench-AA, Code2Video-AA, AA-3D, APEX-Agents-AA, CritPt v2, FrontierPhysics | Tagged "Coding" on the AA evaluations index. ITBench-AA has 59 Kubernetes root-cause-analysis incidents (40 public, 19 private) and is scored by precision at full recall. Code2Video-AA has 114 HeyGen briefs (39 public, 75 private) | — | Mixed | — | Stirrup harness, K8s, HyperFrames renderer | Extreme. ⚠ The other four were not inspected in detail |

Legacy AA Terminal-Bench variants, for an audit trail:
- **TB Hard:** 44 tasks, Terminus 2. Removed in v4.1.
- **TB 2.1:** 89 tasks, Terminus 2. Superseded in v4.3.
- **TB 4.0:** superseded by 4.1 in v5.0.2.

⚠ I read AA's Intelligence Index version history only through a model summary, not verbatim. The Coding Agent Index changelog was read verbatim.

### B. Epoch AI

| Benchmark | Admin | Task and verifier | Metric | Availability | Contamination | Sandbox | 1.5B floor |
|---|---|---|---|---|---|---|---|
| **MirrorCode** | Epoch-run, in ECI | Reimplement a CLI program from execute-only (black-box) access, its docs and visible tests. Outputs (stdout and stderr) must match exactly, including on held-out tests (about 34% of tests on average). A program counts only if 100% of tests pass. The leaderboard config "ML, +Private, 2L" uses 15 programs × 2 languages (usually Go and Ada) = 30 tasks, ×3 runs, with a budget of 10B tokens and 7 days | Average rate of 100%-solves | 22 of 25 targets open (132 instances); 3 held private. Repo `epoch-research/MirrorCode` is **MIT** | Medium. The held-out tests and private targets help, but the originals are OSS, and Epoch: "cannot rule out… memorization" | Inspect ReAct agent in **Docker, no internet** | **Extreme.** The weakest entry is GPT-5 at 4.4%; the top is about 99% |
| **SWE-bench Verified** | Epoch-run (v2.0.3) | 484 of 500 tasks (16 excluded for infrastructure). Repo patch checked by FAIL_TO_PASS / PASS_TO_PASS unit tests. Simple loop with bash, text_editor and apply_patch tools | % resolved | Public. Code MIT. ⚠ The HF dataset has no license tag | **Low.** Epoch: "No longer measures stated capability due to contamination." Reviewed **Flawed** (Sep 3, 2026), citing OpenAI's audit finding flawed tests in 59.4% of sampled tasks | Docker image per task | High. The lowest score in Epoch's set is GPT-4o at 31% |
| **Terminal-Bench** (external) | Imported from the **TB 2.0** leaderboard (tbench.ai) | As above, but TB 2.0 tasks with mixed agents: Claude Code, Codex CLI, Terminus and Goose | Accuracy mean | Public, Apache-2.0 | Low | Docker | Extreme (gpt-oss-20b 3.1%). ⚠ **Version mismatch**: Epoch's data is TB 2.0, last run 2026-05-14, while its review covers **TB 4.0.0 (Flawed, Sep 4, 2026**; "10 of the defective tasks have pending updates") |
| **Aider Polyglot** (external) | Imported from aider.chat | 225 Exercism exercises in C++, Go, Java, JS, Python and Rust. Unit tests; the second try gets the test errors | % correct after the 2nd attempt | Public. ⚠ License unverified: the `Aider-AI/polyglot-benchmark` repo was not found via the API (the exercises are Exercism-derived) | Low (static) | Toolchains for all 6 languages (Aider ships a Docker image) | **Extreme.** gpt-4o-mini scores 3.6% and gemma-3-27b 4.9%. ⚠ **Frozen**: the last evaluation was 2025-10-03 |
| **FrontierCode 1.1 / 2.0** (external) | Imported from Cognition | Main = the 100 hardest tasks. Rubric score at best effort, mean@5 | Main score | Private | High | Vendor harnesses | Extreme. ⚠ Review verdicts: 1.1 and 2.0 are both "Not enough info" |
| **FrontierSWE** (external, in ECI) | Imported from frontierswe.com | ⚠ Task spec not verified. CSV columns are Implementation / Performance / Research, Best@5 / Worst@5, and average hours | Score | ⚠ Unverified | — | — | Extreme. The lowest entry is Inkling at 4.1% |
| **CursorBench 4.0** (external) | Imported from cursor.com | ⚠ Task count not published. Reported since 2026-09-10; 3.x is archived | Correctness | Private (vendor) | High | Vendor | Extreme (the lowest is 21%, from frontier models) |
| **DeepSWE v1.1** (external) | Imported from Datacurve | 113 tasks, 91 repos, 5 languages. mini-SWE-agent, 4 runs. Reviewed **Flawed** (Sep 7, 2026; ≥23 of 113 tasks broken) | pass@1 / pass@4 | ⚠ Unverified | — | Docker | Extreme. ⚠ The export's newest model was released 2026-09-03, so updates may have stopped |
| **SciCode** (external) | Imported from AA | As in section A | — | — | — | — | ⚠ The export contains models released up to **2026-11-10**, even though AA tags SciCode Legacy and removed it in v5.0. Check whether AA still runs it |
| **Text Arena (Coding)**, formerly WebDev Arena | Imported from arena.ai | Pairwise human votes | Bradley–Terry score | Public votes | N/A (live) | None | Not a pass/fail metric. ⚠ The export's "Last updated" column says 2026-01-05, but it contains models released up to 2026-10 |
| Adjacent | — | GSO (OPT@1, OpenHands), ALE-Bench, AlgoTune, WeirdML v3, PostTrainBench, ExploitBench, Cybench, METR Time Horizons, TheAgentCompany, LiveBench (coding subscore) | — | — | — | — | All extreme except LiveBench. GSO: GPT-4o scores 0.0%. ⚠ Stale: Cybench (2026-02), AlgoTune (2026-03), ExploitBench (2026-04), LiveBench and TheAgentCompany (2025) |

**Not on Epoch:** LiveCodeBench, SWE-bench Pro data (review only), SWE-bench Multilingual and SWE-Lancer. The first three pages 404; SWE-Lancer is not listed.

### C. Vals AI

| Benchmark (updated) | Task and verifier | Metric | Availability | Contamination | Sandbox | 1.5B floor (lowest score observed) |
|---|---|---|---|---|---|---|
| **Terminal-Bench 4.0** (12/8/2026; Vals Index) | 66 tasks. mini-swe-agent with a single bash tool. Per-task verifier, full suite required, no partial credit | avg@3 of pass@1 | Open source (Academic tag) | Low | **Daytona** sandboxes using the Harbor setup, 8 h per task | Extreme. ⚠ Vals is still on 4.0 while AA has moved to 4.1, so the two are not comparable |
| **Vibe Code Bench v1.1.1** (12/8/2026; Vals Index) | Build a web app from a spec. Modified OpenHands, ≤5 h or 1,000 turns. 20–60 automated tests per app, run by a Browser Use agent, plus a judge review of failures. Since v1.1.1 (Nov 23, 2026) a test passes only if every substep passes | Mean share of passing tests per app | **Proprietary / private** test set. ⚠ Spec count not stated (paper arXiv 2603.04601) | High | **Docker-in-Docker** with self-hosted Supabase, Stripe test mode and MailHog | Extreme. ⚠ The best-AI-for-coding article still shows 93.77% on "v1.1"; the current v1.1.1 top score is 83.52% |
| **Vibe Code Bench 1-100 v1.1** (12/3) | 50 scenarios of up to 10 dependent iterations each. The score is the consecutive passing prefix; a GPT-6 Luna browser agent grades and Claude Sonnet 5.5 reviews failures | Mean fraction | Proprietary | High | OpenHands V1 environment, 10 h budget | Extreme. The lowest is MiniMax-M3.1-Flash at 19.8%, but all 12 entries are large models |
| **Code Migration v1.1** (12/2; Vals Index) | 30 CLI repos × 4 target languages = 120, plus 10 COBOL. Hidden behavior tests (about 100–400 per migration) run on the submitted Dockerfile. An anti-cheat check catches wrapping the original binary or hardcoding outputs. Pi harness | Hidden-test pass rate (CLI weighted 3× COBOL) | Proprietary | High | Offline, Docker build | Extreme. The lowest is Inkling at 8.8% |
| **ProgramBench** (12/3) | 200 public tasks: rebuild a program from an execute-only binary and a spec. Hidden behavioral tests, each in a fresh container. mini-SWE-agent, 1,000 steps, 6 h | **Fully Resolved** (all tests pass). Also reported: Almost (≥95%) and Raw Pass Rate | Public tasks. `facebookresearch/programbench` is **MIT** (arXiv 2605.03546) | Medium (hidden tests) | Offline containers | **Floor already reached: 33 of 68 frontier-class models score 0.00%**; the top is 19%. Use Raw Pass Rate if anything |
| **SkillsBench** (12/3) | Public SkillsBench tasks, run with and without curated skills. OpenHands-CLI, 3 trials | Accuracy | Public. `benchflow-ai/skillsbench` is **Apache-2.0** | Low | ⚠ Not stated | Very high. The lowest is Mercury 2.5 at 18.1% with skills |
| **IOI v2** (12/8) | OpenCode agent, C++20, no internet. Official tests and grader withheld until the attempt ends. Subtask scoring out of 100. Mean of 6 problems per year, averaged over 3 years | Score | Academic. ⚠ Which years are used is not verified; IOI problems and tests are public after each contest | Low to medium | Isolated sandbox | Extreme. The top two score 100%, so it is also near ceiling |
| **SWE-bench Multimodal** (12/2) | JavaScript issues with screenshots. mini-swe-agent, **no network**. Graded by the upstream SWE-bench harness running repo tests | Accuracy | Academic (Princeton/Stanford; harness MIT) | Low (static) | Per-task sandbox; Docker images upstream | Very high. The lowest is Mistral Large 4 Preview at 33.1%. ⚠ Vals uses "480 test tasks from 11 repos"; check this against the upstream test-split count |
| **CyberBench v1.1** (12/3) | 60 PoC and 56 Patch tasks built from OSS-Fuzz/ARVO. A PoC must crash the vulnerable build but not the fixed one. A patch must compile, stop the PoC, and pass hidden holdout checks | Accuracy | Proprietary | High | Offline sandboxes | Extreme |
| **SWE-bench Verified** (archived 9/1/2026) | 500 tasks, Docker, unit tests | % resolved | Public | Low ("saturated"; top score 97%) | Docker | High |
| **LiveCodeBench** (archived 9/1/2026) | v6, "over 1000" problems from May 2023 to 2025. Hidden tests | Accuracy | Public | Frozen (not rolling as Vals runs it) | Execution only | Moderate |

---

## 2. Audit flags

1. **Version splits.**
   - Terminal-Bench: AA uses **4.1**, Vals **4.0**, and Epoch's data is **2.0** (with a review of 4.0.0).
   - FrontierCode: AA uses **AA 2.0** (132 tasks); Epoch imports Cognition's 1.1 and 2.0 separately.
   - Vibe Code Bench: **v1.1.1** is current; v1.1 is archived.
   - Scores across these versions are not comparable.
2. **Retired or legacy, but still listed or exported:**
   - SciCode on AA is Legacy and Under review, yet Epoch's import includes models up to Nov 2026.
   - LiveCodeBench is legacy on AA and archived on Vals.
   - SWE-bench Verified is archived on Vals; on Epoch it is Flawed, out of ECI, and its newest model was released 2026-06.
   - Aider Polyglot on Epoch is frozen at 2025-10.
3. **Benchmark-review verdicts (Epoch reviews index):**

   | Benchmark | Verdict | Date |
   |---|---|---|
   | SWE-bench Verified | Flawed | Sep 3, 2026 |
   | SWE-Bench Pro | Flawed | Sep 1, 2026 |
   | Terminal-Bench 4.0.0 | Flawed | Sep 4, 2026 |
   | DeepSWE v1.1 | Flawed | Sep 7, 2026 |
   | FrontierCode 1.1 | Not enough info | Sep 11, 2026 |
   | FrontierCode 2.0 | Not enough info | Nov 11, 2026 |
   | CursorBench 4.0 | Not enough info | Oct 26, 2026 |
   | ExploitBench | Verified | — |
   | PostTrainBench | Verified | — |

4. **License caveats:**
   - The licenses above are those of the harness repos. HF dataset license tags are **missing** for SWE-bench Verified, SWE-bench Multimodal, SWE-bench Pro and the upstream SWE-Atlas-QnA.
   - The LiveCodeBench HF tag is just "cc".
   - Epoch's export is CC BY 4.0, but "questions and answers are the property of their respective creators."
5. **Unverified items:** the Vibe Code Bench spec count, which IOI v2 years are used, FrontierSWE task details, the SkillsBench sandbox, the AA Intelligence Index changelog wording, and the R1-Distill-1.5B LiveCodeBench figure (from memory).

## 3. What this means for a 1.5B compact model

- **Locally reproducible, with any measurable signal at 1.5B:**
  - **LiveCodeBench**, using a post-cutoff date window. This is the only option with a real chance of a non-trivial score, but no tracker updates it anymore.
  - **SciCode subproblem accuracy**, with low single digits expected.
  - **Aider Polyglot** and **SWE-bench Verified** will most likely sit around 0–5%.
- **Effectively zero at 1.5B, and therefore non-discriminative:** everything agentic or long-horizon. That covers Terminal-Bench (all versions), TB-Science, MirrorCode, ProgramBench (even frontier models are often at 0), FrontierCode, DeepSWE, the Vibe Code Bench variants, Code Migration and IOI. To get gradient signal from these, use partial-credit variants such as ProgramBench Raw Pass Rate or SciCode subproblems, rather than headline binary metrics.

**Primary sources**
- Artificial Analysis:
  - [Intelligence Index methodology](https://artificialanalysis.ai/methodology/intelligence-benchmarking)
  - [Coding Agent Index methodology](https://artificialanalysis.ai/methodology/coding-agents-benchmarking)
  - [Evaluations index](https://artificialanalysis.ai/evaluations)
  - [SciCode](https://artificialanalysis.ai/evaluations/scicode)
  - [LiveCodeBench](https://artificialanalysis.ai/evaluations/livecodebench)
  - [Terminal-Bench 4.1](https://artificialanalysis.ai/evaluations/terminalbench-4-1)
  - [FrontierCode-AA 2.0](https://artificialanalysis.ai/evaluations/frontiercode-2-0)
- Epoch AI:
  - [Benchmarking hub](https://epoch.ai/benchmarks)
  - [Benchmark search](https://epoch.ai/benchmarks/search)
  - [Reviews index](https://epoch.ai/data/benchmark-reviews-documentation/included-benchmarks)
  - [SWE-bench Verified](https://epoch.ai/benchmarks/swe-bench-verified) and [its review](https://epoch.ai/benchmarks/swe-bench-verified/review)
  - [Terminal-Bench 4 review](https://epoch.ai/benchmarks/terminal-bench-4/review)
  - [SWE-Bench Pro review](https://epoch.ai/benchmarks/swe-bench-pro/review)
  - [DeepSWE review](https://epoch.ai/benchmarks/deepswe/review)
  - [MirrorCode](https://epoch.ai/benchmarks/mirrorcode)
  - [Terminal-Bench](https://epoch.ai/benchmarks/terminal-bench)
  - [Aider Polyglot](https://epoch.ai/benchmarks/aider-polyglot)
  - [FrontierCode](https://epoch.ai/benchmarks/frontiercode)
  - [CursorBench](https://epoch.ai/benchmarks/cursorbench)
  - [Text Arena (Coding)](https://epoch.ai/benchmarks/webdev-arena)
  - [Use this data](https://epoch.ai/benchmarks/use-this-data) and the [data ZIP](https://epoch.ai/data/benchmark_data.zip)
- Vals AI:
  - [Benchmarks index](https://www.vals.ai/benchmarks)
  - [Terminal-Bench 4.0](https://www.vals.ai/benchmarks/terminal-bench-4)
  - [Vibe Code Bench v1.1.1](https://www.vals.ai/benchmarks/vibe-code-v1-1-1)
  - [VCB 1-100 v1.1](https://www.vals.ai/benchmarks/vcb-1-100-v1-1)
  - [Code Migration v1.1](https://www.vals.ai/benchmarks/code-migration-v1-1)
  - [ProgramBench](https://www.vals.ai/benchmarks/programbench)
  - [SkillsBench](https://www.vals.ai/benchmarks/skillsbench)
  - [IOI v2](https://www.vals.ai/benchmarks/ioi)
  - [SWE-bench Multimodal](https://www.vals.ai/benchmarks/swebench-multimodal)
  - [Terminal-Bench-Science](https://www.vals.ai/benchmarks/terminal-bench-science)
  - [CyberBench v1.1](https://www.vals.ai/benchmarks/cyber)
  - [Vals Index](https://www.vals.ai/benchmarks/vals_index)
  - [SWE-bench Verified (archived)](https://www.vals.ai/benchmarks/swebench)
  - [LiveCodeBench (archived)](https://www.vals.ai/benchmarks/lcb)
  - [Best AI for coding](https://www.vals.ai/content/best-ai-for-coding)
- Papers and datasets:
  - [ProgramBench (arXiv 2605.03546)](https://arxiv.org/abs/2605.03546)
  - [MirrorCode (arXiv 2606.30182)](https://arxiv.org/pdf/2606.30182)
  - [Vibe Code Bench (arXiv 2603.04601)](https://arxiv.org/pdf/2603.04601)
  - [SWE-Atlas (arXiv 2605.08366)](https://arxiv.org/abs/2605.08366)
  - [SWE-Atlas QnA on Hugging Face](https://huggingface.co/datasets/ScaleAI/SWE-Atlas-QnA/blob/main/README.md)
  - Licenses came from the GitHub and Hugging Face APIs.