#!/usr/bin/env python3
"""Upload F01-QWEN15B-LEAN4-HEAVY checkpoints to private HF repo Mateo627/f01-qwen25-1.5b-lean4-heavy."""
import argparse
import os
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--folder", required=True, help="Local checkpoint directory to upload")
    ap.add_argument("--path-in-repo", default="", help="Target subfolder in repo (empty = repo root)")
    ap.add_argument("--message", required=True, help="Commit message")
    ap.add_argument("--token-file", default=None, help="Optional file containing HF token (defaults to HF_TOKEN / HF_TOKEN_FILE env vars)")
    args = ap.parse_args()

    tok = resolve_hf_token(args.token_file)

    api = HfApi(token=tok)
    info = api.repo_info(repo_id=REPO_ID, repo_type="model")
    if info.private is not True:
        raise RuntimeError(f"REFUSING UPLOAD: repo {REPO_ID} is NOT private!")

    t0 = time.time()
    print(f"Uploading {args.folder} -> hf://{REPO_ID}/{args.path_in_repo or '(root)'} (PRIVATE=True)...", flush=True)
    res = api.upload_folder(
        folder_path=args.folder,
        repo_id=REPO_ID,
        repo_type="model",
        path_in_repo=args.path_in_repo if args.path_in_repo else None,
        ignore_patterns=["optimizer_and_stream_state.pt"],
        commit_message=args.message,
    )
    print(f"UPLOAD COMPLETE in {time.time()-t0:.1f}s -> {res}", flush=True)


if __name__ == "__main__":
    main()
