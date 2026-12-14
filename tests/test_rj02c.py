"""RJ-02C invariants. NumPy and installed Lean are optional for discovery."""
from contextlib import redirect_stdout, redirect_stderr
from importlib.util import find_spec
from io import StringIO
import json
import os
from pathlib import Path
from subprocess import CompletedProcess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scripts.recur_jepa import equivariance as eq, rj02c

if find_spec("numpy") is not None:
    import numpy as np
    from scripts.recur_jepa import latent
    from scripts.recur_jepa import evaluate_equivariance as metrics


def info(name):
    return json.dumps(dict(severity="information", data=f"'{name}' does not depend on any axioms"))


class FormalTests(unittest.TestCase):
    def test_default_panel(self):
        views = list(eq.panel(2026, 128))
        self.assertEqual(len(views), 1856)
        self.assertEqual(len({v.key for v in views}), len(views))
        train = {v.family for v in views if v.split == "train"}
        test = {v.family for v in views if v.split == "test"}
        self.assertEqual((len(train), len(test)), (96, 32))
        self.assertTrue(train.isdisjoint(test))
        self.assertEqual({v.family for v in views if v.transform == "composition"}, test)
        for a, b in eq.schema_pairs(2026, 196):
            self.assertNotEqual(eq.truth(a), eq.truth(b))

    def test_six_transforms_and_composition(self):
        views = {v.transform: v for v in eq.panel(42, 4) if v.family == v.order == 0}
        src = views["original"]
        self.assertEqual(views["commute"].options, src.options[::-1])
        self.assertEqual(views["reorder"].context(0), src.context(0)[::-1])
        self.assertNotEqual(views["rename"].names, src.names)
        self.assertIn("x + (y + k)", views["associate"].options[0])
        self.assertIn("rjcFold", views["fold"].options[1])
        self.assertIn("id ?_", views["decompose"].actions[0])
        compound = views["composition"]
        self.assertEqual(compound.flip, 1)
        self.assertEqual(compound.context(1)[1], ("w", compound.options[1]))
        for v in views.values():
            code = eq.certificate(v)
            self.assertEqual(code.count("fail_if_success"), 2)
            self.assertEqual(code.count("#print axioms"), 1)
            self.assertNotIn("sorry", code)
            self.assertIn(v.statement(0), code)
            self.assertIn(v.statement(1), code)
            self.assertIn("Or.elim", code)
            self.assertEqual(code.count("rw [Nat.add_assoc"), 2 if v.has("associate") else 0)

    def test_lean_gate(self):
        good = info("rjc_example")
        self.assertEqual(eq.receipts(good, ["rjc_example"]), ["rjc_example"])
        for bad in ("", good + "\n" + good, info("rjc_other"),
                    good.replace("does not depend on any axioms", "depends on axioms: [propext]"),
                    good + "\n" + json.dumps(dict(severity="warning", data="uses 'sorry'")),
                    good + "\n" + json.dumps(dict(severity="error", data="type mismatch"))):
            with self.assertRaises(ValueError):
                eq.receipts(bad, ["rjc_example"])

    def test_second_pass_must_also_succeed(self):
        view = next(eq.panel(2026, 4))
        outputs = [CompletedProcess([], 0, msg, b"") for msg in (info(view.key).encode(), b"")]
        with TemporaryDirectory() as tmp, patch("subprocess.run", side_effect=outputs) as run:
            with self.assertRaisesRegex(ValueError, "receipt set"):
                eq.jobs([view], Path(tmp), ("lean", "4.34.1"), 2)
            self.assertEqual(run.call_count, 2)
            self.assertTrue((Path(tmp) / "batch_0000_2.jsonl").exists())

    def test_check_and_run_fail_closed(self):
        with TemporaryDirectory() as tmp, patch("shutil.which", return_value=None):
            out = Path(tmp) / "result"
            for mode in ("check", "run"):
                with self.assertRaises(FileNotFoundError):
                    rj02c.main([mode, "--out", str(out)])
                with redirect_stderr(StringIO()), self.assertRaises(SystemExit):
                    rj02c.main([mode, "--full-fixture", "--out", str(out)])
            self.assertFalse(out.exists())

    def test_prepare_and_config(self):
        with TemporaryDirectory() as tmp, redirect_stdout(StringIO()):
            cfg = Path(tmp) / "config.json"
            config = dict(rj02c.settings(rj02c.CONFIG), families=4)
            cfg.write_text(json.dumps(config))
            out = Path(tmp) / "prepared"
            args = ["prepare", "--config", str(cfg), "--out", str(out)]
            with patch("subprocess.run", side_effect=AssertionError("unexpected call")):
                rj02c.main(args)
            self.assertIsNone(json.loads((out / "lean.json").read_text())["certificates"])
            self.assertFalse((out / "summary.json").exists())
            self.assertEqual(len(list(out.glob("*.lean"))), 2)
            with self.assertRaises(FileExistsError):
                rj02c.main(args)
            for k, v in (("ema", 1), ("spread", 0), ("alignment", float("nan")),
                         ("epochs", True), ("families", 197), ("extra", 0)):
                cfg.write_text(json.dumps(dict(config, **{k: v})))
                with self.assertRaises(ValueError):
                    rj02c.settings(cfg)

    @unittest.skipUnless(os.getenv("RJ02B_LEAN") or os.getenv("RJ02C_LEAN"),
                         "opt in with RJ02C_LEAN pointing to Lean 4.34.1")
    def test_lean_integration(self):
        lean = os.getenv("RJ02C_LEAN") or os.getenv("RJ02B_LEAN")
        with TemporaryDirectory() as tmp, redirect_stdout(StringIO()):
            out = Path(tmp) / "check"
            rj02c.main(["check", "--lean", lean, "--out", str(out)])
            receipt = json.loads((out / "lean.json").read_text())
            self.assertEqual((receipt["certificates"], receipt["replays"]), (16, 2))
            self.assertFalse((out / "summary.json").exists())


@unittest.skipUnless(find_spec("numpy") is not None, "install requirements-rj02c.txt")
class LearnTests(unittest.TestCase):
    def setUp(self):
        self.cfg = dict(rj02c.settings(rj02c.CONFIG), width=96, latent=12, epochs=2, batch_pairs=16)
        self.views = list(eq.panel(2026, 8))
        self.rows = latent.pairs(self.views, "train")
        self.flips = np.array([bool(r.flip) for r in self.rows])
        self.x, self.y, self.h, self.center = latent.encode(self.rows, 96)

    def test_transport_permutation_and_witness(self):
        values = np.arange(8).reshape(2, 2, 2, 1)
        flags = np.array([False, True])
        aligned = latent.transport(values, flags)
        self.assertEqual(aligned.ravel().tolist(), [2, 3, 0, 1, 7, 6, 5, 4])
        np.testing.assert_array_equal(latent.transport(aligned, flags), values)
        for i, r in enumerate(self.rows):
            self.assertEqual(r.source.family, r.variant.family)
            self.assertNotEqual(r.variant.transform, "composition")
            np.testing.assert_array_equal(self.y[i, 0, r.slot], self.h[i, 0])
            np.testing.assert_array_equal(self.y[i, 1, r.slot ^ r.flip], self.h[i, 1])
        np.testing.assert_array_equal(self.h[metrics.partners(self.rows)], self.h)

    def test_analytic_gradients_with_frozen_teacher(self):
        for direct in (False, True):
            with self.subTest(direct=direct):
                self.check_gradients(direct)

    def check_gradients(self, direct):
        net = latent.initialize(self.cfg)
        args = (self.x[:24], self.y[:24], self.flips[:24], 0.35, 0.2, direct)
        _, grads = latent.loss_grad(net, *args)
        rng = np.random.default_rng(17)
        for param, grad in zip(net[:2], grads):
            for _ in range(3):
                direction = rng.normal(size=param.shape)
                original = param.copy()
                param[:] = original + 1e-6 * direction
                plus = latent.loss_grad(net, *args)[0][0]
                param[:] = original - 1e-6 * direction
                minus = latent.loss_grad(net, *args)[0][0]
                param[:] = original
                self.assertAlmostEqual((plus - minus) / 2e-6, float((direction * grad).sum()), 7)

    def test_reproducible_and_matched_arms(self):
        def fit(name):
            return latent.train(self.x, self.y, self.flips, name, self.cfg)

        aligned, history = fit("aligned")
        other, history2 = fit("aligned")
        self.assertEqual(history, history2)
        for a, b in zip(aligned, other):
            np.testing.assert_array_equal(a, b)
        self.assertFalse(np.array_equal(aligned[2], latent.initialize(self.cfg)[2]))
        self.assertFalse(np.array_equal(aligned[0], aligned[2]))
        for name in ("misaligned", "successor_only", "direct", "direct_misaligned"):
            model, curve = fit(name)
            self.assertEqual(history[-1]["updates"], curve[-1]["updates"])
            self.assertFalse(np.allclose(model[0], aligned[0]))

    def test_holdout_labels_are_diagnostic_only(self):
        test = latent.pairs(self.views, "test")
        x, y, h, _ = latent.encode(test, 96, self.center)
        net, _ = latent.train(self.x, self.y, self.flips, "aligned", self.cfg)
        masks = metrics.masks_for(self.rows, np.tanh(self.x @ net[0]), 42)
        self.assertEqual(masks.shape[0], 33)
        self.assertTrue((masks.sum(1) == masks[0].sum()).all())
        original, _ = metrics.evaluate(net, test, x, y, h, masks)
        reversed_goals, _ = metrics.evaluate(net, test, x, y[:, :, ::-1], h, masks)
        self.assertTrue(any(a["successor_cosine"] != b["successor_cosine"]
                            for a, b in zip(original, reversed_goals)))
        for a, b in zip(original, reversed_goals):
            a.pop("successor_cosine")
            b.pop("successor_cosine")
            self.assertEqual(a, b)

    def test_collapse_and_ties(self):
        const = np.ones((4, 2, 12))
        self.assertTrue((latent.choose(const, const[:, 0]) == -1).all())
        self.assertEqual(metrics.diagnostics(const)["participation_ratio"], 0)

    def test_direct_loss_couples_views_even_if_their_targets_match(self):
        ix = [i for i, r in enumerate(self.rows) if r.variant.transform == "commute"]
        args = (latent.initialize(self.cfg), self.x[ix], self.y[ix], self.flips[ix])
        plain, _ = latent.loss_grad(*args, 0, 0.2)
        cross, _ = latent.loss_grad(*args, 0.35, 0.2)
        direct, _ = latent.loss_grad(*args, 0.35, 0.2, True)
        self.assertAlmostEqual(plain[0], cross[0])
        self.assertNotAlmostEqual(plain[0], direct[0])

    def test_smoke_does_not_claim_lean(self):
        with TemporaryDirectory() as tmp, redirect_stdout(StringIO()):
            out = Path(tmp) / "fixture"
            rj02c.main(["smoke", "--out", str(out)])
            result = json.loads((out / "summary.json").read_text())
            self.assertEqual(result["kind"], "fixture_only")
            self.assertIsNone(result["lean_certificates"])
            self.assertEqual(set(result["arms"]), set(latent.ARMS))
            for arm, stats in result["arms"].items():
                self.assertTrue((out / (arm + ".npz")).exists())
                comp = stats["by_transform"]["composition"]
                self.assertEqual(comp["pairs"], 16)
                self.assertIsNone(comp["verified_both"])
            self.assertEqual(len(result["composition_contrasts"]), 2)
            self.assertEqual(len(result["exploratory_contrasts"]), 2)


if __name__ == "__main__":
    unittest.main()
