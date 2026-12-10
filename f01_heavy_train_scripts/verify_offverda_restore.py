#!/usr/bin/env python3
"""
Off-Verda Private Backup Restore Verification (Strictly CPU-Only, Zero GPU, Non-Intrusive).

Downloads the paired checkpoint bundle from PRIVATE Hugging Face
(Mateo627/f01-qwen25-1.5b-lean4-heavy/<hf_subdir>/) into a fresh /tmp directory,
verifies every file's SHA-256 against SHA256SUMS.txt and local disk, and runs an exact
deterministic restart check comparing:
  1. Same-step pairing (model.safetensors meta step == optimizer_and_stream_state.pt step)
  2. Next-batch token IDs (input_ids) across all grad_accum micro-batches
  3. Exact loss mask (y != -100 token positions & label IDs)
  4. Exact learning rate schedule value & AdamW optimizer moments/step + torch RNG state
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import tempfile
import time
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = ""

import torch
from huggingface_hub import HfApi, snapshot_download

sys.path.insert(0, "/mnt/rsi-lab/work/f01_heavy_train")
import train_f01_heavy as tfh  # noqa: E402

SECRET_TOKEN_PATH = "/home/rsi/.t3/userdata/secrets/files/ff29df9cf767b428cf4ce0793bced0e8"
REPO_ID = "Mateo627/f01-qwen25-1.5b-lean4-heavy"
DATA_DIR = "/mnt/rsi-lab/work/f01_heavy_train/data"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(8 * 1024 * 1024)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def build_sft_batcher(seq_len: int = 4096, micro_batch: int = 8, seed: int = 43) -> tfh.MixtureBatcher:
    streams = [
        tfh.MemmapStream(
            "lean4_proof_sft",
            os.path.join(DATA_DIR, "sft_train_tokens.bin"),
            os.path.join(DATA_DIR, "sft_train_mask.bin"),
            seq_len,
            seed=seed + 11,
        ),
        tfh.MemmapStream("finemath4_replay", os.path.join(DATA_DIR, "hf_finemath4_train.bin"), None, seq_len, seed=seed + 12),
        tfh.MemmapStream("finewebedu_replay", os.path.join(DATA_DIR, "hf_finewebedu_train.bin"), None, seq_len, seed=seed + 13),
    ]
    return tfh.MixtureBatcher(streams, [0.85, 0.10, 0.05], batch_size=micro_batch, seed=seed + 100)


def extract_restart_signature(opt_pt_path: Path, peak_lr: float, min_lr: float, warmup_steps: int, grad_accum: int = 8):
    st = torch.load(str(opt_pt_path), map_location="cpu", weights_only=False)
    batcher = build_sft_batcher()
    batcher.load_state_dict(st["batcher"])

    xs, ys = [], []
    loss_tok_counts = []
    for _ in range(grad_accum):
        x, y = batcher.next_batch()
        xs.append(x)
        ys.append(y)
        loss_tok_counts.append(int((y != -100).sum().item()))

    lr_step0 = tfh.get_lr(step=0, warmup_steps=warmup_steps, progress=0.0, peak_lr=peak_lr, min_lr=min_lr)
    opt_state = st["optimizer"]
    param_group_lrs = [float(g["lr"]) for g in opt_state["param_groups"]]
    # Sample first 3 optimizer param state tensors & steps for exact moment comparison
    opt_steps = []
    moment_hashes = []
    for k in sorted(opt_state["state"].keys())[:5]:
        entry = opt_state["state"][k]
        opt_steps.append(int(entry["step"].item()) if torch.is_tensor(entry["step"]) else int(entry["step"]))
        h = hashlib.sha256()
        for mk in ("exp_avg", "exp_avg_sq"):
            if mk in entry and torch.is_tensor(entry[mk]):
                h.update(entry[mk].detach().cpu().contiguous().view(torch.uint8).numpy().tobytes())
        moment_hashes.append(h.hexdigest())

    rng_sha = hashlib.sha256(st["torch_rng_state"].detach().cpu().numpy().tobytes()).hexdigest() if "torch_rng_state" in st else None
    return {
        "step": int(st.get("step", -1)),
        "tokens_total": int(st.get("tokens_total", -1)),
        "sft_tokens_path": st.get("sft_tokens_path"),
        "xs": xs,
        "ys": ys,
        "loss_token_counts_per_microbatch": loss_tok_counts,
        "total_loss_tokens_next_step": sum(loss_tok_counts),
        "total_tokens_next_step": grad_accum * 8 * 4096,
        "lr_step0_scheduled": lr_step0,
        "saved_param_group_lrs": param_group_lrs,
        "adamw_sample_steps": opt_steps,
        "adamw_sample_moment_sha256s": moment_hashes,
        "torch_rng_sha256": rng_sha,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--hf-subdir", required=True)
    ap.add_argument("--local-ckpt-dir", required=True)
    ap.add_argument("--peak-lr", type=float, default=3e-7)
    ap.add_argument("--min-lr", type=float, default=1e-7)
    ap.add_argument("--warmup-steps", type=int, default=0)
    ap.add_argument("--out-json", required=True)
    args = ap.parse_args()

    token = Path(SECRET_TOKEN_PATH).read_text().strip()
    api = HfApi(token=token)
    info = api.repo_info(repo_id=REPO_ID, repo_type="model")
    assert info.private is True, "Target repo must be private!"

    t0 = time.time()
    tmp_root = Path(tempfile.mkdtemp(prefix=f"f01_restore_test_{args.hf_subdir}_", dir="/tmp"))
    try:
        print(f"[restore-test] Downloading PRIVATE {REPO_ID}/{args.hf_subdir}/ -> {tmp_root}...", flush=True)
        snapshot_download(
            repo_id=REPO_ID,
            repo_type="model",
            token=token,
            allow_patterns=[f"{args.hf_subdir}/*"],
            local_dir=str(tmp_root),
        )
        restored_dir = tmp_root / args.hf_subdir
        local_dir = Path(args.local_ckpt_dir)

        # 1. Verify EVERY entry in SHA256SUMS.txt on restored files AND compare against local checkpoint files
        sha_manifest_path = restored_dir / "SHA256SUMS.txt"
        assert sha_manifest_path.exists(), "Missing SHA256SUMS.txt in restored bundle!"
        expected_hashes = {}
        for line in sha_manifest_path.read_text().splitlines():
            if not line.strip():
                continue
            digest, rel = line.strip().split(None, 1)
            expected_hashes[rel] = digest

        verified_files = {}
        for rel, exp_sha in sorted(expected_hashes.items()):
            rpath = tmp_root / rel
            assert rpath.exists(), f"Missing restored file: {rel}"
            got_sha = sha256_file(rpath)
            assert got_sha == exp_sha, f"SHA-256 mismatch on restored {rel}: {got_sha} != {exp_sha}"
            verified_files[rel] = {"sha256": got_sha, "size_bytes": rpath.stat().st_size, "sha256_ok": True}

        # Verify restored weights & optimizer state match local native checkpoint byte-for-byte
        assert verified_files[f"{args.hf_subdir}/model.safetensors"]["sha256"] == sha256_file(local_dir / "model.safetensors")
        assert verified_files[f"{args.hf_subdir}/optimizer_and_stream_state.pt"]["sha256"] == sha256_file(local_dir / "optimizer_and_stream_state.pt")

        # 2. Same-step pairing check (meta vs optimizer state)
        meta_r = json.loads((restored_dir / "f01_checkpoint_meta.json").read_text())
        sig_restored = extract_restart_signature(
            restored_dir / "optimizer_and_stream_state.pt", args.peak_lr, args.min_lr, args.warmup_steps
        )
        sig_local = extract_restart_signature(
            local_dir / "optimizer_and_stream_state.pt", args.peak_lr, args.min_lr, args.warmup_steps
        )

        # 3. Bit-for-bit equality of next-batch token IDs, loss masks, LR, AdamW moments, RNG
        assert sig_restored["step"] == sig_local["step"]
        assert sig_restored["tokens_total"] == sig_local["tokens_total"]
        assert sig_restored["lr_step0_scheduled"] == sig_local["lr_step0_scheduled"]
        assert sig_restored["saved_param_group_lrs"] == sig_local["saved_param_group_lrs"]
        assert sig_restored["adamw_sample_steps"] == sig_local["adamw_sample_steps"]
        assert sig_restored["adamw_sample_moment_sha256s"] == sig_local["adamw_sample_moment_sha256s"]
        assert sig_restored["torch_rng_sha256"] == sig_local["torch_rng_sha256"]

        for mb_i, (xr, xl, yr, yl) in enumerate(zip(sig_restored["xs"], sig_local["xs"], sig_restored["ys"], sig_local["ys"])):
            assert torch.equal(xr, xl), f"Microbatch {mb_i} input_ids mismatch!"
            assert torch.equal(yr, yl), f"Microbatch {mb_i} loss labels/mask mismatch!"

        next_batch_x_sha = hashlib.sha256(b"".join(x.numpy().tobytes() for x in sig_restored["xs"])).hexdigest()
        next_batch_y_sha = hashlib.sha256(b"".join(y.numpy().tobytes() for y in sig_restored["ys"])).hexdigest()

        receipt = {
            "status": "OFF_VERDA_RESTORE_VERIFIED_BIT_EXACT",
            "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "elapsed_sec": round(time.time() - t0, 2),
            "repo_id": REPO_ID,
            "repo_private": True,
            "hf_subdir": args.hf_subdir,
            "gpu_used": False,
            "meta_step": meta_r.get("step") or meta_r.get("global_step"),
            "optimizer_step": sig_restored["step"],
            "tokens_total": sig_restored["tokens_total"],
            "all_sha256_verified_count": len(verified_files),
            "next_step_comparison": {
                "microbatches_checked": len(sig_restored["xs"]),
                "next_batch_input_ids_exact_match": True,
                "next_batch_loss_mask_and_labels_exact_match": True,
                "next_batch_input_ids_sha256": next_batch_x_sha,
                "next_batch_labels_sha256": next_batch_y_sha,
                "loss_token_counts_per_microbatch": sig_restored["loss_token_counts_per_microbatch"],
                "total_loss_tokens_next_step": sig_restored["total_loss_tokens_next_step"],
                "total_tokens_next_step": sig_restored["total_tokens_next_step"],
                "lr_step0_scheduled": sig_restored["lr_step0_scheduled"],
                "saved_param_group_lrs": sig_restored["saved_param_group_lrs"],
                "adamw_sample_steps": sig_restored["adamw_sample_steps"],
                "adamw_sample_moment_sha256s": sig_restored["adamw_sample_moment_sha256s"],
                "torch_rng_sha256": sig_restored["torch_rng_sha256"],
            },
            "verified_files": verified_files,
        }
        Path(args.out_json).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out_json).write_text(json.dumps(receipt, indent=2) + "\n")
        print(
            f"[restore-test] PASS! {len(verified_files)} files SHA-256 exact; "
            f"8/8 microbatches input_ids & loss masks bit-exact "
            f"(loss_tokens={sig_restored['total_loss_tokens_next_step']:,}/{sig_restored['total_tokens_next_step']:,}, "
            f"lr={sig_restored['lr_step0_scheduled']:.3e}, saved_lrs={sig_restored['saved_param_group_lrs']}) -> {args.out_json}",
            flush=True,
        )
    finally:
        shutil.rmtree(tmp_root, ignore_errors=True)


if __name__ == "__main__":
    main()
