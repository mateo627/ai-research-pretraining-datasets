"""The repository's offline suite needs no Lean, PyTorch, or external datasets."""

from __future__ import annotations

import csv
import importlib.util
import json
import os
import subprocess
import sys
import unittest
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from recur_jepa.rj02b import backend, panel, views

ROOT = Path(__file__).resolve().parents[1]
NUMPY = importlib.util.find_spec("numpy") is not None


def command(*args):
    return subprocess.run(
        [sys.executable, "-m", "recur_jepa.rj02b", *args],
        cwd=ROOT,
        check=False,
        capture_output=True,
        timeout=120,
        encoding="utf-8",
        env=dict(os.environ, PYTHONUTF8="1"),
    )


def log(data):
    return json.dumps({"severity": "information", "data": data})


class PanelTests(unittest.TestCase):
    def test_group_split_and_counterbalance(self):
        cases = panel.generate()
        self.assertEqual(cases, panel.generate())
        self.assertEqual(Counter(c.split for c in cases), {"train": 384, "test": 128})
        self.assertEqual(len({c.statement for c in cases}), 512)
        groups = defaultdict(list)
        ops = defaultdict(set)
        for c in cases:
            groups[c.pair].append(c)
            ops[c.split].add(frozenset(c.family.split("-")[:2]))
        self.assertFalse(ops["train"] & ops["test"])
        self.assertEqual(len(groups), 256)
        for a, b in groups.values():
            self.assertEqual((a.split, a.family, a.actions), (b.split, b.family, b.actions))
            self.assertEqual({a.winner, b.winner}, {0, 1})
            if a.edit == "order":
                self.assertEqual(a.premises, b.premises)
                self.assertEqual(a.options, b.options[::-1])
            else:
                self.assertNotEqual(a.fact, b.fact)
                self.assertEqual(a.options, b.options)
                self.assertEqual(a.goal, b.goal)

    def test_preparation_only_and_output_guard(self):
        with TemporaryDirectory() as d:
            out = Path(d) / "with spaces"
            args = ["prepare", "--out", str(out)]
            r = command(*args)
            self.assertEqual(r.returncode, 0, r.stderr)
            probe = (out / "Transitions.lean").read_text(encoding="utf-8")
            replay = (out / "Replay.lean").read_text(encoding="utf-8")
            self.assertEqual(probe.count("\nexample "), 512)
            self.assertEqual(probe.count("\n  rj_probe "), 1024)
            self.assertEqual(replay.count("\ntheorem "), 512)
            self.assertEqual(replay.count("#print axioms"), 512)
            self.assertNotIn("rj_probe", replay)
            self.assertNotIn("sorry", replay + probe)
            self.assertNotIn("import Mathlib", replay + probe)
            self.assertFalse((out / "results.json").exists())
            self.assertNotEqual(command(*args).returncode, 0)
            self.assertEqual(command("check", "--out", str(out)).returncode, 0)
            (out / "panel.jsonl").write_bytes(b"")
            self.assertNotEqual(command("check", "--out", str(out)).returncode, 0)

    def test_encoders_and_explicit_graph_sharing(self):
        case = panel.generate(2)[0]
        state = case.expected()
        features = [tuple(views.features(v, case.statement, state)) for v in views.VIEWS]
        self.assertEqual(len(set(features)), 4)
        self.assertEqual({len(x) for x in features}, {views.WIDTH})
        nodes, edges = views.dependency_graph(state)
        self.assertTrue(all(u in nodes and v in nodes for u, _, v in edges))
        uses = Counter(v for u, edge, v in edges if edge == "uses")
        self.assertGreater(max(uses.values()), 1)
        self.assertIn("⊢", nodes)
        self.assertIn("h", nodes)
        self.assertTrue(any("shares-local" in f for f in views.items("graph", "", state)))
        self.assertEqual(views.features("raw", case.statement, {}), list(features[0]))
        for view in views.VIEWS[1:]:
            self.assertEqual(
                views.features(view, "unrelated name", state),
                views.features(view, case.statement, state),
            )

    def test_fixture_preconditions_and_roles(self):
        for c in panel.generate(2):
            a, b = backend.fixture([c])
            self.assertEqual(a["before"], b["before"])
            self.assertNotEqual(a["after"]["goal"], b["after"]["goal"])
            for t in (a, b):
                vector = views.successor(t["after"])
                first, second = vector[: views.HALF], vector[views.HALF :]
                self.assertEqual(first == second, t["closed"])
                self.assertEqual((sum(first), sum(second)), (6, 6))


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.case = panel.generate(2)[0]
        self.rows = backend.fixture([self.case])
        self.replay = log(f"'rj_{self.case.key}' does not depend on any axioms")

    def validate(self, rows, replay):
        probes = "\n".join(log("RJ02B " + json.dumps(row)) for row in rows)
        return backend.validate([self.case], probes, replay)

    def test_reordered_missing_repeated_and_corrupt(self):
        self.assertEqual(self.validate(self.rows[::-1], self.replay), self.rows)
        for rows in ([], self.rows[:1], self.rows[:1] * 2, self.rows * 2):
            with self.assertRaises(ValueError):
                self.validate(rows, self.replay)
        wrong = dict(self.rows[0], closed=not self.rows[0]["closed"])
        with self.assertRaises(ValueError):
            self.validate([wrong, self.rows[1]], self.replay)
        self.rows[0]["after"]["goal"] = self.rows[1]["after"]["goal"]
        with self.assertRaises(ValueError):
            self.validate(self.rows, self.replay)

    def test_no_silent_axioms_or_diagnostics(self):
        for replay in (
            "",
            self.replay + "\n" + self.replay,
            log("depends on axioms: [sorryAx]"),
            self.replay.replace("information", "warning"),
            "plain output",
            '{"severity":"error","severity":"information","data":"test"}',
        ):
            with self.assertRaises(ValueError):
                self.validate(self.rows, replay)

    def test_missing_wrong_and_failed_compilers(self):
        with TemporaryDirectory() as d:
            out = Path(d)
            backend.prepare([self.case], out)
            with self.assertRaises(RuntimeError):
                backend.run_lean([self.case], out, str(out / "absent"), 30)
            wrong = subprocess.CompletedProcess([], 0, b"Lean (version 4.34.0)", b"")
            valid = subprocess.CompletedProcess(
                [],
                0,
                (f"Lean (version {backend.PIN}, test, commit {backend.COMMIT}, Release)").encode(),
                b"",
            )
            bad = subprocess.CompletedProcess([], 1, b"", b"failed")
            for runs in ([wrong], [valid, bad]):
                with patch("subprocess.run", side_effect=runs), self.assertRaises(RuntimeError):
                    backend.run_lean([self.case], out, sys.executable, 30)
            self.assertFalse((out / "results.json").exists())


@unittest.skipUnless(NUMPY, "Install recur_jepa/requirements.txt for the CPU model checks")
class LearningTests(unittest.TestCase):
    def test_gradient_and_optimizer_replay(self):
        import numpy as np

        from recur_jepa.rj02b import model

        rng = np.random.default_rng(53)
        x = rng.normal(size=(model.BATCH, views.WIDTH)).astype(np.float32)
        a = np.arange(model.BATCH) % 4
        y = model.direct_target(a % 2)
        w = {k: v.astype(float) for k, v in model.initialize(rng).items()}
        grads = model.gradients(w, x, a, y)
        for key, param in w.items():
            ix = np.unravel_index(np.abs(grads[key]).argmax(), param.shape)
            original = param[ix]
            losses = []
            for delta in (1e-5, -1e-5):
                param[ix] = original + delta
                losses.append(((model.forward(w, x, a)[0] - y) ** 2).mean())
            param[ix] = original
            self.assertAlmostEqual((losses[0] - losses[1]) / 2e-5, grads[key][ix], places=7)
        m1, m2 = [model.fit(x, a, y, seed=7, epochs=2) for _ in range(2)]
        np.testing.assert_array_equal(model.predict(m1, x, a), model.predict(m2, x, a))

    def test_target_alignment_and_matched_intervention(self):
        import numpy as np

        from recur_jepa.rj02b import evaluate, model

        cases = panel.generate(2)
        after = [views.successor(r["after"]) for r in backend.fixture(cases)]
        z = model.encode_target(after).reshape(len(cases), 2, -1)
        np.testing.assert_array_equal(
            model.score(z, "predict").argmax(1), [c.winner for c in cases]
        )
        self.assertEqual(evaluate.retrieval(z, z).mean(), 1)
        self.assertEqual(evaluate.retrieval(z, z[:, ::-1]).mean(), 0)
        mate = evaluate.pairing(cases)
        with self.assertRaises(ValueError):
            evaluate.pairing(cases[1:])
        delta = z[mate] - z
        basis, shams = evaluate.directions(delta, np.random.default_rng(2))
        coords = delta @ basis
        length = np.linalg.norm(coords @ basis.T, axis=-1)
        self.assertGreater(length.mean(), 0.01)
        for q in shams:
            np.testing.assert_allclose(length, np.linalg.norm(coords @ q.T, axis=-1), atol=1e-5)

    def test_smoke_all_arms_and_missing_lean_fail_closed(self):
        with TemporaryDirectory() as d:
            out, failed = Path(d) / "trial", Path(d) / "missing"
            result = command("smoke", "--out", str(out))
            self.assertEqual(result.returncode, 0, result.stderr)
            data = json.loads((out / "results.json").read_bytes())
            self.assertEqual(data["evidence"], "fixture_only")
            self.assertIsNone(data["compiler"])
            self.assertNotIn("verified_statements", data)
            self.assertEqual(set(data["summary"]), set(views.VIEWS))
            self.assertEqual(len(data["runs"]), 8)
            with (out / "decisions.csv").open(encoding="utf-8") as fp:
                rows = list(csv.DictReader(fp))
            self.assertEqual({r["evidence"] for r in rows}, {"fixture_only"})
            self.assertEqual(Counter(r["key"] for r in rows).most_common()[-1][1], 8)
            self.assertEqual(len(rows), 8 * data["budget"]["test_states"])
            self.assertNotEqual(
                command("run", "--lean", str(out / "none"), "--out", str(failed)).returncode, 0
            )
            self.assertFalse((failed / "results.json").exists())

    @unittest.skipUnless(os.environ.get("RJ02B_TEST_LEAN"), "opt in with RJ02B_TEST_LEAN")
    def test_pinned_lean_replay(self):
        with TemporaryDirectory() as d:
            out = Path(d) / "pilot"
            r = command(
                "run",
                "--out",
                str(out),
                "--epochs",
                "1",
                "--seeds",
                "17",
                "--pairs-per-family",
                "2",
                "--lean",
                os.environ["RJ02B_TEST_LEAN"],
            )
            self.assertEqual(r.returncode, 0, r.stderr)
            data = json.loads((out / "results.json").read_bytes())
            self.assertEqual(data["verified_statements"], 128)
            self.assertEqual(data["rejected_alternatives"], 128)
            self.assertEqual(data["evidence"], "lean_replay")
            self.assertEqual(command("check", "--out", str(out)).returncode, 0)


if __name__ == "__main__":
    unittest.main()
