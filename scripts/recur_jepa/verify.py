"""Lean 4.34.1 capture and certificate checks. Only execute generated cases."""
import hashlib
import json
import os
import re
import shutil
import subprocess

from .cases import lean_job


def digest(data):
    return hashlib.sha256(data).hexdigest()


def parse(messages, cases, locations):
    """Require both independently restored successors and the full proof receipt."""
    states = {c.key: [None] * 3 for c in cases}
    receipts = set()
    for line in messages.splitlines():
        if not line.strip():
            continue
        m = json.loads(line)
        data = m["data"].strip()
        if m["severity"] == "error" or "sorryAx" in data or "uses 'sorry'" in data:
            raise ValueError(data[:500])
        if m["severity"] != "information":
            continue
        if data.startswith("RJ02B "):
            key, pos = locations[m["pos"]["line"]]
            goals = json.loads(data[6:])
            if states[key][pos] is not None or len(goals) != 1:
                raise ValueError(f"{key}: expected exactly one open goal per observation")
            states[key][pos] = goals[0]
        elif "axiom" in data:
            match = re.fullmatch(r"'?(rj_\w+)'? does not depend on any axioms\.?", data)
            if not match or match[1] in receipts:
                raise ValueError(f"unexpected axiom receipt: {data[:200]}")
            receipts.add(match[1])
    if receipts != set(states):
        raise ValueError("missing or extra theorem receipts")
    for c in cases:
        for state, target in zip(states[c.key], (c.goal, *c.choices)):
            if not state or not state.get("pretty") or state.get("locals") != c.context:
                raise ValueError(f"{c.key}: missing state or unexpected local context")
            if state.get("target") != target:
                raise ValueError(f"{c.key}: unexpected elaborated goal")
    return states


def preflight(lean, timeout):
    exe = shutil.which(lean)
    if not exe:
        raise FileNotFoundError("Lean 4.34.1 required for run. Use smoke for Python fixtures.")
    # Keep the name of an elan shim intact. Do not resolve symlinks.
    exe = os.path.abspath(exe)
    version = subprocess.run([exe, "--version"], check=True, capture_output=True,
                             text=True, encoding="utf-8", timeout=timeout).stdout.strip()
    if not re.search(r"\bversion 4\.34\.1(?:[,\s)]|$)", version):
        raise RuntimeError(f"need Lean 4.34.1, found {version}")
    return exe, version


def capture(cases, out, toolchain, timeout):
    exe, version = toolchain
    result, batches = {}, []
    for start in range(0, len(cases), 64):
        chunk = cases[start:start + 64]
        code, locations = lean_job(chunk)
        path = out / f"batch_{start:04d}.lean"
        path.write_bytes(code.encode())
        runs = []
        for trial in (1, 2):
            proc = subprocess.run([exe, "--json", str(path.resolve())],
                                  text=True, encoding="utf-8", capture_output=True, timeout=timeout)
            log = out / f"{path.stem}_{trial}.jsonl"
            log.write_bytes(proc.stdout.encode())
            log.with_suffix(".stderr").write_bytes(proc.stderr.encode())
            if proc.returncode:
                raise RuntimeError(f"Lean failed. Inspect {log} and its .stderr file")
            runs.append(parse(proc.stdout, chunk, locations))
        if runs[0] != runs[1]:
            raise ValueError(f"{path.name}: traces differed between fresh Lean processes")
        batches.append({"file": path.name, "sha256": digest(path.read_bytes()), "cases": len(chunk)})
        result.update(runs[0])
    return result, {"version": version, "batches": batches, "replays": 2,
                    "axiom_free_declarations": len(result)}
