# Wave 9 · Sub #53 — Defensive protocol, constant-time and policy-verification benchmarks (2024–2026)

**Bottom line:** policy verification has the only LLM benchmarks that are mature, natively runnable and solver-scored (Cedar); symbolic protocol work has several benchmarks but almost no evidence under 9B; constant-time has no public LLM detect/repair benchmark at all.

**Tags:** **[V]** read on the primary page this run · **[S]** search snippet or secondary source only · **[U]** not confirmed (from memory or unreadable source).

## 1. Symbolic and computational protocol verification

| Benchmark | Size | Task | License / repo | Notes |
|---|---|---|---|---|
| [CrypFormBench](https://arxiv.org/abs/2606.25561) (FSE 2026) | 700 reference files, 100 each for Scyther, Tamarin, AVISPA, ProVerif, Maude-NPA, CryptoVerif, EasyCrypt; 415 safe / 285 unsafe [V] | interpret, generate, complete, transform, correct | [repo](https://github.com/Secbrain/CrypFormBench); LICENSE file exists but README says "Add your license here" [V] | Best model 48.7/100 (Claude-3.5); generation ≤24.2; transformation 0 for 8 of 9 models [V] |
| [SecGoal](https://arxiv.org/abs/2604.27601) | 15 protocols, 391 goal statements, 131 properties [V] | extract formalizable security goals from spec text | no repo; release is future tense [V] | Covers TLS 1.3, OAuth 2.0, SSH, 5G-AKA, PQXDH, IKEv2, Kerberos, QUIC, FIDO2, EDHOC, SPDM; output is a typed schema, not ProVerif/Tamarin code [V] |
| [Modesti et al.](https://arxiv.org/abs/2607.20712) (Electronics 15(18):4141) | 130 obfuscated AnB/AnBx protocols, 388 goals (89 vulnerable / 299 secure) [V] | zero-shot secure/insecure verdict vs ProVerif + OFMC | paper CC BY-NC-ND; only 3 calibration CSVs as ancillary files, no dataset repo [V] | Always-secure baseline 77.1% accuracy; only GPT reasoning mode beats it [V]. Model versions (GPT-5.4, DeepSeek v4 Flash) [S] |
| [MASTA](https://arxiv.org/abs/2611.20671) (NeurIPS 2026) | 10 protocols + 139 mutations (101 operational, 38 vulnerability) = 149 tasks [V] | prose description → full Tamarin model + lemmas | [repo](https://github.com/luojiazhishu/masta), no license, 1 commit [V] | Tamarin 1.10.0 + Maude 3.4; frontier backbones only [V] |
| [AutoSM](https://github.com/zerrymore/AutoSM) (ICSE 2025, DOI 10.1109/ICSE55347.2025.00197 [S]) | 18 protocols as description + SAPIC+ + Tamarin triples, incl. SSH, KEMTLS, EDHOC [V] | NL → SAPIC+ → Tamarin/ProVerif/DeepSec | GPL-3.0 [V] | 10/18 correct [S]; 90 expert lemmas reused by [2609.35434](https://arxiv.org/abs/2609.35434) [S] |
| [CryptoFormalEval](https://arxiv.org/abs/2411.13627) | 15 flawed protocols, 5 evaluated [V] | AnB + lemma → Tamarin attack trace | [repo](https://github.com/Cristian-Curaba/CryptoFormalEval) GPL-3.0; dataset zip is password-on-request [V] | No model reached a full success on any of 5 protocols (5 frontier models, manual 1–4 grading) [V]. NeurIPS'24 workshop venue [S] |
| [Canopy](https://arxiv.org/abs/2612.01099) | 22 Tamarin models, 141 properties, incl. 5G AKA, 5G Handover, SPDM, WPA2, iMessage PQ3 [V] | proof automation on existing models | no repo on page [V] | All 141 proved in 41.2 h; LLM not named [V] |
| [LLM lemma generation](https://arxiv.org/abs/2609.35434) | size not in abstract [V] | Tamarin lemma generation, CRoST metric | none on page [V] | 38.82% mean coverage; 14.4% of lemmas above 80% [V] |
| [Protocol IR](https://arxiv.org/abs/2609.37396) | size not in abstract [V] | human-in-loop NL → SAPIC+ | [TamarinAgent](https://github.com/laplace1002/TamarinAgent) [V], license unchecked | DeepSeek: 9 of 18 Tamarin-accepted models still gave wrong outcomes [S] |

Coverage of the protocols you named:
- **TLS 1.3, OAuth2, SSH, 5G AKA:** goal extraction only (SecGoal), plus proof automation on a pre-existing 5G AKA model (Canopy).
- **Signal:** only PQXDH in SecGoal. A DeepMind document titled "AlphaProof Code: Verifying Signal's Security at the Machine-Code" surfaced, but the PDF was unreadable [U].
- **WireGuard:** [AutoTam](https://arxiv.org/abs/2606.19937) generates a Tamarin model from a DSL, with no LLM [S].
- **Noise, OIDC, Verifpal:** I found no LLM formalization or audit benchmark. The only Verifpal hit is a position paper, [ePrint 2026/2441](https://eprint.iacr.org/2026/2441) [V].
- **3GPP adjacent:** [SpecLens](https://arxiv.org/abs/2609.38752) finds spec ambiguities in 36 procedures (185 of 197 findings accepted by experts) [V]; it is not security formalization.

## 2. Constant-time and timing side-channel

I found no public benchmark that tests LLMs on detecting or repairing secret-dependent branches or memory accesses in C, Rust or assembly (eight targeted searches).

| Item | What it is | License | Status |
|---|---|---|---|
| [ZeroLeak](https://arxiv.org/abs/2308.13062) (2023) | GPT-4 zero-shot patching with leak-detector feedback | paper CC BY 4.0 [V] | Abstract only; "117 of 127 leakage points" and Microwalk/Pitchfork-in-Docker are [S] |
| [AutoBench-CT](https://eprint.iacr.org/2026/2682) (ACSAC 2026) | 64 crypto tasks, manually verified per-violation ground truth, 7 tools | paper CC BY [V] | No LLM involvement on the abstract page; PDF returned 403, so repo and tool list are [U] |
| [sok-detection](https://github.com/ageimer/sok-detection) (CCS 2023, [2310.08153](https://arxiv.org/abs/2310.08153)) | benchmark and replicated-vulnerability sets for Binsec/Rel, Abacus, ctgrind, dudect, Microwalk | repo has no license [V]; Zenodo record CC BY 4.0 [S] | No Docker mentioned [V] |
| [dudect](https://github.com/oreparaz/dudect) | paired leaky/constant-time targets (T-table vs bitsliced AES, donna vs donnabad, memcmp vs ct compare) | MIT [V] | Needs only a C compiler [V] |
| [formosa-libjade](https://github.com/formosa-crypto/formosa-libjade) | Jasmin ML-KEM, ML-DSA, SHA-3 for avx2 with `ct`/`sct` checks via `jasmin-ct` | CC0-1.0 OR Apache-2.0 [V] | Nix flake and opam file, no Dockerfile [V] |
| [CESBench](https://arxiv.org/abs/2609.21344) | 380 items on crypto-engineering security, 41 code tasks | arXiv non-exclusive [V] | Side-channel sub-domain exists; constant-time repair tasks not confirmed [V] |

ct-verif, FaCT, Vale, HACL* and libcrux were not checked this run; I found no LLM benchmark built on any of them [U].

## 3. Access control, network and policy verification

| Benchmark | Size | Oracle | License / repo | Notes |
|---|---|---|---|---|
| [CedarBench / AutoCedar](https://arxiv.org/abs/2607.03656) | 221 tasks (79 mutations of 8 official Cedar examples + 142 hand-authored) [V] | `cedar validate` + `cedar symcc` with cvc5; floors, ceilings, workflow slices | [repo](https://github.com/neselab/cedar-synthesis-engine) Apache-2.0 [V] | AutoCedar loop 221/221 with GPT-5.5 low and Haiku 4.5; direct Haiku 0/221 [V] |
| [CedarInstruct / RAISE](https://arxiv.org/abs/2609.33796) | 5,800 scenarios over 44 domains (4,386 SFT / 1,039 RL / 375 test) + 1,408 organizational [V] | same symcc plans | [repo](https://github.com/Aizhouym/raise), no license; corpus named "CedarForge" there [V] | Only the plan is formally checked; fidelity to the English requirement is sampled review [S] |
| [Cornetto](https://arxiv.org/abs/2604.22513) | 231 repair scenarios, 20–754 nodes, mean 16.1K config lines [V] | Batfish + Config2Spec predicates | [repo](https://github.com/nsg-ethz/cornetto) MIT; data on HF `iprotogeros/cornetto-benchmark` [V] | Best fix score 57.8 (GPT-5.2 High) [V] |
| [NetConfEval](https://huggingface.co/datasets/NetConfEval/NetConfEval) (CoNEXT 2024, DOI 10.1145/3656296) | about 3,358 rows: 1.67k spec translation, 1.68k conflict detection, 8 routing code, 5 config generation [V] | JSON compare, pytest, config diff | MIT [V] | No formal verifier at scoring time |
| [NetConfArena](https://arxiv.org/abs/2608.23179) | 480 instances from 96 templates [V] | hidden executable tests in emulated networks | none on page [V] | Emulation stack not named in abstract |
| [CloudFix](https://arxiv.org/abs/2512.09957) (SANER 2026) | 282 real AWS policies [V] | SMT check of repairs, Quacky backend [S] | "public", no URL on page [V] | Results qualitative in abstract |
| [IAM synthesis](https://arxiv.org/abs/2503.11573) (NLBSE@ICSE 2025) | 47 ground-truth IAM policies (40 from Quacky + 7) [V] | Quacky SMT equivalence / permissiveness | [repo](https://github.com/Saffronius/Synthesizing_ACP) [V] | GPT-4 only [V] |
| [IAMRAGBench](https://arxiv.org/abs/2611.03431) | 60 cases, 720-document corpus [V] | deterministic envelope scoring + AWS `CheckNoNewAccess` replay; not SMT | none; CC BY-NC-ND paper [V] | Measures authorization expansion under poisoned retrieval |
| [Prose2Policy](https://arxiv.org/abs/2603.15799) / [Structured Decomposition](https://arxiv.org/abs/2609.24036) | 389 and 372 ACRE statements [V] | Regal lint, `opa check`, self-generated `opa test`; no formal verification | no repo [V] | 95.3% compile; 50.3% vs 15.3% end-to-end correctness [V] |

Gaps: no benchmark uses Zelkova directly, and I found none for LLM firewall/ACL synthesis with SMT checking, for Minesweeper, or for LLM Lean proofs over the Cedar model. The [Quacky](https://github.com/vlab-cs-ucsb/quacky) corpus (BSD-2-Clause repo; 580 policies from 41 originals) is [S].

## 4. Zero-Docker feasibility and 1.5B–8B signal

**Native toolchains**

| Stack | Native install | Docker needed? |
|---|---|---|
| Cedar CLI 4.10.0 + cvc5 | `cargo install cedar-policy-cli --locked --version 4.10.0 --features analyze`; `apt-get install cvc5` [V] | No (image optional) |
| Tamarin | Homebrew, Nix or Arch packages; GPL-3.0 [S]. MASTA needs 1.10+ and Python 3.12 [V] | No |
| ProVerif 2.05 | opam or source; no Linux binary; GPL [S] | No |
| CrypFormBench's 7 verifiers | self-installed via `tools.yaml`; shipped logs allow re-scoring without them [V] | Not mentioned |
| dudect / libjade | C compiler / Nix or opam [V] | No |
| Cornetto's Batfish | custom image `iprotogeros/batfish-allione`; standard Batfish image unsupported [V] | **Yes** |
| NetConfEval | plain dataset [V] | No |
| OPA, Regal, Verifpal, CryptoVerif | not checked this run [U] | — |

**Small-model evidence**

| Benchmark | In-band result | Read |
|---|---|---|
| SecGoal | Qwen2.5-7B EC-F1 45.3 → 68.2 after LoRA; Gemma2-9B 35.9 → 77.8 [V] | Strong signal, but data unreleased |
| NetConfEval (via [Touchstone](https://arxiv.org/abs/2609.31540)) | seven 1–8B models; best single model 0.840 conflict detection, 0.740 intent translation, 1/8 routing code [V] | Signal today; no per-model breakdown |
| Cedar (RAISE) | Qwen3.5-9B zero-shot 2.67% semantic → 42.93% SFT → 46.93% RAISE-OC; on CedarBench 0% → 43.44% [V] | Floor zero-shot, large signal after SFT; nothing under 9B tested |
| CrypFormBench | Qwen2.5-Coder-3B LoRA: completion analyzable 5 → 23, generation 4 → 5 (raw counts) [V] | Weak signal on completion; generation at floor |
| Cornetto | GPT-OSS-20B fix 1.7; Qwen3.5-9B agentic 18.6–20.0 ([2606.06212](https://arxiv.org/abs/2606.06212)) [V] | Floor |
| MASTA, CryptoFormalEval, Canopy | frontier models only [V] | Expect floor |
| Constant-time | none | No baseline exists |

**Recommendation:** use CedarBench as the primary track, because it is the only one that is Apache-licensed, natively installable and scored by a solver rather than by tests the model's own pipeline wrote. Pair it with NetConfEval for an untrained in-band baseline. The catch is that Cedar needs fine-tuning to leave the floor, and CedarInstruct's training corpus has no license. Constant-time would have to be self-built from dudect and libjade pairs with ctgrind/dudect/`jasmin-ct` as oracle.

## 5. Verification flags for Gemini 4 Neon and GPT-6.2 Astra auditors

1. **CrypFormBench count:** the abstract says "700 instances"; the task table sums to 2,060 (700 + 700 + 280 + 280 + 100). Parameter sizes of the nine models are unstated, and the fine-tune numbers are raw counts with no denominator.
2. **CryptoFormalEval:** the per-model rating table was read from flattened figure text, so column mapping is inferred. The setup text says GPT-4 Turbo while the table says GPT-4o. Tamarin version unstated.
3. **MASTA:** the 149-task figure is in the paper but not the repo README; only 6 of 10 protocol names were visible.
4. **Cornetto:** text says 27 fault functions, the appendix table appears to list 28. The README clone URL points to a different repo. Ground truth is withheld from the public dataset except `scenario-003`, so offline scoring may not be reproducible.
5. **RAISE / AutoCedar:** dataset is "CedarInstruct" in the paper and "CedarForge" in the repo. AutoCedar mentions both "Haiku 4.5" and "Haiku 5.5". The direct-generation baseline is scored on `cedar validate`, not plan satisfaction, so 155/221 vs 221/221 is not like-for-like. cvc5 and symcc versions are unstated in both papers.
6. **Quacky:** 40 vs 41 forum originals across sources; the 580 figure comes from a citing paper.
7. **Modesti et al.:** specific model versions and "ProVerif 2.05" are snippet-only; dataset availability beyond three CSVs is unconfirmed.
8. **Trust in the oracle:** two claims of soundness bugs — nine in Tamarin (patched September 2026) and two in ProVerif ([2608.06315](https://arxiv.org/abs/2608.06315)) — are snippet-only and affect any "verified" ground truth.
9. **Unreadable sources:** ZeroLeak PDF, CryptoFormalEval PDF (HTML used instead), AutoBench-CT PDF (403), DeepMind Signal PDF. The state-machine extraction paper [2510.14348](https://arxiv.org/abs/2510.14348) was never opened.
10. **Arithmetic I re-checked and found consistent:** SecGoal 391 / 131 and test split 115 / 41; CedarBench 79 + 142; CedarInstruct splits; MASTA 101 + 38 + 10; always-secure baseline 299/388 = 77.1%; RAISE margins 13.33 and 16.26; IAMRAGBench rates. Prose2Policy's 371/389 is 95.4%, reported as 95.3%.
11. **Model names** such as Qwen3.5-9B, Qwen3.8-27B, Gemma 4 E4B and LLaMA4-Instruct are as returned by the page reader; confirm against the PDFs.
