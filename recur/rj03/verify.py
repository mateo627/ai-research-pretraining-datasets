"""Generate closed Lean declarations from the panel. No user-supplied tactics."""
from __future__ import annotations

import os
from pathlib import Path
import shutil
import subprocess

from ..rj02b.backend import COMMIT, PIN, ROOT, messages
from .panel import NODES, SLOTS, paths_for


def theorem(case, slot):
    return f"rj03_{case.key}_{slot}"


def source(panel, *, paths=paths_for):
    lines = ["import Lean", "set_option autoImplicit false", "set_option linter.unusedVariables false"]
    names = " ".join(f"P{i}" for i in range(NODES))
    for case in panel:
        s = case.state
        rules = [f"(r{i} : P{a} → P{b})" for i, (a, b) in enumerate(s.rules)]
        statement = f"({names} : Prop) (h : P{s.fact}) " + " ".join(rules)
        for k, path in enumerate(paths(case)):
            name = theorem(case, k)
            opening = k//2 if case.split == "fork" else k
            lines.append(f"\ntheorem {name} {statement} : P{s.options[0]} ∨ P{s.options[1]} := by")
            lines.append(f"  {SLOTS[opening]}")
            # Each 'change' checks definitional equality to the scripted open goal.
            for goal, step in zip(path["goals"][:-1], path["steps"], strict=True):
                lines.extend((f"  change P{goal}", f"  apply r{step}"))
            lines.extend((f"  change P{s.fact}", "  assumption", f"#print axioms {name}"))
    return "\n".join(lines) + "\n"


def validate(panel, log):
    wanted = {
        f"'{theorem(c, k)}' does not depend on any axioms"
        for c in panel for k in range(4 if c.split == "fork" else 2)
    }
    seen = list(messages(log))
    if len(wanted) != sum(4 if c.split == "fork" else 2 for c in panel) or len(seen) != len(wanted) or set(seen) != wanted:
        raise ValueError("Incomplete, duplicate or unexpected Lean evidence")
    return len(seen)


def valid_version(version):
    return version.startswith(f"Lean (version {PIN},") and f"commit {COMMIT}," in version


def replay(panel, out: Path, lean, timeout, *, paths=paths_for):
    exe = shutil.which(lean)
    if not exe:
        raise RuntimeError(f"Lean {PIN} unavailable. Install the pinned toolchain or use --lean PATH")
    env = os.environ.copy()
    for var in ("LEAN_PATH", "LEAN_SRC_PATH", "LEAN_SYSROOT", "ELAN_TOOLCHAIN"):
        env.pop(var, None)

    def invoke(*args):
        return subprocess.run(
            [str(Path(exe).absolute()), *args], cwd=ROOT, env=env, timeout=timeout,
            stdin=subprocess.DEVNULL, capture_output=True, check=False,
        )

    v = invoke("--version")
    version = v.stdout.decode().strip()
    if v.returncode or not valid_version(version):
        raise RuntimeError(f"Expected Lean {PIN} ({COMMIT}). Got {version!r}: {v.stderr.decode()[:200]}")
    target = out / "Paths.lean"
    expected = source(panel, paths=paths).encode()
    if target.is_symlink() or target.read_bytes() != expected:
        raise ValueError("Generated Lean source changed")
    p = invoke("--json", "-j2", str(target.absolute()))
    (out / "lean.log").write_bytes(p.stdout)
    if p.stderr:
        (out / "lean.stderr").write_bytes(p.stderr)
    if p.returncode or p.stderr.strip() or target.read_bytes() != expected:
        raise RuntimeError(f"Lean failed. Inspect logs under {out}")
    return version, validate(panel, p.stdout.decode())
