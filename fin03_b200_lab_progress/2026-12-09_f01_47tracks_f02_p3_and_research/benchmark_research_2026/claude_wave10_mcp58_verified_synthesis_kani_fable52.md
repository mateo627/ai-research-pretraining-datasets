# Verified Code Synthesis, Auto-Spec and BMC Benchmarks (2024–2026): Research Report, Wave 10 · Sub #58

Read-only: no files, repos, checkpoints or GPUs were touched. Nothing was installed or executed; all findings come from arXiv full texts, repo LICENSE files, release pages and official docs.

**Tags:** **[V]** read in the primary source this session · **[S]** search snippet only · **[I]** inferred · **[U]** unverified (from memory or not found).

## Bottom line

- **Compact models climb only after verifier-in-the-loop training.** Untrained 4–8B models gain little from error-message loops (8.1→16.5%, 9.3→12.3%, CodeLlama-7B about 1 point above the no-LLM floor).
- **After fine-tuning, the inference-time loop adds 1–3 points in Dafny at ≤8B.** It adds much more in Verus when the model was trained to debug (1.3B: 40.3→57.6%).
- **Frontier models convert iterations into wins.** Gemini-3 Flash triples its Dafny pass rate over 15 rounds, while GPT-OSS-120B saturates by round 3.
- **No standard Kani or CBMC harness-synthesis benchmark exists.** Only paper-specific sets, all run with frontier models. The nearest compact-model BMC evidence is ESBMC invariant synthesis.

## 1. Benchmark suites

| Suite | arXiv | Tasks | License | Headline result |
|---|---|---|---|---|
| VeriCoding | [2509.22908](https://arxiv.org/abs/2509.22908) | 12,504 specs: Dafny 3,029 / Verus 2,334 / Lean 7,141; 6,174 new [V] | MIT [V] ([repo](https://github.com/Beneficial-AI-Foundation/vericoding)) | 82.2 / 44.3 / 26.8% are **model-union** figures. Best single model: 67.5% Dafny (Opus 4.1), 30.9% Verus and 17.9% Lean (GPT-5). 5 attempts per task [V] |
| Clover / CloverBench | [2310.17807](https://arxiv.org/abs/2310.17807) | 60 Dafny [S]; DafnyBench text says 62 [V] | MIT [V] | Accepts up to 87% of correct instances, zero false positives; found 6 wrong programs in MBPP-DFY-50 [V] |
| DafnySynthesis (MBPP-DFY-153) | [2402.00247](https://arxiv.org/abs/2402.00247) | 178 prompted, 153 verified solutions [V] | GPL-3.0 [V] | GPT-4: 58% with RAG-CoT, 19% contextless, 10% signature [V] |
| DafnyBench | [2406.08467](https://arxiv.org/abs/2406.08467) | 782 programs [V] | Apache-2.0 [V] | Claude 3 Opus 68% at n=10; **26.9% verify with no LLM** [V] |
| AutoVerus / Verus-Bench | [2409.13082](https://arxiv.org/abs/2409.13082) | 150 [V] | MIT [V] | 137/150 with the agent vs 67/150 direct GPT-4o [V] |
| SAFE / VerusBench | [2410.15756](https://arxiv.org/abs/2410.15756) | 139 [I, from percentages] | CC BY 4.0 paper; [training data](https://huggingface.co/datasets/microsoft/Verus_Training_Data) license not checked | See section 2 |
| miniCodeProps | [2406.11915](https://arxiv.org/abs/2406.11915) | 201 Lean 4 specs [V] | MIT eval repo [V]; dataset license not checked | Medium+hard: 4.3–8.7% [V] |
| VERINA | [2505.23135](https://arxiv.org/abs/2505.23135) | 189 Lean [V] | **Conflict:** paper says GPL-3.0, repo LICENSE is Apache-2.0 [V] | o3 pass@1: 72.6% code, 52.3% spec, 4.9% proof [V] |
| CLEVER | [2505.13938](https://arxiv.org/abs/2505.13938) | 161 Lean [V] | MIT [V] | Best end-to-end 0.621% (1/161) [V] |
| FVAPPS (proof-carrying code) | [2502.05714](https://arxiv.org/abs/2502.05714) | 4,715; 1,083 curated [V] | MIT per VeriCoding's table; repo not checked | Sonnet 30%, Gemini 18% of 406 theorems [V] |
| AlgoVeri | [2602.09464](https://arxiv.org/abs/2602.09464) | 77 algorithms × 3 languages [V] | Apache-2.0 [V] | Gemini-3 Flash after semantic filter: 40.3 / 24.7 / 7.8% [V] |
| VeruSAGE-Bench | [2512.18436](https://arxiv.org/abs/2512.18436) | 849 system proofs [V] | Source projects MIT [V] | Open-weight Qwen3.5 (397B): 25% hands-off, 45% hands-on [V] |
| KaPilot (Kani specs) | [2607.21957](https://arxiv.org/abs/2607.21957) | 124 unsafe Rust functions (54 + 70) [V] | No LICENSE file found [V] | 88.9% / 71.4% spec success; GPT-5, DeepSeek-v3.2, Sonnet 4 [V] |
| HarnessLLM (Kani harnesses) | [2607.22161](https://arxiv.org/abs/2607.22161) | 294 scenarios, 9 crates [V] | Not checked | 100% within 10 iterations vs Autoharness 41%; GPT-4.1 [V] |
| AutoSOUP (CBMC unit proofs) | [2605.10712](https://arxiv.org/abs/2605.10712) | 177 components, 4 embedded OSes [V] | Not checked | Result numbers not extracted |
| BMC-Agent (CBMC, ESBMC, Kani) | [2605.21434](https://arxiv.org/abs/2605.21434) | Mixed corpora [V] | Not checked | Claude Sonnet 4.5/4.6 backbone [V] |

## 2. Verifier-feedback loops at 1.5B–8B

| Model | Setting | Before | After training | With inference-time feedback |
|---|---|---|---|---|
| DeepSeekCoder-1.3B ([SAFE](https://arxiv.org/abs/2410.15756), App. E.4) | VerusBench proofs | 1.44% @1, 6.47% @10 | 21.58% @1, 40.29% @10 | 27.34% @1, **57.55% @10** [V] |
| Llama-3.1-8B (SAFE) | Same | 3.60% @1 | 46.04% @1, 55.40% @100 | 52.52% @2, 64.03% @100 [V] |
| Qwen2.5-Coder-3B ([PSV](https://arxiv.org/abs/2512.18160)) | Verus code + proof, pass@1 | Baselines: 24.06 / 6.48 / 7.24% | 65.63 / 36.78 / 19.07% (Dafny2Verus / MBPP / HumanEval) | None; verifier used in self-play training only [V] |
| Qwen2.5-Coder-7B ([ATLAS](https://arxiv.org/abs/2512.10173)) | DafnyBench | 31.8% pass@1 | 55.8% pass@1 | 56.9% pass@10: plateaus [V] |
| Gemma-4-E4B, ~4.5B effective ([Learning from Mutants](https://arxiv.org/abs/2611.19569)) | 472 DafnyBench programs, invariants only | 8.1% | 50.8% | Base 16.5%; fine-tuned 53.6% (k=5) [V] |
| Qwen3.5-4B (same paper) | Same | 9.3% | 53.6% | Base 12.3%; fine-tuned 54.4% [V] |
| Qwen2.5-7B ([DafnyPro](https://arxiv.org/abs/2601.05385)) | **197-program held-out split** | — | — | 68% after 5 attempts [V] |
| Llama-3.1-8B ([dafny-annotator](https://arxiv.org/abs/2411.15143)) | DafnyBench test methods | 15.7% | 50.6% | Greedy verifier-guided search throughout [V] |
| CodeLlama-7B ([DafnyBench](https://arxiv.org/abs/2406.08467)) | 782 programs | — | — | 28.0% at n=10 vs 26.9% floor [V, via ATLAS table] |
| Qwen2.5-7B / Llama-3.1-8B ([VerIbmc](https://arxiv.org/abs/2606.16886), ESBMC) | 499 C invariant problems, 10 refinement rounds | Symbolic only: 75 | — | 352 and 342 solved; LLM-only 328 and 307 [V] |
| ntp-ctx-1.3B ([miniCodeProps](https://arxiv.org/abs/2406.11915)) | Lean tactic search | — | — | 35.8% vs GPT-4o 34.8% (37.3% with refinement) [V] |
| Goedel-Prover-V2-8B ([2508.03613](https://arxiv.org/abs/2508.03613); maths, not code) | miniF2F pass@32 | — | 84.6% | 86.7% with 2 self-correction rounds [V] |

Frontier reference points:
- **DafnyBench:** Claude 3 Opus goes 53.8→67.8% from pass@1 to pass@10 with feedback; Opus 4.1 reaches 89.2% [V].
- **VERINA:** o4-mini goes 7.41→22.22% on Verina-A after 64 refinement rounds, but only 1.23→6.17% on Verina-B [V].
- **Not found:** no 1.5B–8B result on Kani or CBMC harness synthesis (three searches; not exhaustive).

## 3. Anti-gaming traps and deterministic defenses

| Trap | Evidence | Deterministic defense |
|---|---|---|
| Proof holes: `assume(false)`, `admit()`, `sorry`, `{:axiom}`, `{:verify false}`, `external_body` | VeriCoding, DafnyBench App. E, AutoVerus and AlphaVerus all report it. Gemini-3 Flash drops 55.84→40.26% on AlgoVeri Dafny after filtering [V] | Verus `--no-cheating` rejects assume, admit, external_body and assume_specification [V, [config.rs](https://github.com/verus-lang/verus/blob/main/source/rust_verify/src/config.rs)]. `dafny audit` reports `{:axiom}`, `{:verify false}`, `assume`, `{:extern}` with contracts, and `decreases *` [V, [user guide](https://github.com/dafny-lang/dafny/blob/master/docs/DafnyRef/UserGuide.md)]. Lean: axiom allow-list via [comparator](https://github.com/leanprover/comparator) [V] |
| Spec tampering: `ensures true`, `requires false`, edited code | VeriCoding, DafnyPro, AutoVerus [V] | Freeze the spec and splice model output into holes only (VeriCoding). AST diff after stripping annotations (DafnyPro diff-checker, AutoVerus Lynette). Comparator checks the statement and its transitive definitions are identical [V] |
| Vacuous preconditions | KaPilot: "a specification that passes Kani may still be … vacuous" [V] | Dafny `--warn-contradictory-assumptions`, with warnings as failures [V]. Kani: require zero `UNREACHABLE` checks and a satisfied `kani::cover!` [V, [docs](https://model-checking.github.io/kani/verification-results.html)]. Add an `assert(false)` reachability probe after the preconditions |
| Weak postconditions | [Re:Form](https://arxiv.org/abs/2507.16331): the 0.5B model reaches 92.8% verified but only 20.7% spec-superiority under a verification-only reward. VeriCoding audit: about 9% of solved specs too weak, 15% badly translated [V] | Implication check against a ground-truth spec (Re:Form, KaPilot, CLEVER isomorphism proof). Positive and negative tests (VERINA, ATLAS). Verify a trivial body against the spec and reject if it passes (AlphaVerus exploit model) |
| Spec leaks the implementation | CLEVER Fig. 3 [V] | Non-computable specs (CLEVER); ghost functions in Dafny and Verus (partial, per VeriCoding) |
| Free wins | 26.9% of DafnyBench verifies with no hints [V] | Exclude them: 782→472 (Learning from Mutants), 782→562 (AlphaVerus) [V] |
| BMC bound and harness games: low unwind, over-constrained `kani::assume`, stubs, fabricated types | Kani tutorial; HarnessLLM; [2611.19267](https://arxiv.org/abs/2611.19267) reports property-specification errors in real harnesses [V] | Keep unwinding assertions on; never use CBMC `--partial-loops` [V, [manual](https://github.com/diffblue/cbmc/blob/develop/doc/cprover-manual/cbmc-unwinding.md)]. Lock regions and AST-check for redefined types (HarnessLLM). Require a coverage threshold |
| Comment-splice across blocks | Anticipated by VeriCoding, not observed [V] | Parse each block standalone and reject unbalanced comment tokens |
| Lean executable differs from the proved definition: `@[implemented_by]`, `@[extern]`, `native_decide` | [U], from memory | Ban those attributes at AST level, apply the axiom allow-list, and test the compiled binary |
| Unfaithful ACSL specs for C | [LiveFMBench](https://arxiv.org/abs/2605.01394): accuracy drops about 20% after filtering [V] | Diff the code context; reject changed code |

## 4. Zero-Docker native Linux x86_64 ranking

None of the five needs Docker. The ranking is from docs and release assets only, and the gaps are small.

| Rank | Tool | Version checked (2026-12-09) | Native install | License | Friction |
|---|---|---|---|---|---|
| 1 | Lean | 4.34.1 exists (2026-09-24); latest is 4.36.0 [V] | elan script or `lean-4.34.1-linux.tar.zst`; no root [V] | Apache-2.0 [V] | On 4.34.1 comparator is an external tool needing landrun and lean4export; `lake comparator` is built in only from 4.35.0 [V] |
| 2 | Dafny | 4.11.0 (2025-08-25, still "latest") [V] | Ubuntu 22.04 x64 zip plus .NET 8.0 [V] | MIT [V] | Needs the .NET runtime |
| 3 | Kani | 0.68.0 (2026-09-16) [V] | `cargo install --locked kani-verifier && cargo kani setup`; user-space [V] | MIT / Apache-2.0 [V] | Needs rustup; downloads a bundle to `~/.kani` |
| 4 | CBMC | 6.11.0 (2026-08-21) [V] | `.deb` for Ubuntu 22.04 and 24.04 [V] | BSD 4-clause, with advertising clause [V] | Root for dpkg, or manual extraction |
| 5 | Verus | 0.2026.12.06.d8ac11a [V] | x86-linux zip; binaries target Ubuntu 24.04 [V] | MIT [V] | Needs the exact Rust toolchain `./verus` prints; rolling releases, so pin the hash |

## 5. Verification flags for the Gemini 4 Neon and GPT-6.2 Astra auditors

1. **VeriCoding headline is a union.** 82/44/27% is the model union, not a single model. The paper's text says 44.2% for Verus and its table says 44.3%.
2. **VERINA is inconsistent across versions and licenses.** v3 reports o3 at 72.6 / 52.3 / 4.9% [V]; v2 reportedly had o4-mini at 61.4 / 51.0 / 3.6% [S]. Paper says GPL-3.0, repo says Apache-2.0.
3. **SAFE abstract numbers changed.** v3 says 52.52% vs GPT-4o 14.39% [V], which matches Llama-3.1-8B with debugging at Accuracy@2. v1 said 70.50% vs 24.46% [S]. The 139-task size is inferred.
4. **Subset denominators differ.** DafnyPro's 68% is on 197 programs; Learning from Mutants uses 472 programs, invariants only. Neither is comparable to full-782 scores.
5. **Task-count mismatches.** DafnySynthesis is 153 (paper), 164 (DafnyBench) or 228 (ATLAS: 178 test + 50 train). CloverBench is 60 [S] or 62.
6. **Extraordinary claim, abstract only.** [Eureka](https://arxiv.org/abs/2611.41292) claims 188/189 VERINA and 77/77 AlgoVeri with an open-weight model. Audit before citing.
7. **Post-cutoff models.** Gemma-4-E4B, Qwen3.5-4B, GPT-5.3 Codex and Gemini-3 Flash appear only in the papers themselves; I have no independent knowledge of them.
8. **Unconfirmed tool facts.** That CBMC 6 enables unwinding assertions by default [U]. The Lean attribute traps in section 3 [U]. Dafny 4.11.0 being 15 months old yet "latest" is what GitHub's redirect shows; re-check.
9. **Figure-only data.** DeepSeek-Prover-V2-7B on VERINA with refinement is in a figure; no numbers extracted.
10. **Venues.** Confirmed from arXiv comments: AutoVerus (OOPSLA 2025), AlgoVeri (ICML 2026), DafnySynthesis (FSE 2024), Kani (ASE 2026). Snippet-only: SAFE (ICLR 2025), CLEVER (NeurIPS 2025 D&B), VERINA (ICLR 2026).
11. **Gaps in what I checked.** GitHub's API was rate-limited, so no stars or activity data. Licenses were read from LICENSE files on main/master/develop only; none found for `cmu-l3/alphaverus` or `MinghuaWang/KaPilot`. Hugging Face dataset licenses were not checked.
12. **Absence claims are soft.** "No Kani/CBMC benchmark" and "no 1.5–8B BMC results" rest on a handful of searches.
