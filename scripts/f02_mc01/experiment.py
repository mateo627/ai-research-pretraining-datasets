"""Shared scheduling, metering and scoring. Importable without CUDA or Lean."""
from __future__ import annotations

from hashlib import sha256
from math import comb, isfinite
from statistics import median
from textwrap import dedent


POLICIES = ("R2", "R4", "adaptive")
METRICS = ("gpu_ms", "wall_ms", "flops_est")
MULTIPLES = (1, 2, 4, 8)
PROXY_PREFIX = {"R2": 5, "R4": 4}


def choose(policy, history):
    """Greedy opening, then paired random streams by global slot, never per depth."""
    if policy in ("R2", "R4"):
        return int(policy[-1])
    if policy != "adaptive":
        raise ValueError("Unknown policy")
    if not history:
        return 2
    if len(history) >= 2 or not history[0]["body"].strip():
        return 4
    return 2


def order(seed, theorem):
    return sorted(POLICIES, key=lambda p: sha256(f"{seed}/{theorem}/{p}".encode()).digest())


def work(shape, r, prompt, generated):
    """Approximate matrix FLOPs at batch one for cached Qwen2 with last-token logits."""
    if min(prompt, generated) < 1 or r not in (2, 4):
        raise ValueError("Bad sequence length or depth")
    h, kv, ff, vocab = (shape[k] for k in ("hidden", "kv", "ff", "vocab"))
    n = prompt + generated - 1
    extra = 4*(r-1)
    layers = 28 + extra
    linear = 2*h*h + 2*h*kv + 3*h*ff
    macs = n*(linear*layers + extra*4*h*32) + generated*h*vocab
    return 2*macs + 4*h*layers*(n*(n+1)//2)


def calibrated(rows):
    if not rows or any(r["depth"] != 2 or r["attempt"] != 1 for r in rows):
        raise ValueError("Calibration requires R2 greedy samples")
    units = {k: median(r[k] for r in rows) for k in METRICS}
    if any(not isfinite(x) or x <= 0 for x in units.values()):
        raise ValueError("Bad calibration")
    return units


def proof_input(intro, body):
    return intro + dedent(body) if body.strip() else ""


def done(history, policy, units, maximum):
    if not history:
        return False
    return (history[-1]["verified"] or len(history) >= maximum or
            (len(history) >= PROXY_PREFIX.get(policy, 1) and
             all(sum(x[k] for x in history) > units[k]*max(MULTIPLES) for k in METRICS)))


def validate_history(history, policy, meta, intro=""):
    seen = set()
    prior = []
    for i, event in enumerate(history, 1):
        if done(prior, policy, meta["units"], meta["maximum"]):
            raise ValueError("Attempt after stop")
        r = choose(policy, prior)
        if event["attempt"] != i or event["depth"] != r:
            raise ValueError("Unexpected slot or depth")
        for k in (*METRICS, "checks", "lean_cpu_ms", "peak_bytes", "prompt", "generated"):
            u = event[k]
            if type(u) not in (int, float) or not isfinite(u) or u < 0 or (k in METRICS and not u):
                raise ValueError(f"Invalid {k}")
        if any(type(event[k]) is not int for k in ("prompt", "generated", "checks", "peak_bytes")):
            raise ValueError("Expected integer counters")
        if event["flops_est"] != work(meta["shape"], r, event["prompt"], event["generated"]):
            raise ValueError("Operation estimate differs")
        if event["generated"] > meta["max_new"] or event["prompt"] > 1024:
            raise ValueError("Token limit exceeded")
        body = event["body"]
        if (body in seen) != (event["status"] == "DUPLICATE"):
            raise ValueError("Invalid duplicate handling")
        seen.add(body)
        if event["verified"] is not (event["status"] == "ACCEPTED"):
            raise ValueError("Verification status mismatch")
        if event["status"] not in {"ACCEPTED", "TIMEOUT", "DUPLICATE", "INVALID_PROOF",
                                  "RESOURCE_LIMIT", "REPLAY_MISMATCH"}:
            raise ValueError("Unknown verdict")
        if event["status"] == "DUPLICATE" and event["checks"]:
            raise ValueError("A repeated proof was checked again")
        if event["verified"] and (not body.strip() or event["checks"] != 2):
            raise ValueError("Missing double verification")
        if meta["evidence"] == "live":
            audit_receipts(event, intro, meta["env"])
        prior.append(event)
    if not done(prior, policy, meta["units"], meta["maximum"]):
        raise ValueError("Unfinished trajectory")


def audit_receipts(event, intro, env):
    receipts = event["receipts"]
    runs = [r for r in receipts if r["executed"]]
    if len(runs) != event["checks"] or len(receipts) != (0 if event["status"] == "DUPLICATE" else 2):
        raise ValueError("Missing verifier receipt")
    if any(r["status"] == "INFRA_ERROR" for r in receipts):
        raise ValueError("Verifier infrastructure failure")
    expected = sha256(proof_input(intro, event["body"]).encode()).hexdigest()
    if any(r["input_sha256"] != expected or r["environment_sha256"] != env for r in runs):
        raise ValueError("Proof body or environment mismatch")
    if not event["verified"]:
        return
    a, b = runs
    for x in (a, b):
        if (x["status"] != "PASS" or x["kernel_check"] != "PASS" or x["defeq_result"] != "PASS"
                or x["dependency_policy_result"] != "PASS" or not x["axiom_check_complete"]
                or set(x["sorted_axioms"]) - {"propext", "Classical.choice", "Quot.sound"}):
            raise ValueError("Rejected verifier receipt")
    if not a["fresh_worker_id"] or not b["fresh_worker_id"] or a["fresh_worker_id"] == b["fresh_worker_id"]:
        raise ValueError("Expected independent workers")
    for k in ("proof_expr_sha256", "canonical_type_sha256", "inferred_type_sha256",
              "input_sha256", "environment_sha256", "options_sha256", "sorted_axioms"):
        if a[k] != b[k] or a[k] is None:
            raise ValueError("Replay mismatch")


def bounded(events, metric, cap, check_cap=None):
    """Never skip over an expensive attempt. Return success and underfilled flag."""
    spent = checks = 0
    for e in events:
        spent += e[metric]
        checks += e["checks"]
        if spent > cap or (check_cap is not None and checks > check_cap):
            return False, False
        if e["verified"]:
            return True, False
    return False, spent < cap and (check_cap is None or checks < check_cap)


def paired(ref, alt):
    x, y = len(ref-alt), len(alt-ref)
    p = min(1., 2*sum(comb(x+y, i) for i in range(min(x, y)+1)) / 2**(x+y))
    return {"R2_only": x, "other_only": y, "both": len(ref & alt), "exact_p": p}


def score(meta, ledger):
    if meta["evidence"] not in ("fixture", "live") or meta["maximum"] < 5:
        raise ValueError("Unexpected mode or attempt ceiling")
    ids = meta["ids"]
    if not ids or len(set(ids)) != len(ids) or set(ledger) != set(ids):
        raise ValueError("Incomplete roster")
    if calibrated(meta["calibration"]) != meta["units"]:
        raise ValueError("Calibration mismatch")
    for t in ids:
        if set(ledger[t]) != set(POLICIES):
            raise ValueError("Missing policy")
        for p, rows in ledger[t].items():
            validate_history(rows, p, meta, meta["intros"][t])
    curves = []
    for k in METRICS:
        for m in MULTIPLES:
            cap = m*meta["units"][k]
            wins, short = {}, {}
            for p in POLICIES:
                outcomes = {t: bounded(ledger[t][p], k, cap, meta["check_cap"]) for t in ids}
                wins[p] = {t for t in ids if outcomes[t][0]}
                short[p] = sum(x[1] for x in outcomes.values())
            curves.append(dict(metric=k, multiple=m, cap=cap, short=short,
                               hits={p:len(wins[p]) for p in POLICIES},
                               paired={p:paired(wins["R2"], wins[p]) for p in POLICIES[1:]}))
    prefix = {p: sum(any(e["verified"] for e in ledger[t][p][:n]) for t in ids)
              for p, n in PROXY_PREFIX.items()}
    return dict(evidence=meta["evidence"], n=len(ids), curves=curves, proxy_prefix=prefix)


def report(summary):
    title = ("SIMULATED FIXTURE · no model or Lean execution" if summary["evidence"] == "fixture"
             else "Local model and Lean replay")
    lines = ["# F02-MC-01", "", title, "",
             f"Solves out of {summary['n']} statements. Each unit is the median development R=2 greedy cost.",
             "", "| Cost | Units | Cap | R=2 | R=4 | Adaptive | Short logs (R2 / R4 / adaptive) |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    for row in summary["curves"]:
        counts = " | ".join(str(row["hits"][p]) for p in POLICIES)
        short = " / ".join(str(row["short"][p]) for p in POLICIES)
        lines.append(f"| {row['metric']} | {row['multiple']} | {row['cap']:.6g} | {counts} | {short} |")
    s = summary["proxy_prefix"]
    lines += ["", "Short logs ended unsolved before the cap. Collect longer trajectories before comparing those cells.",
              "", f"Uncapped prefix diagnostic only. R=2 at five attempts scored {s['R2']}. "
              f"R=4 at four attempts scored {s['R4']}. Actual costs differ."]
    return "\n".join(lines)+"\n"
