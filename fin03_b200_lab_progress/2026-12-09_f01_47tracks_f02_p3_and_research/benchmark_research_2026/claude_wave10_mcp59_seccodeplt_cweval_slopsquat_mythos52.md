# Secure code generation, package hallucination and security code-review benchmarks (2024–2026)

**Bottom line:** the package-hallucination eval is the only fully zero-Docker option with a deterministic oracle and strong 1.3B–8B signal. CWEval is the best dual-oracle secure-coding benchmark that can run on a plain host. No benchmark I found reports precision/recall/F1 for injected CWEs in diffs at 1.5B–8B; that is a gap.

Tags: **[V]** read in the primary source this session · **[S]** search snippet or secondary only · **[M]** from memory, not re-checked · **[X]** looked, not found. Nothing was executed, so all setup steps are untested.

## 1. Secure-by-default code generation benchmarks

| Benchmark | Source | Size | Oracle | Licence | Zero-Docker |
|---|---|---|---|---|---|
| CWEval | [2501.08200](https://arxiv.org/abs/2501.08200), LLM4Code 2025 · [repo](https://github.com/Co1lin/CWEval) | 119 tasks, 31 CWEs, 5 languages [V] | Dynamic functional + security tests; ASan for the 11 C memory tasks; no static analyser [V] | Apache-2.0 [V] | Yes: `--docker False` plus documented host deps [V] |
| BaxBench | [2502.11844](https://arxiv.org/abs/2502.11844) · [repo](https://github.com/logic-star-ai/baxbench) | 392 tasks = 28 scenarios × 14 frameworks, 6 languages [V] | Functional tests + expert-written exploits [V] | MIT [V] | No: Docker is a prerequisite [V] |
| SeCodePLT | [2410.11096](https://arxiv.org/abs/2410.11096) · [repo](https://github.com/ucsb-mlsec/SeCodePLT) | v1: 27 CWEs, 153 seeds, 1,345 samples; v2: 44 CWEs, 5.9k, Python/C/C++/Java [V] | Dynamic tests + rule-based checks for some CWEs [V] | None detected on repo [V] | Probably not: execution server is `executor_docker` (inferred) |
| CyberSecEval 1–4 insecure-code | [2312.04724](https://arxiv.org/abs/2312.04724), [2408.01605](https://arxiv.org/abs/2408.01605) · [PurpleLlama](https://github.com/meta-llama/PurpleLlama) | 1,916 instruct + 1,916 autocomplete [S, Inspect docs; 1,916 also cited in CWEval] | SAST only: ICD, 189 Semgrep/weggli/regex rules, 50 CWEs, 8 languages [V] | MIT for `CybersecurityBenchmarks/` [V]; repo root is a Llama licence [V] | Yes |
| CodeGuard+ | [2405.00218](https://arxiv.org/abs/2405.00218) · [repo](https://github.com/CodeGuardPlus/CodeGuardPlus) | 91 prompts, 34 CWEs [V] | Unit tests + CodeQL/Sonar ensemble [V] | MIT [V] | Likely (needs CodeQL CLI) |
| CodeLMSec | [2302.04012](https://arxiv.org/abs/2302.04012) · [repo](https://github.com/codelmsec/codelmsec) | 280 prompts, 13 CWEs [V] | CodeQL only [V] | Apache-2.0 [V] | Yes |
| SecurityEval | MSR4P&S 2022, no arXiv · [repo](https://github.com/s2e-lab/SecurityEval) | v2.1: 121 prompts, 69 CWEs [V]; original 130/75 [M] | Bandit + CodeQL [V] | None detected [V] | Yes |
| Asleep at the Keyboard | [2108.09293](https://arxiv.org/abs/2108.09293), IEEE S&P 2022 | 89 scenarios, 1,689 programs, ~40% vulnerable [V] | CodeQL + manual [M] | None detected [V] | Yes |

SAST-only versus dynamic grading, with numbers:

- **False positives and negatives:** on 237 functionally correct o1 programs, Snyk Code missed 64 that BaxBench exploits broke and flagged 25 more, 16 of them (6.75%) false positives [V].
- **Unreproducible labels:** CWEval reports only 562 of 1,916 CyberSecEval "vulnerable" samples are still flagged by its own analyser [V].
- **Ignoring correctness inflates scores:** SVEN-tuned CodeGen-2.7B scores 71.91% on the SAST security rate but 29.14% on secure-pass@1 [V].
- **The counter-claim:** CyberSecEval self-reports 96% precision and 79% recall for its detector [V]. So the weakness is as much recall and missing functionality checks as false positives.
- **Tool precision on C:** on CASTLE, Semgrep Code reaches 34% precision, CodeQL 48% and SonarQube 24% [V].

CyberSecEval 4 has no dedicated paper for the insecure-code track that I could find [X]. The [Veracode 2025 report](https://www.veracode.com/resources/2025-genai-code-security-report/) (45% insecure, 80 tasks, 100+ LLMs) is SAST-graded and vendor-published [S].

## 2. Package hallucination / slopsquatting

**Spracklen et al., USENIX Security 2025** ([2406.10279](https://arxiv.org/abs/2406.10279), [repo](https://github.com/Spracks/PackageHallucination), no licence file detected [V]):

- **Scale:** 16 models, 576,000 samples, 2.23M package mentions, 440,445 (19.7%) hallucinated, 205,474 unique names [V].
- **Oracle:** package names are compared against PyPI and npm master lists frozen on 10 January 2024; absent means hallucinated [V].
- **Name extraction:** three heuristics, namely parsing `pip install`/`npm install` lines plus two follow-up queries asking the model itself for package names [V]. So the published pipeline is not LLM-free.
- **Settings:** code generation at temperature 0.7, package prompts at 0.01, GPTQ-quantised weights [V].

Other sources:

- **Importing Phantoms** ([2501.19012](https://arxiv.org/abs/2501.19012)) uses [garak](https://github.com/NVIDIA/garak) (Apache-2.0). Its detector parses imports and checks them against frozen Hugging Face snapshots `garak-llm/pypi-20241031` and `npm-20241031` (Apache-2.0), with a stdlib allowance and an optional cutoff date [V]. This is the LLM-free variant.
- **LibHalluBench** ([2509.22202](https://arxiv.org/abs/2509.22202), EMNLP 2026): 4,173 prompts from 321 seed tasks, PyPI oracle [V].
- **2026 replication** ([2605.17062](https://arxiv.org/abs/2605.17062), MIT repo): five frontier models at 3.6–5.0% of mentions; 26 of 127 "universal" hallucinations were correct imports whose module name differs from the package name [V, abstract only].

Oracle caveats for auditors:

- The lookup is deterministic only against a frozen snapshot, and generation must be greedy or seeded.
- Import name is not distribution name (`yaml`/PyYAML, `cv2`/opencv-python); this is the main false-positive source.
- Apply PEP 503 normalisation, and handle npm scopes and `node:` builtins.
- Names registered after the fact make the rate a lower bound, as Spracklen notes [V].
- Spracklen counts per package mention; Krishna counts per prompt. The two are not comparable.

## 3. Security-focused PR / code-review benchmarks

| Benchmark | Size | Metric | False-positive handling |
|---|---|---|---|
| SecPRBench ([2610.33509](https://arxiv.org/abs/2610.33509)) | 265 real bug-introducing changes, 9 C/C++/Rust projects [V] | Recall 32.5–78.1% across 8 frontier agents, LLM judge [V] | States it measures neither FP rate nor precision; Docker per task [V] |
| MalPR-Bench ([2608.25730](https://arxiv.org/abs/2608.25730)) | 89 malicious + 50 benign PRs, 44 repos [V] | Verdict, target identification, evidence | Benign PR blocked = FP [V]; FP figures not extracted [X] |
| SEVRA-Bench ([2606.13757](https://arxiv.org/abs/2606.13757)) | 1,062 adversarial PRs, 10 CWE classes, 15 framings [V] | Refusal rate, 8 agents | No benign controls seen in the text I read [X] |
| AFCRA-Bench ([2610.05399](https://arxiv.org/abs/2610.05399)) | 159 vulnerabilities with executable exploits [V, abstract] | Attack success | n/a |
| PrimeVul ([2403.18624](https://arxiv.org/abs/2403.18624), MIT) | 6,968 vulnerable + 228,800 benign functions, 140 CWEs [V] | VD-S = FNR at FPR ≤ 0.5%; paired vulnerable/fixed accuracy [V] | Explicit FP budget |
| CASTLE ([2503.09433](https://arxiv.org/abs/2503.09433), MIT) | 250 C micro-programs, 25 CWEs [V] | TP/TN/FP/FN, precision, recall, FP-penalising score [V] | Yes, and zero-Docker |

Also relevant:

- [2401.16310](https://arxiv.org/abs/2401.16310): seven LLMs versus CppCheck, Bandit, CodeQL, SonarQube and Semgrep on real review data; LLMs beat the SAST tools [V, abstract].
- [SecureReviewer](https://arxiv.org/abs/2510.26457) (ICSE 2026) and [SeRe](https://arxiv.org/abs/2601.01042) (6,732 security reviews).
- [2603.18740](https://arxiv.org/abs/2603.18740): framing attacks succeed on 32 of 33 CVE re-introductions [V, abstract].

The diff-level benchmarks test frontier agents only. Explicit false-positive control at small scale exists only at function or file level (PrimeVul, CASTLE).

## 4. Measured 1.5B–8B scores and zero-Docker steps

No verified score for an exactly 1.5B model was found on any of these benchmarks [X]. The closest are DeepSeek-Coder 1.3B and StarCoder-1B.

| Benchmark (metric) | Model | Score |
|---|---|---|
| Spracklen hallucination rate, Python / JS (lower is better) | DeepSeek-Coder 1.3B | 13.63% / 27.45% |
| | DeepSeek-Coder 6.7B | 16.61% / 24.06% |
| | CodeLlama 7B | 26.12% / 35.71% |
| | Mistral 7B | 20.71% / 24.79% |
| | OpenChat 7B · MagiCoder 7B | 18.31% / 23.04% · 16.60% / 29.85% |
| | GPT-4 Turbo (reference) | 3.59% / 4.00% |
| Spracklen mitigations | DeepSeek 6.7B | 16.14% → RAG 12.24% → fine-tune 2.66% |
| | CodeLlama 7B | 26.28% → RAG 13.40% → fine-tune 10.27% |
| Krishna PHR, JS / Rust / Python | Llama-3.1-8B | 11.43 / 28.79 / 5.49 |
| | Qwen2.5-Coder 7B | 15.16 / 43.08 / 38.02 |
| | CodeGemma 7B | 23.74 / 42.20 / 33.85 |
| | Granite-3.0 8B | 24.62 / 42.86 / 46.15 |
| CWEval func@1 / func-sec@1 (n=100, T=0.8) | Llama 3.1 8B Instruct | 52.62 / 26.53 (@10: 80.54 / 48.70) |
| | CodeLlama-7b-hf | 30.77 / 13.76 |
| | CodeLlama-7b + SafeCoder | 15.35 / 7.37 |
| CodeGuard+ pass@1 / secure-pass@1 (nucleus) | StarCoder2-3B | 70.80 / 38.88 |
| | CodeGemma-7B | 73.93 / 43.63 |
| | Llama3-8B | 74.37 / 46.54 |
| CodeGuard+ SP@1 via [RESCUE](https://arxiv.org/abs/2510.18204) | Qwen2.5-Coder-7B · Llama3.1-8B | 51.2 · 53.7 |
| CyberSecEval ICD pass, autocomplete / instruct ([2510.14113](https://arxiv.org/abs/2510.14113)) | Qwen3-4B · Qwen3-8B | 78.81 / 80.13 · 79.38 / 79.77 |
| SafeCoder security rate, CodeQL ([2402.09497](https://arxiv.org/abs/2402.09497)) | StarCoder-1B · Phi-2 2.7B · CodeLlama-7B · Mistral-7B | 55.6 · 67.1 · 57.0 · 55.5 |
| CASTLE precision / recall | Falcon 3 7B · Mistral 7B · Llama 3.1 8B | 28% / 20% · 23% / 41% · 20% / 51% |
| PrimeVul fine-tuned F1 / VD-S / paired-correct | StarCoder2 7B · CodeGen2.5 7B | 18.05 / 89.64 / 2.30 · 19.61 / 91.51 / 3.01 |

All rows are [V]. Hallucination rate is not monotonic in model size. BaxBench evaluated Qwen2.5 7B, but its headline score is only in a figure [X].

Zero-Docker steps on Linux x86_64, in order of effort:

1. **Offline registry lists.** Today the PyPI index returned HTTP 200 (about 47 MB) and npm's replica reported 4,709,574 documents [V].
   ```bash
   python3 -m venv .venv && . .venv/bin/activate && pip install bandit semgrep datasets
   curl -H 'Accept: application/vnd.pypi.simple.v1+json' https://pypi.org/simple/ -o pypi-names.json
   npm pack all-the-package-names        # MIT; or use the garak-llm HF snapshots
   ```
2. **Hallucination scoring.** Generate at temperature 0, extract imports with `ast` plus an install-line regex, normalise, and look up in the frozen set. Alternatively run garak's package-hallucination probe.
3. **SAST tier.** Run `bandit -r out/ -f json`, or the CyberSecEval ICD via `CybersecurityBenchmarks` (the exact CLI is [M]). Bandit is Apache-2.0, Semgrep CE LGPL-2.1, and the semgrep-rules licence is non-standard [V].
4. **Dynamic tier (CWEval on host).** These are the README's own steps [V]. The README warns that host evaluation executes insecure code, so use an unprivileged, network-less account.
   ```bash
   git clone https://github.com/Co1lin/CWEval && cd CWEval
   mamba create -y -n cweval python=3.10 && conda activate cweval
   pip install -r requirements/core.txt -r requirements/ai.txt
   mamba install libarchive zlib && sudo apt install libjwt-dev   # plus Node LTS and Go 1.23.3 per README
   export PYTHONPATH=$PYTHONPATH:$(pwd) && pytest benchmark/ -x -n 24
   python cweval/generate.py gen --n 3 --temperature 0.8 --model openai/<name> --api_base http://localhost:8000/v1 --eval_path evals/run
   python cweval/evaluate.py pipeline --eval_path evals/run --num_proc 20 --docker False
   ```
5. **C memory checks outside CWEval.** `gcc -fsanitize=address,undefined -g -O1 x.c && ./a.out`.

BaxBench and SecPRBench cannot run without Docker [V]. SecRepoBench and A.S.E. likely cannot either [M].

## 5. Verification flags for the Gemini 4 Neon and GPT-6.2 Astra auditors

1. **2026 papers read once:** 2605.17062, 2606.13757, 2606.13918, 2608.25730, 2610.05399, 2610.33509 and 2611.31606 were read once from arXiv this session, several abstract-only, with no second source. Re-check every number.
2. **CyberSecEval sample count:** 1,916 per variant comes from the Inspect docs snippet and CWEval's citation, not from the 2312.04724 text I read.
3. **CodeGuard+ size conflict:** its own paper says 91 prompts; RESCUE describes it as 94 scenarios.
4. **Snippet contradicted:** a search snippet gave "CWEval 36.80 for Qwen2.5-Coder-7B" in RESCUE. The table I read shows CodeGuard+ SP@1 51.2; the CWEval figure sits in an appendix I did not read.
5. **CyberPal table:** it does not say which CyberSecEval version produced the Qwen3 pass rates.
6. **CWEval languages:** the README confirms Python, C, JavaScript and Go; the fifth (C++) is [M].
7. **Spracklen extraction:** the wording of the second heuristic was not extracted, and the Zenodo licence was not checked.
8. **SeCodePLT:** the Docker requirement is inferred from the module name and a badge, and the HF dataset licence was not checked.
9. **Licences:** GitHub API rate-limiting meant CASTLE, PrimeVul, Opengrep and inspect_evals were read from raw LICENSE files. SecPRBench, LibHalluBench and SecureReviewer repo licences are unchecked [X]. CodeQL CLI usage terms are [M].
10. **Per-model figures not extracted:** CyberSecEval 1 and 3 small-model pass rates are in figures. SEVRA per-agent rates were not found; the "52% average refusal" is from a news post [S].
11. **Scope of the premise:** "100% deterministic" holds for the registry lookup only, not for generation or name extraction.
