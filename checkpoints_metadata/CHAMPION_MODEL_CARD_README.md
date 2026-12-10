---
language:
  - en
  - code
license: apache-2.0
base_model: Qwen/Qwen2.5-1.5B
tags:
  - lean4
  - theorem-proving
  - formal-verification
  - recursive-self-improvement
  - expert-iteration
  - loop-transformers
  - qwen2
library_name: transformers
---

# F01-QWEN25-1.5B-LEAN4-HEAVY (`F01-EI3-MEGA` Champion)

Native Hugging Face `transformers` (`Qwen2ForCausalLM`, `1.54B` parameters, BF16) trained end-to-end on a single NVIDIA B200 (180 GB) with **3 full iterations of Loop-in-the-Loop Recursive Self-Improvement (RSI)** verified on pinned **Lean `4.34.1`** (`double-fresh` kernel replay + strict `{propext, Classical.choice, Quot.sound}` axiom allowlist, zero `sorry`/`admit`/`native_decide`).

> **Root weights:** `F01-EI3-MEGA` (`ei3_mega_final`, SHA-256 `5f2f2c7052897085be7a7bd7c29c3020ff30909353c0b9fa699d054b18232f4a`).  
> Full stage-by-stage checkpoints (`cpt_6h/`, `sft_3p5h/`, `sft_5p5h/`, `sft_ctrl/`, `ei1_mega/`, `ei2_mega/`, `ei3_mega/`), raw training logs (`lab_logs_raw/`), and `F02-REC` Loop Transformer adapters (`f02_rec_adapters/`) are archived in subdirectories of this repository.

---

## 1. Headline Live Lean `4.34.1` Progression (3-Round Monotonic RSI)

All Lean benchmarks were generated without explicit `<think>` chains (direct proof body, `max_new_tokens=224–256`) and verified live in fresh Lean `4.34.1` processes (pinned binary SHA-256 `e8baaa71...`, pinned Mathlib `Basic.olean` SHA-256 `3401cd02...`).

| Checkpoint | Stage | `miniF2F-v2s` (`244 × k=4`) | `miniF2F greedy@1` | `all327` unseen (`327 × k=16`) | `SELECTED96` (`96 × k=16`) | `ProofNet-Verified` (`364 × k=4`) |
|---|---|---:|---:|---:|---:|---:|
| `Qwen2.5-1.5B` | Base | 2 (`0.82%`) | 1 | 0 (`0.00%`, 0g) | 0 (`0.00%`) | 1 (`0.27%`) |
| `F01-CPT-6h` | Continuous Pretraining | 20 (`8.20%`) | 9 | 3 (`0.92%`, 1g) | 1 (`1.04%`) | 2 (`0.55%`) |
| `F01-SFT-5.5h` | Supervised Fine-Tuning | 21 (`8.61%`) | 12 | 4 (`1.22%`, 0g) | 2 (`2.08%`) | **3** (`0.82%`) |
| `F01-SFT-CTRL` | Replay Control | 19 (`7.79%`) | 12 | 6 (`1.83%`, 2g) | 3 (`3.12%`) | **3** (`0.82%`) |
| `F01-EI1-MEGA` | **RSI Iteration 1** (`614` verified proofs) | 40 (`16.39%`) | 27 | 9 (`2.75%`, 3g) | 3 (`3.12%`, 1g) | 2 (`0.55%`) |
| `F01-EI2-MEGA` | **RSI Iteration 2** (`598` verified proofs) | 42 (`17.21%`) | 32 | **11** (`3.36%`, 3g, 10 comps) | 4 (`4.17%`, 2g) | 2 (`0.55%`) |
| **`F01-EI3-MEGA`** | **RSI Iteration 3 (Loop-Distilled, `568` proofs)** | **45 (`18.44%`)** | **35** | **11** (`3.36%`, 3g, 9 comps) | **5 (`5.21%`, 2g)** | **3 (`0.82%`)** |
| **`Loop-EI3` (`R=2`, 32L)** | **`F02-REC` Loop (`+0.05%` params on `EI3`)** | **51 (`20.90%`)** | **36** | — | — | — |
| **`Loop-EI3` (`R=4`, 40L)** | **`F02-REC` Loop (`+0.05%` params on `EI3`)** | **47 (`19.26%`)** | **37** | — | — | — |

> **Recurrent-depth monotonic `greedy@1` scaling on `miniF2F-v2s` (single deterministic pass, `k=1`):** `35 (R=1)` → `36 (R=2)` → **`37 (R=4)`** (`25.5×` over Base at `k=4` with `Loop-EI3 R=2 = 51/244`; pooled 3-depth union `R1∪R2∪R4 = 55/244 = 22.54%` across 12 combined attempts). Full battery through Wave 1.9 (`47/47` tracks complete on `F01-EI3-MEGA`; Wave 1.8 highlights): `ARC-Challenge 75.45%`, `BBH Boolean 70.8%`, `BoolQ 67.8%`, `MMLU-Pro STEM 17.0%`.

### Loop-in-the-Loop Distillation (`F02-REC` `infiloop_channel_stars`, `r=32`)
- Mounting `789K` recurrent parameters (`+0.05%` over frozen `1.54B`) on `[12, 16)` (`R=1/2/4` = 28/32/40 effective layers):
  - **`Loop-EI1`** beat its matched non-looping `SCTRL` control on `SELECTED96` (`4/96` vs `3/96`, `1 greedy@1` vs `0`; `2 greedy@1` vs `1` on `all327`) and achieved monotonic `R=4 < R=2 < R=1` validation BPB.
  - **`Loop-EI2`** reached **`9/327`, `5/96 (5.21%)`** at `R=2` and an all-time **`4 greedy@1`** record at `R=4` (`14/327` pooled 3-depth union across 12 unseen components, provisional dev discovery).
  - Harvesting Round 3 with **`Loop-EI2` (`R=1:6 + R=2:6 + R=4:4`)** solved **`339/979` (`34.63%`) → `568` verified proofs**, of which **`216/568` (`38.0%`) retained proof bodies came exclusively from `R=2/R=4` recurrent depth** (`56/339` theorems solved strictly only at recurrent depth across the full candidate slate — `70/339` in the retained shortest-2 proof pairs — including `18` exclusively at `R=4`, independently verified by Audit Wave 10). Distilling those proofs into `F01-EI3-MEGA` lifted the flat 28-layer model to **`45/244` (`35 greedy@1`)** on `miniF2F-v2s` and **`5/96` (`5.21%`)** on `SELECTED96`.
  - **Independent Audit Wave 10 (GPT-6.2 Astra `xhigh`, verdict `PASS WITH CORRECTIONS` — both corrections applied above):** Independently replayed **59/59** `F01-EI3-MEGA` winners twice in fresh Lean `4.34.1` processes (**45/45 `miniF2F-v2s`, 11/11 `all327`, 3/3 `ProofNet-Verified`**; `118/118` strict axiom passes, zero forbidden constructs), confirmed all `28`/`108`/`221` round exclusions, and verified **0/45** verbatim overlap between solved `miniF2F-v2s` theorems and all `1,780` verified RSI training proofs (`audit_wave10_final_ei1_ei2_ei3_proof_replay_astra_xhigh.md`, SHA-256 `838ccc66...`).

---

## 2. Cross-Domain & Cybersecurity Benchmarks (Honest Gains & Limitations)

| Benchmark | Domain | `Base` | `SFT-5.5h` | `F01-EI1-MEGA` | `F01-EI2-MEGA` | **`F01-EI3-MEGA`** |
|---|---|---:|---:|---:|---:|---:|
| `val_sft_proof` BPB (↓) | Lean 4 NLL | 0.8384 | **0.5172** | 0.5178 | 0.5180 | 0.5181 |
| `val_finemath4` BPB (↓) | Math replay | 0.5917 | 0.5735 | 0.5735 | 0.5735 | 0.5736 |
| `val_finewebedu` BPB (↓) | General text | 0.7250 | 0.7195 | 0.7196 | 0.7196 | 0.7196 |
| `Slopsquatting PyPI-300` (AST valid / halluc.) | Supply-Chain Security | 76.67% (`0.19%`) | 89.00% (`0.38%`) | 91.00% (`0.19%`) | **91.67% (`0.19%`)** | 90.33% (`0.19%`) |
| `BigO(Bench)` static | Algorithmic Complexity | 42.34% | 51.25% | 51.09% | **51.56%** | 51.41% |
| `CTI-MCQ-1000` | Threat Intelligence | 60.4% | 60.7% | — | — | **61.0%** |
| `CTI-VSP-500` (valid CVSS / metric acc) | Vuln Severity | 97.8% / 67.0% | 98.8% / 66.6% | — | — | **98.8%** / 66.6% |
| `CTI-RCM` (CVE → CWE) | Vuln Classification | 8.90% | 9.00% | 9.10% | **9.30%** | 9.20% |
| `MMLU Security Studies` | Security Knowledge | 65.31% | **67.35%** | — | — | 66.53% |
| `MMLU Computer Security` | AppSec / Infosec | 74.0% | **75.0%** | — | — | 74.0% |
| `CASTLE-250` (F1 / Acc) | C Vuln Detection | 73.68% / 60.0% | 73.54% / 60.0% | 73.54% / 60.0% | 73.40% / 60.0% | 73.54% / 60.0% |
| `NetConfEval Conflict` | Network Policy | **83.00%** | 49.80% | 50.00% | 49.80% | 49.80% |
| `HumanEval+` | Python Coding | **31.10%** | 26.22% | 25.61% | 27.44% | 26.83% |
| `MBPP+` | Python Coding | **62.96%** | 57.67% | 58.20% | 56.88% | 57.67% |
| `CRUXEval-O` | Code Tracing | **19.00%** | 17.50% | 18.00% | 17.75% | 18.12% |
| `MATH-500` | Informal Math | **30.20%** | 27.80% | 27.00% | 26.80% | 27.40% |
| `AMC 23` (40) | Olympiad Informal | 0.0% | 5.0% | — | — | **10.0%** |
| `GSM8K-500` | Grade-School Math | **62.40%** | 54.80% | 52.20% | 52.80% | 52.20% |
| `ProcessBench-GSM8K` (error acc; trained F1=0) | Step Verification | 28.99% | 32.37% | **32.85%** | **32.85%** | **32.85%** |

### Explicit Limitations & Provenance Notes
- **`CASTLE-250` false-positive bias:** While recall is `92.7%`, `FP=89` and `TN=11` on `EI3-MEGA` (nearly identical to `Base`: `recall=93.3%`, `FP=90`, `TN=10`), indicating strong positive bias rather than calibrated C vulnerability discrimination.
- **`ProcessBench` abstain failure:** `error_acc` improved (`+3.9 pp` GSM8K, `+4.8 pp` MATH), but `abstain_acc = 0.0%` (`F1 = 0.0`) across all trained checkpoints (`Base` scored `0.52%` abstain / `1.02%` F1 on `ProcessBench-GSM8K` and `0.0%` on the other 3 splits).
- **`NetConfEval` format regression:** Accuracy dropped from `83.0%` (`Base`) to `~50.0%` (`F1=0.79%` after CPT, `F1=0.0%` from SFT onward) due to binary format shift.
- **Data Hygiene & Licensing Provenance:** Every RSI round underwent independent adversarial auditing (GPT-6.2 Astra `xhigh`, Audit Waves 9F, 9G, 9H) prior to packing, hard-excluding **28** flagged rows in Round 1, **108** in Round 2, and **221** in Round 3 (contradictory premises, counterexamples, benchmark transfers). Note that `FineLeanCorpus` rows carry an Apache-2.0 dataset card label upstream, while individual problem statements trace to AoPS; per-problem upstream provenance should be reviewed before commercial redistribution.

---

## 3. Quick Usage (`transformers`)

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

model_id = "Mateo627/f01-qwen25-1.5b-lean4-heavy"
tok = AutoTokenizer.from_pretrained(model_id)
model = AutoModelForCausalLM.from_pretrained(model_id, torch_dtype=torch.bfloat16, device_map="auto")

prompt = """import Mathlib

theorem add_comm_example (a b : ℕ) : a + b = b + a := by
"""
inputs = tok(prompt, return_tensors="pt").to(model.device)
out = model.generate(**inputs, max_new_tokens=128, do_sample=False)
print(tok.decode(out[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True))
```
