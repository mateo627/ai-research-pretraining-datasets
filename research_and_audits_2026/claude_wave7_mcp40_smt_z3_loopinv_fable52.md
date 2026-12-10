# Solver-checked formal-methods benchmarks outside Lean 4: audit report (Wave 7 · #40)

**Bottom line:** the C loop-invariant family (Quokka/InvBench, the LaM4Inv/VerIbmc suites, Loopy) is the only group here that both runs natively and shows real spread at 4–8B. ACSL spec generation, TLA+, Alloy and Why3 sit at or near the floor for small models, and several premises in the brief do not hold as written.

Method: every named benchmark was checked against a primary source (arXiv HTML, repo page, Zenodo/HF card). Nothing was installed or executed, so all "runs without Docker" statements are read from install docs, not tested. Status tags: **V** = verified this session, **P** = partial or secondary source, **U** = unverified or from memory.

## 1. Corrections to the brief (for Neon & Astra)

| Claim in brief | Finding | Status |
|---|---|---|
| "AutoFormal-SMT", "SMTBench" are LLM benchmarks | No such LLM benchmark found in two searches. Name matches are solver-side only: `VeriFIT/smt-bench`, `CryptoSMTBench`. | V (absence in search only) |
| "Logic-LM" is a Z3 suite | Repo is `teacherpeterpan/Logic-LLM`. Only AR-LSAT (230 items) uses Z3; the others use Pyke, Prover9, python-constraint. Unexecutable programs fall back to chain-of-thought or a random guess. | V |
| "LiveFMBench-2025" is a 2025 benchmark | Paper is arXiv 2605.01394 (May 2026); "2025" is a split name (360 programs from SV-COMP 2025). The HF card holds only those 360 rows. | V |
| InvBench | Renamed Quokka in v4 of arXiv 2509.21629. A follow-up (Wonda) uses a different 362-instance "InvBench" split. | V |
| Checked by "SeaHorn" | None of the four named C benchmarks uses SeaHorn as oracle. Code2Inv uses Z3, Loopy/AutoSpec/LiveFMBench use Frama-C/WP, Quokka uses UAutomizer (ESBMC secondary). | V |
| "Zero LLM-judge subjectivity" | False for SysMoBench (coding-agent CLI in grading), FM-Bench (BLEU on one task) and VerifyThisBench (model self-assessed "coherence", reported separately). | V |
| "Completely without Docker" | False for SysMoBench (Docker needed for 4 of 11 systems). SeaHorn's README calls Docker "the easiest way"; source build needs LLVM 14. | V |
| "Deterministic" | Verdicts depend on wall-clock timeouts (Loopy: 3 s per prover; Quokka's metric is literally solve time). Under 30-way parallel load these flip. | V for the timeouts; flip risk is my inference |

## 2. Benchmark inventory

| Benchmark | Task → oracle | Size | Repo / data | License | Status |
|---|---|---|---|---|---|
| Code2Inv | Loop invariant → Z3 4.8.7 | 133 C, 120 CHC | `PL-ML/code2inv` | **No LICENSE file** | V |
| Loopy | Invariants → Frama-C 27.1 WP (Z3 4.12.2, Alt-Ergo 2.4.3, CVC4 1.6) | 469 positive of 555 single-loop | `microsoft/loop-invariant-gen-experiments` (archived Jun 2026) | MIT code; data mixed per directory | V |
| AutoSpec | ACSL specs → Frama-C 26.0 WP | 251 programs + 100 mutants | Zenodo 10912658 (1.4 GB) | CC BY 4.0 | V |
| Quokka / InvBench | Invariant → UAutomizer, two queries | 866 eval, 3,589 train | `Anjiang-Wei/Quokka` | Apache-2.0 | V |
| LaM4Inv suite | Invariant → ESBMC | 316 (133 + SyGuS + SV-COMP) | `SoftWiser-group/LaM4Inv` | Not found | P |
| LiveFMBench | ACSL specs → Frama-C 27.1 WP | 630 (270 pre2025 + 360 2025) | HF `fm-universe/Live-FM-Bench` | Apache-2.0 (HF card) | V; eval scripts repo not found |
| FM-Bench | 6 tasks, 5 languages → Frama-C / TLC / Coq / Lean / Dafny | 3,965 items; ACSL and TLA+ subsets are 11–70 items per task | HF `fm-universe` | Not stated | V |
| CASP | C + ACSL pairs → Frama-C | 506 | URL not on abstract page | Not stated | P |
| VerifyThisBench | NL → code + spec + proof, 7 tools | 154 main; 580 relaxed (Why3 261, Frama-C 54) | "Public after anonymity" | Not stated | V |
| Diversify2Verify | Why3 contracts, code, proofs | 73 tasks | `forge-lab/Diversify2Verify` | Not checked | P |
| NL2SMT-FOLIO (SCD paper) | NL → SMT-LIB, Z3 equivalence to gold | ~96 test (my inference from score granularity) | **Not released** | n/a | V that no URL is given |
| TLA+-Bench | NL → TLA+, SANY + TLC | 403 gold, 897 silver; 100 evaluated | Zenodo 21310317, `LUC-AI4FM/tla_benchmark` | Not stated | V |
| "Can LLMs write TLA+" | NL comments → TLA+, SANY + TLC | 205 specs; 26 usable test | No URL in paper | Not stated | V |
| TLAi+Bench | Puzzle → TLA+, TLC + refinement to gold | 9 puzzles, 6 with gold | `tlaplus/TLAiBench` | MIT | V |
| SysMoBench | Code → TLA+ system model | 11 systems | `specula-org/SysMoBench` | Apache-2.0 | V |
| LTL synthesis ("Can LLMs Perform Synthesis?") | TLSF → SMV/AIGER, nuXmv `-ctt` | 433 SYNTCOMP 2025 | No repo given | n/a | V |
| LTL translation (SecDev '26) | NL → LTL, NuSMV equivalence | 306 triples | No repo found | Paper CC BY-NC-ND | P (PDF body unreadable) |
| Alloy4Fun / ARepair | Alloy repair → Alloy Analyzer | 1,938 / 38 faulty specs | `Mohannadcse/AlloySpecRepair`; Zenodo 17390557 (~185k raw entries) | CC BY 4.0 (Zenodo) | P |
| Alloy formula synthesis (Hong et al.) | English → Alloy | 11 properties, 22 + 11 tasks | arXiv 2502.15441 | n/a | P |

No LLM benchmark where the model writes Promela for SPIN turned up; the one SPIN pipeline found generates Promela from XML by a converter.

## 3. Running without Docker/KVM on a 30-vCPU Ubuntu host

The underlying reason holds: each oracle is a plain CPU process that reads a text artifact (formula, spec, annotated C) and prints a verdict. None needs a kernel module, device, GPU, network or OS image, so there is nothing for a container or VM to supply.

| Tool | License | Rootless install route | Status |
|---|---|---|---|
| Z3 | MIT | `pip install z3-solver` (manylinux x86_64 wheel, 5.5.0.0) | V; whether the wheel ships the CLI binary is U |
| cvc5 | BSD-3-Clause | Release binaries | V license; static/GPL-dependency details U |
| Frama-C | LGPL-2.1 | opam binary in `$HOME`, `opam install frama-c` | V; docs say depexts "may require sudo" |
| Why3 | U (not on why3.org page) | opam; v1.9.0 | P |
| Alt-Ergo | **OCamlPro Non-Commercial**; `-free` opam packages are CeCILL-C | opam | V |
| UAutomizer | LGPLv3 + linking exception (badge) | Release archive + JVM | P; Java version U |
| ESBMC | Apache-2.0 (mainly) | Ubuntu release binary | V |
| SeaHorn | Modified BSD | Source build with LLVM 14 (`sudo ./llvm.sh 14`) | V; realistically needs root or Docker |
| Alloy | LICENSE file says Apache text "NOT VALID YET… CURRENTLY MIT" | JAR, Java 17+, bundled Sat4j | V; headless CLI usage U |
| TLC / SANY | MIT | `java -jar tla2tools.jar`, Java 11+ | V |
| SPIN | BSD-3-Clause | Build with cc + yacc | V |
| nuXmv | **Academic / non-commercial, binary only** | Download | V |
| NuSMV | LGPL-2.1 (ZChaff builds restricted) | Download | P |

Risks specific to going container-free:

- **Frama-C system packages.** This is the likeliest snag without sudo; a conda-provided gmp is my suggestion, untested.
- **Code execution.** SPIN compiles a generated `pan.c`, and Promela permits embedded C, so untrusted Promela is untrusted code. TLC can shell out if the CommunityModules jar is on the classpath (from memory, U). Use `bwrap`, `prlimit` and `timeout` instead of Docker.
- **Timeout determinism.** Replace wall-clock limits with resource limits (Z3 `rlimit`; WP step limits are from memory, U), pin versions and cap workers below core count. Quokka itself reports gains plateauing past N=8 "because of resource contention".
- **Published-number drift.** Dropping Alt-Ergo or nuXmv for licence reasons changes the prover portfolio, so pass rates will not match the papers.

## 4. Soundness and anti-cheating

What each benchmark actually enforces:

| Benchmark | Guard present | Known hole |
|---|---|---|
| Code2Inv | Checker builds the three VCs itself; `false` fails initiation, `true` fails the post-condition | Unbounded-integer semantics: VerIbmc excludes 21 of 520 problems for unavoidable overflow and counts "solved only under unbounded ints" separately |
| Quokka | Two queries (invariant holds; invariant suffices) with a soundness theorem; rejects `++`, `--`, `=` in predicates | "Verified invariant" counts trivial ones: in 50 sampled timeouts, 38% restated the assertion and 18% were trivial |
| Loopy | Frama-C checks candidates; Houdini pruning | No vacuity check described; 10 of 71 failures were correct invariants the provers rejected |
| LiveFMBench | AST equivalence of the C code; every original assertion must survive | No check for `requires \false`, `admit`, axioms or weak `assigns`. Unfaithful outputs ran 8.7–72.8% before filtering. A ground-truth example has a tautological invariant |
| FM-Bench | Verifier only | Authors concede infill outputs that omit the property can "escape the verifier" |
| VerifyThisBench | Verifier only | Only 43% of passing solutions self-judged coherent; authors call the pass rate "an optimistic upper bound" |
| TLA+-Bench | Trivial-fixture filter, substantive-pass screen, mutation test | Honest result: 10.0% correct falls to 1.7% mutation-surviving. ALIAS confirms an output defining `TypeOK` as `TRUE` passes |
| "Can LLMs write TLA+" | None | 97–99% of some failure columns are infrastructure errors |
| nuXmv synthesis | `-ctt` blocks passing by deadlock; determinism check | None noted |
| NL2SMT-FOLIO | Bidirectional equivalence to gold | Handling of `unknown` unspecified |
| Logic-LLM | Answer match | 5-option chance is 20%, and fallback answers mix into the score |

Frama-C facts that matter for a hardened harness (verified from the changelog and WP manual):

- **`admit` exists since 23.0** and states hypotheses that are "admitted but not verified". It must be banned lexically.
- **`-wp-smoke-tests` is opt-in and one-sided.** A prover failing to derive `\false` proves nothing about consistency.
- **Axioms slip through.** A November 2026 issue (camelot-os/sentry-kernel #154) shows contradictory axioms letting WP prove `\result == 0` for a function returning 42, with smoke tests on. That the smoke tests missed it is my inference from the filtered output.

Recommended minimum for any harness built on these (my recommendations, not from a paper):

1. **Frozen targets.** The harness, not the model, owns the program text, the target assertions, and the entry function's precondition.
2. **Lexical bans.** For ACSL: `admit`, `axiom`, `axiomatic`, and any added `requires` on the entry point. For Why3: `assume`, `absurd`, `val`, `axiom`.
3. **SMT hygiene.** The harness issues the only `check-sat`; strip `echo`, `set-info :status`, `exit` and `set-option` from model output; score by equivalence to gold, never by a bare sat/unsat label.
4. **TLA+ and Alloy.** Harness-owned invariants over a fixed interface or refinement against gold, plus a non-vacuity run (more than one reachable state; `run {}` satisfiable).
5. **Timeouts count as failure**, and scoring uses fixed goal IDs, not a proved fraction.

## 5. Signal versus floor at 1.5B–7B

| Benchmark | Small-model evidence | Frontier | Verdict |
|---|---|---|---|
| Quokka (866) | Verified invariants: Llama-3.1-8B 342, Qwen2.5-7B 419, LoRA-tuned 431 | gpt-5.2 710 | **Signal**, on the verified-invariant count only. Instances gained over the solver baseline: 5–7 at 60 s, 0 at 500 s, which is floor |
| InvBench-Hard via Wonda (123) | Correct %, base → tuned: Qwen3-4B 22.8 → 44.4; Llama-3.1-8B 14.9 → 45.5; Mistral-7B 18.4 → 31.4; Qwen3-0.6B 28.5 → 27.9 | GPT-5.2 72.4 | **Best fine-tuning signal found.** The 0.6B base beating the 4B base suggests trivial invariants inflate the floor (my inference) |
| VerIbmc suites (499) | Qwen2.5-7B 352, Llama-3.1-8B 342 (best of 3) | GPT-OSS-120B 431 | **Signal, but scaffold-heavy:** 189 of 499 are solved with no LLM at all |
| Code2Inv (133) | Qwen2.5-7B 104, Llama-3.1-8B 111 inside VerIbmc | 133/133 reported for o1-mini + Z3 and for LaM4Inv | Signal at 7B, **ceiling-saturated** above |
| Loopy (469) | None at or below 7B; CodeLlama-34B only in a figure | GPT-4 398 | Unknown |
| LiveFMBench | Smallest tested is Qwen3-32B: 6.33% pass@1 pre2025, 0.29% on 2025 | DeepSeek-R1 34.7% / 15.7% | **Floor expected** at 7B (extrapolation) |
| FM-Bench ACSL-WP | Base 7–8B: 0–1.6%. Tuned: 15.9–17.5% on segment generation (63 items), 0% on full proofs (14 items) | DeepSeek-R1 3–21% | Floor outside one sub-task; n too small |
| NL2SMT-FOLIO | Pass@1: Mistral-7B 4.2, Qwen2.5-7B 15.6, Qwen3-4B 17.7; distilled Qwen2.5-7B 44.1 | Teacher score not reported | Signal, but **not reproducible** (nothing released) |
| TLA+-Bench (100) | gpt-oss-20b 1%, qwen2.5-coder-32b 1%, llama3.3-70b 0% | Opus 4.5 16% | **Floor** |
| "Can LLMs write TLA+" (26) | r1:8b 14/26, r1:1.5b 3/26, one strategy only | GPT-5 7/26 | Unreliable: single run, no vacuity check, n=26 |
| nuXmv LTL synthesis (433) | Smallest is Qwen2.5-Coder-32B: 50 | GPT-5 229 | Floor expected |
| VerifyThisBench | No small models; Qwen-72B 0% on Why3 and Frama-C main | 9–11% best | Floor |
| Alloy | No small-model results found | n/a | Unknown |

## 6. Unverified or conflicting items

- **Code2Inv score in VerIbmc.** A search summary said 133/133 for the best configuration; the fetched table shows 127 plus an unspecified share of 14 "unbounded-int only" solves.
- **Code2Inv baseline.** The original tool's own score is cited as 92, 106 and 110 in three papers.
- **VerifyThisBench relaxed size.** 580 in v2 of the paper; 481 in a third-party comparison table.
- **Alloy4Fun faulty-spec count.** 1,935, 1,936 or 1,938 depending on source.
- **Quokka baseline.** UAutomizer's own solved count is not in the visible text, and the last ~5k characters of the paper were not read.
- **LiveFMBench.** Solver versions, timeouts, the "assertion filtering" criteria, and where the pre2025 split is hosted are not stated. The setup lists 15 models but the tables show fewer.
- **SV-COMP task licences.** The repository is labelled Apache-2.0 but ships GPLv2 and GPLv3 texts; per-file terms were not checked. This affects Quokka, LiveFMBench-2025 and Loopy data.
- **From memory only:** Why3's licence (LGPL 2.1 with exception), SATLM as a Z3-based suite, Alloy's headless `exec` command, WP step limits, TLC's shell-exec module.
- **Not looked at:** SV-COMP invariant witness validators, CHC-COMP, hardware assertion suites (FVEval, NL2SVA), Dafny/Verus benchmarks (out of the stated scope).

## Blocked on me

Nothing. A decision for the auditors: whether non-commercial licences (Alt-Ergo, nuXmv) and the unlicensed Code2Inv repo are acceptable for the intended use.

## Changed

No files were created, edited or deleted by me, and no jobs were run. One side effect: the fetch tool cached a copy of arXiv 2604.07321's PDF in the session's own tool-results folder, outside the working directory. No TASKS.md was written because of the read-only rule.

## Found

- The loop-invariant family is the only one with verified spread at 4–8B and a native, permissively licensed toolchain (Quokka: Apache-2.0, UAutomizer/ESBMC).
- Every ACSL, TLA+ and Why3 benchmark checked has either a documented vacuity hole or no vacuity check at all; TLA+-Bench's own mutation test cuts its pass rate from 10.0% to 1.7%.
- Two of the brief's named suites do not exist as LLM benchmarks, and "Logic-LM" is Z3-backed for only one of five datasets.

Sources:
- [Code2Inv repo](https://github.com/PL-ML/code2inv) · [Code2Inv CAV'20](https://www.cis.upenn.edu/~mhnaik/papers/cav20.pdf)
- [Loopy repo](https://github.com/microsoft/loop-invariant-gen-experiments) · [Loopy paper](https://arxiv.org/abs/2311.07948) · [iRank](https://arxiv.org/abs/2310.09342)
- [AutoSpec paper](https://arxiv.org/abs/2404.00762) · [AutoSpec artifact](https://zenodo.org/records/10912658)
- [Quokka / InvBench](https://arxiv.org/abs/2509.21629) · [Quokka repo](https://github.com/Anjiang-Wei/Quokka) · [Wonda](https://arxiv.org/abs/2603.15510)
- [VerIbmc](https://arxiv.org/abs/2606.16886) · [LaM4Inv](https://dl.acm.org/doi/pdf/10.1145/3691620.3695014) · [Clause2Inv](https://dl.acm.org/doi/pdf/10.1145/3728920) · [Hybrid LLM + Z3](https://arxiv.org/pdf/2508.00419) · [Lemur](https://arxiv.org/abs/2310.04870)
- [LiveFMBench](https://arxiv.org/abs/2605.01394) · [LiveFMBench HF card](https://huggingface.co/datasets/fm-universe/Live-FM-Bench) · [FM-Bench](https://arxiv.org/abs/2501.16207) · [CASP](https://arxiv.org/abs/2508.18798) · [VerifyThisBench](https://arxiv.org/abs/2505.19271) · [NTP4VC](https://arxiv.org/abs/2601.18944) · [Diversify2Verify](https://arxiv.org/abs/2607.09366)
- [Logic-LLM repo](https://github.com/teacherpeterpan/Logic-LLM) · [Logic-LM paper](https://arxiv.org/abs/2305.12295) · [Stratified Consistency Distillation](https://arxiv.org/abs/2608.30258) · [Proof-R1](https://arxiv.org/abs/2609.37203) · [VeriFIT/smt-bench](https://github.com/VeriFIT/smt-bench)
- [TLA+-Bench](https://arxiv.org/abs/2607.23425) · [Can LLMs Write Correct TLA+](https://arxiv.org/abs/2606.05792) · [ALIAS](https://arxiv.org/abs/2610.29767) · [SysMoBench repo](https://github.com/specula-org/SysMoBench) · [TLAiBench](https://github.com/tlaplus/TLAiBench)
- [Can LLMs Perform Synthesis?](https://arxiv.org/abs/2603.20264) · [LTL translation](https://arxiv.org/abs/2604.07321)
- [Alloy4Fun dataset](https://zenodo.org/records/17390557) · [LLM Alloy repair](https://arxiv.org/pdf/2404.11050) · [LLMs writing Alloy formulas](https://arxiv.org/pdf/2502.15441)
- [Frama-C install](https://frama-c.com/html/get-frama-c.html) · [Frama-C changelog](https://www.frama-c.com/html/changelog.html) · [WP manual](https://frama-c.com/download/frama-c-wp-manual.pdf) · [sentry-kernel #154](https://github.com/camelot-os/sentry-kernel/issues/154)
- [Alt-Ergo licence](https://raw.githubusercontent.com/OCamlPro/alt-ergo/next/LICENSE.md) · [Why3](https://www.why3.org/) · [z3-solver on PyPI](https://pypi.org/project/z3-solver/) · [cvc5](https://github.com/cvc5/cvc5) · [Ultimate](https://github.com/ultimate-pa/ultimate) · [ESBMC](https://github.com/esbmc/esbmc) · [SeaHorn](https://github.com/seahorn/seahorn)
- [Alloy repo](https://github.com/AlloyTools/org.alloytools.alloy) · [Alloy LICENSE](https://raw.githubusercontent.com/AlloyTools/org.alloytools.alloy/master/LICENSE) · [TLA+ tools](https://github.com/tlaplus/tlaplus) · [SPIN LICENSE](https://raw.githubusercontent.com/nimble-code/Spin/master/LICENSE) · [nuXmv licence](https://nuxmv.fbk.eu/license.html) · [NuSMV downloads](https://nusmv.fbk.eu/downloads.html)
- [SV-Benchmarks GitLab](https://gitlab.com/sosy-lab/benchmarking/sv-benchmarks) · [SV-COMP 2025 Zenodo](https://zenodo.org/records/15012096)