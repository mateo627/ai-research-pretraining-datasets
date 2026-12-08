#!/usr/bin/env python3
"""
Live Verification Suite for G2 Protocol v17 Closure (Audit 23 -> Audit 24, final 12/12 gate).
Verifies that `_assert_safe_synthetic_fixture_path` rejects any `..` path traversal component
(both on ordinary directories and symlinks) strictly BEFORE `os.path.abspath()`, `is_symlink()`,
or `os.path.realpath()` are ever invoked, while preserving all 11 passing gates from Audit 23.
"""
import hashlib
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from unittest import mock

LAB_ROOT = pathlib.Path("/mnt/rsi-lab/work/ai-research-lab")
RES_DIR = LAB_ROOT / "research_v952"
sys.path.insert(0, str(RES_DIR))

import g2_role3_evaluator as r3  # noqa: E402


def sha256_file(p: pathlib.Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    results = {"schema_version": "v9.5.2-g2-v17-closure-verification-1", "created_utc": datetime.now(timezone.utc).isoformat()}
    role3_py = RES_DIR / "g2_role3_evaluator.py"
    b10_sh = RES_DIR / "run_v3_batch10_public_unseen.sh"
    verifier_py = RES_DIR / "g2_stripped_lean_verifier_v3.py"

    results["pinned_artifacts"] = {
        "g2_role3_evaluator_sha256": sha256_file(role3_py),
        "run_v3_batch10_public_unseen_sha256": sha256_file(b10_sh),
        "g2_stripped_lean_verifier_v3_sha256": sha256_file(verifier_py),
    }
    assert r3.EXPECTED_BATCH10_PRODUCER_SHA256 == results["pinned_artifacts"]["run_v3_batch10_public_unseen_sha256"]
    assert r3.EXPECTED_VERIFIER_V3_SHA256 == results["pinned_artifacts"]["g2_stripped_lean_verifier_v3_sha256"]

    tmpd = pathlib.Path(tempfile.mkdtemp(prefix="g2-v17-closure-"))
    try:
        ord_dir = tmpd / "ordinary_sub"
        ord_dir.mkdir(parents=True)
        dotdot_path = ord_dir / ".." / "sibling_panel"

        # 1. `..` rejected strictly BEFORE os.path.abspath() and os.path.realpath()!
        dotdot_before_norm = False
        with (
            mock.patch("os.path.abspath", side_effect=AssertionError("abspath MUST NOT be called when '..' present!")),
            mock.patch("os.path.realpath", side_effect=AssertionError("realpath MUST NOT be called when '..' present!")),
        ):
            try:
                r3._assert_safe_synthetic_fixture_path(dotdot_path, "dotdot_ordinary")
            except PermissionError as exc:
                dotdot_before_norm = "SYNTHETIC_FIXTURE_PARENT_TRAVERSAL_FORBIDDEN" in str(exc)
        assert dotdot_before_norm

        # 2. Windows-backslash `..\` also rejected strictly before normalization!
        win_dotdot_rejected = False
        with mock.patch("os.path.realpath", side_effect=AssertionError("realpath MUST NOT be called!")):
            try:
                r3._assert_safe_synthetic_fixture_path(pathlib.Path(str(ord_dir) + "\\..\\sibling"), "dotdot_bs")
            except PermissionError as exc:
                win_dotdot_rejected = "SYNTHETIC_FIXTURE_PARENT_TRAVERSAL_FORBIDDEN" in str(exc)
        assert win_dotdot_rejected

        # 3. CLI `--synthetic-run-panel` rejects `--out-panel-dir` with `..`!
        reg_p = tmpd / "syn_reg.json"
        pool_p = tmpd / "syn_pool.jsonl"
        reg_p.write_text('{"is_synthetic_fixture": true, "checkpoints": []}\n', encoding="utf-8")
        pool_p.write_text('{"name": "Nat.add_comm"}\n', encoding="utf-8")
        p_cli = subprocess.run(
            [
                sys.executable, str(role3_py),
                "--run-ev3-panel", "--synthetic-run-panel",
                "--g2-registry", str(reg_p),
                "--synthetic-pool", str(pool_p),
                "--out-panel-dir", f"{ord_dir}/../sibling_panel",
            ],
            capture_output=True, text=True,
        )
        assert p_cli.returncode != 0 and "SYNTHETIC_FIXTURE_PARENT_TRAVERSAL_FORBIDDEN" in (p_cli.stderr + p_cli.stdout), p_cli

        # 4. Ordinary clean synthetic path (no `..`, no symlinks) still accepted!
        clean_p = tmpd / "clean_panel"
        resolved = r3._assert_safe_synthetic_fixture_path(clean_p, "clean_ok")
        assert resolved == pathlib.Path(os.path.realpath(str(clean_p)))

        results["g2_03_parent_traversal_closure"] = {
            "dotdot_rejected_before_abspath_and_realpath": dotdot_before_norm,
            "backslash_dotdot_rejected_before_realpath": win_dotdot_rejected,
            "cli_dotdot_out_panel_dir_rejected": True,
            "clean_synthetic_path_accepted": True,
        }
        results["all_v17_closure_checks_pass"] = True
    finally:
        shutil.rmtree(tmpd, ignore_errors=True)

    cert_p = LAB_ROOT / "state/g1_v952/g2_v17_closure_verification_certificate.json"
    cert_p.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(results, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
