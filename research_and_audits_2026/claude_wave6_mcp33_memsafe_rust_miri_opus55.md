# Wave 6 · #33 report: memory-safe translation, UB oracles, Rust/Zig safety benchmarks (defensive only)

**Bottom line:** the only C-to-Rust corpus I found that is permissive all the way down is the DARPA TRACTOR public corpus (MIT), as long as you drop its libgit2 project. Every other repo either has GPL or LGPL benchmark code inside a permissive wrapper, or has no license at all. For undefined-behavior work, Miri's own test suite, Juliet, Kani + verify-rust-std and Alive2 are all permissive and need no Docker.

**What I did:** I went past checking the top-level license of each named repo. I opened the actual LICENSE/COPYING files of 18 repos and classified every per-test license file in the TRACTOR corpus (50 files) and the Crown benchmark folder (10 files). Everything was read-only: web search, `curl` and `gh api` GET requests. No files were written and no jobs were run.

**How sure each claim is:**
- **[V]** I read the LICENSE or file text myself.
- **[A]** GitHub's automatic license detection only.
- **[S]** A search result or the paper's abstract says so; I did not check it.
- **[M]** From my own knowledge; **not confirmed — auditors (Gemini 4 Neon, GPT-6.2 Astra) should check these.**

---

## 1. C-to-Rust safe translation: licenses as actually found

| Artifact | Repo license | License of the benchmark code inside | Can it be used as a permissive benchmark? |
|---|---|---|---|
| **CRUST-bench** ([repo](https://github.com/anirudhkhatry/CRUST-bench)) | GPL-3.0 [A+S] | 100 GitHub C projects; the paper never discusses their licenses [S] | **No** (GPL-3.0) |
| **C2Rust-Bench** (anonymous repo [anonymous8428/C2Rust-Bench](https://github.com/anonymous8428/C2Rust-Bench); paper [arXiv 2504.15144](https://arxiv.org/abs/2504.15144)) | **GPL-3.0** [V] | 2,905 functions taken from 65 programs [S] | **No.** This is the closest match to "C2Rust-eval" and it is also GPL. |
| **C2SaferRust** ([repo](https://github.com/vikramnitin9/c2saferrust)) | MIT, ©2026 Vikram Nitin [V] | The main dataset is GNU coreutils (GPL-3.0+) [M]; the repo has `download_coreutils.sh`. `laertes_benchmarks/` includes tulipindicators (LGPL-3.0 [M]), plus grabc and xzoom (licenses unconfirmed). | **Tool code only.** The data is copyleft. |
| **Syzygy** ([Syzygy_Zopfli](https://github.com/syzygy-project/Syzygy_Zopfli)) | MIT [V] | Zopfli is Apache-2.0 [M] | **Yes**, but it is one project (~3k lines of C, 98 functions) and has no test translation [S, per Rustine's authors]. |
| **RustMap** ([repo](https://github.com/Cxm211/RustMap)) | Apache-2.0 [V] | bzip2 (BSD-style [M]) plus 125 Rosetta Code programs (GFDL [M]) | **The bzip2 part only.** Rosetta Code content is GFDL [M]. |
| **Laertes** ([Zenodo 5442253](https://zenodo.org/records/5442253)) | Code is MIT/Apache dual [S] | Benchmark licenses live inside the Docker image [S] | Tool yes; the benchmarks overlap Crown's (see next row) |
| **Crown** ([repo](https://github.com/KomaEc/crown)) | MIT [A] | Per-project files I read: binn Apache, brotli MIT, heman MIT, ht MIT, lodepng zlib, bzip2 bzip2-style. **libcsv is LGPL [V]; robotfindskitten is GPL [V].** 12 projects have no LICENSE file in their folder (licenses unconfirmed). | **Only a filtered subset** |
| **PR2** ([repo](https://github.com/bhcsayx/PR2)) | **No LICENSE file [V]**, so all rights reserved by default | Benchmarks are GNU packages (grep, sed, tar, gawk, …), which are GPL | **No** |
| **SafeTrans** ([repo](https://github.com/FarrukhCyber/SafeTrans)) | **No LICENSE file [V]** | CodeNet programs (dataset license unconfirmed [M]) | **No** (no license) |
| **"SafeRust"** | — | — | **No artifact by that name found.** The nearest matches are SafeTrans and the Search-Based Multi-Trajectory Refinement paper ([2505.15858](https://arxiv.org/pdf/2505.15858); the LAC2R name comes from a search summary and is unverified). |
| **c2rust** transpiler ([repo](https://github.com/immunant/c2rust)) | BSD-style, ©Galois/Immunant [V; I assume 3-clause but did not read the whole text] | n/a | Yes, as a tool |
| **DARPA TRACTOR PUBLIC-Test-Corpus** ([repo](https://github.com/DARPA-TRACTOR-Program/PUBLIC-Test-Corpus)) | **MIT, ©2026 MIT [V]**, marked Distribution A | All 50 per-test license files I classified are permissive: Unlicense/public domain ×15, CC0 ×9, ISC-style ×9 + 3, zlib-style ×8, MIT ×6. P00 is MIT or public domain (your choice); P01 SPHINCS+ is CC0. **P02 libgit2 is GPL-2.0 with a linking exception [V].** | **Yes, the best option (exclude P02).** Gap: many organic test cases have no license file under `test_case/`, so I could not confirm those. |
| retest-c-to-rust ([repo](https://github.com/muhammad-hassnain/retest-c-to-rust)) | MIT [A] | Re-tests 11 released translator outputs | Yes, as a differential-testing harness |

**The TRACTOR corpus in numbers [V]:** 85 B01_synthetic, 38 B01_organic, 42 B02_synthetic and 44 B02_organic top-level entries, plus three milestone projects (P00–P02); the paper says ~100K lines for P02. The previously hidden tests are now in the public repo. It also ships `PUBLIC_VECTORS_UB.md`, a list of about 70 test vectors labelled with the C undefined behavior they trigger (shift exponent, out-of-bounds index, signed overflow, use-after-free "per asan", null offset, …).

Per the [paper](https://arxiv.org/abs/2609.25121):
- Vectors flagged as UB are **left out of automated scoring**.
- The reference behavior is defined as "C means what LLVM does."
- Calling C through FFI is **allowed**; B01 expects libc.

That makes it a ready-made UB-labelled test set that ships with its own oracle.

## 2. Undefined-behavior detection and repair benchmarks with deterministic oracles

| Oracle | License | Ready-made corpus | Notes |
|---|---|---|---|
| **Miri** ([repo](https://github.com/rust-lang/miri)) | MIT or Apache-2.0 [V] | `tests/fail` has **559 `.rs` files [V]** with expected `.stderr` output, covering stacked/tree borrows, data races, uninit, validity, alignment, provenance and more. `tests/pass` has 383 files. | RustBrain ([2503.02335](https://arxiv.org/pdf/2503.02335), 94.3% pass / 80.4% execution) and AkiraRust ([2602.21681](https://arxiv.org/pdf/2602.21681), about 92% semantic correctness) both build on this. **I found no public code from either [S].** RustBrain admits its semantics check is partly subjective. The suite is very likely in model training data. |
| **MiriLLI** ([repo](https://github.com/icmccorm/mirilli)) | MIT/Apache dual [V] | UB across the Rust/C FFI boundary ([paper](https://arxiv.org/html/2404.11671v3)) | Uses a custom Miri plus an LLVM interpreter; heavier to build |
| **Juliet C/C++ 1.3** ([SARD](https://samate.nist.gov/SARD/test-suites/112)) | US public domain / CC0 [S] | 64,099 cases across 118 CWEs, each with good and bad variants | Pair with ASan or UBSan. The per-test build forks ([arichardson](https://github.com/arichardson/juliet-test-suite-c): no recognised license [A]; [Hufffman](https://github.com/Hufffman/Adjusted-Juliet-Test-Suite): no license [A]) are not safe to reuse, so write your own build scripts. |
| **Kani** ([install](https://model-checking.github.io/kani/install-guide.html)) | MIT/Apache [V/A] | [verify-rust-std](https://github.com/model-checking/verify-rust-std) (MIT/Apache [V]). [KaPilot](https://arxiv.org/html/2607.21957)'s GoldSet is 54 unsafe std functions that already have expert-written specs. [HarnessLLM](https://arxiv.org/pdf/2607.22161) covers 9 crates. | The verify-rust-std CI runs 16,748 auto-generated harnesses in about 69 minutes ([Kani paper](https://arxiv.org/html/2607.01504v1)) [S] |
| **Alive2** ([repo](https://github.com/AliveToolkit/alive2)) | MIT [V] | PeepholeBench: 19 InstCombine tasks ([2607.02684](https://arxiv.org/html/2607.02684); license unconfirmed). [LPO artifact](https://github.com/uw-pluverse/lpo-artifact): **no license [A]**. | Answers are correct, a counterexample, or a timeout; the authors say false positives are zero by design [S]. |
| **UBSan/ASan/TSan** | LLVM is Apache-2.0 with LLVM exception [M] | TRACTOR's UB vectors, Juliet | See the kernel ASLR problem in §3 |
| **Zig** | — | **No benchmark found [S].** | A possible oracle is Debug/ReleaseSafe builds, which panic instead of hitting UB ([Zig overview](https://ziglang.org/learn/overview/)), plus `zig translate-c` [M]. The allocator's leak and double-free detection is [M]. Zig is not systematically memory-safe ([analysis](https://www.scattered-thoughts.net/writing/how-safe-is-zig/)). |

## 3. Running everything without Docker on a 30-vCPU Ubuntu host

**Rust, Miri, Kani: workable without root.**
- Install Rust with rustup in user space.
- Miri: `rustup +nightly component add miri`, then `cargo miri setup` [M].
- Miri's default isolation blocks access to the host file system and clock, which also acts as a sandbox. It is deterministic under a fixed seed [M]. It runs far slower than native code [M], so enforce hard timeouts.
- Kani: `cargo install --locked kani-verifier && cargo kani setup`, which installs into `~/.kani` (or `KANI_HOME`). It supports x86_64 Linux [V]. **Not confirmed:** the minimum glibc version, and the disk and memory use of the CBMC model checker.

**clang and sanitizers: works, with one known problem.**
- Use the prebuilt LLVM release tarballs, which install without root [M].
- **Known problem [S]:** Ubuntu kernels from 6.5.0-25 onward raise `vm.mmap_rnd_bits` to 32. This makes older ASan loop forever on `DEADLYSIGNAL` and older TSan die with "unexpected memory mapping" ([Launchpad bug](https://bugs.launchpad.net/bugs/2056762), [write-up](https://llbit.github.io/programming/2024/03/19/aslr-asan-problem.html)).
- The standard fix (`sysctl` back to 28) needs root. Without root, wrap each run in `setarch x86_64 -R` or use a toolchain whose sanitizer runtime re-executes itself with ASLR turned off.
- Inside a sandbox, that re-exec fallback can itself fail ([valkey#1615](https://github.com/valkey-io/valkey-search/issues/1615)).
- **Check before trusting it:** whether the clang version you pin includes the re-exec fix.

**Alive2: workable, but it is a source build.**
- It needs LLVM built with RTTI and exceptions, plus Z3, re2c and cmake. It tracks LLVM's main branch, so pin an LLVM/Alive2 commit pair. There are no prebuilt binaries [V].
- **Not confirmed:** how long the build takes on 30 cores.

**Sandboxing untrusted model output: the hard part without Docker.**
- `build.rs` scripts and procedural macros run arbitrary code at compile time.
- Build with `--offline --frozen`, forbid `build.rs`, procedural macros and dependencies, and run each job under its own unprivileged user with `prlimit` and `timeout`.
- **Not confirmed [M]:** Ubuntu 24.04's AppArmor may block unprivileged user namespaces, which would break bubblewrap and nsjail. Test this on the target host.

## 4. Anti-cheating controls, each tied to an observed or likely exploit

1. **Smuggling in `unsafe`.**
   - CRUST-bench enforces "no unsafe" **only in the prompt**; models still used `unsafe` (Opus 4 did 6 times) [S].
   - Have the harness inject `#![forbid(unsafe_code)]` at the crate root; a later `allow` cannot override `forbid` [M].
   - Ban dependencies, or audit them with cargo-geiger.
   - Where FFI is genuinely required, use TRACTOR's patched rustc (`tools/rust_eval/unsafe_ops`) [V]. It counts every operation that actually needs an unsafe context. Note it does **not** flag unsafe traits, unsafe impls or `#[unsafe(...)]` attributes [V].
2. **Empty stubs.**
   - CRUST-bench's starting interfaces contain `unimplemented!()`, and Qwen-32B's main failure category was "Unimpl" (76–96) [S].
   - Scan the syntax tree for `todo!`, `unimplemented!`, `panic!` and `unreachable!` in the translated functions.
   - Use mutation testing (cargo-mutants [M]) to show the tests can actually catch broken code.
3. **Tampering with or short-circuiting the tests.**
   - Copy the test files in after generation and hash them.
   - Watch for `process::exit(0)`, code that detects `cfg(test)`, and `build.rs` writing files.
   - TRACTOR keeps tests hidden and strips the test vectors from what the translator sees [S].
4. **Gaming lint counts.**
   - Reject blanket `#![allow]`; TRACTOR reviewers observed this [S].
   - Reject unsafe wrappers that never call their safe internals; also observed by TRACTOR [S].
5. **Self-checks that are too weak.** The retest study found 160 defects across 11 translators, and 86 defective translations passed the translators' own checks ([2611.23839](https://arxiv.org/abs/2611.23839)) [S]. Compare the full output against the C program on fresh inputs, and skip inputs where the C itself has UB.
6. **UB "repair" by deleting code.** Require the Miri check to pass **and** behavior to match a reference fix or a passing test.
7. **Vacuous Kani proofs.** Forbid `kani::assume(false)` and bounds too low to cover the real loops. Require `kani::cover!` to show the property is actually reached.
8. **Trivial Alive2 rewrites.**
   - Count timeouts and inconclusive results as failures.
   - Drop source functions that are UB on every input, since any target refines those.
   - Require the result to be strictly better than -O3 (as LPO does, or by llvm-mca cost), otherwise returning the input unchanged passes.

## 5. Will 1.5B–7B models produce any signal?

- **Repository-scale translation (CRUST-bench) has no signal at this size.** Measured scores, as build% / test% at pass@1 [S]:
  - Qwen2.5-Coder-32B: 0/0
  - QwQ-32B: 1/0
  - DeepSeek-Coder-32B: 1/0
  - Llama-3-8B: produced nothing correct
  - Even the 32B models score at the floor, so 1.5B–7B models will too.
- **Function-level and small-program tasks are where any signal is.** SafeTrans reports that Qwen2.5-Coder repaired 62.5% of compile errors (model size not confirmed) [S].
- **No published small-model results exist** for the TRACTOR synthetic batteries, Miri fail cases, Kani spec generation or Alive2 peepholes. All of those are **[unverified]**.
- **Suggested plan:**
  - Use TRACTOR B01/B02 synthetic tests, Juliet-derived functions and Miri fail cases as the curriculum.
  - Report pass@8–16 so the signal is not lost in single-sample noise.
  - Check that the anti-cheat setup scores an empty or stub submission at exactly 0.
  - Treat the Miri suite as likely contaminated by training data.

## Flags for the Gemini 4 Neon / GPT-6.2 Astra auditors
- Not checked: the coreutils, tulipindicators, grabc, xzoom and Rosetta Code licenses.
- Not checked: the licenses of Crown's 12 unlicensed project folders, and TRACTOR organic test cases that have no LICENSE file.
- Not checked: Kani's minimum glibc version.
- Not checked: whether a given clang release includes the ASLR re-exec fix.
- Not checked: AppArmor blocking unprivileged user namespaces on Ubuntu 24.04.
- Not checked: Alive2 build time.
- Not checked: whether RustBrain or AkiraRust ever released code.
- Not checked: the PeepholeBench license.
- Not checked: the exact `unsafe_code` lint coverage I described in §4.
- No artifact matching "SafeRust" or "C2Rust-eval" was found.

**Where I looked:** GitHub repo metadata and raw LICENSE files via `gh api` and `curl`; the TRACTOR corpus file tree; the arXiv pages for 2504.15254, 2609.25121, 2611.23839 and 2607.19966; the Kani install guide; the Alive2 README; and web searches.

---

### Blocked on me
Nothing.

### Changed
Nothing. No files were written; everything was read-only.

### Found
- The only fully permissive, UB-labelled C-to-Rust corpus is TRACTOR's PUBLIC-Test-Corpus with P02 (libgit2, GPL-2.0) removed.
- C2Rust-Bench is GPL-3.0, like CRUST-bench.
- PR2 and SafeTrans have no license at all.
- C2SaferRust, Crown and RustMap wrap copyleft or GFDL benchmark code inside MIT or Apache repos.
- Miri's 559 fail tests, Juliet (public domain), Kani + verify-rust-std and Alive2 are all permissive and usable without Docker.
- The two real deployment risks are the ASan/TSan ASLR breakage on Ubuntu without root, and sandboxing build-time code without Docker.