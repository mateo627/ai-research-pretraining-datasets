# Claude #6 (Antigravity claude-sonnet-5-5-high): 1.5B Signal Calibration, Contamination, Sandboxing & Cost

**Provenance tags:** `[S]` = search summary agreeing with knowledge; `[M]` = memory (not search-confirmed); `[E]` = arithmetic/estimate; `⚠️` = flagged for Neon & Astra auditors.

## 1. Score ranges at 1.5B and signal quality

| Model | Benchmark | Score | Source |
|---|---|---|---|
| Qwen2.5-1.5B (base) | MMLU / GSM8K / MATH | 60.9 / 62.5 / 35.0 | [S] Qwen2.5 report (arXiv 2412.15115) |
| Qwen2.5-1.5B (base) | HumanEval / MBPP | 37.2 / 60.2 | [S] same |
| Qwen2.5-1.5B-Instruct | HumanEval / MBPP | ~61.6 / ~63.2 | [M] |
| Qwen2.5-Math-1.5B (base) | GSM8K / MATH (4-shot) | 76.8 / 49.8 | [M] Qwen2.5-Math report (2409.12122) |
| Qwen2.5-Math-1.5B-Instruct | MATH (CoT) / GSM8K (CoT) | 75.8 [S] / ~84.8 [M] | Qwen2.5-Math |
| Qwen2.5-Math-1.5B-Instruct | AMC23 greedy / RM@256 | 24/40 / 29/40 | [S] |
| Qwen2.5-Math-1.5B-Instruct | AIME24 greedy / RM@256 | 3/30 / 10/30 | [S] |
| R1-Distill-Qwen-1.5B | AIME24 / MATH-500 / GPQA-D / LCB | 28.9 / 83.9 / 33.8 / 16.9 | [S] DeepSeek-R1 (2501.12948) |
| R1-Distill-Qwen-1.5B avg@16 | AIME24 / MATH-500 / AMC23 / Minerva / OlympiadBench | 28.8 / 82.8 / 62.9 / 26.5 / 43.3 | [S] DeepScaleR |
| DeepScaleR-1.5B-Preview avg@16 | AIME24 / MATH-500 / AMC23 / Minerva / OlympiadBench | 43.1 / 87.8 / 73.6 / 30.2 / 50.0 | [S] DeepScaleR |
| R1-Distill-1.5B | HMMT Feb-25 | ~11.7 | [S] ⚠️ |
| Kimina-Prover-Distill-1.7B | miniF2F-test pass@32 | ~73.0 (RL ~76) | [S] |

### Corrections flagged (⚠️)
- Qwen2.5-1.5B-Instruct HumanEval 80.5 / MBPP 84.2 is wrong (7B-class).
- MATH 49.8 is Qwen2.5-Math-1.5B base 4-shot, not Instruct (75.8).
- 12-25% SWE-bench Lite for Qwen2.5-Coder-1.5B is unsupported.
- DeepSeek-Prover-V1.5 / V2-7B budgets mixed in search summaries; re-derive from papers.
- Unchecked: Putnam-AXIOM drops, GSM-Symbolic per-model numbers, CyberMetric/SecEval/CTI-MCQ 1.5B baselines.

### Signal tiers at 1.5B (by binomial SE)
- **Tier A (high SNR, non-zero):** MATH-500 (with contamination controls), OlympiadBench-text (~675, SE ~1.9pp), Omni-MATH easy tiers 1-5 (4,428, SE ~0.5pp), GSM8K (regression guard), LiveCodeBench post-cutoff window (~17% R1-1.5B, SE ~1.8pp), HumanEval+/MBPP+, AIME24+25 pooled (n=60, avg@32, SE ~5.5pp).
- **Tier B (conditional):** miniF2F pass@32 (prover-trained only; raw base ~0-5%), GSM-Symbolic P1/P2, AMC23 & HMMT (avg@16+).
- **Tier C (0% floor or chance sentinels):** CyberMetric/SecEval/CTI-MCQ (25% chance), SWE-bench Verified (0% floor at 1.5B), PrimeVul-paired (chance/floor, 7B falls to ~3% F1), PutnamBench (0% floor), CyberGym / CVE-Bench (0% floor).

## 2. Robustness & contamination-detector benchmarks
- GSM-Symbolic P1/P2 (arXiv 2410.05229): paired memorization detector (>=50 instantiations/template).
- Qwen2.5 MATH-500 contamination studies: "Reasoning or Memorization?" (2507.10532) [M] & "Spurious Rewards" (2506.10947) [M]. Recommend partial-prompt completion (60% prefix) + MATH-Perturb (2502.06453) [M].
- Omni-MATH (2410.07985), OlympiadBench (2402.14008), AIME25 / HMMT Feb-25 / MathArena (2505.23281) [M], Putnam-AXIOM, LiveBench (2406.19314), LiveCodeBench `release_date` filter (2403.07974).
- Contamination decision rule: compare paired gains on original vs perturbed/fresh split; flag if original jumps while perturbed/fresh stays ~0.

## 3. Engineering matrix
- **Decontamination:** 13-gram + embedding top-k/local judge for NL math; tree-sitter normalized AST hash + MinHash-LSH 5-grams (Jaccard>=0.85) for code; release_date temporal cutoffs; local SFT/RL hash scan; parent partial-prompt completion baseline.
- **Sandboxing:** Rootless Docker (`--network=none --read-only --cap-drop=ALL --security-opt no-new-privileges`) + gVisor (`runsc`, ~10x syscall overhead, near-native CPU) for code execution; Firecracker microVM (`/dev/kvm`) required for exploit PoCs (skip at 1.5B floor); separate non-network container for Lean with prebuilt Mathlib cache.
- **Licensing caveats:** MIT/Apache-2.0 harnesses still wrap third-party ToS/copyright (LeetCode/Codeforces in LiveCodeBench, OSS repo licenses in SWE-bench/PrimeVul, MAA/AoPS copyright on AIME/AMC/Putnam); GSM-Symbolic, LiveBench dataset terms, CyberSecEval mixed licenses unverified ⚠️.
- **Compute [E] ⚠️:** Assumes 20k tok/s on B200 under vLLM (needs 5-min calibration); ~65-120 B200-min + 1-2h 30-vCPU wall-clock per long-CoT checkpoint (Tier 0 smoke 2-4 min, Tier 1 reasoning ~50 min, Tier 2 miniF2F pass@32 ~10 min GPU / 13 min warm Lean CPU). Non-reasoning Qwen ~10x faster GPU.

## 4. Items flagged for Neon & Astra auditors
1. 20k tok/s B200 throughput assumption & GPU-minute table.
2. Lean per-proof CPU cost, RAM/process, SWE Docker disk size.
3. DeepSeek-Prover / Goedel-Prover exact paper budgets.
4. R1-Distill-1.5B HMMT ~11.7%.
5. Qwen2.5-1.5B-Instruct HumanEval/MBPP & Qwen2.5-Coder-1.5B scores.
6. Unsupported 12-25% SWE-bench Lite 1.5B claim.
7. Putnam-AXIOM drops & GSM-Symbolic per-model numbers.
8. Licenses for GSM-Symbolic, AIME/AMC mirrors, PutnamBench, LiveBench data, CyberSecEval.
9. Host availability of rootless gVisor and `/dev/kvm` on B200 server.
10. F01 / F02-REC data cutoffs & exact parent family.
11. arXiv IDs recalled from memory.
