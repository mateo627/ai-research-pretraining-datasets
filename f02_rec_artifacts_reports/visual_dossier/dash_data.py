"""Read-only data layer: every number on the dashboard is parsed here from on-disk files."""
import glob
import json
import math
import os
import re

LAB = "/mnt/rsi-lab"
CK = f"{LAB}/checkpoints/f01_qwen25_15b_lean4_heavy"
P = {
    "wave1_log": f"{LAB}/logs/cpu_async_lean_verifier_wave1.log",
    "f02_log": f"{LAB}/logs/cpu_async_lean_verifier_f02_600s.log",
    "mega_log": f"{LAB}/logs/cpu_ei1_mega_verify_and_pack.log",
    "ei1v1_log": f"{LAB}/logs/f01_ei1_and_ctrl_pipeline.log",
    "bpb": f"{CK}/external_eval/f01_external_and_bpb_scorecard.json",
    "w15": f"{CK}/external_eval_w15/f01_wave15_extended_scorecard.json",
    "w15_dump": f"{CK}/external_eval_w15/F01_SFT_5p5h_wave15_dump.json",
    "w16": f"{CK}/external_eval_w16/f01_wave16_extended_scorecard.json",
    "w17": f"{CK}/external_eval_w17/f01_wave17_extended_scorecard.json",
    "w18": f"{CK}/external_eval_w18/f01_wave18_extended_scorecard.json",
    "w19": f"{CK}/external_eval_w19/f01_wave19_extended_scorecard.json",
    "p3_glob": f"{LAB}/work/f02_rec_artifacts/p3_pilot_v2/*/p3_training_summary.json",
}
F01 = ["F01_CPT_6h", "F01_SFT_5p5h", "F01_SFT_CTRL"]
SHORT = {"Base": "Base", "F01_CPT_6h": "CPT", "F01_SFT_5p5h": "SFT", "F01_SFT_CTRL": "CTRL",
         "F01_SFT_3p5h": "SFT3.5"}


def jload(p):
    with open(p) as f:
        return json.load(f)


def wilson(k, n, z=1.96):
    p = k / n
    den = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (c - h) / den, (c + h) / den


FULL_RE = re.compile(
    r"\[(?P<tag>[\w.]+)\] FULL \((?P<n>\d+)\): greedy@1=(?P<g>\d+) \| sampled@15=(?P<s>\d+) \| "
    r"mixed@16=(?P<m>\d+) \((?P<pct>[\d.]+)%\)")
HDR_RE = re.compile(r"=== \[CPU VERIFY\] \[(?P<tag>[\w.]+)\] (?P<n>\d+) targets x k=(?P<k>\d+)")
THM_RE = re.compile(r"^\s+\+ (?P<thm>\S+) \(mode=")


def parse_verifier(path):
    txt = open(path).read()
    lean = re.search(r"LEAN ([\d.]+) VERIFIER", txt).group(1)
    sha = re.search(r"Pinned Lean SHA: ([0-9a-f]+)", txt).group(1)
    out, cur, k = {}, None, None
    for line in txt.splitlines():
        h = HDR_RE.search(line)
        if h:
            cur, k = h["tag"], int(h["k"])
            continue
        m = FULL_RE.search(line)
        if m:
            out[m["tag"]] = dict(n=int(m["n"]), greedy=int(m["g"]), sampled=int(m["s"]),
                                 solved=int(m["m"]), pct=float(m["pct"]), k=k, thms=set())
            continue
        t = THM_RE.search(line)
        if t and cur in out:
            out[cur]["thms"].add(t["thm"])
    stop = re.search(r"\[STOP\][^\n]*\((\d+)/(\d+) verified\)", txt)
    expected = re.search(r"expected=(\d+)", txt)
    return dict(lean=lean, sha=sha, models=out,
                verified=(int(stop.group(1)) if stop else len(out)),
                expected=int(expected.group(1)) if expected else len(out),
                mtime=os.path.getmtime(path))


def parse_mega():
    txt = open(P["mega_log"]).read()
    h = re.search(r"Loaded (\d+) raw targets -> excluded (\d+) ([\w-]+) flagged rows -> verifying (\d+) targets "
                  r"\((\d+) cands\) on (\d+) CPUs", txt)
    prog = [dict(checked=int(a), total=int(b), solved=int(c), pct=float(d), proofs=int(e), sec=float(f))
            for a, b, c, d, e, f in re.findall(
                r"(\d+)/(\d+) checked \| solved_thms=(\d+) \(([\d.]+)%\) \| verified_proofs=(\d+) \| ([\d.]+)s", txt)]
    v1 = re.search(r"KERNEL VERIFIED: (\d+) proofs across (\d+)/(\d+)", open(P["ei1v1_log"]).read())
    return dict(raw=int(h.group(1)), excluded=int(h.group(2)), flag=h.group(3), targets=int(h.group(4)),
                cands=int(h.group(5)), cpus=int(h.group(6)), prog=prog,
                v1_proofs=int(v1.group(1)), v1_solved=int(v1.group(2)), v1_n=int(v1.group(3)),
                mtime=os.path.getmtime(P["mega_log"]),
                done=any(tok in txt for tok in ("DONE", "PACKED", "COMPLETE", "Packed")))


def bench_rows():
    """(id, label, wave, {model: value}) primary metric per scored track; higher = better for all."""
    rows = []
    ext = jload(P["bpb"])["models"]
    names = ["Base"] + F01

    def add(bid, label, wave, getter, models):
        rows.append(dict(id=bid, label=label, wave=wave, v={m: getter(models[m]) for m in names}))

    add("cruxeval_o", "CRUXEval-O", "ext", lambda d: d["external_scores"]["cruxeval_o"]["acc_pct"], ext)
    add("humaneval_plus", "HumanEval+", "ext", lambda d: d["external_scores"]["humaneval_plus"]["pass_at_1_pct"], ext)
    add("math500", "MATH-500", "ext", lambda d: d["external_scores"]["math500"]["acc_pct"], ext)
    add("cti_rcm", "CTI-RCM", "ext", lambda d: d["external_scores"]["cti_rcm"]["acc_pct"], ext)
    add("pb_gsm8k", "ProcessBench-GSM8K†", "ext",
        lambda d: d["external_scores"]["processbench_gsm8k"]["error_acc_pct"], ext)
    w15 = jload(P["w15"])["models"]
    add("castle", "CASTLE-C250", "w15", lambda d: d["castle_c250"]["acc_pct"], w15)
    add("netconfeval", "NetConfEval conflict", "w15", lambda d: d["netconfeval_conflict"]["acc_pct"], w15)
    add("slopsquat", "Slopsquat AST-valid", "w15", lambda d: d["slopsquat_pypi300"]["ast_valid_pct"], w15)
    add("proofnet", "ProofNet-Verified", "w15", lambda d: d["proofnet_verified"]["observed_mixed_pct"], w15)
    add("minif2f", "miniF2F-v2s", "w15", lambda d: d["minif2f_v2s_test"]["observed_mixed_pct"], w15)
    w16 = jload(P["w16"])["models"]
    add("mbpp_plus", "MBPP+", "w16", lambda d: d["mbpp_plus"]["pass_at_1_pct"], w16)
    add("bigo", "BigO(Bench) static", "w16", lambda d: d["bigobench_static"]["acc_pct"], w16)
    add("gsm8k", "GSM8K-500", "w16", lambda d: d["gsm8k_500"]["acc_pct"], w16)
    add("he_decompile", "HumanEval-Decompile O0", "w16", lambda d: d["humaneval_decompile_o0"]["re_exec_pct"], w16)
    add("lcb", "LiveCodeBench v6", "w16", lambda d: d["livecodebench_test6"]["pass_at_1_pct"], w16)
    w17 = jload(P["w17"])["models"]
    for key, lab in [("cti_mcq_1000", "CTI-MCQ"), ("mmlu_computer_security", "MMLU Computer Security"),
                     ("mmlu_college_mathematics", "MMLU College Math"),
                     ("mmlu_college_computer_science", "MMLU College CS"), ("mmlu_formal_logic", "MMLU Formal Logic")]:
        add(key, lab, "w17", lambda d, key=key: d["mcq_logprob"][key]["acc_pct"], w17)
    add("cti_vsp", "CTI-VSP per-metric", "w17", lambda d: d["cti_vsp_500"]["per_metric_acc_pct"], w17)
    for s, lab in [("amc23", "AMC 23"), ("aime24", "AIME 24"), ("aime25", "AIME 25")]:
        add(s, lab, "w17", lambda d, s=s: d["comp_math_100"]["by_suite"][s]["acc_pct"], w17)
    add("minerva", "Minerva-Math", "w17", lambda d: d["minerva_math_272"]["acc_pct"], w17)
    add("pb_math", "ProcessBench-MATH†", "w17", lambda d: d["processbench_math_500"]["error_acc_pct"], w17)
    w18 = jload(P["w18"])["models"]
    for key, lab in [("mmlu_pro_stem1000", "MMLU-Pro STEM"), ("arc_challenge", "ARC-Challenge"),
                     ("boolq_1000", "BoolQ"), ("bbh_boolean", "BBH Boolean Expr."),
                     ("bbh_track5", "BBH Tracking-5"), ("bbh_deduct5", "BBH Deduction-5")]:
        add(key, lab, "w18", lambda d, key=key: d["mcq_logprob"][key]["acc_pct"], w18)
    add("bbh_dyck", "BBH Dyck", "w18", lambda d: d["bbh_dyck"]["acc_pct"], w18)
    add("cruxeval_i", "CRUXEval-I", "w18", lambda d: d["cruxeval_i"]["acc_pct"], w18)
    add("ds1000", "DS-1000", "w18", lambda d: d["ds1000_300"]["acc_pct"], w18)
    w19 = jload(P["w19"])["models"]
    for key, lab, f in [("truthfulqa_mc1", "TruthfulQA MC1", "acc_norm_pct"),
                        ("hellaswag_1000", "HellaSwag", "acc_norm_pct"),
                        ("winogrande_xl", "WinoGrande", "acc_norm_pct"), ("openbookqa", "OpenBookQA", "acc_pct"),
                        ("sciq_1000", "SciQ", "acc_pct"), ("mmlu_abstract_algebra", "MMLU Abstract Algebra", "acc_pct"),
                        ("mmlu_high_school_mathematics", "MMLU HS Math", "acc_pct"),
                        ("mmlu_machine_learning", "MMLU Machine Learning", "acc_pct"),
                        ("mmlu_security_studies", "MMLU Security Studies", "acc_pct"),
                        ("processbench_olympiad_500", "ProcessBench-Olympiad†", "error_acc_pct"),
                        ("processbench_omnimath_500", "ProcessBench-OmniMath†", "error_acc_pct")]:
        add(key, lab, "w19", lambda d, key=key, f=f: d[key][f], w19)
    for r in rows:
        best = max(F01, key=lambda m: (r["v"][m], m == "F01_SFT_5p5h"))
        r["best_model"] = best
        r["best"] = r["v"][best]
        r["base"] = r["v"]["Base"]
        r["delta"] = round(r["best"] - r["base"], 4)
    return rows


def load_all():
    d = {}
    d["wave1"] = parse_verifier(P["wave1_log"])
    d["f02"] = parse_verifier(P["f02_log"])
    d["mega"] = parse_mega()
    bpb = jload(P["bpb"])["models"]
    d["bpb"] = {m: {s: v["bpb"] for s, v in bpb[m]["bpb"].items()} for m in bpb}
    w15 = jload(P["w15"])["models"]
    d["w15"] = w15
    dumps = jload(P["w15_dump"])["dumps"]
    d["k_minif2f"] = dumps["minif2f_v2s_test"]["k"]
    d["k_proofnet"] = dumps["proofnet_verified"]["k"]
    d["benches"] = bench_rows()
    arms = {}
    for f in sorted(glob.glob(P["p3_glob"])):
        s = jload(f)
        rc = s["checkpoint_meta"]["rec_config"]
        stars = [h["stars_raw"] for h in s["history"] if "stars_raw" in h]
        arms[s["run_id"]] = dict(
            arm=rc["arm"], lora=rc["lora_rank"], steps=s["steps_completed"],
            before={k: v["bpb"] for k, v in s["val_before"].items()},
            after={k: v["bpb"] for k, v in s["val_after"].items()},
            stars_last=stars[-1] if stars else None,
            frozen=s["base_frozen_bit_identical_after_training"],
            reload=s["reload_roundtrip_byte_identical"])
    d["arms"] = arms
    return d


if __name__ == "__main__":
    d = load_all()
    for k in ("wave1", "f02"):
        print(k, d[k]["lean"], d[k]["verified"], "/", d[k]["expected"])
        for t, v in d[k]["models"].items():
            print("   ", t, v["solved"], v["n"], v["pct"], "g", v["greedy"], "k", v["k"], len(v["thms"]))
    print("mega", {k: v for k, v in d["mega"].items() if k != "prog"})
    for p in d["mega"]["prog"]:
        print("   ", p)
    print("k minif2f/proofnet", d["k_minif2f"], d["k_proofnet"])
    rows = d["benches"]
    print("n tracks", len(rows))
    for r in sorted(rows, key=lambda r: -r["delta"]):
        print(f"  {r['delta']:+7.2f}  {r['label']:<28} {r['base']:6.2f} -> {r['best']:6.2f} {r['best_model']}  {r['wave']}")
    for a, v in d["arms"].items():
        print(a, v)
