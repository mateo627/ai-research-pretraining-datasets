"""Validate the published research snapshot without loading data or model code."""

import csv
import hashlib
import json
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent


def rows(name):
    with (HERE / (name + ".csv")).open(encoding="utf-8", newline="") as fp:
        return list(csv.DictReader(fp))


def read_json(name):
    return json.loads((HERE / (name + ".json")).read_bytes())


def validate():
    if not __debug__:
        raise RuntimeError("Run without -O to enable the checks.")
    data = rows("lean/datasets")
    assert len({r["key"] for r in data}) == len(data) == 197
    assert Counter(r["platform"] for r in data) == {"GitHub": 91, "Hugging Face": 106}
    amounts = {r["key"]: int(r["included"]) for r in data}
    assert sum(amounts.values()) == 2_972_046
    topics = rows("lean/topics")
    assert len({(r["domain"], r["subdomain"]) for r in topics}) == 3397
    by_domain, by_key = Counter(), Counter()
    for r in topics:
        by_key[r["key"]] += int(r["count"])
        by_domain[r["domain"]] += int(r["count"])
    assert by_key == amounts and len(by_domain) == 25
    assert by_domain == {r["domain"]: int(r["records"]) for r in rows("lean/domains")}
    ten = rows("lean/priority-update")
    assert len(ten) == 10 and sum(by_domain[r["domain"]] for r in ten) == 262_325
    assert all(by_domain[r["domain"]] == int(r["records"]) for r in ten)
    training = rows("lean/training")
    assert len(training) == 4 and sum(int(r["included"]) for r in training) == 5_793_218
    assert sum(int(r["included"]) for r in rows("lean/projects")) == 43_108
    early = rows("lean/priority-sources")
    assert len({r["repository"] for r in early if r["site"] == "GitHub"}) == 328
    assert sum(r["site"] == "Hugging Face" for r in early) == 11
    assert sum(int(r["lean_files"] or 0) for r in early) == 70_276
    print("Catalogue quantities reconcile to key and domain level.")

    update_dir = "lean/update-20261215/"
    updates = rows(update_dir + "selections")
    nums = {r["key"]: int(r["n_new"]) for r in updates}
    assert nums["OA40"] == 661 and nums["OA41"] == 212302
    subprocess.run([sys.executable, str(HERE / update_dir / "openai/audit_public.py")], check=True)
    assert len(updates) == len(nums) >= 29
    assert all(len(r["commit"]) == 40 for r in updates)
    assert sum(nums["HI" + str(i)] for i in range(1, 5)) == 1651
    assert sum(nums["NT" + str(i)] for i in range(1, 5)) == 47448
    assert sum(nums[k] for k in nums if k.startswith("FA15")) == 438
    assert sum(nums[k] for k in ("SV15CT", "SV15IVA", "SV15RENTA")) == 2501
    assert sum(nums[k] for k in ("CM4PNT", "CM4HTPI", "CM4HEP")) == 200
    names = rows(update_dir + "naming-generations")
    assert sum(int(r["first_seen"]) for r in names) == 47448
    assert sum(int(r["occurrences"]) for r in names) == 91801
    assert sum(int(r["occurrences"]) for r in rows(update_dir + "naming-sources")) == 91801
    hits = rows(update_dir + "benchmark-overlap")
    assert sum(int(r["matched"]) for r in hits) == 858
    assert sum(int(r["original_test_in_publisher_train"]) for r in hits) == 383
    trace = read_json(update_dir + "trace-checks")
    assert sum(int(r["paired_examples"]) for r in rows(update_dir + "trace-splits")) == nums["TR419"]
    assert sum(trace["coverage"].values()) == 564031 == nums["TR419"]
    assert trace["programs_in_multiple_splits"] == 0 and trace["signatures_in_multiple_splits"] == 11
    cc = read_json(update_dir + "cross-checks")
    proof = cc["proof_pile"]
    assert sum(proof["by_split"].values()) == sum(proof["by_project"].values()) == 3567
    assert sum(proof["transforms"].values()) == proof["lean_records"]
    assert sum(nums[k] for k in ("PPZ", "PPC3", "PPP", "PPL", "PPS", "PPM")) == 118
    mini = cc["minif2f"]["test_only"]
    assert mini["ap_train"] + mini["pile_name_train"] - mini["both_names"] == mini["either_name"] == 240
    assert mini["either_text"] == 236
    eco = cc["ecolib"]
    assert eco["stated"] == nums["ECO4S"] == 2009
    assert eco["other"] == nums["ECO4U"] == 615
    assert sum(eco["overlap"].values()) == eco["benchmark_rows"] == 449
    assert sum(cc["metrics"]["kinds"].values()) == sum(nums[k] for k in ("MET22F", "MET22B", "MET22H")) == 10580
    assert cc["litlib"]["labels"] == cc["litlib"]["header_kinds"]["class"] == 571
    assert cc["bao"]["lean_steps"] == nums["BAO4"] == 16
    assert sum(cc["bao"]["study_sizes"].values()) == 206
    assert sum(int(r["occurrences"]) for r in rows(update_dir + "documentation-sources")) == 116940
    assert sum(int(r["links"]) for r in rows(update_dir + "documentation-topics")) == 89365
    loop_root = HERE / "experiments/loops"
    subprocess.run([sys.executable, "-B", str(loop_root / "src/review_tables.py")], check=True)
    with tempfile.TemporaryDirectory() as tmp:
        figure = Path(tmp) / 'depth.svg'
        subprocess.run([sys.executable, "-B", str(loop_root / "src/plot_loops.py"),
                        "--out", str(figure)], check=True)
        assert figure.read_bytes() == (loop_root / "depth.svg").read_bytes()
    frozen = (loop_root / "protocol/loop-freeze.sha256").read_text().splitlines()
    assert len(frozen) == 6
    for line in frozen:
        digest, name = line.split()
        if name != "work/shakespeare.txt":
            assert hashlib.sha256((loop_root / name).read_bytes()).hexdigest() == digest
    verify = update_dir + "verification/"
    audit = read_json(verify + "counts")
    rdf = audit["rdf"]
    assert rdf["catalog_total"] - rdf["unchanged"] == rdf["selected"] == 254
    assert audit["statistics"]["results"] == sum(v for k, v in nums.items() if k.startswith("STS")) == 355
    assert audit["circuits"]["specifications"] == nums["CIRC4"] == 392
    assert audit["integer_multiplication"]["claims"] == nums["MUL4"] == 71
    assert sum(int(t["pairs"]) for t in rows(verify + "compiler-groups")) == 8335
    assert sum(audit["releases"]["combined"]["split_counts"].values()) == 8335
    assert sum(int(q["n_new"]) + int(q["n_updated"]) for q in updates
               if q["key"] in {"OUT1", "OUT2", "RLS3", "RLS3C", "RLS4"}) == 4941
    trials = rows(verify + "condition-totals")
    assert len(trials) == 22 and sum(int(c["trials"]) for c in trials) == nums["FVR4"] == 1478
    assert sum(int(c["outcome_correct"]) for c in trials) == 952
    assert sum(audit["verifier"]["selected"].values()) == nums["FVR4"]
    drift = rows(verify + "compiler-comparison")
    assert len(drift) == 12
    for row in drift:
        assert int(row["passed"]) == int(row["pass_415"]) + int(row["gains"]) - int(row["losses"])
    bank = read_json(verify + "bank-replay")
    assert len(bank["checks"]) == 14 and len(bank["compilers"]) == 3
    assert all(len(r["dependencies"]) == 28 for r in bank["compilers"].values())
    assert hashlib.sha256((HERE / verify / "ProofBank.lean").read_bytes()).hexdigest() == bank["source_sha256"]
    for row in rows(verify + "contrasts"):
        assert int(row["correct_b"]) - int(row["correct_a"]) == int(row["gain"]) - int(row["loss"])
    tensor = audit["tensor"]
    assert sum(tensor["union"]["release_membership"].values()) == tensor["union"]["files"] == nums["TEN4"]
    assert sum(int(t["count"]) for t in rows(verify + "tensor-topics")) == nums["TEN4"] == 6558
    for edition, totals in tensor["edition_sizes"].items():
        current = [r for r in rows(verify + "tensor-editions") if r["edition"] == edition]
        for key in ["files", "bytes", "goals"]:
            assert sum(int(t[key]) for t in current) == totals[key]
    print("New Lean selections, overlap counts and training code digests agree.")

    metrics = read_json("baseline/results")
    assert metrics["evidence"] == "lean_replay"
    assert metrics["verified_statements"] == metrics["rejected_alternatives"] == 512
    assert len(metrics["runs"]) == 24 and metrics["budget"]["test_states"] == 128
    for view, pred, direct in [
        ("raw", 351, 233), ("tokens", 247, 211), ("ast", 255, 192), ("graph", 264, 350)
    ]:
        for arm, expected in [("predict", pred), ("direct", direct)]:
            runs = [r for r in metrics["runs"] if r["arm"] == arm and r["view"] == view]
            assert {r["seed"] for r in runs} == {17, 29, 43}
            assert sum(r["correct"] for r in runs) == expected
    hashes = (HERE / "baseline/SHA256SUMS.txt").read_text(encoding="utf-8")
    assert hashlib.sha256((HERE / "baseline/results.json").read_bytes()).hexdigest() in hashes
    print("Baseline totals and recorded results digest agree.")

    fcounts = rows(update_dir + "faithform/metrics")
    ftopics = rows(update_dir + "faithform/topics")
    assert len(fcounts) == 48
    assert [nums["FF36" + c] for c in "ABCD"] == [27866, 12784, 153408, 102272]
    assert sum(int(q["count"]) for q in ftopics) == 255680
    assert sum(int(q["count"]) for q in ftopics if q["exact"] == "0") == 16168
    for q in fcounts:
        n = int(q["pairs"])
        assert abs(int(q["desired"]) / n - float(q["paired_success"])) <= 5.001e-9
        if q["scope"] == "exact_and_changed":
            assert n == {"A": 11957, "B": 1840}[q["perturbation"]]
    print("FaithformBench release counts and strict comparison rates agree.")

    hcounts = rows(update_dir + "hott/overview")
    htopics = rows(update_dir + "hott/topics")
    assert len(rows(update_dir + "hott/sources")) == 6
    assert sum(int(q["include"]) for q in hcounts) == 1088
    assert sum(int(q["objects"]) for q in hcounts) == 1410
    assert sum(int(q["related_to_earlier"]) for q in hcounts) == 958
    for r in hcounts:
        key = {"leansnippets": "HOTT2A", "Spectral": "HOTT2B"}[r["collection"]]
        assert nums[key] == int(r["include"]) == sum(int(r[x]) for x in ("train", "validation", "test"))
        assert int(r["objects"]) == sum(int(r[x]) for x in ("include", "earlier", "format_variant", "earlier_format", "license_review", "blank"))
        for split in ("train", "validation", "test"):
            assert int(r[split]) == sum(int(v["count"]) for v in htopics if v["collection"] == r["collection"] and v["partition"] == split)
    print("Historical Lean 2 sources agree with the topic and split counts.")

    early_counts = rows(update_dir + "early/task-counts")
    early_topics = rows(update_dir + "early/task-topics")
    for r in early_counts:
        letter = {"name": "N", "change": "D"}[r["task"]]
        assert nums["HIST" + letter + r["lineage"]] == int(r["added"]) == int(r["distinct"]) - int(r["reference"])
        sub = [v for v in early_topics if v["task"] == r["task"] and v["lineage"] == r["lineage"]]
        for label in ("train", "validation", "test", "review", "reference"):
            assert sum(int(z["count"]) for z in sub if z["partition"] == label) == int(r[label])
    older_labels = rows(update_dir + "early/earlier-name-audit")
    assert sum(int(r["total"]) for r in older_labels) == 47448
    assert sum(int(r["new_labels"]) for r in older_labels) == 650
    assert sum(int(r["found"]) for r in older_labels) == 8462
    print("Early Lean additions and historical naming checks agree.")

    migration = rows(update_dir + "migration/topics")
    totals = rows(update_dir + "migration/summary")
    part = rows(update_dir + "migration/copy-split-audit")
    assert len({r["domain"] for r in migration}) == 22
    assert len({(r["domain"], r["subdomain"]) for r in migration}) == 1092
    for kind, k, n in (("name", "MP3N", 141059), ("module", "MP3I", 6749)):
        assert nums[k] == sum(int(r["count"]) for r in migration if r["kind"] == kind) == n
        assert sum(int(r["count"]) for r in totals if r["kind"] == kind) == n
    for k, n, m in (("train", 62949, 52891), ("validation", 7869, 6475), ("test", 7869, 6318)):
        assert sum(int(r["count"]) for r in migration if r["split"] == k) == n
        allrow, = (r for r in part if r["split"] == k and r["domain"] == "All")
        assert int(allrow["rows"]) == n and int(allrow["target_exclusive"]) == m
        for key in set(allrow) - {"domain", "split"}:
            assert sum(int(r[key]) for r in part if r["split"] == k and r["domain"] != "All") == int(allrow[key])
    print("Migration totals, subjects and candidate screens agree.")

    pure = rows(update_dir + "purelean/selections")
    ps = rows(update_dir + "purelean/sources")
    assert len(pure) == 4 and len(ps) == 21
    assert sum(int(x["input_rows"]) for x in ps) == 2_325_145
    assert sum(int(x["included"]) for x in pure) == 551_836
    assert sum(int(x["earlier_archive"]) for x in pure) == 5796
    codes = ["included", "earlier_archive", "exact_copy", "format_variant", "name_variant", "validation_content", "upstream_proof", "proof_variant"]
    roles = ["first_goal", "alternative", "review", "context", "validation"]
    assert all(sum(int(x[k]) for k in codes) == int(x["input_rows"]) for x in ps + pure)
    assert all(sum(int(x[k]) for k in roles) == int(x["included"]) for x in pure)
    topics = rows(update_dir + "purelean/topics")
    for k in roles:
        assert sum(int(x["records"]) for x in topics if x["use"] == k) == sum(int(x[k]) for x in pure)
    assert sum(int(x["first_goal"]) for x in pure) == 186846
    assert sum(nums[k] for k in ("PV4", "PS4", "P24", "P84")) == 551_836
    up = rows(update_dir + "purelean/upstream")
    assert len(up) == 16 and len({k["repository"] for k in up}) == 7
    assert sum(int(x["rows"]) for x in up) == 3_999_907
    assert sum(int(x["assigned"]) for x in up) == sum(int(x["upstream_proof"]) for x in pure) == 703_019
    assert sum(int(x["proof_variant"]) for x in pure) == 63
    print("PureLean source and exclusion counts reconcile.")

    edit = HERE / "experiments" / "edits"
    values = json.loads(subprocess.check_output([sys.executable, "-I", str(edit / "src/audit_edits.py")]))
    assert values == read_json("experiments/edits/results/independent")
    assert values["scores"] == 507904 and values["counts"]["correct"] == 193
    print("Lean replay metadata, paired predictions and primary effects reconcile.")

    experiment = HERE / "sources/sleep-loop"
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([sys.executable, "-B", str(experiment / "analyze.py"),
                        "--input", str(experiment / "evidence"), "--output", tmp], check=True)
        for name in ("runs.csv", "paired.csv", "scores.csv", "cache.csv", "evidence.sha256"):
            assert (Path(tmp) / name).read_bytes() == (experiment / "tables" / name).read_bytes()
    print("All 120 training records and 36 cache panels reproduce the published tables.")

    sudoku = HERE / "experiments/infiloop"
    subprocess.run([sys.executable, "-B", str(sudoku / "contrasts.py")], check=True)
    primary = read_json("experiments/infiloop/primary")
    extended = read_json("experiments/infiloop/observed")
    assert primary["sample_hash"] == extended["sample_hash"]
    for key, value in primary["modes"]["full"].items():
        if key not in ("checksums", "cpu_seconds_for_entire_files"):
            assert value == extended["modes"]["full"][key]

    modules = rows("sources/formalgen/modules")
    fg = read_json("sources/formalgen/module-summary")
    assert fg["modules_sha256"] == hashlib.sha256((HERE / "sources/formalgen/modules.csv").read_bytes()).hexdigest()
    assert len({r["module"] for r in modules}) == len(modules) == fg["compiled_modules"] == 27
    assert sum(int(r["adapted"]) for r in modules) == fg["changed_sources"] == 17
    assert all(int(r["adapted"]) == (r["original_sha256"] != r["compiled_source_sha256"]) for r in modules)
    total = sum(int(r["inspected_declarations"]) for r in modules)
    written = sum(int(r["written_theorems"]) for r in modules)
    assert total == 5261 and written == total - sum(fg["skipped"].values()) == 2661
    assert sum(int(k) * n for k, n in fg["multiplicity"].items()) == written
    assert sum(fg["multiplicity"].values()) == fg["distinct_texts"] == 1786
    assert set(fg["observed_axioms"]) == {"propext", "Quot.sound", "Classical.choice"}
    assert fg["local_replay_exit"] == 0
    print("FormalGen source, declaration and exact duplicate counts agree.")

    leads = rows("sources/literature-screen")
    assert len(leads) == len({r["arxiv_id"] for r in leads}) == 269
    assert sum(int(r["returned"]) for r in rows("sources/searches")) == 360
    release = read_json("sources/deepseek-release")
    headers = read_json("sources/deepseek-headers")
    assert len(release["files"]) == 85 and len(headers) == 48
    assert sum(r["size"] for r in release["files"]) == release["total_bytes"] == 510_311_320_090
    weights = {r["path"]: r["size"] for r in release["files"] if r["path"].endswith(".safetensors")}
    assert {r["name"]: r["header_bytes"] + r["data_bytes"] for r in headers} == weights
    assert sum(r["tensors"] for r in headers) == 96_085
    assert max(int(r["loops"]) for r in rows("sources/fern-log-extract") if r["sweep"] == "depth") == 1024
    print("Literature identifiers, logged depth and model file sizes agree.")


if __name__ == "__main__":
    validate()
