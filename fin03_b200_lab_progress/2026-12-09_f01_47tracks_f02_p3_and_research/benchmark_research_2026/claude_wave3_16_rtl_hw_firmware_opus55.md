# Wave 3 · Sub #16 report: hardware/RTL formal verification and hardware/firmware defensive-security benchmarks (1.5B–7B evaluation)

**What I did:** I ran 19 web searches and some read-only `curl` fetches of GitHub raw files and the Hugging Face API, to check licenses and READMEs. I wrote no files and ran no GPU jobs. I did not touch any worktree or checkpoint. Tags used below:
- **[V-file]**: I read it myself from the repo's LICENSE or README.
- **[V-paper]**: it comes from the abstract or search snippet of the primary paper.
- **[UNVERIFIED]**: it comes from secondary summaries or my memory. Gemini 4 Neon and GPT-6.2 Astra should audit these.

---

## Bottom line

1. **Most assertion (SVA) benchmarks need commercial Cadence Jasper.**
   - FVEval's README says the full evaluation "requires access to a commercial formal verification tool (Cadence Jasper)" **[V-file]**.
   - AssertLLM v1 (now named AssertEval) ships an `fpv.tcl` that runs with `jg` **[V-file]**.
   - AssertLLM2 says assertions "are evaluated with Cadence JasperGold" **[V-file]**.
   - The only open alternative I found is the SymbiYosys + Z3 property-equivalence checker from RWOPD ([arXiv 2605.13501](https://arxiv.org/html/2605.13501)). Its authors claim zero false positives against JasperGold **[UNVERIFIED, self-reported]**. Other authors (the HierSVA paper) note that SymbiYosys supports only part of the SVA language.
2. **The fully open-toolchain RTL benchmarks are:**
   - VerilogEval v2 (Icarus Verilog)
   - CVDP's "no_commercial" split (Icarus, Verilator, Yosys and cocotb, in Docker)
   - NotSoTiny (Yosys formal equivalence)
   - HardSecBench (Icarus and GCC)
   - RTLLM only with a community Icarus port, because its own testbench flow targets Synopsys VCS **[V-file]**.
3. **Contamination is documented, not hypothetical.**
   - [VeriContaminated](https://arxiv.org/pdf/2503.13572) reports near-100% contamination on VerilogEval and RTLLM for GPT-3.5 and GPT-4o, and significant overlap for RTLCoder and VeriGen.
   - [AttackonCTF](https://arxiv.org/pdf/2606.15809) shows that hardware-security CTF detectors reach about 83% detection by syntactically diffing the buggy design against the clean upstream design, not by reasoning about security.
4. **The 1.5B floor is real.** On VerilogEval v1 Human, base Qwen2.5-Coder scores 8.3% pass@1 at 1.5B, 21.3% at 3B and 23.9% at 7B ([VeriReason, 2505.11849](https://arxiv.org/pdf/2505.11849)) **[V-paper snippet]**. Frontier models get at most 34% pass@1 on CVDP code generation ([CVDP paper](https://arxiv.org/abs/2506.14074)).

---

## 1. RTL design and formal-verification benchmarks

| Benchmark | Paper / repo | Verifier | License | Anti-gaming built in | 1.5B–7B signal vs floor |
|---|---|---|---|---|---|
| **VerilogEval v1 / v2** | [2309.07544](https://arxiv.org/abs/2309.07544), [2408.11053](https://arxiv.org/abs/2408.11053); [NVlabs/verilog-eval](https://github.com/nvlabs/verilog-eval) | Icarus v12. The README warns that v13 is not supported **[V-file]**. | **MIT** **[V-file]** | Simulation against a reference with random stimulus. v2 tags failure types. Problems are identical across the code-completion and spec-to-RTL tasks **[V-file]**. No held-out split. | **Good at 7B, weak at 1.5B.** Base 1.5B: 8.3% (v1 Human). CodeV-R1-7B: 68.8% on v2 spec-to-RTL ([2505.24183](https://arxiv.org/abs/2505.24183); the figure differs slightly between arXiv versions). High contamination risk. |
| **RTLLM v1.1 / v2.0 / v2.1** | [hkust-zhiyao/RTLLM](https://github.com/hkust-zhiyao/RTLLM); [OpenLLM-RTL 2503.15112](https://arxiv.org/abs/2503.15112) | README targets **Synopsys VCS** (`make vcs`) **[V-file]**. Papers usually run it on Icarus **[UNVERIFIED port fidelity]**. | **MIT** **[V-file]** | 50 designs. v2.1 fixed descriptions and testbenches **[V-file]**. Checks syntax, function, then optional PPA. | **Usable at 7B** (CodeV-R1-7B reports 68.0% on v2). Small set: n=50 means about ±7 pp at 95% confidence, so use it only for coarse gates. |
| **NVIDIA CVDP** | [2506.14074](https://arxiv.org/abs/2506.14074); [NVlabs/cvdp_benchmark](https://github.com/NVlabs/cvdp_benchmark); [HF nvidia/cvdp-benchmark-dataset](https://huggingface.co/datasets/nvidia/cvdp-benchmark-dataset) | Docker image with cocotb 2.0.1, Icarus v13_0, Yosys 0.40 and Verilator 5.038 **[V-file]**. The "commercial" split needs **Cadence Xcelium** and a license server **[V-file]**. | Harness: **Apache-2.0**. Dataset: "other" (non-code CC BY 4.0, plus per-datapoint upstream licenses in NOTICE) **[V-file]** | **Reference solutions withheld** from the public dataset to limit contamination. 20 datapoints dropped for harness or licensing reasons **[V-file]**. Agentic tasks run in Docker. | **High floor risk.** 783 problems in 13 categories, including assertion generation, debugging and comprehension. Frontier models ≤34%. Use only the `no_commercial` jsonl. [David vs Goliath, 2512.05073](https://arxiv.org/abs/2512.05073) tested 1.7B–20B models agentically on a 336-problem subset (figures **[UNVERIFIED]**). Note the Icarus pinning conflict: v13 here, but VerilogEval rejects v13. |
| **VeriGen / VGen** | [2212.11140](https://arxiv.org/abs/2212.11140), [2308.00708](https://arxiv.org/abs/2308.00708); github.com/shailja-thakur/VGen | Icarus testbenches **[UNVERIFIED]** | **Unknown**: no LICENSE found on main or master **[V-file: absent]** | Small, old problem set. VeriContaminated flags VeriGen's training-data overlap. | **Low value.** Mostly a historical baseline. |
| **NotSoTiny** (living benchmark) | [2512.20823](https://arxiv.org/abs/2512.20823); [HF HPAI-BSC/NotSoTiny-26-07](https://huggingface.co/datasets/HPAI-BSC/NotSoTiny-26-07) | **Yosys formal equivalence**, a SAT check against the original design **[V-paper / card]** | Source designs are mostly Apache-2.0 (Tiny Tapeout). The benchmark's own license is **[UNVERIFIED]**. | **Refreshed every 6 months from new tapeout shuttles.** Equivalence checking resists testbench overfitting. NST-26-07 has 1,146 tasks. | **High floor risk:** frontier models reach about 20% functional correctness. Best anti-contamination design in this list. Use the newest shuttle as a held-out set. |
| **FVEval** (NL2SVA-Human, NL2SVA-Machine, Design2SVA) | [2410.23299](https://arxiv.org/abs/2410.23299); [NVlabs/FVEval](https://github.com/NVlabs/FVEval) | **Cadence Jasper required** **[V-file]** | **Apache-2.0** **[V-file]** | Formal property-equivalence check. Follow-up work criticises it: vacuous or trivial assertions can pass formal checks without matching the spec. | **Signal is good, but tool-blocked.** About 79 / 300 / 192 items **[UNVERIFIED]**. CodeV-SVA-14B reports 75.8 / 84.0 Func@1 ([2603.14239](https://arxiv.org/abs/2603.14239)), which suggests it is nearing saturation. RWOPD claims a new state of the art with a **Qwen2.5-Coder-7B + LoRA** student **[UNVERIFIED]**. |
| **AssertLLM / AssertEval (v1)** | [2402.00386](https://arxiv.org/abs/2402.00386); [hkust-zhiyao/AssertLLM](https://github.com/hkust-zhiyao/AssertLLM) | Jasper (`jg fpv.tcl`) **[V-file]** | **[UNVERIFIED]** | 20 specs with golden RTL **[V-file]** | Too small, and tool-blocked. |
| **AssertLLM2** (ICCAD'26) | [2605.27472](https://arxiv.org/abs/2605.27472); [hkust-zhiyao/AssertLLM2](https://github.com/hkust-zhiyao/AssertLLM2) | **JasperGold**: syntax, formal property proofs, coverage, mutation-based bug detection **[V-file]** | **MIT** **[V-file]** | **Mutation-based bug detection**, which penalises vacuous assertions. 83 designs in 13 categories, plus a 25-design Lite subset **[V-file]**. | Best SVA design, but tool-blocked. Porting the Lite subset to SymbiYosys is a candidate project; check SVA-subset coverage first. |
| **AssertionBench** | [2406.18627](https://arxiv.org/abs/2406.18627); [achieve-lab/assertion_data_for_LLM](https://github.com/achieve-lab/assertion_data_for_LLM) | Formally verified assertions on 100 OpenCores designs. The tool is **[UNVERIFIED; likely JasperGold]**. | **[UNVERIFIED]** | — | Medium |
| **Open SVA verifier (RWOPD)** | [2605.13501](https://arxiv.org/html/2605.13501) | **SymbiYosys + Z3** property-equivalence checker, bounded-model-checking fragment only | SymbiYosys and Yosys: ISC; Z3: MIT **[V-file]**. The paper's own code license: **[UNVERIFIED]**. | Used as a verifier during training, not only for evaluation | **Most relevant open path for 7B SVA work.** Validate the zero-false-positive claim independently. |

---

## 2. Hardware and firmware defensive-security benchmarks

| Benchmark | Source | Verifier | License | Anti-gaming / caveats | 1.5B–7B signal |
|---|---|---|---|---|---|
| **Hack@DAC / HackTheSilicon buggy SoCs** | [HACK-EVENT/hackatdac18](https://github.com/HACK-EVENT/hackatdac18) (a PULPissimo variant with 3 listed bugs); later editions use OpenTitan ([DAC page](https://dac.com/Conference/HackDAC)) | Simulation or formal; tool varies | Upstream OpenTitan is Apache-2.0 **[V-file]**. Per-edition release terms: **[UNVERIFIED]**. | **Main gaming vector: diffing against the clean upstream design.** AttackonCTF ([2606.15809](https://arxiv.org/pdf/2606.15809)) reports about 83% detection from diff-style syntactic matching. Its fix is semantics-preserving obfuscation. The Hack@DATE/DAC/CHES'25 set has 50 bugs, 27 CWEs and 26 modules **[V-paper snippet]**. | Medium if obfuscated. Otherwise it measures memorisation of upstream code. |
| **UNC Hardware Security Verification Benchmarks** | [HWSec-UNC/verification-benchmarks](https://github.com/HWSec-UNC/verification-benchmarks); [2412.08769](https://arxiv.org/abs/2412.08769) (SecDev'25) | SVA properties tagged with CWEs, on OR1200, PULPissimo and OpenPiton with inserted bugs **[V-file]**. The formal tool used is **[UNVERIFIED]**. | **[UNVERIFIED]** | Pinned design commits; bugs documented per property | **Good source of SVA ground truth for security properties.** Candidate for a SymbiYosys port. |
| **Ahmad et al., "Fixing HW Security Bugs with LLMs"** | [2302.01215](https://arxiv.org/abs/2302.01215) (IEEE TIFS); Zenodo [7540216](https://zenodo.org/record/7540216) / [13869855](https://zenodo.org/records/13869855) (`HW_CWEs_LLM.zip`, about 340 MB) | Simulation and repair checks; the tool is **[UNVERIFIED]** | Zenodo license **[UNVERIFIED]** | Only 10 bugs; an LLM ensemble fixes all 10. | **Too small and saturated.** Use as a smoke test only. |
| **HardSecBench** (IJCAI'26) | [2601.13864](https://arxiv.org/abs/2601.13864); github.com/chenqirui2002/HardSecBench | **Icarus + GCC** **[V-file]** | **MIT** **[V-file]** | 924 tasks (Verilog RTL and firmware C), 76 CWEs. Harnesses filtered by coverage and mutation **[V-paper]**. Tests whether generated code is secure, not detection in existing code. | **Strong candidate:** fully open toolchain, includes firmware C. The README asks for an optional LangSmith key; disable tracing. |
| **SecRTL-Bench** | [2611.35437](https://arxiv.org/pdf/2611.35437) | — | **[UNVERIFIED]** | Detection, localisation and repair on IP-level designs | **[UNVERIFIED: an aggregator says "no concrete benchmark grounding"]** |
| **Trust-Hub Trojan benchmarks** | trust-hub.org; [Krieg 2023](https://repositum.tuwien.at/bitstream/20.500.12708/191214/1/Krieg-2023-Reflections%20on%20Trusting%20TrustHUB-am.pdf) | — | **No license found**; IEEE DataPort mirror leaves the field blank | **Ground truth is unreliable:** Krieg (2023) judged only 3 of 83 designs to be actual Trojans. Trojan styles are templated, so models can learn surface patterns. | **Low; avoid as a primary metric.** Related: [TrojanWhisper 2412.07636](https://arxiv.org/abs/2412.07636), TrojanLoC (17k designs). |
| **LASHED / SecureRAG-RTL** | [2504.21770](https://arxiv.org/abs/2504.21770), [2603.05689](https://arxiv.org/abs/2603.05689) | Static analysis plus LLM | — | Methods, not benchmarks. LASHED precision ranges from 100% (CWE-1191) to 28% (CWE-1231). | Reference only |
| **NIST Juliet C/C++ 1.3** | [SARD suite](https://samate.nist.gov/SARD/test-suites/26); [Zenodo 4701387](https://zenodo.org/records/4701387) | Static analysers; CBMC / ESBMC / KLEE | **Public domain (17 USC 105) / CC0** **[V-paper snippet]** | 64,099 cases, more than 100 CWEs. Templated and labelled by function name, so it is trivially gameable: **strip `bad` / `good` identifiers and comments.** Ground truth had "limited review". | Medium after normalisation. Very high memorisation risk. |
| **SV-COMP sv-benchmarks (MemSafety)** | [sv-comp 2026 benchmarks](https://sv-comp.sosy-lab.org/2026/benchmarks.php) (GitLab) | CBMC, ESBMC, any SV-COMP verifier | **Per-file licenses** (Apache / GPL etc.) **[V-paper]** | Verdicts defined by properties (valid-deref, valid-free, valid-memtrack) and backed by witnesses | **Good verdict-style signal** (safe / unsafe plus witness). Strong for 7B triage tasks. |
| **CASTLE** | [2503.09433](https://arxiv.org/abs/2503.09433); [CASTLE-Benchmark](https://github.com/CASTLE-Benchmark) | ESBMC and others; 13 static analysers and 10 LLMs compared | **MIT** **[V-file]** | 250 hand-crafted micro-programs, 25 CWEs, **balanced vulnerable and safe** (measures false positives) | Small (n=250). Useful for calibrating false-positive rates. |
| **FormAI / FormAI-v2** | [2307.02192](https://arxiv.org/abs/2307.02192); [FormAI-Dataset](https://github.com/FormAI-Dataset) | **Labelled by ESBMC** | **MIT** **[V-file]** | 112k / 265k C programs written by LLMs. Labels come from bounded model checking, so they hold only within ESBMC's bound. | Training and validation data rather than a clean evaluation set. |
| **Embedded-specific** | EmbedEvalC ([Waterloo thesis](https://uwspace.uwaterloo.ca/items/ff1968b0-0b32-471e-a18c-d9a6f49e026f)), [2509.09970](https://arxiv.org/abs/2509.09970) (QEMU fuzzing), [2608.11492](https://arxiv.org/pdf/2608.11492) (IoT firmware, contamination-screened) | — | **[UNVERIFIED]** | — | No established embedded memory-safety LLM benchmark exists yet. HardSecBench's firmware C plus SV-COMP MemSafety are the most practical stand-ins. |

---

## 3. Verifier and simulator licenses

| Tool | License |
|---|---|
| Icarus Verilog | GPL-2.0 **[V-file]** |
| Verilator | LGPL-3.0 **[V-file]**; also available under Artistic-2.0 **[UNVERIFIED, from memory]** |
| Yosys, SymbiYosys | ISC **[V-file]** |
| Z3 | MIT **[V-file]** |
| cocotb | BSD-style **[V-file]** |
| CBMC, EBMC (hw-cbmc) | BSD-style Oxford/CMU license **[V-file]** |
| ESBMC | Mixed: COPYING says "licensing situation is complex" **[V-file]**. The SMT backend you pick matters. |
| KLEE | NCSA **[UNVERIFIED]** |
| Commercial, avoid | Cadence Jasper (FVEval, AssertLLM 1/2), Cadence Xcelium (CVDP commercial split), Synopsys VCS (RTLLM native flow) |

---

## 4. Anti-gaming checks I recommend for any harness built on these

1. **Equivalence instead of only testbenches.** Use Yosys equivalence (as NotSoTiny does), or SymbiYosys BMC against the reference. This catches solutions that pass weak testbenches.
2. **Mutation strength.** Run mutants of the reference through the testbench or assertions. HardSecBench and AssertLLM2 already do this; you need it to reject trivial or vacuous SVA.
3. **Vacuity and cover checks for SVA.** Require each assertion's antecedent to be reachable (a `cover` on the antecedent). Reject `assert property(1)` and anything whose consequent is a tautology.
4. **Obfuscate hardware CTF bugs.** Rename identifiers and restructure the code so a diff against the upstream design gives nothing away (AttackonCTF).
5. **Normalise Juliet.** Strip `bad` / `good` / `goodG2B` function names, CWE identifiers in filenames, and comments.
6. **Contamination controls.**
   - Use the newest NotSoTiny shuttle as held-out data.
   - Keep CVDP reference solutions hidden.
   - Run a perturbation check on rephrased specs (the RTL-BenchLS approach, [2606.08976](https://arxiv.org/abs/2606.08976)).
   - Optionally run a Min-K% probe (the VeriContaminated approach).
7. **Pin tool versions per benchmark.** Use Icarus v12 for VerilogEval and Icarus v13 for CVDP. Verilator and Yosys versions change both parse acceptance and pass rates.

---

## 5. Signal vs floor ranking for 1.5B–7B models (my judgment)

| Tier | Benchmarks | Why |
|---|---|---|
| **Best signal** | VerilogEval v2 spec-to-RTL, RTLLM v2.1 (Icarus port), HardSecBench, SV-COMP MemSafety (verdict tasks), FVEval NL2SVA-Machine (only once an open SymbiYosys property-equivalence checker is validated) | Open tools and a measurable spread between 1.5B and 7B |
| **Floor-risky at ≤3B** | CVDP no_commercial, NotSoTiny, Hack@DAC detection, AssertLLM2 | Usable only at 7B, ideally with agent scaffolding |
| **Avoid as headline metrics** | Trust-Hub (unreliable ground truth), Ahmad'23 (saturated, n=10), raw Juliet (lexical leakage), VeriGen (no license, contaminated) | See section 2 |

---

## 6. Unverified claims for the Gemini 4 Neon and GPT-6.2 Astra auditors

1. **VerilogEval v2 problem count of 156.** From memory; not checked.
2. **CodeV-R1-7B figures (68.8 / 72.9 / 68.0).** The VerilogEval v2 figure differs across arXiv versions (68.6 vs 68.8). Confirm against the latest version.
3. **Base Qwen2.5-Coder-1.5B / 3B / 7B VerilogEval figures.** These come from a single paper (VeriReason) and depend on prompts and temperature.
4. **RWOPD claims.** Both "zero false positives vs JasperGold" and "SOTA with a Qwen2.5-Coder-7B student" are self-reported. The license of its code is unknown.
5. **CodeV-SVA-14B 75.8 / 84.0 Func@1.** Self-reported.
6. **FVEval item counts (79 / 300 / 192).** Taken from a third-party paper.
7. **David vs Goliath results.** The figures (51.25 code improvement, 22.86 debugging) come from a third-party listing, which does not say whether they are agentic or baseline results.
8. **SecRTL-Bench (arXiv 2611.35437).** I could not confirm a dataset or repo.
9. **Licenses not found:** VGen, AssertLLM v1, AssertionBench, UNC verification-benchmarks, NotSoTiny, Hack@DAC releases, Zenodo HW_CWEs, Trust-Hub. Also the Verilator Artistic-2.0 option and KLEE's NCSA license (from memory).
10. **RTLLM on Icarus vs VCS.** Pass rates may differ between the two flows.
11. **AttackonCTF's 83% diff-detection result.** Based on the abstract only; I did not read the full text.
12. **Juliet's CC0 status.** Taken from the Zenodo record. Confirm on the NIST SARD page.