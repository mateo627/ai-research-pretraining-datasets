"""Pinned AutoRLBench public tasks. Only fetch and explicit --execute runs need network."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "Thinking-Space/AutoRLBench"
DEFAULT_CHECKOUT = ROOT / "runs" / "AutoRLBench"
LEVELS = ("issue", "solution")


def pin():
    registry = json.loads((ROOT / "UPSTREAM_REPOSITORIES.json").read_text(encoding="utf-8"))
    row, = [r for r in registry["repositories"] if r["source"] == SOURCE]
    if row["url"] != "https://github.com/" + SOURCE or not re.fullmatch(
        r"[a-f0-9]{40}", row["revision"] or ""
    ):
        raise ValueError("Expected the canonical AutoRLBench URL and a full commit SHA")
    return row["url"], row["revision"]


def git(root, *args):
    return subprocess.check_output(
        ["git", "-C", str(root), *args], text=True, encoding="utf-8"
    ).strip()


def fetch(root, url, revision):
    # Reuse only a verified tree. Never reset, clean or overwrite an existing checkout.
    if root.exists():
        return
    root.mkdir(parents=True)
    git(root, "init", "-q")
    git(root, "config", "core.autocrlf", "false")
    git(root, "remote", "add", "origin", url + ".git")
    git(root, "sparse-checkout", "set", "--cone", "autorlbench", "tasks")
    git(root, "fetch", "--depth=1", "--filter=blob:none", "--no-tags", "origin", revision)
    git(root, "checkout", "-q", "--detach", revision)


def verify(root, revision):
    if not (root / ".git").exists() or Path(git(root, "rev-parse", "--show-toplevel")).resolve() != root:
        raise ValueError("Missing AutoRLBench checkout. Run the fetch command first.")
    if git(root, "rev-parse", "HEAD") != revision:
        raise ValueError(f"Expected AutoRLBench {revision}. Use a new --checkout directory.")
    status = git(root, "status", "--porcelain", "--ignored", "--untracked-files=normal",
                 "--", ".", ":(exclude)models", ":(exclude)datasets", ":(exclude)outputs")
    if status:
        raise ValueError("Unexpected files or changes in the benchmark checkout: " + status[:300])
    files = git(root, "ls-files", "-t", "--", "autorlbench", "tasks").splitlines()
    if not files or any(not line.startswith("H ") for line in files):
        raise ValueError("A complete checkout of autorlbench/ and tasks/ is required")


def inventory(root):
    import tomllib

    for path in sorted((root / "tasks").glob("*/*/task.toml")):
        with path.open("rb") as f:
            metadata = tomllib.load(f)
        env = metadata["environment"]
        yield {
            "task": path.parent.relative_to(root / "tasks").as_posix(),
            "domain": metadata["domain"],
            "levels": [level for level in LEVELS
                       if (path.parent / "evaluations" / level / "instruction.md").is_file()],
            "gpus": env.get("gpus"),
            "image": env["image"],
            "stack": env.get("image_stack"),
        }


def select(rows, task=None, level=None, max_gpus=None, domain=None):
    if max_gpus is not None and max_gpus < 0:
        raise ValueError("--max-gpus must be nonnegative")
    result = []
    for row in rows:
        if task is not None and row["task"] != task:
            continue
        if level and level not in row["levels"]:
            continue
        if domain and row["domain"].casefold() != domain.casefold():
            continue
        if max_gpus is not None and (row["gpus"] is None or row["gpus"] > max_gpus):
            continue
        result.append(row)
    if not result:
        raise ValueError("No matching task for this name, level or filter. Check list first.")
    return result


def harness(*args):
    return [sys.executable, "-E", "-B", "-S", "-m", "autorlbench", *args]


def validate(root, task):
    run = subprocess.run(harness("validate", "tasks/" + task), cwd=root,
                         stdout=subprocess.PIPE, text=True, encoding="utf-8")
    report = json.loads(run.stdout)
    return {"task": task, "ok": run.returncode == 0 and report["ok"] is True,
            "issues": report["issues"]}


def grade(root, revision, row, args):
    """Regrade a saved diagnosis with the official evaluator, independent of Harbor."""
    answer = args.answer.expanduser().absolute()
    if answer.is_symlink() or not answer.is_file() or not answer.read_text(encoding="utf-8").strip():
        raise ValueError("Provide a nonempty, regular UTF-8 answer file")
    out = args.out.expanduser().resolve()
    if out.exists() or out.is_relative_to(root):
        raise ValueError("Use a fresh --out directory outside the benchmark checkout")
    cmd = [sys.executable, "-E", "-B", "-S", "-m", "autorlbench.issue_eval",
           "--ground-truth", f"tasks/{row['task']}/evaluations/issue/ground_truth.json",
           "--answer", str(answer), "--result", str(out / "result.json"),
           "--details", str(out / "issue-details.json"), "--cache-dir", str(out / "issue-cache"),
           "--judge-model", args.judge_model, "--votes", "3"]
    if not args.execute:
        print(json.dumps({"mode": "regrade_plan", "revision": revision,
                          "cwd": str(root), "argv": cmd}, indent=2))
        return 0
    if not os.environ.get("OPENAI_BASE_URL") or not os.environ.get("OPENAI_API_KEY"):
        raise ValueError("Select the judge endpoint with OPENAI_BASE_URL and OPENAI_API_KEY")
    out.mkdir(parents=True)
    source = {"revision": revision, "task": row["task"]}
    (out / "source.json").write_text(json.dumps(source), encoding="utf-8")
    return subprocess.run(cmd, cwd=root).returncode


def evaluate(root, revision, row, args):
    if args.judge_model and args.level != "issue":
        raise ValueError("--judge-model applies to issue only")
    cmd = harness("harbor-evaluate", "tasks/" + row["task"], "--evaluation-level", args.level,
                  "--agent=" + args.agent, "--model=" + args.model)
    if args.judge_model:
        cmd += ["--judge-model", args.judge_model]
    if not args.execute:
        print(json.dumps({"mode": "plan", "revision": revision, "cwd": str(root),
                          "metadata": row, "argv": cmd}, indent=2))
        return 0
    if row["gpus"] is None:
        raise ValueError("GPU count unspecified. Review the recipe and use upstream directly.")
    if not shutil.which("docker") or not shutil.which("harbor"):
        raise ValueError("Execution requires Docker with Compose and the Harbor CLI")
    if args.level == "issue" and not os.environ.get("OPENAI_API_KEY"):
        raise ValueError("The Issue verifier requires an OpenAI-compatible judge key")
    report = validate(root, row["task"])
    if not report["ok"]:
        raise ValueError(f"Task failed upstream validation: {report['issues']}")
    return subprocess.run(cmd, cwd=root).returncode


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--checkout", type=Path, default=DEFAULT_CHECKOUT)
    commands = p.add_subparsers(dest="action", required=True)
    commands.add_parser("fetch", help="download the pinned harness and public tasks once")
    saved = commands.add_parser("grade", allow_abbrev=False, help="regrade one saved Issue diagnosis")
    saved.add_argument("--task", required=True, help="category/task_id")
    saved.add_argument("--answer", type=Path, required=True)
    saved.add_argument("--out", type=Path, required=True, help="new, trusted output directory")
    saved.add_argument("--judge-model", required=True)
    saved.add_argument("--execute", action="store_true", help="send answer and rubric to the judge")
    saved.set_defaults(level="issue", max_gpus=None)
    for name in ("list", "validate", "evaluate"):
        sub = commands.add_parser(name, allow_abbrev=False)
        sub.add_argument("--task", required=name == "evaluate", help="category/task_id")
        sub.add_argument("--level", choices=LEVELS, required=name == "evaluate")
        sub.add_argument("--max-gpus", type=int, help="limit declared GPU count, omit unknowns")
        if name != "evaluate":
            sub.add_argument("--domain")
        else:
            sub.add_argument("--agent", required=True)
            sub.add_argument("--model", required=True)
            sub.add_argument("--judge-model")
            sub.add_argument("--execute", action="store_true",
                             help="launch Harbor, may download assets and incur costs")
    args = p.parse_args(argv)
    if sys.version_info < (3, 11):
        p.error("AutoRLBench requires Python 3.11+ for tomllib")
    try:
        root = args.checkout.expanduser().resolve()
        url, revision = pin()
        if args.action == "fetch":
            fetch(root, url, revision)
        verify(root, revision)
        if args.action == "fetch":
            print(f"AutoRLBench {revision} at {root}")
            return 0
        rows = select(inventory(root), args.task, args.level, args.max_gpus,
                      getattr(args, "domain", None))
        if args.action == "grade":
            return grade(root, revision, rows[0], args)
        if args.action == "evaluate":
            return evaluate(root, revision, rows[0], args)
        if args.action == "list":
            print(json.dumps({"revision": revision, "count": len(rows), "tasks": rows}, indent=2))
            return 0
        results = [validate(root, row["task"]) for row in rows]
        valid = sum(result["ok"] for result in results)
        print(json.dumps({"mode": "package_validation", "revision": revision,
                          "total": len(rows), "valid": valid, "results": results}, indent=2))
        return int(valid != len(rows))
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    sys.exit(main())
