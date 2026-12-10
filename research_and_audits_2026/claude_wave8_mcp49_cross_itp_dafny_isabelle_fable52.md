# Cross-ITP formal verification benchmarks beyond Lean 4 (Wave 8 · Sub #49)

**Bottom line.**
- **Transfer:** I found no primary study that takes a Lean-4-trained 1.5B–8B model and measures it on Dafny, Verus, Rocq or Isabelle. The nearest evidence says transfer is small for ITP↔ITP joint training and close to nil for Lean provers on verification conditions, so treat the targets as largely orthogonal and budget for target-language fine-tuning.
- **Deployment:** the three easiest zero-Docker, zero-opam suites on your host are Dafny, Isabelle and Verus, in that order.

Tags: **[V]** = I fetched the primary page this session; **[S]** = search snippet only; **[U]** = not confirmed. Anything dated after June 2026 comes only from this session's fetches.

## 1. Program-verification suites

| Suite | Primary ID | Size | License | Toolchain without Docker/opam | Tag |
|---|---|---|---|---|---|
| DafnyBench | [2406.08467](https://arxiv.org/abs/2406.08467), [repo](https://github.com/sun-wendy/DafnyBench) | 782 programs, ~53k LoC (556 GitHub, 62 Clover, 164 dafny-synthesis) | Repo Apache-2.0; paper says Apache-2.0 and GPL-3.0 | Dafny zip; paper used 4.3.0 | [V] |
| Clover / CloverBench | [2310.17807](https://arxiv.org/abs/2310.17807), [repo](https://github.com/ChuyueSun/Clover) | 60 programs per search summary; other papers say 62, 66 or 59 | Not checked | Dafny zip | [S] |
| DafnySynthesis (Misu et al.) | Not fetched | 153 per DafnyBench; ATLAS uses a 228-task version (178 test) | Not checked | Dafny zip | [U] |
| miniF2F-Dafny | [2512.10187](https://arxiv.org/abs/2512.10187) | 488 (244/244); ~39–44% verify with an empty proof | Not checked | Dafny zip | [S] |
| Verus-Bench (AutoVerus) | [2409.13082](https://arxiv.org/abs/2409.13082), [repo](https://github.com/microsoft/verus-proof-synthesis) | 150 (MBPP 78, Diffy 38, Misc 23, Clover 11) | MIT | Verus built from pinned commit `33269ac…`; repo recommends Docker | [V] |
| VeruSAGE-Bench | 2512.18436, same repo | 849 repository-level tasks, 9 projects | MIT | Verus commit `ddc6611…` | [V] counts |
| HumanEval-Verus | [repo](https://github.com/secure-foundations/human-eval-verus) | Work in progress; 85 functions from 49 programs (AlphaVerus), 74 tasks (VeruSAGE), 55 (JetBrains) | MIT | Verus zip | [V] licence and the 55; other counts [S] |
| HumanEval-Dafny / -Nagini | [2503.14183](https://arxiv.org/abs/2503.14183) | 132 Dafny, 106 Nagini | Not checked | Dafny zip; `pip install nagini` | [V] |
| F* dataset (HACL*, EverCrypt, etc.) | [2405.01787](https://arxiv.org/abs/2405.01787), [HF](https://huggingface.co/datasets/microsoft/FStarDataSet) | v1: 32,054 definitions, 8 projects; v2: 54,404, 12 projects | Not stated in what I read | F* tarball is easy; the checker needs all projects built at pinned commits | [V] |
| VeriCoding | [2509.22908](https://arxiv.org/abs/2509.22908), [repo](https://github.com/Beneficial-AI-Foundation/vericoding-benchmark) | 12,504 specs (Lean 7,141, Dafny 3,029, Verus 2,334) | MIT | Per language; versions not on repo page | [V] total and licence; split [S] |
| AlgoVeri | [2602.09464](https://arxiv.org/abs/2602.09464), [repo](https://github.com/haoyuzhao123/algoveri) | 77 aligned problems in Dafny, Verus and Lean | Apache-2.0 | Repo uses Apptainer; pins Dafny 4.11, Verus 0.2025.01.13 | [V] |
| Viper / Prusti | No LLM benchmark found | — | — | `ViperToolsLinux.zip`; Prusti's last release is Aug 2023 | [V] releases |

VeriCoding is real, and its headline 82% Dafny / 44% Verus / 27% Lean figures are unions across models, not one model's score [S].

**Single prebuilt Linux x86_64 archives (no Docker, no opam):**
- **Dafny:** `dafny-4.11.0-x64-ubuntu-22.04.zip` (65 MB, Aug 2025). Z3 is bundled, and the [packaging script](https://github.com/dafny-lang/dafny/blob/master/Scripts/package.py) publishes with `--self-contained`. [V]
- **Verus:** `verus-0.2026.12.06.d8ac11a-x86-linux.zip` (40 MB). It also needs a user-level rustup toolchain, currently 1.100.1. [V]
- **F\*:** `fstar-v2026.12.06-Linux-x86_64.tar.gz` (252 MB), Z3 bundled. [V]
- **Viper:** `ViperToolsLinux.zip` (129 MB); Java requirement not checked. [V] asset
- **Nagini:** pip package, Python 3.12–3.14, Java 11+. [V]

## 2. Classical ITP suites

| Suite | Primary ID | Size | Install reality | Tag |
|---|---|---|---|---|
| CoqGym | [1905.09381](https://arxiv.org/abs/1905.09381) | 71K proofs, 123 projects | Old Coq via opam | [V] counts |
| CoqStoq (Rango) | [2412.14063](https://arxiv.org/abs/2412.14063), [repo](https://github.com/rkthomps/CoqStoq) | 196,929 theorems; test set 10,396 over 12 projects (CompCert 6,091) | Needs opam ≥ 2.1.2 and Coq 8.18; no LICENSE file visible | [V] |
| CompCert, Fiat-Crypto, Bedrock2, VST | — | CompCert is inside CoqStoq; no LLM benchmark found on the other three | opam builds | [V] CompCert; rest not found |
| PutnamBench | [2407.11214](https://arxiv.org/abs/2407.11214), [repo](https://github.com/trishullab/PutnamBench) | Now 672 Lean, 640 Isabelle, 412 Coq (paper: 1,692 over 640 problems) | Apache-2.0 (Lean, Isabelle), MIT (Coq) | [V] |
| miniF2F-Rocq | [2503.04763](https://arxiv.org/abs/2503.04763) | 478 of 488 statements translated; no proofs | Rocq plus Pétanque | [S] |
| PISA / Baldur | [2303.04910](https://arxiv.org/abs/2303.04910) | 6,336-theorem test set | Isabelle tarball; PISA's own version pin not checked | [V] abstract |
| Archive of Formal Proofs | [statistics](https://www.isa-afp.org/statistics/) | 1,065 entries, ~336,700 lemmas, ~5.7M LoC | Separate download plus heap builds | [V]; 2025–2026 per-year counts unreadable |
| NTP4VC | [2601.18944](https://arxiv.org/abs/2601.18944), [repo](https://github.com/xqyww123/NTP4VC) | 600 verification conditions, each in Lean, Rocq and Isabelle | Lean 4.21.0, Rocq 8.20.1, Isabelle2024 | [V] |
| ITPEval | [2607.19407](https://arxiv.org/abs/2607.19407) | 6,848 lemmas aligned across Lean 4, Rocq, Isabelle, HOL Light | Four toolchains | [V] |
| Agda | [2402.02104](https://arxiv.org/abs/2402.02104) | Premise-selection dataset only (15,244 / 4,120 holes) | 9 MB binary or apt `agda` 2.8.0 | [S] dataset; [V] install |
| Idris 2 | [2602.11481](https://arxiv.org/abs/2602.11481) | 56 Exercism programming tasks, not proofs | Not checked | [S] |

I found no LLM proof benchmark for Agda or Idris 2.

## 3. Scores at 1.5B–8B

| Target | Model (size) | Score | Tag |
|---|---|---|---|
| DafnyBench | CodeLlama-7b-Instruct | 28.0% (no-LLM baseline 26.9%) | [V] |
| DafnyBench | Qwen2.5-Coder-7B, base → fine-tuned ([ATLAS 2512.10173](https://arxiv.org/abs/2512.10173)) | 32.4% → 56.9% pass@10 | [V] |
| DafnyBench test split | Llama 3.1 8B, base → fine-tuned ([2411.15143](https://arxiv.org/abs/2411.15143)) | 15.7% → 50.6% | [V] abstract |
| DafnySynthesis | Qwen2.5-Coder-7B, base → fine-tuned (ATLAS) | 15.8% → 65.8% pass@5 (GPT-4: 53.4%) | [V] |
| F* v1, intra- / cross-project | Phi-2 2.7B fine-tuned | 31.10% / 20.97% verify@10 (prompted: 2.20% / 1.75%) | [V] |
| F* v1, intra- / cross-project | Orca-2 7B fine-tuned | 30.61% / 18.37% verify@10 | [V] |
| CoqStoq | Rango, DeepSeek-Coder 1.3B | 32.0% of 10,396 | [V] |
| CoqStoq, 100 theorems | Six open-weight models, sizes not stated ([2608.05420](https://arxiv.org/abs/2608.05420)) | Best 12/100 (Gemma 4); three models scored 0 | [V] abstract |
| PISA | Baldur 8b | 40.7%; 47.5% with context; 65.7% with Thor | [S] except 65.7 [V] |
| PISA | Minilang on Llemma and DeepSeek-Prover-V1.5 ([2507.18885](https://arxiv.org/abs/2507.18885)) | 69.1% pass@1, 79.2% pass@8; model sizes not stated | [V] abstract |
| Verus | None found in range | SAFE uses 33B, VeruSyn 32B | [S] |

[Re:Form (2507.16331)](https://arxiv.org/abs/2507.16331) trains Qwen2.5 from 0.5B to 14B on Dafny, but I only read the 14B numbers (DafnyComp 14.0% after RL, 8.3% after SFT). The per-size tables were in the part of the page I did not read.

## 4. Cross-prover transfer evidence

| Study | Setup | Result | Tag |
|---|---|---|---|
| [ProofWala 2502.04671](https://arxiv.org/abs/2502.04671) | CodeT5 220M, Lean + Rocq joint vs monolingual | Lean pass@5 28.25 → 30.58 (p = 0.018); CompCert 20.76 → 21.96 (not significant); CategoryTheory 45.54 → 53.47 (p = 0.008) | [V] |
| [MMA 2311.03755](https://arxiv.org/abs/2311.03755) | LLaMA 33B (not 7B), Isabelle + Lean 4 autoformalization | Joint 16–18% acceptable vs 6–11% monolingual | [V] |
| NTP4VC | Lean-specialised provers on verification conditions | DeepSeek-Prover-V2 3.00% and Goedel-Prover-V2-32B 2.17% at pass@8; Sledgehammer 18.00%, CoqHammer 5.67% | [V] |
| ITPEval | Zero-shot translation, large models only | Statements ≤ 29.1%, proofs ≤ 10.5%; shared foundation barely helps, library mismatch dominates | [V] |
| AlgoVeri | Same 77 problems, Gemini-3 Flash | Dafny 40.3%, Verus 24.7%, Lean 7.8% | [V] repo |
| [Steering 2502.15507](https://arxiv.org/abs/2502.15507) | Lean-derived steering vectors applied to Rocq | One PutnamBench problem; authors call it preliminary | [S] |

- **ITP ↔ ITP (Lean ↔ Rocq/Isabelle):** joint training gives a real but small gain (about 1–2 points, larger when adapting to a new domain). This is measured at 220M and 33B, not at 1.5B–8B.
- **Lean → SMT-style verifiers (Dafny, Verus, F\*):** no transfer measurement exists that I could find. In-language fine-tuning is cheap and large at 7–8B, as the Dafny and F* rows in section 3 show.
- **"FormalBench"** is a Java specification-inference benchmark ([2503.04779](https://arxiv.org/abs/2503.04779), 700 methods) [S]. It is not a multi-ITP study. ProofNet is single-language and I did not treat it as transfer evidence.

## 5. Host ranking (Ubuntu 26.04 x86_64, no Docker, no opam)

1. **Dafny** (DafnyBench, DafnySynthesis, Clover, miniF2F-Dafny, VeriCoding-Dafny).
   - One 65 MB zip with Z3 bundled, and DafnyBench's harness is a Python venv plus `DAFNY_PATH`.
   - The docs still say to install .NET 8, while Ubuntu 26.04 ships only `dotnet-sdk-10.0` [V]. I expect verify-only runs to work from the self-contained zip, but nothing was run on 26.04.
2. **Isabelle** (PISA, miniF2F-Isabelle, PutnamBench-Isabelle, NTP4VC, AFP).
   - `Isabelle2026_linux.tar.gz` "contains everything required"; unpack and run, no root [V].
   - Benchmarks pin older releases (NTP4VC uses Isabelle2024), and AFP heap builds are heavy but fit 30 vCPU / 167 GiB.
3. **Verus** (Verus-Bench, HumanEval-Verus, VeruSAGE, VeriCoding-Verus).
   - A 40 MB zip plus a user-level rustup toolchain.
   - Exact reproduction needs a source build at the pinned commits (`vargo build`, `get-z3.sh`).

Not in the top three:
- **F\*:** the toolchain is as easy as Dafny's, but the dataset checker is the hard part.
- **Rocq:** it has no Linux binary installer (Rocq Platform 2026.07.0). Ubuntu 26.04 apt carries `coq` 8.20.1 with mathcomp, coqhammer, reglang and ext-lib [V], which matches NTP4VC's pin but needs root. CoqStoq itself requires opam.

## 6. Verification flags for the Gemini 4 Neon and GPT-6.2 Astra auditors

1. **DafnyBench counts:** abstract says "over 750", body says 782. Clover appears as 60, 62, 66 and 59 across papers; dafny-synthesis as 153, 164 and 228.
2. **DafnyBench licence:** the repo is Apache-2.0, the paper adds GPL-3.0, and many source repos have no licence.
3. **dafny-annotator 50.6%** is on its own test split, so it is not comparable to 782-wide numbers.
4. **VeriCoding best single-model scores** (67.5% Dafny, 30.9% Verus) are snippet-only.
5. **AutoVerus:** 137/150 in the paper versus 87/150 in KVerus's re-run (2605.03822), snippet-only and unexplained.
6. **SAFE (2410.15756):** sources disagree on whether 70.50% is Accuracy@10 or @100.
7. **Rango:** 2,226 repos on arXiv versus 2,205 in the ICSE bibtex abstract.
8. **Baldur** per-configuration numbers come from a search summary of the paper's table, not a direct read.
9. **NTP4VC** has internal mismatches (Minilang 11.46 vs 11.56).
10. **PutnamBench leaderboard** rows did not render. I only saw the header "Lean — all 672 solved"; Isabelle and Rocq top scores are unconfirmed.
11. **F\* Z3 version:** my fetch of INSTALL.md returned "z3-5.3.0", which looks garbled. Re-read the file.
12. **Not fetched at all:** the PISA primary paper, the Misu et al. DafnySynthesis paper, and licences for CompCert, Fiat-Crypto, Bedrock2 and VST.
13. **Not found after searching arXiv and GitHub:** an LLM proof benchmark for Agda, Idris 2, Prusti, Fiat-Crypto, Bedrock2 or VST, and any Verus result at 1.5B–8B.
14. **Snippet-only post-cutoff papers:** SeVerus 2611.07194, KVerus 2605.03822, RAIN 2610.30759, QUARRY 2606.17981, CompCert4Lean 2611.21084.
15. **Isabelle2026:** release date and tarball architecture are not stated on the install page.
16. **Verus zip:** INSTALL.md does not say whether Z3 is bundled.
