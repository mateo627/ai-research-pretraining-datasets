"""Audit two recorded all327 evaluations. No weights, network or model execution.

Run from the ai-research-pretraining-datasets repository root with Python 3.10+.
The two records and the experiment report are at revision 62e2228746ce64082a69228c7fda381837f83cb5.
The evaluation report describes the frozen parent and the historical sampler
settings. The JSON records alone do not identify a causal effect.
"""
import argparse
import hashlib
import json
from pathlib import Path

SOURCES = (
    ("lean_all327_verifications/decoupled_lean_all327/F01_SFT_5p5h_all327_k16_verified.json", "4af6a00108627c8ea0db4d90a4fc975edf142137efd2cf0de13175550284e560"),
    ("lean_all327_verifications/decoupled_f02_lean_all327/F02_P3_600s_infiloop_R1_all327_k16_verified.json", "907fabd7756d456e627c396fc1a6f40c76c64b551d907b8bdbf56cf0d99152c5"),
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_run(path, expected_digest):
    # Normalize line endings to support Windows checkouts.
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    require(hashlib.sha256(raw).hexdigest() == expected_digest, f"Unexpected snapshot: {path.name}")
    data = json.loads(raw)
    meta, counts = data["dump_meta"], data["full_panel"]
    require(meta["n_targets"] == counts["targets_evaluated"] == 327, "Wrong panel size")
    require(meta["panel"] == "all327" and meta["k_samples"] == counts["k_samples"] == 16,
            "Wrong evaluation budget")
    require(meta["preflight_manifest_sha256"] == data["preflight_manifest_sha256"],
            "Mismatched generator and verification manifests")
    solved = {}
    for row in data["solved_records"]:
        key = row["target_id"]
        require(key and key not in solved, "Duplicate or missing target")
        require(row["solved"] and row["double_fresh_replay_passed"], key)
        require(row["proof_body"].strip() and row["winning_mode"] in ("greedy", "sampled"), key)
        require(hashlib.sha256(row["proof_body"].encode()).hexdigest() == row["proof_sha256"],
                "Proof body checksum mismatch")
        require((row["winning_mode"] == "greedy") == row["greedy_solved"],
                "Inconsistent first-attempt flag")
        require(set(row["axioms"]) <= {"propext", "Classical.choice", "Quot.sound"},
                "Unexpected reported axiom")
        solved[key] = row
    require(len(solved) == counts["observed_mixed_hit_count"], "Wrong solve count")
    require(sum(x["greedy_solved"] for x in solved.values()) == counts["greedy_hit_at_1_count"],
            "Wrong first-attempt count")
    return data, solved


def outcome(row):
    if row is None:
        return None
    return {"mode": row["winning_mode"], "proof": row["proof_body"]}


def compare(root=Path(__file__).resolve().parents[1]):
    (a, first), (b, second) = [read_run(root / path, digest) for path, digest in SOURCES]
    for key in ("preflight_manifest_sha256", "pinned_mathlib_olean_sha256", "pinned_lean_bin_sha256"):
        require(a[key] == b[key] and a[key], "Mismatched " + key)
    require(a["dump_meta"]["model_dir"] == b["dump_meta"]["parent_dir"], "Parent path mismatch")
    require(b["dump_meta"]["R"] == 1, "Expected the one-pass bypass")
    require(b["dump_meta"]["status_label"].startswith("PROVISIONAL_DEV"), "Expected the provisional run")
    for key in first.keys() & second.keys():
        for field in ("canonical_type_sha256", "theorem_name", "component_id"):
            require(first[key][field] == second[key][field], "Target mismatch: " + key)
    groups = [
        ("A only", first.keys() - second.keys()),
        ("Both", first.keys() & second.keys()),
        ("B only", second.keys() - first.keys()),
    ]
    rows = []
    for group, keys in groups:
        for key in sorted(keys):
            row = first.get(key) or second[key]
            rows.append({
                "target_id": key,
                "group": group,
                "problem": row["theorem_name"],
                "goal": row["target_type_str"],
                "A": outcome(first.get(key)),
                "B": outcome(second.get(key)),
            })
    totals = {
        "A": len(first),
        "B": len(second),
        **{label: len(keys) for label, keys in groups},
        "Neither": a["full_panel"]["targets_evaluated"] - len(rows),
        "A first": a["full_panel"]["greedy_hit_at_1_count"],
        "B first": b["full_panel"]["greedy_hit_at_1_count"],
    }
    return totals, rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1],
                        help="Directory containing lean_all327_verifications")
    parser.add_argument("--json", action="store_true", help="Include the recorded proof text")
    args = parser.parse_args()
    try:
        totals, records = compare(args.root)
    except (ValueError, OSError, KeyError, TypeError) as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps({"counts": totals, "records": records}, indent=2))
    else:
        print("all327   |   327 targets   |   16 candidates per target")
        for name, n in totals.items():
            print(f"{name:<8} {n:>3}")
        print()
        for row in records:
            print(f"{row['group']:<8} {row['problem']}")
        print("\nHistorical results. The two evaluation configurations differed.")
