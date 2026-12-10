# Wave 5 · MCP Claude Proxy #28 (`claude_proxy` / `claude-fable-5-2`): Verified Parsers, eBPF/Wasm, Crypto, hax & AWS LNSym as Lean 4.34.1 Benchmark Sources

## Bottom Line
- **Best exact Lean `v4.34.1` fits (0 `sorry`, 0 axioms, Apache-2.0):**
  - **`cedar-policy/cedar-spec` @ `017c35c3d1`**: **3,115 theorems** (authorization policy language), exact **`v4.34.1`**.
  - **`leanprover/SampCert` main**: **560 theorems** (differential-privacy samplers), exact **`v4.34.1`**.
- **Highlighted three projects:**
  - **AWS LNSym (`leanprover/LNSym`, Apache-2.0):** `v4.35.0`, 824 theorems, 53 `sorry`, 1 axiom, 135 `bv_decide`, 198 `native_decide`; no Mathlib dep (1-minor downgrade plausible, untested).
  - **hax (`pereq-dev/hax`, Apache-2.0):** Toolchain, not corpus; Lean backend runs on Aeneas (`v4.36.0`). Real crypto proofs live downstream (`cryspen/provencrypt` 856 thms no license detected, `celabshq/libcrux-iot` 838 thms AGPL-3.0). `celabshq/libcrux` is F* (138 F* files, 0 Lean thms).
  - **Vest (`secure-foundations/vest`, MIT):** Verus/SMT only (0 Lean files, 2,049 `proof fn` in `vest_lib`); 22 Vest tasks already in `VeruSAGE-Bench`.
- **Largest Lean 4 crypto corpora (Aeneas, `v4.31.0`, need port):** `microsoft/SymCrypt` (`feature/verifiedcrypto`, MIT, 1,847 thms, 13 `sorry`, 101 axioms) & `Beneficial-AI-Foundation/curve25519-dalek-lean-verify` (Apache-2.0, 1,025 thms, 26 `sorry`, 22 axioms).
- **Other Lean corpora:** `plum-umd/lean-wasm` (`v4.27.0`, 251 thms, 0 sorry, license unchecked), `cslib-community/bignum` (`v4.36.0-rc1`, 222 thms, Apache-2.0), `opencompl/lean-mlir` (`nightly-2025-12-01`, 28,227 thms, 20,134 `sorry`, Apache-2.0).
- **Constant-time gap:** No Lean 4 corpus verifies constant-time/side-channel leakage yet (SymCrypt & hax-Lean verify functional correctness only; Vest verifies side-channel resistance in Verus; `s2n-bignum` added CT proofs in HOL Light).
- **Feasibility:** No 1.5B–7B results exist on these corpora; nearest are `Goedel-Code-Prover` (8B: 62.0% over 427 function-level Lean tasks) and `Goedel-Prover-V2-32B` (5.6% on repo-scale `VeriSoftBench`). Leaf lemmas (`omega`/`simp`/`grind`/bitvectors) are plausible for 1.5B–7B with non-triviality filtering.
