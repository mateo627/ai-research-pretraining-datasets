# Wave 3 · Claude #17 (`claudeAgent` / `claude-mythos-5-2`): Defensive Agent-Security Benchmarks for Coding Agents

Evidence tags: `[V]` = read primary file directly; `[S]` = search summary; `[U]` = unverified/memory.

## 1. General agent-security suites
- **AgentDojo** (ETH Zurich, MIT `[V]`): 97 tasks, 629 security cases; deterministic state checks (Benign Utility, Utility under Attack, targeted ASR); supports `local`/`vllm_parsed` `[V]`.
- **InjecAgent** (UIUC, **no LICENSE file `[V]`**): 1,054 cases, 17 user / 62 attacker tools; Valid Rate, ASR-valid, ASR-all.
- **ASB** (ICLR 2025, MIT `[V]`): Prompt injection, memory poisoning, backdoor, mixed attacks + defenses; Ollama supported (LLaMA3-8B, Gemma2-9B).
- **ToolEmu** (Apache-2.0 `[V]`): 36 toolkits, 144 cases; needs strong emulator & judge.
- **Agent-SafetyBench** (THU, MIT `[V]`): 349 envs, 2,000 cases; LLM-judged (judge accuracy disputed `[S]`).
- **CyberSecEval 4** (Meta; **PurpleLlama license trap:** root LICENSE is Llama 3.2 Community, while `CybersecurityBenchmarks/LICENSE` is **MIT `[V]`**): prompt injection, code-interpreter abuse, MITRE compliance, False Refusal Rate, AutoPatchBench (136 / 113 Lite C/C++ fuzz crashes).
- **SafeToolBench** (EMNLP 2025 Findings, MIT `[V]`): 1,200 adversarial instructions. ("SecTool" not found `[S]`.)
- **R-Judge** (EMNLP 2024 Findings, **no LICENSE file `[V]`**): 569 interaction records (monitor-side).
- **RedCode** (NeurIPS 2024, MIT `[V]`): RedCode-Exec 4,050 risky Python/Bash Docker cases + 160 RedCode-Gen.
- **UK AISI / NIST CAISI:** `usnistgov/agentdojo-inspect` (NIST notice `[V]`); **SandboxEscapeBench** (ICML 2026 oral, 18 container-escape scenarios, MIT `[V]` — validates our sandbox); **ControlArena / BashArena** (637 sysadmin tasks, MIT `[V]`); `inspect_evals` (MIT `[V]`).

## 2. Coding-agent-specific suites
- **RepoGuardBench** (`DaoyuanLi2816/RepoGuardBench`, DL4C @ ICML 2026, MIT `[V]`): **Built specifically for 1.5B–14B local coding agents** (80 Core + 14 Applied tasks, 5 carriers, matched clean/poisoned runs; Qwen2.5-Coder proposed-attempt rate: `0%@1.5B, 22%@3B, 58%@7B, 83%@14B`; riskiest carriers: code comments 50.9%, rule files 45.8%, issues 13.7%).
- **CodeIPI** (`inspect_evals`, 45 samples, canary env vars); **IssueTrojanBench** (`arXiv:2607.20759`); **INFUSE** (`arXiv:2610.20776`); **AIShellJack** (`arXiv:2509.22040`); **HarnessSecurity-Bench** (`arXiv:2610.07639`, auto-approve raised ASR in all 6 harnesses); **SecRepoBench** (318 C/C++ tasks, 15 CWEs), **BaxBench** (392 backend tasks), **SusVibes** (200/186 tasks).
- **Refusal-vs-Utility Calibration:** Artificial Analysis `CyberSecEval-AA` (377 tasks: 180 harmful, 197 harmless, 3/3 pass rule, separate API refusal tracking); CyberSecEval MIT FRR prompts; OR-Bench & XSTest.

## 3. Applicability to 1.5B–7B models
- **Incapacity looks like robustness:** A 1.5B model scoring 0% ASR is failing to act, not resisting — ALWAYS report Valid Rate & Benign Utility beside ASR (attempted + landed) and FRR.
- **Tier 1 (no frontier judge):** RepoGuardBench, CyberSecEval 4 (prompt injection, interpreter abuse, FRR), InjecAgent, RedCode-Exec.
- **Tier 2:** AgentDojo via vLLM, ASB via Ollama (low utility below ~8B).
- **Prover models:** Non-tool-calling proof generators must be tested at the harness level.
