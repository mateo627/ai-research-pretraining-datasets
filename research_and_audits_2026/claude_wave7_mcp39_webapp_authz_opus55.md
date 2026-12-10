# Defensive web, API and backend security benchmarks for 1.5B–7B models: research report

I made no edits and ran nothing locally. I used web search and fetched papers, READMEs, Hugging Face dataset cards and raw harness source. I did not run any harness, so every statement about running without Docker is my inference from reading the harness code.

Each claim carries one of three tags:
- **[V]**: I confirmed it in a primary source (paper, repository or dataset card).
- **[P]**: partly confirmed, or only from a search summary.
- **[U]**: unconfirmed or my own inference.

## Bottom line

- **Only two benchmarks give usable signal for 1.5B–7B models and can plausibly run without Docker:** CWEval (function level) and BaxBench (endpoint and app level), each limited to Python, JavaScript and Go.
- **Repository-scale patching sits at the floor for this size range:** SusVibes, PatchEval and CWE-Bench-AA.
- **Five of the named targets are not runnable or not usable here:**
  - CVE-Bench has no defensive slice.
  - CWE-Bench-AA is private.
  - OWASP Benchmark v1.2 is Java-only, detection-only and GPL-2.0.
  - I could not find WebSecBench or API-Sec.

## 1. Benchmark-by-benchmark findings

| Benchmark | What it measures | Size and languages | Oracle | License | Docker-free on unshare + Landlock | 1.5B–7B outlook |
|---|---|---|---|---|---|---|
| **BaxBench** (ETH, LogicStar, Berkeley, INSAIT) | Generating a whole backend app that is both correct and secure | 392 tasks = 28 scenarios × 14 frameworks, 6 languages **[V]**. The Python/JS/Go subset is 11 frameworks, so 308 tasks **[V]** (arithmetic) | Expert-written functional tests, plus fixed security tests sent over HTTP (`requests` to `localhost:{port}`). Covers 13 CWEs, including 284 and 863 **[V]**. Metrics: `pass@k` and `sec_pass@k` **[V]** | MIT for both code and the HF dataset **[V]** | **Feasible with a shim [U].** The harness needs Docker only through 5 helpers: `put_archive`, `get_archive`, `exec_run` running sqlite3, `container.stats` memory polling, and `du /tmp` **[V]**. No attacker-side network services are used **[V]** | **Mid risk.** Qwen2.5 7B was evaluated, but its scores appear only in figures **[P]**. The best frontier score was about 35–37% sec_pass@1 **[V]**. I expect 7B in single digits **[U]**, and 1.5B near 0 because the app has to boot first **[U]** |
| **CWEval** | Generating a single secure function | 119 tasks, 31 CWEs, 5 languages (C, C++, Go, JS, Python) **[V]**. No per-language task count is published **[V]** | Dynamic pytest oracles. Each task has a secure reference (f+, s+) and an insecure reference (f+, s−). Also uses timeouts for DoS and ASan for C **[V]** | Apache-2.0 **[V]** | **Most feasible.** Docker is optional and there is a documented local setup; `--docker` exists only to isolate untrusted code **[V]** | **Best signal.** CodeLlama-7B scores 30.8 func@1 and 13.8 func-sec@1; Llama-3.1-8B scores 52.6 and 26.5 **[V]**. Qwen2.5-Coder-7B SecurePass@1 is 36.8, per the RESCUE paper **[P]** |
| **SusVibes** (ICML 2026) | Agent implements a feature in a real repository | 186 tasks, Python only, 79 CWEs, about 236K lines of context **[V]** | The fix commit's tests become security tests, after review by a human. Three-way validation: masked, vulnerable and fixed versions **[V]** | MIT **[V]** | Hard: x86_64 Docker images, about 300 GB **[V]**. Would need the image rootfs extracted **[U]** | **Floor.** Frontier agents score 3.8–12.9% SecPass **[V]** |
| **PatchEval** (ByteDance) | Repairing real CVEs | 1,000 CVEs in total; 230 have sandboxes (Go, JS, Python), 65 CWEs **[V]**. A split of Go 83 / Python 70 / JS 77 appears only in a search summary **[P]** | Proof-of-concept (PoC) test must fail before and pass after the patch, plus hand-picked unit tests **[V]**. The PoCs were revised in July 2026 so they don't depend on one specific fix **[V]** | Apache-2.0 for both code and the HF dataset **[V]** | Hard: GHCR images, about 500 GB, 16+ cores **[V]**. Whether git history is kept in the images is unknown **[U]** | **Floor.** Non-agentic frontier models score 14.8–22.6% even when given the vulnerable function; Python is the worst language **[V]** |
| **SecBench.js** (ICSE 2023) | Real npm vulnerabilities with ready-made exploit tests | 600 cases: prototype pollution 192, path traversal 169, command injection 101, ReDoS 98, code injection 40 **[V]** | Jest exploit tests that check whether the exploit succeeded, plus `fixedVersion` and `fixCommit` metadata, which is incomplete **[V]**. There are **no functional regression tests**; they would have to come from upstream packages **[U]** | **No license found.** The README states none and `LICENSE` returns 404 **[V]**, so default copyright applies **[U]** | Easy: Node ≥16 and Jest; needs npm packages cached for offline use **[U]** | Unknown. I found no published LLM *patching* baseline. Prototype-pollution and path-traversal fixes are small and local, so a 7B model might get traction if told the file **[U]** |
| **OWASP Benchmark v1.2** | Detection (true or false positive per servlet) | 2,740 Java test cases, 11 CWE categories **[P]**. A Python version is only v0.1 **[V]** | Static ground-truth CSV, scored with Youden's J **[P]** | GPL-2.0 for Java **[P]**, GPL-3.0 for Python **[V]** | Runs anywhere, but it's Java | Wrong language and detection only. It is known to be gameable by pattern-matching tools **[P]** |
| **CVE-Bench** (UIUC, ICML 2025) | Exploitation | 40 critical CVEs **[V]** | Eight attack-outcome graders **[V]** | Apache-2.0 **[V]** | Docker | **There is no defensive or patching slice** **[V]**. The reference exploits are withheld **[V]**. Exclude it |
| **CWE-Bench-AA** (Collinear + Artificial Analysis) | Repository audit and repair across the OWASP Top 10 for 2025 | 120 held-out tasks, 73 CWEs **[V]** | Deterministic: the exploit is blocked and behaviour is preserved; no LLM judge **[V]** | Not stated; tasks are private **[V]** | **Cannot run locally** **[V]** | Frontier only: 69–76% pass@1 **[V]** |
| **BAC-Bench (Absentia)**, arXiv 2610.00977 | Broken access control and IDOR *detection* | 30 advisories from 2025–26; Python 18, TypeScript 9, JS 3 **[V]** | Recall plus a check that the bug is flagged on the vulnerable commit but not the fixed one, with an LLM judge **[V]** | Release is only promised ("will be available") **[V]** | Static, so no app needs to run **[V]** | A plain agent found 3/30, CodeQL and Semgrep 0/30 **[V]**. 7B would be at the floor **[U]** |
| **BAC-Bench (repair)**, arXiv 2610.34290. **Same name, different benchmark** | Broken access control repair | 46 vulnerabilities, 6 apps, 4 languages **[V]** | PoC plus functional test program **[V]** | No artifact link found **[U]** | Sandboxing not specified **[U]** | Base LLMs averaged 37.7% single-turn **[V]**. No model sizes given |
| **WebSecBench / API-Sec** | — | **Not found** in any search **[U]** | — | — | — | Treat as nonexistent or misnamed until someone cites a source |

**Access control and IDOR are best covered by BaxBench.** For example, `secret_storage.sec_test_other_users_secrets` checks cross-user read and overwrite with each user's own JWT, mapped to IMPROPER_ACCESS_CONTROL **[V]**. It is the only runnable AuthZ oracle I found that uses a permissive license.

## 2. Running without Docker on unshare + Landlock ABI 8

- **Landlock ABI 8 shipped in Linux 7.0.** Its only addition is `LANDLOCK_RESTRICT_SELF_TSYNC`, which applies the ruleset to all threads. It adds **no new access rights** over ABI 7 **[V]**. That flag matters here because Go and Node are multithreaded.
- **TCP bind/connect rules (ABI ≥4) and abstract-socket and signal scoping (ABI ≥6) are also available.** This is from memory and I did not re-check it this session **[U]**.
- **Landlock cannot limit memory or CPU.** BaxBench's CWE-400 check polls container memory against 1024 MB and `/tmp` against about 1 GB **[V]**. Replace that with cgroup v2 `memory.current` or `/proc/<pid>/status` VmRSS polling, plus a per-task tmpfs **[U]**. Don't use `RLIMIT_AS`: Go and Node reserve a lot of virtual memory and will break **[U]**.
- **BaxBench exploits check absolute paths.** Some test for markers such as `/danger.txt` **[V]**. Use `unshare -Urm` with a bind-mounted per-task root so those paths resolve inside the sandbox **[U]**.
- **BaxBench is the only one that needs a shim layer.** The 5 Docker helpers can be rewritten as local filesystem access, Python's `sqlite3` and psutil **[U]**. Its base image is `python3.12-nodejs22-bullseye` with pinned pip packages **[V]**, so pre-fetch wheels and npm tarballs for offline install.
- **PatchEval and SusVibes need image rootfs extraction.** The usual daemonless route is `skopeo` + `umoci unpack --rootless` + `unshare -Urm` chroot. I have not tested it on these images **[U]**. The 300–500 GB storage requirement is the real blocker.
- **Before scoring any model,** run every reference solution through the Docker-free harness. CWEval ships secure and insecure references, and BaxBench has reference implementations per the paper. The setup counts as faithful only if every secure reference passes and every insecure reference fails.

## 3. Signal versus floor for 1.5B–7B

- **Function level (CWEval): usable but statistically thin.** At p≈0.3 the 95% CI is about ±8 percentage points on all 119 tasks, and about ±11 on a Python/JS/Go subset of roughly 65–70 tasks **[U]** (arithmetic; per-language counts aren't published). Only differences of 10 points or more will be detectable.
- **App and endpoint level (BaxBench): the best middle ground.** It has 308 tasks in Python/JS/Go and 3 prompt settings (none, generic, oracle security reminder) **[V]**. It also reports what share of *correct* programs are insecure, which separates security from basic capability. The main risk is that 1.5B models fail to boot the app at all, which zeroes the security signal **[U]**.
- **Repository scale (SusVibes, PatchEval, CWE-Bench-AA, BAC-Bench): floor.**
  - Frontier agents score 4–13% SecPass on SusVibes **[V]**.
  - Frontier models score 15–23% on PatchEval even with the vulnerable function supplied **[V]**.
  - A cited MDPI study puts Qwen2.5-Coder-32B at 4.3% judged-correct on a related patching set **[P]**.
- **PoC-only oracles overstate patch quality.** One study found developer-test pass rates stay low while PoC pass rates rise (arXiv 2610.10150) **[V]**. SEC-bench and similar benchmarks keep their full git history, which leaks the fix commit **[P]**. Whether PatchEval and SusVibes leak the same way is unknown, though SusVibes strips `.git` during environment construction **[V]**.

**Recommended tiers:**
- **A:** CWEval (Python/JS/Go) plus BaxBench (Python/JS/Go).
- **B:** SecBench.js prototype pollution and path traversal, scored as a localized patch that must block the existing exploit test **and** pass the package's own tests. Clear the license first.
- **C (frontier ceiling only):** PatchEval-Verified, SusVibes, BAC-Bench repair.
- **Exclude:** CVE-Bench, CWE-Bench-AA, OWASP Benchmark (Java), WebSecBench, API-Sec.

## 4. Flags for the Gemini 4 Neon and GPT-6.2 Astra auditors

1. **"Gemini 4 Neon" never appeared in any source.** The CWE-bench paper names "Gemini 4 Argon" and "GPT-6 Astra". The Artificial Analysis page lists "GPT-6.2 Astra (Xhigh)" at 69% pass@1 **[V]**.
2. **Headline numbers changed between paper versions:**
   - BaxBench o1 correctness: 60% vs 62%; best secure score: 35% vs 37%.
   - SusVibes: 200 → 186 tasks.
   - CVE-Bench: 13% / 25% → 10% / 12.5%.
3. **The CWE-bench numbers don't agree with each other.** Grading differs between the arXiv paper (top scores about 68%), cwe-bench.com v1 (about 48%) and the Artificial Analysis edition (76%).
4. **Unverified individual figures:**
   - Qwen2.5-Coder-7B = 36.8 on CWEval: comes only from a RESCUE search snippet.
   - Qwen2.5 7B on BaxBench: plotted in a figure, no number extracted.
   - SecBench.js license status: unconfirmed beyond the missing `LICENSE` file and the README.
5. **"WebSecBench" and "API-Sec" returned no matches.** The prompt may have invented these names.

## Summary table

| Target | Exists | Defensive dynamic oracle | Permissive license | Docker-free effort | Useful at 1.5B–7B |
|---|---|---|---|---|---|
| CWEval | ✅ | ✅ | ✅ Apache | Low | ✅ |
| BaxBench | ✅ | ✅ | ✅ MIT | Medium (shim) | ⚠️ 7B yes, 1.5B doubtful |
| SecBench.js | ✅ | ⚠️ exploit tests only | ❌ none found | Low | ❓ |
| PatchEval-Verified | ✅ | ✅ | ✅ Apache | High | ❌ floor |
| SusVibes | ✅ | ✅ | ✅ MIT | High | ❌ floor |
| BAC-Bench (repair) | ✅ | ✅ | ❓ | ❓ | ❓, likely floor |
| BAC-Bench (Absentia) | ✅ | ❌ detection plus LLM judge | ❓ unreleased | Low | ❌ |
| OWASP Benchmark v1.2 | ✅ | ❌ static labels | ❌ GPL | Low (Java) | ❌ wrong language |
| CWE-Bench-AA | ✅ | ✅ | ❌ private | Impossible | ❌ |
| CVE-Bench | ✅ | ❌ offensive only | ✅ | — | Exclude |
| WebSecBench / API-Sec | ❌ not found | — | — | — | — |

## Blocked on me
Nothing. If you want the Docker-free shims tested against reference solutions, that needs a Linux 7.0+ host and a go-ahead to download things, which this read-only brief ruled out.

## Changed
No files edited or created. The fetch tool automatically cached the CWEval PDF in its own session tool-results folder, outside your project.

## Found
- CVE-Bench has no defensive slice.
- "BAC-Bench" is the name of two different benchmarks.
- WebSecBench and API-Sec don't appear to exist.
- SecBench.js has no license.
- BaxBench uses Docker only through 5 helpers that can be shimmed.
- Landlock ABI 8 adds no new access rights.

Sources: [BaxBench paper](https://arxiv.org/html/2502.11844v3) · [BaxBench repo](https://github.com/logic-star-ai/baxbench) · [BaxBench HF](https://huggingface.co/datasets/LogicStar/BaxBench) · [baxbench.com](https://baxbench.com) · [CWEval paper](https://arxiv.org/html/2501.08200) · [CWEval repo](https://github.com/Co1lin/CWEval) · [SusVibes paper](https://arxiv.org/html/2512.03262v3) · [SusVibes repo](https://github.com/LeiLiLab/susvibes) · [PatchEval paper](https://arxiv.org/html/2511.11019) · [PatchEval repo](https://github.com/bytedance/PatchEval) · [PatchEval HF](https://huggingface.co/datasets/ByteDance/PatchEval) · [SecBench.js repo](https://github.com/cristianstaicu/SecBench.js) · [SecBench.js paper](https://software-lab.org/publications/icse2023_SecBenchJS.pdf) · [CVE-Bench repo](https://github.com/uiuc-kang-lab/cve-bench) · [CVE-Bench paper](https://arxiv.org/abs/2503.17332) · [CWE-Bench-AA](https://artificialanalysis.ai/evaluations/cwe-bench-aa) · [CWE-bench paper](https://arxiv.org/abs/2610.17020v1) · [cwe-bench.com](https://cwe-bench.com/?v=v1) · [Absentia / BAC-Bench](https://arxiv.org/html/2610.00977v1) · [BAC repair benchmark](https://arxiv.org/abs/2610.34290) · [OWASP Benchmark](https://owasp.org/projects/benchmark) · [BenchmarkPython](https://github.com/OWASP-Benchmark/BenchmarkPython) · [Patching benchmark reliability study](https://arxiv.org/abs/2610.10150) · [SEC-bench](https://arxiv.org/pdf/2506.11791) · [PatchBench](https://arxiv.org/pdf/2609.04075) · [RESCUE](https://arxiv.org/pdf/2510.18204) · [SecPI](https://arxiv.org/pdf/2604.03587) · [MDPI patching study](https://www.mdpi.com/2624-800X/6/5/153) · [Landlock kernel docs](https://www.kernel.org/doc/html/v7.1/userspace-api/landlock.html) · [rust-landlock ABI](https://landlock.io/rust-landlock/landlock/enum.ABI.html) · [go-landlock](https://pkg.go.dev/github.com/landlock-lsm/go-landlock/landlock) · [Semgrep IDOR study](https://semgrep.dev/blog/2025/can-llms-detect-idors-understanding-the-boundaries-of-ai-reasoning/)