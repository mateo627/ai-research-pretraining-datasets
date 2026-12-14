"""Run from the repository root with python -m scripts.recur_jepa.rj02b."""
from __future__ import annotations

import argparse
import json
import math
import os
from pathlib import Path
import platform
import subprocess
import sys

from .cases import PROBE, lean_job, panel
from .probe import compare, paired, structural_choice
from .verify import capture, digest, preflight

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CONFIG = ROOT / "configs" / "rj02b.local.json"


def settings(path):
    config = json.loads(path.read_text(encoding="utf-8"))
    ranges = {"seed": (0, 2**32 - 1), "families": (4, 224),
              "timeout_seconds": (1, 3600), "width": (32, 1024)}
    if set(config) != set(ranges) | {"ridge"}:
        raise ValueError("unexpected or missing configuration fields")
    for key, (low, high) in ranges.items():
        n = config[key]
        if type(n) is not int or not low <= n <= high:
            raise ValueError(f"{key} must be an integer between {low} and {high}")
    a = config["ridge"]
    if type(a) not in (float, int) or not math.isfinite(a) or a <= 0:
        raise ValueError("ridge must be finite and positive")
    return config


def dump(path, obj):
    path.write_text(json.dumps(obj, indent=2, sort_keys=True, allow_nan=False) + "\n",
                    encoding="utf-8")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=("smoke", "prepare", "run"),
                   help="Python fixture, emit Lean source only, or require Lean verification")
    p.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    p.add_argument("--out", type=Path, help="must be a new folder")
    p.add_argument("--lean", default="lean", help="installed Lean 4.34.1 executable")
    p.add_argument("--full-fixture", action="store_true",
                   help="use the whole configured Python panel in smoke mode only")
    args = p.parse_args(argv)
    cfg = settings(args.config)
    smoke = args.mode == "smoke"
    if args.full_fixture and not smoke:
        p.error("--full-fixture is only valid with smoke")
    if smoke and not args.full_fixture:
        cfg["families"] = min(16, cfg["families"])
    cases = panel(cfg["seed"], cfg["families"])
    label = "full-fixture" if args.full_fixture else args.mode
    out = args.out or ROOT / "runs" / f"rj02b-{label}"
    if out.exists():
        raise FileExistsError(f"{out} already exists. Use --out with a fresh directory.")
    if args.mode != "prepare":
        for name in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
            os.environ.setdefault(name, "1")
        try:
            import numpy as np
        except ImportError:
            p.error("install requirements-rj02b.txt before smoke or run")
        if not smoke:
            toolchain = preflight(args.lean, cfg["timeout_seconds"])
    out.mkdir(parents=True, exist_ok=False)
    sources = list(PROBE.parent.glob("*.py")) + [PROBE]
    manifest = dict(experiment="RJ-02B", mode=args.mode, full_fixture=args.full_fixture,
                    python=platform.python_version(),
                    config=cfg, code_sha256={f.name: digest(f.read_bytes()) for f in sources},
                    source_panel_sha256=digest(lean_job(cases)[0].encode()),
                    split={c.key: c.split for c in cases})
    dump(out / "manifest.json", manifest)
    if args.mode == "prepare":
        for start in range(0, len(cases), 64):
            job, _ = lean_job(cases[start:start + 64])
            (out / f"batch_{start:04d}.lean").write_bytes(job.encode())
        print(f"Prepared {len(cases)} declarations in {out}. No verification or fitting.")
        return
    if smoke:
        traces = {c.key: c.simulated() for c in cases}
        receipt = None
    else:
        traces, receipt = capture(cases, out, toolchain, cfg["timeout_seconds"])
    dump(out / "states.json", traces)
    held = [c for c in cases if c.split == "test"]
    reference_hits = sum(structural_choice(traces[c.key][0]) == c.correct for c in held)
    report, rows = compare(cases, traces, cfg["width"], cfg["ridge"], out,
                           verified=receipt is not None, seed=cfg["seed"])
    with (out / "held_out.jsonl").open("x", encoding="utf-8") as fp:
        for row in rows:
            print(json.dumps(row, allow_nan=False), file=fp)
    result = dict(experiment="RJ-02B", kind="fixture_only" if smoke else "lean_controlled",
                  lean=receipt, numpy=np.__version__, test_families=len({r["family"] for r in rows}),
                  views=report, paired_vs_raw=paired(rows, cfg["seed"]),
                  constant_action_rate=0.5, structural_rule_rate=reference_hits / len(held),
                  equal_candidate_budget=2, max_selected_per_case=1,
                  manifest_sha256=digest((out / "manifest.json").read_bytes()))
    dump(out / "summary.json", result)
    print(f"{result['kind']} | {out / 'summary.json'}")
    print("view        assignment   selection    h-swap    order-swap    margin   verified@1")
    for view, m in report.items():
        count = "n/a" if smoke else f"{m['verified_at_1']}/{m['test_cases']}"
        print(f"{view:<11} {m['assignment_credit']:9.1%} {m['selection_rate']:11.1%}"
              f" {m['changed_h_both_correct']:9.1%} {m['reversed_options_both_correct']:12.1%}"
              f" {m['alignment']['margin']:+9.4f}   {count}")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, RuntimeError, KeyError, subprocess.SubprocessError) as err:
        sys.exit(f"RJ-02B stopped: {err}")
