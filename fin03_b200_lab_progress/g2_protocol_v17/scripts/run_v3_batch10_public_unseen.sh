#!/usr/bin/env bash
set -euo pipefail

SCRIPT_PATH="$(readlink -f "$0")"
export BATCH10_SCRIPT_PATH="$SCRIPT_PATH"

if [ "${1:-}" = "--self-test-resume" ]; then
  export BATCH10_SELF_TEST_RESUME=1
else
  export BATCH10_SELF_TEST_RESUME=0
  export HOME=/home/researcher
  export PATH="/home/researcher/.local/bin:/home/researcher/.elan/bin:$PATH"
  export TMPDIR="/home/researcher/.tmp"
  export COMPARATOR_LEAN4EXPORT="/home/researcher/.local/bin/lean4export"
  export COMPARATOR_LANDRUN="/home/researcher/.local/bin/landrun"
  export COMPARATOR_NANODA="/home/researcher/.local/bin/nanoda_bin"
  mkdir -p "$TMPDIR"
fi

python3 - <<'PY'
import hashlib, json, math, os, pathlib, re, shutil, signal, subprocess, sys, tempfile, time
from datetime import datetime, timezone

def run_with_pg_timeout(cmd, cwd, timeout_s, text=True):
    proc = subprocess.Popen(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=text, start_new_session=True)
    try:
        out, _ = proc.communicate(timeout=timeout_s)
        return proc.returncode, out, False
    except subprocess.TimeoutExpired:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except Exception:
            proc.kill()
        out, _ = proc.communicate()
        return -124, (out or ("" if text else b"")), True

def sha256_file(p: pathlib.Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def _is_hex64(s) -> bool:
    return isinstance(s, str) and len(s) == 64 and all(c in "0123456789abcdef" for c in s) and len(set(s)) > 1

def compute_terminal_flags(comp_ok: bool, pc_rc: int, pc_to: bool, exp_ok: bool, det_ok: bool, direct_nanoda_rc: int, pn_to: bool):
    """Canonical Batch 10 terminal outcome & non-pass reasons (aligned 1-to-1 with Role 3 consumer!).
    Timeout is defined strictly by wrapper-enforced timeout (`pc_to`/`pn_to`, sentinel rc == -124),
    NEVER conflated with a child process self-exiting with positive code 124.
    """
    if pc_to != (pc_rc == -124):
        raise ValueError(f"BATCH10_TIMEOUT_SENTINEL_MISMATCH: pc_to={pc_to} pc_rc={pc_rc}")
    if pn_to != (direct_nanoda_rc == -124):
        raise ValueError(f"BATCH10_TIMEOUT_SENTINEL_MISMATCH: pn_to={pn_to} direct_nanoda_rc={direct_nanoda_rc}")
    if pc_rc != 0 or pc_to:
        comp_ok = False
    reasons = []
    if pc_to:
        reasons.append("pinned_comparator_timeout")
    elif not comp_ok:
        reasons.append("pinned_comparator_failed")
    if comp_ok and not exp_ok:
        reasons.append("export_failed")
    if comp_ok and exp_ok and not det_ok:
        reasons.append("export_determinism_failed")
    if comp_ok and exp_ok:
        if pn_to:
            reasons.append("direct_nanoda_timeout")
        elif direct_nanoda_rc != 0:
            reasons.append("direct_nanoda_failed")
    is_pass = bool(comp_ok and pc_rc == 0 and not pc_to and exp_ok and det_ok and direct_nanoda_rc == 0 and not pn_to and not reasons)
    term_outcome = "CERTIFIED_PASS" if is_pass else ("TIMEOUT" if (pc_to or pn_to) else "FAILED")
    return comp_ok, is_pass, term_outcome, reasons

def validate_batch10_run_row(
    r: dict,
    expected_producer_sha256: str,
    expected_git_commit: str,
    expected_raw_manifest_sha256: str,
    expected_env_pins: dict,
    expected_tool_shas: dict,
    planned_challenges: set[str],
    expected_theorems_by_challenge: dict[str, list[str]],
) -> None:
    """Fail-closed per-row provenance AND terminal consistency validation (used on resume)."""
    if not isinstance(r, dict) or not isinstance(r.get("challenge"), str) or not r["challenge"]:
        raise RuntimeError("BATCH10_RESUME_PROVENANCE_MISMATCH: invalid row in prior runs")
    ch = r["challenge"]
    if ch not in planned_challenges:
        raise RuntimeError(f"BATCH10_RESUME_PROVENANCE_MISMATCH: unplanned challenge {ch}")
    if r.get("producer_script_sha256") != expected_producer_sha256:
        raise RuntimeError(f"BATCH10_RESUME_PROVENANCE_MISMATCH: row {ch} producer_script_sha256 mismatch")
    if r.get("git_commit") != expected_git_commit:
        raise RuntimeError(f"BATCH10_RESUME_PROVENANCE_MISMATCH: row {ch} git_commit mismatch")
    if r.get("raw_manifest_sha256") != expected_raw_manifest_sha256:
        raise RuntimeError(f"BATCH10_RESUME_PROVENANCE_MISMATCH: row {ch} raw_manifest_sha256 mismatch")
    if r.get("env_pins") != expected_env_pins:
        raise RuntimeError(f"BATCH10_RESUME_PROVENANCE_MISMATCH: row {ch} env_pins mismatch")
    if r.get("tool_sha256s") != expected_tool_shas:
        raise RuntimeError(f"BATCH10_RESUME_PROVENANCE_MISMATCH: row {ch} tool_sha256s mismatch")

    for bf in ("pinned_comparator_ok", "pinned_comparator_timed_out", "export_ok", "export_deterministic_verified", "direct_nanoda_timed_out", "certified_pass"):
        if not isinstance(r.get(bf), bool):
            raise RuntimeError(f"BATCH10_RESUME_PROVENANCE_MISMATCH: row {ch} missing/non-bool {bf}")
    pc_rc = r.get("pinned_comparator_exit_code")
    dn_rc = r.get("direct_nanoda_exit_code")
    if isinstance(pc_rc, bool) or not isinstance(pc_rc, int) or isinstance(dn_rc, bool) or not isinstance(dn_rc, int):
        raise RuntimeError(f"BATCH10_RESUME_PROVENANCE_MISMATCH: row {ch} missing/non-int exit codes")
    el = r.get("elapsed_s")
    if isinstance(el, bool) or not isinstance(el, (int, float)) or not math.isfinite(float(el)) or float(el) < 0.0:
        raise RuntimeError(f"BATCH10_RESUME_PROVENANCE_MISMATCH: row {ch} invalid/non-finite elapsed_s")
    thms = r.get("theorem_names")
    exp_thms = expected_theorems_by_challenge.get(ch)
    if (
        not isinstance(thms, list)
        or not thms
        or not all(isinstance(x, str) and x for x in thms)
        or not exp_thms
        or set(thms) != set(exp_thms)
    ):
        raise RuntimeError(f"BATCH10_RESUME_PROVENANCE_MISMATCH: row {ch} theorem_names mismatch {thms!r} != {exp_thms!r}")
    npr = r.get("nonpass_reasons")
    if not isinstance(npr, list) or not all(isinstance(x, str) and x for x in npr):
        raise RuntimeError(f"BATCH10_RESUME_PROVENANCE_MISMATCH: row {ch} missing/invalid nonpass_reasons")

    comp_ok = r["pinned_comparator_ok"]
    pc_to = r["pinned_comparator_timed_out"]
    exp_ok = r["export_ok"]
    det_ok = r["export_deterministic_verified"]
    pn_to = r["direct_nanoda_timed_out"]
    if not (comp_ok and exp_ok):
        if det_ok is not False or dn_rc != -1 or pn_to is not False:
            raise RuntimeError(f"BATCH10_RESUME_PROVENANCE_MISMATCH: row {ch} inconsistent downstream fields when comp_ok/exp_ok false")
    else:
        if not _is_hex64(r.get("export_sha256")):
            raise RuntimeError(f"BATCH10_RESUME_PROVENANCE_MISMATCH: row {ch} missing valid export_sha256 when comp_ok and exp_ok")
    try:
        exp_comp_ok, exp_cert, exp_term, exp_reasons = compute_terminal_flags(
            comp_ok, pc_rc, pc_to, exp_ok, det_ok, dn_rc, pn_to
        )
    except ValueError as exc:
        raise RuntimeError(f"BATCH10_RESUME_PROVENANCE_MISMATCH: row {ch} {exc}") from exc
    if (
        comp_ok != exp_comp_ok
        or r["certified_pass"] != exp_cert
        or r.get("terminal_outcome") != exp_term
        or npr != exp_reasons
    ):
        raise RuntimeError(
            f"BATCH10_RESUME_PROVENANCE_MISMATCH: row {ch} contradictory terminal flags "
            f"got=({comp_ok},{r['certified_pass']},{r.get('terminal_outcome')},{npr}) "
            f"expected=({exp_comp_ok},{exp_cert},{exp_term},{exp_reasons})"
        )

def load_verified_resume_runs(
    sum_p: pathlib.Path,
    expected_producer_sha256: str,
    expected_git_commit: str,
    expected_raw_manifest_sha256: str,
    expected_env_pins: dict,
    expected_tools: dict,
    planned_challenges: set[str],
    expected_theorems_by_challenge: dict[str, list[str]],
) -> list[dict]:
    """Fail-closed resume provenance & terminal-evidence check (`G2-07` v14)."""
    if not sum_p.exists():
        return []
    prev = json.loads(sum_p.read_text(encoding="utf-8"))
    if not isinstance(prev, dict) or not isinstance(prev.get("runs"), list):
        raise RuntimeError("BATCH10_RESUME_PROVENANCE_MISMATCH: malformed prior summary JSON")

    expected_tool_shas = {k: v["sha256"] for k, v in expected_tools.items()}
    prev_tools = prev.get("tools")
    prev_tool_shas = (
        {k: (v.get("sha256") if isinstance(v, dict) else None) for k, v in prev_tools.items()}
        if isinstance(prev_tools, dict) else {}
    )

    if prev.get("producer_script_sha256") != expected_producer_sha256:
        raise RuntimeError(
            f"BATCH10_RESUME_PROVENANCE_MISMATCH: producer_script_sha256 "
            f"{prev.get('producer_script_sha256')!r} != {expected_producer_sha256!r}"
        )
    if prev.get("git_commit") != expected_git_commit:
        raise RuntimeError(
            f"BATCH10_RESUME_PROVENANCE_MISMATCH: git_commit "
            f"{prev.get('git_commit')!r} != {expected_git_commit!r}"
        )
    if prev.get("raw_manifest_sha256") != expected_raw_manifest_sha256:
        raise RuntimeError(
            f"BATCH10_RESUME_PROVENANCE_MISMATCH: raw_manifest_sha256 "
            f"{prev.get('raw_manifest_sha256')!r} != {expected_raw_manifest_sha256!r}"
        )
    if prev.get("env_pins") != expected_env_pins:
        raise RuntimeError("BATCH10_RESUME_PROVENANCE_MISMATCH: env_pins changed")
    if prev_tool_shas != expected_tool_shas:
        raise RuntimeError(
            f"BATCH10_RESUME_PROVENANCE_MISMATCH: tool_sha256s {prev_tool_shas!r} != {expected_tool_shas!r}"
        )

    verified_runs: list[dict] = []
    seen: set[str] = set()
    for r in prev["runs"]:
        validate_batch10_run_row(
            r, expected_producer_sha256, expected_git_commit,
            expected_raw_manifest_sha256, expected_env_pins, expected_tool_shas,
            planned_challenges, expected_theorems_by_challenge,
        )
        ch = r["challenge"]
        if ch in seen:
            raise RuntimeError(f"BATCH10_RESUME_PROVENANCE_MISMATCH: duplicate challenge row {ch}")
        seen.add(ch)
        verified_runs.append(r)
    return verified_runs

if os.environ.get("BATCH10_SELF_TEST_RESUME") == "1":
    tmpd = pathlib.Path(tempfile.mkdtemp(prefix="b10-resume-selftest-"))
    try:
        sp = tmpd / "v3_batch10_summary.json"
        prod = "a" * 64
        commit = "231fff3d84657fd4e36282e32c099d048bbe6b68"
        rm_sha = "b" * 64
        ep = {"COMPARATOR_LEAN4EXPORT": "/a", "COMPARATOR_LANDRUN": "/b", "COMPARATOR_NANODA": "/c"}
        ts = {k: {"sha256": f"{i}" * 64} for i, k in enumerate(("comparator", "lean4export", "landrun", "nanoda_bin"), 1)}
        tshas = {k: v["sha256"] for k, v in ts.items()}
        planned = {"PartitionPrinciple", "ElementaryPositivity"}
        exp_thms_map = {
            "PartitionPrinciple": ["OAI.PartitionPilot.Forcing.TransitiveGround.exists_model_partitionPrinciple_without_choice"],
            "ElementaryPositivity": ["OAI.elementaryPositivityExpansion"],
        }
        good_row = {
            "challenge": "PartitionPrinciple",
            "terminal_outcome": "CERTIFIED_PASS",
            "certified_pass": True,
            "nonpass_reasons": [],
            "theorem_names": list(exp_thms_map["PartitionPrinciple"]),
            "pinned_comparator_ok": True,
            "pinned_comparator_exit_code": 0,
            "pinned_comparator_timed_out": False,
            "export_ok": True,
            "export_sha256": "d" * 63 + "1",
            "export_deterministic_verified": True,
            "direct_nanoda_exit_code": 0,
            "direct_nanoda_timed_out": False,
            "elapsed_s": 12.3,
            "producer_script_sha256": prod, "git_commit": commit, "raw_manifest_sha256": rm_sha,
            "env_pins": ep, "tool_sha256s": tshas,
        }
        base_doc = {
            "status": "RUNNING", "producer_script_sha256": prod, "git_commit": commit,
            "raw_manifest_sha256": rm_sha, "env_pins": ep, "tools": ts, "runs": [good_row],
        }
        sp.write_text(json.dumps(base_doc), encoding="utf-8")
        resumed = load_verified_resume_runs(sp, prod, commit, rm_sha, ep, ts, planned, exp_thms_map)
        assert len(resumed) == 1 and resumed[0]["challenge"] == "PartitionPrinciple"

        # Negative cases: ANY provenance drift, missing terminal evidence, contradictory flag, unplanned challenge,
        # non-finite elapsed_s, or wrong theorem_names MUST fail!
        neg_cases = [
            ("producer_sha_changed", {**base_doc, "producer_script_sha256": "f" * 64}),
            ("tool_sha_changed", {**base_doc, "tools": {**ts, "nanoda_bin": {"sha256": "9" * 64}}}),
            ("raw_manifest_changed", {**base_doc, "raw_manifest_sha256": "e" * 64}),
            ("git_commit_changed", {**base_doc, "git_commit": "0" * 40}),
            ("row_missing_tool_shas", {**base_doc, "runs": [{k: v for k, v in good_row.items() if k != "tool_sha256s"}]}),
            ("row_stale_producer_sha", {**base_doc, "runs": [{**good_row, "producer_script_sha256": "c" * 64}]}),
            ("row_missing_terminal_fields", {**base_doc, "runs": [{k: v for k, v in good_row.items() if k != "export_sha256"}]}),
            ("row_contradictory_flags", {**base_doc, "runs": [{**good_row, "direct_nanoda_exit_code": 1}]}),
            ("row_wrong_nonpass_reasons", {**base_doc, "runs": [{**good_row, "terminal_outcome": "FAILED", "certified_pass": False, "direct_nanoda_exit_code": 1, "nonpass_reasons": ["export_failed"]}]}),
            ("row_unplanned_challenge", {**base_doc, "runs": [{**good_row, "challenge": "RogueUnplannedChallenge"}]}),
            ("row_infinite_elapsed_s", {**base_doc, "runs": [{**good_row, "elapsed_s": float("inf")}]}),
            ("row_wrong_theorem_names", {**base_doc, "runs": [{**good_row, "theorem_names": ["OAI.WrongTheorem"]}]}),
        ]
        for label, mutated in neg_cases:
            sp.write_text(json.dumps(mutated), encoding="utf-8")
            failed = False
            try:
                load_verified_resume_runs(sp, prod, commit, rm_sha, ep, ts, planned, exp_thms_map)
            except RuntimeError as exc:
                failed = "BATCH10_RESUME_PROVENANCE_MISMATCH" in str(exc)
            assert failed, f"Expected resume rejection for {label}"

        # Terminal-row agreement self-checks (including child self-exit 124 with timed_out=False!)
        c1, p1, t1, r1 = compute_terminal_flags(True, 0, False, True, True, -124, True)
        assert c1 is True and p1 is False and t1 == "TIMEOUT" and r1 == ["direct_nanoda_timeout"]
        c2, p2, t2, r2 = compute_terminal_flags(True, 0, False, True, False, 0, False)
        assert c2 is True and p2 is False and t2 == "FAILED" and r2 == ["export_determinism_failed"]
        c3, p3, t3, r3 = compute_terminal_flags(True, 0, False, True, True, 0, False)
        assert c3 is True and p3 is True and t3 == "CERTIFIED_PASS" and r3 == []
        c4, p4, t4, r4 = compute_terminal_flags(False, 124, False, False, False, -1, False)
        assert c4 is False and p4 is False and t4 == "FAILED" and r4 == ["pinned_comparator_failed"]

        print(json.dumps({"batch10_resume_and_terminal_selftest": "PASS", "negative_cases_rejected": len(neg_cases)}, indent=2))
    finally:
        shutil.rmtree(tmpd, ignore_errors=True)
    sys.exit(0)

git_repo = "/mnt/e/AI_RESEARCH_DATA/datasets/openai-math"
commit = "231fff3d84657fd4e36282e32c099d048bbe6b68"
work_dir = pathlib.Path("/opt/research_cache/oai_kernel_v4341")
out_dir = pathlib.Path("/mnt/e/AI_RESEARCH_DATA/runs/v952_comparator_v3_batch10")
exp_dir = out_dir / "exports"
cfg_dir = out_dir / "configs"
log_dir = out_dir / "logs"
for d in (exp_dir, cfg_dir, log_dir):
    d.mkdir(parents=True, exist_ok=True)

producer_script_p = pathlib.Path(os.environ["BATCH10_SCRIPT_PATH"])
producer_script_sha256 = sha256_file(producer_script_p)

batch10_challenges = json.loads(
    pathlib.Path("/mnt/f/AI_RESEARCH_WORKSPACE/research_v952/batch10_public_unseen_list.json").read_text(encoding="utf-8")
)

PRIMITIVE_TARGETS = [
    "Nat.add", "Nat.sub", "Nat.mul", "Nat.pow", "Nat.gcd", "Nat.div", "Nat.mod",
    "Nat.beq", "Nat.ble", "Nat.land", "Nat.lor", "Nat.xor", "Nat.shiftLeft", "Nat.shiftRight",
    "String.ofList", "Char.ofNat", "List", "eagerReduce",
    "Nat", "String", "String.mk", "Char", "optParam", "autoParam", "semiOutParam", "outParam",
]
IMP_RE = re.compile(r"^\s*(?:public\s+)?import\s+([A-Za-z0-9_.]+)")

def git_show_bytes(rel_under_lean: str) -> bytes:
    proc = subprocess.run(
        ["git", "-c", f"safe.directory={git_repo}", "-C", git_repo, "show", f"{commit}:lean/{rel_under_lean}"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True,
    )
    return proc.stdout

raw_manifest = {}
expected_theorems_by_challenge = {}
extract_queue = []
for ch in batch10_challenges:
    cfg_rel = f"ComparatorChallenges/{ch}.json"
    cfg_bytes = git_show_bytes(cfg_rel)
    raw_manifest[cfg_rel] = hashlib.sha256(cfg_bytes).hexdigest()
    dst = work_dir / cfg_rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(cfg_bytes)
    cfg = json.loads(cfg_bytes.decode("utf-8"))
    expected_theorems_by_challenge[ch] = list(cfg.get("theorem_names", []))
    extract_queue.append(cfg["challenge_module"])
    extract_queue.append(cfg["solution_module"])

seen_mods = set()
while extract_queue:
    mod = extract_queue.pop()
    if mod in seen_mods:
        continue
    seen_mods.add(mod)
    if not (mod.startswith("OAI.") or mod.startswith("ComparatorChallenges.")):
        continue
    rel = mod.replace(".", "/") + ".lean"
    raw = git_show_bytes(rel)
    raw_manifest[rel] = hashlib.sha256(raw).hexdigest()
    dst = work_dir / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(raw)
    for line in raw.decode("utf-8", errors="replace").splitlines():
        m = IMP_RE.match(line)
        if m:
            imp = m.group(1)
            if (imp.startswith("OAI.") or imp.startswith("ComparatorChallenges.")) and imp not in seen_mods:
                extract_queue.append(imp)

manifest_path = out_dir / "batch10_raw_git_blob_sources.sha256.json"
manifest_path.write_text(json.dumps(dict(sorted(raw_manifest.items())), indent=2) + "\n", encoding="utf-8")
raw_manifest_sha256 = sha256_file(manifest_path)

env_pins = {
    "COMPARATOR_LEAN4EXPORT": os.environ["COMPARATOR_LEAN4EXPORT"],
    "COMPARATOR_LANDRUN": os.environ["COMPARATOR_LANDRUN"],
    "COMPARATOR_NANODA": os.environ["COMPARATOR_NANODA"],
}
tools = {
    k: {"resolved_path": pstr, "bytes": pathlib.Path(pstr).stat().st_size, "sha256": sha256_file(pathlib.Path(pstr))}
    for k, pstr in [
        ("comparator", "/home/researcher/.local/bin/comparator"),
        ("lean4export", env_pins["COMPARATOR_LEAN4EXPORT"]),
        ("landrun", env_pins["COMPARATOR_LANDRUN"]),
        ("nanoda_bin", env_pins["COMPARATOR_NANODA"]),
    ]
}
tool_sha256s = {k: v["sha256"] for k, v in tools.items()}

sum_p = out_dir / "v3_batch10_summary.json"
runs = load_verified_resume_runs(
    sum_p, producer_script_sha256, commit, raw_manifest_sha256, env_pins, tools,
    set(batch10_challenges), expected_theorems_by_challenge,
)
done_set = {r["challenge"] for r in runs}

def write_summary(is_terminal: bool):
    sum_p.write_text(
        json.dumps({
            "schema_version": "v9.5.2-comparator-v3-batch10-summary-v2",
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "status": "COMPLETED" if is_terminal else "RUNNING",
            "completed_all_planned_runs": bool(is_terminal and len(runs) == len(batch10_challenges)),
            "git_commit": commit,
            "producer_script_path": str(producer_script_p),
            "producer_script_sha256": producer_script_sha256,
            "uid": os.getuid(),
            "raw_manifest_bytes": manifest_path.stat().st_size,
            "raw_manifest_sha256": raw_manifest_sha256,
            "raw_manifest_file_count": len(raw_manifest),
            "env_pins": env_pins,
            "tools": tools,
            "runs": runs,
        }, indent=2),
        encoding="utf-8",
    )

for ch in batch10_challenges:
    if ch in done_set:
        continue
    orig_cfg_path = work_dir / "ComparatorChallenges" / f"{ch}.json"
    orig_cfg = json.loads(orig_cfg_path.read_text(encoding="utf-8"))
    axioms = orig_cfg.get("permitted_axioms", [])
    thms = orig_cfg.get("theorem_names", [])
    defs = orig_cfg.get("definition_names") or []
    sol_mod = orig_cfg["solution_module"]
    builtin = ["Quot", "Quot.mk", "Quot.lift", "Quot.ind"] if "Quot.sound" in axioms else []
    export_targets = builtin + thms + axioms + PRIMITIVE_TARGETS + defs

    t0 = time.perf_counter()
    v3_cfg = dict(orig_cfg)
    v3_cfg["enable_nanoda"] = True
    v3_cfg_path = cfg_dir / f"{ch}_comparator_v3.json"
    v3_cfg_path.write_text(json.dumps(v3_cfg, indent=2) + "\n", encoding="utf-8")
    clog_path = log_dir / f"pinned_comparator_{ch}.log"
    pc_rc, pc_out, pc_to = run_with_pg_timeout(
        ["/usr/bin/time", "-v", "lake", "env", "/home/researcher/.local/bin/comparator", str(v3_cfg_path)],
        cwd=str(work_dir), timeout_s=600, text=True,
    )
    clog_path.write_text(pc_out + ("\n[TIMEOUT_600S_KILLED]\n" if pc_to else ""), encoding="utf-8")
    comp_ok = (not pc_to) and ("Your solution is okay!" in pc_out) and (pc_rc == 0)

    exp_path = exp_dir / f"{ch}_solution.export"
    exp_cmd = ["lake", "env", env_pins["COMPARATOR_LEAN4EXPORT"], sol_mod, "--"] + export_targets
    p1 = subprocess.run(exp_cmd, cwd=str(work_dir), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    exp_ok = (p1.returncode == 0)
    exp_sha1 = exp_sha2 = None
    exp_bytes_len = 0
    direct_nanoda_rc = -1
    pn_to = False
    ncfg_sha = nlog_sha = None
    ncfg_bytes = nlog_bytes = 0
    nlog_path = log_dir / f"direct_nanoda_{ch}.log"
    ncfg_path = cfg_dir / f"{ch}_nanoda_direct.json"
    if exp_ok and comp_ok:
        exp_bytes = p1.stdout
        exp_bytes_len = len(exp_bytes)
        exp_path.write_bytes(exp_bytes)
        exp_sha1 = hashlib.sha256(exp_bytes).hexdigest()
        p2 = subprocess.run(exp_cmd, cwd=str(work_dir), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        exp_sha2 = hashlib.sha256(p2.stdout).hexdigest() if p2.returncode == 0 else None
        nanoda_cfg = {
            "use_stdin": False,
            "export_file_path": str(exp_path),
            "permitted_axioms": axioms,
            "unpermitted_axiom_hard_error": True,
            "num_threads": 4,
            "nat_extension": True,
            "string_extension": True,
        }
        ncfg_path.write_text(json.dumps(nanoda_cfg, indent=2) + "\n", encoding="utf-8")
        ncfg_bytes = ncfg_path.stat().st_size
        ncfg_sha = sha256_file(ncfg_path)
        landrun_cmd = [
            env_pins["COMPARATOR_LANDRUN"],
            "--best-effort", "--ro", "/", "--rw", "/dev", "-ldd", "-add-exec",
            "--ro", str(ncfg_path), "--ro", str(exp_path),
            "--", env_pins["COMPARATOR_NANODA"], str(ncfg_path),
        ]
        pn_rc, pn_out, pn_to = run_with_pg_timeout(landrun_cmd, cwd=str(work_dir), timeout_s=300, text=True)
        nlog_path.write_text(pn_out + ("\n[TIMEOUT_300S_KILLED]\n" if pn_to else ""), encoding="utf-8")
        direct_nanoda_rc = pn_rc
        nlog_bytes = nlog_path.stat().st_size
        nlog_sha = sha256_file(nlog_path)

    elapsed = round(time.perf_counter() - t0, 3)
    det_ok = bool(exp_sha1 and exp_sha1 == exp_sha2)
    comp_ok, is_pass, term_outcome, nonpass_reasons = compute_terminal_flags(
        comp_ok, pc_rc, pc_to, exp_ok, det_ok, direct_nanoda_rc, pn_to
    )
    rec = {
        "challenge": ch,
        "terminal_outcome": term_outcome,
        "certified_pass": is_pass,
        "nonpass_reasons": nonpass_reasons,
        "challenge_module": orig_cfg["challenge_module"],
        "solution_module": sol_mod,
        "theorem_names": thms,
        "theorem_count": len(thms),
        "permitted_axioms": axioms,
        "export_ok": exp_ok,
        "export_file": str(exp_path),
        "export_bytes": exp_bytes_len,
        "export_sha256": exp_sha1,
        "export_deterministic_verified": det_ok,
        "direct_nanoda_exit_code": direct_nanoda_rc,
        "direct_nanoda_timed_out": pn_to,
        "direct_nanoda_config": str(ncfg_path),
        "direct_nanoda_config_bytes": ncfg_bytes,
        "direct_nanoda_config_sha256": ncfg_sha,
        "direct_nanoda_log": str(nlog_path),
        "direct_nanoda_log_bytes": nlog_bytes,
        "direct_nanoda_log_sha256": nlog_sha,
        "pinned_comparator_exit_code": pc_rc,
        "pinned_comparator_timed_out": pc_to,
        "pinned_comparator_nanoda_ok": "nanoda kernel accepts the solution" in pc_out,
        "pinned_comparator_lean_ok": "Lean default kernel accepts the solution" in pc_out,
        "pinned_comparator_ok": comp_ok,
        "pinned_comparator_config": str(v3_cfg_path),
        "pinned_comparator_config_bytes": v3_cfg_path.stat().st_size,
        "pinned_comparator_config_sha256": sha256_file(v3_cfg_path),
        "pinned_comparator_log": str(clog_path),
        "pinned_comparator_log_bytes": clog_path.stat().st_size,
        "pinned_comparator_log_sha256": sha256_file(clog_path),
        "producer_script_sha256": producer_script_sha256,
        "git_commit": commit,
        "raw_manifest_sha256": raw_manifest_sha256,
        "tool_sha256s": tool_sha256s,
        "uid": os.getuid(),
        "euid": os.geteuid(),
        "env_pins": env_pins,
        "elapsed_s": elapsed,
    }
    runs.append(rec)
    write_summary(is_terminal=False)

write_summary(is_terminal=True)
print("V3_BATCH10_9OF9_COMPLETE=True", flush=True)
PY
