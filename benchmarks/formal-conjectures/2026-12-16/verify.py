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
PROOFS = {
    "BeaconLight-Research/palomar-erdos-1085": (
        "8482a3e2da5a0a25f77283475a01d1fdf9fc0bf5", "MIT", "Erdos1085/LICENSE",
        "e9736474fcb9f0d08f74286bb0ecd5f965209f75a7af37ea8c7788ad8afe0068"),
    "alpalbayrak91-boop/gaschutz-non-inner-automorphism-palomar": (
        "cd2e1b10951332cc0f533d8eee903f7e3f3f5f07", "Apache-2.0", "LICENSE-GASCHUTZ",
        "c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4"),
}
BRIDGES = {
    "Erdos1085.erdos_1085.variants.lower_d2": "Erdos1085.LowerD2",
    "Erdos1085.erdos_1085.variants.lower_d4_lenz": "Erdos1085.LowerD4Lenz",
    "NonInnerAutomorphism.gaschutz_non_inner_p_power_automorphism": "PalGaschutz",
    "NonInnerAutomorphism.gaschutz_hasNonInnerAut_of_card_gt_prime": "PalGaschutz",
}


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


def check_provenance(root, audit, source, erdos, gaschutz):
    repositories = audit["proof_repositories"]
    check(repositories.keys() == PROOFS.keys(), "Missing external proof source")
    clones = dict(zip(PROOFS, (erdos, gaschutz)))
    for repo, (revision, license_id, path, digest) in PROOFS.items():
        record = repositories[repo]
        check((record["commit"], record["license"], record["license_path"],
               record["license_sha256"]) == PROOFS[repo], f"Unexpected provenance for {repo}")
        check(sha((root / path).read_bytes().replace(b"\r\n", b"\n")) == digest,
              f"Changed license for {repo}")
        if clones[repo] is not None:
            check(sha(git(clones[repo], "cat-file", "blob", f"{revision}:LICENSE")) == digest,
                  f"License differs from the original in {repo}")
    linked = set()
    for row in audit["modules"]:
        name = row["module"]
        if name.startswith("Erdos1085.") or name == "PalGaschutz":
            repo = tuple(PROOFS)[int(name == "PalGaschutz")]
            path = "Solution.lean" if name == "PalGaschutz" else module_path(name).as_posix()
            check(row["repository"] == repo and row["revision"] == PROOFS[repo][0]
                  and row["upstream_file"] == path, f"Wrong proof revision for {name}")
            linked.add(name)
            directory = clones[repo]
        elif row.get("repository") == audit["source"]:
            check(row["revision"] == audit["commit"], f"Bad support revision for {name}")
            directory = source
        else:
            continue
        if directory is not None:
            ref = row["revision"] + ":" + row["upstream_file"]
            raw = git(directory, "cat-file", "blob", ref)
            obj = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
            check(sha(raw) == row["upstream_sha256"] and obj == row["upstream_blob"],
                  f"Unmatched original in {name}")
    check(linked == set(BRIDGES.values()) | {"Erdos1085.Defs"}, "Proof module set mismatch")


def validate(root=HERE, source=None, erdos=None, gaschutz=None):
    audit = json.loads((root / "audit.json").read_text(encoding="utf-8"))
    check(audit["scope"] == "evaluation_only", "The snapshot is reserved for evaluation")
    check(audit["format"] == 2 and audit["source"] == "google-deepmind/formal-conjectures",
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
            current = git(source, "cat-file", "blob", f"{audit['unchanged_at']}:{path}")
            check(current == raw, f"Earlier audit is stale for {path}")
            lines = raw.decode().splitlines()
        for row in record["theorems"]:
            name = row["name"]
            check(name not in records, f"Duplicate declaration {name}")
            records[name] = row
            check(row["result"] in ("upstream", "local", "external", "unfilled"), f"Bad result for {name}")
            before = set(row["source_axioms"])
            check(before <= ALLOWED | {"sorryAx"}, f"Unreported source axiom for {name}")
            check(("sorryAx" in before) == (row["result"] != "upstream"),
                  f"Source status mismatch for {name}")
            if source is not None:
                line = lines[row["line"] - 1]
                check(line.startswith("theorem ") and name.endswith("." + line.split()[1]),
                      f"Unexpected source line for {name}")
    counts = Counter(row["result"] for row in records.values())
    check(counts == audit["results"] == {"upstream": 16, "local": 3, "external": 4, "unfilled": 31},
          "Unexpected theorem counts")
    if source is not None:
        git(source, "merge-base", "--is-ancestor", audit["commit"], audit["unchanged_at"])
        delta = git(source, "diff", "--no-ext-diff", "--name-only", audit["baseline"],
                    audit["commit"], "--", "*.lean").decode().splitlines()
        check(set(delta) == paths, "The inventory does not match the upstream diff")
    check_provenance(root, audit, source, erdos, gaschutz)
    check({name for name, row in records.items() if row["result"] == "external"} == BRIDGES.keys(),
          "Wrong statements attributed to the external solutions")
    for name, module in BRIDGES.items():
        row = records[name]
        check(row["module"] == module and row["proof_name"] == name.replace(
            "NonInnerAutomorphism.", "PalGaschutz."), f"Invalid proof link for {name}")
    raw = (root / "certificates.json").read_bytes().replace(b"\r\n", b"\n")
    check(sha(raw) == audit["certificates_sha256"], "Certificate file changed")
    certificates = json.loads(raw)
    passed = {row["proof_name"] if name in BRIDGES else name for name, row in records.items()
              if row["result"] != "unfilled"}
    check(audit["checks"] == {"CheckFC01": 19, "CheckFC02": 4}, "Missing verification root")
    check([(r["name"], r["test"]) for r in certificates[19:]] == [
        (records[name]["proof_name"], "RecurDeepMind" + name) for name in BRIDGES
    ], "Incorrect external statement reference")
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
    roots = built - {m for row in audit["modules"] for m in row["imports"]}
    check(len(built) == 15 and roots == audit["checks"].keys(), "Bad module closure")
    fresh = audit["fresh_kernel"]
    if fresh is not None:
        check(set(fresh["via"]) == roots and fresh["exit"] == 0, "Incomplete kernel replay")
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
        offset = 0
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
            if name in audit["checks"]:
                count = audit["checks"][name]
                got = [json.loads(s[5:]) for s in run.stdout.splitlines() if s.startswith("CERT ")]
                check(got == expected[offset:offset + count] and f"CHECKED {count}" in run.stdout,
                      "Recompiled certificates differ from the release")
                offset += count
            subprocess.run(["leanchecker", "-v", name], cwd=HERE, env=env, check=True)
        check(offset == len(expected), "Missing Lean checks")
        if fresh:
            for name in audit["checks"]:
                subprocess.run(["leanchecker", "-v", "--fresh", name], cwd=HERE,
                               env=env, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, help="Local full Git clone of Formal Conjectures")
    parser.add_argument("--erdos-source", type=Path, help="Local Git checkout of palomar-erdos-1085")
    parser.add_argument("--gaschutz-source", type=Path, help="Local Git checkout of the Gaschütz proof")
    parser.add_argument("--lean", action="store_true", help="Compile and replay all 15 modules")
    parser.add_argument("--fresh", action="store_true", help="Also replay the entire import closure")
    parser.add_argument("--mathlib", type=Path, default=HERE / ".lake/packages/mathlib",
                        help="Git checkout of Mathlib in the configured Lean environment")
    args = parser.parse_args()
    audit, certificates = validate(HERE, args.source, args.erdos_source, args.gaschutz_source)
    print("Inventory verified. 54 targets, 16 upstream, 3 local, 4 external, 31 unfilled.")
    if args.lean or args.fresh:
        compile_lean(audit, certificates, args.mathlib, args.fresh)
        print("Recompiled and replayed 23 exact statements.")
        if args.fresh:
            print("Fresh kernel replay of both roots completed.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, subprocess.CalledProcessError, ValueError, KeyError) as error:
        sys.exit(f"Verification failed. {error}")
