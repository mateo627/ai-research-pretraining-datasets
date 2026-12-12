"""Registered-source admission guard. Standard library only."""
import json
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]

def load_policy(root=ROOT):
    p = json.loads((Path(root)/"ACCEPTANCE_POLICY.json").read_text(encoding="utf-8"))
    if p.get("schema_version") != 1 or p.get("default_archive_admission") != "quarantine":
        raise ValueError("Invalid RECUR policy")
    for k in ("no_train_dataset_ids", "no_train_sources", "no_train_categories"):
        v = p.get(k)
        if not isinstance(v,list) or not v or any(not isinstance(x,str) or not x or x != x.strip().casefold() for x in v) or len(set(v)) != len(v):
            raise ValueError("Invalid policy field: "+k)
    return p

def canonical_source(value):
    if not isinstance(value,str):
        return ""
    value = value.strip().casefold().rstrip("/")
    if value.startswith("https://"):
        url = urlparse(value)
        if url.netloc in ("github.com","huggingface.co"):
            value = url.path.strip("/")
            if value.startswith("datasets/"):
                value = value[len("datasets/"):]
    return value.removesuffix(".git")

def require_training_source(dataset_id, dataset, policy=None):
    if not isinstance(dataset_id,str) or not dataset_id or not isinstance(dataset,dict) or dataset.get("id") != dataset_id:
        raise ValueError("Missing or mismatched registered dataset provenance")
    p = load_policy() if policy is None else policy
    source, url = canonical_source(dataset.get("source")), canonical_source(dataset.get("source_url"))
    if not source or not url:
        raise ValueError("Missing source identity")
    if (dataset_id.casefold() in p["no_train_dataset_ids"] or source in p["no_train_sources"] or url in p["no_train_sources"]
        or str(dataset.get("admission","")).casefold() in ("no_train","quarantine")
        or str(dataset.get("archive_category","")) in p["no_train_categories"]):
        raise ValueError("NO_TRAIN or quarantined source: "+dataset_id)
