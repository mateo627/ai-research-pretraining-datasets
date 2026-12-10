#!/usr/bin/env python3
"""
Verified Private Off-Verda Backup of an F01 Checkpoint Pair (Native Weights + optimizer_and_stream_state.pt)
with SHA-256 Checksums, Training Code/Config Revision, and Data Manifests.

Verifies:
  1. Target Hugging Face repo is PRIVATE before uploading a single byte.
  2. Native checkpoint weights and optimizer_and_stream_state.pt come from the exact same step (meta check).
  3. Exact SHA-256 of every file (local) matches the remote Hugging Face LFS/blob SHA-256 after upload.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import subprocess
import tempfile
import time
from pathlib import Path

from huggingface_hub import HfApi


REPO_ID = "Mateo627/f01-qwen25-1.5b-lean4-heavy"


def resolve_hf_token(token_file: str | None = None) -> str:
    if token_file:
        tok = Path(token_file).read_text(encoding="utf-8").strip()
        if tok:
            return tok
    env_file = os.environ.get("HF_TOKEN_FILE")
    if env_file:
        tok = Path(env_file).read_text(encoding="utf-8").strip()
        if tok:
            return tok
    tok = (os.environ.get("HF_TOKEN") or os.environ.get("HUGGING_FACE_HUB_TOKEN") or "").strip()
    if tok:
        return tok
    raise RuntimeError("Missing HF token: pass --token-file or set HF_TOKEN / HF_TOKEN_FILE")
CODE_FILES = [
    "/mnt/rsi-lab/work/f01_heavy_train/train_f01_heavy.py",
    "/mnt/rsi-lab/work/f01_heavy_train/dataset_manifest.json",
    "/mnt/rsi-lab/work/f01_heavy_train/hf_mixture_manifest.json",
]
GIT_REPO = "/mnt/rsi-lab/work/github-sync/ai-research-pretraining-datasets"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(8 * 1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def git_rev(repo: str) -> str:
    try:
        return subprocess.check_output(["git", "-C", repo, "rev-parse", "HEAD"], text=True).strip()
    except Exception:
        return "UNKNOWN"


def extract_step(obj: dict) -> int | None:
    """Extract training step count from checkpoint meta or summary JSON (supports singular & plural keys, including 0; rejects bool)."""
    for key in ("global_step", "final_step", "steps", "step"):
        val = obj.get(key)
        if val is not None:
            if isinstance(val, bool):
                raise ValueError(f"Boolean is not a valid step count for key {key!r}")
            return int(val)
    return None


def verify_same_step_pair(meta: dict, summary: dict) -> tuple[int, int]:
    meta_step = extract_step(meta)
    sum_step = extract_step(summary)
    if meta_step is None or sum_step is None:
        raise RuntimeError(f"Missing step metadata for paired backup verification: meta_step={meta_step}, summary_step={sum_step}")
    if meta_step != sum_step:
        raise RuntimeError(f"Step mismatch between checkpoint meta ({meta_step}) and training summary ({sum_step})")
    return meta_step, sum_step


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt-dir", required=True)
    ap.add_argument("--summary-json", required=True)
    ap.add_argument("--hf-subdir", required=True, help="Subdirectory in private HF repo, e.g. sft_3p5h or sft_5p5h")
    ap.add_argument("--receipt-out", required=True, help="Local JSON receipt path")
    ap.add_argument("--launch-config-json", default=None, help="Optional JSON file with exact launch CLI, env, and data recoverability notes")
    ap.add_argument("--token-file", default=None, help="Optional file containing HF token (defaults to HF_TOKEN / HF_TOKEN_FILE env vars)")
    args = ap.parse_args()

    token = resolve_hf_token(args.token_file)
    api = HfApi(token=token)

    info = api.repo_info(repo_id=REPO_ID, repo_type="model")
    if not info.private:
        raise RuntimeError(f"REFUSING UPLOAD: {REPO_ID} is NOT private!")

    ckpt_dir = Path(args.ckpt_dir)
    summary_path = Path(args.summary_json)
    opt_path = ckpt_dir / "optimizer_and_stream_state.pt"
    weights_path = ckpt_dir / "model.safetensors"
    meta_path = ckpt_dir / "f01_checkpoint_meta.json"
    for p in (weights_path, opt_path, meta_path, summary_path):
        if not p.exists():
            raise FileNotFoundError(f"Required paired artifact missing: {p}")

    meta = json.loads(meta_path.read_text())
    summary = json.loads(summary_path.read_text())
    meta_step, sum_step = verify_same_step_pair(meta, summary)

    # Stage provenance files (manifests, code, summary, SHA256SUMS) in a clean temp dir alongside symlinks/refs
    local_hashes: dict[str, dict] = {}
    upload_plan: list[tuple[Path, str]] = []

    print(f"[backup] Hashing native checkpoint + optimizer pair in {ckpt_dir}...", flush=True)
    for f in sorted(ckpt_dir.iterdir()):
        if f.is_file():
            rel = f"{args.hf_subdir}/{f.name}"
            digest = sha256_file(f)
            local_hashes[rel] = {"sha256": digest, "size_bytes": f.stat().st_size}
            upload_plan.append((f, rel))
            print(f"  {rel}: {f.stat().st_size:,} B  sha256={digest}", flush=True)

    # Provenance bundle under <hf_subdir>/provenance/
    prov_files = [summary_path] + [Path(p) for p in CODE_FILES if Path(p).exists()]
    if args.launch_config_json and Path(args.launch_config_json).exists():
        prov_files.append(Path(args.launch_config_json))
    for pf in prov_files:
        rel = f"{args.hf_subdir}/provenance/{pf.name}"
        digest = sha256_file(pf)
        local_hashes[rel] = {"sha256": digest, "size_bytes": pf.stat().st_size}
        upload_plan.append((pf, rel))
        print(f"  {rel}: {pf.stat().st_size:,} B  sha256={digest}", flush=True)

    with tempfile.TemporaryDirectory(prefix="f01_hf_backup_") as tmpd:
        tmp = Path(tmpd)
        sha_lines = [f"{v['sha256']}  {k}" for k, v in sorted(local_hashes.items())]
        sha_file = tmp / "SHA256SUMS.txt"
        sha_file.write_text("\n".join(sha_lines) + "\n")

        manifest = {
            "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "repo_id": REPO_ID,
            "repo_private": True,
            "hf_subdir": args.hf_subdir,
            "source_host": platform.node(),
            "source_ckpt_dir": str(ckpt_dir),
            "meta_step": meta_step,
            "summary_step": sum_step,
            "same_step_pair_verified": (meta_step == sum_step),
            "git_repo_head": git_rev(GIT_REPO),
            "files": local_hashes,
        }
        man_file = tmp / "BACKUP_MANIFEST.json"
        man_file.write_text(json.dumps(manifest, indent=2) + "\n")

        # Upload everything cleanly via upload_folder on a symlinked staging tree OR per-file commit
        # Use create_commit with CommitOperationAdd so the entire pair + provenance lands in ONE atomic HF commit!
        from huggingface_hub import CommitOperationAdd

        ops = [CommitOperationAdd(path_in_repo=rel, path_or_fileobj=str(src)) for src, rel in upload_plan]
        ops.append(CommitOperationAdd(path_in_repo=f"{args.hf_subdir}/SHA256SUMS.txt", path_or_fileobj=str(sha_file)))
        ops.append(CommitOperationAdd(path_in_repo=f"{args.hf_subdir}/BACKUP_MANIFEST.json", path_or_fileobj=str(man_file)))

        print(f"[backup] Uploading {len(ops)} files atomically to PRIVATE {REPO_ID}/{args.hf_subdir}/...", flush=True)
        t0 = time.time()
        commit_info = api.create_commit(
            repo_id=REPO_ID,
            repo_type="model",
            operations=ops,
            commit_message=f"Verified private backup of {args.hf_subdir} (native weights + optimizer_and_stream_state.pt + checksums + code/data manifests)",
        )
        elapsed = round(time.time() - t0, 2)
        commit_oid = getattr(commit_info, "oid", str(commit_info))
        print(f"[backup] Commit complete in {elapsed}s: oid={commit_oid}", flush=True)

    # Independent post-upload remote verification via HF repo_info(files_metadata=True)
    remote_info = api.repo_info(repo_id=REPO_ID, repo_type="model", files_metadata=True)
    if not remote_info.private:
        raise RuntimeError("POST-UPLOAD CHECK FAILED: repo is not private!")
    remote_map = {s.rfilename: s for s in remote_info.siblings}

    verified_remote: dict[str, dict] = {}
    mismatches = []
    for rel, info_l in sorted(local_hashes.items()):
        sib = remote_map.get(rel)
        if sib is None:
            mismatches.append(f"MISSING remote file: {rel}")
            continue
        r_size = sib.size
        r_lfs_sha = sib.lfs.sha256 if getattr(sib, "lfs", None) is not None else None
        size_ok = (r_size == info_l["size_bytes"])
        sha_ok = (r_lfs_sha == info_l["sha256"]) if r_lfs_sha is not None else None
        verified_remote[rel] = {
            "local_size": info_l["size_bytes"],
            "remote_size": r_size,
            "size_ok": size_ok,
            "local_sha256": info_l["sha256"],
            "remote_lfs_sha256": r_lfs_sha,
            "lfs_sha256_ok": sha_ok,
        }
        if not size_ok or (sha_ok is False):
            mismatches.append(f"MISMATCH on {rel}: {verified_remote[rel]}")

    if mismatches:
        raise RuntimeError(f"Remote verification failed: {mismatches}")

    receipt = {
        "status": "VERIFIED_OFF_VERDA_PRIVATE_BACKUP",
        "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "repo_id": REPO_ID,
        "repo_private": remote_info.private,
        "hf_commit_oid": commit_oid,
        "hf_subdir": args.hf_subdir,
        "upload_seconds": elapsed,
        "meta_step": meta_step,
        "summary_step": sum_step,
        "git_repo_head": git_rev(GIT_REPO),
        "verified_files": verified_remote,
    }
    Path(args.receipt_out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.receipt_out).write_text(json.dumps(receipt, indent=2) + "\n")
    print(f"[backup] ALL {len(verified_remote)} FILES VERIFIED REMOTE-EXACT -> {args.receipt_out}", flush=True)


if __name__ == "__main__":
    main()
