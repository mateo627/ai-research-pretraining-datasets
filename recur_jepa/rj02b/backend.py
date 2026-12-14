"""Run only fresh, generated Lean files. No user-supplied tactics or stored verdicts."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
from pathlib import Path

from .panel import Case, sources

PIN = "4.34.1"
COMMIT = "5045d0056413266e57c625dcd7c365b10e377c52"
ROOT = Path(__file__).resolve().parents[1]


def fixture(panel: list[Case]) -> list[dict]:
    return [
        {
            "key": f"{c.key}/{k}",
            "before": c.expected(),
            "after": c.expected(k),
            "closed": (k == c.winner),
        }
        for c in panel
        for k in range(2)
    ]


def _unique(items):
    row = dict(items)
    if len(items) != len(row):
        raise ValueError("Duplicate JSON key")
    return row


def messages(log: str):
    for line in log.splitlines():
        msg = json.loads(line, object_pairs_hook=_unique)
        if (
            not isinstance(msg, dict)
            or msg.get("severity") != "information"
            or msg.get("isSilent")
            or not isinstance(msg.get("data"), str)
        ):
            raise ValueError(f"Unexpected Lean message: {line[:240]}")
        yield msg["data"]


def validate(panel: list[Case], probes: str, replay: str) -> list[dict]:
    """Check both signed directions and every declaration, independent of log order."""
    wanted = {f"'rj_{c.key}' does not depend on any axioms" for c in panel}
    reports = list(messages(replay))
    if len(reports) != len(panel) or set(reports) != wanted:
        raise ValueError("Missing, repeated or non-axiom-free Lean declaration")

    results = {}
    for msg in messages(probes):
        if not msg.startswith("RJ02B "):
            raise ValueError("Unexpected trace message")
        row = json.loads(msg[6:], object_pairs_hook=_unique)
        if not isinstance(row, dict) or set(row) != {"before", "after", "key", "closed"}:
            raise ValueError("Incomplete transition")
        if not isinstance(row["key"], str) or row["key"] in results:
            raise ValueError("Repeated or malformed transition key")
        results[row["key"]] = row
    if len(results) != 2 * len(panel):
        raise ValueError("Expected exactly two transitions per statement")

    ordered = []
    for c in panel:
        for k in range(2):
            key = f"{c.key}/{k}"
            row = results.get(key)
            if row is None or row["closed"] is not (k == c.winner):
                raise ValueError(f"Outcome or key mismatch for {key}")
            if k and row["before"] != ordered[-1]["before"]:
                raise ValueError("The candidates started in different states")
            for name, action in [("before", None), ("after", k)]:
                actual, expected = row[name], c.expected(action)
                if (
                    not isinstance(actual, dict)
                    or set(actual) != set(expected)
                    or actual["hypotheses"] != expected["hypotheses"]
                    or actual["goal"] != expected["goal"]
                    or not isinstance(actual["text"], str)
                    or actual["text"].count("⊢") != 1
                ):
                    raise ValueError(f"Elaborated {name} state mismatch for {key}")
            ordered.append(row)
    return ordered


def prepare(panel: list[Case], out: Path) -> dict:
    files = sources(panel)
    for name, text in files.items():
        (out / name).write_bytes(text.encode())
    return {k: hashlib.sha256(v.encode()).hexdigest() for k, v in files.items()}


def run_lean(panel: list[Case], out: Path, lean: str, timeout: int) -> tuple[list[dict], str]:
    path = shutil.which(lean)
    if not path:
        raise RuntimeError(
            f"Lean {PIN} not found. Install the pinned toolchain or pass --lean PATH."
        )
    # Keep the name of an elan launcher (resolving its symlink changes argv[0]).
    binary = str(Path(path).absolute())
    env = os.environ.copy()
    for key in ("LEAN_PATH", "LEAN_SRC_PATH", "LEAN_SYSROOT", "ELAN_TOOLCHAIN"):
        env.pop(key, None)

    def invoke(*args):
        return subprocess.run(
            [binary, *args],
            cwd=ROOT,
            env=env,
            timeout=timeout,
            stdin=subprocess.DEVNULL,
            check=False,
            capture_output=True,
        )

    version = invoke("--version")
    identity = version.stdout.decode("utf-8").strip()
    if (
        version.returncode
        or not identity.startswith(f"Lean (version {PIN},")
        or f"commit {COMMIT}," not in identity
    ):
        raise RuntimeError(
            f"Expected Lean {PIN} at {COMMIT}. Got {identity!r} "
            + version.stderr.decode("utf-8", "replace")[:320]
        )
    logs = []
    for name, text in sources(panel).items():
        if not name.endswith(".lean"):
            continue
        source = out / name
        if source.is_symlink() or source.read_bytes() != text.encode():
            raise ValueError(f"Generated source changed: {name}")
        run = invoke("--json", "-j2", str(source.absolute()))
        (out / (source.stem + ".log")).write_bytes(run.stdout)
        if run.stderr:
            (out / (source.stem + ".stderr")).write_bytes(run.stderr)
        if run.returncode or run.stderr.strip() or source.read_bytes() != text.encode():
            raise RuntimeError(f"Lean failed or emitted diagnostics. Inspect {source.stem} logs.")
        logs.append(run.stdout.decode("utf-8"))
    return validate(panel, *logs), identity
