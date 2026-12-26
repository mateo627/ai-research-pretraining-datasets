"""Rerun the Lean edit experiment in a new directory. Preserve the published files."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

BASE = Path(__file__).resolve().parents[1]

def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, required=True,
                        help="Root containing recur/rj02b from the pinned baseline")
    parser.add_argument("--lean", type=Path, required=True, help="Path to Lean 4.34.1")
    parser.add_argument("--out", type=Path, required=True, help="A new empty work area")
    opts = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Use Python with assertions enabled")
    old = opts.baseline.resolve(strict=True)
    (baseline,) = old.glob("recur*/rj02b/__main__.py")
    lean = opts.lean.absolute()
    version = subprocess.check_output([str(lean), "--version"], text=True).strip()
    if "4.34.1" not in version:
        raise ValueError(version)
    out = opts.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    shutil.copytree(BASE / "src", out / "src", ignore=shutil.ignore_patterns("__pycache__"))
    (out / "work").mkdir()
    shutil.copytree(baseline.parents[1], out / "recur", ignore=shutil.ignore_patterns("__pycache__"))
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", OMP_NUM_THREADS="1",
               MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", lean24=str(lean),
               PYTHONPATH=os.pathsep.join([str(old), str(out)]))

    def python(*args):
        print("Running", *args, flush=True)
        subprocess.run([sys.executable, *args], cwd=out, env=env, check=True)
    python("-m", "recur.rj02b", "run", "--out", "work/baseline", "--lean", str(lean))
    python("-m", "src.rjedit", "work/edits")
    python("-m", "src.rj_arrays", "work/edits", "work/edit_analysis")
    python("-m", "src.rj_score", "work/edit_analysis", "work/baseline")
    python("-m", "src.rj_report", "work/edit_analysis", "work/edit_results")
    python("-m", "src.export")
    target = out / "work/export/results"
    python("-c", "from src.audit_edits import validate; validate('work/export/results')")
    compare = {}
    for item in sorted(target.iterdir()):
        expected = BASE / "results" / item.name
        if expected.is_file():
            compare[item.name] = {
                "sha256": hashlib.sha256(item.read_bytes()).hexdigest(),
                "same_bytes": item.read_bytes() == expected.read_bytes()
            }
    result = json.loads((target / "summary.json").read_bytes())
    original = json.loads((BASE / "results/summary.json").read_bytes())
    details = {"compiler": version, "files": compare,
               "same_primary": result["primary"] == original["primary"]}
    (out / "comparison.json").write_text(json.dumps(details,indent=2)+"\n",encoding="utf-8")
    print("Files with different bytes", [k for k,v in compare.items() if not v["same_bytes"]])
    print("Primary match", details["same_primary"])
    if not details["same_primary"]:
        raise RuntimeError("Inspect the differences in comparison.json")

if __name__ == "__main__":
    run()
