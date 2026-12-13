"""Reassemble the inference files from a local split EI3 backup without loading a model."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.run_recur_minif2f import RECEIPT, TRAINING, read_json


def copy_checked(streams, destination, size, sha):
    h = hashlib.sha256()
    count = 0
    with destination.open("xb") as target:
        for stream in streams:
            with stream:
                for block in iter(lambda: stream.read(1024**2), b""):
                    count += len(block)
                    if count > size:
                        raise ValueError(f"Too many bytes for {destination.name}")
                    target.write(block)
                    h.update(block)
    if count != size or h.hexdigest() != sha:
        raise ValueError(f"Size or SHA-256 mismatch for {destination.name}")


def prepare(parts, configs, adapters, out):
    if out.exists():
        raise FileExistsError(f"Choose a fresh output directory: {out}")
    chunks = sorted(parts.glob("*model.safetensors.[0-9][0-9][0-9]"))
    if len(chunks) != 31 or [p.suffix for p in chunks] != [f".{i:03d}" for i in range(1, 32)]:
        raise ValueError("Expected one complete set of 31 EI3 model parts (.001 through .031)")
    files = read_json(RECEIPT)["verified_files"]
    meta = read_json(TRAINING)["checkpoint_meta"]
    prefix = f"f02_rec_adapters/loop_ei3_r32/{TRAINING.parent.name}/checkpoint/"
    out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out.parent) as temp:
        staging = Path(temp) / "checked"
        parent, adapter = staging / "parent", staging / "adapter"
        parent.mkdir(parents=True)
        adapter.mkdir()
        # Read only specific members into fixed destinations. Never extract a whole archive.
        with ZipFile(configs) as archive:
            for name in ("config.json", "generation_config.json", "tokenizer.json", "tokenizer_config.json"):
                info = files["ei3_mega/" + name]
                copy_checked([archive.open("ei3_mega/" + name)], parent / name,
                             info["local_size"], info["local_sha256"])
        with ZipFile(adapters) as archive:
            name = "f02_wrapper_meta.json"
            data = archive.read(prefix + name)
            if json.loads(data) != meta:
                raise ValueError("Wrong Loop-EI3 metadata")
            (adapter / name).write_bytes(data)
            name = "f02_wrapper_state.pt"
            copy_checked([archive.open(prefix + name)], adapter / name,
                         archive.getinfo(prefix + name).file_size, meta["wrapper_state_sha256"])
        info = files["ei3_mega/model.safetensors"]
        copy_checked((p.open("rb") for p in chunks), parent / "model.safetensors",
                     info["local_size"], info["local_sha256"])
        staging.rename(out)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("parts", "configs", "adapters", "out"):
        p.add_argument("--" + name, required=True, type=Path)
    args = p.parse_args()
    prepare(args.parts, args.configs, args.adapters, args.out)
    print(f"Verified EI3 parent and adapter under {args.out}")


if __name__ == "__main__":
    main()
