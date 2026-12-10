# Wave 6 · MCP Claude Proxy #35 (`claude_proxy` / `claude-mythos-5-2`): CVE Reachability, CryptoAPI Misuse & Secret-Triage Benchmarks

## Bottom Line
- Only two areas give 1.5B–7B measurable no-Docker signal: **secret-candidate triage (`Samsung/CredData`, Apache-2.0)** and **snippet-level crypto-misuse detection (`CryptoBench` MIT/CC-BY-4.0, `CryptoAPI-Bench` MIT)**.
- Reachability/VEX triage (`VEX-Bench` MIT 75 cases, `SCARVA` 54 cases) and dependency-upgrade suites (`VulnBump` Apache-2.0, `DepBench`, `BUMP` MIT) require Docker and sit near trivial baseline even at 27B+.
- Four names in prompt (`VulnReach`, `ReachabilityBench`, `CredBench`, `MalPackage`) do not exist as benchmarks (`OWASP/VulnReach` is a scanner tool).
- **Direct 0.5B–14B evidence (`CryptoBench`):** `qwen2.5-coder` balanced accuracy: `0.5B 50.9%, 1.5B 50.3%, 3B 55.0%` (chance floor) → `7B 73.1%, 14B 74.5%` (signal wakes up at 7B; small n=54).
- **Secrets (`Samsung/CredData`, 297 repos, 73,842 lines, Apache-2.0):** Even a 17M encoder scores `0.805` span F1 vs Gitleaks `0.442`; `SecretBench` & `FPSecretBench` are email/DPA gated.
- **Malicious packages:** `Datadog/malicious-software-packages-dataset` (29,847 encrypted zips, Apache-2.0) + `ossf/malicious-packages` labels; static-read only (live malware! 65.5% near-duplicates across npm sets per `arXiv:2612.00737`).
- **Open gap:** No CrySL/CogniCrypt-verified crypto-repair benchmark or CWE-347 signature-verification benchmark exists yet.
