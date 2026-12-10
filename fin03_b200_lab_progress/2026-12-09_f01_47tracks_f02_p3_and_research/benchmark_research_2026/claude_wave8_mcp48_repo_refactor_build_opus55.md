# Repo-scale refactoring, library-from-scratch, migration, build-repair and code-review benchmarks (2024–2026): read-only research report

Every suite in scope has a definite verdict on whether it can run without Docker. For Python 3.12 with gcc 15.2 and no Docker, only five suites can produce a deterministic score: BigCodeBench, BigCodeBench-Hard, ClassEval, EvoCodeBench and part of Commit0. Even those need an older Python interpreter rather than the host's 3.12. The agentic suites (FeatureBench, SWE-PolyBench, SWE-Lancer, BuildBench, CompileBench) all require Docker. For 1.5B–8B models, BigCodeBench-Full is the only suite in this set with published scores and a usable spread between model sizes. Most of the others sit near zero at this size.

How sure each claim is:
- **✅** I fetched and read the primary source (arXiv page or HTML, the GitHub README or file, or the Hugging Face card).
- **⚠️** It comes from a secondary source or a search snippet only, or it is my own inference.
- **❓** I looked and could not find it.

Where I looked: arXiv abstract and HTML pages; GitHub READMEs and raw files; Hugging Face dataset cards; `bigcode-bench.github.io/results-hard.json`; the Seed-Coder and Qwen2.5-Coder reports. No files were created or edited.

---

## 1. Benchmark inventory

| Benchmark | arXiv | Size | Oracle | Docker | License (code / data) |
|---|---|---|---|---|---|
| **Commit0** | [2412.01769](https://arxiv.org/abs/2412.01769) ✅ | 54 libraries; lite = 16. About 10.4k tests in lite, by my sum of the paper's Table 2 ⚠️ | pytest pass rate per library | Paper: one Docker image per library. CLI default backend is Modal ✅ | MIT ✅ / HF card has no license ✅ ([HF](https://huggingface.co/datasets/wentingzhao/commit0_combined)) |
| **BigCodeBench** | [2406.15877](https://arxiv.org/abs/2406.15877) ✅ | 1,140 tasks; Complete and Instruct; HF splits v0.1.0_hf–v0.1.4 ✅ | Unit tests, timeout scaled to the reference solution's runtime | **Optional**: `--execution local` works without Docker, "regardless of the risks" ✅ | Apache-2.0 / Apache-2.0 ✅ |
| **BigCodeBench-Hard** | same | 148 tasks (added in v0.1.8, 2024-07-18) ✅ | same | same | same |
| **ClassEval** | [2308.01861](https://arxiv.org/abs/2308.01861) ✅ | 100 classes, 410 methods, about 33.1 tests per class ✅ | unittest | Not mentioned ✅ | MIT / **CC BY-NC 4.0** ✅ |
| **EvoCodeBench-2403** | [2404.00599](https://arxiv.org/abs/2404.00599) ✅ | 275 samples, 25 repos ✅ | pytest inside the real repo (code swapped in, run, then restored); Recall@k | Optional image (`Shooter492/deveval-evocodebench-docker`) ✅ | Apache-2.0 ✅ |
| **DevBench / DevEval** | [2403.08604](https://arxiv.org/abs/2403.08604) ✅ | 22 repos; Python, C/C++, Java, JS; 5 lifecycle stages ✅ | Tests, plus an LLM judge for the design stage | Optional ✅ | Apache-2.0 / CC BY 4.0 ✅ |
| **RefactorBench** (ICLR'25) | [2503.07832](https://arxiv.org/abs/2503.07832) ✅ | 100 multi-file tasks, 9 Python repos ⚠️ (count from search snippet) | Custom AST unit tests | Recommended (SWE-agent setup) ✅ | Per component; **Ansible is GPLv3** ✅. Repo archived 2026-09-15 ⚠️ |
| **MigrationBench** (Amazon) | [2505.09569](https://arxiv.org/abs/2505.09569) ✅ | 5,102 full / 300 selected / 4,814 utg (Java 8 → 17/21, Maven) ✅ | `mvn clean verify`, class-file major version, test invariance | Recommended; a local mode needs JDK 17 + Maven 3.9.6 ✅ | Apache-2.0; source repos are MIT or Apache ✅ |
| **PyMigBench** | No arXiv ID found ❓ (MSR 2023, Islam et al. ⚠️) | 321 migrations; only **25** have covering tests ⚠️ | Diff match plus client tests | ❓ | ❓ |
| **BuildBench** (C/C++) | [2509.25248](https://arxiv.org/abs/2509.25248) ✅ (TMLR) | 385 full / 149 compilable / 70 validation ✅ | Expected binary names; Strict and Flexible scores | **Required** ✅ | MIT ✅ |
| **CompileBench** (Quesma) | No arXiv (blog) | Task count not stated ❓ | Tests on the built binary (e.g. version, HTTP request) | **Required** (Harbor) ✅ | MIT ✅ |
| **EnvBench** | [2503.14443](https://arxiv.org/abs/2503.14443) ✅ | 329 Python + 665 JVM repos ✅ | Static missing-import check (Python); compile check (JVM) | Not stated ❓ | ❓ |
| **Repo2Run** | [2502.13681](https://arxiv.org/abs/2502.13681) ⚠️ | 420 Python repos ⚠️ | pytest collection | Builds Docker images ⚠️ | ❓ |
| **"RepoBuild"** | ❓ Not found under that name | — | — | — | — |
| **FeatureBench** (ICLR'26) | [2602.10975](https://arxiv.org/abs/2602.10975) ✅ | 200 tasks, 24 repos, 3,825 environments; Fast = 100; Lite ≈ 30 (inferred from score granularity) ⚠️ | Execution; %PASSED and %RESOLVED | **Required** ✅ | MIT ✅ |
| **SWE-PolyBench** | [2504.08703](https://arxiv.org/abs/2504.08703) ✅ | 2,110 / PB500 / Verified 382 (Java, JS, TS, Python) ✅ | Instance-level tests | **Required** (GHCR instance images) ✅ | MIT (repo) ✅; paper CC BY-NC-ND ✅ |
| **SWE-Lancer** | [**2502.12115**](https://arxiv.org/abs/2502.12115) ✅ | 1,488 tasks ($1M); Diamond = 502 tasks ($500,800) ⚠️ | End-to-end Playwright tests; manager-choice tasks | Required ⚠️; repo moved into `openai/preparedness` ✅ | ❓ |
| **SWR-Bench** (code review) | [2509.01494](https://arxiv.org/abs/2509.01494) ✅ | 1,000 verified PRs ✅ | LLM judge (about 90% agreement with humans) ✅ | Not needed (no execution) | Paper CC BY 4.0; data ❓ |
| **SWE-CARE / CodeFuse-CR-Bench** | [2509.14856](https://arxiv.org/abs/2509.14856) ⚠️ | 1K–10K items (HF tag) ⚠️ | Localization, n-gram overlap, LLM judge ⚠️ | Not needed | Apache-2.0 (HF card) ⚠️ |
| **c-CRAB** | [2603.23448](https://arxiv.org/abs/2603.23448) ⚠️ | 184 PRs, 234 verifiable oracles, 56 repos ⚠️ | Verifiable oracles | ❓ | ❓ |

"CodeReviewBench" as an exact name: ❓ not found. The closest are SWR-Bench, SWE-CARE, c-CRAB, Sphinx ([2601.04252](https://arxiv.org/abs/2601.04252) ⚠️) and MCR-Bench ([2608.27442](https://arxiv.org/abs/2608.27442) ⚠️).

---

## 2. Running without Docker on Python 3.12 + gcc 15.2

**Key finding:** none of the suites that can run without Docker can be scored deterministically on the host's Python 3.12 as they ship. Their pinned dependencies need Python 3.10 or older (BigCodeBench, ClassEval) or are unspecified per repo (EvoCodeBench). The workable route is a separate, non-root Python per suite, for example a standalone CPython 3.10 installed by uv (⚠️ my recommendation, not documented by any of these projects).

| Suite | Verdict | Blockers and evidence |
|---|---|---|
| **BigCodeBench / Hard** | **Feasible, with a Python 3.10 environment** | The Docker image is `python:3.10-slim` ✅. Pins include `numpy==1.21.2`, `scipy==1.7.2`, `tensorflow==2.11.0`, `numba==0.55.0` and `matplotlib==3.7.0` ✅. None of these have cp312 wheels ⚠️ (from release history; not re-checked on PyPI). Building them from source with gcc 15, which defaults to C23, will probably fail ⚠️. The image also installs apt packages (`r-base`, `libgdal-dev`, `python3-tk`) ✅; without root, the tasks that depend on them fail even for the reference solution. Fix: run `--check-gt-only` first, freeze the set of tasks whose reference passes, and report that denominator. Documented flakiness is about 0.2% on Full and 0.6% on Hard ✅. Some tasks use the network (`requests`, `wikipedia`) ⚠️, so turn networking off or exclude them. Do **not** follow the README's `rm -rf /tmp/*` cleanup on a shared host ✅. |
| **ClassEval** | **Feasible** | Pure Python with unittest; no Docker mentioned ✅. The requirements pin `torch~=1.10.2`, `numpy~=1.22.4` and `pandas~=1.4.2` ✅, which means Python ≤3.9 or 3.10 ⚠️. torch and transformers are probably only needed for generation, not scoring ⚠️ (not verified). The data license is non-commercial. |
| **EvoCodeBench-2403** | **Feasible but fragile** | Needs 25 per-repo dependency environments installed with pip, and pytest ✅. Python versions per repo are unspecified ❓. The harness edits source files in place, so samples from the same repo cannot run in parallel ✅. Per-repo venvs are workable. |
| **Commit0** | **Partly feasible** | Each dataset row lists `python` (3.10, 3.11 or 3.12), `pre_install` (apt packages), `pip_packages`, `install` and `test_cmd` ✅, so a per-library venv can be rebuilt. Libraries whose `pre_install` needs apt require root or prebuilt system libraries; which ones these are ❓. The paper's numbers were produced in Docker ✅, so a venv run has to be checked against the reference implementation scoring 100% before it can be compared. |
| **DevBench** | Python subset feasible | Docker is optional ✅. The C/C++, Java and JS repos need toolchains, and one Java repo needs a TMDB API key ✅. The design stage uses an LLM judge, which is not deterministic. |
| **RefactorBench** | Probably feasible ⚠️ | Its oracle is AST-based, so it may not need to run the repo's code (inference). Docker is "recommended" ✅. |
| **MigrationBench** | Feasible without root ⚠️ | Local mode needs JDK 17 and Maven 3.9.6 ✅; both can be unpacked into a home directory (inference). Fetching from Maven Central breaks determinism unless a local mirror is used. |
| **FeatureBench, SWE-PolyBench, SWE-Lancer, BuildBench, CompileBench, Repo2Run** | **Need Docker** | All are documented as requiring Docker or their own Docker images ✅ (SWE-Lancer ⚠️). |
| **SWR-Bench, SWE-CARE** | Run without Docker, but not deterministic | Scoring uses an LLM judge. |

**Proof that a harness without Docker is valid:**
1. Feed the reference solutions through it. The pass rate should be 100% on the frozen task set; record the excluded tasks and why.
2. Run the same predictions twice and compare result-file hashes. Differences should be no larger than the documented flake rate.

---

## 3. Small-model scores (1.5B–8B) and whether they separate models

### Scores found

| Model | BCB-Complete Full / Hard | BCB-Instruct Full / Hard | Source |
|---|---|---|---|
| Qwen2.5-Coder-1.5B (base) | 34.6 / 9.5 | — | [Qwen2.5-Coder report, Table 5](https://arxiv.org/abs/2409.12186) ✅ |
| Qwen2.5-Coder-7B (base) | 45.8 / 16.2 | — | Table 5 ✅ |
| Qwen2.5-Coder-1.5B-Instruct | — | 32.5 / 6.8 | Table 16 ✅ |
| Qwen2.5-Coder-7B-Instruct | 48.8 / 20.3 ([Seed-Coder, Table 7](https://arxiv.org/abs/2506.03524)) ✅ | 41.0 / 18.2 | Table 16 ✅ |
| Qwen3-8B (non-thinking) | 51.7 / 23.0 | ❓ | Seed-Coder, Table 7 ✅ |
| Leaderboard, Hard only (complete / instruct) | Qwen2.5-1.5B-Instruct 4.7 / 1.4 · Qwen2.5-7B-Instruct 16.2 / 12.2 · Qwen2.5-Coder-1.5B-Instruct 6.1 / 5.4 · Qwen2.5-Coder-7B-Instruct 20.3 / 20.3 | | [results-hard.json](https://bigcode-bench.github.io/results-hard.json) ✅ |
| **Not found** ❓ | Qwen3-1.7B and Qwen3-4B on any suite here; Qwen2.5-1.5B and 7B base models; any Qwen model on ClassEval, EvoCodeBench, Commit0, RefactorBench or MigrationBench | | |

Other small-model numbers on these suites:
- **Commit0 lite, Llama-3.1-8B:** 6.03% at stage 1, then 0.23% after lint feedback and 0.37% after test feedback ✅.
- **EvoCodeBench Pass@1, DeepSeek-Coder-6.7B:** 5.82 with no context, 13.45 with local-file completion, 17.82 with infilling. Qwen1.5-7B scored 4.00 with no context ✅.
- **ClassEval class-level Pass@1:** every older model under 7B scored 3% or less ✅ (from the repo's `pass_at_k_result.json`).
- **Aider code editing, Pass@1:** Qwen2.5-Coder-1.5B-Instruct 28.6, 7B-Instruct 55.6 ✅.

### Which suites separate 1.5B from 8B

- **Usable spread:** BigCodeBench-Full, Complete and Instruct. Scores move from about 33 to about 52 between 1.5B and 8B. One standard error is about 1.4 percentage points at n = 1,140.
- **Borderline:** BigCodeBench-Hard. One standard error is about 3.3 points at p = 0.2 and n = 148, so a ±6.5-point 95% interval. That separates 7B from 1.5B, but not neighbouring 7B models. The general (non-Coder) 1.5B scores 1.4–4.7, which is at the floor.
- **Floor at this size:** ClassEval class-level, EvoCodeBench with no context, Commit0 under feedback, and every Docker-based agentic suite. Evidence for the last group: Qwen3-Coder-30B-A3B resolves 3.3% of FeatureBench Lite ✅, so models of 8B and under will be near 0% ⚠️ (extrapolation). Continuous measures (Commit0 tests passed, ClassEval method-level, FeatureBench %PASSED) are better signals than all-or-nothing resolve rates.
- **Scores disagree across sources:** for Qwen2.5-Coder-7B-Instruct on Instruct-Hard, the report says 18.2 and the leaderboard says 20.3. For 1.5B-Instruct it is 6.8 vs 5.4. The likely cause is a different dataset version or calibration ⚠️. Compare only scores taken from one pinned split and one harness version.

---

## 4. Contamination and licenses

**Contamination**
- **EvoCodeBench-2403 (highest risk):** its repos were created between Oct 2023 and Feb 2024 ✅. Qwen2.5-Coder's GitHub data covers repos created before Feb 2024 ✅, which overlaps that window. Treat it as contaminated for Qwen2.5 and Qwen3.
- **BigCodeBench:** public since 2024-06-18, and its tasks were produced with GPT-4-0613 ✅. Qwen2.5-Coder's 10-gram decontamination names only HumanEval, MBPP, GSM8K and MATH ✅. BigCodeBench is not listed, so it was not explicitly decontaminated.
- **ClassEval (2023) and PyMigBench (pre-2023 migrations):** high risk. The MigrateLib authors themselves flag that PyMigBench predates model training cutoffs ⚠️.
- **Commit0:** the libraries are popular PyPI packages, so memorization from pretraining is likely. The paper's own 10-gram check calls it "not a major factor" ✅.
- **SWE-PolyBench:** the maintainers report submitted patches that closely match the reference solutions ✅.
- **Lowest risk:** FeatureBench (Feb 2026, designed to be refreshed) ✅.

**Licenses**
- **Not for commercial use:** ClassEval's data (CC BY-NC 4.0) ✅.
- **Copyleft:** RefactorBench bundles Ansible (GPLv3) ✅.
- **Unknown:** Commit0's dataset license and SWE-Lancer's license ❓.
- **Permissive:** BigCodeBench and EvoCodeBench (Apache-2.0); DevBench (Apache-2.0 code, CC BY 4.0 data); MigrationBench (Apache-2.0); FeatureBench, SWE-PolyBench, BuildBench and CompileBench (MIT) ✅.
- **Possible terms-of-service issue (not legal advice):** BigCodeBench's tasks were generated with GPT-4 ⚠️, which could matter if they are used as *training* data.

---

## 5. Claims for the Gemini 4 Neon and GPT-6.2 Astra auditors to check

1. **SWE-Lancer's arXiv ID is 2502.12115.** I fetched 2502.12454 and it is an unrelated facial-emotion annotation paper ✅. Check any upstream document that cites 2502.12454.
2. **Seed-Coder Table 7 is BigCodeBench-*Completion* run on instruct models.** It is not Instruct split; the earlier search snippet's reading of the columns was wrong.
3. **The leaderboard and the Qwen2.5-Coder report disagree** on Instruct-Hard (20.3 vs 18.2 for 7B-Instruct, 5.4 vs 6.8 for 1.5B-Instruct). Find the dataset version each used.
4. **Whether BigCodeBench's pins install on Python 3.12** is my inference from release histories. Confirm with `pip download --python-version 3.12 --only-binary=:all:`.
5. **ClassEval's scoring dependencies vs its generation dependencies:** check whether torch and transformers are needed by `classeval_evaluation/`.
6. **Which Commit0 libraries need apt packages** in `pre_install`. Not enumerated (❓).
7. **RefactorBench's 100 tasks and the claim that its AST oracle never runs repo code** are unverified ⚠️.
8. **FeatureBench Lite ≈ 30 tasks** is inferred from score granularity (multiples of 1/30). It is not stated anywhere.
9. **Missing scores:** Qwen3-1.7B and Qwen3-4B on every suite here, and the Qwen2.5 general base models on BigCodeBench. Searched; not found ❓.
10. **BuildBench's 66.4% success rate** comes from a search snippet, and a second source says over 70% ⚠️. The two paper versions may differ.
11. **Repository status:** BigCodeBench was archived 2026-07-20 ✅ and RefactorBench 2026-09-15 ⚠️. Pin commit hashes rather than branches.

---

### Blocked on me
Nothing.

### Changed
Nothing. The task was read-only: no files, repos, checkpoints or GPU were touched.

### Found
- The only deterministic suites that can run without Docker are BigCodeBench (Full and Hard), ClassEval, EvoCodeBench, and Commit0 where a library needs no system packages. Each needs an older Python (3.9–3.10) installed alongside the host's 3.12, because the pinned dependencies predate 3.12.
- For separating 1.5B from 8B models, BigCodeBench-Full is the only suite here with published scores and real spread. BigCodeBench-Hard is borderline, and ClassEval, EvoCodeBench and Commit0 are at the floor.
- EvoCodeBench-2403's collection window overlaps Qwen2.5-Coder's GitHub training data, and ClassEval's data is non-commercial.
- SWE-Lancer's arXiv ID is 2502.12115; 2502.12454 is a different paper.