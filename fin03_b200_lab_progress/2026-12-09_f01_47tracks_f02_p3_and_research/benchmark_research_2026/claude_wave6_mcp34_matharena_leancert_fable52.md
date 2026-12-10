# Wave 6 · MCP Claude Proxy #34 (`claude_proxy` / `claude-fable-5-2`): MathArena 2026, IMOBench, FrontierMath & LeanCert/Physlib/RLMEval

## Bottom Line
- Almost every research-level or proof-graded benchmark sits at floor for 1.5B–7B; non-zero slices with measured evidence are **MathArena SmallMath lower levels**, **AIME 2025**, **U-MATH text**, **Putnam-AXIOM (thin)**, and **RLMEval Easy mode** (`FLT3/FLT/TLB/PNT`).
- **Exact Lean `v4.34.1` matches beyond Olympiad algebra:** **`LeanCert`** (`github.com/alerad/leancert`, tag `v4.34.1`, Apache-2.0; note use `trust := kernel` instead of default `native_decide`!) and **`Physlib`** (`github.com/leanprover-community/physlib`, tag `v4.34.1`, Apache-2.0), plus MathArena's live **ArXivLean** (53 conjectures pinned to `Lean 4.34.1`). `SciLean` is stalled on `v4.28.0-rc1` (broken build).
- **Rolling & proof-grading highlights:**
  - `MathArena SmallMath` (600 rephrased 2026 problems, 6 levels, CC BY-NC-SA 4.0, published 2026-11-24); older MathArena contest sets marked deprecated.
  - `IMO-Bench` (DeepMind, code Apache-2.0 / materials CC-BY 4.0): AnswerBench 400, ProofBench 60, GradingBench 1000, LeanProofBench (Lean 4.27.0) — floor for ≤7B.
  - `FrontierMath Tiers 1–4` (private, v2 2026-06-12 fixed errors in 42% of problems); `FrontierMath Erdős` (68 Lean conjectures, Comparator-checked, best 3/68).
  - `U-MATH` (MIT, 1,100 university problems; Qwen2.5-Math-7B 53.0 text); `HARDMath` (1,466 applied math, MIT badge).
  - `RLMEval` (`arXiv:2510.25427`, Apache-2.0, 613 theorems from PFR/FLT3/Carleson/FLT/TLB/PNT, Lean 4.7–4.14): DeepSeek-Prover-V2-7B Easy pass@128 gets `22.6% FLT3, 25.0% FLT, 21.8% TLB, 12.1% PNT`.
- **Copyright flags:** Every MAA-derived set (AIME/USAMO/Putnam) carries unresolved MAA copyright regardless of HF license tag; MathArena data (`CC BY-NC-SA 4.0`) and `LeanPhysBench` (`CC BY-NC 4.0`) are non-commercial.
