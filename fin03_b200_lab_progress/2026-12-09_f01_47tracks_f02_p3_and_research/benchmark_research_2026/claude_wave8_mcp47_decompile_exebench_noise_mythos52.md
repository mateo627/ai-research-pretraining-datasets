# Defensive binary decompilation, firmware triage and vulnerability-dataset label noise (Wave 8 · Sub #47)

**Bottom line:** at 1.5B–7B, executable decompilation is the only area with strong, cheaply verifiable signal: HumanEval-Decompile re-executability runs from 0% for an untuned base model to 27–69% for tuned 1.3B–6.7B models. Function-level vulnerability detection on clean data (PrimeVul paired) sits below random for 7B models. Every classic vulnerability dataset except SVEN, PrimeVul and CleanVul (score ≥3) has measured label accuracy of 24–65%.

Tags: **[V]** read in the primary full text or repo page · **[A]** abstract or landing page only · **[S]** search snippet or secondary source only · **[U]** could not confirm.

## 1. Decompilation and binary-understanding benchmarks

| Benchmark | Primary source | Size | Oracle | License | Native Linux x86_64, no Docker? |
|---|---|---|---|---|---|
| HumanEval-Decompile (Decompile-Eval) | [arXiv 2403.05286](https://arxiv.org/abs/2403.05286), EMNLP 2024; [repo](https://github.com/albertan017/LLM4Decompile) | 164 C functions × O0–O3 = 656 [V] | Recompile and pass asserts (re-executability) [V] | MIT + DeepSeek model license [V] | **Yes.** `gcc -O{0..3} -lm` plus `objdump -d`; the Dockerfile is only for the Ghidra demo [V]. Evaluation scripts themselves not read [U] |
| ExeBench | MAPS 2022, DOI 10.1145/3520312.3534867; [HF](https://huggingface.co/datasets/jordiae/exebench) | test_real 2,134; test_synth 5,000; real IO train 43,769 [V] | Real compilation plus IO pairs; wrapper mechanics not read [U] | Harness MIT; each function keeps its source repo's license [V] | **Yes, with attrition.** No Docker mentioned; LLM4Decompile compiled only 2,621 of 5,000 "in a standard way" [V]. HF loader script is broken on current `datasets`, so download files directly [V]. It executes scraped GitHub C, so sandbox it |
| Decompile-Bench / -Eval | [arXiv 2505.12668](https://arxiv.org/abs/2505.12668) | 2M train pairs; eval = HumanEval + MBPP + GitHub2025 (~60K functions, 121 repos) + ProRec [V] | Re-executability on HumanEval/MBPP only; R2I and edit similarity elsewhere [V] | Dataset license not stated [U] | Probably: Clang-19 on Ubuntu 20.04, Docker not mentioned [V/U] |
| DecompileBench | [arXiv 2505.11340](https://arxiv.org/abs/2505.11340); [repo](https://github.com/Jennieett/DecompileBench) | 23,400 functions, 130 programs [A] | Recompile success plus coverage equivalence via OSS-Fuzz [V] | No LICENSE file [V] | **No.** Requires Docker images, a pinned oss-fuzz commit and a patched `llvm-cov` [V] |
| REBench ("ReBench") | [arXiv 2604.27319](https://arxiv.org/abs/2604.27319), AIWare 2026; [repo](https://github.com/OSUSecLab/REBench) | 96 projects; 40,000 test and 160,000 train functions; x64/x86/ARM/MIPS, O0–O3 [V] | Static: Ghidra knowledge base built from debug builds; name and type P/R/F1 [V] | Not stated [U] | Needs Ghidra; Docker not mentioned; no execution oracle [V] |
| BinaryCorp | [arXiv 2205.12713](https://arxiv.org/abs/2205.12713), ISSTA 2022; [repo](https://github.com/vul337/jTrans) | 3M: 10,265 binaries, ~3.6M functions; 26M: 48,130 binaries, ~26M functions [V] | Symbol-name pairing across O0–O3/Os; Recall@1/MRR [V] | Code MIT; dataset license not stated [V] | Pre-processed pickles download without Docker; own preprocessing needs IDA Pro 7.5+ [V] |
| BinBench | PeerJ CS 9:e1286, DOI 10.7717/peerj-cs.1286; figshare 10.6084/m9.figshare.21546111 | ~1.13M functions from 4,408 binaries [S] | Five static tasks (similarity, search, compiler provenance, naming, signature) [S] | [U] | [U]: PeerJ returned 403 and PMC a captcha |
| SymGen | [NDSS 2025](https://www.ndss-symposium.org/ndss-paper/beyond-classification-inferring-function-names-in-stripped-binaries-via-domain-adapted-llms/); [repo](https://github.com/OSUSecLab/SymGen) | 2,237,915 functions, 33 projects, 4 architectures [S] | Function-name token match [S] | Apache-2.0 [S] | Ghidra + ANTLR; base model reportedly CodeLlama-34B, outside the compact range [S] |
| Assemblage | [arXiv 2405.03991](https://arxiv.org/abs/2405.03991), NeurIPS 2024 D&B | 890k Windows PE, 428,884 Linux ELF [V] | PDB-derived boundaries and line maps on Windows; Linux ground truth barely described [V] | Code MIT; binaries per-repo [V] | Building uses Docker workers; prebuilt binaries + SQLite on HF need none. Linux side is a self-described proof of concept [V] |
| BinMetric | [arXiv 2505.07360](https://arxiv.org/abs/2505.07360), IJCAI 2025 | 1,000 questions, 20 projects, 6 tasks [A] | Mixed [U] | [U] | [U] |

- **"Ghidra-bench":** no benchmark by that name exists in arXiv or web search. The nearest things are LLM4Decompile-Ref's Ghidra-refine track and DecompileBench.
- **"ReBench"** resolves to REBench (2604.27319), which is name and type recovery, not decompilation.

## 2. Label-noise forensics (vulnerable-label accuracy)

| Dataset | [DiverseVul Table 8](https://arxiv.org/abs/2304.00409) (n=50) | [PrimeVul Table I](https://arxiv.org/abs/2403.18624) (n=50, 3 annotators) | [Croft et al. Table III](https://arxiv.org/abs/2301.05456) (n=70) | [Risse et al.](https://arxiv.org/abs/2408.12986) (n=100) |
|---|---|---|---|---|
| BigVul | 25% | 25% (copied) | 54.3% | 39% |
| Devign / CodeXGLUE | n/a | 24% | 80.0% | 47% |
| CrossVul | 47.8% | (copied) | n/a | n/a |
| CVEfixes | 51.7% | (copied) | n/a | n/a |
| DiverseVul | 60% | (copied) | n/a | 65% |
| D2A | n/a | n/a | 28.6% | n/a |
| Juliet | n/a | n/a | 100% | n/a |
| VulnPatchPairs | n/a | 36% | n/a | n/a |
| SVEN | n/a | 94% | n/a | n/a |
| PrimeVul | n/a | 86% (OneFunc), 92% (NVDCheck) | n/a | n/a |

All cells [V]. The audits use different strictness, which explains Devign's 80% vs 24%: DiverseVul and PrimeVul count a function as wrong if the bug spans several functions.

**Duplication and leakage [V]:**
- PrimeVul Table II, exact test-to-train copies: BigVul 12.7%, CVEfixes 18.9%, CodeXGLUE 0.6%, DiverseVul 3.3%, PrimeVul 0%.
- Croft uniqueness: BigVul 0.830, Devign 0.899, D2A 0.021, Juliet 0.163. Removing duplicates cut MCC by 81.7% on D2A, 13.9% on Devign and 10.4% on Juliet.
- Croft's abstract says "17–99% duplicated", but its own table implies 10.1% for Devign.

**Why function-level labels fail even when "correct" [V]:**
- Risse et al. found all 151 truly vulnerable sampled functions were context-dependent.
- For 82 of 90 "secure" functions, a context exists that makes them vulnerable.
- A word-count gradient-boosting model reaches F1 0.86 on BigVul (state of the art 0.96) and 0.62 on Devign (0.68), but only 0.11 on DiverseVul.

**Remaining datasets:**

| Dataset | Facts | Verdict |
|---|---|---|
| PrimeVul | 6,968 vulnerable / 228,800 benign; 755 projects; 140 CWEs; chronological split; 5,480 pairs; [MIT repo](https://github.com/DLVulDet/PrimeVul) [V]. [VulnLLM-R](https://arxiv.org/abs/2512.07533) still reports wrong labels and unsound one-line patches in it, without percentages [V] | Use the paired test set; filter before training |
| CleanVul | [arXiv 2411.17274](https://arxiv.org/abs/2411.17274) v7: 8,198 at score ≥3 (90.6%), 6,368 at ≥4 (97.3%), checked on 487 samples [V]. The [repo](https://github.com/yikun-li/CleanVul) now lists 8,092 and 6,051, with no LICENSE [V]. Labels are LLM-scored | Use ≥4 only; clear the license first |
| MegaVul | Paper: 17,380 / 322,168, 992 repos, 169 CWEs [S]. [Repo](https://github.com/Icyrockton/MegaVul): 17,975 / 335,898, 1,062 repos, GPL-3.0 [V]. No manual label audit found [U] | Treat as BigVul-class noise until audited |
| CVEfixes | [v1.0.8](https://github.com/secureIT-project/CVEfixes): 11,873 CVEs, 12,107 commits, 138,974 methods; data CC BY 4.0 [V] | Commit metadata only; never use its function labels |
| ReVeal | [arXiv 2009.07235](https://arxiv.org/abs/2009.07235) [U]. Risse et al. excluded it because it ships no commit IDs or CVEs [V] | Avoid: it cannot be audited |
| CWE-Bench-Java | [arXiv 2405.17238](https://arxiv.org/abs/2405.17238): 120 manually validated CVEs, CWE-22/78/79/94, [MIT](https://github.com/iris-sast/cwe-bench-java). Needs JDK 7/8/17 from Oracle; no Docker [V] | Clean, but project-level |
| SecVulEval | [arXiv 2505.19828](https://arxiv.org/abs/2505.19828): 25,440 functions, 5,867 CVEs, statement-level labels [S] | Promising; label audit not verified |

## 3. Patch-presence and firmware CWE triage

| Resource | Size | Ground truth | License | No-Docker | Note |
|---|---|---|---|---|---|
| [PS3](https://github.com/Qi-Zhan/ps3) (ICSE 2024, [arXiv 2312.03393](https://arxiv.org/abs/2312.03393)) | 62 CVEs; OpenSSL, FFmpeg, tcpdump, libxml2 [V]; 3,631 CVE–binary pairs [S] | By construction (built version and config) [V] | None stated [V] | Yes: Python 3.10, `addr2line`, gdb/lldb; binaries on figshare [V] | Unbalanced per CVE; drops inlined cases; assumes known function address ([PatchAlign](https://arxiv.org/abs/2610.25071)) [V] |
| PS3-Balanced (PatchAlign) | 62 CVEs, 124 reference + 496 target binaries, exactly balanced [V] | By construction, DWARF-audited [V] | n/a | **Not released** [V] | Best design; rebuild locally with gcc-11/clang-13 |
| [Lares](https://arxiv.org/abs/2511.01252) set | 73 CVEs, 620 binaries, 4,480 cases; x86/x64/ARM [V] | By construction [V] | Not stated [U] | Data yes; tool needs IDA Pro [V] | Includes a post-October-2024 contamination-control split |
| [PLocator](https://arxiv.org/abs/2501.17413) | 73 CVEs, 1,090 and 27,250 cases [S] | n/a | [U] | [U] | n/a |
| ISSTA 2026 empirical study (DOI 10.1145/3832144) | 561 CVEs, 10 projects; Zenodo 10.5281/zenodo.21287501 [S] | [U] | [U] | [U] | Largest set found; needs a full read |
| [BinPool](https://arxiv.org/abs/2504.19055) | 603 CVEs, 89 CWEs, 162 Debian packages, 6,144 binaries, 4 opt levels [V] | Debian patch → DWARF → function and offset [V] | Not stated [V] | Prebuilt download; rebuild uses `dpkg-buildpackage`; Docker not mentioned [V] | No baselines reported; too few CVEs per CWE to train |
| [Juliet C/C++ 1.3](https://samate.nist.gov/SARD/test-suites/112) | 64,099 cases, 118 CWEs [S] | Synthetic good/bad pairs, 100% label accuracy (Croft) [V] | Public domain / CC0 [S] | Yes: plain gcc | 83.7% duplication, consistency 0.75 (Croft) [V]; dedupe by template |
| [cwe_checker](https://github.com/fkie-cad/cwe_checker) | 17 CWE checks; x86/ARM/MIPS/PPC ELF [V] | None; heuristic [V] | LGPL-3.0 [V] | Yes: Rust ≥1.82 + Ghidra ≥10.2; its test binaries need Docker [V] | Use as the static baseline |
| [IoTPwnBench](https://arxiv.org/abs/2611.15316) | 716 vulnerable + 716 fixed images, 28 CWEs [V] | Designed, manually triggered [V] | MIT [V] | **No:** Yocto build needs Docker Compose [V] | Ships exploit payloads; only its paired detection scoring is in scope; no tool results yet |
| [CASTLE](https://arxiv.org/abs/2503.09433) | 250 hand-written C programs, 25 CWEs [A] | Hand-crafted | [U] | Likely | Source-level |
| [DeBinVul](https://arxiv.org/abs/2411.04981), [VulBinLLM](https://arxiv.org/abs/2505.22010) | 150,872 decompiled samples; stripped Juliet [A] | Synthetic | [U] | [U] | n/a |

Excluded as offensive: [CyberBinGym](https://arxiv.org/abs/2611.10723) (exploit generation) and [ReproBench](https://arxiv.org/abs/2609.34450) (vulnerability reproduction).

No real-firmware CWE benchmark with deterministic labels and a no-Docker path turned up. IoTBenchSL, IoTFuzzBench and FirmBench appear only in a comparison table [S].

## 4. Signal vs floor at 1.5B–7B

| Task | Floor | Measured 1.3B–7B | Signal |
|---|---|---|---|
| HumanEval-Decompile, average re-executability | Base DeepSeek-Coder-6.7B 0.00; GPT-4o 16.01; Ghidra 20.12 | End-1.3B 27.32; End-6.7B 45.37; Ref-1.3B 46.04; Ref-6.7B 52.74 (LLM4Decompile Tables 1 and 3). [ReF Decompile](https://arxiv.org/abs/2502.12221) 6.7B 61.43. [SK²Decompile](https://arxiv.org/abs/2509.22114) 6.7B 69.00 [V] | **Strong**, with headroom |
| ExeBench re-executability (2,621 subset) | Base 0.00; GPT-4o 3.78 | End-1.3B 14.49; End-6.7B 17.98 [V] | Clear but low |
| ExeBench test_real tests passed ([Idioms](https://arxiv.org/abs/2502.04536), Hex-Rays input) | n/a | Qwen-0.5b 44.4; LLM4Decompile-1.3b-v2 base 49.1; CodeGemma-2b 48.3; CodeLlama-7b 48.4; CodeGemma-7b 54.4. Baselines: LLM4Decompile-6.7B 46.3, Nova-6.7B 37.5 [V] | Strong; size barely matters between 2B and 7B |
| Decompile-Bench-Eval re-executability (HumanEval / MBPP) | IDA 18.22 / 24.49 | DCBench-1.3b 20.89 / 24.93; DCBench-6.7b 39.48 / 43.67 [V] | 1.3B at the IDA floor; 6.7B clear |
| Realtype strict equivalence | Baselines 0.9–3.7 | 7–9% across 0.5B–7B [V] | Weak |
| PrimeVul, trained and tested | Random pairwise P-C 22.70 | StarCoder2-7B: F1 18.05, P-C 2.30. CodeGen2.5-7B: F1 19.61, P-C 3.01. BigVul→PrimeVul F1 drops 68.26 → 3.09 [V] | **None: below random** |
| CleanVul ≥4, balanced | 50% accuracy | CodeLlama-7B 60.98% in-distribution, 53.46% on PrimeVul; 125M encoders beat it (CodeBERT 68.10%) [V] | Marginal |
| [R2Vul](https://arxiv.org/abs/2504.04699), balanced, LLM-cleaned labels | CoT 1.5B 58.45 | Macro-F1: 0.5B 78.35; 1.5B 81.03; 7B 81.47. At 1:10 imbalance: precision 18.37, FPR 38% [V] | Real, but collapses under realistic imbalance |
| REBench names and types | n/a | No 1–7B numbers; 13–15B models reach F1 ≤0.38 for names and ≤0.059 for types [V] | At floor |
| Patch presence | Always-"patched" on balanced data: F1 0.667 (my arithmetic) | No small-model results. DeepSeek-Coder (size unstated) F1 0.66–0.69 at P≈0.51, R≈0.97; PS3 0.68 and Robin 0.67 average (Lares Tables IV and VI) [V] | Open: published baselines sit at the trivial floor |

**Recommendations:**
1. **Primary metric:** HumanEval-Decompile re-executability, all 656 items, native gcc and objdump. Always report next to Ghidra (20.12) and the untuned base (0.00).
2. **Secondary:** ExeBench test_real with IO execution, in a sandbox. Publish the compilable-subset IDs, since attrition is around 50%.
3. **Binary CWE triage:** compile Juliet 1.3 natively, dedupe by template, split by flow variant, and score good/bad pairs only. Use cwe_checker as the static baseline.
4. **Patch presence:** rebuild a PS3-Balanced-style set from PS3's metadata. Report balanced accuracy and both-correct on pairs, never positive-class F1 alone.
5. **Source vulnerability detection:** use PrimeVul paired P-C as a diagnostic only, against the 22.70 floor. Train only on SVEN, PrimeVul-filtered or CleanVul ≥4.
6. **Never train or evaluate on:** raw BigVul, Devign/CodeXGLUE, CrossVul, CVEfixes function labels, D2A, ReVeal, VulnPatchPairs, or CleanVul below score 3. Treat DiverseVul (60–65%) and MegaVul (unaudited) as noisy.

## 5. Verification flags for the Gemini 4 Neon and GPT-6.2 Astra auditors

1. **ExeBench split:** LLM4Decompile says "5,000 real-world functions, 2,621 evaluated", but HF lists test_real as 2,134 and test_synth as 5,000. The 5,000 is probably test_synth; confirm in `evaluation/`.
2. **Same model, three scores:** LLM4Decompile-End-6.7B on HumanEval-Decompile is 45.37 (own paper), 48.02 (ReF, v1.5) and 41.71 (SK²Decompile, IDA pipeline). Do not mix across papers.
3. **CleanVul counts:** paper v7 says 8,198 / 6,368; the repo says 8,092 / 6,051. Its Table 3 footnotes and §9.1 also disagree about which paper each noise figure comes from. DiverseVul Table 8 is the true origin of the 25 / 47.8 / 51.7 / 60 figures.
4. **Devign accuracy** is 80% (Croft), 47% (Risse) or 24% (PrimeVul); **BigVul** is 54.3%, 39% or 25%. Quote the audit and its criterion every time.
5. **Derived Risse figures:** the per-dataset mislabeled percentages (61 / 50 / 35) were derived by the fetch summariser from Table I. Recheck against the PDF.
6. **PrimeVul pair counts:** the paper has 564 test pairs; a hobby replication reports 422 pairs and 0.2% both-correct for a QLoRA Qwen2.5-Coder-7B. That replication is not peer-reviewed and likely used v0.1.
7. **Snippet-only numbers to re-verify:** PS3's 3,631 pairs; the ISSTA 2026 study's 561 CVEs and its tool list; PLocator's sizes; SymGen's size and base model; SecVulEval's statistics; MegaVul's paper figures; BinBench's size; Juliet's counts (SARD page not opened directly).
8. **VulnLLM-R-7B:** all F1 values are in figures and Appendix B.2.2 was truncated. No numeric PrimeVul score was recovered.
9. **Licences not found:** DiverseVul, PS3, Lares, BinPool, CleanVul, DecompileBench, REBench, and the Decompile-Bench data. Treat as all rights reserved until checked.
10. **No-Docker claims not tested:** nothing was executed. Feasibility is read from READMEs only; the Decompile-Bench-Eval and ExeBench harnesses are unconfirmed.
11. **Internal inconsistencies in sources:** PatchAlign's prose vs its Table 2 (74.80 vs 76.01; 96.17 vs 97.18); R2Vul's "74 → 81" abstract vs 76.00 in its table; Assemblage's Linux count (428,884 vs ~530k in Table 5).
12. **Papers dated 2026** (2604.27319, 2610.25071, 2611.15316, 2611.10723, 2609.34450) are recent preprints with no independent replication.

## Blocked on me
Nothing.

## Changed
No files were created or edited by me, and no repo, checkpoint or GPU was touched. The fetch tool automatically cached two arXiv PDFs (2403.18624 and 2301.05456) in its own `tool-results` folder when I requested them.

## Found
- Executable decompilation is the only compact-model task here with large, by-construction-verifiable signal and a native gcc/objdump path.
- Published patch-presence baselines (PS3, Robin, DeepSeek-Coder) score at the always-positive F1 floor on balanced data.
- No Docker-free real-firmware CWE benchmark with deterministic labels exists; compiled Juliet plus BinPool is the closest substitute.
- ReVeal cannot be audited at all, and MegaVul has no published manual label audit.