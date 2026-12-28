#!/usr/bin/env python3
"""Audit and compare a pinned Singularity Index release using the standard library."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import statistics
import tempfile
from urllib.request import urlopen
import zipfile

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "configs" / "singularity_index.json"
ORIGIN = "https://singularityindex.xyz/"
INPUTS = {"index.json", "benchmarks.csv", "sources.csv", "models.csv",
          "scores.csv", "observations.csv", "raw.zip"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def pin():
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    require(cfg["source"] == ORIGIN and set(cfg["files"]) == INPUTS, "Unexpected source list")
    require(cfg["use"] == "evaluation_only", "Expected an evaluation snapshot")
    return cfg


def verify_file(path, meta):
    require(path.is_file() and not path.is_symlink(), f"Absent or linked input {path.name}")
    require(path.stat().st_size == meta["bytes"], f"Size mismatch for {path.name}")
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    require(digest.hexdigest() == meta["sha256"], f"SHA-256 mismatch for {path.name}")


def fetch(directory):
    cfg = pin()
    directory.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=directory) as tmp:
        for name, meta in cfg["files"].items():
            dest = directory / name
            if dest.exists() or dest.is_symlink():
                verify_file(dest, meta)
                continue
            staged = Path(tmp) / name
            with urlopen(ORIGIN + "data/" + name, timeout=90) as response:
                require(response.geturl().startswith(ORIGIN), "Unexpected redirect")
                with staged.open("xb") as stream:
                    length = 0
                    for data in iter(lambda: response.read(2**18), b""):
                        length += len(data)
                        require(length <= meta["bytes"], f"Snapshot changed for {name}")
                        stream.write(data)
            verify_file(staged, meta)
        for f in Path(tmp).iterdir():
            require(not (directory / f.name).exists(), f"Already exists {f.name}")
            f.rename(directory / f.name)


def rows(file):
    with file.open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def distinct(records, key):
    table = {}
    for record in records:
        identifier = record[key]
        require(identifier and identifier not in table, f"Duplicate or empty {key} {identifier}")
        table[identifier] = record
    return table


def audit_tables(directory, data):
    """Check the seven exports against one another without extracting the ZIP."""
    models = distinct(data["models"], "id")
    benchmarks = distinct(data["benchmarks"], "id")
    sources = distinct(data["benchmarks"] + data["alternates"], "id")
    for name, items in [("benchmarks", benchmarks), ("sources", sources), ("models", models)]:
        codes = distinct(rows(directory / (name + ".csv")), "id")
        require(codes.keys() == items.keys(), f"{name} identifiers differ")
        for key, record in items.items():
            fields = ("name", "n", "si", "ranked", "lab") if name == "models" else (
                "name", "rows", "included", "siWeight", "slope", "eci")
            for field in fields:
                value = record.get(field)
                require(codes[key][field] == ("" if value is None else str(value)),
                        f"Cross-export mismatch at {key} {field}")
    counts = Counter(x["benchmarkId"] for x in rows(directory / "observations.csv"))
    require(set(counts) <= sources.keys(), "Observations have an unknown source")
    require(sum(counts.values()) == data["total"], "Observation count mismatch")
    require(all(counts[k] == s["rows"] for k, s in sources.items()), "Source count mismatch")
    with zipfile.ZipFile(directory / "raw.zip") as archive:
        require(len(archive.namelist()) == len(set(archive.namelist())), "Duplicate ZIP members")
        require(set(archive.namelist()) == {k + ".csv" for k in counts}, "Unexpected ZIP layout")
        require(archive.testzip() is None, "ZIP CRC check failed")
        for key, count in counts.items():
            with archive.open(key + ".csv") as f:
                stream = io.TextIOWrapper(f, encoding="utf-8-sig", newline="")
                raw = Counter(x["benchmarkId"] for x in csv.DictReader(stream))
                require(raw == {key: count}, f"Incorrect raw counts for {key}")
    found = set()
    used = 0
    for r in rows(directory / "scores.csv"):
        b, m = r["benchmark"], r["model"]
        require((b, m) not in found and b in benchmarks and m in models, f"Bad pair {(b, m)}")
        found.add((b, m))
        expected = data["scores"].get(b, {}).get(m)
        require(expected is not None and 0 <= expected <= 1 and expected == float(r["normalized"]),
                f"Score mismatch for {(b, m)}")
        require(str(benchmarks[b]["included"]) == r["included"], "Eligibility mismatch")
        if benchmarks[b]["included"]:
            require(float(r["siWeight"]) == benchmarks[b]["siWeight"], "Wrong weight")
            used += 1
    require(len(found) == sum(map(len, data["scores"].values())), "Missing score pairs")
    return dict(models=len(models), benchmarks=len(benchmarks), alternates=len(data["alternates"]),
                observations=sum(counts.values()), normalized_pairs=len(found), active_pairs=used,
                raw_csv_files=len(counts), no_raw_rows=sorted(set(sources) - set(counts)))


def scaled_weights(benchmarks):
    """Recompute both global reweighting steps, preserving total weight at each step."""
    raw = {b["id"]: (b["quality"] / 100)**2 * (0.25 if b["olderVersion"] else 1.0)
           for b in benchmarks}
    for b in benchmarks:
        require(math.isclose(raw[b["id"]], b["baseWeight"], abs_tol=1e-12), "Base weight mismatch")
    weights = raw
    for field in ("categoryFactor", "organizationFactor"):
        def groups(b):
            return b["categories"] if field == "categoryFactor" else [b["organization"]]
        totals = defaultdict(float)
        for b in benchmarks:
            for g in groups(b):
                totals[g] += weights[b["id"]]
        temporary = {}
        for b in benchmarks:
            labs = groups(b)
            factor = sum(totals[g] ** (-0.25) for g in labs) / len(labs)
            temporary[b["id"]] = weights[b["id"]] * factor
        scale = sum(raw.values()) / sum(temporary.values())
        updated = {k: v * scale for k, v in temporary.items()}
        for b in benchmarks:
            k = b["id"]
            require(math.isclose(updated[k], weights[k] * b[field], abs_tol=1e-11),
                    f"Weight check failed for {k} {field}")
        weights = updated
    for b in benchmarks:
        require(math.isclose(weights[b["id"]], b["siWeight"], abs_tol=1e-11),
                f"Final weight mismatch for {b['id']}")
    return weights


def fit(samples):
    """Use the published coarse grid followed by 201 hundredth-point candidates."""
    if not samples:
        return None
    terms = [(b["slope"], b["eci"], b["siWeight"], y) for b, y in samples]
    def loss(x):
        total = 0.0
        for slope, center, weight, observed in terms:
            z = max(-700, min(700, slope * (x - center)))
            error = 1 / (1 + math.exp(-z)) - observed
            total += weight * error * error
        return total
    best = min(range(301), key=loss)
    if best in (0, 300):
        return None
    return min(range((best - 1) * 100, (best + 1) * 100 + 1),
               key=lambda t: loss(t / 100)) / 100


def samples_by_model(data):
    out = defaultdict(list)
    for b in data["benchmarks"]:
        if b["included"]:
            for m, score in data["scores"].get(b["id"], {}).items():
                out[m].append((b, score))
    return out


def omit_groups(samples, baseline, by_test=False):
    """Recompute on every observed group omission, without recalibrating the curves."""
    def labels(b):
        return [b["id"]] if by_test else b["categories"]
    groups = sorted({key for b, _ in samples for key in labels(b)})
    tests = {}
    for group in groups:
        reduced = [(b, y) for b, y in samples if group not in labels(b)]
        score = fit(reduced)
        if score is not None:
            tests[group] = score
    if not tests:
        return None
    worst = max(tests, key=lambda key: abs(tests[key] - baseline))
    return dict(groups=len(groups), scored_groups=len(tests), minimum=min(tests.values()),
                maximum=max(tests.values()), worst_group=worst,
                max_shift=round(abs(tests[worst] - baseline), 2))


def audit(directory, sensitivity=False):
    cfg = pin()
    for name, meta in cfg["files"].items():
        verify_file(directory / name, meta)
    data = json.loads((directory / "index.json").read_text(encoding="utf-8"))
    require(data["date"] == cfg["date"], "Date mismatch")
    report = audit_tables(directory, data)
    active = [b for b in data["benchmarks"] if b["included"]]
    weights = scaled_weights(active)
    report.update(date=data["date"], active_benchmarks=len(active),
                  total_weight=round(sum(weights.values()), 7),
                  categories=len({g for b in active for g in b["categories"]}))
    samples = samples_by_model(data)
    changes = []
    ranked = 0
    numeric = 0
    count20 = 0
    for model in data["models"]:
        subset = samples.get(model["id"], [])
        require(model["n"] == len(subset), f"Wrong coverage for {model['id']}")
        score = fit(subset)
        require(score == model["si"], f"{model['id']} refit {score}, published {model['si']}")
        require(model["ranked"] == (score is not None and len(subset) >= 5), "Ranking mismatch")
        numeric += int(score is not None)
        ranked += int(model["ranked"])
        if score is not None and len(subset) >= 20:
            count20 += 1
            if sensitivity:
                check = omit_groups(subset, score)
                require(check and check["groups"] == check["scored_groups"], "Undefined omission")
                changes.append(check["max_shift"])
    report.update(ranked=ranked, with_score=numeric, with_twenty=count20,
                  without_score=len(data["models"]) - numeric)
    if sensitivity:
        report["category_omission"] = dict(models=len(changes), under_one=sum(x < 1 for x in changes),
                                            median=round(statistics.median(changes), 3), maximum=max(changes))
    return report


def compare(directory, ids):
    meta = pin()["files"]["index.json"]
    verify_file(directory / "index.json", meta)
    data = json.loads((directory / "index.json").read_text(encoding="utf-8"))
    models = distinct(data["models"], "id")
    samples = samples_by_model(data)
    require(ids and len(ids) == len(set(ids)), "Specify distinct model IDs")
    for m in ids:
        require(m in models, f"Unknown model ID {m}")
    common = set.intersection(*({b["id"] for b, _ in samples[m]} for m in ids))
    rows_out = []
    for m in ids:
        model = models[m]
        subset = samples[m]
        score = fit(subset)
        paired = [(b, y) for b, y in subset if b["id"] in common]
        require(score == model["si"], f"Published score differs for {m}")
        rows_out.append(dict(id=m, lab=model["lab"], results=len(subset), published=score,
                             ranked=model["ranked"], lower90=model.get("siLo"), upper90=model.get("siHi"),
                             shared_results=len(paired),
                             shared_only=fit(paired) if len(paired) >= 5 else None,
                             omit_one=omit_groups(subset, score, True) if model["ranked"] else None))
    return dict(date=data["date"], models=rows_out, shared_benchmarks=sorted(common))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("fetch", "audit", "compare"))
    parser.add_argument("models", nargs="*")
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--sensitivity", action="store_true")
    args = parser.parse_args()
    if args.action != "compare" and args.models:
        parser.error("Only compare accepts model IDs")
    if args.sensitivity and args.action != "audit":
        parser.error("--sensitivity applies to audit")
    if args.action == "fetch":
        fetch(args.data)
        result = {"verified_files": len(INPUTS), "date": pin()["date"]}
    elif args.action == "audit":
        result = audit(args.data, args.sensitivity)
    else:
        result = compare(args.data, args.models)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
