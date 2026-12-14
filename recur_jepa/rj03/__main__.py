"""python -m recur_jepa.rj03 {prepare,smoke,run,check} --out FRESH_PATH"""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import platform
from subprocess import TimeoutExpired

from . import verify
from .panel import generate, panel_text, trajectories

MODES = {"prepare": "sources_only", "smoke": "fixture_only", "run": "lean_replay"}
HERE = Path(__file__).parent
STEPS = 60


def write(path, payload):
    if not isinstance(payload, str):
        payload = json.dumps(payload, sort_keys=True, indent=2, allow_nan=False) + "\n"
    path.write_bytes(payload.encode("utf-8"))


def load(path):
    return json.loads(path.read_bytes())


def hashes(out):
    files = list(out.iterdir())
    if any(f.is_symlink() or not f.is_file() for f in files):
        raise ValueError("Unexpected directory or symlink")
    return {f.name: sha256(f.read_bytes()).hexdigest() for f in files if f.name != "checksums.json"}


def code():
    paths = [*HERE.glob("*.py"), HERE.parent / "rj02b" / "backend.py", HERE.parent / "lean-toolchain"]
    return {f.name: sha256(f.read_bytes().replace(b"\r\n", b"\n")).hexdigest() for f in paths}


def models():
    for var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS",
                "VECLIB_MAXIMUM_THREADS"):
        os.environ[var] = "1"
    try:
        from . import experiment
    except ModuleNotFoundError as e:
        if e.name != "numpy":
            raise
        raise RuntimeError("Install recur_jepa/requirements.txt before fitting or rescoring") from e
    return experiment


def check(out, refit=False):
    actual = hashes(out)
    if actual != load(out / "checksums.json"):
        raise ValueError("Output inventory or checksum mismatch")
    meta = load(out / "manifest.json")
    mode = meta["mode"]
    if mode not in MODES or meta["evidence"] != MODES[mode] or meta["code"] != code():
        raise ValueError("Source version or evidence mismatch")
    files = {"manifest.json", "panel.jsonl", "Paths.lean"}
    if mode != "prepare":
        files.update(("paths.json", "models.json", "decisions.csv", "results.json", "REPORT.md"))
    if mode == "run":
        files.add("lean.log")
    if set(actual) != files:
        raise ValueError("Missing or extra run files")
    cases = generate()
    if meta["states"] != len(cases) or meta["protocol"] != "RJ-03-v1":
        raise ValueError("Protocol or statement count mismatch")
    for name, text in (("panel.jsonl", panel_text(cases)), ("Paths.lean", verify.source(cases))):
        if (out / name).read_bytes() != text.encode():
            raise ValueError(f"Generated {name} differs")
    if mode == "prepare":
        if refit:
            raise ValueError("No fitted models in a prepare directory")
        return
    compiler, count = meta["compiler"], None
    if mode == "run":
        if not compiler or not verify.valid_version(compiler):
            raise ValueError("Invalid compiler identity")
        count = verify.validate(cases, (out / "lean.log").read_text(encoding="utf8"))
    elif compiler is not None:
        raise ValueError("Fixture cannot claim a compiler")
    records = load(out / "paths.json")
    if records != trajectories(cases):
        raise ValueError("Trace mismatch")
    exp = models()
    weights = load(out / "models.json")
    seeds = exp.model.SEEDS if meta["full"] else exp.model.SEEDS[:1]
    if (type(meta["full"]) is not bool or meta["seeds"] != list(seeds)
            or meta["features"] != list(exp.model.FEATURES)):
        raise ValueError("Unexpected seeds, features or training mode")
    required = {f"{arm}/{st}/{seed}" for seed in seeds for arm in exp.model.ARMS
                for st in ("first", "continue", "repeat")}
    required.update(f"{arm}/{st}/{seed}" for seed in seeds for arm, st in
                    (("joint", "self"), ("joint", "left"), ("rule", "fixed"), ("random", "init")))
    if set(weights) != required or (mode == "run" and not meta["full"]):
        raise ValueError("Unexpected model inventory")
    if meta["updates_per_stage"] != (STEPS if meta["full"] else 8):
        raise ValueError("Unexpected training budget")
    if refit and exp.fit_stages(cases, records, meta["updates_per_stage"], seeds) != weights:
        raise ValueError("Refitted checkpoints or selection histories differ")
    scores, rows = exp.evaluate_stages(cases, records, weights)
    result = dict(evidence=MODES[mode], checked_paths=count, scores=scores)
    if load(out / "results.json") != result:
        raise ValueError("Rescoring mismatch")
    if (out / "decisions.csv").read_bytes() != exp.decisions_csv(rows).encode():
        raise ValueError("Decision mismatch")
    if (out / "REPORT.md").read_bytes() != exp.report(scores, MODES[mode], compiler, count).encode():
        raise ValueError("Summary mismatch")


def execute(args):
    out, mode = args.out, args.mode
    if mode == "check":
        check(out, args.refit)
        print("Inventory, sources and available evidence are consistent. No new compiler run.")
        return
    cases = generate()
    out.mkdir(parents=True, exist_ok=False)
    write(out / "panel.jsonl", panel_text(cases))
    write(out / "Paths.lean", verify.source(cases))
    evidence = MODES[mode]
    meta = dict(protocol="RJ-03-v1", mode=mode, evidence=evidence,
                python=platform.python_version(), code=code(), states=len(cases))
    if mode != "prepare":
        exp = models()
        full = mode == "run" or args.full_fixture
        compiler, count = None, None
        if mode == "run":
            compiler, count = verify.replay(cases, out, args.lean, args.timeout)
        seeds = exp.model.SEEDS if full else exp.model.SEEDS[:1]
        steps = STEPS if full else 8
        meta.update(full=full, updates_per_stage=steps, seeds=seeds, compiler=compiler,
                    numpy=exp.np.__version__, features=exp.model.FEATURES)
        paths = trajectories(cases)
        weights = exp.fit_stages(cases, paths, steps, seeds)
        metrics, decisions = exp.evaluate_stages(cases, paths, weights)
        write(out / "paths.json", paths)
        write(out / "models.json", weights)
        write(out / "decisions.csv", exp.decisions_csv(decisions))
        write(out / "results.json", dict(evidence=evidence, checked_paths=count, scores=metrics))
        write(out / "REPORT.md", exp.report(metrics, evidence, compiler, count))
    write(out / "manifest.json", meta)
    write(out / "checksums.json", hashes(out))
    check(out)
    print(f"RJ-03 {evidence} · {len(cases)} statements · outputs checked in {out}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    for name in (*MODES, "check"):
        p = sub.add_parser(name)
        p.add_argument("--out", type=Path, required=True)
        if name == "smoke":
            p.add_argument("--full-fixture", action="store_true")
        if name == "check":
            p.add_argument("--refit", action="store_true",
                           help="Also reproduce each fitted model and its episode selection")
        if name == "run":
            p.add_argument("--lean", default="lean")
            p.add_argument("--timeout", type=int, default=300)
    args = parser.parse_args()
    if getattr(args, "timeout", 1) <= 0:
        parser.error("Timeout must be positive")
    try:
        execute(args)
    except (ValueError, RuntimeError, KeyError, OSError, TimeoutExpired) as e:
        parser.exit(1, f"RJ-03 failed: {e}\n")


if __name__ == "__main__":
    main()
