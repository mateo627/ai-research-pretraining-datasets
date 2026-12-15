"""Local RECUR-JEPA halting and stability studies. No external datasets or checkpoints."""
from __future__ import annotations

import argparse
from hashlib import sha256
from pathlib import Path
import platform
from subprocess import TimeoutExpired

from ..rj03 import __main__ as shared, panel, verify
from . import panels

HERE = Path(__file__).resolve().parent
MODES = {"prepare": "sources_only", "smoke": "fixture_only", "run": "lean_replay"}
STUDIES = {"both": "BC", "rj03b": "B", "rj03c": "C"}
PROTOCOL = "RJ-03BC-v1"


def sources():
    files = [*HERE.glob("*.py"), *shared.HERE.glob("*.py"),
             HERE.parent / "rj02b" / "backend.py", HERE.parent / "lean-toolchain"]
    return {p.relative_to(HERE.parent).as_posix():
            sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest() for p in files}


def setup(full):
    groups = panels.generate(full)
    cases = [c for group in groups.values() for c in group]
    return groups, cases, {"panel.jsonl": panel.panel_text(cases),
                           "Paths.lean": verify.source(cases, paths=panels.paths)}


def compute(groups, full, studies, count, stored=None):
    base = shared.models()  # Also pins BLAS threads before importing NumPy.
    from . import experiment as exp
    seeds = base.model.SEEDS if full else base.model.SEEDS[:1]
    weights = exp.fit(seeds) if stored is None else stored
    expected = {f"{arm}/continue/{s}" for arm in exp.ARMS if arm != "rule" for s in seeds}
    if set(weights) != expected | {f"rule/fixed/{seeds[0]}"}:
        raise ValueError("Unexpected model inventory")
    curves, decisions = exp.score(groups, weights, studies)
    results = {"models.json": weights, "curves.csv": base.decisions_csv(curves),
               "decisions.csv": base.decisions_csv(decisions),
               "REPORT.md": exp.report(curves, studies, count, full)}
    details = dict(seeds=list(seeds), updates_per_stage=60, numpy=exp.np.__version__,
                   max_steps=exp.stability.MAX_K, tolerance=base.TOL,
                   thresholds=list(exp.halt.GAPS), primary_gap=exp.halt.PRIMARY,
                   primary_cap=exp.halt.CAP, decisions=len(decisions), curve_rows=len(curves))
    return results, details


def check(out, refit=False):
    actual = shared.hashes(out)
    if actual != shared.load(out/"checksums.json"):
        raise ValueError("Checksum mismatch")
    meta = shared.load(out/"manifest.json")
    mode, full, studies = meta["mode"], meta["full"], meta["studies"]
    if (mode not in MODES or meta["protocol"] != PROTOCOL or meta["evidence"] != MODES[mode]
            or meta["sources"] != sources() or studies not in STUDIES.values()
            or type(full) is not bool or (mode != "smoke" and not full)):
        raise ValueError("Protocol, sources or evidence mismatch")
    groups, cases, files = setup(full)
    if meta["panels"] != {k: len(v) for k, v in groups.items()}:
        raise ValueError("Panel mismatch")
    inventory = {"manifest.json", *files}
    count = None
    if mode == "run":
        if not verify.valid_version(meta["compiler"] or ""):
            raise ValueError("Unpinned compiler")
        inventory.add("lean.log")
        count = verify.validate(cases, (out/"lean.log").read_text(encoding="utf8"))
    elif meta["compiler"] is not None:
        raise ValueError("Unexpected compiler")
    if meta["checked_paths"] != count:
        raise ValueError("Unexpected proof count")
    if mode == "prepare":
        if refit or meta["model"] is not None:
            raise ValueError("No model in source-only mode")
    else:
        stored = None if refit else shared.load(out/"models.json")
        scores, details = compute(groups, full, studies, count, stored)
        if meta["model"] != details:
            raise ValueError("Run settings or NumPy version changed")
        files.update(scores)
        inventory.update(scores)
    if inventory != set(actual):
        raise ValueError("Unexpected run files")
    for name, content in files.items():
        path = out/name
        if isinstance(content, str):
            if path.read_bytes() != content.encode():
                raise ValueError(f"Reproduction mismatch in {name}")
        elif shared.load(path) != content:
            raise ValueError(f"Refit mismatch in {name}")


def execute(args):
    out = args.out
    if args.mode == "check":
        check(out, args.refit)
        print("Verified generated inputs, inventory and available results. No new compiler run.")
        return
    full = args.mode != "smoke" or args.full_fixture
    studies = STUDIES[args.experiment]
    out.mkdir(parents=True, exist_ok=False)
    groups, cases, files = setup(full)
    for name, content in files.items():
        shared.write(out/name, content)
    compiler = count = details = None
    if args.mode == "run":
        compiler, count = verify.replay(cases, out, args.lean, args.timeout, paths=panels.paths)
    if args.mode != "prepare":
        scores, details = compute(groups, full, studies, count)
        for name, content in scores.items():
            shared.write(out/name, content)
    meta = dict(protocol=PROTOCOL, mode=args.mode, studies=studies, evidence=MODES[args.mode],
                full=full, sources=sources(), python=platform.python_version(), model=details,
                panels={k: len(v) for k, v in groups.items()}, compiler=compiler, checked_paths=count)
    shared.write(out/"manifest.json", meta)
    shared.write(out/"checksums.json", shared.hashes(out))
    print(f"RJ-03{studies} · {meta['evidence']} · {len(cases)} statements · {out}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    for mode in (*MODES, "check"):
        p = sub.add_parser(mode)
        p.add_argument("--out", required=True, type=Path)
        if mode in ("smoke", "run"):
            p.add_argument("--experiment", choices=tuple(STUDIES), default="both")
        if mode == "smoke":
            p.add_argument("--full-fixture", action="store_true")
        if mode == "check":
            p.add_argument("--refit", action="store_true")
        if mode == "run":
            p.add_argument("--lean", default="lean")
            p.add_argument("--timeout", type=int, default=900)
    args = parser.parse_args()
    if getattr(args, "timeout", 1) <= 0:
        parser.error("Timeout must be positive")
    args.experiment = getattr(args, "experiment", "both")
    try:
        execute(args)
    except (OSError, RuntimeError, ValueError, KeyError, TypeError, TimeoutExpired) as e:
        parser.exit(1, f"RJ-03BC failed: {e}\n")


if __name__ == "__main__":
    main()
