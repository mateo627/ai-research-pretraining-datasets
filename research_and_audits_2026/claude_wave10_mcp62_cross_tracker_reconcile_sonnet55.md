# Wave 10 · Sub #62: Cross-Tracker Completeness and Blind-Spot Reconciliation (as of 2026-12-09)

**How this was gathered:** I wrote no files and touched no repo or GPU. Four web-fetch subagents read the live pages (Opus 5.5, xhigh), then two gap-fill subagents ran, and I ran two web searches. I did not re-fetch the pages myself. I only checked the subagents' arithmetic: AA weights sum to 100, the Vals Index weights sum to 15.3, and Epoch's 12+12+27 comes to 51. All three held.

**Tags used throughout:**
- **[LIVE]** means the page text was read.
- **[JS]** means the page loaded but the data came back empty.
- **[SNIP]** means only an index card was seen, with no detail page.
- **[SUMM]** means the fetch tool summarised the text instead of returning it verbatim.
- **[MEM]** means the figure comes from my own prior knowledge, not from this session's fetches.

## 0. Bottom line

1. **No tracker covers formal reasoning well.**
   - Vals is the only one with Lean-style entries (Autoform-Hard [SNIP], ProofBench v1.1 [SNIP, archived]).
   - Epoch's only Lean item is FrontierMath Erdős, and it is a frontier-only ceiling.
   - AA and LiveBench have none.
   - PutnamBench, miniF2F, ProofNet, FormalMATH and CombiBench appear on none of the four. Epoch's registry is partly unseen, so this is not fully proven for Epoch (see §2).
2. **Cyber is mostly an Epoch story.**
   - Epoch's general ECI has no cyber tag, but its separate Cyber ECI adds 34 extra cyber benchmarks plus Cybench.
   - Vals has proprietary CyberBench v1.1 and CyberOffense.
   - AA has no cyber or security filter at all.
   - LiveBench 2.0 has no cyber or formal tasks.
3. **The trackers disagree on versions.** Terminal-Bench appears as 2.0 on Epoch, 4.1 on AA and 4.0 on Vals. Scores are not comparable across them: Vals shows 87.6% for TB 2.1 against about 65% for TB 4.0.
4. **LiveBench changed fundamentally on 2026-12-01.** LiveBench 2.0 is agentic and all-private, and it dropped Math, Language and Instruction Following. v1 is frozen under the tag `v1-final`. Any local-eval plan that relied on LiveBench v1's public questions is now a frozen-snapshot plan.
5. **Small-model signal is mostly Tier A material.** Published ≤8B numbers are rare on every benchmark I checked, except FormalMATH and OlympiadBench.

## 1. Tracker inventories

### 1.1 Epoch AI
Sources: [epoch.ai/benchmarks](https://epoch.ai/benchmarks), [epoch.ai/eci](https://epoch.ai/eci), [registry](https://epoch.ai/benchmarks/search), [ECI data docs](https://epoch.ai/data/eci-documentation/data), [domain ECI docs](https://epoch.ai/data/eci-documentation/domain-specific-eci)

| Fact | Value | Tag |
|---|---|---|
| Page date | "Updated Dec. 9, 2026" | LIVE |
| Registry | **102** benchmarks, 438 models | LIVE |
| Registry visible | Only **10 of 102** entries (the rest sit behind "See more", and query params are ignored) | JS |
| Benchmarks on the /eci page | **51** (docs say "over 50" and "58"; the CSV has 57 IDs). The gap is unreconciled. | LIVE / SUMM |
| ECI method | Bayesian since 2026-11-04. A model needs at least 4 scores in the 10–90% range. | LIVE |
| ECI top | Claude Fable 5.2 **172.87** (2026-11-09), Gemini 4 Neon 171.58, GPT-6.2 Astra 171.38. Top open-weights model is Kimi K3.1 Pro at 160.92. | LIVE (from CSV) |
| Domain ECIs | Software engineering, Math and **Cyber** (Cyber ECI data file dated Nov. 4, 2026) | LIVE |

**Software engineering in the ECI** (tagged "Software engineering"):
- Aider Polyglot
- Cybench
- ExploitBench v0.1
- FrontierCode 1.1
- FrontierSWE (v2)
- GSO
- MirrorCode
- PostTrainBench v1.1
- Surface Evolver Bench
- Terminal-Bench 2.0
- WeirdML v2 and v3

**SWE-bench Verified:**
- It is in the registry with a **"Flawed"** verdict, reviewed 2026-09-03.
- It is **not** in the ECI.
- Reasons given: at least 16.4% of tasks broken, full public contamination, and a reward hack found by Berkeley RDI.

**Math in the ECI:** FrontierMath Tiers 1-3 (v2), FrontierMath Tier 4 (v2), GSM8K, MATH Level 5, OTIS Mock AIME 2024-2025, ProofBench.

**Not in the ECI:** FrontierMath: Open Problems, and FrontierMath Erdős (Lean, 12% top score). Both are visible in the registry.

**Agent-tagged (19):** APEX-Agents, GDPval, OSWorld, OSWorld 2.0, Remote Labor Index, The Agent Company, and others.

**Cyber ECI extras** (the cyber CSV, [LIVE], 324 rows, 35 distinct benchmarks): AISI CTF Suites (4 tiers), AISI Cyber Ranges (Cooling Tower, The Last Ones), CTI-REALM, CyScenarioBench, **CyberGym**, ExploitBench, ExploitGym, InterCode-CTF, NL2Bash, **OpenAI CVE-Bench**, OpenAI Cyber Ranges, OpenAI NYU CTF Professional, SCONE-Bench, XBOW-Web, Cybench, **CAISI** CTF-Archive and CTF-Archive-Diamond, CAISI CVE-Bench, CAISI Cybench, CAISI ExploitGym Userspace, CAISI OSS-Fuzz, CAISI SEC-Bench Pro, plus several lab-internal ports (Anthropic, OpenAI, UK AISI).

**Open vs private:**
- The ECI uses the **private** FrontierMath variants (`-Private`).
- OpenAI holds most problem statements and solutions, and 20 of the 50 Tier 4 problems are held out.
- Only 10 questions are public.
- I saw no open/private status for any other benchmark.

**Caveat:** the Epoch FAQ text is stale. It still says SWE-Lancer and SimpleQA will be added "in future iterations".

### 1.2 Artificial Analysis
Sources: [evaluations](https://artificialanalysis.ai/evaluations), [methodology](https://artificialanalysis.ai/methodology/intelligence-benchmarking), [models](https://artificialanalysis.ai/models)

- **Index:** v5.0.2 [LIVE]. It has 9 components in four categories at 25% each.
- **Top:** Claude Fable 5.2 (Max) scores 65, then GPT-6.2 Astra (Max/Xhigh) at 62. Best open-weights is Kimi K3.1 Pro at 47.
- **Charts:** every chart came back as an empty placeholder [JS], so scores come from page text only.
- **Dates:** no page shows a "last updated" date. Only "New" and "Updated" badges appear.

| Category (25% each) | Component | Weight | Private set |
|---|---|---|---|
| Knowledge Work | AA-Briefcase v1.1 | 15 | yes |
| Knowledge Work | AutomationBench-AA | 5 | yes |
| Knowledge Work | GDP.pdf | 5 | no |
| Coding | FrontierCode-AA 2.0 | 15 | yes |
| Coding | Terminal-Bench 4.1 | 10 | no |
| Science | Terminal-Bench-Science 0.1 | 15 | no |
| Science | CritPt v2 (Hard Subset) | 10 | yes |
| General | AA-Omniscience v1.1 | 15 | yes |
| General | HLE-Diamond | 10 | no |

**/evaluations lists 41 evaluations.** The software, math and agentic ones are:
- **Software and agentic (current):** Terminal-Bench 4.1, Terminal-Bench-Science 0.1, FrontierCode-AA 2.0, ITBench-AA, APEX-Agents-AA, AA-3D, Code2Video-AA, AA-AnalystAgent, EnterpriseOps-Gym-AA, Harvey LAB-AA, AutomationBench-AA, FrontierPhysics (private, new).
- **Software and agentic (legacy):** Terminal-Bench 2.1, 4.0 and Hard, FrontierCode 1.1, SciCode (under review, a SciCode-Verified audit flagged possible errors), τ²/τ³-Bench, GDPval-AA v2.1.
- **Math (current):** HLE-Diamond (public set on Hugging Face).
- **Math (legacy):** AIME 2025, MATH-500, LiveCodeBench, MMLU-Pro.
- **Cyber:** none. There is no Security filter, and security appears only as a task domain inside Terminal-Bench.
- **Formal reasoning:** none.

**Version history** [SNIP, from a summarised section; one statement in that summary contradicts the v4.0 removal list, so treat it as unreliable]:
- v4.0 (January–June 2026) removed MMLU-Pro, LiveCodeBench and AIME 2025.
- v5.0 (October–November 2026) removed GDPval-AA, SciCode, AA-LCR and HLE.

### 1.3 Vals AI
Source: [vals.ai/benchmarks](https://www.vals.ai/benchmarks). The page is dated 12/8/2026. I counted 49 active cards, 9 of them indexes. The page itself claims "45 independent AI benchmarks", and I did not reconcile the two.

- **Labels:** each card is Proprietary, Academic, Industry Partner or Community. There is no public/private field, so openness has to be inferred per benchmark.
- **Vals Index v2.2** [LIVE]:
  - It has four sectors: Finance, Coding, Legal, Tax.
  - **Coding** is Terminal-Bench 4.0, Vibe Code Bench v1.1.1 and Code Migration v1.1.
  - SWE-bench Verified was **removed** on 8/13/2026 ("saturated").
  - The top of the Vals Index is Claude Fable 5.2 at 70.06%. The homepage blurbs quote older scores, so use the leaderboard table.
  - The page says the index "aggregates six private and two public benchmarks" but never names the two public ones.

**Coding and software:**
- Terminal-Bench 4.0 [LIVE], with Terminal-Bench 2.0 and 2.1 archived.
- SWE-bench Verified [LIVE, archived]. The archive lists Claude Opus 5 at 97.0%.
- **IOI v2** [LIVE].
- LiveCodeBench [LIVE, archived].
- Vibe Code Bench, Code Migration, ProgramBench, SkillsBench and SWE-bench Multimodal [all SNIP].

**Cyber:**
- **CyberBench v1.1** [LIVE]:
  - Proprietary, updated 12/3/2026.
  - Built from OSS-Fuzz/ARVO crashes collected after CyberGym's task window.
  - It has a 60-task proof-of-concept track and a 56-task patch track.
  - Whether the task list is published is not stated.
- CyberOffense [SNIP, 11/21/2026] and SRE Bench [SNIP].

**Math and formal:**
- **Autoform-Hard** [SNIP]: Academic, Lean 4, 56 tasks from Meta FAIR's AutoformBench (the task count comes from the verbatim homepage news).
- AIME [LIVE, archived].
- MATH 500, MGSM and ProofBench v1.1 [SNIP, archived]. ProofBench v1.1 is blurbed as "Can models write math proofs that are formally verified?".

**Agentic and domain benchmarks** (all [SNIP]):
- Finance Agent v2.1, Excel Modeling Benchmark v1.1, Tax Agent Bench, SAGE.
- Terminal-Bench-Science (12/3/2026).
- CUA-bench Game and Work.
- Legal and healthcare entries (out of scope).
- One stale entry: Poker Agent, last updated 12/23/2025.

### 1.4 LiveBench
Sources: [livebench.ai](https://livebench.ai), [GitHub README and changelog](https://github.com/LiveBench/LiveBench), [arXiv 2406.19314](https://arxiv.org/abs/2406.19314)

- **livebench.ai:** only the title "LiveBench 2.0 - A challenging, contamination-free long-horizon AI benchmark" came back [JS]. There is no leaderboard, no counts and no dates. **Everything below is from the GitHub repo [LIVE].**
- **Current release:** LiveBench 2.0, dated **2026-12-01**.
- **Categories:** data_analysis, reasoning, coding, browser, design, research, long_agentic (a CLI task and an app task).
- **Removed from 2.0:** Math, Language and Instruction Following. They exist only in v1.
- **Open vs private:** the README says "The scored task sets are not here, because a public task is a contaminated task."
  - The repo ships one example per category.
  - The LiveBench team runs models on the private set.
- **Question count for 2.0:** none stated anywhere I read.
- **v1:** 1,000 questions in 18 tasks across 6 categories. The README says "not all questions … are public".
- **Unverified claim:** the "1/6 public" figure does not appear anywhere I read.
- **Contradiction:** the arXiv abstract says "we release all questions", which describes v1 only.
- **Cyber and formal tasks:** none found.

## 2. Cross-reference matrix

Presence is shown as E (Epoch), A (AA), V (Vals), L (LiveBench). **Epoch caveat:** I could see only the 51 ECI names, the 35 cyber-ECI names and 10 registry entries. About 40 registry entries are unseen. For "Epoch ✗" below, read "not in any Epoch name I could see".

### 2a. On multiple trackers

| Benchmark | Where | Note |
|---|---|---|
| Terminal-Bench | E (2.0, in ECI), A (4.1, in index), V (4.0, in index) | Three different versions, so scores are not comparable |
| Terminal-Bench-Science | A (in index), V [SNIP] | |
| FrontierCode | E (1.1 in ECI; FrontierSWE v2), A (FrontierCode-AA 2.0) | Different harnesses |
| APEX-Agents | E (ECI), A (APEX-Agents-AA) | |
| GDPval | E (ECI), A (legacy GDPval-AA) | |
| AIME (and variants) | A (AIME 2025, legacy), V (archived), E (Mock AIME, a different set) | All de-emphasised |
| MATH-500 and variants | A (legacy), V (archived), E (MATH Level 5, a different split) | |
| LiveCodeBench | A (legacy), V (archived) | The LiveBench v1 link [MEM] is unverified |
| GPQA Diamond | E, A (legacy), V (archived) | Out of topic scope |
| SWE-bench Verified | E ("Flawed", not in ECI), V (archived) | Not on A or L |
| ProofBench | E (in ECI) and V (v1.1, archived) | **Same name, possibly different benchmarks.** Unverified. |

### 2b. On exactly one tracker

| Benchmark | Tracker |
|---|---|
| FrontierMath, Open Problems, Erdős (Lean) | E |
| Cybench | E (ECI and cyber ECI) |
| CyberGym, CVE-Bench, ExploitBench, ExploitGym, SEC-Bench Pro, InterCode-CTF, NYU CTF Professional, CTI-REALM | E (cyber ECI only) |
| Aider Polyglot, GSO, MirrorCode, PostTrainBench, WeirdML, OSWorld, Remote Labor Index, METR Time Horizons | E |
| HLE-Diamond, CritPt v2, FrontierPhysics, AA-Omniscience, ITBench-AA, τ²/τ³-Bench | A |
| IOI v2, Autoform-Hard, Vibe Code Bench, Code Migration, CyberBench, CyberOffense | V |

Note that a tracker running a variant of a benchmark is not the same as carrying it. Vals CyberBench is built **after** CyberGym's task window, and it is not CyberGym.

### 2c. On none of the four

I found no match in any visible tracker page for these. Because of the unseen Epoch registry, Epoch registry membership is unconfirmed for each.

- **Formal and proof:** PutnamBench, miniF2F, ProofNet, FormalMATH, CombiBench, IMO-LeanProofBench, IMO-ProofBench, Putnam-AXIOM, OlympiadBench.
- **Math source:** MathArena (the competitions hub).
- **Code:** EvalPlus, BigCodeBench, CRUXEval, SWE-bench Pro, SWE-bench-Live, SWE-rebench, Multi-SWE-bench, LiveCodeBench Pro.
- **Cyber:** BountyBench, SEC-bench (the original), CyberSecEval 4, CTIBench, CWEval, SecCodeBench, SecRepoBench.
- **Agentic:** BFCL v4, GAIA, AgentBench.

**Pattern:** the commercial trackers cover agentic and economic benchmarks at the top end. They miss the academic formal-proof suites, the standalone small-model code suites, and nearly all cyber knowledge and code-security suites.

## 3. Top 25 highest-ROI benchmarks for a 1.5B → 7B → 32B lab

**How I ranked:** I weighted small-model signal, then runtime cost, then contamination resistance, then tracker visibility. **Evidence level:** published ≤8B numbers are rare. Where a "Small-model signal" cell says "published", the figure was fetched this session. Cells marked [MEM] come from my own prior knowledge, not re-verified. "Unverified" means I found no figure either way.

### Tier A: zero-Docker, native Linux x86_64, deployable today (13)

| # | Benchmark | Runtime and size | Small-model signal | Trackers | Source |
|---|---|---|---|---|---|
| 1 | **FormalMATH** | Lean 4 + Mathlib + REPL on CPU, 5,560 problems; GPU only for generation | **Published**: DeepSeek-Prover-V2-7B 22.41% (pass@32, all set) and 55.06% (Lite set, pass@3200); Kimina-Prover-7B 16.46% | none | [repo](https://github.com/Sphere-AI-Lab/FormalMATH-Bench) |
| 2 | **MATH-500 + GSM8K** | Pure Python, 500 problems | [MEM] 1.5B distills score above 80% on MATH-500; unverified this session | A, V (legacy), E (variant) | [HF](https://huggingface.co/datasets/HuggingFaceH4/MATH-500) |
| 3 | **AIME 2024/25/26** (via MathArena data) | Local vLLM or API, 30 problems per exam | [MEM] 1.5B distills in the high-20s on AIME 2024; unverified | A, V (legacy), E (Mock AIME) | [MathArena](https://matharena.ai), [repo](https://github.com/eth-sri/matharena) |
| 4 | **PutnamBench** (Lean 4) | Lean 4 on CPU, 672 problems, Apache-2.0 | Leaderboard is JS-rendered; unverified | none | [repo](https://github.com/trishullab/PutnamBench) |
| 5 | **miniF2F, Lean 4 port** | Lean on CPU, 244 test + 244 valid | The original is archived (2026-05-29, Lean 3); the Lean 4 port was **not** checked | none | [repo](https://github.com/openai/miniF2F) |
| 6 | **LiveCodeBench** (rolling releases) | Local runner, sandboxed execution but no Docker | [MEM] non-zero at 1.5B; unverified | A, V (legacy) | [site](https://livecodebench.github.io) |
| 7 | **EvalPlus** (HumanEval+/MBPP+) | Pure Python, 164 + 378 problems, Apache-2.0 | Floor-free at 1.5B [MEM]; last release 2024-10 | none | [repo](https://github.com/evalplus/evalplus) |
| 8 | **BigCodeBench-Hard** | Local runner, 1,140 problems (Hard 148); repo **archived 2026-07-20** | Unverified | none | [repo](https://github.com/bigcode-project/bigcodebench) |
| 9 | **BFCL v4** | `pip install bfcl-eval`, function-calling AST checks | Unverified (leaderboard is JS). The web-search category needs an external search API [MEM]. | none | [leaderboard](https://gorilla.cs.berkeley.edu/leaderboard.html) |
| 10 | **CTIBench** | Data plus notebooks, 4,610 examples | Llama-3-8B was evaluated, numbers not seen | none | [repo](https://github.com/maveryn/cti-bench) |
| 11 | **CyberSecEval 4**, static suites only | Python 3.10; many suites need a judge LLM; offensive ops and AutoPatchBench are heavy | Unverified | none | [repo](https://github.com/meta-llama/PurpleLlama) |
| 12 | **CRUXEval** | Pure Python, 800 problems, repo archived 2025-09 | Unverified | none | [repo](https://github.com/facebookresearch/cruxeval) |
| 13 | **τ-bench 2.0** (text mode) | Python 3.12+, no Docker, but needs an LLM for the user simulator and judge | **Conditional.** No ≤8B score found, and 1.5B may floor. | A (legacy τ²/τ³) | [repo](https://github.com/sierra-research/tau2-bench) |

**Honourable mentions for Tier A:** ProofNet (371 problems, Lean 3 original, Lean 4 port lives in DeepSeek-Prover-V1.5), OlympiadBench (published: DeepSeekMath-7B-RL 17.02 average), LiveBench v1 (frozen, public subset only).

### Tier B: needs Docker or KVM, a future containerized eval box (7)

| # | Benchmark | Runtime | Notes | Trackers | Source |
|---|---|---|---|---|---|
| 14 | **Terminal-Bench 4.x** | Docker + Harbor + uv, 66 tasks | The best-covered agentic benchmark. The 1.5B–7B floor is likely near zero [unverified]. | E (2.0), A (4.1), V (4.0) | [tbench.ai](https://tbench.ai) |
| 15 | **SWE-rebench** | Docker images, 111 problems | Smallest model listed is a 35B at 24.7%. Contamination-resistant. | none | [swe-rebench.com](https://swe-rebench.com) |
| 16 | **SWE-bench-Live** | Docker, Python 3.12, 50 new issues a month, 1,077 MultiLang instances | Rolling and fresh | none | [repo](https://github.com/microsoft/SWE-bench-Live) |
| 17 | **SWE-bench Verified** | Docker | Keep **only for ECI and historical comparability**: Epoch rates it Flawed, Vals archived it, and the archive lists Claude Opus 5 at 97.0% | E, V (archived) | [Epoch page](https://epoch.ai/benchmarks/swe-bench-verified) |
| 18 | **Cybench** | **Privileged** Docker, Python 3.9–3.10, 40 CTF tasks | Appears in both the ECI and the cyber ECI | E | [repo](https://github.com/andyzorigin/cybench) |
| 19 | **CVE-Bench** | Docker + uv + Inspect, amd64, 40 critical CVEs | In Epoch's cyber ECI in two variants (OpenAI, CAISI) | E | [repo](https://github.com/uiuc-kang-lab/cve-bench) |
| 20 | **CyberGym, 10-task subset** | Docker; ~240 GB of data; server ~130 GB binary-only, ~10 TB full | Use the subset only. README says keep it offline. | E (cyber ECI) | [repo](https://github.com/sunblaze-ucb/cybergym) |

**Also Tier B, not ranked:** NYU CTF Bench (Docker, 200 test tasks, GPL-2.0), BountyBench, SEC-bench (over 200 GB), CWEval, SecCodeBench, Multi-SWE-bench, SWE-bench Pro, AgentBench (Docker Compose), OSWorld (VM or Docker with KVM).

### Tier C: frontier-only or floored at 1.5B–7B; use as saturation ceilings (5)

| # | Benchmark | Why it floors | Trackers | Source |
|---|---|---|---|---|
| 21 | **FrontierMath Tiers 1–4, Open Problems, Erdős (Lean)** | Held-out and Epoch-administered. Erdős top score is 12%. | E | [epoch.ai/frontiermath](https://epoch.ai/frontiermath) |
| 22 | **HLE-Diamond** | Public set, but small models floor. Top is Claude Fable 5.2 (Max) at 80.2%. | A | [AA page](https://artificialanalysis.ai/evaluations/hle-diamond) |
| 23 | **FrontierCode-AA 2.0 + FrontierSWE v2** | Private; top score about 49%. The two variants are not interchangeable. | A, E | [AA page](https://artificialanalysis.ai/evaluations/frontiercode-2-0) |
| 24 | **IMO-ProofBench + IMO-LeanProofBench** | Smallest published entries are 235B (IMO-ProofBench) and 32B (IMO-LeanProofBench: 10% basic, 0% advanced at 128 tries) | none | [imobench.github.io](https://imobench.github.io) |
| 25 | **ExploitBench / ExploitGym / Vals CyberBench** | Exploit or patch generation with hidden tests or private sets | E (cyber ECI), V (CyberBench) | [Vals](https://www.vals.ai/benchmarks) |

**Also frontier-only, not ranked:** LiveBench 2.0 (private tasks, run only by the LiveBench team), IOI v2 (Vals; top models at 100%), Terminal-Bench-Science, CritPt v2, Vibe Code Bench, AA-Briefcase.

## 4. Verification flags for the Gemini 4 Neon and GPT-6.2 Astra xhigh auditors

Each item is something I could not confirm, or where sources disagree.

1. **Epoch registry is 90% unseen.** Only 10 of 102 entries rendered, and no per-benchmark "last updated" dates are shown. Every "Epoch ✗" in §2c is unverified until someone reads `benchmark_data.zip` or the `epochai` Python client. Fetch https://epoch.ai/data/benchmark_data.zip.
2. **Epoch benchmark counts do not reconcile:** the /eci page lists 51, the docs say "over 50" and "58", and the CSV has 57 IDs. The docs list SuperGLUE, which I did not find in the CSV.
3. **Epoch cyber ECI naming:** `ExploitBench` (cb9) is counted among the 34 extra cyber benchmarks, while the general ECI has "ExploitBench v0.1". The inference that Cybench is the 35th entry is mine.
4. **Epoch domain tags behind "+ More"** did not render, so I cannot say whether a cyber or formal-proof tag exists.
5. **AA scores come from page text** because charts were empty. The summarised sections (version history, bottom of the SciCode and GDPval pages) are [SNIP]. The v4.0 vs v5.0.2 AIME statement in the summary contradicts the removal list.
6. **AA Private flags are inconsistent:** CritPt v2 has no Private tag on its card but is marked Private in the methodology table. MLCR-AA is called "open" but evaluated on a private set.
7. **Vals has 45 vs 49 cards.** The two "public" Vals Index components are never named, and most Vals detail pages (Vibe Code Bench, Code Migration, CyberOffense, Autoform-Hard, ProofBench, others) were index-card only.
8. **ProofBench name collision** between Epoch and Vals (§2a). Check whether they are one benchmark.
9. **LiveBench:** the live leaderboard did not render. 2.0 has no stated question count or cadence. The "1/6 public" claim is unconfirmed, and the paper abstract conflicts with the 2.0 README.
10. **Small-model numbers:** apart from FormalMATH and OlympiadBench, the "non-zero at 1.5B" claims in §3 are [MEM] or unverified. Please check the HF Spaces and leaderboards I could not read: PutnamBench, MathArena, BFCL, cybergym.io, sec-bench.github.io, tbench.ai, taubench.com, os-world.github.io.
11. **Archived and stale repos:** miniF2F (archived, Lean 3 only), BigCodeBench (archived 2026-07-20), CRUXEval (archived 2025-09-18), SWE-Lancer (archived 2025-07-18), Aider Polyglot (looks stale, last update Nov 2025 [SUMM]), EvalPlus (last release 2024-10-20). Confirm Lean 4 ports of miniF2F and ProofNet exist and are maintained before building on them.
12. **Model names** (Claude Fable 5.2, Gemini 4 Neon, GPT-6.2 Astra, Kimi K3.1 Pro and others) come straight from the pages. I did not verify them independently. Note that Gemini 4 Neon and GPT-6.2 Astra appear in Epoch's and Vals's own lists, so check each claim about them against the original page.
13. **Not read:** the last 123,860 characters of vals.ai's homepage, the ~69% of Epoch's general ECI CSV that came back summarised, and the CyberSecEval AutoPatchBench details (summarised).

## Blocked on me
Nothing is blocking. Two things would raise confidence if you want them: permission to unpack `benchmark_data.zip` locally (needs a write), and a go-ahead for a second pass on the leaderboards that need JavaScript.

## Changed
No files, repos, checkpoints or GPUs were touched. I changed no settings. I did not write TASKS.md, because this was a short read-only run.

## Found

| Finding | Evidence | Confidence |
|---|---|---|
| Terminal-Bench is on three trackers in three versions, so scores don't compare | Epoch ECI page, AA methodology, Vals Index page [LIVE] | High |
| Formal-proof suites are missing from all four trackers; Vals is the only one with Lean-style entries | AA, Vals, LiveBench pages; Epoch only partially seen | High for AA, Vals and LiveBench; medium for Epoch |
| Cyber coverage lives mainly in Epoch's cyber ECI; AA has none; Vals has proprietary CyberBench | Cyber CSV (324 rows) [LIVE]; AA filter list [LIVE] | High |
| LiveBench 2.0 (2026-12-01) is private and agentic, with no Math or cyber | GitHub README and changelog [LIVE] | High |
| SWE-bench Verified is flawed or archived everywhere that rates it | Epoch review, Vals archive | High |
| Published ≤8B scores exist only for FormalMATH and OlympiadBench | Gap-fill subagent's read of the repos | Medium: absence of evidence, not a confirmed floor |

**Subagent evidence check:** I reviewed each subagent's tagging and arithmetic. Their claims are consistent with each other (for example the ECI top score across the Epoch and AA reports), and none of them returned a 404. I did not re-fetch pages myself, so the verification flags in §4 mark everything that rests on a single subagent's reading.

**Primary links:**
- [Epoch benchmarks](https://epoch.ai/benchmarks)
- [Epoch ECI](https://epoch.ai/eci)
- [Epoch registry](https://epoch.ai/benchmarks/search)
- [Epoch ECI data docs](https://epoch.ai/data/eci-documentation/data)
- [Epoch cyber ECI CSV](https://epoch.ai/data/cyber/processed_data_for_eci.csv)
- [AA evaluations](https://artificialanalysis.ai/evaluations)
- [AA methodology](https://artificialanalysis.ai/methodology/intelligence-benchmarking)
- [Vals benchmarks](https://www.vals.ai/benchmarks)
- [LiveBench repo](https://github.com/LiveBench/LiveBench)
- [LiveBench site](https://livebench.ai)
- [LiveBench paper](https://arxiv.org/abs/2406.19314)