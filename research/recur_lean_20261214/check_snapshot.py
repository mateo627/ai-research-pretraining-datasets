"""Validate the published research snapshot without loading data or model code."""

import csv
import hashlib
import json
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
