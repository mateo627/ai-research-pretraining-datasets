"""
F02-REC Appendix A Per-Attempt JSONL Ledger & Content-Addressed Evidence Store.

Enforces:
  - Immutable content-addressed blob storage (`sha256` hex filename + byte count + media_type)
  - Hash-chained append-only JSONL records (`prev_event_hash`)
  - Exact Appendix A required key groups & explicit `null_reasons` keyed by JSON Pointer
    for EVERY null leaf (and rejects extraneous null_reasons for non-null leaves!)
"""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
from typing import Any, Dict, Set

GENESIS_HASH = "0" * 64
VALID_STATUSES = {
    "ACCEPTED",
    "INVALID_PROOF",
    "TIMEOUT",
    "RESOURCE_LIMIT",
    "INFRA_ERROR",
    "REPLAY_MISMATCH",
    "BUDGET_EXHAUSTED",
    "NOT_RUN_ABORTED",
}
VALID_REPLAY_STATUSES = {"PASS", "INVALID_PROOF", "TIMEOUT", "RESOURCE_LIMIT", "INFRA_ERROR", "SKIPPED"}
VALID_CHECKS = {"PASS", "FAIL", "EXCEPTION", "LIMIT", "NOT_RUN"}

# Appendix A requires nullable fields to be present, with a reason for every null.
# Keep the offline evaluator independent of the documentation and third-party packages.
_ATTEMPT_FIELDS = {
    "identity": frozenset("""
        schema_version event_id prev_event_hash run_id comparison_id attempt_id retry_of try_index
        started_utc ended_utc monotonic_elapsed_ms status reason_code reason_detail terminal
        infrastructure_valid recorder_version checker_version
    """.split()),
    "manifests": frozenset("""
        run_manifest_sha256 evaluator_sha256 sandbox_policy_sha256 rootfs_sha256 lean_version
        lean_commit lean_binary_sha256 checker_sha256 env_tree_sha256 mathlib_commit roster_sha256
        selected_order_sha256 baseline_sha256 exclusions_sha256 overlap_audit_sha256
        train_provenance_sha256
    """.split()),
    "target": frozenset("""
        target_id canonical_decl_fqn canonical_module module_sha256 owner_component_id
        independent_cluster_id challenge_id split display_type_ref canonical_levels canonical_type_ref
        canonical_type_sha256 candidate_type_sha256 eligible baseline_status exclusion_decision_id
    """.split()),
    "model_policy": frozenset("""
        arm parent_sha256 checkpoint_sha256 adapter_sha256 architecture_sha256 R placement cache_mode
        dtype attention_backend tokenizer_sha256 generation_config_sha256 prompt_template_sha256
        sample_policy_id slot_index is_greedy seed_derivation_version seed rng_algorithm rng_state_ref
        batch_schedule_ref temperature top_p top_k max_new_tokens eos_ids pad_id stopping_rules
    """.split()),
    "io": frozenset("""
        prompt_ref prompt_sha256 input_ids_ref input_ids_sha256 attention_mask_ref prompt_tokens
        output_ids_ref output_ids_sha256 raw_text_ref raw_sha256 body_ref proof_body_sha256
        generated_tokens termination duplicate_of parser_policy_sha256 generation_exit generation_ms
    """.split()),
    "accounting": frozenset("""
        accepted double_replay_match scheduled_draw counted_draw model_flops_estimate flop_model_id
        gpu_ms cpu_verify_ms peak_gpu_bytes measured_energy_j measured_cost resource_ledger_ref
    """.split()),
    "replay": frozenset("""
        index executed skip_reason fresh_worker_id fresh_checker_id environment_sha256 options_sha256
        input_sha256 proof_expr_ref proof_expr_sha256 inferred_type_sha256 canonical_type_sha256
        kernel_check defeq_result axiom_check_complete sorted_axioms dependency_closure_sha256
        dependency_policy_result environment_delta_sha256 status reason exit_code signal limit_kind
        wall_ms cpu_ms peak_rss_bytes stdout_ref stderr_ref attestation_ref
    """.split()),
}
_REPLAY_CHECKS = ("kernel_check", "defeq_result", "dependency_policy_result")
_MATCHED_EVIDENCE = ("canonical_type_sha256", "inferred_type_sha256", "proof_expr_sha256", "sorted_axioms")


def _validate_fields(name: str, obj: Any) -> None:
    if not isinstance(obj, dict):
        raise ValueError(f"{name} must be an object")
    diff = _ATTEMPT_FIELDS[name] ^ obj.keys()
    if diff:
        raise ValueError(f"{name} keys mismatch: {diff}")


class ContentAddressedBlobStore:
    def __init__(self, root_dir: str | Path):
        self.root = Path(root_dir)
        self.root.mkdir(parents=True, exist_ok=True)

    def put_bytes(self, data: bytes, media_type: str = "text/plain;charset=utf-8") -> Dict[str, Any]:
        digest = hashlib.sha256(data).hexdigest()
        sub = self.root / digest[:2]
        sub.mkdir(parents=True, exist_ok=True)
        target = sub / digest
        if not target.exists():
            tmp = sub / f".tmp.{digest}.{os.getpid()}"
            with open(tmp, "wb") as f:
                f.write(data)
            os.replace(tmp, target)
        return {"sha256": digest, "bytes": len(data), "media_type": media_type}

    def put_text(self, text: str, media_type: str = "text/plain;charset=utf-8") -> Dict[str, Any]:
        return self.put_bytes(text.encode("utf-8"), media_type=media_type)

    def get_bytes(self, blob_ref: Dict[str, Any]) -> bytes:
        digest = blob_ref["sha256"]
        p = self.root / digest[:2] / digest
        raw = p.read_bytes()
        if hashlib.sha256(raw).hexdigest() != digest or len(raw) != blob_ref["bytes"]:
            raise RuntimeError(f"Blob corruption detected for {digest}")
        return raw


def collect_null_pointers(obj: Any, prefix: str = "") -> Set[str]:
    """Return exact RFC 6901 JSON Pointers for every null leaf outside /null_reasons."""
    nulls: Set[str] = set()
    if isinstance(obj, dict):
        for k, v in obj.items():
            if prefix == "" and k == "null_reasons":
                continue
            ptr = f"{prefix}/{k}"
            if v is None:
                nulls.add(ptr)
            elif isinstance(v, (dict, list)):
                nulls.update(collect_null_pointers(v, ptr))
    elif isinstance(obj, list):
        for idx, v in enumerate(obj):
            ptr = f"{prefix}/{idx}"
            if v is None:
                nulls.add(ptr)
            elif isinstance(v, (dict, list)):
                nulls.update(collect_null_pointers(v, ptr))
    return nulls


def validate_attempt_record(rec: Dict[str, Any]) -> None:
    """Strict structural & null-reason validation matching Appendix A of f02_architecture_and_eval_spec_v01.md."""
    req_top = {"identity", "manifests", "target", "model_policy", "io", "accounting", "replays", "null_reasons"}
    if not isinstance(rec, dict):
        raise ValueError("Attempt must be an object")
    if set(rec.keys()) != req_top:
        raise ValueError(f"Top-level keys mismatch: {set(rec.keys()) ^ req_top}")
    for name in req_top - {"replays", "null_reasons"}:
        _validate_fields(name, rec[name])
    if not isinstance(rec["null_reasons"], dict):
        raise ValueError("null_reasons must be an object")

    ident = rec["identity"]
    if not isinstance(ident["event_id"], str) or not ident["event_id"].strip():
        raise ValueError("Missing or empty event_id")
    if ident.get("schema_version") != "f02-lean-attempt-v1":
        raise ValueError(f"Invalid schema_version: {ident.get('schema_version')}")
    if not isinstance(ident["status"], str) or ident["status"] not in VALID_STATUSES:
        raise ValueError(f"Invalid status: {ident.get('status')}")

    accepted = ident["status"] == "ACCEPTED"
    accounting = rec["accounting"]
    if accounting["accepted"] is not accepted:
        raise ValueError("accounting.accepted must agree with identity.status")
    if accepted:
        if rec["target"]["eligible"] is not True or ident["infrastructure_valid"] is not True:
            raise ValueError("Accepted attempt requires an eligible target and valid infrastructure")
        if accounting["double_replay_match"] is not True:
            raise ValueError("Accepted attempt requires double_replay_match=True")

    replays = rec["replays"]
    if not isinstance(replays, list) or len(replays) != 2:
        raise ValueError("replays must be a list of length 2")
    for idx, rep in enumerate(replays, start=1):
        _validate_fields("replay", rep)
        if type(rep["index"]) is not int or rep["index"] != idx:
            raise ValueError(f"Replay index mismatch: {rep.get('index')} != {idx}")
        if not isinstance(rep["status"], str) or rep["status"] not in VALID_REPLAY_STATUSES:
            raise ValueError(f"Invalid replay status: {rep.get('status')}")
        for ck in _REPLAY_CHECKS:
            if not isinstance(rep[ck], str) or rep[ck] not in VALID_CHECKS:
                raise ValueError(f"Invalid replay {ck}: {rep.get(ck)}")
            if accepted and rep[ck] != "PASS":
                raise ValueError(f"Accepted attempt requires replay {idx} {ck}=PASS")
        if accepted and (rep["executed"] is not True or rep["status"] != "PASS"
                         or rep["axiom_check_complete"] is not True):
            raise ValueError(f"Accepted attempt requires completed, passing replay {idx}")

    if accepted:
        # Mirror verify_double_fresh_replay even when reloading a saved ledger.
        first, second = replays
        for key in _MATCHED_EVIDENCE:
            if first[key] is None or first[key] != second[key]:
                raise ValueError(f"Missing or mismatched replay evidence: {key}")

    # Enforce exact null_reasons correspondence
    actual_nulls = collect_null_pointers(rec)
    declared_nulls = set(rec["null_reasons"].keys())
    if actual_nulls != declared_nulls:
        missing = sorted(actual_nulls - declared_nulls)
        extra = sorted(declared_nulls - actual_nulls)
        raise ValueError(f"null_reasons mismatch: missing={missing[:5]}, extra={extra[:5]}")
    for ptr, reason in rec["null_reasons"].items():
        if not isinstance(reason, str) or not reason.strip():
            raise ValueError(f"Empty null_reason for {ptr}")


class AppendOnlyAttemptLedger:
    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._last_hash = GENESIS_HASH
        self._seen_keys: Set[tuple] = set()
        if self.path.exists():
            with open(self.path, "rb") as f:
                for raw in f:
                    if not raw.strip():
                        continue
                    if not raw.endswith(b"\n"):
                        raise RuntimeError("Truncated/unterminated JSONL line in ledger!")
                    rec = json.loads(raw.decode("utf-8"))
                    validate_attempt_record(rec)
                    if rec["identity"]["prev_event_hash"] != self._last_hash:
                        raise RuntimeError("Ledger hash chain broken on reload!")
                    key = self._record_key(rec)
                    if key in self._seen_keys:
                        raise RuntimeError(f"Duplicate ledger key on reload: {key}")
                    # Hash exact line bytes INCLUDING trailing LF per Appendix A!
                    self._last_hash = hashlib.sha256(raw).hexdigest()
                    self._seen_keys.add(key)

    @staticmethod
    def _record_key(rec: Dict[str, Any]) -> tuple:
        return (
            rec["identity"]["run_id"],
            rec["target"]["target_id"],
            rec["model_policy"]["arm"],
            rec["model_policy"]["R"],
            rec["model_policy"]["sample_policy_id"],
            rec["model_policy"]["slot_index"],
            rec["identity"]["try_index"],
        )

    @property
    def last_hash(self) -> str:
        return self._last_hash

    def append(self, rec: Dict[str, Any]) -> str:
        rec["identity"]["prev_event_hash"] = self._last_hash
        validate_attempt_record(rec)
        key = self._record_key(rec)
        if key in self._seen_keys:
            raise ValueError(f"Duplicate attempt ledger key: {key}")
        line_bytes = json.dumps(rec, sort_keys=True, separators=(",", ":")).encode("utf-8") + b"\n"
        ev_hash = hashlib.sha256(line_bytes).hexdigest()
        with open(self.path, "ab") as f:
            f.write(line_bytes)
            f.flush()
            os.fsync(f.fileno())
        self._last_hash = ev_hash
        self._seen_keys.add(key)
        return ev_hash
