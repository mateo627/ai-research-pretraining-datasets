# Audit 24 — G2 Controlled Experiment Protocol v17 CLEARANCE (`12/12 PASS`)

- **Date (UTC):** `2026-12-08T23:51:31Z`
- **Auditor:** Codex `gpt-6.2-astra` (`reasoningEffort=xhigh`, `serviceTier=default`)
- **Delegated Thread:** `thread:delegated-task:command%3Amcp%3A5f133111-af4d-4d9b-b087-24bf0bec8cf9%3Adelegate-task%3Arsi-audit24-g2-protocol-v17-clearance-codex-astra-1`
- **Audited Protocol:** `reports/G2_CONTROLLED_EXPERIMENT_PROTOCOL.v17.md` (`3797ca91730488ef4f681ea577320e77c9b9780e6916cf2930987907e39cb9a4`)
- **Executive Verdict:** **`CLEARANCE` (`12 / 12 PASS`)**
- **Cryptographic Pinning:** **`23 / 23` matched** (19 v11 carry-forward artifacts + Audit-23 Batch 10 producer + 3 v17 artifacts).
- **Zero Real G2 Execution Confirmed:** Zero real G2 harvests, training runs, Batch 10 comparator runs, or protected `DM-C04 v2` evaluations were executed.

## Twelve-Gate Scoreboard (`12 / 12 PASS`)

| Gate | Description | Verdict |
|---|---|---|
| `G2-01` | Statement separation | **PASS** |
| `G2-02` | Worker isolation and encoder parity | **PASS** |
| `G2-03` | Post-freeze release and fixture isolation | **PASS** |
| `G2-04` | Stripped Lean verifier | **PASS** |
| `G2-05` | FP8 initialization and reload | **PASS** |
| `G2-06` | Blind trace provenance | **PASS** |
| `G2-07` | EV3 replay and Batch 10 eligibility | **PASS** |
| `G2-08` | EV2 graph and scoring | **PASS** |
| `G2-09` | Statistical decisions | **PASS** |
| `G2-10` | Historical G1 identity | **PASS** |
| `G2-11` | EV3 receipt and attempt costs | **PASS** |
| `G2-12` | Claim scope | **PASS** |

## Verification Summary
- **`G2-03`:** Raw and converted `..` component checks precede `abspath()`, ancestor `is_symlink()` walk, and `realpath()` with zero calls to all three on `..` inputs (both `/` and `\`). Synthetic CLI rejected `..` output path; clean path accepted.
- **`G2-07` & `G2-11`:** Exact diff vs SHA-verified v16 was 1 hunk (+6/-1 lines) inside `_assert_safe_synthetic_fixture_path`. Two distinct synthetic bundles for the same theorem independently replayed; injected `ENOSPC` left panel directory empty and retry authenticated the 90-attempt ledger and nested handoff.
- **Execution Gate:** Mode B execution requires explicit written Director sign-off (`--director-authorized`) plus B200 Linux path binding (`/mnt/e`, `/mnt/f`, `/home/researcher`, `/opt/research_cache/oai_kernel_v4341`). Mode A additionally requires an independently executed terminal Batch 10 summary JSON.
