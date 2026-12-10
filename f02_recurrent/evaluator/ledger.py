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
from typing import Any, Dict, List, Set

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
    if set(rec.keys()) != req_top:
        raise ValueError(f"Top-level keys mismatch: {set(rec.keys()) ^ req_top}")

    ident = rec["identity"]
    if ident.get("schema_version") != "f02-lean-attempt-v1":
        raise ValueError(f"Invalid schema_version: {ident.get('schema_version')}")
    if ident.get("status") not in VALID_STATUSES:
        raise ValueError(f"Invalid status: {ident.get('status')}")

    replays = rec["replays"]
    if not isinstance(replays, list) or len(replays) != 2:
        raise ValueError("replays must be a list of length 2")
    for idx, rep in enumerate(replays, start=1):
        if rep.get("index") != idx:
            raise ValueError(f"Replay index mismatch: {rep.get('index')} != {idx}")
        if rep.get("status") not in VALID_REPLAY_STATUSES:
            raise ValueError(f"Invalid replay status: {rep.get('status')}")
        for ck in ("kernel_check", "defeq_result", "dependency_policy_result"):
            if rep.get(ck) not in VALID_CHECKS:
                raise ValueError(f"Invalid replay {ck}: {rep.get(ck)}")

    # Accepted record invariant: BOTH replays must have executed and PASSed!
    if rec["accounting"]["accepted"]:
        if ident["status"] != "ACCEPTED" or not rec["accounting"]["double_replay_match"]:
            raise ValueError("Accepted record must have status=ACCEPTED and double_replay_match=True")
        for rep in replays:
            if not (rep["executed"] and rep["status"] == "PASS" and rep["kernel_check"] == "PASS" and rep["defeq_result"] == "PASS" and rep["axiom_check_complete"]):
                raise ValueError("Accepted record requires both replays executed with PASS kernel/defeq/axiom checks")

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
                    if rec["identity"]["prev_event_hash"] != self._last_hash:
                        raise RuntimeError("Ledger hash chain broken on reload!")
                    validate_attempt_record(rec)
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
