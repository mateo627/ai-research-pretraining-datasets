"""Offline checks plus opt-in live replay for the halting and stability studies."""
import csv
import importlib.util
import json
import os
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from recur_jepa.rj03 import panel, verify
from recur_jepa.rj03bc import __main__ as cli, panels


class Graphs(unittest.TestCase):
    def test_shortest_scripts_and_counterbalance(self):
        groups = panels.generate()
        self.assertEqual({k: len(v) for k,v in groups.items()},
                         dict(transfer=144, longer=192, detour=1152, paired=384))
        for name, cases in groups.items():
            for case in cases:
                paths = panels.paths(case)
                costs = [row["cost"] for row in paths]
                self.assertEqual(costs.count(case.state.budget), 1)
                if name in ("detour", "paired"):
                    orig = panels.replace(case.state, rules=case.state.rules[:-1])
                    self.assertEqual(costs, [2+len(path) for path in panel.routes(orig)])
        for i in range(0, 384, 4):
            block = groups["paired"][i:i+4]
            s = block[0].state
            self.assertTrue(all(c.state.rules[:-1] == s.rules[:-1] for c in block))
            self.assertEqual(sorted(c.state.rules[-1][0] for c in block), sorted(s.options*2))

    def test_lean_sources(self):
        groups, cases, files = cli.setup(False)
        self.assertEqual(files["Paths.lean"].count("\ntheorem "), 2*len(cases))
        self.assertNotIn("sorry", files["Paths.lean"])
        with patch("shutil.which", return_value=None), self.assertRaises(RuntimeError):
            verify.replay(cases, Path("."), "lean", 10, paths=panels.paths)
        with self.assertRaises(ValueError):
            verify.validate(cases, "")

    @unittest.skipUnless(os.environ.get("RJ03_TEST_LEAN"), "set RJ03_TEST_LEAN to the Lean executable")
    def test_live_replay(self):
        _, cases, files = cli.setup(False)
        with TemporaryDirectory() as tmp:
            out = Path(tmp)
            cli.shared.write(out/"Paths.lean", files["Paths.lean"])
            _, n = verify.replay(cases, out, os.environ["RJ03_TEST_LEAN"], 300, paths=panels.paths)
            self.assertEqual(n, len(cases)*2)


@unittest.skipUnless(importlib.util.find_spec("numpy"), "requires NumPy")
class Scoring(unittest.TestCase):
    def test_exit_and_fallback(self):
        import numpy as np
        from recur_jepa.rj03bc import rj03b as b
        # Both options remain tied on the second case. The first pair meets
        # the threshold exactly, then the reversed preference must be ignored.
        scores = np.array([[[0, .25], [.5, .5]], [[1., 0], [.5, .5]]])
        np.testing.assert_array_equal(b.first_exit(scores, .25), [1, 3])
        for gap in [0., float("nan"), 1.1]:
            with self.assertRaises(ValueError):
                b.first_exit(scores, gap)
        state = np.tile(np.eye(2), (2,1,1))
        matrix = np.array([[[0., 1.],[1., 0.]], [[.5,.5],[.5,.5]]])
        fact = np.array([[1.,0.],[1.,0.]])
        choice, steps, fallback = b.stop_online(state, matrix, fact, cap=2)
        np.testing.assert_array_equal(choice, [1,0])
        np.testing.assert_array_equal(steps, [1,2])
        np.testing.assert_array_equal(fallback, [False,True])

    def test_stability_without_budget_input(self):
        import numpy as np
        from recur_jepa.rj03 import model
        from recur_jepa.rj03bc import rj03c as c
        s = panels.generate(False)["transfer"][0].state
        inputs = model.encode([s, panels.replace(s, budget=999)])
        w = np.array([0.,6.,0.,0.,6.,0.])
        t, series = c.rollout(inputs,w)
        np.testing.assert_array_equal(t, model.transition(w,inputs[1]))
        np.testing.assert_allclose(series["sum"],series["last"].cumsum(axis=0))
        self.assertTrue((np.diff(series["absorb"],axis=0) >= -1e-12).all())
        for scores in series.values():
            np.testing.assert_array_equal(scores[:,0],scores[:,1])
        flips, strict = c.changes(np.array([[-1.,0.],[1.,1.],[0.,0.]]))
        np.testing.assert_array_equal(flips,[0,2,2])
        np.testing.assert_array_equal(strict,[0,1,0])

    def test_separate_modes_and_tamper(self):
        from recur_jepa.rj03bc import experiment as e
        from recur_jepa.rj03 import model
        groups = panels.generate(False)
        weights = {"joint/continue/17":model.initial(17)}
        for label, expected, missing in [("B","exit_0.10","absorb"), ("C","absorb","exit_0.10")]:
            rows, _ = e.score(groups, weights, label)
            policies = {r["readout"] for r in rows}
            self.assertIn(expected, policies)
            self.assertNotIn(missing, policies)
        with TemporaryDirectory() as tmp, redirect_stdout(StringIO()):
            out = Path(tmp)/"fixture"
            from types import SimpleNamespace
            args = SimpleNamespace(mode="smoke", experiment="both", out=out, full_fixture=False)
            cli.execute(args)
            cli.check(out)
            with self.assertRaises(FileExistsError):
                cli.execute(args)
            meta = json.loads((out/"manifest.json").read_bytes())
            self.assertEqual(meta["evidence"], "fixture_only")
            self.assertIsNone(meta["checked_paths"])
            with (out/"curves.csv").open() as f:
                self.assertEqual(len(list(csv.DictReader(f))), meta["model"]["curve_rows"])
            (out/"curves.csv").write_bytes(b"tamper")
            with self.assertRaisesRegex(ValueError,"Checksum"):
                cli.check(out)
            cli.shared.write(out/"checksums.json",cli.shared.hashes(out))
            with self.assertRaisesRegex(ValueError,"Reproduction"):
                cli.check(out)
