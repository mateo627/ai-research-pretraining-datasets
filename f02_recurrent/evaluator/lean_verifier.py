"""
F02-REC Section 6 Hardened Lean 4.34.1 Kernel Verifier (§6.3 & §6.4).

Key security & soundness guarantees:
  - Executes pinned absolute Lean 4.34.1 binary with deterministic offline LEAN_PATH
    (NO `lake env`, NO network, NO inherited host environment variables or secrets).
  - Enforces strict POSIX rlimits (RLIMIT_CPU, RLIMIT_AS, RLIMIT_FSIZE, RLIMIT_CORE,
    RLIMIT_NOFILE) and reaps the full process group (`os.killpg`) on timeout.
  - Candidate theorem is elaborated BEFORE the canonical reference definition so the
    candidate cannot inspect or reference the canonical checker definition.
  - Trusted Lean 4.34.1 kernel adjudicator checks:
      1. Zero metavariables in type and proof value
      2. `Lean.Kernel.isDefEq env {} candidateType canonicalType == .ok true`
      3. `Lean.collectAxioms` strictly subset of {propext, Classical.choice, Quot.sound}
      4. Zero OAI.* / ComparatorChallenges.* / sorryAx dependencies
      5. Nonce-authenticated structured JSON receipt (immune to candidate stdout spoofing)
  - Double-fresh replay: executes TWO independently launched sterile worker processes
    with disjoint temp roots and requires matching canonical type, inferred type,
    proof fingerprint, and axiom set (`REPLAY_MISMATCH` on any divergence).
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import resource
import secrets
import signal
import subprocess
import tempfile
import time
import uuid
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

from .manifest import PINNED_LEAN_BIN, PINNED_OAI_CACHE, build_offline_lean_path

ALLOWED_AXIOMS: Set[str] = {"propext", "Classical.choice", "Quot.sound"}

# Strict syntax / command / extension policy (early screen + kernel enforcement)
FORBIDDEN_TOKEN_RE = re.compile(
    r"\b(?:sorry|admit|sorryAx|native_decide|axiom|unsafe|implemented_by|extern|opaque|csimp)\b"
    r"|(?:\blocal\s+instance\b)"
    r"|(?:\bset_option\b)"
    r"|(?:\bimport\s+)"
    r"|(?:#eval\b|#check\b|#print\b|#reduce\b)"
    r"|(?:\b(?:macro|macro_rules|syntax|elab|elab_rules|declare_syntax_cat|initialize|builtin_initialize)\b)"
)

TOP_LEVEL_CMD_RE = re.compile(
    r"^(?:theorem|lemma|def|abbrev|structure|class|inductive|instance|example|axiom|opaque|import|open|namespace|section|end|variable|universe|attribute|set_option|#)\b"
)


@dataclass
class ReplayReceipt:
    index: int
    executed: bool
    skip_reason: Optional[str]
    fresh_worker_id: Optional[str]
    fresh_checker_id: Optional[str]
    environment_sha256: Optional[str]
    options_sha256: Optional[str]
    input_sha256: Optional[str]
    proof_expr_sha256: Optional[str]
    inferred_type_sha256: Optional[str]
    canonical_type_sha256: Optional[str]
    kernel_check: str          # PASS | FAIL | EXCEPTION | LIMIT | NOT_RUN
    defeq_result: str          # PASS | FAIL | EXCEPTION | LIMIT | NOT_RUN
    axiom_check_complete: bool
    sorted_axioms: Optional[List[str]]
    dependency_policy_result: str  # PASS | FAIL | EXCEPTION | LIMIT | NOT_RUN
    status: str                # PASS | INVALID_PROOF | TIMEOUT | RESOURCE_LIMIT | INFRA_ERROR | SKIPPED
    reason: Optional[str]
    exit_code: Optional[int]
    signal_num: Optional[int]
    limit_kind: Optional[str]
    wall_ms: Optional[float]
    stdout_text: str = ""
    stderr_text: str = ""


def screen_candidate_body(raw_body: str) -> Tuple[bool, str, str]:
    """
    Validate raw candidate body WITHOUT repairing/truncating arbitrary extra declarations.
    Strips only trailing whitespace / CRLF normalization; rejects empty body, forbidden
    tokens, or extra unindented top-level commands.
    Returns (ok, reason_code, indented_tactic_body).
    """
    norm = raw_body.replace("\r\n", "\n").replace("\r", "\n")
    if not norm.strip():
        return False, "EMPTY_BODY", ""
    if FORBIDDEN_TOKEN_RE.search(norm):
        return False, "FORBIDDEN_SYNTAX_OR_COMMAND", ""

    lines = norm.splitlines()
    # Reject any top-level command declaration injected inside candidate body
    for ln in lines:
        s = ln.strip()
        if not s or s.startswith("--"):
            continue
        if not ln[0].isspace() and TOP_LEVEL_CMD_RE.match(s):
            return False, "UNCONSUMED_TOP_LEVEL_COMMAND", ""

    # Indent uniformly by 2 spaces inside `theorem ... := by\n`
    indented = "\n".join(("  " + ln) if ln.strip() else "" for ln in lines)
    return True, "OK", indented


def _make_rlimit_preexec(cpu_soft: int, cpu_hard: int, mem_bytes: int, fsize_bytes: int, nofile: int):
    def _preexec():
        os.setsid()
        resource.setrlimit(resource.RLIMIT_CPU, (cpu_soft, cpu_hard))
        resource.setrlimit(resource.RLIMIT_AS, (mem_bytes, mem_bytes))
        resource.setrlimit(resource.RLIMIT_FSIZE, (fsize_bytes, fsize_bytes))
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
        resource.setrlimit(resource.RLIMIT_NOFILE, (nofile, nofile))
    return _preexec


def _build_trusted_driver_source(
    canonical_type_str: str,
    candidate_type_str: str,
    indented_body: str,
    nonce: str,
    max_heartbeats: int = 100000,
    extra_preamble: str = "",
) -> str:
    """
    Candidate theorem is elaborated BEFORE `f02_canonical_prop` exists in the environment!
    Nonce-tagged structured receipt cannot be forged by candidate tactics.
    """
    return (
        "import Mathlib\n"
        "import Lean\n"
        f"{extra_preamble}\n"
        f"set_option maxHeartbeats {max_heartbeats}\n"
        "set_option autoImplicit false\n\n"
        f"theorem f02_candidate_thm : {candidate_type_str} := by\n"
        f"{indented_body}\n\n"
        f"private def f02_canonical_prop : Prop := ({canonical_type_str})\n\n"
        "open Lean in\n"
        "#eval show MetaM Unit from do\n"
        "  let env ← getEnv\n"
        "  let some (.thmInfo tInfo) := env.find? ``f02_candidate_thm\n"
        "    | throwError \"F02_ERR:MISSING_CANDIDATE_THM\"\n"
        "  let some (.defnInfo rInfo) := env.find? ``f02_canonical_prop\n"
        "    | throwError \"F02_ERR:MISSING_CANONICAL_PROP\"\n"
        "  if tInfo.type.hasMVar || tInfo.value.hasMVar then\n"
        "    throwError \"F02_ERR:HAS_MVAR\"\n"
        "  let defeqOk ← match Kernel.isDefEq env {} tInfo.type rInfo.value with\n"
        "    | .ok b => pure b\n"
        "    | .error _ => pure false\n"
        "  let axs ← collectAxioms ``f02_candidate_thm\n"
        "  let axList := (axs.toList.map (·.toString)).mergeSort (· < ·)\n"
        "  let axArr := Json.arr (axList.toArray.map Json.str)\n"
        "  let usedConsts := tInfo.value.getUsedConstants.toList.map (·.toString)\n"
        "  let badDep := usedConsts.any (fun c => c.startsWith \"OAI.\" || c.startsWith \"ComparatorChallenges.\" || c == \"sorryAx\" || c == \"f02_canonical_prop\")\n"
        "  let payload := Json.mkObj [\n"
        "    (\"defeq\", Json.bool defeqOk),\n"
        "    (\"bad_dep\", Json.bool badDep),\n"
        "    (\"axioms\", axArr),\n"
        "    (\"cand_type\", Json.str (toString tInfo.type)),\n"
        "    (\"canon_type\", Json.str (toString rInfo.value)),\n"
        "    (\"proof_expr\", Json.str (toString tInfo.value))\n"
        "  ]\n"
        f"  IO.println (\"F02_RECEIPT_{nonce}:\" ++ payload.compress)\n"
    )


def run_single_isolated_replay(
    replay_index: int,
    canonical_type_str: str,
    candidate_type_str: str,
    raw_body: str,
    lean_bin: str = PINNED_LEAN_BIN,
    lean_path: Optional[str] = None,
    env_sha256: Optional[str] = None,
    max_heartbeats: int = 100000,
    wall_timeout_sec: float = 35.0,
    cpu_soft_sec: int = 30,
    cpu_hard_sec: int = 32,
    mem_limit_bytes: int = 24 * 1024 * 1024 * 1024,  # Mathlib .olean mmap virtual address space (~12-16 GiB VA, ~1.5 GiB RSS)
    fsize_limit_bytes: int = 16 * 1024 * 1024,
    nofile_limit: int = 4096,  # Mathlib parallel .olean import requires >64 FDs
    extra_preamble: str = "",
) -> ReplayReceipt:
    worker_id = f"f02-lean-worker-{replay_index}-{uuid.uuid4().hex[:12]}"
    checker_id = f"f02-lean-kernel-v1-{replay_index}"
    options_payload = json.dumps(
        {"maxHeartbeats": max_heartbeats, "autoImplicit": False, "wall_timeout_sec": wall_timeout_sec, "cpu_soft": cpu_soft_sec},
        sort_keys=True,
    ).encode("utf-8")
    options_sha = hashlib.sha256(options_payload).hexdigest()
    input_sha = hashlib.sha256(raw_body.encode("utf-8")).hexdigest()

    ok_screen, reason_screen, indented = screen_candidate_body(raw_body)
    if not ok_screen:
        return ReplayReceipt(
            index=replay_index, executed=False, skip_reason=reason_screen,
            fresh_worker_id=worker_id, fresh_checker_id=checker_id,
            environment_sha256=env_sha256, options_sha256=options_sha, input_sha256=input_sha,
            proof_expr_sha256=None, inferred_type_sha256=None, canonical_type_sha256=None,
            kernel_check="NOT_RUN", defeq_result="NOT_RUN", axiom_check_complete=False,
            sorted_axioms=None, dependency_policy_result="FAIL",
            status="INVALID_PROOF", reason=reason_screen,
            exit_code=None, signal_num=None, limit_kind=None, wall_ms=0.0,
        )

    lp = lean_path if lean_path is not None else build_offline_lean_path(PINNED_OAI_CACHE)
    if env_sha256 is None:
        env_sha256 = hashlib.sha256(f"{lean_bin}|{lp}".encode("utf-8")).hexdigest()

    nonce = secrets.token_hex(16)
    driver_src = _build_trusted_driver_source(
        canonical_type_str=canonical_type_str,
        candidate_type_str=candidate_type_str,
        indented_body=indented,
        nonce=nonce,
        max_heartbeats=max_heartbeats,
        extra_preamble=extra_preamble,
    )

    t0 = time.monotonic()
    with tempfile.TemporaryDirectory(prefix=f"f02_replay{replay_index}_") as td:
        lean_file = os.path.join(td, "f02_check.lean")
        with open(lean_file, "w", encoding="utf-8") as f:
            f.write(driver_src)

        # Completely clean sterile environment: ZERO host env vars or secrets inherited!
        sterile_env = {
            "PATH": "/usr/bin:/bin",
            "LEAN_PATH": lp,
            "HOME": td,
            "TMPDIR": td,
            "LC_ALL": "C.UTF-8",
            "LANG": "C.UTF-8",
        }
        proc = subprocess.Popen(
            [lean_bin, lean_file],
            cwd=td,
            env=sterile_env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            close_fds=True,
            preexec_fn=_make_rlimit_preexec(cpu_soft_sec, cpu_hard_sec, mem_limit_bytes, fsize_limit_bytes, nofile_limit),
        )
        try:
            stdout, stderr = proc.communicate(timeout=wall_timeout_sec)
            wall_ms = (time.monotonic() - t0) * 1000.0
            rc = proc.returncode
        except subprocess.TimeoutExpired:
            try:
                os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
            except ProcessLookupError:
                pass
            stdout, stderr = proc.communicate()
            wall_ms = (time.monotonic() - t0) * 1000.0
            return ReplayReceipt(
                index=replay_index, executed=True, skip_reason=None,
                fresh_worker_id=worker_id, fresh_checker_id=checker_id,
                environment_sha256=env_sha256, options_sha256=options_sha, input_sha256=input_sha,
                proof_expr_sha256=None, inferred_type_sha256=None, canonical_type_sha256=None,
                kernel_check="LIMIT", defeq_result="NOT_RUN", axiom_check_complete=False,
                sorted_axioms=None, dependency_policy_result="NOT_RUN",
                status="TIMEOUT", reason="WALL_TIMEOUT_EXCEEDED",
                exit_code=None, signal_num=int(signal.SIGKILL), limit_kind="WALL", wall_ms=round(wall_ms, 2),
                stdout_text=stdout[:4096], stderr_text=stderr[:4096],
            )

    sig_num = -rc if rc < 0 else None
    combined = stdout + "\n" + stderr

    # Classify resource/heartbeat timeouts explicitly
    if sig_num == int(signal.SIGXCPU):
        return ReplayReceipt(
            index=replay_index, executed=True, skip_reason=None,
            fresh_worker_id=worker_id, fresh_checker_id=checker_id,
            environment_sha256=env_sha256, options_sha256=options_sha, input_sha256=input_sha,
            proof_expr_sha256=None, inferred_type_sha256=None, canonical_type_sha256=None,
            kernel_check="LIMIT", defeq_result="NOT_RUN", axiom_check_complete=False,
            sorted_axioms=None, dependency_policy_result="NOT_RUN",
            status="TIMEOUT", reason="CPU_RLIMIT_EXCEEDED",
            exit_code=rc, signal_num=sig_num, limit_kind="CPU", wall_ms=round(wall_ms, 2),
            stdout_text=stdout[:4096], stderr_text=stderr[:4096],
        )
    if "(deterministic) timeout" in combined or "maximum number of heartbeats" in combined:
        return ReplayReceipt(
            index=replay_index, executed=True, skip_reason=None,
            fresh_worker_id=worker_id, fresh_checker_id=checker_id,
            environment_sha256=env_sha256, options_sha256=options_sha, input_sha256=input_sha,
            proof_expr_sha256=None, inferred_type_sha256=None, canonical_type_sha256=None,
            kernel_check="LIMIT", defeq_result="NOT_RUN", axiom_check_complete=False,
            sorted_axioms=None, dependency_policy_result="NOT_RUN",
            status="TIMEOUT", reason="HEARTBEAT_LIMIT_EXCEEDED",
            exit_code=rc, signal_num=sig_num, limit_kind="HEARTBEAT", wall_ms=round(wall_ms, 2),
            stdout_text=stdout[:4096], stderr_text=stderr[:4096],
        )

    # Extract nonce-authenticated structured receipt (must appear ONCE, and rc == 0)
    prefix = f"F02_RECEIPT_{nonce}:"
    matches = [ln[len(prefix):] for ln in stdout.splitlines() if ln.startswith(prefix)]

    if rc != 0:
        return ReplayReceipt(
            index=replay_index, executed=True, skip_reason=None,
            fresh_worker_id=worker_id, fresh_checker_id=checker_id,
            environment_sha256=env_sha256, options_sha256=options_sha, input_sha256=input_sha,
            proof_expr_sha256=None, inferred_type_sha256=None, canonical_type_sha256=None,
            kernel_check="FAIL", defeq_result="NOT_RUN", axiom_check_complete=False,
            sorted_axioms=None, dependency_policy_result="NOT_RUN",
            status="INVALID_PROOF", reason=f"LEAN_ELAB_OR_KERNEL_FAIL_RC_{rc}",
            exit_code=rc, signal_num=sig_num, limit_kind=None, wall_ms=round(wall_ms, 2),
            stdout_text=stdout[:4096], stderr_text=stderr[:4096],
        )

    if len(matches) != 1:
        return ReplayReceipt(
            index=replay_index, executed=True, skip_reason=None,
            fresh_worker_id=worker_id, fresh_checker_id=checker_id,
            environment_sha256=env_sha256, options_sha256=options_sha, input_sha256=input_sha,
            proof_expr_sha256=None, inferred_type_sha256=None, canonical_type_sha256=None,
            kernel_check="EXCEPTION", defeq_result="NOT_RUN", axiom_check_complete=False,
            sorted_axioms=None, dependency_policy_result="NOT_RUN",
            status="INFRA_ERROR", reason=f"RECEIPT_MARKER_COUNT_{len(matches)}",
            exit_code=rc, signal_num=sig_num, limit_kind=None, wall_ms=round(wall_ms, 2),
            stdout_text=stdout[:4096], stderr_text=stderr[:4096],
        )

    try:
        rec = json.loads(matches[0])
    except Exception as e:
        return ReplayReceipt(
            index=replay_index, executed=True, skip_reason=None,
            fresh_worker_id=worker_id, fresh_checker_id=checker_id,
            environment_sha256=env_sha256, options_sha256=options_sha, input_sha256=input_sha,
            proof_expr_sha256=None, inferred_type_sha256=None, canonical_type_sha256=None,
            kernel_check="EXCEPTION", defeq_result="NOT_RUN", axiom_check_complete=False,
            sorted_axioms=None, dependency_policy_result="NOT_RUN",
            status="INFRA_ERROR", reason=f"RECEIPT_JSON_PARSE_ERR:{e}",
            exit_code=rc, signal_num=sig_num, limit_kind=None, wall_ms=round(wall_ms, 2),
            stdout_text=stdout[:4096], stderr_text=stderr[:4096],
        )

    defeq_ok = bool(rec.get("defeq") is True)
    bad_dep = bool(rec.get("bad_dep") is True)
    axioms = sorted(str(a) for a in rec.get("axioms", []))
    cand_type_sha = hashlib.sha256(str(rec.get("cand_type", "")).encode("utf-8")).hexdigest()
    canon_type_sha = hashlib.sha256(str(rec.get("canon_type", "")).encode("utf-8")).hexdigest()
    proof_expr_sha = hashlib.sha256(str(rec.get("proof_expr", "")).encode("utf-8")).hexdigest()

    bad_axioms = [a for a in axioms if a not in ALLOWED_AXIOMS]
    if not defeq_ok:
        return ReplayReceipt(
            index=replay_index, executed=True, skip_reason=None,
            fresh_worker_id=worker_id, fresh_checker_id=checker_id,
            environment_sha256=env_sha256, options_sha256=options_sha, input_sha256=input_sha,
            proof_expr_sha256=proof_expr_sha, inferred_type_sha256=cand_type_sha, canonical_type_sha256=canon_type_sha,
            kernel_check="PASS", defeq_result="FAIL", axiom_check_complete=True,
            sorted_axioms=axioms, dependency_policy_result="FAIL" if bad_dep else "PASS",
            status="INVALID_PROOF", reason="CANONICAL_TYPE_DEFEQ_MISMATCH",
            exit_code=rc, signal_num=sig_num, limit_kind=None, wall_ms=round(wall_ms, 2),
            stdout_text=stdout[:4096], stderr_text=stderr[:4096],
        )
    if bad_dep or bad_axioms or "sorryAx" in axioms:
        return ReplayReceipt(
            index=replay_index, executed=True, skip_reason=None,
            fresh_worker_id=worker_id, fresh_checker_id=checker_id,
            environment_sha256=env_sha256, options_sha256=options_sha, input_sha256=input_sha,
            proof_expr_sha256=proof_expr_sha, inferred_type_sha256=cand_type_sha, canonical_type_sha256=canon_type_sha,
            kernel_check="PASS", defeq_result="PASS", axiom_check_complete=True,
            sorted_axioms=axioms, dependency_policy_result="FAIL",
            status="INVALID_PROOF", reason=f"FORBIDDEN_AXIOM_OR_DEP:{bad_axioms}",
            exit_code=rc, signal_num=sig_num, limit_kind=None, wall_ms=round(wall_ms, 2),
            stdout_text=stdout[:4096], stderr_text=stderr[:4096],
        )

    return ReplayReceipt(
        index=replay_index, executed=True, skip_reason=None,
        fresh_worker_id=worker_id, fresh_checker_id=checker_id,
        environment_sha256=env_sha256, options_sha256=options_sha, input_sha256=input_sha,
        proof_expr_sha256=proof_expr_sha, inferred_type_sha256=cand_type_sha, canonical_type_sha256=canon_type_sha,
        kernel_check="PASS", defeq_result="PASS", axiom_check_complete=True,
        sorted_axioms=axioms, dependency_policy_result="PASS",
        status="PASS", reason="VERIFIED_CLEAN",
        exit_code=rc, signal_num=sig_num, limit_kind=None, wall_ms=round(wall_ms, 2),
        stdout_text=stdout[:4096], stderr_text=stderr[:4096],
    )


def verify_double_fresh_replay(
    canonical_type_str: str,
    candidate_type_str: str,
    raw_body: str,
    **kwargs: Any,
) -> Tuple[str, str, bool, List[ReplayReceipt]]:
    """
    Execute double-fresh replay per §6.3.
    Returns (coarse_status, reason_code, double_replay_match, [replay1, replay2]).
    """
    r1 = run_single_isolated_replay(1, canonical_type_str, candidate_type_str, raw_body, **kwargs)
    if r1.status != "PASS":
        r2 = ReplayReceipt(
            index=2, executed=False, skip_reason=f"REPLAY1_{r1.status}",
            fresh_worker_id=None, fresh_checker_id=None,
            environment_sha256=r1.environment_sha256, options_sha256=r1.options_sha256, input_sha256=r1.input_sha256,
            proof_expr_sha256=None, inferred_type_sha256=None, canonical_type_sha256=None,
            kernel_check="NOT_RUN", defeq_result="NOT_RUN", axiom_check_complete=False,
            sorted_axioms=None, dependency_policy_result="NOT_RUN",
            status="SKIPPED", reason=f"REPLAY1_{r1.status}",
            exit_code=None, signal_num=None, limit_kind=None, wall_ms=None,
        )
        return r1.status, r1.reason or r1.status, False, [r1, r2]

    r2 = run_single_isolated_replay(2, canonical_type_str, candidate_type_str, raw_body, **kwargs)
    matched = (
        r2.status == "PASS"
        and r1.canonical_type_sha256 == r2.canonical_type_sha256
        and r1.inferred_type_sha256 == r2.inferred_type_sha256
        and r1.proof_expr_sha256 == r2.proof_expr_sha256
        and r1.sorted_axioms == r2.sorted_axioms
    )
    if not matched:
        return "REPLAY_MISMATCH", f"REPLAY2_{r2.status}_OR_DIGEST_DIVERGENCE", False, [r1, r2]
    return "ACCEPTED", "DOUBLE_FRESH_VERIFIED_CLEAN", True, [r1, r2]
