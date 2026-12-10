# Wave 7 · MCP Claude Proxy #43 (`claude_proxy` / `claude-fable-5-2`): Building Contamination-Proof Private Lab Benchmarks

## Key Findings
- **Three contamination classes (never pool):**
  - **C0 (private by construction):** Secret-seed procedural families & privately authored lemmas over Cedar/SampCert defs; hold out whole families, rotate generator code per release.
  - **C1 (contamination-limited):** Post-cutoff Mathlib PRs (dated by PR open date, not merge!), dropping renames/moves/`to_additive`/1-step `exact?`, backported to pinned `4.34.1`.
  - **C2 (public legacy memorization control):** `cedar-spec @ 017c35c3d1` & pinned `SampCert` SHA — use `C2 - C0` gap to quantify memorization!
- **Exact `4.34.1` verification:** Lean `v4.34.1` fixed C++ runtime UAF bugs (`#15289`, `#15241`) that could prove `False`, while Rust `nanoda` was unaffected — making `lean4export` (`v4.34.0` tag) + `nanoda` mandatory alongside 3-axiom allowlist.
- **Quality gates (BetterBench + ABC Checklist):** Gold-pass (3× clean container, ≤50% budget), Null-agent-fail (0 on empty/`sorry`/exploit suite: `axiom`, `native_decide`, `debug.skipKernelTC`, `local notation`, instance-priority, `git log`), Baseline-control (automation battery: `rfl`/`simp`/`omega`/`grind`/`aesop`/`decide`/`norm_num`/`linarith`/`exact?` moved to control tier), Statement fidelity (`autoImplicit false`, no vacuous hyps/Nat-sub/div0), Split custody (cluster by new-decl dependency graph + alpha-normalized dedup; ≥150 clusters/band → SE ~2.4pt at 10%), 3-layer canaries (GUID + salted SHA-256 + honeytokens), never send locked items to third-party APIs.
- **IRT caveat:** Cannot fit IRT on 3 models; requires ~30–40 respondents (sizes × checkpoints × budgets + open provers) or use empirical solve-rate bands on dev only.
