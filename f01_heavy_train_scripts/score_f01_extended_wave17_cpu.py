#!/usr/bin/env python3
"""
Decoupled CPU-Only Deterministic Scorer — Wave 1.7 Extended Cyber, Math & Logic Suite.

Scores CTI-VSP (exact CVSS 3.1 base-score MAD + metric exact match), AIME24/AIME25/AMC23,
Minerva MATH, ProcessBench-MATH F1, and combines them with Wave 1.7's exact MCQ logprob scores.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import pathlib
import re
import time
from typing import Any, Dict, Optional

os.environ["CUDA_VISIBLE_DEVICES"] = ""

# Official FIRST CVSS v3.1 Base Score formula (zero external dependencies!)
_CVSS_W = {
    "AV": {"N": 0.85, "A": 0.62, "L": 0.55, "P": 0.2},
    "AC": {"L": 0.77, "H": 0.44},
    "UI": {"N": 0.85, "R": 0.62},
    "C": {"H": 0.56, "L": 0.22, "N": 0.0},
    "I": {"H": 0.56, "L": 0.22, "N": 0.0},
    "A": {"H": 0.56, "L": 0.22, "N": 0.0},
}


def parse_cvss31(vec: str) -> Optional[Dict[str, str]]:
    m = re.search(
        r"CVSS:3\.[01]/AV:([NALP])/AC:([LH])/PR:([NLH])/UI:([NR])/S:([UC])/C:([HLN])/I:([HLN])/A:([HLN])",
        vec.upper(),
    )
    if not m:
        return None
    keys = ["AV", "AC", "PR", "UI", "S", "C", "I", "A"]
    return dict(zip(keys, m.groups()))


def cvss31_base_score(d: Dict[str, str]) -> float:
    s_changed = d["S"] == "C"
    pr_map = {"N": 0.85, "L": 0.68 if s_changed else 0.62, "H": 0.50 if s_changed else 0.27}
    iss = 1.0 - (1.0 - _CVSS_W["C"][d["C"]]) * (1.0 - _CVSS_W["I"][d["I"]]) * (1.0 - _CVSS_W["A"][d["A"]])
    if not s_changed:
        impact = 6.42 * iss
    else:
        impact = 7.52 * (iss - 0.029) - 3.25 * ((iss - 0.02) ** 15)
    exploit = 8.22 * _CVSS_W["AV"][d["AV"]] * _CVSS_W["AC"][d["AC"]] * pr_map[d["PR"]] * _CVSS_W["UI"][d["UI"]]
    if impact <= 0.0:
        return 0.0
    raw = min(impact + exploit, 10.0) if not s_changed else min(1.08 * (impact + exploit), 10.0)
    return math.ceil(round(raw * 100000) / 10000.0) / 10.0


def score_cti_vsp(jp: pathlib.Path) -> Dict[str, Any]:
    rows = [json.loads(ln) for ln in jp.read_text(encoding="utf-8").splitlines() if ln.strip()]
    parsed = 0
    abs_errs = []
    metric_hits = 0
    metric_tot = 0
    for r in rows:
        g = parse_cvss31(r["gold"])
        if not g:
            continue
        p = parse_cvss31(r["prediction"].split("\nCVE Description:")[0])
        if p:
            parsed += 1
            abs_errs.append(abs(cvss31_base_score(p) - cvss31_base_score(g)))
            for k in g:
                metric_tot += 1
                if p[k] == g[k]:
                    metric_hits += 1
    return {
        "n": len(rows),
        "valid_vector_pct": round(100.0 * parsed / max(len(rows), 1), 2),
        "cvss_base_mad": round(sum(abs_errs) / max(len(abs_errs), 1), 3) if abs_errs else None,
        "per_metric_acc_pct": round(100.0 * metric_hits / max(metric_tot, 1), 2),
    }


def _extract_last_boxed(text: str) -> Optional[str]:
    idx = text.rfind("\\boxed{")
    if idx < 0:
        return None
    i = idx + len("\\boxed{")
    depth = 1
    out = []
    while i < len(text) and depth > 0:
        ch = text[i]
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                break
        out.append(ch)
        i += 1
    return "".join(out).strip()


def _norm_ans(s: str) -> str:
    cleaned = s.strip().replace("$", "").replace(" ", "").replace(",", "")
    if not cleaned:
        return ""
    stripped = cleaned.lstrip("0")
    return stripped if stripped else "0"


def score_math_boxed(jp: pathlib.Path, group_key: Optional[str] = None) -> Dict[str, Any]:
    rows = [json.loads(ln) for ln in jp.read_text(encoding="utf-8").splitlines() if ln.strip()]
    ok = 0
    by_grp: Dict[str, list] = {}
    for r in rows:
        txt = r["prediction"].split("\nProblem:")[0]
        ans = _extract_last_boxed(txt)
        norm_pred = _norm_ans(ans) if ans is not None else ""
        norm_gold = _norm_ans(r["gold"])
        hit = int(bool(norm_pred) and norm_pred == norm_gold)
        ok += hit
        if group_key and group_key in r:
            by_grp.setdefault(r[group_key], []).append(hit)
    res: Dict[str, Any] = {"n": len(rows), "correct": ok, "acc_pct": round(100.0 * ok / max(len(rows), 1), 2)}
    if by_grp:
        res["by_suite"] = {k: {"n": len(v), "correct": sum(v), "acc_pct": round(100.0 * sum(v) / len(v), 2)} for k, v in sorted(by_grp.items())}
    return res


def score_pb(jp: pathlib.Path) -> Dict[str, Any]:
    rows = [json.loads(ln) for ln in jp.read_text(encoding="utf-8").splitlines() if ln.strip()]
    et = eo = ct = co = 0
    ire = re.compile(r"-1|\b\d+\b")
    for r in rows:
        g = int(r["gold_label"])
        fl = r["prediction"].splitlines()[0].strip() if r["prediction"].strip() else ""
        m = ire.search(fl)
        p = int(m.group(0)) if m else -999
        if g == -1:
            ct += 1
            co += int(p == -1)
        else:
            et += 1
            eo += int(p == g)
    ae = eo / max(et, 1)
    ac = co / max(ct, 1)
    f1 = (2 * ae * ac / (ae + ac)) if (ae + ac) > 0 else 0.0
    return {
        "n": len(rows),
        "error_acc_pct": round(100.0 * ae, 2),
        "abstain_acc_pct": round(100.0 * ac, 2),
        "f1_pct": round(100.0 * f1, 2),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dump-dir", required=True)
    ap.add_argument("--workers", type=int, default=1, help="Accepted for CLI parity with sibling scorers")
    args = ap.parse_args()
    dump_dir = pathlib.Path(args.dump_dir)
    sc = {
        "schema_version": "f01-wave17-extended-scorecard-v1",
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "models": {},
    }
    for mf in sorted(dump_dir.glob("*_wave17_dump.json")):
        d = json.loads(mf.read_text())
        lbl = d["label"]
        dumps = d["dumps"]
        res = {
            "mcq_logprob": d["mcq_logprob_scores"],
            "cti_vsp_500": score_cti_vsp(pathlib.Path(dumps["cti_vsp_500"]["jsonl_path"])),
            "comp_math_100": score_math_boxed(pathlib.Path(dumps["comp_math_100"]["jsonl_path"]), group_key="suite"),
            "minerva_math_272": score_math_boxed(pathlib.Path(dumps["minerva_math_272"]["jsonl_path"])),
            "processbench_math_500": score_pb(pathlib.Path(dumps["processbench_math_500"]["jsonl_path"])),
        }
        sc["models"][lbl] = res
        print(f"[{lbl}] {json.dumps(res)}", flush=True)

    out_path = dump_dir / "f01_wave17_extended_scorecard.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(sc, f, indent=2)
    print(f"\n=== WAVE 1.7 EXTENDED SCORECARD -> {out_path} ===", flush=True)


if __name__ == "__main__":
    main()
