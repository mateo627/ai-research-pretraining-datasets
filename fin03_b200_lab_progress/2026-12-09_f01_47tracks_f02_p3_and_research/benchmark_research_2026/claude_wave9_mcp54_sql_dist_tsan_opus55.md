# Research report (Wave 9, Sub #54): benchmarks for SQL equivalence, distributed-protocol invariants, and weak-memory concurrency (2024–2026)

This was read-only: no files written, no repos or GPUs touched. I checked arXiv abstract and HTML pages and GitHub READMEs, and pulled licenses, stars and last-push dates from the GitHub REST API on 2026-12-09.

**Tags used below:**
- **[V]** I confirmed it on the primary page (arXiv abstract/HTML or the repo README/API).
- **[S]** It comes only from a search snippet or secondary page; I did not open the source.
- **[M]** It is from my own background knowledge; I did not re-check it this session.
- **[X]** I searched and did not find it.

Nothing was executed. I am on a Windows host and the task forbade local runs, so every "zero-Docker" verdict is a reading of the documented requirements, not a test.

---

## 1. SQL reasoning beyond basic NL2SQL

### 1a. Benchmarks

| Benchmark | arXiv / venue | Size | Engines | Licence | Zero-Docker on Linux x86_64 | 1.5B–8B results |
|---|---|---|---|---|---|---|
| **BIRD-CRITIC / SWE-SQL** | [2506.18951](https://arxiv.org/abs/2506.18951), NeurIPS 2025 [V] | 530 tasks on PostgreSQL; 570 on four dialects ("open"); 200 in the flash-exp split [V] | Postgres, MySQL, SQL Server, Oracle | Code MIT, data CC BY-SA 4.0 [V] | **No.** Evaluation uses `docker compose` with database dumps [V] | Qwen2.5-Coder-7B: 23.40 base → 31.32 with Bird-Fixer on PG; 17.89 → 21.58 on Multi. Llama-3.1-8B: 16.98 → 24.34 on PG. Best baseline is o3-mini at 38.87 [V, paper Table 3] |
| **BIRD-CRITIC-1.0-SQLite** | Same repo; released 2026-03-23 [S, HF card] | 500 issues (`SQLite_0` … `SQLite_499`) on BIRD databases [S] | SQLite | Data assumed CC BY-SA, as for the other splits [S] | **Likely yes**, because the databases are SQLite files. I could not confirm that its evaluation script skips the container [S] | Snippet says three RL models were released with it: BIRD-Talon-7B, BIRD-Talon-14B and BIRD-Zeno-7B. I found no scores [S] |
| **Six-Gym-SQLite** (training set) | [HF](https://huggingface.co/datasets/birdsql/six-gym-sqlite) | 5,000 instances [S]. The PG Six-Gym in the paper has about 3,301 [V] | SQLite | — | Likely yes [S] | This is training data for SFT/RL, not a test set |
| **Spider 2.0** | [2411.07763](https://arxiv.org/abs/2411.07763), ICLR 2025 Oral [V] | Lite: 547 tasks (214 BigQuery, 198 Snowflake, **135 SQLite**). Snow: 547. **DBT: 68 tasks on DuckDB** [V] | BigQuery, Snowflake, SQLite, DuckDB | MIT [V, API] | **Only the SQLite slice (135) and the DBT slice (68).** The full Lite set needs BigQuery and Snowflake sign-ups. Spider-agent-lite and spider-agent-snow are Docker-based. Snowflake evaluation access was suspended per the repo's 2026-08-12 news item [V] | No small-model numbers verified. ReFoRCE with o1-preview gets about 30 on Lite [S] |

**Gold SQL caveat for Spider 2.0-Lite [V]:** only part of the gold SQL is public, and the authors advise against fine-tuning on it.

### 1b. SQL equivalence and rewrite verification (oracles and checkers)

| Tool | Paper | Benchmarks it ships | Licence | Native requirements | Notes |
|---|---|---|---|---|---|
| **VeriEQL** (bounded model checking with Z3) | OOPSLA 2024, [2403.03193](https://arxiv.org/abs/2403.03193) [V] | Calcite: 397 pairs. Literature: 64. **LeetCode: 23,224** [V, README] | Licence file present; the API reports NOASSERTION, so the terms need reading [V] | Python 3.10+ (3.11 recommended) and z3. Docker is optional. MySQL is needed only for the spurious-counterexample check [V] | Generates counterexamples, so it can serve as an RL reward signal. One follow-up paper uses bound 2 and a 30 s timeout, with columns forced to INT or VARCHAR [S, [2603.20004](https://arxiv.org/abs/2603.20004)] |
| **SQLSolver** (linear integer arithmetic plus SMT) | SIGMOD 2024 [V] | 400 equivalent pairs from Calcite, Spark SQL, TPC-C and TPC-H; it proves 384 [S, reproducibility report] | Apache-2.0 [V] | Java 17, Maven and z3 4.13. The artifact repo also needs SQL Server 2022 and Lean 3, but only to run the baselines [V] | Uses Calcite's parser, so input must be Calcite syntax. Verdicts: EQ, NEQ, UNKNOWN or TIMEOUT [V] |
| **SQLution** ("Bound to be Complete") | [2611.28516](https://arxiv.org/abs/2611.28516), Nov 2026 [V] | 271 non-equivalent Spider pairs, all handled. Up to 98.6% less verification time [V] | No code link on arXiv [V] | — | Same group as SQLSolver |
| **SQLWitness** (refutes equivalence using the DBMS's own engine) | [2610.22442](https://arxiv.org/abs/2610.22442), Oct 2026 [V] | Six suites across four dialects. Refutes 5.3–88.4% more pairs than baselines, at 0.12 s per pair [V] | No code link [V] | Runs on the DBMS itself, so it works directly with SQLite or DuckDB | Faithful to each dialect, so no false counterexamples. Good fit for a zero-Docker oracle |
| **Cosette** | Older (2017) [M] | — | BSD-2-Clause [V, API] | Racket/Rosette plus Coq [M] | Low maintenance |
| **WeTune** | SIGMOD 2022 [M] | Rewrite rules and a Calcite-based corpus [M] | `SJTU-IPADS/wetune` has no licence. `WeTune/WeTune-code` is Apache-2.0, but **I have not confirmed which repo is canonical** [V/S] | Java [M] | — |
| **LLM-R2 / QUITE / E3-Rewrite / R-Bot / LITHE** | [2404.12872](https://arxiv.org/abs/2404.12872), [2506.07675](https://arxiv.org/abs/2506.07675), [2508.09023](https://arxiv.org/abs/2508.09023), [2412.01661](https://arxiv.org/abs/2412.01661), [2502.12918](https://arxiv.org/abs/2502.12918) | Common suites: TPC-H, DSB, the Calcite query set, StackOverflow. QUITE reports 100 / 96.8 / 98.3 / 90.7% equivalence on these [S] | LLM-R2 repo has no licence [V, API]. Calcite is Apache-2.0 [V] | DSB and TPC-H need a cost-based database such as Postgres. Calcite runs on the JVM | E3-Rewrite's RL reward combines syntax, equivalence verification and cost. **Base model size not on the abstract page** [V] |

**LLMs as SQL-equivalence judges:**
- **SQLEquiQuest** ([2412.05561](https://arxiv.org/abs/2412.05561)) [V]:
  - Formal tools cover only about 30% of pairs.
  - LLMs reach up to 82% on Spider+DIN, but show a strong bias toward answering "equivalent".
- **LLM-SQL-Solver** ([2312.10321](https://arxiv.org/abs/2312.10321)) [S].
- **EquiBench** ([2502.12466](https://arxiv.org/abs/2502.12466)) [V]:
  - 2,400 program pairs across 19 LLMs; the hardest categories top out at 63.8% and 76.2%.
  - **I could not confirm whether it has a SQL category.**

**Takeaway for small models:** a 1.5B–8B judge will tend to rubber-stamp "equivalent". Use VeriEQL (bounded) or SQLWitness (refutation) as the grader, not an LLM.

---

## 2. Distributed systems and consensus invariants

### 2a. LLM-facing benchmarks

| Benchmark | arXiv | Size | Grader | Licence | Native? | Small-model results |
|---|---|---|---|---|---|---|
| **SysMoBench** | [2509.23130](https://arxiv.org/abs/2509.23130), ICLR 2026 per the README [V] | 11 systems: Etcd Raft, RedisRaft, ZooKeeper, Xline CURP, Asterinas spinlock/mutex/rwmutex/ringbuffer, and three PGo systems [V] | SANY, TLC, trace-based transition validation, and expert invariants, weighted 0.15/0.15/0.35/0.35 [V] | Apache-2.0. The repo moved to `specular-org/SysMoBench` [V, API] | **Partly.** Asterinas tasks need Docker. Etcd needs Go 1.26+, ZooKeeper and Redis need Maven. Transition validation also needs a coding-agent CLI (claude-code or codex) [V] | None reported. A 2026 case study says agentic workflows already **saturate** it [S, [2607.13092](https://arxiv.org/abs/2607.13092)] |
| **TLA+-Bench** | [2607.23425](https://arxiv.org/abs/2607.23425), v2 on 2026-12-07 [V] | 1,300 specs from 13 repos; 342 gold specs used for evaluation [V] | SANY, TLC, and a refinement-based behaviour check against the gold spec [V] | Paper is CC BY 4.0. **The repo in the paper (`LUC-AI4FM/TLA-Bench`) returns 404 from the GitHub API** [V] | Yes: one Java jar (TLA+ tools 2.0, 2026-04-22). No Docker [V] | **No model at or under 8B was tested.** The smallest, Gemma-4-31B, is correct on 7.3–11.1%. The best, Opus 5.5, passes TLC on 69% but is correct on only 40.6% [V] |
| **FormaLLM** ("Can LLMs Write Correct TLA+") | [2606.05792](https://arxiv.org/abs/2606.05792), ICSOFT 2026 [V] | 205 specs, 30 LLMs, 2,600+ runs [V] | SANY and TLC | Repo `LUC-AI4FM/FormaLLM` is MIT [V, API] | Yes (Java) | **DeepSeek-R1 8B beats its own 70B version on every prompting strategy.** Best open-weight results: 26.6% parse, 8.6% TLC [V] |
| **TLA-Prover** | [2606.06133](https://arxiv.org/abs/2606.06133), v5 [V] | 30 held-out problems [V] | TLC used directly as the GRPO reward, with a mutated-property "Diamond" tier [V] | `LUC-AI4FM/TLA-Prove` reports NOASSERTION; **I have not confirmed it is the same project** [V/S] | Yes | 20B model, base not named: 30% pass@1, about 3.5× the untuned baseline [V] |
| **TLAPS-Bench** | [2611.02849](https://arxiv.org/abs/2611.02849), Nov 2026 [V] | 265 proof targets from 95 specs; 70 targets in the evaluation set [V] | TLAPS (tlapm), with anti-reward-hacking checks [V] | MIT [V] | Docker by default, **but a native `--no-container` mode exists.** Needs 64–96 GB RAM per job [V] | Frontier only. GPT-6.1 Sol (max) proves 44.3% [V]. Small models will very likely sit at the floor (my inference) |
| **TLAi+Bench** (`tlaplus/TLAiBench`) | none | 9 puzzles, 6 with gold specs [V] | TLC plus refinement | MIT [V] | Needs Node 24, VSCode with the TLA+ MCP servers, and GenAIScript. Clumsy to run headless [V] | None |
| **FM-Bench** | [2501.16207](https://arxiv.org/abs/2501.16207) | — | — | — | — | Llama-3.1-8B: 1.43% on TLA+ segments, against 24.29% for 70B [S] |
| **TLA-Verus** | [2610.14923](https://arxiv.org/abs/2610.14923) [V] | Size not stated [V] | Verus (Rust) | No code link | Yes (Rust toolchain) [M] | — |

### 2b. Inductive-invariant synthesis corpora (Raft, Paxos, 2PC and similar)

| Corpus or tool | Source | Size | Licence (GitHub API) | Notes |
|---|---|---|---|---|
| **IC3Syn** (IC3 search with an LLM proposing blocking clauses) | [2605.24619](https://arxiv.org/abs/2605.24619), May 2026 [V] | 29 TLA+ protocols. It also solves MongoLoglessDynamicRaft, which no compared tool reports solving; the invariants are proven unbounded with TLAPS [V] | No code. **LLM not named** [V] | I3DP ([ACM DOI](https://dl.acm.org/doi/10.1145/3830418.3843876)) appears to be the same line of work [S] |
| **Endive** | [2205.06360](https://arxiv.org/abs/2205.06360), FMCAD 2022 [V] | Same 29 protocols, translated from Ivy, with prefixes `tla-`, `i4-`, `ex-`, `pyv-` [S] | **No licence** [V] | Runs on TLC. Solves 24 of the 28 protocols it shares with IC3Syn [S] |
| **ivybench** | [aman-goel/ivybench](https://github.com/aman-goel/ivybench) | 54 problems in Ivy, PYV and VMT formats [S] | **No licence**; last push 2024-04 [V] | The broadest invariant-synthesis corpus |
| **DuoAI** | [VeriGu/DuoAI](https://github.com/VeriGu/DuoAI) | 27 Ivy protocols [S] | BSD-3-Clause [V] | **Ivy here is Python 2 only** [S] |
| **DistAI** | OSDI 2021 [S] | 14 protocols [S] | No licence; last push 2022 [V] | — |
| **SWISS** | OSDI 2021 [M] | — | **[X]** No repo confirmed | — |
| **Ivy** (`kenmcmil/ivy`) | — | — | NOASSERTION; pushed 2026-11 [V] | Python 3 support [M, unconfirmed] |
| **Apalache** | — | — | Apache-2.0; active [V] | JVM-based symbolic checker for TLA+ (Z3 inside) |
| **TLC / tla2tools** | — | — | MIT [V] | — |
| **P language** | — | — | MIT; active [V] | **[X]** No LLM benchmark found |
| **DistAlgo** | — | — | NOASSERTION; last push 2025-08 [V] | **[X]** No LLM benchmark found |

**Names from the brief that I could not find [X]:** "SpecGen-Dist", a "SwiSS dataset" as a separate release, and "ConcurrencyBench". I found nothing under those names in the searches I ran (not exhaustive). "TLA-Bench" turns out to be the TLA+-Bench paper above.

---

## 3. Lock-free and weak-memory concurrency

| Artifact | Source | What it gives you | Licence | Native Linux x86_64 | LLM / small-model results |
|---|---|---|---|---|---|
| **GenMC** | [MPI-SWS/genmc](https://github.com/MPI-SWS/genmc), CAV'21 / PLDI'19 [V] | Stateless model checking (optimal DPOR) under RC11 (the default), IMM, LKMM and TSO. Finds races, assertion failures and memory errors [V/S] | **Apache-2.0 or MIT** per the README. The older SLEBoK catalogue's "GPL-3.0" is out of date [V] | Yes. Needs LLVM 19–22 and g++ 14+. Docker is optional [V] | An LLM generator checked by GenMC appears only in a TU Delft thesis [S] |
| **RustMC** (GenMC for Rust) | [2502.06293](https://arxiv.org/abs/2502.06293) [S] | Push-button checking of Rust under weak memory. Loom misdiagnoses some tests because it models `Relaxed` incompletely [S] | — | The Rust toolchain's LLVM version must match GenMC's [V] | — |
| **Loom** | tokio-rs/loom | Permutation testing of the C11 model. SeqCst is downgraded to AcqRel and some weak behaviours are missed [S, ETH thesis] | MIT [V] | Yes (cargo) | **[X]** |
| **Shuttle** | awslabs/shuttle | Randomised schedule testing (PCT) [M] | Apache-2.0 [V] | Yes (cargo) | **[X]** |
| **Dat3M** | hernanponcedeleon/Dat3M | Bounded model checking across many memory models [M] | MIT [V] | Yes (JVM plus an SMT solver) [M] | — |
| **herdtools7** (herd / litmus7) | herd/herdtools7 | Litmus-test oracle for architecture memory models [M] | NOASSERTION; CeCILL-B per my memory [V/M] | Yes (OCaml) | **[X] No benchmark of LLMs on litmus tests found** |
| **CDSChecker / C11Tester** | — | — | GPLv2 [M] | — | Not re-checked |
| **ThreadSanitizer** (`gcc -fsanitize=thread`) | gcc / LLVM | Dynamic race detection | — | Yes, x86_64 only, 64-bit [M]. **Known pitfall:** kernels with high mmap ASLR entropy crash older TSan runtimes with "unexpected memory mapping". Fix with `sysctl vm.mmap_rnd_bits=28` (needs root) or a newer toolchain. GCC 11+ warns that `atomic_thread_fence` is unsupported (`-Wtsan`) [M] | DR.FIX uses LLMs to fix Go races at Uber: 224 of 404 patched, 193 merged [V, [2504.15637](https://arxiv.org/abs/2504.15637)]. No dataset released [V] |
| **RaceBench** | AsiaCCS'23, [rb130/RaceBench](https://github.com/rb130/RaceBench) | 15 programs with 100 injected bugs each. Triggered bugs abort the program, so they are observable [S] | NOASSERTION; last push 2023 [V] | Yes (C) [M] | — |
| **DataRaceBench / DRB-ML** | [2308.08473](https://arxiv.org/abs/2308.08473), [2308.07505](https://arxiv.org/abs/2308.07505) | OpenMP race microbenchmarks plus prompt–response pairs for fine-tuning [S] | NOASSERTION [V] | Yes (gcc/clang with OpenMP; TSan or Archer) [M] | Two open LLMs were fine-tuned in 2308.07505; sizes not confirmed [S]. ConSynergy (MDPI 2025): Gemini 2.5 Pro F1 0.963 [S] |
| **CONCUR** | [2603.03683](https://arxiv.org/abs/2603.03683), Mar 2026 [V] | 115 problems: 43 base plus 72 mutants, for concurrent code **generation** [V] | No code link on arXiv. Leaderboard at concur-bench.github.io [S] | Language and checker not stated on the abstract page [V] | Not stated |
| **ConFixAgent** | [2604.05753](https://arxiv.org/abs/2604.05753), Apr 2026 [V] | LLM repair of concurrency bugs using a static happens-before context extractor [V] | No code [V] | Language not stated [V] | Not stated |

**Gap [X]:** I found no public benchmark that measures LLMs fixing weak-memory or lock-free bugs and grades the fixes with GenMC, Loom or Shuttle. The nearest pieces are CONCUR (generation), DR.FIX (Go races, not released) and a third-party prototype, [viftode4/concurrency-agent](https://github.com/viftode4/concurrency-agent), which combines TSan, controlled schedules and GenMC-verified repair. I did not inspect that prototype.

---

## 4. Zero-Docker feasibility and calibration for 1.5B–8B models

**Core set that should run with no Docker** (my reading of the documented requirements; nothing run):
1. **SQL:** BIRD-CRITIC-SQLite (500 tasks), Six-Gym-SQLite (5k, training), the Spider 2.0-Lite SQLite slice (135) and Spider 2.0-DBT on DuckDB (68).
2. **SQL grading:** VeriEQL (Python and Z3) as the bounded equivalence and counterexample oracle, SQLSolver (JVM and Z3) as the prover, and SQLWitness as a refuter once code is released.
3. **Distributed protocols:** TLC and Apalache jars, FormaLLM (205 specs, MIT), TLA+-Bench (342 gold specs; repo URL currently broken), and Endive or ivybench for invariant synthesis. Both of the latter lack a licence, so check before redistributing.
4. **Concurrency:** GenMC (LLVM 19–22), Loom, Shuttle, gcc TSan, DataRaceBench and RaceBench.

**What does not fit a zero-Docker setup:**
- BIRD-CRITIC PG and Multi
- Full Spider 2.0-Lite and Snow (cloud databases; Snowflake evaluation suspended)
- SysMoBench's Asterinas tasks, plus its coding-agent dependency
- TLAPS-Bench in default mode (native mode exists but needs 64–96 GB RAM)

**Expected signal for 1.5B–8B models:**

| Domain | Evidence | Expected headroom |
|---|---|---|
| SQL debugging | 7–8B models score 17–23% base and 24–31% after Bird-Fixer training [V] | **Good**: wide, measurable spread |
| SQL equivalence | LLM judges lean toward "equivalent" [V] | Good, provided a formal oracle is the grader |
| NL → TLA+ | 8.6% TLC across open models; an 8B reasoning model beats its 70B sibling [V]; Llama-3.1-8B at 1.43% [S] | **Mostly a floor.** Partial credit is possible with SANY and tiered grading |
| TLAPS proofs, SysMoBench | Frontier models only [V] | Floor (my inference) |
| Invariant synthesis | IC3Syn's LLM is not named [V] | Unknown. The IC3 decomposition into small blocking tasks probably suits small models best (my inference) |
| Concurrency repair | No public small-model numbers [X] | Unknown |

---

## 5. Points for the independent auditors (Gemini 4 Neon, GPT-6.2 Astra)

1. **TLA+-Bench repo is a 404.** The GitHub API returns Not Found for `LUC-AI4FM/TLA-Bench`. Check whether `arslanbisharat/TLA-Bench` (0 stars) or `LUC-AI4FM/tla-dataset-pipeline` (MIT) is the real release.
2. **BIRD-CRITIC-SQLite** facts come from snippets only: the 500 count, the 2026-03-23 date, the BIRD-Talon and BIRD-Zeno 7B models, and whether evaluation is truly Docker-free. Open the HF card and `run_eval.sh`.
3. **Licences that need reading:**
   - VeriEQL, DistAlgo and the Ivy repo report NOASSERTION.
   - Endive, ivybench, DistAI and LLM-R2 have no licence.
   - TLA-Prove reports NOASSERTION.
   - GenMC's Apache-2.0/MIT comes from its README, which contradicts SLEBoK's "GPL-3.0".
4. **Paper details that were not on the abstract pages:**
   - EquiBench: whether it has a SQL category.
   - E3-Rewrite: its base model size.
   - IC3Syn: which LLM it uses.
   - CONCUR: its language and checker.
   - ConFixAgent: its benchmarks.
   - TLA-Prover: its 20B base model.
   - Read the full PDFs for these.
5. **Snippet-only numbers:**
   - SQLSolver proves 384 of 400 pairs.
   - QUITE's 90.7–100% equivalence rates.
   - FM-Bench's 1.43% for the 8B model.
   - The EquiTrace figures.
   - ConSynergy's F1 0.963.
   - RaceBench's 15 programs × 100 bugs.
   - ivybench's 54 problems; DuoAI's 27 and DistAI's 14 protocols.
6. **Facts from memory, not re-checked:**
   - The TSan mmap-entropy failure and its sysctl fix.
   - CDSChecker's GPLv2 licence.
   - herdtools7's CeCILL-B licence.
   - WeTune's origin, and which of its two repos is canonical.
   - Python 3 support in Ivy.
   - SWISS's repo.
7. **Unverified model names:** TLA+-Bench's results table lists models such as GPT-6.1 Sol, Muse Spark, Beam 1.0 and Inkling with their sizes. I report them as the paper's HTML gives them and did not check them independently.
8. **Saturation:** check the claim that SysMoBench is saturated ([2607.13092](https://arxiv.org/abs/2607.13092), snippet only) against the live leaderboard at sysmobench.com.

**Where I looked:** arXiv abstract and HTML pages for every arXiv ID cited; READMEs for BIRD-CRITIC-1, Spider2, VeriEQL, SysMoBench, GenMC, TLAiBench and TLAPS-Bench; GitHub REST API metadata for 30 repos; Hugging Face dataset cards (through search snippets only).

---

### Blocked on me
Nothing.

### Changed
Nothing. This was read-only: no files, repos or GPUs touched.

### Found
- The best-calibrated benchmark for 1.5B–8B models here is **BIRD-CRITIC**, with a likely zero-Docker **SQLite split** of 500 tasks.
- The best zero-Docker SQL graders are **VeriEQL** (with 23k LeetCode pairs) and **SQLSolver**.
- TLA+ spec generation sits at the floor for small models. FormaLLM is the only source with a verified ≤8B data point.
- **GenMC** is now Apache-2.0/MIT and runs natively.
- I found **no public benchmark that grades LLM fixes of weak-memory bugs with a model checker**.
- The TLA+-Bench repo URL given in the paper is broken.