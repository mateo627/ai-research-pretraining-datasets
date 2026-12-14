"""Small offline checks. No remote git, training, providers or Harbor required."""
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from scripts import auto_rl_bench as bench


class AutoRLBench(unittest.TestCase):
    def test_evaluation_only(self):
        url, sha = bench.pin()
        self.assertEqual(url, "https://github.com/Thinking-Space/AutoRLBench")
        self.assertRegex(sha, "^[0-9a-f]{40}$")
        for name in ("TRAINING_MIXTURES.json", "DATASET_REGISTRY.json"):
            self.assertNotIn("autorlbench", (bench.ROOT / name).read_text(encoding="utf-8").lower())

    def test_selection(self):
        rows = [{"task": str(i), "levels": ["issue"] if i == 0 else list(bench.LEVELS),
                 "gpus": n, "domain": "Math"} for i, n in enumerate((0, 1, 8, None))]
        self.assertEqual(bench.select(rows), rows)
        self.assertEqual(bench.select(rows, level="solution"), rows[1:])
        self.assertEqual(bench.select(rows, domain="math", max_gpus=0), rows[:1])
        self.assertEqual(bench.select(rows, max_gpus=1), rows[:2])
        for opts in (dict(task="../elsewhere"), dict(task="0", level="solution"),
                     dict(task="3", max_gpus=8), dict(max_gpus=-1)):
            with self.assertRaises(ValueError):
                bench.select(rows, **opts)

    def test_validator_requires_process_and_json_success(self):
        for code, ok in ((1, True), (0, False), (0, True)):
            result = SimpleNamespace(stdout=json.dumps({"ok": ok, "issues": []}), returncode=code)
            with patch.object(bench.subprocess, "run", return_value=result) as run:
                self.assertEqual(bench.validate(Path("."), "data/test")["ok"], code == 0 and ok)
                self.assertEqual(run.call_args.args[0][-2:], ["validate", "tasks/data/test"])

    def test_unchanged_pin(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            bench.git(root, "init", "-q")
            for name in ("tasks", "autorlbench"):
                (root / name).mkdir()
                (root / name / "file").write_text("source", encoding="utf-8")
            bench.git(root, "add", ".")
            bench.git(root, "-c", "user.name=Test", "-c", "user.email=test@example.org",
                      "commit", "-qm", "local fixture")
            revision = bench.git(root, "rev-parse", "HEAD")
            bench.verify(root, revision)
            with TemporaryDirectory() as dest:
                checkout = Path(dest).resolve() / "public"
                bench.git(root, "config", "uploadpack.allowFilter", "true")
                bench.fetch(checkout, root.as_uri() + "/", revision)
                bench.verify(checkout, revision)
                extra = checkout / "local.txt"
                extra.write_text("preserve", encoding="utf-8")
                bench.fetch(checkout, root.as_uri() + "/", revision)
                self.assertEqual(extra.read_text(encoding="utf-8"), "preserve")
            with self.assertRaises(ValueError):
                bench.verify(root, "0" * 40)
            (root / "autorlbench" / "extra.py").touch()
            with self.assertRaises(ValueError):
                bench.verify(root, revision)
            (root / "autorlbench" / "extra.py").unlink()
            (root / "tasks" / "file").unlink()
            with self.assertRaises(ValueError):
                bench.verify(root, revision)

    @unittest.skipIf(sys.version_info < (3, 11), "upstream uses tomllib")
    def test_plans_and_invalid_level(self):
        with TemporaryDirectory() as tmp, patch.object(bench, "verify"), \
                patch.object(bench.subprocess, "run") as run:
            root = Path(tmp) / "checkout"
            task = root / "tasks/data/test"
            issue = task / "evaluations/issue"
            issue.mkdir(parents=True)
            (issue / "instruction.md").touch()
            (task / "task.toml").write_text(
                'domain="Math"\n[environment]\nimage="example"\ngpus=0\n', encoding="utf-8")
            answer = Path(tmp) / "answer.md"
            answer.write_text("Test only", encoding="utf-8")
            out = Path(tmp) / "result"
            base = ["--checkout", str(root)]
            live = ["evaluate", "--task", "data/test", "--agent", "a",
                    "--model", "org/model", "--level"]
            saved = ["grade", "--task", "data/test", "--answer", str(answer),
                     "--out", str(out), "--judge-model", "j"]
            with redirect_stdout(StringIO()) as buf:
                self.assertEqual(bench.main(base + live + ["issue"]), 0)
            cmd = json.loads(buf.getvalue())["argv"]
            self.assertIn("harbor-evaluate", cmd)
            self.assertIn("--model=org/model", cmd)
            with redirect_stdout(StringIO()) as buf:
                self.assertEqual(bench.main(base + saved), 0)
            self.assertIn("autorlbench.issue_eval", json.loads(buf.getvalue())["argv"])
            with redirect_stderr(StringIO()), patch.dict(os.environ, {}, clear=True):
                with self.assertRaises(SystemExit):
                    bench.main(base + live + ["solution"])
                with self.assertRaises(SystemExit):
                    bench.main(base + saved + ["--execute"])
            self.assertFalse(out.exists())
            run.assert_not_called()

    def test_upstream_failure_propagates(self):
        args = SimpleNamespace(level="solution", agent="a", model="m", judge_model=None,
                               execute=True)
        with patch.object(bench.shutil, "which", return_value="tool"), \
                patch.object(bench, "validate", return_value={"ok": True}), \
                patch.object(bench.subprocess, "run", return_value=subprocess.CompletedProcess([], 9)):
            self.assertEqual(bench.evaluate(Path("."), "sha", {"task": "x/y", "gpus": 4}, args), 9)
            with self.assertRaises(ValueError):
                bench.evaluate(Path("."), "sha", {"task": "x/y", "gpus": None}, args)
