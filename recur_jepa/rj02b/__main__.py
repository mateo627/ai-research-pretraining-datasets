"""Run from the repository root with python -m recur_jepa.rj02b."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import subprocess
from pathlib import Path
from time import perf_counter

from . import backend
from .panel import generate, sources

HERE = Path(__file__).resolve().parent
MODES = {"prepare": "sources_only", "smoke": "fixture_only", "run": "lean_replay"}


def write(path, obj):
    raw = json.dumps(obj, ensure_ascii=False, allow_nan=False, sort_keys=True, indent=2)
    path.write_bytes((raw + "\n").encode())


def checksum(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def inventory(out):
    return {
        p.relative_to(out).as_posix(): checksum(p)
        for p in sorted(out.rglob("*"))
        if p.is_file() and p != out / "checksums.json"
    }


def report(result):
    verified = result["evidence"] == "lean_replay"
    title = "Lean-replayed synthetic panel" if verified else "Fixture only · no Lean verification"
    b = result["budget"]
    lines = [
        f"# RJ-02B · {title}",
        "",
        (
            f"{b['test_states']} held-out states in {len(b['test_families'])} families. "
            f"Each model saw {b['examples_seen']:,} training examples over {b['epochs']} epochs. "
            f"Two fixed openings competed for one attempt per state. Seeds were {b['seeds']}."
        ),
        "",
        "| Input | Successor ranking | Predictive top-1 | Direct top-1 | Difference, pp [95%] | Both in pair | Patch over sham, pp |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for view, r in result["summary"].items():
        lo, hi = r["family_bootstrap_95"]
        lines.append(
            f"| {view} | {r['successor_top1']:.1%} | {r['top1']:.1%} | "
            f"{r['direct_top1']:.1%} | {100 * r['top1_difference']:+.1f} "
            f"[{100 * lo:+.1f}, {100 * hi:+.1f}] | {r['both_in_pair']:.1%} | "
            f"{100 * r['controlled_effect']:+.1f} |"
        )
    lines.extend(
        [
            "",
            (
                f"A constant choice scored {b['constant_choice']:.1%}. Comparing the required premise "
                f"to the available fact symbolically scored {b['symbolic_choice']:.1%}."
            ),
            "",
            (
                "Top-1 measures the chosen opening followed by assumption using a frozen Lean replay table. "
                "The replay file checks each winning proof and the failure of the other candidate."
                if verified
                else "These are fixture choices for testing the pipeline. Do not report them as proofs."
            ),
            "",
            (
                "The interval resamples the eight held-out syntax families after averaging paired differences "
                "over seeds. The small, related families limit inference. A patch uses the edited partner state "
                "and measures a change in preference for its answer. It is a diagnostic only."
            ),
            "",
            (
                "The panel tests two choices in propositional logic. It cannot establish open-ended proving "
                "ability, performance on miniF2F or a gain over F02-REC."
            ),
        ]
    )
    return "\n".join(lines) + "\n"


def check(out):
    """Detect edits and missing evidence. This is not independent authentication."""
    saved = json.loads((out / "checksums.json").read_bytes())
    if not saved or inventory(out) != saved:
        raise ValueError("Incomplete or changed run")
    meta = json.loads((out / "manifest.json").read_bytes())
    mode = meta["mode"]
    if mode not in MODES or meta["evidence"] != MODES[mode]:
        raise ValueError("Unknown evidence type")
    panel = generate(meta["pairs_per_family"])
    for name, text in sources(panel).items():
        if (out / name).read_bytes() != text.encode():
            raise ValueError(f"Generated panel drift in {name}")
    if mode == "prepare":
        if (out / "results.json").exists():
            raise ValueError("Unexpected scores for source preparation")
        return
    result = json.loads((out / "results.json").read_bytes())
    if result["evidence"] != MODES[mode] or len(result["runs"]) != 8 * len(meta["seeds"]):
        raise ValueError("Unexpected evidence or run count")
    if mode == "run":
        logs = [(out / f"{n}.log").read_text(encoding="utf-8") for n in ("Transitions", "Replay")]
        rows = backend.validate(panel, *logs)
        if backend.COMMIT not in result["compiler"]:
            raise ValueError("Wrong compiler identity")
    else:
        rows = backend.fixture(panel)
        if result["compiler"] is not None:
            raise ValueError("Fixture cannot have a compiler identity")
    if rows != json.loads((out / "transitions.json").read_bytes()):
        raise ValueError("Trace mismatch")


def execute(args):
    out = args.out
    if args.command == "check":
        check(out)
        print("File hashes and evidence are consistent. No compiler or training was run.")
        return
    mode = args.command
    epochs = getattr(args, "epochs", 2)
    seeds = getattr(args, "seeds", [17])
    if epochs < 1 or any(s < 0 for s in seeds) or len(seeds) != len(set(seeds)):
        raise ValueError("Use positive epochs and distinct nonnegative seeds")
    pairs = getattr(args, "pairs_per_family", 2)
    evidence = MODES[mode]
    panel = generate(pairs)
    out.mkdir(parents=True, exist_ok=False)
    filenames = backend.prepare(panel, out)
    meta = {
        "protocol": "RJ-02B-v1",
        "mode": mode,
        "evidence": evidence,
        "pairs_per_family": pairs,
        "states": len(panel),
        "sources": filenames,
        "code": {p.name: checksum(p) for p in sorted(HERE.glob("*.py"))},
        "python": platform.python_version(),
        "system": platform.system(),
    }
    if mode == "prepare":
        write(out / "manifest.json", meta)
        print(
            f"Prepared {len(panel)} paired-task states and {2 * len(panel)} Lean declarations. No scores."
        )
    else:
        for key in (
            "OPENBLAS_NUM_THREADS",
            "MKL_NUM_THREADS",
            "OMP_NUM_THREADS",
            "VECLIB_MAXIMUM_THREADS",
            "BLIS_NUM_THREADS",
        ):
            os.environ[key] = "1"
        try:
            import numpy as np

            from .experiment import run
        except ModuleNotFoundError as exc:
            raise RuntimeError("Install recur_jepa/requirements.txt first") from exc
        meta.update(numpy=np.__version__, seeds=seeds, epochs=epochs)
        write(out / "manifest.json", meta)
        start = perf_counter()
        if mode == "run":
            rows, identity = backend.run_lean(panel, out, args.lean, args.timeout)
        else:
            rows, identity = backend.fixture(panel), None
        elapsed = perf_counter() - start
        if any(checksum(out / name) != sha for name, sha in filenames.items()):
            raise ValueError("Panel changed after preparation")
        write(out / "transitions.json", rows)
        result = run(panel, rows, seeds, epochs, out, evidence)
        result.update(evidence=evidence, compiler=identity)
        if mode == "run":
            result.update(verified_statements=len(panel), rejected_alternatives=len(panel))
        timing = json.loads((out / "timing.json").read_bytes())
        write(out / "timing.json", dict(timing, trace_seconds=elapsed))
        write(out / "results.json", result)
        summary = report(result)
        (out / "REPORT.md").write_bytes(summary.encode())
        print(summary)
    write(out / "checksums.json", inventory(out))
    check(out)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m recur_jepa.rj02b", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name, description in (
        ("prepare", "freeze sources only, no dependencies"),
        ("smoke", "short CPU test using fixtures, no Lean scores"),
        ("run", "fresh Lean 4.34.1 replay and matched CPU models"),
        ("check", "validate an existing run's checksums and trace evidence"),
    ):
        p = sub.add_parser(name, help=description)
        p.add_argument(
            "--out",
            type=Path,
            required=True,
            help="existing run directory" if name == "check" else "new output directory",
        )
        if name in ("run", "prepare"):
            p.add_argument("--pairs-per-family", type=int, default=8, choices=(2, 4, 8, 16, 32, 64))
        if name == "run":
            p.add_argument("--lean", default="lean", help="path to an installed Lean binary")
            p.add_argument("--timeout", type=int, default=240, help="seconds per Lean process")
            p.add_argument("--epochs", type=int, default=48)
            p.add_argument("--seeds", type=int, nargs="+", default=[17, 29, 43])
    args = parser.parse_args(argv)
    try:
        execute(args)
    except (
        ValueError,
        KeyError,
        TypeError,
        OSError,
        RuntimeError,
        subprocess.TimeoutExpired,
    ) as exc:
        parser.exit(1, f"RJ-02B failed: {exc}\n")


if __name__ == "__main__":
    main()
