"""Offline checks for the multi-step branch experiment. Lean replay is opt-in."""
from __future__ import annotations

from collections import Counter
from contextlib import redirect_stdout
import importlib.util
from io import StringIO
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from recur_jepa.rj03 import __main__ as cli, panel, verify


CASES = panel.generate()
PATHS = panel.trajectories(CASES)


class MultiStepPanel(unittest.TestCase):
    def test_shapes_and_costs(self):
        self.assertEqual(Counter(c.split for c in CASES),
                         dict(early=64, later=64, retention=32, transfer=144, fork=128))
        self.assertEqual(len(PATHS), 432)
        self.assertEqual(sum(map(len, PATHS.values())), 1120)
        splits = {}
        for c in CASES:
            self.assertEqual(splits.setdefault(c.family, c.split), c.split)
            s = c.state
            paths = PATHS[c.key]
            width = 2 if c.split == "fork" else 1
            self.assertEqual(len(paths), 2*width)
            self.assertEqual(sum(p["cost"] <= s.budget for p in paths), 1)
            for k, best in enumerate(panel.routes(s)):
                group = paths[k*width:(k+1)*width]
                self.assertEqual(len(best)+2, min(p["cost"] for p in group))
                for i, path in enumerate(group):
                    self.assertEqual(path["goals"][0], s.options[k])
                    self.assertEqual(path["goals"][-1], s.fact)
                    if width == 2:
                        follow = panel.follow(s, k)
                        self.assertEqual(follow.budget, s.budget-1)
                        self.assertEqual(panel.trace(follow, i)["steps"], path["steps"][1:])
                    for j, step in enumerate(path["steps"]):
                        self.assertEqual(s.rules[step], tuple(path["goals"][j:j+2][::-1]))
        self.assertEqual(len(splits), 46)

    def test_rewiring_preserves_local_observations_and_flips_optimum(self):
        def winning(c):
            return next(i for i, p in enumerate(PATHS[c.key]) if p["cost"] <= c.state.budget)

        pairs = {(c.family, c.rename, c.reverse, c.switch, c.inner): c for c in CASES}
        for c in CASES:
            s = c.state
            peer = pairs[c.family, c.rename, c.reverse, 1-c.switch, c.inner]
            self.assertEqual((s.options, s.fact, s.budget),
                             (peer.state.options, peer.state.fact, peer.state.budget))
            diff = [(a, b) for a, b in zip(s.rules, peer.state.rules) if a != b]
            self.assertEqual(len(diff), 4 if c.split == "fork" else 2)
            for a, b in diff:
                self.assertNotIn(a[1], s.options)
                self.assertEqual(a[1], b[1])
            if c.split == "fork":
                other = pairs[c.family, c.rename, c.reverse, c.switch, 1-c.inner]
                self.assertEqual(winning(c) ^ winning(other), 1)
                self.assertNotEqual(winning(c)//2, winning(peer)//2)
            else:
                self.assertNotEqual(winning(c), winning(peer))

    def test_closed_scripts_and_log_validation(self):
        code = verify.source(CASES)
        self.assertEqual(code.count("\ntheorem "), 1120)
        self.assertEqual(code.count("\n  assumption\n#print axioms "), 1120)
        self.assertNotIn("sorry", code)
        rows = [json.dumps(dict(severity="information",
                                data=f"'{verify.theorem(c, k)}' does not depend on any axioms"))
                for c in CASES for k in range(len(PATHS[c.key]))]
        self.assertEqual(verify.validate(CASES, "\n".join(reversed(rows))), len(rows))
        for bad in (rows[1:], rows[1:]+[rows[1]], rows+[rows[0]],
                    [rows[0].replace("information", "warning"), *rows[1:]],
                    [rows[0].replace("does not depend on any axioms", "depends on axioms"), *rows[1:]]):
            with self.assertRaises(ValueError):
                verify.validate(CASES, "\n".join(bad))

    def test_prepare_and_no_fallback(self):
        with TemporaryDirectory() as tmp, redirect_stdout(StringIO()):
            out = Path(tmp) / "prepare"
            args = SimpleNamespace(out=out, mode="prepare")
            cli.execute(args)
            cli.check(out)
            with self.assertRaises(FileExistsError):
                cli.execute(args)
            with patch("shutil.which", return_value=None), self.assertRaises(RuntimeError):
                verify.replay(CASES, out, "lean", 5)
            self.assertFalse((out/"results.json").exists())

    @unittest.skipUnless(os.environ.get("RJ03_TEST_LEAN"), "set RJ03_TEST_LEAN to a Lean executable")
    def test_live_lean(self):
        with TemporaryDirectory() as tmp:
            out = Path(tmp)
            cli.write(out/"Paths.lean", verify.source(CASES))
            _, count = verify.replay(CASES, out, os.environ["RJ03_TEST_LEAN"], 300)
            self.assertEqual(count, 1120)


@unittest.skipUnless(importlib.util.find_spec("numpy"), "requires NumPy")
class MultiStepModel(unittest.TestCase):
    def test_tied_gradients(self):
        from recur_jepa.rj03 import model as m
        import numpy as np

        cases = [c for c in CASES if c.split == "early"][:4]
        inputs = m.encode([c.state for c in cases])
        labels = m.teacher([PATHS[c.key] for c in cases], m.TRAIN_HORIZON)
        w = m.initial(17)
        step = 1e-5
        for arm in m.ARMS:
            def loss(v):
                return m.loss_grad(v, inputs, labels, arm)[0]

            grad = m.loss_grad(w, inputs, labels, arm)[1]
            estimate = [(loss(w+d)-loss(w-d))/(2*step) for d in step*np.eye(len(w))]
            np.testing.assert_allclose(grad, estimate, atol=1e-8, rtol=1e-5)

    def test_fixed_rule_feedback_and_order(self):
        from recur_jepa.rj03 import experiment as exp
        import numpy as np

        w = np.array([0., 6., 0., 0., 6., 0.])
        for split in exp.SPLITS:
            cases = [c for c in CASES if c.split == split]
            active, _ = exp.evaluate(w, cases, PATHS, False)
            reset, _ = exp.evaluate(w, cases, PATHS, True)
            self.assertEqual(active["within_budget"], 1.)
            self.assertEqual(reset["within_budget"], 0.25 if split == "fork" else 0.5)
            if split != "fork":
                for metric in ("counterfactual_both", "order_consistency", "rename_consistency"):
                    self.assertEqual(active[metric], 1.)
            else:
                self.assertEqual(active["inner_both"], 1.)

    def test_smoke_and_rejection_of_rehashed_edits(self):
        with TemporaryDirectory() as tmp, redirect_stdout(StringIO()):
            out = Path(tmp) / "smoke"
            cli.execute(SimpleNamespace(out=out, mode="smoke", full_fixture=False))
            cli.check(out, refit=True)
            result = cli.load(out/"results.json")
            self.assertEqual(result["evidence"], "fixture_only")
            self.assertIsNone(result["checked_paths"])
            weights = cli.load(out/"models.json")
            later = {c.key: c.state for c in CASES if c.split == "later"}
            self_run, left = weights["joint/self/17"], weights["joint/left/17"]
            self.assertEqual(len(self_run["used"]), len(left["used"]))
            self.assertEqual(left["accepted"], 32)
            for stage in (self_run, left):
                for key, k in stage["used"]:
                    self.assertLessEqual(PATHS[key][k]["cost"], later[key].budget)
            weights["joint/self/17"]["used"] = []
            cli.write(out/"models.json", weights)
            cli.write(out/"checksums.json", cli.hashes(out))
            with self.assertRaisesRegex(ValueError, "Refitted"):
                cli.check(out, refit=True)
            result["scores"]["joint/first/17/fork"]["hits"] = -1
            cli.write(out/"results.json", result)
            with self.assertRaisesRegex(ValueError, "checksum"):
                cli.check(out)
            cli.write(out/"checksums.json", cli.hashes(out))
            with self.assertRaisesRegex(ValueError, "Rescoring"):
                cli.check(out)
