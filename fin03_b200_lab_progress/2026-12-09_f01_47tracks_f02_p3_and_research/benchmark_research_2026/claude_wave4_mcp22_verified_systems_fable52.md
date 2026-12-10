# Formal verification suites for a Lean 4.34.1 prover: what exists and what is usable

**Bottom line:** no Rust→Lean, SSA or ISA suite I checked is pinned to Lean 4.34.1, so every Aeneas-based target needs a toolchain port before `F01` / `F02-REC` can prove anything "directly". The largest real-world targets are SymCrypt (ML-KEM, SHA-3) and curve25519-dalek, both via Aeneas. Nothing was built or run; all findings come from repo pages, raw files and arXiv abstracts fetched this session.

Scope note (be-delusional): I widened the survey from the ~15 named systems to about 45 suites and checked each Lean suite's toolchain pin against 4.34.1. Every row below carries a status: **C** = confirmed from a primary source this session, **S** = secondary source only, **M** = from memory, not checked.

I could not identify `F01` / `F02-REC`; I treat them as your Lean 4.34.1 prover configurations.

## 1. Lean 4.34.1 itself

- **It exists and is the right floor (C).** v4.34.1 was released 2026-09-24 and is a three-fix patch over v4.34.0. Two of the fixes are runtime reference-counting bugs that "could be extended into a proof of False".
- **Earlier kernels are exploitable (S).** CVE-2026-72844 (0 = 1 via nested inductive projections) affects everything up to v4.31.0 and survives `--trust=0` and comparator. CVE-2026-72711 (opaque-declaration cache poisoning) is fixed in v4.32.2 / v4.33.0. v4.34.0's notes count three more False-deriving holes.
- **4.34.1 predates the built-in checking commands (C).** `lake check`, `lake comparator --paranoid` and the bundled external checkers (lean4lean, nanoda, con-leche, con-ron) arrive in v4.35.0. On 4.34.1 you need the standalone `leanprover/comparator` and `lean4export`.
- **Checker tags may lag (S).** A downstream issue reports lean4export, comparator and doc-gen4 had stopped at v4.34.0 tags.
- **Not checked:** whether v4.36.0 or v4.37.0-rc fixed further kernel bugs that still affect 4.34.1.

## 2. Rust → Lean 4 (Aeneas / Charon / hax)

| Suite | Repo / paper | Lean pin | License | Size | Status |
|---|---|---|---|---|---|
| Aeneas + Charon | [AeneasVerif/aeneas](https://github.com/AeneasVerif/aeneas); ICFP 2022, ICFP 2024 | `main` = v4.36.0 | Apache-2.0 | `tests/lean` incl. Tutorial, hand-written proofs | C |
| SymCrypt verified crypto | [README-VERIFIEDCRYPTO](https://raw.githubusercontent.com/microsoft/SymCrypt/feature/verifiedcrypto/README-VERIFIEDCRYPTO.md); [arXiv 2609.15648](https://arxiv.org/abs/2609.15648) | v4.31.0, Aeneas `d71d2e3f` | not found (M: MIT) | SHA-3 15,211 proof lines; ML-KEM 37,989; intrinsics 5,177 | C |
| curve25519-dalek | [curve25519-dalek-lean-verify](https://github.com/Beneficial-AI-Foundation/curve25519-dalek-lean-verify), now in `curve25519-dalek-fork` | 4.35.0 at `19c37220`; fork `main` 4.36.0-rc2 (S) | Apache-2.0 proofs, BSD-3 Rust | 191 of 194 functions verified, 5 ignored | C |
| auto_verify_dalek | [repo](https://github.com/Beneficial-AI-Foundation/auto_verify_dalek) | v4.28.0-rc1 | MIT sidebar vs Apache-2.0 README | 1,062 sorries, 349 unique goals, 138 files | C |
| Dalek-Bench | [arXiv 2605.30914](https://arxiv.org/abs/2605.30914) | not stated | not stated | 190 standalone projects (S) | S |
| Aegis | [arXiv 2610.38174](https://arxiv.org/abs/2610.38174) | not stated | data release not found | 2,045 Rust–Lean pairs, 11,533 candidate specs | C (abstract) |
| hax 0.4 | [release post](https://pereq.eu/blog/hax_0_4_release/) | v4.31.0 | not checked | Aeneas is now its main Lean backend | C |
| zkEVM pipeline | [arXiv 2605.30106](https://arxiv.org/abs/2605.30106) | not stated | not stated | Plonky3 FRI, RISC Zero Merkle; case study, not a benchmark | C |

- **Aeneas never pinned 4.32–4.34 (C, from commit titles).** The toolchain file went from v4.31.0 (`bd30f60`, 2026-07-06) straight to v4.35.0-rc4 (`73b7cf9`, 2026-10-12), then v4.35.0 (`1238879`) and v4.36.0 (`2e3d448`). No upstream Aeneas Lean library targets 4.34.1.
- **Porting is untested in both directions.** v4.35.0 changed `Decidable` to a structure, changed `grind` defaults and deprecated `mvcgen`, so back-porting the 4.35 library is not obviously free. Forward-porting the v4.31.0 library is the other option.
- **SymCrypt and hax 0.4 are checked on a kernel with a published exploit.** Their proofs are not suspect for that reason, but any prover output accepted on v4.31.0 is. Re-check on 4.34.1 or later.
- **The dalek function count conflicts.** The foundation's blog says 288 functions in scope (S); the stats page says 194 total.
- **SymCrypt size conflicts between sources.** The README lists about 58K proof lines for SHA-3, ML-KEM and intrinsics; the paper says 237 KLOC of Lean for the whole development (which also covers FrodoKEM, ML-DSA, HPKE).
- **Smaller related repos (S, not opened):** `ref-impl-simulation`, `libsignal-verify`, `probe-aeneas`, `runtimeverification/kernel-rust-verification-spike` (Linux Binder via Charon), `lmalheiro/lean-proof-example`.

## 3. Lean-MLIR / SSA and ISA models

| Suite | Repo / paper | Lean pin | License | Notes | Status |
|---|---|---|---|---|---|
| Lean-MLIR | [opencompl/lean-mlir](https://github.com/opencompl/lean-mlir); [ITP 2024](https://arxiv.org/abs/2407.03685) | `nightly-2025-12-01` | Apache-2.0 | Core theorem `denote_rewritePeepholeAt`; core theorems guarded by `#guard_msgs in #print axioms` | C |
| bv_decide | [OOPSLA 2025, DOI 10.1145/3763167](https://doi.org/10.1145/3763167) | ships in core Lean | — | Verified bit-blaster; two width-independent follow-ups (OOPSLA 2025, 2026) | S |
| sail-riscv-lean | [opencompl/sail-riscv-lean](https://github.com/opencompl/sail-riscv-lean) | not shown | no LICENSE visible | 175,711 lines, 4,779 definitions; "neither executable nor polished" | C |
| riscv-lean | [opencompl/riscv-lean](https://github.com/opencompl/riscv-lean) | not checked | not checked | Bitblastable RV64 semantics proved equivalent to the Sail model | S |
| LNSym | [leanprover/LNSym](https://github.com/leanprover/LNSym) | v4.35.0 | Apache-2.0 | Armv8 symbolic simulator; `Arm`, `Specs`, `Proofs`, `Tests` | C |
| LeanCert | [alerad/leancert](https://github.com/alerad/leancert) | tags v4.34.0, v4.35.0 (S) | Apache-2.0 | Real-number bounds, not software verification; default mode uses `native_decide` | C |

- **Lean-MLIR's pin looks a year stale.** The last toolchain bump on `main` is dated 2025-12-03. Either development moved elsewhere or the page is stale; I could not tell which.
- **I did not confirm the InstCombine / Alive rewrite directories or a rewrite count.** The ITP paper's LLVM bitvector case study is the likely match.
- **Bitvector rewrites are weak prover benchmarks (my inference).** Most fixed-width goals close with one `bv_decide` call, so they measure the tactic, not the model, unless `bv_decide` is banned or widths are symbolic.
- **Sail-based proofs inherit stubbed externs (S).** One downstream project (`riscfree`) traces its axioms to externs stubbed under `execute`. Other downstream users: `ship-your-interpreter`, `xv6iris`, `turbo-lean`, `oak`.
- **LNSym's SHA-512 / AES-GCM targets are from memory (M);** the README names no specific verified programs.

## 4. C → Lean

I found no mature C→Lean pipeline comparable to Aeneas.

- **CompCert4Lean** ([arXiv 2611.21084](https://arxiv.org/abs/2611.21084)): port of the CompCert 3.17 verified core to Lean, 4,908 proof obligations, "without project-specific axioms" (C, abstract). Repo URL, Lean version and code license not found. It presumably inherits CompCert's non-commercial terms (my inference).
- **c2lean** ([jfhg/c2lean](https://github.com/jfhg/c2lean)): experimental script producing Lean models from Clang LLVM IR; emits statements only (S).
- **LeanCP**: March 2026 progress report on a Lean-native C memory model and VC generator; ResearchGate only (S).
- **NTP4VC** ([xqyww123/NTP4VC](https://github.com/xqyww123/NTP4VC)): verification conditions from real C projects, mixed GPL/LGPL/BSD/MIT licenses (S). I did not confirm that the conditions are in Lean.
- **vihren-dev/sqlite-verifier**: the only project I saw explicitly upgrading to Lean 4.34.1 (S, issue title only; contents not examined).

## 5. Lean-native code-verification benchmarks

| Benchmark | Source | Tasks | License | Status |
|---|---|---|---|---|
| VeriSoftBench | [repo](https://github.com/utopia-group/VeriSoftBench); [arXiv 2602.18307](https://arxiv.org/abs/2602.18307) | 500 from 23 repos, incl. lean-mlir and ArkLib | MIT harness; repos keep their own | C |
| Vericoding (Lean part) | [repo](https://github.com/Beneficial-AI-Foundation/vericoding-benchmark); arXiv 2509.22908 | 2,361 | MIT | S |
| FVSpec | [arXiv 2606.01008](https://arxiv.org/abs/2606.01008) | 9,415 specs with `sorry` | "open source", no link found | C (abstract) |
| Verina | [sunblaze-ucb/verina](https://github.com/sunblaze-ucb/verina) | 189 | Apache-2.0 repo vs GPL-3.0 in paper | S |
| CLEVER | [trishullab/clever](https://github.com/trishullab/clever) | 161 | MIT | S |
| AlgoVeri | [haoyuzhao123/algoveri](https://github.com/haoyuzhao123/algoveri) | 77 algorithms | Apache-2.0 | S |
| Vero | [sunblaze-ucb/vero](https://github.com/sunblaze-ucb/vero); [arXiv 2608.13522](https://arxiv.org/abs/2608.13522) | 43 multi-module repos | not stated | C (abstract) |

- **Several are saturated by frontier agents.** Verina: all 189 resolved by EasyProver; Vericoding subset: 95.0% on 423 specs; CLEVER near-saturated (S).
- **VeriSoftBench is the best fit for lemma-level proving in real repos.** It pins per-repo toolchains inside a ~110 GB Docker image; its README describes no sorry or axiom checks.
- **s2n-bignum-bench is HOL Light, not Lean** ([arXiv 2603.14628](https://arxiv.org/abs/2603.14628)).
- **Veil** ([verse-lab/veil](https://github.com/verse-lab/veil), CAV 2025) is the Lean-native distributed-protocol framework. The 16-benchmark count is the search tool's inference from quoted percentages, not a figure I read in the paper.
- **Other Lean-native verified software (S, licenses mostly unchecked):** cedar-spec, SampCert (Apache-2.0), CSLib (Apache-2.0), Strata, iris-lean, EVMYulLean, ArkLib.

## 6. Landmark systems outside Lean

| System | Prover | License | Lemma benchmark | Status |
|---|---|---|---|---|
| CompCert 3.17 / 3.18 | Rocq 9.1 / 9.2 | INRIA Non-Commercial; some files LGPL 2.1 | CoqStoq (10,396 test theorems over 12 projects, CompCert included) | S |
| CakeML | HOL4 | BSD-3-Clause | none found | S |
| seL4 (l4v) | Isabelle/HOL | GPL-2 per FVEL (M: specs BSD-2) | FVELer: 29,304 lemmas, 758 theories; Selene | S |
| CertiKOS | Coq | source availability not found | none found | unverified |
| IronFleet | Dafny | MIT | none found | S |
| Verdi / verdi-raft | Coq | BSD-2-Clause | covered by CoqGym-style corpora (M) | S |
| Bedrock2 | Rocq | MIT | none found | S |
| HACL* / EverCrypt | F* | Apache-2.0 | FStarDataSet, ~32K tasks; dataset license not found | S |
| Verus systems (IronKV, Anvil, Atmosphere, allocator, node replication, storage) | Verus | MIT | VeruSAGE-Bench 849 tasks; RVBench 755; Verus-Bench 150 | S |
| Asterinas OSTD (vostd) | Verus | MPL-2.0 | none found | S |

- None of these run on a Lean prover without translation. CompCert4Lean is the only translation I found.
- The l4v Isabelle version is unconfirmed; the seL4 14.0.0 proof release is dated 2025-11-25 (S).

## 7. Feasibility for 1.5B–7B lemma-level proving

- **Small-model evidence is thin and discouraging.** Fine-tuned Mistral-7B and Llama-3-8B proved 88 of 1,077 FVEL seL4 test theorems (S). Rango reached 32.0% on CoqStoq (S). Fine-tuned small Verus models are only evaluated on single-file programs (S).
- **Most extractable now (my ranking):**
  1. curve25519-dalek, since `auto_verify_dalek` already ships sorry-stripped statements with goal hashes.
  2. SymCrypt, where every public function has a `.spec` theorem, though the proofs are long.
  3. VeriSoftBench, which is pre-packaged with dependency-filtered context.
  4. The Aeneas `tests/lean` proofs, which are small but clean.
- **Aegis would be the largest Aeneas-shaped set** if released; even a frontier-model agent proved only 52.7% of 2,000 sampled statements in 30 minutes each.
- **Contamination:** SymCrypt, dalek, lean-mlir and CompCert ground-truth proofs are public. FVSpec's authors consider CoqStoq mostly seen by frontier models (S).

## 8. Anti-cheating checks to enforce

1. **Kernel floor.** Accept proofs only on v4.34.1 or later, and re-check in a second kernel that does not share the Lean runtime (nanoda), since the 4.34.1 fixes are runtime bugs.
2. **Statement identity.** Use comparator's challenge/solution split. `auto_verify_dalek` only instructs provers to keep statements unchanged; nothing enforces it.
3. **Axiom allowlist, not denylist.** Allow `propext`, `Quot.sound`, `Classical.choice`. By v4.33.1 `native_decide` emits a per-theorem `._native.native_decide.ax_*` axiom (S) where `Lean.ofReduceBool` used to appear, so a denylist that only names `Lean.ofReduceBool` misses it.
4. **Decide the `bv_decide` / `native_decide` policy explicitly.** SymCrypt's trusted base names "native tactics such as `bv_decide`", and LeanCert defaults to `native_decide`. The Lean manual says comparator and lean4checker cannot check `Lean.trustCompiler` proofs.
5. **Freeze the suite's own axioms.** SymCrypt's `Intrinsics/Axioms/` and Aeneas's standard-library models are trusted. A prover must not add to them.
6. **Clean builds in a sandbox.** One paper notes the adversarial guarantee fails if earlier build products are reused (S). `leanchecker --fresh` let the CVE-2026-72711 exploit through (S).
7. **Spec vacuity.** One thesis reports "specification hacking" under RL in Dafny, and Vero lets agents prove a spec unsatisfiable. Audit preconditions for satisfiability before using any suite as a reward.

## Flags for Neon & Astra auditors

- SymCrypt branch license: not found on the page. MIT is from memory.
- `auto_verify_dalek` license: sidebar and README disagree.
- Verina license: repo and paper disagree.
- Dalek function total: 288 (blog) vs 194 (stats page).
- Lean-MLIR toolchain date and its InstCombine layout: unresolved.
- CertiKOS source availability, l4v license split, FStarDataSet license, Verus tool license (MIT via a paper table only): not confirmed.
- The `progress` → `step` tactic rename in Aeneas is inferred from an option name in one paper.
- Whether a Mathlib tag exists for v4.34.1, and whether Aeneas's Lean library requires Mathlib: not checked.
- Aegis, Dalek-Bench, FVSpec and CompCert4Lean: no downloadable artifact URL confirmed.
- All arXiv entries were read at abstract level only; toolchain versions and checking methodology inside the PDFs were not examined.

## Blocked on me

Nothing blocks the research. Two decisions are yours:
- Whether to port the Aeneas Lean library to 4.34.1 or move the prover to the suites' pin (4.35.0 / 4.36.0).
- Whether `bv_decide` / `native_decide` proofs count as accepted.

## Changed

Nothing. No files were created, edited or deleted, and no jobs were run. I did not write the `TASKS.md` checklist because the task forbade file creation.

## Found

- Lean 4.34.1 is a sound floor relative to the 2026 kernel CVEs, but no Aeneas, SymCrypt, hax, dalek, LNSym or Lean-MLIR revision is pinned to it.
- Aeneas skipped Lean 4.32–4.34 entirely; SymCrypt and hax 0.4 sit on v4.31.0, which has a published 0 = 1 exploit.
- curve25519-dalek (191 verified functions, 1,062 extractable sorries) is the most ready-made real-world Rust target.
- No mature C→Lean pipeline exists; CompCert4Lean is the closest asset and its repo is not located.
- The small Lean code benchmarks (Verina, CLEVER, Vericoding) are saturated by frontier agents; repository-scale ones (VeriSoftBench, Vero, Aegis) are not.

## Sources

- Lean: [v4.34.1 notes](https://lean-lang.org/doc/reference/latest/releases/v4.34.1/), [v4.34.0 notes](https://lean-lang.org/doc/reference/latest/releases/v4.34.0/), [v4.35.0 notes](https://lean-lang.org/doc/reference/latest/releases/v4.35.0/), [release tag](https://github.com/leanprover/lean4/releases/tag/v4.34.1), [validating proofs](https://lean-lang.org/doc/reference/latest/ValidatingProofs/), [comparator](https://github.com/leanprover/comparator)
- Kernel advisories: [CVE-2026-72844](https://www.openwall.com/lists/oss-security/2026/10/26/2), [CVE-2026-72711](https://seclists.org/oss-sec/2026/q4/380), [downstream tracking issue](https://github.com/OnixResearch/noble-lang/issues/86), [axiom-audit PR](https://github.com/leanprover-community/axiom-audit/pull/2), [sqlite-verifier issue](https://github.com/vihren-dev/sqlite-verifier/issues/24)
- Aeneas and Rust: [aeneas](https://github.com/AeneasVerif/aeneas), [toolchain history](https://github.com/AeneasVerif/aeneas/commits/main/backends/lean/lean-toolchain), [SymCrypt branch](https://github.com/microsoft/SymCrypt/tree/feature/verifiedcrypto), [Microsoft Research post](https://www.microsoft.com/en-us/research/blog/verifying-rust-cryptography-in-symcrypt-from-standards-to-code/), [dalek stats](https://beneficial-ai-foundation.github.io/curve25519-dalek-lean-verify/stats.html), [libsignal-verify issue](https://github.com/Beneficial-AI-Foundation/libsignal-verify/issues/108), [dalek blog](https://www.beneficialaifoundation.org/blog/curve-dalek), [hax](https://github.com/cryspen/hax), [arXiv 2605.27485](https://arxiv.org/abs/2605.27485)
- Lean-MLIR and ISA: [toolchain history](https://github.com/opencompl/lean-mlir/commits/main/lean-toolchain), [project page](https://grosser.science/lean-mlir/), [LLVM dev meeting slides](https://llvm.org/devmtg/2026-04/slides/technical_talk/technical_talk_cicolini_kuhn.pdf)
- Classical systems: [CompCert changelog](https://github.com/AbsInt/CompCert/blob/v3.17/Changelog.md), [l4v](https://github.com/seL4/l4v), [FVEL](https://arxiv.org/abs/2406.14408), [Stepwise](https://arxiv.org/html/2603.19715v1), [Rango / CoqStoq](https://arxiv.org/abs/2412.14063), [FStarDataSet paper](https://arxiv.org/html/2405.01787), [CakeML](https://github.com/CakeML/cakeml), [Bedrock2](https://github.com/mit-plv/bedrock2), [Verdi](https://github.com/uwplse/verdi), [IronFleet license](https://github.com/microsoft/Ironclad/blob/main/ironfleet/LICENSE), [HACL* license](https://github.com/hacl-star/hacl-star/blob/main/LICENSE)
- Verus: [projects page](https://verus-lang.github.io/verus/publications-and-projects/), [VeruSAGE-Bench](https://arxiv.org/abs/2512.18436), [RVBench](https://arxiv.org/abs/2509.25197), [AutoVerus](https://arxiv.org/abs/2409.13082), [vostd](https://github.com/asterinas/vostd)
- Other: [Veil paper](https://verse-lab.org/papers/veil-cav25.pdf), [arXiv 2610.09681 license table](https://arxiv.org/pdf/2610.09681), [SampCert](https://github.com/leanprover/sampcert), [awesome-lean-programming](https://github.com/saviorand/awesome-lean-programming)