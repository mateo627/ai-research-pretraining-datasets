"""Check the December 20 metadata. Git inspection and Lean inspection are opt-in."""
from __future__ import annotations

import argparse
import csv
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
STANDARD = {"propext", "Classical.choice", "Quot.sound"}
SOURCE = "google-deepmind/formal-conjectures"
PREVIOUS = "a7990fd952c136995473b4196aeb42fbe4eed81b"
CURRENT = "e688457d92e4b8e29c5b1d9929df72c01d00191a"


def check(condition, detail):
    if not condition:
        raise ValueError(detail)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def classify(names):
    if "sorryAx" in names:
        return "admitted"
    return "standard" if set(names) <= STANDARD else "extra"


def pathkey(path):
    p = PurePosixPath(path)
    check(path and not p.is_absolute() and ".." not in p.parts and str(p) == path
          and "\\" not in path and not path.startswith("-"), f"Unsafe path {path!r}")
    return path


def by_path(items):
    result = {pathkey(r["path"]): r for r in items}
    check(len(items) == len(result), "Duplicate module path")
    return result


def validate(root=HERE, check_inventory=True):
    doc = read(root / "snapshot.json")
    check((doc["source"], doc["previous"], doc["revision"], doc["scope"]) ==
          (SOURCE, PREVIOUS, CURRENT, "evaluation_only"), "Incorrect source, revision or role")
    check(doc["commits"] == 161, "Incorrect commit count")
    check(doc["lean"] == "4.37.0" and doc["upstream_lean"] == "4.34.1", "Incorrect toolchain")
    check(doc["lean_commit"] == "8ace68f13a4e75a6379035dc8cb6366221ca8c1d"
          and doc["mathlib"] == "b19a33db3379b26e9dd8e640ee93c4f0548fca0a", "Incorrect pins")
    check(set(doc["sha256"]) == {"paths.tsv", "modules.tsv", "targets.tsv",
                                  "compatibility.patch", "Inspect.lean.in"}, "Missing evidence")
    for file, digest in doc["sha256"].items():
        check(sha256((root / file).read_bytes()).hexdigest() == digest, f"Changed file {file}")
    paths = by_path(rows(root / "paths.tsv"))
    modules = by_path(rows(root / "modules.tsv"))
    targets = rows(root / "targets.tsv")
    check(Counter(r["change"] for r in paths.values()) == {"M": 164, "A": 105}, "Change counts")
    for path, row in paths.items():
        check(bool(row["before"]) == (row["change"] == "M"), "Missing prior Git object")
        check(row["after"] != row["before"], "Unchanged object listed as a change")
        for col in ("before", "after"):
            if row[col]:
                check(re.fullmatch("[0-9a-f]{40}", row[col]), f"Malformed object for {path}")
        check(re.fullmatch("[0-9a-f]{64}", row["sha256"]), f"Malformed hash for {path}")
    changed = {p for p in paths if p.endswith(".lean")}
    erdos = {p for p in changed if re.fullmatch(r"FormalConjectures/ErdosProblems/\d+\.lean", p)}
    check(len(erdos) == 118 and sum(paths[p]["change"] == "A" for p in erdos) == 28, "Erdős counts")
    check(len(changed) == 265 and len(modules) == 557 and changed <= modules.keys(), "Module counts")
    ports = set()
    for i, (path, row) in enumerate(modules.items(), 1):
        check(row["order"] == str(i) and row["built"] == "Pass", f"Build order or status at {path}")
        check(path.endswith(".lean") and re.fullmatch("[0-9a-f]{40}", row["blob"]), "Bad module")
        for col in ("original", "compiled"):
            check(re.fullmatch("[0-9a-f]{64}", row[col]), f"Invalid digest for {path}")
        if path in changed:
            check(row["blob"] == paths[path]["after"] and row["original"] == paths[path]["sha256"],
                  f"Source version mismatch for {path}")
        if row["original"] != row["compiled"]:
            ports.add(path)
        check(bool(row["port"]) == (path in ports), "Missing or unexpected compatibility note")
    patch = (root / "compatibility.patch").read_text(encoding="utf-8")
    check(ports == set(re.findall(r"^\+\+\+ b/(.+)$", patch, re.M))
          and len(ports) == 17 and len(ports & changed) == 6, "Port set")
    seen = set()
    for r in targets:
        check(r["name"] and r["name"] not in seen, "Duplicate declaration")
        seen.add(r["name"])
        check(r["path"] in changed and r["compiled_line"].isdigit(), "Wrong declaration location")
        check(r["role"] == "evaluation_only", "Wrong data split")
        check(classify(r["axioms"].split()) == r["status"], f'Incorrect axiom label for {r["name"]}')
    check(Counter(r["status"] for r in targets) == {"standard": 430, "admitted": 900, "extra": 1},
          "Axiom totals")
    check([r["name"] for r in targets if r["status"] == "extra"] == ["Erdos829.sumRep_cubes_taxicab"],
          "Wrong extra dependency")
    batches = [p for batch in doc["batches"] for p in batch]
    check(set(batches) == changed and len(batches) == len(changed), "Bad inspection batches")
    if check_inventory:
        pins = read(root.parents[2] / "configs" / "formal_sources.json")["repositories"]
        pin, = [r for r in pins if r["source"] == SOURCE]
        check((pin["revision"], pin["tree"]) == (CURRENT, doc["tree"]), "Current inventory drift")
        prior = read(root.parent / "2026-12-16" / "audit.json")
        check(prior["commit"] == PREVIOUS and prior["lean"] == "4.36.0", "Prior inventory drift")
        prior_changed = {r["file"]: r["blob"] for r in prior["files"] if r["file"] in paths}
        check(prior_changed == {p: paths[p]["before"] for p in (
            "FormalConjectures/ErdosProblems/635.lean",
            "FormalConjectures/Wikipedia/NonInnerAutomorphism.lean",
        )}, "Historical source overlap")
    return doc, paths, modules, targets


def git_audit(repo, doc, paths, modules):
    """Compare against local Git objects without checking out files or contacting a remote."""
    def git(*args, payload=None):
        return subprocess.run(["git", "--no-lazy-fetch", "-C", str(repo), *args], input=payload,
                              capture_output=True, check=True).stdout

    check(git("rev-parse", CURRENT + "^{tree}").decode().strip() == doc["tree"], "Wrong root tree")
    git("merge-base", "--is-ancestor", PREVIOUS, CURRENT)
    check(int(git("rev-list", "--count", PREVIOUS + ".." + CURRENT)) == 161, "History mismatch")

    def objects(revision):
        result = {}
        for entry in git("ls-tree", "-r", "-z", revision).split(b"\0"):
            if entry:
                meta, name = entry.split(b"\t", 1)
                result[name.decode()] = meta.split()[2].decode()
        return result

    old, new = objects(PREVIOUS), objects(CURRENT)
    check({p for p in old.keys() | new.keys() if old.get(p) != new.get(p)} == set(paths), "File delta")
    want = {}
    for name, row in paths.items():
        check((old.get(name, ""), new[name]) == (row["before"], row["after"]), "Change mismatch")
        want[new[name]] = row["sha256"]
    for name, row in modules.items():
        check(new[name] == row["blob"], "Dependency object mismatch")
        want[new[name]] = row["original"]
    data = git("cat-file", "--batch", payload="".join(k + "\n" for k in want).encode())
    pos = 0
    for oid, expected in want.items():
        line_end = data.index(b"\n", pos)
        found, kind, size = data[pos:line_end].split()
        check(found.decode() == oid and kind == b"blob", "Source blob missing")
        pos = line_end + 1
        check(sha256(data[pos:pos+int(size)]).hexdigest() == expected, f"Blob mismatch for {oid}")
        pos += int(size) + 1
    check(len(data) == pos, "Unconsumed source bytes")


def module_name(path):
    return ".".join(p if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_']*", p) else "«" + p + "»"
                    for p in path[:-5].split("/"))


def inspect_build(build, compiled, doc, modules, targets, root=HERE):
    """Use an isolated environment for this step. Importing Lean modules can execute code."""
    version = subprocess.check_output(["lean", "--version"], text=True)
    check(doc["lean_commit"][:12] in version and doc["lean"] in version, "Wrong Lean")
    for f, r in modules.items():
        check(sha256((compiled / f).read_bytes()).hexdigest() == r["compiled"], f"Source drift in {f}")
        check((build / (f[:-5] + ".olean")).is_file(), f"Missing module {f}")
    template = (root / "Inspect.lean.in").read_text(encoding="utf-8")
    env = dict(os.environ, LEAN_PATH=str(build.resolve()) + os.pathsep + os.environ.get("LEAN_PATH", ""))
    actual = {}
    with tempfile.TemporaryDirectory() as tmp:
        for batch in doc["batches"]:
            names = list(map(module_name, batch))
            code = (template.replace("IMPORT_LIST", "".join("import " + m + "\n" for m in names))
                    .replace("MODULE_LIST", ", ".join(chr(96) + m for m in names)))
            (Path(tmp) / "Inspect.lean").write_text(code, encoding="utf-8")
            lines = subprocess.check_output(["lean", "-j1", "Inspect.lean"],
                                            cwd=tmp, env=env, text=True).splitlines()
            check("AUDIT_OK" in lines, "Lean inspection incomplete")
            for text in lines:
                if not text.startswith("DECL "):
                    continue
                d = json.loads(text[5:])
                if d["kind"] != "theorem" or d["private"] or d["internal"] or not d["range"]:
                    continue
                check(d["name"] not in actual, "Duplicate Lean declaration")
                actual[d["name"]] = (d["module"], d["range"][4], sorted(d["axioms"]))
    expected = {r["name"]: (module_name(r["path"]), int(r["compiled_line"]), sorted(r["axioms"].split()))
                for r in targets}
    differences = sorted(n for n in expected.keys() | actual.keys() if actual.get(n) != expected.get(n))
    check(not differences, f"Re-extracted declarations differ in {len(differences)} targets {differences[:3]}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--git", type=Path, help="Check both pinned revisions in a local repository")
    parser.add_argument("--build", type=Path, help="Inspect a prepared Lean build")
    parser.add_argument("--sources", type=Path, help="Directory of the corresponding compatible sources")
    args = parser.parse_args()
    info, delta, build_order, catalog = validate()
    print("Verified 269 paths, 557 build records and 1,331 evaluation targets.")
    if args.git:
        git_audit(args.git, info, delta, build_order)
        print("Compared both Git trees and all archived source hashes.")
    if args.build or args.sources:
        if not args.build or not args.sources:
            parser.error("--build and --sources must be supplied together")
        inspect_build(args.build, args.sources, info, build_order, catalog)
        print("Lean confirmed all public theorem names, locations and axiom sets.")
