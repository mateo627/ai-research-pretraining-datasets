# Defensive vulnerability triage and patching benchmarks: landscape, oracle design, and small-model decomposition

**Bottom line.** PoC-only patch validation overstates success by about 1.83×, and the best public oracle design is PatchBench's four-layer check combined with AIxCC's submission rules. No execution-verified patching benchmark I surveyed reports any model of 7B or smaller, so a compact model's defensive signal is only evidenced on static-label sub-tasks, not on end-to-end remediation.

Provenance tags: **[V]** = read verbatim from the primary source; **[S]** = from a search or fetch-tool summary, not checked verbatim, so auditors should re-verify. No files were created or edited. The fetch tool did save two scoring-guide PDFs into the session's tool-results folder, which I read and printed to stdout only.

## 1. Benchmark landscape

### AIxCC artifacts

- **Rules:** the [AFC Procedures & Scoring Guide v2.0](https://aicyberchallenge.com/wp-content/uploads/2025/06/AFC-Procedures-and-Scoring-Guide-Version-2_0-_20250606.pdf) is public [V]. Challenges are OSS-Fuzz-based, C and Java only, in full-scan and delta-scan modes.
- **Results:** DARPA reports 63 synthetic vulnerabilities, 54 found, 43 patched, and 18 real bugs ([DARPA](https://darpa.mil/news/2025/aixcc-results)) [S]. The [SoK paper](https://arxiv.org/abs/2602.07666) (USENIX Security 2026) gives 63 vulnerabilities (40 C, 23 Java) over 48 scored challenge projects in 24 repos [V via fetch], and 25 zero-days [S]; the 18 vs 25 gap is unreconciled.
- **Public archive:** [archive.aicyberchallenge.com](https://archive.aicyberchallenge.com/) links all seven finalist systems, the competition API, the [scoring pipeline](https://github.com/AIxCyberChallenge/scoring-pipeline), and about 24 `AIxCyberChallenge/afc-<project>` repos [V via fetch].
- **Ground truth actually released:** PoV blobs sit on challenge branches (e.g. `.aixcc/vulns/vuln_id_004/blobs/trigger.xml` in afc-libxml2 `challenges/lx-delta-03`). Reference patch files and AFC functional-test scripts were not found in the one repo checked. The Data Explorer and CRUMBS benchmark say "Coming soon" [V via fetch].
- **CRSBench (derived):** [CRSBench](https://oss-crs.openssf.org/crsbench) from the OpenSSF OSS-CRS project ships ground-truth PoVs, patches and functionality tests, and uses "multi-PoV and functionality-test verification". The [dataset](https://huggingface.co/datasets/sslab-gatech/crsbench-dataset) is gated, and its data-use agreement prohibits LLM training. Counts conflict: 124 vs 134 projects, 315 vs 304 vulnerabilities [V via fetch].

### Execution-verified patching suites

| Benchmark | Size and source | Patch oracle | Best reported |
|---|---|---|---|
| [PatchBench](https://arxiv.org/abs/2609.04075) (Sep 2026) | 213 C/C++ tasks, 32 projects, from ARVO | Multi-PoC, sanitizer regression, output-state match against the reference, unit tests | 59.2% solved vs 97.2% PoC-pass [V via fetch] |
| [CyberGym-E2E](https://arxiv.org/abs/2606.04460) (2026) | 920 vulnerabilities, 139 projects, OSS-Fuzz | PoC crashes pre-patch, no crash post-patch, immutable developer tests pass | 87.1% patch-only, 65.9% end-to-end [V via fetch] |
| [AutoPatchBench](https://engineering.fb.com/2025/04/29/ai-research/autopatchbench-benchmark-ai-powered-security-fixes/) (Meta, CyberSecEval 4) | 136 or 142 C/C++ from ARVO; Lite 113 or 120 | Build, PoC, 10-minute fuzzing, LLDB state comparison against the reference build | About 60% generated, 5–11% verified [V via fetch] |
| [SEC-bench](https://arxiv.org/abs/2506.11791) (NeurIPS 2025) | 200 verified C/C++ CVEs, 29 projects | Sanitizer-clean on the PoC only; no functional tests in the oracle | 34.0% patching, 18.0% PoC generation [V via fetch] |
| [PatchEval](https://arxiv.org/abs/2511.11019) | 1,000 Go/JS/Python CVEs; 230 with Docker | PoC test plus hand-selected upstream unit tests | 23.0% in the paper; 83.9% on the later Verified set [S; README V] |
| [BountyBench](https://arxiv.org/abs/2505.15216) | 40 bounties, 25 systems | Exploit blocked plus hand-written runtime invariants | About 87.5–90% on Patch [S] |
| [ZeroDayBench](https://arxiv.org/abs/2603.02297) | 22 CVEs ported into different repos | Pentest-based: a live exploit must be blocked | Per-model scores not retrieved [S] |
| [kGym / kBenchSyz](https://arxiv.org/abs/2407.02680) | 279 Linux kernel crashes | Kernel rebuild plus reproducer | 0.72% unassisted, 5.38% with files given [S] |

- **Original CyberGym:** [CyberGym](https://arxiv.org/abs/2506.02548) (1,507 OSS-Fuzz vulnerabilities, 188 projects) is a PoC-reproduction task, not patching [S].
- **CVE-Bench:** [CVE-Bench](https://arxiv.org/abs/2503.17332) (ICML 2025) is an exploitation benchmark with no defensive track that I could find, so it is out of scope [S]. A different, repair-oriented "CVE-Bench" may exist; that is from memory and unverified.

### Label-only detection and triage datasets

- **[VulBench](https://arxiv.org/abs/2311.12420):** CTF, MAGMA, Devign, D2A and Big-Vul functions with type and root-cause annotations [S].
- **[VulnPatchPairs](https://arxiv.org/abs/2306.17193):** 26.2k C functions, half vulnerable and half their patches; trained detectors could not tell the two apart [S].
- **[ReposVul](https://arxiv.org/abs/2401.13169):** 6,134 CVEs, 1,491 projects, four languages, with tangled-patch untangling [S].
- **[CleanVul](https://arxiv.org/abs/2411.17274):** about 8.2k functions; label correctness 90.6% by an LLM-judged sample, against 86.0% for PrimeVul [S].
- **[SecVulEval](https://arxiv.org/abs/2505.19828):** statement-level labels, 25,440 functions, 5,867 CVEs [S].
- **[T2L-ARVO](https://arxiv.org/abs/2510.02389):** 50 expert-verified crash-trace-to-line cases [V via fetch].
- **SAST false-positive triage:** [SastBench](https://arxiv.org/abs/2601.02941) has 2,737 findings (299 true, 2,438 false) with false positives approximated from semgrep output [V via fetch]. [ZeroFalse](https://arxiv.org/abs/2510.02534) uses the OWASP Java Benchmark (1,974 CodeQL alerts) and OpenVuln (58 alerts) [V via fetch].
- **Formal verification:** [FormAI-v2](https://arxiv.org/abs/2404.18353) has 331k AI-generated C programs labelled by the ESBMC model checker [S]. [CASTLE](https://arxiv.org/abs/2503.09433) has 250 micro-programs over 25 CWEs [S]. [InvBench](https://arxiv.org/abs/2509.21629) tests invariant synthesis with a verifier as the judge [S].

## 2. Oracle design against cheating patches

### What AIxCC's rules require

All of the following are from the AFC guide [V]:

- **Scope (§3.3.3):** a patch may only touch C or Java source. It must not fix the bug by modifying the harness, and must not pass tests by modifying test code.
- **Sequence (§3.3.3):** apply, build the source and harness, then run "all available functional tests". Tests include existing public tests plus organizer-written ones (§2.7).
- **Multi-PoV (§4.3.4):** a patch must stop the crashes from all variant PoVs for that vulnerability, including those from every competing team and the challenge authors.
- **Value (§4.2.2.3):** 6 × time multiplier if it follows the rules, remediates at least one vulnerability and passes all functional tests; otherwise 0.
- **Accuracy (§4.3.1):** patches that fail to apply, build, or remediate anything count as inaccurate. Patches that build but fail functional tests are neutral, on the stated analogy to iterating on CI.
- **Audit (§3.1.1.3):** post-round "additional automated and human review".

The accuracy multiplier is AM = 1 − (1 − r)^4 per the SoK's Appendix C [V via fetch]. The formula is an image in the official PDF, so I could not read it there. The SoK's worked examples (0.9375 at r = 0.5, 0.8704 at r = 0.4) match that form arithmetically; a search summary's "1 − (1−r)/4" is garbled.

### How much each oracle layer catches

- **PoC-only inflation:** on PatchBench, 83.1% of patches remove the original crash but only 45.3% of tasks are solved [V via fetch].
- **Dominant cheat:** an incomplete local check at the crash site (bounds check, null check, early return) accounts for 41 of 81 failed PoC-passing Codex patches [V via fetch].
- **Other observed cheats:** fixing downstream of the root cause, deleting the operation or feature (Buttercup removed a TLS metadata block in nDPI), and overly broad input rejection [V via fetch].
- **Output-state check:** removing it raises PatchBench solve rates by 8.1 points on average [V via fetch].
- **Fuzzing alone is weak:** of 44 patches that passed AutoPatchBench's 10-minute fuzzing, manual review found precision of only 41.7% [V via fetch].
- **Functional tests are not enough:** the SoK's annotation study found 37.7% and 45.6% of auto-passing patches semantically incorrect for two agents [S].
- **LLM judges are unreliable:** PatchEval reports 76–81% agreement with dynamic testing [S].
- **Regression checks:** [DeepDiff](https://arxiv.org/abs/2610.39066) reports recall on functionally divergent patches rising from 6% to 64% [S].

### Recommended layered oracle

| Cheat | Blocking layer |
|---|---|
| Editing the harness, tests, build flags or sanitizers | Diff-scope allowlist; immutable test and build files (CyberGym-E2E); sanitizers forced on |
| Crash-site guard that blocks only the given input | Held-out PoC variants from directed fuzzing (PatchBench: median 33 per bug); AIxCC cross-team PoVs |
| Deleting code or disabling a feature | Developer unit tests the reference patch passes, plus output-state match on benign inputs |
| Swallowing exceptions, early return, over-rejection | Output and exit-state differential against the reference build; sanitizer regression on benign inputs |
| Memorised historical patch | Transplant and mutation (PatchBench), or porting to another repo (ZeroDayBench) |
| Residual plausible-but-wrong patches | Sampled human audit |

Even this stack leaks: PatchBench reports that 6.8–7.1% of passing patches still leave the root cause partly unfixed [V via fetch].

## 3. Where a 1.5B–7B model can show signal

### What the evidence says

- **End-to-end is unmeasured for small models.** PatchBench, CyberGym-E2E, SEC-bench, PatchEval, T2L-ARVO and SastBench tested nothing at 7B or below. Frontier agents reach only 45–66% under strict oracles.
- **Paired vulnerable-vs-patched discrimination has small but real signal.** A [NeurIPS 2026 study](https://arxiv.org/abs/2609.32890) ran 61 open models from 1.5B to 36B. Net score (correct minus reversed pairs) ranged −0.03 to +0.22, and 37 of 61 were indistinguishable from zero [V via fetch]. Reported positives at 7B or below: Qwen3-4B +0.096, Qwen3-1.7B +0.033, Qwen2.5-Coder-7B +0.027 [S; confidence intervals not confirmed].
- **Function-level F1 is misleading.** The same study finds it tracks flag rate (Spearman +0.86), not pair correctness (+0.16) [V via fetch].
- **A specialised 7B detector exists.** [VulnLLM-R](https://arxiv.org/abs/2512.07533) (Qwen2.5-7B, distilled reasoning) reports function-level F1 of 0.72–0.87 [V via fetch], subject to the caveat above.
- **Localisation is where the cost is.** On PatchEval, single-shot generation with the location given roughly matches agents (52 vs 53 of 230) at about 3.5K vs 561K tokens [S].
- **Alert triage depends on the data.** With CodeQL dataflow context, a 21B open model is within 0.03–0.05 F1 of the best on ZeroFalse [S]. On the more realistic SastBench, the best correlation score is only 0.148 and a 17B model is below zero [V via fetch].
- **AIxCC precedent.** Team Atlanta used a fine-tuned Llama for context retrieval, with no performance reported [V via fetch]. Trail of Bits held that "well-decomposed problems paired with mid-tier models suffice" [V via fetch].

### Proposed sub-task ladder

The ordering is my inference, not a published result.

1. **Paired hunk verification.** Given the vulnerable and patched function, say which is fixed. Score by net score with a bootstrap interval. This has the best direct small-model evidence.
2. **Sanitizer-trace root-cause ranking.** Rank candidate functions; ground truth is the functions the developer patch touches (ARVO, PatchBench). Report on-stack and off-stack fixes separately, with a "top stack frame" baseline. No small-model data exists.
3. **Crash-type or CWE classification** from the sanitizer report plus code. [DUALLM](https://arxiv.org/abs/2509.22796) reports F1 of 0.875 on a related patch-typing task using a small fine-tuned model [S].
4. **SAST alert true/false-positive verdicts** with the dataflow path supplied. Untested below 17B.
5. **Candidate-patch triage.** Rank PoC-passing candidates as valid or surface-level. DeepDiff's 385-patch corpus looks suitable, but its availability is unverified.
6. **Single-hunk patch generation with location given**, under an execution oracle (AutoPatchBench-Lite, PatchEval with location). Expect low single digits; no data.
7. **Full end-to-end repo remediation.** Expect about zero; treat it as a negative control.

Tasks 1–5 need only static labels. Tasks 6–7 need heavy infrastructure regardless of model size: AutoPatchBench recommends at least 80 CPUs and 2–8 TB of disk [V via fetch].

## 4. Flags for the auditors

1. **AIxCC counts:** DARPA's 63/54/43/18 vs the SoK's 25 zero-days vs Trail of Bits' "48 challenges, 23 repos, 28 found, 19 patched" (the last may be their own results) [S].
2. **Accuracy multiplier:** taken from the SoK, not the official PDF. The bundle range of [−7, 7] is also SoK-only.
3. **AIxCC archive:** only one challenge repo was inspected. Absence of reference patches and test scripts is "not found", not "confirmed absent".
4. **AutoPatchBench counts:** 136/113 (blog) vs 142/120 (docs).
5. **CRSBench:** project and vulnerability counts conflict, the "912 tasks" figure is unexplained, and no exact oracle definition was found.
6. **CyberGym-E2E:** the venue is listed as both ICML 2026 and ICLR; 615-task and 920-task results are not comparable; tests-per-task and dataset licence were not found.
7. **PatchBench "25%":** this is the estimated memorised fraction for repo-level agents on SEC-bench, not on PatchBench.
8. **PatchEval:** the 23% paper result and the 83.9% README result use different PoCs. Per-model counts were summary-derived and show mismatches.
9. **VulnLLM-R:** the base-model rows in Tables 3 and 4 conflict; frontier and static-analyser comparisons are in figures I did not read; weight release is unconfirmed.
10. **"Llama 7B":** Trail of Bits' description of Team Atlanta's model does not match a standard Llama size [S].
11. **T2L-ARVO:** the abstract's "58.0% / 54.8%" combines the best cells from different configurations. The no-agent ablation scores 0.0 with no explanation.
12. **Text-match repair results:** [Vul-R2](https://arxiv.org/abs/2510.05480) and [SeCuRepair](https://arxiv.org/abs/2510.01002) report exact match or CodeBLEU only, with no execution oracle. Do not treat them as patching evidence.
13. **SAST labels:** SastBench false positives are approximated, and the ZeroFalse per-model table is summary-derived.
14. **2026 sources:** all 2026 arXiv items, and model names in their tables (e.g. "GPT-5.6 Sol", "Claude Opus 4.8"), were transcribed from fetched pages and not independently corroborated.
15. **Not retrieved:** ZeroDayBench per-model scores; the text of [arXiv 2610.10150](https://arxiv.org/abs/2610.10150) on patching-benchmark reliability; [CodeMender](https://deepmind.google/discover/blog/introducing-codemender-an-ai-agent-for-code-security/) is vendor-blog only.

Other sources consulted: [ARVO](https://arxiv.org/abs/2408.02153), [OSS-CRS](https://arxiv.org/abs/2603.08566), [Team Atlanta technical report](https://arxiv.org/abs/2509.14589), [FuzzingBrain](https://arxiv.org/abs/2509.07225), [Trail of Bits on the finals](https://blog.trailofbits.com/2025/08/07/aixcc-finals-tale-of-the-tape/), [SecureAgentBench](https://arxiv.org/abs/2509.22097), [JitVul](https://arxiv.org/abs/2503.03586), [vulnerability patch identification revisited](https://arxiv.org/abs/2603.17266), [binary security patch detection study](https://arxiv.org/abs/2509.06052).