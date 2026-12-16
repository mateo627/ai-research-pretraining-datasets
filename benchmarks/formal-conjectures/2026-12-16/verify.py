"""Validate the release offline, then optionally compile and replay the proved subset."""
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ALLOWED = {"propext", "Quot.sound", "Classical.choice"}
BAD_LEAN = re.compile(r"\b(?:axiom|sorryAx|sorry|admit|native_decide|unsafe)\b")


def check(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def module_path(name):
    check(re.fullmatch(r"[A-Za-z][A-Za-z0-9]*(?:\.[A-Za-z][A-Za-z0-9]*)*", name),
          f"Unexpected module name {name!r}")
    return Path(*name.split(".")).with_suffix(".lean")


def git(directory, *args):
    return subprocess.check_output(
        ["git", "-c", "core.hooksPath=" + os.devnull, "-C", str(directory), *args],
        stdin=subprocess.DEVNULL,
    )


def validate(root=HERE, source=None):
    audit = json.loads((root / "audit.json").read_text(encoding="utf-8"))
    check(audit["scope"] == "evaluation_only", "The snapshot is reserved for evaluation")
    check(audit["format"] == 1 and audit["source"] == "google-deepmind/formal-conjectures",
          "Unexpected source or schema")
    check(len(audit["files"]) == 9, "Unexpected source file count")
    records = {}
    paths = set()
    for record in audit["files"]:
        path = record["file"]
        check(path not in paths, "Duplicate source file")
        paths.add(path)
        if source is not None:
            raw = git(source, "cat-file", "blob", f"{audit['commit']}:{path}")
            check(sha(raw) == record["sha256"], f"Source SHA-256 mismatch in {path}")
            blob = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
            check(blob == record["blob"], f"Git blob mismatch in {path}")
            lines = raw.decode().splitlines()
        for row in record["theorems"]:
            name = row["name"]
            check(name not in records, f"Duplicate declaration {name}")
            records[name] = row
            check(row["result"] in ("upstream", "local", "unfilled"), f"Bad result for {name}")
            before = set(row["source_axioms"])
            check(before <= ALLOWED | {"sorryAx"}, f"Unreported source axiom for {name}")
            check(("sorryAx" in before) == (row["result"] != "upstream"),
                  f"Source status mismatch for {name}")
            if source is not None:
                line = lines[row["line"] - 1]
                check(line.startswith("theorem ") and name.endswith("." + line.split()[1]),
                      f"Unexpected source line for {name}")
    counts = Counter(row["result"] for row in records.values())
    check(counts == audit["results"] == {"upstream": 16, "local": 3, "unfilled": 35},
          "Unexpected theorem counts")
    if source is not None:
        delta = git(source, "diff", "--no-ext-diff", "--name-only", audit["baseline"],
                    audit["commit"], "--", "*.lean").decode().splitlines()
        check(set(delta) == paths, "The inventory does not match the upstream diff")
    raw = (root / "certificates.json").read_bytes().replace(b"\r\n", b"\n")
    check(sha(raw) == audit["certificates_sha256"], "Certificate file changed")
    certificates = json.loads(raw)
    passed = {name for name, row in records.items() if row["result"] != "unfilled"}
    check({c["name"] for c in certificates} == passed and len(certificates) == len(passed),
          "Certificate coverage mismatch")
    for row in certificates:
        check(row["kernel_defeq"] is True, "Missing type equality")
        check(set(row["axioms"] + row["test_axioms"]) <= ALLOWED,
              f"Unexpected proof axiom for {row['name']}")
    built = set()
    for row in audit["modules"]:
        name = row["module"]
        check(name not in built and set(row["imports"]) <= built, f"Invalid build order for {name}")
        built.add(name)
        file = root / module_path(name)
        data = file.read_bytes().replace(b"\r\n", b"\n")
        check(sha(data) == row["sha256"], f"Source changed in {name}")
        check(not BAD_LEAN.search(data.decode()), f"Disallowed token in {name}")
        check(row["lean_exit"] == row["leanchecker_exit"] == 0, f"Failed check for {name}")
    check(len(built) == 8 and audit["modules"][-1]["module"] == "CheckFC01",
          "Expected eight modules with a single check root")
    check((root / "lean-toolchain").read_text().strip() == "leanprover/lean4:v" + audit["lean"],
          "Toolchain mismatch")
    check(f'rev = "{audit["mathlib"]}"' in (root / "lakefile.toml").read_text(),
          "Mathlib pin mismatch")
    return audit, certificates


def compile_lean(audit, expected, mathlib, fresh):
    version = subprocess.check_output(["lean", "--version"], cwd=HERE, text=True)
    check("version " + audit["lean"] + "," in version and audit["lean_commit"] in version,
          "Use the Lean toolchain pinned in this directory")
    check(git(mathlib, "rev-parse", "HEAD").decode().strip() == audit["mathlib"],
          "Check out the pinned Mathlib commit")
    with tempfile.TemporaryDirectory() as tmp:
        env = os.environ.copy()
        env["LEAN_PATH"] = os.pathsep.join(filter(None, [tmp, env.get("LEAN_PATH")]))
        for row in audit["modules"]:
            name = row["module"]
            source = module_path(name)
            dest = (Path(tmp) / source).with_suffix(".olean")
            dest.parent.mkdir(exist_ok=True, parents=True)
            run = subprocess.run(
                ["lean", "-j", "1", "-DautoImplicit=false", "-o", str(dest), str(source)],
                cwd=HERE, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, encoding="utf-8",
            )
            if run.returncode:
                raise ValueError(run.stdout)
            if name == "CheckFC01":
                got = [json.loads(s[5:]) for s in run.stdout.splitlines() if s.startswith("CERT ")]
                check(got == expected and f"CHECKED {len(expected)}" in run.stdout,
                      "Recompiled certificates differ from the release")
            subprocess.run(["leanchecker", "-v", name], cwd=HERE, env=env, check=True)
        if fresh:
            subprocess.run(["leanchecker", "-v", "--fresh", "CheckFC01"], cwd=HERE,
                           env=env, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, help="Local full Git clone of Formal Conjectures")
    parser.add_argument("--lean", action="store_true", help="Compile and replay all eight modules")
    parser.add_argument("--fresh", action="store_true", help="Also replay the entire import closure")
    parser.add_argument("--mathlib", type=Path, default=HERE / ".lake/packages/mathlib",
                        help="Git checkout of Mathlib in the configured Lean environment")
    args = parser.parse_args()
    audit, certificates = validate(source=args.source)
    print("Inventory verified. 54 targets, 16 upstream proofs, 3 local proofs, 35 unfilled.")
    if args.lean or args.fresh:
        compile_lean(audit, certificates, args.mathlib, args.fresh)
        print("Recompiled and replayed 19 exact statements.")
        if args.fresh:
            print("Fresh kernel replay of CheckFC01 completed.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, subprocess.CalledProcessError, ValueError, KeyError) as error:
        sys.exit(f"Verification failed. {error}")
