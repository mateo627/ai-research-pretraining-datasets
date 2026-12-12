"""Paired four-choice decisions from one prefill per depth. No sampling or decoding."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import time
from collections import defaultdict
from pathlib import Path
from statistics import mean

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

from . import DepthSchedule, load_f02_checkpoint

LABELS = "ABCD"
DEPTHS = (1, 2, 4)
SCHEMA = "paired-decisions-v1"


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def prepare(tokenizer, prefix, limit):
    """Check the boundary on the actual rendered string, including any whitespace."""
    if not isinstance(prefix, str) or not prefix.strip():
        raise ValueError("Empty decision prefix")
    ids = tokenizer.encode(prefix, add_special_tokens=False)
    if not 0 < len(ids) <= limit:
        raise ValueError("Prefix is empty or exceeds the context limit")
    labels = []
    for letter in LABELS:
        joined = tokenizer.encode(prefix + letter, add_special_tokens=False)
        if len(joined) != len(ids) + 1 or joined[:-1] != ids:
            raise ValueError(f"{letter} must append exactly one token without changing the prefix")
        labels.append(joined[-1])
    if len(set(labels)) != 4 or set(labels).intersection(tokenizer.all_special_ids):
        raise ValueError("Expected four distinct, non-special answer tokens")
    return ids, labels


@torch.inference_mode()
def decide(model, ids, labels):
    """Use the native R=1 path and verify the actual schedule of each deeper pass."""
    cfg = model.rec_config
    if model.training or model.base_model.training or cfg.adapter_on_first_visit:
        raise ValueError("Expected an eval-mode recurrent model with an unchanged first visit")
    for depth in DEPTHS:
        model.validate_R(depth)
    device = next(model.parameters()).device
    inputs = torch.tensor([ids], device=device)
    kwargs = dict(input_ids=inputs, attention_mask=torch.ones_like(inputs),
                  use_cache=False, return_dict=True, logits_to_keep=1)
    results = {}
    for depth in DEPTHS:
        trace = []
        parent_outputs = []
        # trace_hook on R=1 would disable the very bypass we are testing. Observe
        # the parent return value without running a second query on the item.
        if depth == 1:
            handle = model.base_model.register_forward_hook(
                lambda module, args, out: parent_outputs.append(out))
        else:
            kwargs["trace_hook"] = lambda i, r: trace.append((i, r))
        try:
            if device.type == "cuda":
                torch.cuda.synchronize(device)
            start = time.perf_counter()
            out = model(R=depth, **kwargs)
            if device.type == "cuda":
                torch.cuda.synchronize(device)
            elapsed = time.perf_counter() - start
        finally:
            if depth == 1:
                handle.remove()
        schedule = DepthSchedule(cfg.arm, model.config.num_hidden_layers,
                                 cfg.core_start, cfg.core_end, depth)
        if depth == 1:
            if len(parent_outputs) != 1 or parent_outputs[0] is not out:
                raise RuntimeError("R=1 did not return the native parent output")
        elif trace != schedule.execution_trace():
            raise RuntimeError(f"Wrong layer visit sequence at R={depth}")
        logits = out.logits[0, -1, labels].float().tolist()
        if not all(math.isfinite(x) for x in logits):
            raise ValueError(f"Nonfinite label logits at R={depth}")
        results[str(depth)] = {
            "choice": LABELS[logits.index(max(logits))], "logits": logits,
            "path": "native_parent" if depth == 1 else "verified_recurrence",
            "layer_visits": schedule.total_slots, "forward_seconds": elapsed,
        }
    return results


def indexed(rows, fields):
    items = {}
    for row in rows:
        if not isinstance(row, dict) or set(row) != set(fields):
            raise ValueError(f"Expected only {fields}")
        key = row["id"]
        if not isinstance(key, str) or not key.strip() or key in items:
            raise ValueError("Each row needs a unique non-empty string id")
        items[key] = row
    if not items:
        raise ValueError("Empty panel")
    return items


def run_panel(model, tokenizer, rows):
    rows = indexed(rows, ("id", "prefix"))
    limit = min(2048, model.config.max_position_embeddings)
    # Check every row before spending any model calls. Never drop an arm or item.
    prepared = {k: prepare(tokenizer, row["prefix"], limit) for k, row in rows.items()}
    return [{
        "id": k, "prefix_sha256": sha(rows[k]["prefix"].encode()),
        "input_tokens": len(ids), "label_ids": labels,
        "decisions": decide(model, ids, labels),
    } for k, (ids, labels) in prepared.items()]


def score(report, key_rows):
    """Run separately, after predictions are frozen. Average within families first."""
    if report["schema"] != SCHEMA or report["labels"] != LABELS or report["generated_tokens"] != 0:
        raise ValueError("Unexpected report format")
    predictions = indexed(report["items"], ("id", "prefix_sha256", "input_tokens",
                                            "label_ids", "decisions"))
    keys = indexed(key_rows, ("id", "prefix_sha256", "family", "answer"))
    if predictions.keys() != keys.keys():
        raise ValueError("Prediction and key IDs must match exactly")
    hits = {str(r): defaultdict(list) for r in DEPTHS}
    for item_id, item in predictions.items():
        key = keys[item_id]
        family = key["family"]
        if not isinstance(family, str) or not family.strip() or key["answer"] not in tuple(LABELS):
            raise ValueError(f"Invalid family or answer for {item_id}")
        if key["prefix_sha256"] != item["prefix_sha256"] or set(item["decisions"]) != set(hits):
            raise ValueError(f"Unpaired prefix or depth for {item_id}")
        for depth, result in item["decisions"].items():
            logits = result["logits"]
            path = "native_parent" if depth == "1" else "verified_recurrence"
            if (result["path"] != path or len(logits) != 4 or not all(math.isfinite(x) for x in logits)
                    or result["choice"] != LABELS[logits.index(max(logits))]):
                raise ValueError(f"Invalid decision for {item_id} at R={depth}")
            hits[depth][family].append(result["choice"] == key["answer"])
    accuracy = {r: mean(mean(xs) for xs in groups.values()) for r, groups in hits.items()}
    return {"items": len(keys), "families": len(hits["1"]), "family_accuracy": accuracy,
            "delta_pp_vs_R1": {r: 100 * (accuracy[r] - accuracy["1"]) for r in ("2", "4")}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    predict = sub.add_parser("predict")
    predict.add_argument("--parent-dir", type=Path, required=True)
    predict.add_argument("--f02-ckpt-dir", type=Path, required=True)
    predict.add_argument("--panel", type=Path, required=True)
    predict.add_argument("--out", type=Path, required=True)
    predict.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    evaluate = sub.add_parser("score")
    evaluate.add_argument("--predictions", type=Path, required=True)
    evaluate.add_argument("--key", type=Path, required=True)
    args = parser.parse_args()
    if args.action == "score":
        result = score(json.loads(args.predictions.read_bytes()),
                       map(json.loads, args.key.read_bytes().splitlines()))
        print(json.dumps(result, indent=2))
        return

    if args.out.exists():
        raise FileExistsError(args.out)
    panel = args.panel.read_bytes()
    meta_bytes = (args.f02_ckpt_dir / "f02_wrapper_meta.json").read_bytes()
    meta = json.loads(meta_bytes)
    dtype = {"torch.bfloat16": torch.bfloat16, "torch.float32": torch.float32,
             "torch.float16": torch.float16}[meta["parent_dtype"]]
    tokenizer = AutoTokenizer.from_pretrained(args.parent_dir, use_fast=True, local_files_only=True)
    parent = AutoModelForCausalLM.from_pretrained(
        args.parent_dir, dtype=dtype, attn_implementation="sdpa", local_files_only=True)
    parent.requires_grad_(False).eval()
    model = load_f02_checkpoint(parent, str(args.f02_ckpt_dir)).to(args.device).eval()
    report = {
        "schema": SCHEMA, "labels": LABELS, "panel_sha256": sha(panel),
        "parent_sha256": meta["parent_fingerprint_sha256"],
        "wrapper_sha256": meta["wrapper_state_sha256"], "meta_sha256": sha(meta_bytes),
        "tokenizer_sha256": sha(tokenizer.backend_tokenizer.to_str().encode()),
        "device": args.device, "arm": model.rec_config.arm, "generated_tokens": 0,
        "items": run_panel(model, tokenizer, map(json.loads, panel.splitlines())),
    }
    with args.out.open("x", encoding="utf-8") as out:
        json.dump(report, out, indent=2, allow_nan=False)
        out.write("\n")


if __name__ == "__main__":
    main()
