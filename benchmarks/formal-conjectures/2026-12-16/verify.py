"""Validate the release offline, then optionally compile and replay the proved subset."""
import argparse
import csv
import io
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
        "cd2e1b10951332cc0f533d8eee903f7e3f3f5f07", "Apache-2.0", "LICENSE-APACHE-1",
        "c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4"),
    "nyapicom/erdos80-books": (
        "183e09574ef78698bcb6ebf122024bab07c2e0cb", "Apache-2.0", "LICENSE-APACHE-1",
        "c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4"),
    "VictorLiwentao/fc-palomar-proofs": (
        "b452164b17ccd6ed00110e9610a3cc023611d326", "Apache-2.0", "LICENSE-APACHE-2",
        "cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30"),
    "ChironTheCentaur/formal-conjectures-proofs": (
        "552bee2e566a8321f057abaec9b8db381177a40c", "Apache-2.0", "LICENSE-APACHE-2",
        "cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30"),
    "yooeonwoo/casas-alvero-lean": (
        "f73d9ed237c4411922628a9a533c1895023e2e69", "Apache-2.0", "LICENSE-APACHE-1",
        "c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4"),
}
PROOF_FILES = {
    "Erdos1085.Defs": (0, "Erdos1085/Defs.lean"),
    "Erdos1085.LowerD2": (0, "Erdos1085/LowerD2.lean"),
    "Erdos1085.LowerD4Lenz": (0, "Erdos1085/LowerD4Lenz.lean"),
    "PalGaschutz": (1, "Solution.lean"),
    "Erdos80Books.Basic": (2, "Erdos80Books/Basic.lean"),
    "Erdos80Books.Counting": (2, "Erdos80Books/Counting.lean"),
    "Erdos80Books.Proof": (2, "Erdos80Books/Proof.lean"),
    "Pal80Imports": (2, "Erdos80Books.lean"),
    "Pal80Solution": (2, "Solution.lean"),
    "PalPacking": (3, "FCPalomar/SauerSpencer/Solution.lean"),
    "PalCasasPrime": (4, "FormalConjecturesProofs/CasasAlveroFC.lean"),
    "PalCounter.Defs": (5, "CasasAlvero/Defs.lean"),
    "PalCounter.Counterexample": (5, "CasasAlvero/Counterexample.lean"),
}
BRIDGES = {
    "Erdos1085.erdos_1085.variants.lower_d2": (
        "Erdos1085.LowerD2", "Erdos1085.erdos_1085.variants.lower_d2"),
    "Erdos1085.erdos_1085.variants.lower_d4_lenz": (
        "Erdos1085.LowerD4Lenz", "Erdos1085.erdos_1085.variants.lower_d4_lenz"),
    "NonInnerAutomorphism.gaschutz_non_inner_p_power_automorphism": (
        "PalGaschutz", "PalGaschutz.gaschutz_non_inner_p_power_automorphism"),
    "NonInnerAutomorphism.gaschutz_hasNonInnerAut_of_card_gt_prime": (
        "PalGaschutz", "PalGaschutz.gaschutz_hasNonInnerAut_of_card_gt_prime"),
    "Erdos80.erdos_80.parts.i": (
        "Pal80Solution", "Erdos80Books.erdos_80_parts_i"),
    "BollobasEldridgeCatlinConjecture.bollobas_eldridge_catlin_conjecture.variants.sauer_spencer": (
        "PalPacking", "PalPacking.bollobas_eldridge_catlin_conjecture.variants.sauer_spencer"),
    "CasasAlvero.casas_alvero.prime_power": (
        "PalCasasPrime", "PalCasasPrime.casas_alvero.prime_power"),
    "CasasAlvero.casas_alvero.double_prime_power": (
        "PalCasasPrime", "PalCasasPrime.casas_alvero.double_prime_power"),
    "CasasAlvero.casas_alvero.positive_char_counterexample": (
        "PalCounter.Counterexample", "PalCounter.casas_alvero.positive_char_counterexample"),
}
SOURCE_FLAGS = ("erdos", "gaschutz", "erdos80", "packing", "prime", "counter")
EXPECTED_CHECKS = {"CheckFC01": 19, "CheckFC02": 4, "CheckFC03": 19}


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


def check_provenance(root, audit, source, external):
    repositories = audit["proof_repositories"]
    check(repositories.keys() == PROOFS.keys(), "Missing external proof source")
    clones = dict(zip(PROOFS, external))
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
        if name in PROOF_FILES:
            index, path = PROOF_FILES[name]
            repo = tuple(PROOFS)[index]
            check(row["repository"] == repo and row["revision"] == PROOFS[repo][0]
                  and row["upstream_file"] == path, f"Wrong proof revision for {name}")
            linked.add(name)
            directory = clones[repo]
        elif row.get("repository") == audit["source"]:
            check(row["revision"] == audit["commit"], f"Bad support revision for {name}")
            directory = source
        else:
            check(name in set(EXPECTED_CHECKS) | {"FcCases635"} and not row["upstream_file"],
                  f"Missing source for {name}")
            continue
        if directory is not None:
            ref = row["revision"] + ":" + row["upstream_file"]
            raw = git(directory, "cat-file", "blob", ref)
            obj = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
            check(sha(raw) == row["upstream_sha256"] and obj == row["upstream_blob"],
                  f"Unmatched original in {name}")
    check(linked == set(PROOF_FILES), "Proof module set mismatch")


def compare_terms(root, audit, records, certificates):
    raw = (root / "terms.json").read_bytes().replace(b"\r\n", b"\n")
    check(sha(raw) == audit["terms_sha256"], "Term evidence changed")
    terms = json.loads(raw)
    check(len(terms) == 68, "Unexpected term count")
    seen = set()
    counts = Counter()
    matches = {}
    for term in terms:
        key = term["name"]
        pair = term["check"], key
        check(pair not in seen and term["check"] in EXPECTED_CHECKS, "Invalid comparison keys")
        seen.add(pair)
        check(re.fullmatch("[0-9a-f]{64}", term["source_sha256"])
              and term["source_sha256"] == term["checked_sha256"],
              f"Different elaborated expressions for {key}")
        if term["theorem"] is True:
            check(key in records and key not in matches, f"Unexpected comparison for {key}")
            counts[term["check"]] += 1
            matches[key] = term
        else:
            check(term["theorem"] is False and key not in records, f"Wrong term kind for {key}")
    check(counts == EXPECTED_CHECKS, "Incomplete statement comparisons")
    offset = 0
    for group, n in EXPECTED_CHECKS.items():
        subset = [r for r in matches.values() if r["check"] == group]
        pairs = [(records[t["name"]].get("proof_name", t["name"]), t["reference"]) for t in subset]
        check(pairs == [(c["name"], c["test"]) for c in certificates[offset:offset + n]],
              f"Proof and original terms do not match for {group}")
        offset += n
    return matches


def check_catalog(root, audit, matches):
    data = (root / "statements.csv").read_bytes().replace(b"\r\n", b"\n")
    check(sha(data) == audit["statements_sha256"], "Catalog hash mismatch")
    rows = list(csv.reader(io.StringIO(data.decode())))
    check(rows.pop(0) == ["domain", "subdomain", "statement", "status", "source", "proof",
                          "proof_file", "proof_repository", "check", "split"], "Bad catalog columns")
    modules = {r["module"]: r for r in audit["modules"]}
    expected = []
    for file in audit["files"]:
        for t in file["theorems"]:
            url = (f"https://github.com/{audit['source']}/blob/{audit['commit']}/"
                   f"{file['file']}#L{t['line']}")
            name = t["name"]
            if t["result"] == "unfilled":
                check(name not in matches and "module" not in t, "Unfilled entry has a proof")
                proof = ["", "", "", ""]
            else:
                m = modules[t["module"]]
                origin = (f"https://github.com/{m['repository']}/tree/{m['revision']}"
                          if m.get("repository") else "local")
                if t["result"] == "upstream":
                    check(m["upstream_file"] == file["file"], f"Wrong upstream file for {name}")
                if t["result"] == "local":
                    check(t["module"] == "FcCases635", f"Wrong local proof for {name}")
                proof = [t.get("proof_name", name), module_path(t["module"]).as_posix(), origin,
                         matches[name]["check"]]
            expected.append([file["domain"], file["subdomain"], name, t["result"], url,
                             *proof, audit["scope"]])
    check(rows == expected, "Catalog and proof inventory disagree")


def validate(root=HERE, source=None, erdos=None, gaschutz=None, erdos80=None,
             packing=None, prime=None, counter=None):
    audit = json.loads((root / "audit.json").read_text(encoding="utf-8"))
    check(audit["scope"] == "evaluation_only", "The snapshot is reserved for evaluation")
    check(audit["format"] == 3 and audit["source"] == "google-deepmind/formal-conjectures",
          "Unexpected source or schema")
    check(audit["commit"] == "a7990fd952c136995473b4196aeb42fbe4eed81b"
          and audit["baseline"] == "6d4b1f312c615f635929deee443bc13ca01d6110"
          and audit["initial_commit"] == "e7cc25ef7907e85531f9d50f775cf9f341359c46", "Unexpected source revisions")
    check(len(audit["files"]) == 13, "Unexpected source file count")
    records = {}
    paths = set()
    for i, record in enumerate(audit["files"]):
        path = record["file"]
        check(path not in paths, "Duplicate source file")
        paths.add(path)
        if source is not None:
            raw = git(source, "cat-file", "blob", f"{audit['commit']}:{path}")
            check(sha(raw) == record["sha256"], f"Source SHA-256 mismatch in {path}")
            blob = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
            check(blob == record["blob"], f"Git blob mismatch in {path}")
            if i < 9:
                initial = git(source, "cat-file", "blob", f"{audit['initial_commit']}:{path}")
                check(initial == raw, f"Earlier audit is stale for {path}")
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
                check(line.startswith(("theorem ", "lemma ")) and name.endswith("." + line.split()[1]),
                      f"Unexpected source line for {name}")
    counts = Counter(row["result"] for row in records.values())
    check(counts == audit["results"] == {"upstream": 30, "local": 3, "external": 9, "unfilled": 38},
          "Unexpected theorem counts")
    if source is not None:
        git(source, "merge-base", "--is-ancestor", audit["initial_commit"], audit["commit"])
        delta = git(source, "diff", "--no-ext-diff", "--name-only", audit["baseline"],
                    audit["commit"], "--", "*.lean").decode().splitlines()
        check(set(delta) == paths, "The inventory does not match the upstream diff")
    check_provenance(root, audit, source, (erdos, gaschutz, erdos80, packing, prime, counter))
    check({name for name, row in records.items() if row["result"] == "external"} == BRIDGES.keys(),
          "Wrong statements attributed to the external solutions")
    for name, link in BRIDGES.items():
        row = records[name]
        check((row["module"], row["proof_name"]) == link, f"Invalid proof link for {name}")
    raw = (root / "certificates.json").read_bytes().replace(b"\r\n", b"\n")
    check(sha(raw) == audit["certificates_sha256"], "Certificate file changed")
    certificates = json.loads(raw)
    passed = {row["proof_name"] if name in BRIDGES else name for name, row in records.items()
              if row["result"] != "unfilled"}
    check(audit["checks"] == EXPECTED_CHECKS, "Missing verification root")
    check({c["name"] for c in certificates} == passed and len(certificates) == len(passed),
          "Certificate coverage mismatch")
    for row in certificates:
        check(row["kernel_defeq"] is True, "Missing type equality")
        check(set(row["axioms"] + row["test_axioms"]) <= ALLOWED,
              f"Unexpected proof axiom for {row['name']}")
    matches = compare_terms(root, audit, records, certificates)
    check_catalog(root, audit, matches)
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
    check(len(built) == 31 and roots == audit["checks"].keys(), "Bad module closure")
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
            # Load shared dependencies only once.
            wrapper = Path(tmp) / "CheckAll.lean"
            wrapper.write_text("".join(f"import {name}\n" for name in audit["checks"]),
                               encoding="utf-8")
            subprocess.run(["lean", "-j", "1", "-o", "CheckAll.olean", wrapper.name],
                           cwd=tmp, env=env, check=True)
            subprocess.run(["leanchecker", "-v", "--fresh", "CheckAll"], cwd=tmp,
                           env=env, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, help="Local full Git clone of Formal Conjectures")
    for flag, repo in zip(SOURCE_FLAGS, PROOFS):
        parser.add_argument(f"--{flag}-source", type=Path, help=f"Local Git clone of {repo}")
    parser.add_argument("--lean", action="store_true", help="Compile and replay all 31 modules")
    parser.add_argument("--fresh", action="store_true", help="Also replay the entire import closure")
    parser.add_argument("--mathlib", type=Path, default=HERE / ".lake/packages/mathlib",
                        help="Git checkout of Mathlib in the configured Lean environment")
    args = parser.parse_args()
    audit, certificates = validate(HERE, args.source, *(getattr(args, f + "_source") for f in SOURCE_FLAGS))
    print("Inventory verified. 80 targets, 30 upstream, 3 local, 9 external, 38 unfilled.")
    if args.lean or args.fresh:
        compile_lean(audit, certificates, args.mathlib, args.fresh)
        print("Recompiled and replayed 42 exact statements.")
        if args.fresh:
            print("Fresh kernel replay of all three roots completed.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, subprocess.CalledProcessError, ValueError, KeyError) as error:
        sys.exit(f"Verification failed. {error}")
