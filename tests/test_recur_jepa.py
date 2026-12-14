"""Offline RJ-02B controls plus an opt-in integration test with local Lean."""
from collections import Counter
from contextlib import redirect_stderr, redirect_stdout
from importlib.util import find_spec
from io import StringIO
import json
import os
from pathlib import Path
from subprocess import CompletedProcess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scripts.recur_jepa import cases, probe, rj02b, verify, views


def messages(case):
    _, loc = cases.lean_job([case])
    states = case.simulated()
    notes = [{"severity": "information", "pos": {"line": n},
              "data": "RJ02B " + json.dumps([states[i]])} for n, (_, i) in loc.items()]
    notes.append({"severity": "information",
                  "data": f"'{case.key}' does not depend on any axioms"})
    return [json.dumps(m) for m in notes], loc


class PanelTests(unittest.TestCase):
    def test_balanced_and_disjoint(self):
        panel = cases.panel(2026, 128)
        self.assertEqual(panel, cases.panel(2026, 128))
        self.assertEqual(len({c.source for c in panel}), 1024)
        self.assertEqual(len({c.family for c in panel if c.split == "test"}), 32)
        by_split = {s: {c.family for c in panel if c.split == s} for s in ("train", "test")}
        self.assertTrue(by_split["train"].isdisjoint(by_split["test"]))
        self.assertEqual(set(Counter((c.family, c.task, c.correct) for c in panel).values()), {2})
        for c in panel:
            self.assertEqual(c.choices[c.correct], c.demand)
            self.assertNotEqual(c.choices[1 - c.correct], c.demand)
            self.assertNotIn(c.key, c.source)
            self.assertNotIn("exact h", c.source)

    def test_parent_features(self):
        c = cases.panel(42, 4)[4]
        state = c.simulated()[0]
        for view in views.VIEWS:
            features = list(views.features(view, c.source, state))
            self.assertTrue(features)
            self.assertEqual(features, list(views.features(view, c.source, state)))
            self.assertFalse(any(c.key in f for f in features))
        self.assertTrue(any("domain" in f for f in views.features("ast", "", state)))
        self.assertTrue(any("round2" in f for f in views.features("graph", "", state)))

    def test_prepare_is_source_only(self):
        with TemporaryDirectory() as tmp, redirect_stdout(StringIO()):
            out = Path(tmp) / "prepared"
            with patch("subprocess.run", side_effect=AssertionError("unexpected subprocess")):
                rj02b.main(["prepare", "--out", str(out)])
            self.assertEqual(len(list(out.glob("*.lean"))), 16)
            self.assertFalse((out / "summary.json").exists())
            job = (out / "batch_0000.lean").read_text(encoding="utf-8")
            self.assertEqual(job.count("#print axioms"), 64)
            self.assertEqual(job.count("fail_if_success"), 64)
            self.assertNotIn("sorry", job)
            with self.assertRaises(FileExistsError):
                rj02b.main(["prepare", "--out", str(out)])


class VerificationTests(unittest.TestCase):
    def test_receipts_and_states_required(self):
        c = cases.panel(2026, 4)[0]
        lines, loc = messages(c)

        def parse(seq):
            return verify.parse("\n".join(seq), [c], loc)

        self.assertEqual(parse(lines)[c.key], c.simulated())
        for seq in (lines[1:], lines[:-1], lines + [lines[0]], lines + [lines[-1]],
                    lines + [json.dumps({"data": "failure", "severity": "error"})],
                    lines + [json.dumps({"data": "uses 'sorry'", "severity": "warning"})],
                    [*lines[:-1], lines[-1].replace("does not depend on any axioms",
                                                     "depends on axioms: [Classical.choice]")]):
            with self.assertRaises(ValueError):
                parse(seq)
        bad = json.loads(lines[1])
        bad["data"] = "RJ02B " + json.dumps([c.simulated()[2]])
        with self.assertRaisesRegex(ValueError, "unexpected elaborated goal"):
            parse([lines[0], json.dumps(bad), *lines[2:]])

    def test_version_gate(self):
        with redirect_stderr(StringIO()), self.assertRaises(SystemExit):
            rj02b.main(["run", "--full-fixture"])
        with patch("shutil.which", return_value=None), self.assertRaises(FileNotFoundError):
            verify.preflight("lean", 1)
        with patch("shutil.which", return_value="lean"), patch("subprocess.run") as run:
            run.return_value.stdout = "Lean (version 4.34.11, Release)"
            with self.assertRaisesRegex(RuntimeError, "need Lean"):
                verify.preflight("lean", 1)
            run.return_value.stdout = "Lean (version 4.34.1, Release)"
            self.assertEqual(verify.preflight("lean", 1)[1], run.return_value.stdout)

    def test_changed_second_replay_rejected(self):
        c = cases.panel(2026, 4)[0]
        notes, _ = messages(c)
        log = "\n".join(notes)
        outputs = [CompletedProcess([], 0, body, "") for body in (log, log.replace("Prop", "X"))]
        with TemporaryDirectory() as tmp, patch("subprocess.run", side_effect=outputs):
            with self.assertRaisesRegex(ValueError, "differed"):
                verify.capture([c], Path(tmp), ("lean", "4.34.1"), 5)

    @unittest.skipUnless(os.getenv("RJ02B_LEAN"), "set RJ02B_LEAN to a local Lean 4.34.1 binary")
    def test_local_lean(self):
        sample = cases.panel(2026, 4)[:8]
        toolchain = verify.preflight(os.environ["RJ02B_LEAN"], 60)
        with TemporaryDirectory() as tmp:
            traces, receipt = verify.capture(sample, Path(tmp), toolchain, 180)
            self.assertEqual(len(traces), 8)
            self.assertEqual(receipt["axiom_free_declarations"], 8)
            self.assertEqual(receipt["replays"], 2)


@unittest.skipUnless(find_spec("numpy") is not None, "install requirements-rj02b.txt")
class PredictorTests(unittest.TestCase):
    def test_alignment_follows_subgoal_and_detects_collapse(self):
        import numpy as np

        sample = cases.panel(42, 4)[:8]
        partners = probe.order_partners(sample)

        def measure(outputs):
            return probe.alignment(sample, range(len(sample)), partners, np.array(outputs))

        follows_goal = measure([np.eye(2)[::1 - 2 * c.order] for c in sample])
        self.assertEqual(follows_goal["pairs"], 4)
        self.assertEqual(follows_goal["wins"], 4)
        self.assertEqual(follows_goal["margin"], 1)
        self.assertEqual(measure([np.eye(2)] * 8)["margin"], -1)
        collapsed = measure([[[1, 0], [1, 0]]] * 8)
        self.assertEqual(collapsed["matched_cosine"], 1)
        self.assertEqual(collapsed["margin"], 0)
        self.assertEqual(collapsed["ties"], 4)

    def test_patch_endpoints_and_blind_readout(self):
        import numpy as np

        p = np.eye(2)
        self.assertEqual(probe.select(p, p[0]), 0)
        self.assertEqual(probe.select(p, p[1]), 1)
        self.assertIsNone(probe.select(p, np.ones(2)))
        self.assertEqual(probe.assignment_credit(p, p), 1)
        self.assertEqual(probe.assignment_credit(p, p[::-1]), 0)
        masks = np.array([[False, False], [True, True]])
        self.assertEqual(probe.patch_choices(p, p[::-1], p[0], masks), [0, 1])

    def test_held_out_successors_do_not_influence_decisions(self):
        panel = cases.panel(42, 8)
        original = {c.key: c.simulated() for c in panel}
        changed = original.copy()
        for c in panel:
            if c.split == "test":
                parent, a, b = original[c.key]
                changed[c.key] = [parent, b, a]
        with TemporaryDirectory() as tmp:
            def compare(traces):
                return probe.compare(panel, traces, 64, 0.05, Path(tmp), False, 42)
            report, a = compare(original)
            other, b = compare(changed)
        self.assertEqual([r["action"] for r in a], [r["action"] for r in b])
        for view in views.VIEWS:
            self.assertEqual(report[view]["intervention"], other[view]["intervention"])
            self.assertEqual(report[view]["alignment"], other[view]["alignment"])
            self.assertAlmostEqual(report[view]["assignment_credit"] +
                                   other[view]["assignment_credit"], 1)

    def test_run_requires_lean(self):
        with TemporaryDirectory() as tmp, patch("shutil.which", return_value=None):
            out = Path(tmp) / "production"
            with self.assertRaises(FileNotFoundError):
                rj02b.main(["run", "--out", str(out)])
            self.assertFalse(out.exists())

    def test_smoke_cannot_claim_verification(self):
        with TemporaryDirectory() as tmp, redirect_stdout(StringIO()):
            out = Path(tmp) / "smoke"
            rj02b.main(["smoke", "--out", str(out)])
            report = json.loads((out / "summary.json").read_text(encoding="utf-8"))
            self.assertEqual(report["kind"], "fixture_only")
            self.assertEqual(report["structural_rule_rate"], 1.0)
            self.assertIsNone(report["lean"])
            self.assertEqual(set(report["views"]), set(views.VIEWS))
            self.assertEqual(len({v["predictor_parameters"] for v in report["views"].values()}), 1)
            for view, scores in report["views"].items():
                self.assertTrue((out / f"{view}.npz").exists())
                self.assertIsNone(scores["verified_at_1"])
                self.assertEqual(scores["test_cases"], 32)
                self.assertEqual(scores["alignment"]["pairs"], 16)
                for patch_result in scores["intervention"].values():
                    self.assertEqual(patch_result["random_controls"], 32)
                    self.assertEqual(len(patch_result["coordinates"]), 25)
                    if not patch_result["eligible"]:
                        self.assertIsNone(patch_result["excess_flip"])


if __name__ == "__main__":
    unittest.main()
