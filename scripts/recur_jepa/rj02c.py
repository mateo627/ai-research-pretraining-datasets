"""Local formal equivariance experiment. Invoke with python -m scripts.recur_jepa.rj02c."""
import argparse
import json
import math
import os
from pathlib import Path
import platform
import subprocess
import sys

from .equivariance import jobs, panel
from .rj02b import ROOT, dump
from .verify import digest, preflight

CONFIG = ROOT / "configs" / "rj02c.local.json"


def settings(path):
    cfg = json.loads(path.read_text(encoding="utf-8"))
    integers = {"families": (4, 196), "seed": (0, 2**32-1), "width": (32, 1024),
                "latent": (8, 256), "epochs": (1, 1000), "batch_pairs": (4, 1024),
                "timeout_seconds": (1, 3600)}
    rates = ("learning_rate", "ema", "alignment", "spread")
    if set(cfg) != set(integers).union(rates):
        raise ValueError("unexpected or missing configuration fields")
    for k, (lo, hi) in integers.items():
        if type(cfg[k]) is not int or not lo <= cfg[k] <= hi:
            raise ValueError(f"{k} must be an integer between {lo} and {hi}")
    for k in rates:
        if type(cfg[k]) not in (float, int) or not math.isfinite(cfg[k]) or not 0 < cfg[k] < 1:
            raise ValueError(f"{k} must be finite and strictly between zero and one")
    return cfg


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=("smoke", "prepare", "check", "run"))
    p.add_argument("--config", type=Path, default=CONFIG)
    p.add_argument("--lean", default="lean", help="installed Lean 4.34.1 executable")
    p.add_argument("--out", type=Path, help="fresh output folder")
    p.add_argument("--full-fixture", action="store_true", help="uncapped smoke only")
    args = p.parse_args(argv)
    if args.full_fixture and args.mode != "smoke":
        p.error("--full-fixture is only valid with smoke")
    cfg = settings(args.config)
    if args.mode == "smoke" and not args.full_fixture:
        cfg.update(families=min(16, cfg["families"]), epochs=min(4, cfg["epochs"]))
    label = "full-fixture" if args.full_fixture else args.mode
    out = args.out or ROOT / "runs" / f"rj02c-{label}"
    if out.exists():
        raise FileExistsError(f"{out} already exists. Pass a fresh directory with --out.")
    toolchain = None
    if args.mode in ("run", "check"):
        toolchain = preflight(args.lean, cfg["timeout_seconds"])
    if args.mode in ("run", "smoke"):
        for k in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
            os.environ.setdefault(k, "1")
        try:
            import numpy as np
            from .evaluate_equivariance import experiment
        except ImportError as exc:
            p.error(f"install requirements-rj02c.txt before fitting ({exc})")
    views = list(panel(cfg["seed"], cfg["families"]))
    if args.mode == "check":
        views = [v for v in views if v.family == 0]
    out.mkdir(parents=True, exist_ok=False)
    sources = Path(__file__).parent.glob("*.py")
    manifest = dict(experiment="RJ-02C", mode=args.mode, full_fixture=args.full_fixture,
                    python=platform.python_version(), config=cfg,
                    code_sha256={f.name: digest(f.read_bytes()) for f in sources},
                    split={v.key: v.split for v in views})
    dump(out / "manifest.json", manifest)
    receipt = None
    if args.mode != "smoke":
        receipt = jobs(views, out, toolchain, cfg["timeout_seconds"])
        dump(out / "lean.json", receipt)
        if args.mode in ("prepare", "check"):
            status = "Prepared" if args.mode == "prepare" else "Checked twice"
            print(f"{status} | {len(views)} declarations | {out} | no fitting")
            return
    verified = args.mode == "run" and receipt is not None and receipt["certificates"] == len(views)
    if args.mode == "run" and not verified:
        raise RuntimeError("incomplete certificate panel")
    report, records, curves = experiment(views, cfg, out, verified)
    dump(out / "training.json", curves)
    with (out / "held_out.jsonl").open("x", encoding="utf-8") as stream:
        for name, rows in records.items():
            for row in rows:
                print(json.dumps(dict(arm=name, **row), allow_nan=False), file=stream)
    kind = "lean_checked" if verified else "fixture_only"
    report.update(experiment="RJ-02C", kind=kind, numpy=np.__version__,
                  manifest_sha256=digest((out / "manifest.json").read_bytes()),
                  lean_certificates=receipt["certificates"] if verified else None,
                  lean_sha256=digest((out / "lean.json").read_bytes()) if verified else None)
    dump(out / "summary.json", report)
    print(f"{kind} | held-out composition | {out / 'summary.json'}")
    print("arm                both correct    consistent     margin   verified pairs")
    for name, arm in report["arms"].items():
        m = arm["by_transform"]["composition"]
        count = f"{m['verified_both']}/{m['pairs']}" if verified else "n/a"
        print(f"{name:<17} {m['both_correct']:13.1%} {m['consistent']:13.1%}"
              f" {m['margin']:+10.4f}   {count}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, RuntimeError, subprocess.SubprocessError) as err:
        sys.exit(f"RJ-02C stopped: {err}")
