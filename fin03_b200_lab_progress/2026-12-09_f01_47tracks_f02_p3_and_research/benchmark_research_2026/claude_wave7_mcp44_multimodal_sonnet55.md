# Wave 7 · MCP Claude Proxy #44 (`claude_proxy` / `claude-sonnet-5-5`): Multimodal Coding/Math/UI Tracker Completeness Audit

## Key Findings
- **Epoch AI (102 benchmarks, 14 multimodal):** Furniture Assembly, SpireClimb, VPCT, CadEval (404), plus OSWorld / OSWorld 2.0 tagged Agent.
- **Artificial Analysis:** MMMU-Pro (3,460), VIALS-AA (161), MKA (200), GDP.pdf (100 tasks / 4,592 pages — text via LiteParse, images optional), HLE-Diamond (1,000, 272 images), Code2Video-AA (114 briefs, vision judge).
- **Vals AI:** SWE-bench Multimodal (480 test tasks — Vals runs offline due to PR-number gold-patch leak causing 21–35pt drop: 77.92% → 43.33%!), Vibe Code Bench v1.1.1 (100 specs: 50 public / 50 held out), CUA-bench Work (40 tasks), MMMU Pro archived as saturated (top 90.64%).
- **Architectural Boundary for Text-Only `Qwen2.5-1.5B` / `F01` / `F02-REC`:**
  - **Text-only runnable now:** `OlympiadBench` TO (~3,607, Apache-2.0), `HLE` text-only (2,158, MIT gated, floor at 1.5B), `MathVerse` `testmini_text_only` (788, MIT — shortcut/contamination probe).
  - **Defer to Vision-Encoder (`F03-VL`):** MMMU-Pro (Apache-2.0), MathVista (CC-BY-SA-4.0 share-alike!), MathVerse vision, OlympiadBench MM (Apache-2.0), SWE-bench Multimodal (no license on HF card!), Design2Code (ODC-BY), ScreenSpot-Pro (MIT), OSWorld (Apache-2.0), VIALS-AA, MKA, CUA-bench.
