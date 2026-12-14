"""F02-MC-01 local matched-budget evaluation."""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
import platform
import sys

from . import experiment as exp
from .live import Live, load_panel

ROOT = Path(__file__).resolve().parents[2]


def encoded(value):
    return (json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False)+"\n").encode()


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def code():
    paths = [*Path(__file__).resolve().parent.glob("*.py"),
             ROOT/"f01_heavy_train_scripts/lean_sampling.py",
             ROOT/"f02_recurrent/architecture.py", ROOT/"f02_recurrent/aggregator.py",
             ROOT/"f02_recurrent/cache.py", ROOT/"f02_recurrent/evaluator/lean_verifier.py",
             ROOT/"f02_recurrent/evaluator/manifest.py"]
    return {p.relative_to(ROOT).as_posix():sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
            for p in paths}


def save(path, data):
    tmp = path.with_suffix(".tmp")
    tmp.write_bytes(data)
    tmp.replace(path)


class Fixture:
    """Synthetic costs and outcomes only. These values carry no scientific meaning."""
    shape = dict(hidden=1536, kv=256, ff=8960, vocab=151936)
    info = {"shape":shape, "simulated":True}

    def attempt(self, item, depth, index, previous):
        n = int(item["id"].split("-")[-1])
        ok = (n % 3 == 0 and depth == 4 and index >= 3) or (n % 3 == 1 and depth == 2 and index >= 4)
        prompt, generated = 64+n, 10+index
        body = "" if n == 2 else f"fixture {index}"
        status = "ACCEPTED" if ok else ("DUPLICATE" if body in previous else "INVALID_PROOF")
        return dict(attempt=index, depth=depth, body=body, verified=ok, status=status,
                    checks=2 if ok else int(bool(body)), prompt=prompt, generated=generated,
                    flops_est=exp.work(self.shape, depth, prompt, generated),
                    gpu_ms=(28+4*(depth-1))*generated, wall_ms=500+depth*100+index*20,
                    lean_cpu_ms=10 if body else 0, peak_bytes=0, receipts=[])


def trajectory(engine, item, policy, meta):
    history = []
    while not exp.done(history, policy, meta["units"], meta["maximum"]):
        depth = exp.choose(policy, history)
        history.append(engine.attempt(item, depth, len(history)+1, {e["body"] for e in history}))
    exp.validate_history(history, policy, meta, item.get("intro", ""))
    return history


def load_ledger(out, meta):
    data = {}
    for i, name in enumerate(meta["ids"]):
        entry = json.loads((out/"records"/f"{i:05}.json").read_bytes())
        if entry["id"] != name or entry["order"] != exp.order(meta["seed"], name):
            raise ValueError("Wrong target or policy order")
        data[name] = entry["policies"]
    return data


def inventory(out, n):
    paths = [out/f for f in ("manifest.json", "summary.json", "REPORT.md")]
    paths += [out/"records"/f"{i:05}.json" for i in range(n)]
    if any(p.is_symlink() for p in paths) or (out/"records").is_symlink():
        raise ValueError("Expected regular output files")
    if set((out/"records").iterdir()) != set(paths[3:]):
        raise ValueError("Unexpected or missing record")
    return {p.relative_to(out).as_posix():digest(p) for p in paths}


def check(out):
    meta = json.loads((out/"manifest.json").read_bytes())
    if meta["protocol"] != "F02-MC-01-v1" or meta["code"] != code():
        raise ValueError("Protocol or source drift")
    if (meta["evidence"] == "fixture") != bool(meta.get("simulated")):
        raise ValueError("Inconsistent fixture marker")
    if inventory(out, len(meta["ids"])) != json.loads((out/"checksums.json").read_bytes()):
        raise ValueError("Run checksum mismatch")
    if meta["evidence"] == "live":
        for name, event in zip(meta["dev_ids"], meta["calibration"], strict=True):
            exp.audit_receipts(event, meta["intros"][name], meta["env"])
    result = exp.score(meta, load_ledger(out, meta))
    if (out/"summary.json").read_bytes() != encoded(result):
        raise ValueError("Rescoring mismatch")
    if (out/"REPORT.md").read_bytes() != exp.report(result).encode():
        raise ValueError("Report mismatch")
    print(f"Checked {result['evidence']} records and budget scores. No fresh Lean execution.")


def execute(args):
    out = args.out
    if args.mode == "check":
        return check(out)
    if args.mode == "historical":
        from .prefixes import main as reconstruct
        return reconstruct(ROOT, out)
    live = args.mode == "run"
    if args.resume:
        if not (out/"manifest.json").is_file() or (out/"checksums.json").exists():
            raise ValueError("Resume needs an incomplete run with a saved manifest")
    elif out.exists():
        raise FileExistsError("Use a fresh output directory or --resume for an interrupted run")
    if live:
        dev, targets = load_panel(args.panel, args.limit, args.calibration_size)
        engine = Live(args)
        for depth in (2, 4):
            engine.attempt(dev[0], depth, 1, set())  # unmetered warm-up, excluded from results
    else:
        dev = [dict(id=f"dev-{i}") for i in range(3)]
        targets = [dict(id=f"toy-{i}") for i in range(6)]
        engine = Fixture()
    config = dict(protocol="F02-MC-01-v1", evidence="live" if live else "fixture",
                  python=platform.python_version(), code=code(), seed=args.seed,
                  ids=[x["id"] for x in targets], dev_ids=[x["id"] for x in dev],
                  intros={x["id"]:x.get("intro", "") for x in dev + targets},
                  maximum=args.maximum, max_new=args.max_new, check_cap=args.check_cap, **engine.info)
    manifest = out/"manifest.json"
    if args.resume:
        meta = json.loads(manifest.read_bytes())
        if encoded(config) != encoded({k:v for k,v in meta.items() if k not in ("units", "calibration")}):
            raise ValueError("Cannot mix different inputs, runtime, policies or code")
    else:
        calibration = [engine.attempt(x, 2, 1, set()) for x in dev]
        meta = dict(**config, calibration=calibration, units=exp.calibrated(calibration))
        out.mkdir(parents=True, exist_ok=False)
        (out/"records").mkdir()
        save(manifest, encoded(meta))

    for i, item in enumerate(targets):
        name = item["id"]
        path = out/"records"/f"{i:05}.json"
        ordering = exp.order(args.seed, name)
        if args.resume and path.exists():
            cached = json.loads(path.read_bytes())
            if cached["id"] != name or cached["order"] != ordering:
                raise ValueError("Wrong resume record")
            for p in ordering:
                exp.validate_history(cached["policies"][p], p, meta, item.get("intro", ""))
            continue
        rows = {p: trajectory(engine, item, p, meta) for p in ordering}
        save(path, encoded(dict(id=name, order=ordering, policies=rows)))
        print(f"{i+1}/{len(targets)} {name}", flush=True)
    result = exp.score(meta, load_ledger(out, meta))
    save(out/"summary.json", encoded(result))
    save(out/"REPORT.md", exp.report(result).encode())
    save(out/"checksums.json", encoded(inventory(out, len(targets))))
    check(out)


def positive(s):
    n = int(s)
    if n < 1:
        raise argparse.ArgumentTypeError("Expected a positive integer")
    return n


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    for name in ("smoke", "historical", "run", "check"):
        p = sub.add_parser(name)
        p.add_argument("--out", required=True, type=Path)
        if name in ("run", "smoke"):
            p.add_argument("--seed", type=int, default=2026)
            p.add_argument("--maximum", type=positive, default=16, help="Safety ceiling per policy")
            p.add_argument("--check-cap", type=positive, help="Optional common Lean invocation ceiling")
            p.add_argument("--resume", action="store_true")
            p.set_defaults(max_new=224)
        if name == "run":
            for arg in ("panel", "parent-dir", "f02-ckpt-dir", "lean-bin", "lean-root"):
                p.add_argument("--"+arg, type=Path, required=True)
            p.add_argument("--calibration-size", type=positive, default=8)
            p.add_argument("--limit", type=positive)
            p.add_argument("--max-new", type=positive, default=224)
    args = parser.parse_args()
    if getattr(args, "maximum", 5) < 5:
        parser.error("--maximum must allow five R=2 attempts")
    try:
        execute(args)
    except (ValueError, OSError, RuntimeError, ImportError, KeyError, TypeError) as exc:
        sys.exit(f"F02-MC-01 failed: {exc}")


if __name__ == "__main__":
    main()
