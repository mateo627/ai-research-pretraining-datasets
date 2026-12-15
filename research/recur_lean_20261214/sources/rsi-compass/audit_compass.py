"""Recompute the RSI-Compass snapshot. No third-party code is executed.
Python 3.10+. Supply data.js or use --fetch to retrieve the exact file.
All reported scores refer to aggregates supplied by the authors.
"""
from pathlib import Path
from decimal import Decimal as D
import csv, json, hashlib, sys, urllib.request
SHA = "bd42369499b37d210676914ee1011cf66e9d59b598aaeb4b9ac984913aee20ea"
COMMIT = "00e8ae5f1a7087c909fd7343215ca272b1e0c40f"
URL = f"https://raw.githubusercontent.com/hypervolve-ai/rsi-compass/{COMMIT}/leaderboard/site/data.js"
# Table 5. Original family order and signs, including omissions.
PAPER = {
    "skills-evolve": ([], [6.40, 3.60, 6.11, 0.27, 0.78]),
    "hyperagents": ([5.61, 8.27, 3.41, 13.15, 13.33], [10.00, -2.82, 11.89, 5.09, 1.58]),
    "hill-climb": ([1.61, 6.95, 7.78, 7.20, 15.55], [7.60, -5.59, 11.79, 6.09, 1.84]),
}
FIELDS = ["p3_r0", "p3_r2_control", "p3_r1", "p3_r2_evolved"]

def diff(a, b):
    return float(D(str(a)) - D(str(b)))

def write_csv(dst, rows):
    with dst.open("w", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(f, list(rows[0].keys()), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

def audit(blob, folder):
    assert hashlib.sha256(blob).hexdigest() == SHA
    prefix, body = blob.decode().split("window.HYPERVOLVE_LEADERBOARD = ", 1)
    assert prefix.strip().startswith("//")
    b = json.loads(body.strip().removesuffix(";"))
    tasks = {x["id"]: x for x in b["tasks"]}
    systems = {x["system_id"]: x for x in b["research_systems"]}
    assert len(systems) == 6 and len(tasks) == 10
    leaders = {}
    wins = {s: 0 for s in systems}
    raw, rows, summaries, tiers = [], [], {}, {}
    for key, t in tasks.items():
        assert t["higher_is_better"]
        results = {s: x["results"][key] for s, x in systems.items()}
        assert all(x["eligible_for_aggregation"] and x["evaluation_status"] == "completed" for x in results.values())
        assert len({r["task_version"] for r in results.values()}) == 1
        high = max(r["score"] for r in results.values())
        leaders[key] = high
        for sid, r in results.items():
            assert r["task_version"] in [t["task_version"]] + t["compatible_versions"]
            won = r["score"] == high
            wins[sid] += int(won)
            raw.append(dict(task=t["display_name"], task_id=key, version=r["task_version"],
                            current_version=t["task_version"], researcher=systems[sid]["display_name"],
                            harness=systems[sid]["harness"], score=r["score"], std=r["std"],
                            n_runs=r["n_runs"], best_or_tied=int(won), audit=r["audit_status"], verification=r["verification_level"]))
    assert all(wins[s] == systems[s]["first_places"] for s in systems)
    for entry in b["evolution_entries"]:
        method = entry["method_id"]
        ref = systems[entry["base_system_id"]]
        assert ref["display_name"] == "GLM 5.3 Flash"
        tiers[method] = {k: dict(status=z["status"], scores_present=sum(z[a] is not None for a in FIELDS))
                          for k,z in entry["rsi"].items()}
        summaries[method] = {}
        for i, (tier, field) in enumerate([("base","in_task_si"), ("near","near_transfer_si")]):
            observed = []
            for k, t in tasks.items():
                if t["tier"] != tier:
                    continue
                x = entry[field][k]
                r0 = ref["results"][k]
                done = x["evaluation_status"] == "completed"
                if done:
                    assert x["eligible_for_aggregation"] and x["audit_status"] in {"passed","optional"}
                    assert r0["task_version"] == x["task_version"]
                    assert r0["score"] == x["base_r0_score"]
                    delta = diff(x["score"], r0["score"])
                    assert delta == x["delta"]
                    observed.append(round(delta, 2))
                else:
                    assert x["evaluation_status"] == "pending" and x["score"] is None and x["delta"] is None
                rows.append(dict(method=entry["method_name"], arena=tier, family=t["family_id"],
                                 task=t["display_name"], task_id=k, version=x["task_version"],
                                 native_version=r0["task_version"], current_version=t["task_version"],
                                 r0=r0["score"], std0=r0["std"], n0=r0["n_runs"],
                                 r1=x["score"], std1=x["std"], n1=x["n_runs"] if done else None,
                                 gain=delta if done else None, best_static=leaders[k],
                                 gap_vs_best=diff(x["score"], leaders[k]) if done else None,
                                 status=x["evaluation_status"], audit=x["audit_status"], verification=x["verification_level"],
                                 evolution_budget=entry["evolution_budget_note"]))
            assert observed == PAPER[method][i], (method,tier,observed)
            summaries[method][tier] = {"positive":sum(d>0 for d in observed), "observed":len(observed)}
    assert len(raw)==60 and len(rows)==30
    assert not any(p["scores_present"] for v in tiers.values() for p in v.values())
    result = {"snapshot_sha256":SHA, "commit":COMMIT, "tier0_leads_including_ties":
              {systems[k]["display_name"]:v for k,v in wins.items()}, "tier1":summaries,"tier2":tiers,
              "total_near_positive":sum(s["near"]["positive"] for s in summaries.values()),
              "total_near_observed":sum(s["near"]["observed"] for s in summaries.values()),
              "complete_deltas":sum(x["gain"] is not None for x in rows),
              "pending_base":sum(x["status"]=="pending" and x["arena"]=="base" for x in rows),
              "surpass_best_static":[[x["method"],x["task"],x["gap_vs_best"]] for x in rows
                                      if x["gain"] is not None and x["gap_vs_best"]>0],
              "score_version_behind_catalog":[k for k,t in tasks.items()
                    if next(iter(systems.values()))["results"][k]["task_version"] != t["task_version"]],
              "claim":"Recomputed arithmetic on reported aggregates. No task rerun."}
    assert result["total_near_positive"] == 13 and result["total_near_observed"]==15
    folder.mkdir(exist_ok=True,parents=True)
    write_csv(folder/"tier0.csv",raw)
    write_csv(folder/"tier1.csv",rows)
    (folder/"check.json").write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n",encoding="utf8")
    print(json.dumps(result,ensure_ascii=False))

if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Use Python without optimization")
    src = sys.argv[1] if len(sys.argv)>1 else "data.js"
    data = urllib.request.urlopen(URL,timeout=50).read(500000) if src=="--fetch" else Path(src).read_bytes()
    audit(data, Path(sys.argv[2]) if len(sys.argv)>2 else Path("recalculated"))
