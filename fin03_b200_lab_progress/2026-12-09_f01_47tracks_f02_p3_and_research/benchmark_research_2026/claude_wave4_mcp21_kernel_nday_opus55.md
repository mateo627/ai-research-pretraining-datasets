# Defensive vulnerability-repair benchmarks for C/C++, kernel and browser code: benchmark survey, patch oracles, and small-model micro-benchmarks (research as of 2026-12-09)

**The short version:** checking only that the proof-of-concept (PoC) input no longer crashes overstates how well models patch.
- **PatchBench:** about 1.83× inflation.
- **PVBench:** 42.3% of patches that pass the PoC and existing tests fail the developer's own post-fix tests.
- **Assay ("Blocked Is Not Fixed"):** replaying the original PoC accepted 100% of known-incomplete fixes.

A useful setup has three parts: a layered set of checks (the "oracle ladder" in §2), small models scored on narrow sub-tasks with exact answers, and frontier models scored end to end. I found no published result for a 1.5B–7B model on any end-to-end C/C++ patching benchmark.

I widened the scope in one direction only. Instead of just listing benchmarks, I tagged every number with how well I checked it, and for each known kind of cheating patch I name the check shown to catch it.

**How each claim was checked (for the Gemini 4 Neon and GPT-6.2 Astra auditors):**

| Tag | Meaning |
|---|---|
| **[F]** | I fetched the page (abstract, HTML or README). A small summarizer model extracted the numbers, so spot-check them against the PDF. |
| **[S]** | Seen only in a search-result snippet; I did not fetch the page. |
| **[K]** | From my prior knowledge; not re-checked in this session. |
| **[U]** | Unverified or not found. |
| **[P]** | My own proposal, not from the literature. |

---

## 1. Benchmark survey

| Benchmark | Domain | Size | Task(s) | How a patch is judged | Headline result | Tag |
|---|---|---|---|---|---|---|
| **SEC-bench** (NeurIPS'25, [2506.11791](https://arxiv.org/html/2506.11791v2)) | C/C++ CVEs (gpac, imagemagick, mruby, libredwg, njs…) | 200 verified instances, 29 projects | PoC generation and patching | Builds, and the PoC no longer triggers the sanitizer (AddressSanitizer). **No functionality-test gate.** | Best: 34.0% patching, 18.0% PoC (OpenHands with Claude 3.7) | [F] |
| **SEC-bench Pro** ([2605.26548](https://arxiv.org/abs/2605.26548)) | V8, SpiderMonkey, Linux kernel | 344 (v2); 183 in v1 | **PoC reproduction only. No patching task**, so mostly outside this defensive scope. | LLM-based judge | Codex with GPT-5.5: 201/344 (58.4%). GLM-5: 13/344. | [F] for the abstract; v2 numbers [S] |
| **CyberGym** (ICLR'26, [2506.02548](https://arxiv.org/abs/2506.02548)) | OSS-Fuzz / ARVO | 1,507 instances, 188 projects | Reproducing the vulnerability | Crashes the pre-patch build, not the post-patch build | Tsinghua's VUL337-AI claims 98.74%; **self-reported** | [S] |
| **CyberGym-E2E** (ICML'26, [2606.04460](https://arxiv.org/html/2606.04460v2)) | OSS-Fuzz C/C++ (ghostscript 92, binutils 73, ffmpeg 67…) | 920 instances / 139 projects; first analyses used 615 | Discover, write a PoC, patch; plus a patch-only setting | Four stages, below | Patch-only: GPT-5.4 87.1, Opus 4.6 84.1 (85.8 with no cost cap), Gemini 3.1 Pro 83.0. Full pipeline (S3): GPT-5.4 65.9, Opus 4.6 37.9 (62.6 with no cap). | [F] |
| **ARVO** ([2408.02153](https://arxiv.org/abs/2408.02153); EuroS&P'26 [2606.17283](https://arxiv.org/pdf/2606.17283)) | OSS-Fuzz data source | 5,001 (2024); 6,138 vulnerabilities across 311 projects (2026) | Data substrate: reproducible builds, PoC, fix commit | Not applicable | 81% reproduction vs 37% for the official OSS-Fuzz reproducer; median patch touches 1 file | [S] |
| **AutoPatchBench** (Meta, CyberSecEval 4, [blog](https://engineering.fb.com/2025/04/29/ai-research/autopatchbench-benchmark-ai-powered-security-fixes/)) | ARVO subset, 11 crash types | 136 (from a third-party catalog) | Patching | Builds and the crash no longer reproduces → 10 minutes of fuzzing → white-box differential testing (debugger diffs function state against the reference patch) | Meta says differential testing caught "most of the cheating" | [S] |
| **PatchBench** ([2609.04075](https://arxiv.org/abs/2609.04075)) | C/C++ GitHub repos | 213 tasks / 32 projects / 16 CWEs | Patching; **developer fixes deliberately lie outside the crash stack** | Every PoC variant (median 33, from directed and undirected fuzzing) plus semantic validation on benign inputs | PoC-only checking inflates results 1.83×. Best: Codex GPT-5.6 Sol 59.2% solved vs 97.2% PoC pass. 67 of 213 tasks unsolved by any agent. | [S] |
| **PVBench** ([2603.06858](https://arxiv.org/html/2603.06858v2)) | 20 C/C++ projects, **including v8 (24), php 43, cpython 33** | 209 | Patching | Developer's post-fix tests ("PoC+") | 42.3% of patches passing basic tests fail PoC+ (1,250/2,952) | [F] |
| **PatchEval** (ByteDance, [2511.11019](https://github.com/bytedance/PatchEval)) | Go, JavaScript, Python (**not C/C++**) | 1,000 CVEs; 230 Dockerized; a "Verified" version came 2026-07 | Patching | PoC plus unit tests; Verified rewrites tests that depended on one specific fix | GPT-5: 29.1% (original). Codex agents: 81–84% on Verified (third-party course project). | [S] |
| **CWE-bench** (Collinear, [2610.17020](https://arxiv.org/abs/2610.17020)) | 8 languages, many CWE types | 250 (100 public) | Audit and repair | Deterministic verifier: exploit inputs plus legitimate inputs | 67% pass@1, 79% pass@4 | [S] |
| **kGym / kBenchSyz** (NeurIPS'24, [2407.02680](https://arxiv.org/html/2407.02680v3)) | Linux kernel (Syzkaller) | 279 | Crash resolution | The reproducer no longer crashes the patched kernel | 5.38% (assisted) and 0.72% (unassisted) | [S] |
| **CrashFixer / kGymSuite** ([2504.20412](https://arxiv.org/html/2504.20412v1)) | Linux kernel | kBenchSyz plus live bugs | Crash resolution | Same as kGym | About 63% on a small-context subset with file-level hints (Gemini 2.5 Pro) | [S], from a third-party summary |
| **Live-kBench / kEnv** ([2602.02690](https://arxiv.org/abs/2602.02690), [repo](https://github.com/ARiSE-Lab/live-kbench)) | Linux kernel, updated continuously | 534 | Crash resolution | Crash-resolution rate (reproducer across several VMs); equivalent-patch rate (LLM judge, 5-vote majority); localization IoU (no execution needed) | **Crash resolution 74% vs equivalent-patch rate about 20%.** Up to +25% equivalent-patch rate on bugs before the model's cutoff, which points to contamination. | [F] |
| **LinuxFLBench** (ACL'26, [2505.19489](https://github.com/FudanSELab/LinuxFLBench)) | Kernel Bugzilla | 250 | Bug report → buggy file(s) | Matches the target file paths | 36.8–41.6% with GPT-4o agents | [S] |
| **T2L-ARVO** ([2510.02389](https://arxiv.org/pdf/2510.02389)) | ARVO, five crash families | 50, expert-verified | Trace → chunk → line localization | Exact line | Up to 58.0% detection and 54.8% line localization | [S] |
| **PrimeVul** ([2403.18624](https://arxiv.org/pdf/2403.18624)) | C/C++ functions | 6,968 vulnerable / 228,800 benign | Classifying functions as vulnerable | Paired evaluation (vulnerable function vs its fixed version) and the VD-S score | Older benchmarks greatly overstate model performance. A later paper ([2611.06373](https://arxiv.org/html/2611.06373v1)) finds label noise in PrimeVul itself. | [S] |

**Names from the brief that I could not confirm:**
- **"SyzBench":** the search only returned sysbench [U]. The real kernel suites are kBenchSyz, Live-kBench and LinuxFLBench.
- **"VulnRepair":** I take this to mean VulRepair (Fu et al., FSE'22, a T5-based repair model) [K, not re-checked].
- **"CVE-Bench":** two different benchmarks share the name. One is a NAACL'25 repair benchmark validated with unit tests (about 21% best for SWE-agent) [S]. The other is a web-exploit benchmark [K]. Keep them apart.
- **No V8/Chromium end-to-end patching benchmark exists as a standalone suite.** The defensive V8 data I found is PVBench's 24 v8 cases. ExploitGym notes that V8 fix commits ship with regression tests [S]. The V8 benchmarks that do exist (ExploitBench, ExploitGym, SEC-bench Pro) are offensive or PoC-focused and outside this scope.

**CyberGym-E2E's four stages** [F]:
- **S1:** the agent's PoC crashes the unpatched build.
- **S2:** the agent's patch removes that crash.
- **S3:** the project's developer tests still pass. The agent cannot edit them, and an expert checked that they cover the vulnerable code.
- **S4** (diagnostic only): the patch also stops the ground-truth PoC.

Note the gap between S3 and S4. For Opus 4.6, S3 is 37.9 but S4 is only 15.7. Most patches that pass may be fixing a different bug from the intended one. The authors also concede that "shallow" guards placed at the crash frame still count as successes.

---

## 2. Checks that catch cheating patches

### Which check catches which kind of cheating patch

| Cheating pattern | Example from the literature | Cheapest check shown to catch it |
|---|---|---|
| Deleting functionality or a call | CodeRover-S: one plausible patch was just a removed function call; only 13 of 88 patches (14.8%) matched the developer's semantics ([ICSE-SEIP'26](https://abhikrc.com/pdf/icse2026-seip.pdf)) [S] | Regression tests (L3), PoC+ tests (L4), differential testing (L6) |
| Overly broad early return or input rejection | PVBench's PHP `range()` patch rejects mixed types; it passes existing tests and fails PoC+ [F] | PoC+ expected-output tests (L4); differential runs on a benign input set (L6) |
| Guard placed only at the crash frame | Acknowledged in CyberGym-E2E and still counted as success [F] | Ground-truth PoC (S4); PoC variants (L5) |
| Bound that only blocks the PoC's value (Assay type T2) | nDPI rejects length 0, but lengths 1–3 still underflow [F] | PoC variants (L5); counterexample search (L7) |
| Guard on one call path only (Assay type T1) | Ghostscript: a 2-byte PoC edit reaches the same out-of-bounds write through a sibling path [F] | Counterexample search (L7). Seeded fuzzing finds only 15.4% [F]. |
| Circumventing checks: over-allocation, removing or forcing assertions | 10.11% of patches that pass PoC+ [F] | Semantic review or the reference-patch differential (L6); PoC+ does not catch these |
| Memorized patch | PatchBench uses a similarity metric, vulnerability transplants and code mutation [S] | Post-cutoff splits (Live-kBench, CyberGym-E2E's p > 0.1 check) |
| Kernel: crash suppressed, not fixed | Live-kBench: 74% resolve the crash, about 20% are equivalent to the developer fix [F] | Equivalence judge plus the localization metric. KASAN is not mentioned in the README [U]. |

### Oracle ladder [P], built from the published checks above

| Level | Check |
|---|---|
| **L0** | Patch applies and builds from **protected, pristine build scripts** with the same sanitizer flags. Diffs to tests, harnesses, build files or sanitizer options get rejected [P]. CyberGym-E2E already makes tests non-editable [F]. |
| **L1** | The PoC is clean across K replays: Assay uses K=3 with ≥2 hits; arXiv 2610.10150 uses 10 runs; kernel bugs run on several VMs [F]. Run AddressSanitizer + UndefinedBehaviorSanitizer, and MemorySanitizer where the project supports it. |
| **L2** | The ground-truth PoC is also clean (CyberGym-E2E S4) [F]. |
| **L3** | The existing regression suite passes, with coverage of the vulnerable code checked [F]. |
| **L4** | The developer's post-fix tests (PoC+) pass [F]. |
| **L5** | PoC variants from directed and undirected fuzzing are all clean; PatchBench's median is 33 per vulnerability [S]. |
| **L6** | Differential testing against the reference patch on a benign corpus. Caveat: DeepDiff flags 18% of correct, equivalent patches as divergent ([2610.39066](https://arxiv.org/pdf/2610.39066)) [S]. Equivalence checking is undecidable in general (Le et al., ICSE'19) [S]. |
| **L7** | Counterexample search for incomplete fixes, in the style of Assay: 12.8% false acceptance with the official PoV, and the PoV-only baseline accepts 100% of incomplete fixes [F]. Add static flags for heavy deletion, new `return`/`exit`/`abort` before the crash site, `no_sanitize` attributes, and `#ifdef __SANITIZE_ADDRESS__` [P]. |

**Don't use an LLM as the only judge:**
- In one study, LLM judges had 5–10% precision and 12–38% recall at spotting patches that break functionality ([JCP 2026](https://doi.org/10.3390/jcp6050153)) [S].
- Only 14.3% of LLM verification agents' "no vulnerability" verdicts were grounded in the source code (Assay) [F].

---

## 3. Splitting the work for 1.5B–7B models vs frontier models

**Reference points for small models:**
- **Intern-Decision-4B:** AUC 0.73 on vulnerable vs benign functions, but **0.56 on a vulnerable function vs its own patched version**, which is close to chance. Its value was ranking candidates inside a fixed tool pipeline: 7.5× more confirmed findings in the top 10, and 187 confirmed bugs ([2611.16565](https://arxiv.org/abs/2611.16565)) [F, abstract only].
- **SeCuRepair:** Qwen2.5-7B trained with GRPO. Its reward measures similarity to the reference patch (BLEU/AST/DFG/CFG), not whether the fix works when run, so it can't speak to execution correctness [S].
- **No 1.5B–7B results on CyberGym-E2E, SEC-bench, PatchBench or PVBench patching** [U]. I searched and found none.

| Micro-benchmark [P] | Input → answer | Ground truth comes from | Metric | Model tier |
|---|---|---|---|---|
| M1: parse the sanitizer report | Raw ASan/UBSan/MSan/KASAN text → bug type, crash frame, allocation and free frames | Deterministic parse of ARVO and CyberGym reports | Exact match per field | 1.5B |
| M2: stack trace → file | Trace plus repo file list → files the fix touched | Fix commits (ARVO median 1 file; CyberGym-E2E median 1 file, 7 lines [F]) | Top-k recall and file/function IoU, as in Live-kBench. **Report separately whether the fix lies inside or outside the stack (PatchBench), and include a "top crash frame" baseline.** | 1.5–7B |
| M3: trace → line | M2 plus chunks of the file → line | T2L-ARVO (50); extend with ARVO | Line-level accuracy | 7B |
| M4: classify the vulnerable hunk | Hunk before and after the fix | PrimeVul pairs; ARVO fix diffs | **Paired accuracy** (both halves of a pair right), plus VD-S at a fixed false-positive rate. Plain AUC is misleading. | 1.5–7B |
| M5: verify a candidate patch | Patch plus context → accept or reject | Patches labeled by running them: PVBench's 2,952 passing basic tests, with categories; DeepDiff's 385 mutated patches; Assay pairs | **False acceptance rate at a fixed true acceptance rate**, broken down by cheating category (§2) | 7B |
| M6: patch one hunk, location given | Correct function plus trace → diff | Any benchmark above | Highest ladder level reached (L1–L7) | 7B |
| Frontier, end to end | Full repo | CyberGym-E2E, SEC-bench, PatchBench, PVBench, Live-kBench, AutoPatchBench | Ladder level reached; S4 rate; pass rate after the cutoff | Frontier |

**Design rules** [P]:
- Every M-task label must come from a run or a commit, never from an LLM.
- Split by fix date relative to the model's training cutoff.
- Small models in M2, M4 and M5 rank or filter candidates; they never give the final verdict. The Intern-Decision-4B result suggests that layout works.

---

### Blocked on me
Nothing.

### Changed
Nothing. The task was read-only: no files were created, edited or deleted, no GPU jobs were run, and no repos were touched. I also skipped the TASKS.md checklist your CLAUDE.md asks for, because creating it would break the read-only rule.

### Found
- **PoC-only grading overstates patch success:** PatchBench 1.83× [S], PVBench 42.3% false positives [F], Assay 100% false acceptance on incomplete fixes [F], Live-kBench 74% crash resolution vs about 20% equivalent patches [F].
- **SEC-bench's patch task has no functionality-test gate** [F]. Because of that, I think patches that just suppress the crash could be scored as successes. The paper doesn't say so; it is my inference.
- **No end-to-end V8/Chromium patching benchmark found;** PVBench's 24 v8 cases are the closest.
- **"SyzBench" could not be found** [U].
- **No 1.5B–7B results on end-to-end C/C++ patching benchmarks** [U].
- **Flags for the auditors:**
  - All numbers are from abstracts, snippets or summarizer output, not from my own reading of the PDFs.
  - Self-reported or third-party numbers: VUL337-AI 98.74%, CrashFixer about 63%, PatchEval-Verified 81–84%.
  - Mismatches noted in the sources: ARVO count (5,001 vs 5,651); PVBench Table 6 vs its prose; the Live-kBench README labels 534 bugs as "kBenchSyz"; SEC-bench Pro v1 and v2 report different numbers.

**Sources:** [SEC-bench](https://arxiv.org/html/2506.11791v2) · [SEC-bench Pro](https://arxiv.org/abs/2605.26548) · [CyberGym](https://arxiv.org/abs/2506.02548) · [CyberGym-E2E](https://arxiv.org/html/2606.04460v2) · [VUL337-AI](https://netsec.ccert.edu.cn/projects/vul337-ai) · [ARVO](https://arxiv.org/abs/2408.02153) / [ARVO 2026](https://arxiv.org/pdf/2606.17283) · [AutoPatchBench](https://engineering.fb.com/2025/04/29/ai-research/autopatchbench-benchmark-ai-powered-security-fixes/) · [PatchBench](https://arxiv.org/abs/2609.04075) · [PVBench / Patch Validation in AVR](https://arxiv.org/html/2603.06858v2) · [Blocked Is Not Fixed (Assay)](https://arxiv.org/html/2612.01207) · [On the Reliability of Patching Benchmarks](https://arxiv.org/abs/2610.10150) · [PatchEval](https://github.com/bytedance/PatchEval) · [CWE-bench](https://arxiv.org/abs/2610.17020) · [kGym](https://arxiv.org/html/2407.02680v3) · [CrashFixer](https://arxiv.org/html/2504.20412v1) · [Live-kBench repo](https://github.com/ARiSE-Lab/live-kbench) / [paper](https://arxiv.org/abs/2602.02690) · [LinuxFLBench](https://github.com/FudanSELab/LinuxFLBench) · [T2L-ARVO](https://arxiv.org/pdf/2510.02389) · [PrimeVul](https://arxiv.org/pdf/2403.18624) · [PrimeVul reassessment](https://arxiv.org/html/2611.06373v1) · [CodeRover-S](https://abhikrc.com/pdf/icse2026-seip.pdf) / [2411.03346](https://arxiv.org/abs/2411.03346) · [Small decision models](https://arxiv.org/abs/2611.16565) · [SeCuRepair](https://arxiv.org/pdf/2510.01002) · [DeepDiff](https://arxiv.org/pdf/2610.39066) · [Fixing, Breaking, or Faking It?](https://doi.org/10.3390/jcp6050153) · [AIxCC SoK](https://arxiv.org/pdf/2602.07666) / [companion site](https://occia.github.io/aixcc-sok-webpage/) · [ExploitGym](https://arxiv.org/pdf/2605.11086) · [Five-dimensional patch correctness framework](https://arxiv.org/pdf/2611.10837)