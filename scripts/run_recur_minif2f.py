"""Run a local, matched EI3 miniF2F evaluation. By default only check input files."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import gc
import hashlib
import json
import os
from pathlib import Path
import sys
import time

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.recur_attempts import PANEL_SIZE, ROOT, SLOTS, read_json, summarize, table

PANEL_SHA = "c22f9f7fbd72fda095c0284a891d97bd97b3e48ed413ac518de7fca49d5fcaa5"
MATHLIB_SHA = "065be85a86482547d3349f913e9aedc228bd81c651937d0a7e0550a112ef94fc"
PARENT_FILES = ("config.json", "generation_config.json", "tokenizer.json",
                "tokenizer_config.json", "model.safetensors")
TRAINING = ROOT / ("f02_rec_summaries/loop_ei3_r32/"
                   "loop_ei3_infiloop_channel_stars_r32_1000s/p3_training_summary.json")
RECEIPT = ROOT / "checkpoints_metadata/ei3_mega_hf_backup_receipt.json"
DEPTHS = (1, 2, 4)
SMOKE_SIZE = 4


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024**2), b""):
            h.update(block)
    return h.hexdigest()


def check_inputs(args, *, smoke=False):
    # Both legacy CPU modules hide CUDA on import. Keep the caller's device selection.
    visible = os.environ.get("CUDA_VISIBLE_DEVICES")
    try:
        from f01_heavy_train_scripts import verify_f01_lean_candidates_cpu as pins
        from f01_heavy_train_scripts import score_f01_extended_wave15_cpu as scorer
    finally:
        if visible is None:
            os.environ.pop("CUDA_VISIBLE_DEVICES", None)
        else:
            os.environ["CUDA_VISIBLE_DEVICES"] = visible

    metadata = read_json(TRAINING)["checkpoint_meta"]
    if read_json(args.adapter / "f02_wrapper_meta.json") != metadata:
        raise ValueError("Wrapper metadata differs from the recorded Loop-EI3 checkpoint")
    expected = {
        args.panel: PANEL_SHA,
        args.adapter / "f02_wrapper_state.pt": metadata["wrapper_state_sha256"],
    }
    if not smoke:
        expected[args.lean_bin] = scorer.PINNED_LEAN_SHA
        expected[args.project / pins.MATHLIB_TUPLE_OLEAN.relative_to(pins.OAI_CACHE_ROOT)] = pins.PINNED_OLEAN_SHA
        expected[args.project / ".lake/packages/mathlib/.lake/build/lib/lean/Mathlib.olean"] = MATHLIB_SHA
    files = read_json(RECEIPT)["verified_files"]
    for name in PARENT_FILES:
        expected[args.parent / name] = files[f"ei3_mega/{name}"]["local_sha256"]
    if len(expected) != (7 if smoke else 10):
        raise ValueError("Expected distinct input files")
    for path, sha in expected.items():
        if digest(path) != sha:
            raise ValueError(f"SHA-256 mismatch for {path}")
    if len({path.name for path in expected}) != len(expected):
        raise ValueError("Use distinct filenames for the pinned inputs")
    return {path.name: sha for path, sha in expected.items()}


def prepare_scorer(args):
    from f01_heavy_train_scripts import score_f01_extended_wave15_cpu as scorer

    scorer.LEAN_BIN = args.lean_bin
    scorer.OAI_CACHE_ROOT = args.project
    scorer._LEAN_ENV = None
    probe = {"id": "probe", "prefix": "import Mathlib\ntheorem recur_probe : True := by",
             "candidates": ["  trivial"]}
    if not scorer._verify_lean_item((probe, args.timeout))["solved"]:
        raise RuntimeError(f"Lean/Mathlib failed the trivial proof check with a {args.timeout}s timeout. "
                           "Check the package paths and memory pressure before scoring.")
    return scorer


def generate_arms(items, generate, output, policy, *, smoke=False):
    """Persist first, then advance depth only after complete, exact R=1 parity."""
    targets = [row["id"] for row in items]
    n = SMOKE_SIZE if smoke else PANEL_SIZE
    if len(targets) != n or len(set(targets)) != n:
        raise ValueError(f"Expected {n} distinct test IDs")
    expected = {(t, s) for t in targets for s in range(1, SLOTS + 1)}
    dumps = {}
    for depth in (None, *DEPTHS):
        name = "flat" if depth is None else f"R{depth}"
        tokens = {}

        def observe(target, slot, ids):
            key = target, slot
            if key in tokens or not ids:
                raise ValueError(f"Duplicate or empty token record for {key}")
            tokens[key] = ids

        start = time.perf_counter()
        bodies = generate(depth, observe)
        elapsed = time.perf_counter() - start
        if (tokens.keys() != expected or len(bodies) != len(items)
                or any(len(row) != SLOTS for row in bodies)):
            raise ValueError(f"Incomplete {name} generation")
        path = output / f"{name}.jsonl"
        with path.open("x", encoding="utf-8") as f:
            for item, proofs in zip(items, bodies, strict=True):
                key = item["id"]
                record = {"id": key, "prefix": item["prefix"], "candidates": proofs,
                          "token_ids": [tokens[key, s] for s in range(1, SLOTS + 1)]}
                f.write(json.dumps(record, ensure_ascii=False) + "\n")
        dumps[name] = {"n": len(items), "k": SLOTS, "sha256": digest(path),
                       "generate_sec": elapsed, "sampling_policy": policy,
                       "generated_tokens": sum(map(len, tokens.values()))}
        if depth == 1 and dumps[name]["sha256"] != dumps["flat"]["sha256"]:
            raise RuntimeError("R=1 differs from flat EI3. Inspect flat.jsonl and R1.jsonl")
        if depth is None:
            flat_tokens = tokens
        else:
            dumps[name]["identical_to_flat"] = sum(ids == flat_tokens[k] for k, ids in tokens.items())
        print(f"{name} generated in {elapsed:.1f}s", flush=True)
    return dumps


def run(args, fingerprints, *, smoke=False):
    if not smoke:
        scorer = prepare_scorer(args)
    import torch
    import transformers
    from f01_heavy_train_scripts import dump_f01_extended_wave15_gpu as wave
    from f01_heavy_train_scripts import lean_sampling as sampling
    from f02_recurrent import load_f02_checkpoint

    items = wave.load_minif2f_v2s_test(args.panel)
    if smoke:
        items = items[:SMOKE_SIZE]
    prompts = [item["prompt"] for item in items]
    targets = [item["id"] for item in items]
    policy = sampling.policy(SLOTS, args.batch_size, 1024, 224, args.seed)
    device = torch.device(args.device)
    if device.type == "cuda" and not (torch.cuda.is_available() and torch.cuda.is_bf16_supported()):
        raise RuntimeError("Select a BF16 CUDA device or explicitly pass --device cpu")
    args.out.mkdir(parents=True, exist_ok=False)
    tok = transformers.AutoTokenizer.from_pretrained(args.parent, use_fast=True, local_files_only=True)
    tok.padding_side = "left"
    if tok.pad_token_id is None:
        tok.pad_token_id = tok.eos_token_id
    base = transformers.AutoModelForCausalLM.from_pretrained(
        args.parent, dtype=torch.bfloat16, attn_implementation="sdpa",
        local_files_only=True, use_safetensors=True,
    ).to(device).requires_grad_(False).eval()
    wrapper = load_f02_checkpoint(base, str(args.adapter)).to(device).requires_grad_(False).eval()

    def generate(depth, observe):
        return sampling.generate_candidates(
            base if depth is None else wrapper, tok, prompts, targets, policy, device,
            depth=depth, on_tokens=observe,
        )

    dumps = generate_arms(items, generate, args.out, policy, smoke=smoke)
    manifest = {
        "inputs": fingerprints, "sampling_policy": policy, "dumps": dumps,
        "mode": "generation_smoke" if smoke else "full", "flat_r1_token_parity": True,
        "torch": torch.__version__, "transformers": transformers.__version__,
        "device": torch.cuda.get_device_name(device) if device.type == "cuda" else "cpu",
        "code_sha256": {p.name: digest(p) for p in (
            Path(__file__), Path(wave.__file__), Path(sampling.__file__),
            ROOT / "f02_recurrent/architecture.py", ROOT / "scripts/recur_attempts.py",
        )},
    }
    if not smoke:
        manifest.update(lean_timeout_sec=args.timeout, lean_workers=args.workers)
        manifest["code_sha256"][Path(scorer.__file__).name] = digest(Path(scorer.__file__))
    (args.out / "generation.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    if smoke:
        print("Generation only. No Lean scores. Token sequences identical to flat EI3:")
        for name in ("R1", "R2", "R4"):
            print(f"{name}: {dumps[name]['identical_to_flat']}/{len(items) * SLOTS}")
        return
    # Avoid retaining a multi-GB model while Lean loads Mathlib on CPU.
    del generate, wrapper, base, tok
    gc.collect()
    if device.type == "cuda":
        torch.cuda.empty_cache()
    score(args, scorer, args.out, dumps)


def score(args, scorer, source, dumps, *, smoke=False):
    # The two baseline dumps are identical. Verify R1 once. Each Lean check still
    # starts a fresh process, without forking a Python process holding CUDA state.
    cards = {}
    for depth in DEPTHS:
        name = f"R{depth}"
        cards[name] = scorer.score_lean_jsonl(
            source / f"{name}.jsonl", args.workers, args.timeout,
            expected=dumps[name], executor_cls=ThreadPoolExecutor,
        )
        (args.out / f"{name}.json").write_text(json.dumps(cards[name], indent=2), encoding="utf-8")
    if smoke:
        print("Four-problem smoke test only. Verified within four attempts:")
        for name, card in cards.items():
            print(f"{name}: {card['observed_mixed_hit']}/{card['n']}")
        return
    report = summarize(cards, baseline="R1")
    (args.out / "coverage.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(table(report))


def replay(args, fingerprints):
    """Verify an existing local generation in a fresh directory after checking provenance."""
    from f01_heavy_train_scripts.dump_f01_extended_wave15_gpu import load_minif2f_v2s_test

    source = args.replay
    manifest = read_json(source / "generation.json")
    if manifest["mode"] not in ("generation_smoke", "full"):
        raise ValueError("Unrecognized generation mode")
    smoke = manifest["mode"] == "generation_smoke"
    dumps = manifest["dumps"]
    if (not manifest["flat_r1_token_parity"] or dumps["flat"]["sha256"] != dumps["R1"]["sha256"]
            or digest(source / "flat.jsonl") != dumps["flat"]["sha256"]):
        raise ValueError("Flat baseline and R=1 parity check failed")
    generation_inputs = {args.panel.name, "f02_wrapper_state.pt", *PARENT_FILES}
    for key in generation_inputs:
        value = fingerprints[key]
        if manifest["inputs"].get(key) != value:
            raise ValueError(f"Generation used a different input: {key}")
    scorer = prepare_scorer(args)
    panel = load_minif2f_v2s_test(args.panel)
    if smoke:
        panel = panel[:SMOKE_SIZE]
    for name in ("R1", "R2", "R4"):
        rows = scorer._read_dump(source / f"{name}.jsonl", dumps[name], lean=True)
        if (dumps[name]["k"] != SLOTS or len(rows) != len(panel)
                or any((r["id"], r["prefix"]) != (p["id"], p["prefix"]) for r, p in zip(rows, panel))):
            raise ValueError(f"Unexpected panel or slot count for {name}")
    args.out.mkdir(parents=True, exist_ok=False)
    receipt = {"mode": manifest["mode"], "inputs": fingerprints,
               "generation_sha256": digest(source / "generation.json"),
               "scorer_sha256": digest(Path(scorer.__file__)),
               "lean_timeout_sec": args.timeout, "lean_workers": args.workers}
    (args.out / "replay.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
    score(args, scorer, source, dumps, smoke=smoke)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent", "adapter", "panel", "lean-bin", "project"):
        parser.add_argument(f"--{name}", required=name in ("parent", "adapter", "panel"),
                            type=lambda v: Path(v).resolve())
    parser.add_argument("--out", type=Path, help="Fresh local directory for generation or replay")
    parser.add_argument("--batch-size", type=int, default=4)
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--timeout", type=int, default=25)
    parser.add_argument("--device", choices=["cuda", "cpu"], default="cuda")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--run", action="store_true", help="Generate and verify all 244 problems locally")
    mode.add_argument("--smoke", action="store_true", help="Generate on the first four problems without Lean")
    mode.add_argument("--replay", type=Path, help="Verify local --smoke or --run dumps with Lean")
    args = parser.parse_args()
    if min(args.batch_size, args.workers, args.timeout) < 1:
        parser.error("Batch size, worker count and timeout must be positive")
    if not args.smoke and (args.lean_bin is None or args.project is None):
        parser.error("Supply --lean-bin and --project for preflight, replay or a full run")
    if (args.run or args.smoke or args.replay) and (args.out is None or args.out.exists()):
        parser.error("Generation and replay require a new --out directory")
    try:
        fingerprints = check_inputs(args, smoke=args.smoke)
    except (OSError, ValueError, KeyError) as exc:
        parser.error(str(exc))
    print("Pinned input checks passed.")
    if args.run or args.smoke:
        run(args, fingerprints, smoke=args.smoke)
    elif args.replay:
        replay(args, fingerprints)


if __name__ == "__main__":
    main()
