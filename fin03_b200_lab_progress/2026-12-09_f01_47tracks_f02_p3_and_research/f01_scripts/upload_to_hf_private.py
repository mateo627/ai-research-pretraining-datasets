#!/usr/bin/env python3
"""Upload F01-QWEN15B-LEAN4-HEAVY checkpoints to private HF repo Mateo627/f01-qwen25-1.5b-lean4-heavy."""
import argparse
import os
import time
from huggingface_hub import HfApi

TOKEN_FILE = "/home/rsi/.t3/userdata/secrets/files/ff29df9cf767b428cf4ce0793bced0e8"
REPO_ID = "Mateo627/f01-qwen25-1.5b-lean4-heavy"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--folder", required=True, help="Local checkpoint directory to upload")
    ap.add_argument("--path-in-repo", default="", help="Target subfolder in repo (empty = repo root)")
    ap.add_argument("--message", required=True, help="Commit message")
    args = ap.parse_args()

    with open(TOKEN_FILE) as f:
        tok = f.read().strip()

    api = HfApi(token=tok)
    info = api.repo_info(repo_id=REPO_ID, repo_type="model")
    assert info.private is True, f"REFUSING UPLOAD: repo {REPO_ID} is NOT private!"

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
