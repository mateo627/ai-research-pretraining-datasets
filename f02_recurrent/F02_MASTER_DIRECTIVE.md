# F02-REC — Master research directive and experimental protocol v0.1

Date: 2026-12-09
Status: PROPOSED / implementation preparation authorized; GPU execution and confirmation on HOLD.
Repository baseline: 21b0c26d138cd039526dba8fd5fcc85cd454efe2
Director: Mateo Cafferata Pardina

## 1. Mission and hard constraints

Investigate whether recurrent computation can improve formal mathematical proof generation by a compact, autoregressive model initialized from F01, at controlled training and inference budgets. Treat all architecture benefits as hypotheses until measured. Preserve F01's original checkpoint files and results; never modify an active training process.

- One neural model at inference: Qwen2.5-1.5B/F01 (1,543,714,304 reported original parameters, 28 layers), with a declared small parameter delta if adapters/gates are introduced. No G1, external premise retriever, external neural teacher at inference, or G1-derived dependency.
- Lean 4.34.1 is the external proof verifier, not a learned judge. A failed or timed-out proof is not evidence that the theorem is false.
- No autonomous expansion of compute budgets, permissions, tools, network access, or external publication. Do not start GPU work, upload weights, use credentials, or access protected evaluation data without the director's separate authorization and a valid gate decision.
- All work begins in an isolated branch/worktree and output directory. Keep main, F01 jobs, production artifacts, and protected splits unchanged. No destructive actions or automatic merges.
- No claim of sustained recursive self-improvement, general intelligence, or vulnerability discovery. The question is bounded mathematical reasoning and reproducible evaluation.

## 2. T3 Code agent assignments

Gemini 4 Neon — master orchestrator. Own task dependencies, scoped delegation, budget ledger, checkpoints, experiment state and stop conditions. Assign scientific ML work to GPT-6.2 Astra (extra-high) and implementation to Codex; integrate only supported findings. Resolve conflicting proposals through evidence, not agent consensus.

GPT-6.2 Astra (xhigh) — lead ML research AND mathematical/formal verification. Own the architecture specification, recurrence equations, numerical stability, loss and gradient design, test-time compute comparisons, experimental controls, statistical analysis, and review of scientific claims. Verify original papers/code, pinned revisions, licenses and applicability before an implementation proposal is accepted. Use separate fresh sessions for design and independent audit; the audit must inspect evidence rather than endorse its own earlier proposal. If exact model/effort is unavailable, record a blocker; no silent substitution.

Codex — implementation and engineering. Implement approved specifications in isolated worktrees; unit/integration tests, numerical parity, training/evaluation harness, profiling, reproducibility and bug fixes. No new scientific claims or protocol changes without review.

Claude — optional documentation and ordinary supporting engineering only; no core ML, kernel research, recurrent-model design or independent formal audit.

Lean — deterministic verification and exact canonical statement checks. It is not an agent or an inference model.

Mateo — director, approval of compute/resource expenditures, protected-split access, external release and protocol amendments.

Agent assignments are a human-readable T3 Code directive, not a verified native runtime configuration. The orchestrator must confirm available model identifiers and permissions locally before delegation. No agent may claim execution merely because this file exists.

## 3. Parent checkpoint and data provenance

Planned parent: F01-SFT-5.5h, selected before seeing confirmatory outcomes, provided its training completes and hashes/metadata are verified. If absent or invalid, stop and report; do not silently replace it with EI1 or another parent. Keep the Base, CPT-6h, SFT-3.5h, SFT-5.5h, SFT-CTRL and EI1 results independent of this research lane.

Pin full weight and tokenizer hashes, Qwen architecture configuration, source repository revisions, Lean/Mathlib versions and executable/dependency digests, dataset manifests, packed-stream hashes, evaluation roster and code. Record actual environment, CUDA/PyTorch versions and seeds. Verify the F01 parent checkpoint is available locally; GitHub contains reports/code, not proof of availability of the weights.

The existing F01 SFT stream proportions are 85% masked proof SFT, 10% FineMath replay, 5% FineWeb-Edu replay. Reuse only authorized train-only material after rechecking data boundaries. Track actual total, per-stream and supervised tokens. The prior 698,318 pairs include duplicated Mathlib examples; do not label them distinct problems.

## 4. Scope of the architecture

Reference candidates (verify original methods and licenses; do not assume their reported gains transfer):
- UpLoop: https://arxiv.org/abs/2610.25004
- InfiLoop: https://arxiv.org/abs/2610.11570 ; https://github.com/pixeli99/InfiLoop
- STARS: https://proceedings.mlr.press/v306/yang26t.html

Start with a baseline wrapper around F01, then investigate the proposed 12-layer prelude / 4-layer recurrent core / 12-layer coda. The central block is a provisional engineering choice, not an optimum. Distinguish whole-block recurrence from per-layer UpLoop-style recurrence; these are different experiments. STARS is a training-time regularizer, not an inference layer. Do not combine papers' mechanisms without individually testing them.

Required identity: one pass with no recurrent modification reproduces F01 logits within a preregistered numerical tolerance on fixed inputs, including cache/no-cache modes. Preserve token positions, causal attention and generation semantics. Separate cache slots by actual execution depth for the initial implementation; sharing weights does not imply sharing KV states. Defer cache compression/replay until validated.

For the InfiLoop-inspired aggregation reference, test stable FP32 log-domain normalization and exact one-pass bypass. Test equivalence against a direct weighted history on bounded real-valued examples, using explicit initial-state and decay conventions. Convexity/normalization of an aggregator alone is not a convergence or correctness guarantee. Treat spectral/Jacobian diagnostics as approximations; never equate stability with mathematical truth.

## 5. Stage gates

P0 — Integrity (CPU/read-only). Authenticate parent, inputs, train/validation boundaries, versions and existing F01 evaluator. Obtain independent audit of exclusions. Record missing prerequisites. HOLD until complete.

P1 — Architecture parity (small isolated prototype). Test R=1, causal masking, cached versus noncached logits, serialization/reload, finite activations and gradients, deterministic seeded generation, BF16/FP32 agreement against a reference. Write reproducible tests and tolerances before claiming PASS. No live F01 process or weights touched.

P2 — Recurrence feasibility. Fixed development-only targets and matched inference budgets. Screen candidate block placements with R=1/2; extend to R=4 only after parity/stability. Compare unchanged F01, ordinary recurrence, gated local recurrence, and stable aggregation individually. No training or evaluation on protected data.

P3 — Controlled training. Only after director approves measured resource budget. Compare ordinary SFT continuation against each promising recurrent intervention using matched training data, update protocol and measured compute. When matching both training tokens and FLOPs is impossible, report separate token-matched and compute-matched comparisons. Start with frozen base weights and declared trainable adapters/gates; any unfreezing is a separate arm. Record all choices, actual supervised tokens, precision, checkpoint ancestry, failed runs and timeouts. Keep STARS-only and aggregation-only controls before testing their combination.

P4 — Development evaluation. Evaluate each arm at fixed R=1/2/4 and optional R=8/16 only if stable. Compare equal candidate counts AND equal inference budgets, not just equal pass@k. Freeze selection rules and tolerances before running. Record GPU wall time, FLOPs estimates and their assumptions, generation tokens, CPU/Lean verification time, memory, energy and cost if measured. Report paired solved/not-solved outcomes, uncertainty grouped by independent component, gains/losses by target and efficiency. No forced monotonic improvement claim.

P5 — Independent review and confirmation. Freeze architecture, model hash, data, code, thresholds and analysis plan after development selection. Independent Astra xhigh audit in a fresh session. Keep all 23 pristine confirmation components and other protected splits (Train-B, EV3, DM-C04, sealed/public tests, and applicable frozen evaluation material) untouched until separate director authorization and a valid independent gate. Do not use their results to select checkpoints. Existing Path 2 confirmation remains on hold; no F02 gate supersedes it.

P6 — Optional subsequent research. Only after positive controlled results: investigate adaptive halting, depth distillation, additional numerical or training objectives. Separate experiment specifications and approval. No automatic next-generation loop.

## 6. Verification and evaluation prerequisites

Correct the known weaknesses in the archived F01 evaluator before using it to establish F02 claims:
- Validate the elaborated theorem type against the original pinned canonical declaration, including definitional equality where appropriate; a copied SHA-256 field is not a check.
- Authenticate the entire relevant Lean environment and exact roster; require baseline exclusion lists and infrastructure error handling, fail closed on missing/mismatched inputs.
- Exclude the 17 known repeated propositions plus the additional borderline target; this is a minimum, not a theorem-level contamination guarantee. Recheck proposition equivalence against authorized sources. Preserve component ownership and challenge attribution distinctions.
- Restrict generated Lean to an isolated environment with no secrets or network, read-only trusted dependencies, bounded filesystem, CPU/memory/time limits, and no untrusted executable extensions. Reject sorry/admit and disallowed axioms, require exact target and two fresh replays with permitted axioms only (propext, Classical.choice, Quot.sound).
- Retain per-attempt results, canonical target and proof hashes, full failure categories, seeds and proof replay evidence. Distinguish timeout, infrastructure failure, invalid proof and accepted proof.
- Report greedy hit@1 and observed hit@k for the mixed greedy/sampled policy separately from any standard homogeneous-sampling pass@k estimator.
- Candidate transfer suites (development selection only after provenance, licensing, overlap and version audit): miniF2F/FormalMATH, SmallMath, miniCodeProps. No security or general reasoning claims without independent evidence.

## 7. Proposed artifacts and budget

Create, in a new isolated F02 worktree, a versioned experiment registry, architecture specification, numerical reference/tests, training and evaluation configs, append-only per-run ledgers and a reproducibility report. Keep protocol amendments versioned. Do not mark any experiment as passed from a design document or py_compile alone.

A previously discussed 6.5 GPU-hour pilot (0.5h parity, 1h exploration, 2h recurrence pilot, 2h stability/control, 1h evaluation) is a provisional planning ceiling, NOT an authorized allocation or an estimate guaranteed by profiling. Start with CPU-only checks; propose a revised measured budget before any GPU launch. Stop on failed parity, nonfinite values, protected-data exposure, missing artifacts, unexpected writes, or resource-budget exhaustion.

## 8. Orchestrator handoff

Gemini 4 Neon: load this directive, confirm locally available agent/model mappings, and make P0 your first bounded task. Delegate the scientific specification and verification methodology to Astra xhigh; delegate the isolated reference implementation and tests to Codex only after review. Keep separate design/audit sessions and a durable ledger. Report blockers honestly, with exact evidence paths. No GPU launch, confirmation access, model upload, or merge until approved. Do not substitute G1 or add a second neural model.

Current evidence status: protocol versioned only. F02 architecture, implementation, tests, training, inference and all gate outcomes remain unverified/not run.
