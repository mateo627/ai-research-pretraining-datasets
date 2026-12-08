# Audit 23 — G2 Controlled Experiment Protocol v16 (Codex `gpt-6.2-astra xhigh`)

- **Date (UTC):** `2026-12-08T23:47:39Z`
- **Auditor:** Codex `gpt-6.2-astra` (`reasoningEffort=xhigh`, `serviceTier=default`)
- **Delegated Thread:** `thread:delegated-task:command%3Amcp%3A72b00f48-5409-43ac-b08c-620b9733977f%3Adelegate-task%3Arsi-audit23-g2-protocol-v16-clearance-codex-astra-1`
- **Audited Protocol:** `reports/G2_CONTROLLED_EXPERIMENT_PROTOCOL.v16.md` (`8aeb002355082d5a8fb78383569de4f729810aa5522846da47bb44e976b3e705`)
- **Executive Verdict:** **`FAIL`** (`11 PASS · 1 FAIL [G2-03]`) — `23/23` artifact pins matched; **`G2-07` PASSED** (2-seed same-theorem independent `0400` snapshot replay, cross-seed digest substitution rejected, 12/12 Batch 10 resume cases rejected); **`G2-11` PASSED** (`ENOSPC` nested `mkdir` rollback left zero entries, retry authenticated 90 specs + 90-row ledger + nested handoff); zero real G2 execution confirmed.

## Single Remaining Blocker Closed in Protocol v17 (`G2-03` only)
- `_assert_safe_synthetic_fixture_path` walked `os.path.abspath(raw_p)` which collapses `..` components before passing original `raw_p` to `os.path.realpath()`, allowing an intervening directory before `..` to bypass the pre-resolution `is_symlink()` check. Rejecting `..` path components strictly before normalization closes the gap.
