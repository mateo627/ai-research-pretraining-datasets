#!/usr/bin/env python3
"""
Download and tokenize high-quality math & general retention datasets from
DATASET_REGISTRY.json / TRAINING_MIXTURES.json (math_specialized):
  - HuggingFaceTB/finemath (finemath-4plus): ~650M unique tokens
  - HuggingFaceTB/finemath (infiwebmath-4plus): ~350M unique tokens
  - HuggingFaceFW/fineweb-edu (sample/10BT): ~250M unique tokens

Strictly excludes deepmind-formal-papers (DM-C04 frozen boundary) and filters out
any document matching decontamination blocklist tokens.
"""

import hashlib
import json
import os
import re
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from typing import List, Tuple

import numpy as np
import pyarrow.parquet as pq
from huggingface_hub import hf_hub_download
from transformers import AutoTokenizer

MODEL_DIR = "/mnt/rsi-lab/models/Qwen2.5-1.5B"
CACHE_DIR = "/mnt/rsi-lab/cache/hf_pretrain"
OUT_DIR = "/mnt/rsi-lab/work/f01_heavy_train/data"
MANIFEST_PATH = "/mnt/rsi-lab/work/f01_heavy_train/hf_mixture_manifest.json"

# Extra decontamination substring guard against any held-out benchmark leakage
DECONTAM_RE = re.compile(
    r"(?:ComparatorChallenges|deepmind/formal-papers|google-deepmind/formal-papers|"
    r"v952_wave22_b01|dm_c04_v2|AmplitudeDamping\.lean|SymmetricPolar\.lean|MetricEntropyDuality\.lean)",
    re.I,
)

_TOK = None
_EOS = None


def _init_tok(model_dir: str):
    global _TOK, _EOS
    _TOK = AutoTokenizer.from_pretrained(model_dir, use_fast=True)
    _EOS = _TOK.eos_token_id if _TOK.eos_token_id is not None else 151643


def _tokenize_texts(texts: List[str]) -> Tuple[np.ndarray, int, int]:
    global _TOK, _EOS
    out: List[int] = []
    kept = 0
    dropped = 0
    # Batch encode in slices of 512 for Rust fast-tokenizer speed
    clean: List[str] = []
    for t in texts:
        if not t or len(t) < 64:
            continue
        if DECONTAM_RE.search(t):
            dropped += 1
            continue
        clean.append(t)
    kept = len(clean)
    for i in range(0, len(clean), 512):
        enc = _TOK(clean[i : i + 512], add_special_tokens=False)["input_ids"]
        for ids in enc:
            if ids:
                out.extend(ids)
                out.append(_EOS)
    return np.asarray(out, dtype=np.uint32), kept, dropped


def _sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(1 << 20)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def download_shard(args: Tuple[str, str, str]) -> str:
    repo_id, filename, subdir = args
    return hf_hub_download(
        repo_id=repo_id,
        filename=filename,
        repo_type="dataset",
        local_dir=os.path.join(CACHE_DIR, subdir),
    )


def process_dataset(
    name: str,
    local_paths: List[str],
    target_train_tokens: int,
    target_val_tokens: int,
    n_workers: int,
) -> dict:
    t0 = time.time()
    train_chunks: List[np.ndarray] = []
    val_chunks: List[np.ndarray] = []
    train_toks = 0
    val_toks = 0
    total_kept = 0
    total_dropped = 0

    with ProcessPoolExecutor(max_workers=n_workers, initializer=_init_tok, initargs=(MODEL_DIR,)) as ex:
        for p in local_paths:
            if train_toks >= target_train_tokens and val_toks >= target_val_tokens:
                break
            pf = pq.ParquetFile(p)
            for rg_idx in range(pf.num_row_groups):
                if train_toks >= target_train_tokens and val_toks >= target_val_tokens:
                    break
                tbl = pf.read_row_group(rg_idx, columns=["text"])
                col = tbl.column("text").to_pylist()
                if not col:
                    continue
                bsz = max(1, (len(col) + n_workers - 1) // n_workers)
                batches = [col[i : i + bsz] for i in range(0, len(col), bsz)]
                for arr, k, d in ex.map(_tokenize_texts, batches):
                    total_kept += k
                    total_dropped += d
                    if len(arr) == 0:
                        continue
                    if val_toks < target_val_tokens:
                        need = target_val_tokens - val_toks
                        if len(arr) <= need:
                            val_chunks.append(arr)
                            val_toks += len(arr)
                        else:
                            val_chunks.append(arr[:need])
                            val_toks += need
                            rem = arr[need:]
                            if train_toks < target_train_tokens:
                                take = min(len(rem), target_train_tokens - train_toks)
                                train_chunks.append(rem[:take])
                                train_toks += take
                    elif train_toks < target_train_tokens:
                        take = min(len(arr), target_train_tokens - train_toks)
                        train_chunks.append(arr[:take])
                        train_toks += take

    tr_arr = np.concatenate(train_chunks) if train_chunks else np.zeros((0,), dtype=np.uint32)
    va_arr = np.concatenate(val_chunks) if val_chunks else np.zeros((0,), dtype=np.uint32)
    tr_path = os.path.join(OUT_DIR, f"hf_{name}_train.bin")
    va_path = os.path.join(OUT_DIR, f"hf_{name}_val.bin")
    tr_arr.tofile(tr_path)
    va_arr.tofile(va_path)
    dt = time.time() - t0
    print(
        f"  [{name}] train_tokens={len(tr_arr):,}, val_tokens={len(va_arr):,}, "
        f"docs_kept={total_kept:,}, decontam_dropped={total_dropped} ({dt:.1f}s)",
        flush=True,
    )
    return {
        "train_tokens": int(len(tr_arr)),
        "val_tokens": int(len(va_arr)),
        "docs_kept": total_kept,
        "decontam_dropped": total_dropped,
        "elapsed_sec": round(dt, 2),
        "train_path": tr_path,
        "train_sha256": _sha256_file(tr_path),
        "val_path": va_path,
        "val_sha256": _sha256_file(va_path),
    }


def main():
    t0 = time.time()
    os.makedirs(CACHE_DIR, exist_ok=True)
    os.makedirs(OUT_DIR, exist_ok=True)
    n_workers = min(24, os.cpu_count() or 8)

    print("=== DOWNLOADING REGISTERED MATH PRETRAINING SHARDS ===", flush=True)
    dl_jobs = (
        [("HuggingFaceTB/finemath", f"finemath-4plus/train-{i:05d}-of-00064.parquet", "finemath") for i in range(6)]
        + [("HuggingFaceTB/finemath", f"infiwebmath-4plus/train-{i:05d}-of-00032.parquet", "finemath") for i in range(4)]
        + [("HuggingFaceFW/fineweb-edu", "sample/10BT/000_00000.parquet", "fineweb_edu")]
    )
    with ThreadPoolExecutor(max_workers=6) as ex:
        paths = list(ex.map(download_shard, dl_jobs))

    fm4_paths = paths[:6]
    iwm4_paths = paths[6:10]
    fwe_paths = paths[10:11]
    print(f"Downloaded {len(paths)} parquet shards in {time.time()-t0:.1f}s", flush=True)

    print("=== TOKENIZING REGISTERED DATASETS (24 WORKERS) ===", flush=True)
    info_fm4 = process_dataset("finemath4", fm4_paths, target_train_tokens=650_000_000, target_val_tokens=4_000_000, n_workers=n_workers)
    info_iwm4 = process_dataset("infiwebmath4", iwm4_paths, target_train_tokens=350_000_000, target_val_tokens=2_000_000, n_workers=n_workers)
    info_fwe = process_dataset("finewebedu", fwe_paths, target_train_tokens=250_000_000, target_val_tokens=2_000_000, n_workers=n_workers)

    manifest = {
        "schema_version": "f01-hf-registered-mixture-v1",
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "elapsed_sec": round(time.time() - t0, 2),
        "source_registry": "/mnt/rsi-lab/work/github-sync/ai-research-pretraining-datasets/DATASET_REGISTRY.json",
        "excluded_frozen_sources": ["google-deepmind/formal-papers"],
        "datasets": {
            "finemath4": info_fm4,
            "infiwebmath4": info_iwm4,
            "finewebedu": info_fwe,
        },
        "total_hf_train_tokens": info_fm4["train_tokens"] + info_iwm4["train_tokens"] + info_fwe["train_tokens"],
        "total_hf_val_tokens": info_fm4["val_tokens"] + info_iwm4["val_tokens"] + info_fwe["val_tokens"],
    }
    with open(MANIFEST_PATH, "w") as f:
        json.dump(manifest, f, indent=2)
    print(f"=== HF MIXTURE READY: {manifest['total_hf_train_tokens']:,} unique train tokens in {time.time()-t0:.1f}s ===", flush=True)


if __name__ == "__main__":
    main()
