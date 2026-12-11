"""Offline comparisons of the two Lean evaluation entry points, without GPU hardware."""
from contextlib import redirect_stdout
import importlib
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch

ROOT = Path(__file__).resolve().parents[1]
F01, F02 = ROOT / "f01_heavy_train_scripts", ROOT / "f02_recurrent"


class SamplingContractTests(unittest.TestCase):
    def setUp(self):
        modules = {key: MagicMock() for key in ("torch", "transformers", "datasets", "f02_recurrent")}
        with patch.object(sys, "path", [str(F01), str(F02), *sys.path]), patch.dict(sys.modules, modules):
            self.flat = importlib.import_module("dump_f01_lean_candidates")
            self.loop = importlib.import_module("dump_f02_lean_candidates")
            self.wave = importlib.import_module("dump_f01_extended_wave15_gpu")
            self.mini = importlib.import_module("dump_f02_minif2f_gpu")
            self.live = [importlib.import_module("eval_f01_lean_pass16" + version) for version in ("", "_v2")]
            with patch.dict(os.environ):
                self.verifier = importlib.import_module("verify_f01_lean_candidates_cpu")
        self.flat.AutoTokenizer.from_pretrained.return_value.decode.return_value = "trivial"
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.model = self.root / "model"
        self.model.mkdir()
        (self.model / "model.safetensors").write_bytes(b"parent")
        (self.model / "f02_wrapper_state.pt").write_bytes(b"wrapper")
        (self.model / "f02_wrapper_meta.json").write_text('{"parent_fingerprint_sha256":"fixture"}')
        target = dict(target_id="a", component_id="c", challenge_id="q", theorem_name="a",
                      source_module="Demo", target_type_str="True", canonical_type_sha256="a" * 64)
        manifest = self.root / "manifest.json"
        self.target = target
        manifest.write_text(json.dumps({"clean_targets": [target], "selected_96_target_ids": ["a"]}))
        allow = self.root / "allow.json"
        allow.write_text('{"clean_oai_modules":[]}')
        for mod in (self.flat, self.loop):
            mod.PREFLIGHT_MANIFEST_PATH, mod.ALLOWLIST_PATH = str(manifest), str(allow)

    def invoke(self, mod, *args):
        argv = ["dump", "--out-dir", str(self.root), *args]
        with patch.object(sys, "argv", argv), redirect_stdout(io.StringIO()):
            mod.main()

    def panel(self, mod, panel="all327", depth=1, seed=2026):
        label = "flat" if mod is self.flat else "loop"
        model = str(self.model)
        args = ["--models", "flat=" + model] if mod is self.flat else [
            "--label", label, "--parent-dir", model, "--f02-ckpt-dir", model, "--R", str(depth)]
        self.invoke(mod, *args, "--panel", panel, "--seed", str(seed))
        return json.loads((self.root / f"{label}_{panel}_k16_candidates.done.json").read_text())

    def check_policy(self, flat, loop, k, limit):
        self.assertIn("sampling_policy", flat)
        policy = flat["sampling_policy"]
        self.assertEqual(policy, loop["sampling_policy"])
        for field, value in {"seed": 2026, "top_k": 0, "top_p": 0.95, "temperature": 0.7,
                             "batch_size": 64, "k": k, "max_new_tokens": limit}.items():
            self.assertEqual(policy[field], value)
        self.assertTrue(policy["rng"])
        self.assertTrue(policy["seed_derivation"])

    def test_identical_panel_defaults_and_receipts(self):
        for panel in ("selected96", "all327"):
            with self.subTest(panel=panel):
                flat = self.panel(self.flat, panel)
                loop = self.panel(self.loop, panel)
                self.assertEqual(flat["batch_size"], loop.get("batch_size"))
                self.check_policy(flat, loop, 16, 256)
                self.assertEqual(flat["candidates_jsonl_sha256"], loop["candidates_jsonl_sha256"])

    def test_seed_format_is_stable_and_target_ids_must_be_unique(self):
        sampling = self.flat.sampling
        self.assertEqual(sampling.draw_seed(2026, "theorem_\u03c0", 2).hex(), "513a4f755e1a0d18")
        for ids in (["a"], ["a", "a"], ["a", ""]):
            with self.subTest(ids=ids), self.assertRaises(ValueError):
                sampling.generate_candidates(None, None, ["p", "q"], ids, sampling.policy(2, 1, 8, 4, 17), "cpu")

    def test_cache_rejects_changed_seeds_depth_and_legacy_receipts(self):
        for mod in (self.flat, self.loop):
            with self.subTest(mod=mod.__name__):
                meta = self.panel(mod)
                self.assertEqual(meta, self.panel(mod))
                with self.assertRaises(FileExistsError):
                    self.panel(mod, seed=17)
                if mod is self.loop:
                    with self.assertRaises(FileExistsError):
                        self.panel(mod, depth=2)
                path = Path(meta["candidates_jsonl"]).with_suffix(".done.json")
                path.write_text(json.dumps({"label": meta["label"]}))
                with self.assertRaises(FileExistsError):
                    self.panel(mod)

    def test_live_evaluators_use_the_same_panel_policy(self):
        panel = self.panel(self.loop)
        for live in self.live:
            with self.subTest(script=live.__name__), patch.object(live, "ProcessPoolExecutor") as pool, \
                    redirect_stdout(io.StringIO()):
                pool.return_value.__enter__.return_value.map.return_value = [
                    dict(greedy_solved=False, sampled_solved=False, solved=False)]
                result = live.evaluate_model("flat", str(self.model), [self.target], 16, 64, 256, 1, 30)
                self.assertEqual(result["sampling_policy"], panel["sampling_policy"])

    def test_verifier_rejects_results_for_a_different_sampling_run(self):
        meta = self.panel(self.flat)
        done = Path(meta["candidates_jsonl"]).with_suffix(".done.json")
        verified = self.root / "flat_all327_k16_verified.json"

        def verify():
            return self.verifier.verify_done_file(done, {"a"}, 1, 30, "lean", "mathlib",
                                                  meta["preflight_manifest_sha256"])

        with patch.object(self.verifier, "ProcessPoolExecutor") as pool, redirect_stdout(io.StringIO()):
            pool.return_value.__enter__.return_value.map.return_value = [
                dict(target_id="a", greedy_solved=False, sampled_solved=False, solved=False)]
            self.assertEqual(verify(), verified)
            self.assertEqual(verify(), verified)
            self.assertEqual(pool.call_count, 1)
            stale = json.loads(verified.read_text())
            stale["dump_meta"]["sampling_policy"]["seed"] = 17
            verified.write_text(json.dumps(stale))
            with self.assertRaises(FileExistsError):
                verify()
            Path(meta["candidates_jsonl"]).write_bytes(b"changed")
            with self.assertRaises(ValueError):
                verify()

    def test_panel_summary_only_includes_verified_current_receipts(self):
        meta = self.panel(self.loop)
        orphan = self.root / "old_verified.json"
        orphan.write_text(json.dumps(dict(dump_meta=dict(meta, label="old"), verify_sec=1,
                                          full_panel={}, selected96_slice={})))
        verifier = self.verifier
        fixture = Path(self.flat.PREFLIGHT_MANIFEST_PATH)
        digest = meta["preflight_manifest_sha256"]
        with patch.multiple(verifier, LEAN_BIN=fixture, MATHLIB_TUPLE_OLEAN=fixture,
                            PINNED_LEAN_SHA=digest, PINNED_OLEAN_SHA=digest, PREFLIGHT_MANIFEST_PATH=fixture), \
                patch.object(verifier, "ProcessPoolExecutor") as pool, \
                patch.object(sys, "argv", ["verify", "--watch-dir", str(self.root)]), \
                redirect_stdout(io.StringIO()):
            pool.return_value.__enter__.return_value.map.return_value = [
                dict(target_id="a", greedy_solved=False, sampled_solved=False, solved=False)]
            verifier.main()
            verifier.main()
            self.assertEqual(pool.call_count, 1)
        summary = json.loads((self.root / "f01_decoupled_summary.json").read_text())
        self.assertEqual(set(summary["models"]), {"loop"})
        self.assertEqual(summary["models"]["loop"]["sampling_policy"], meta["sampling_policy"])

    def test_mini_and_proofnet_lean_policy(self):
        item = dict(id="toy", prefix="theorem toy : True := by", prompt="toy")
        self.wave.load_minif2f_v2s_test = lambda: [item]
        self.wave.load_proofnet_verified = lambda: [item]
        self.wave.load_castle_c250 = lambda: [item]
        self.wave.load_netconfeval_conflict = self.wave.load_slopsquat_prompts = lambda n: [item]
        self.invoke(self.wave, "--models", f"flat={self.model}")
        self.invoke(self.mini, "--label", "loop", "--parent-dir", str(self.model),
                    "--f02-ckpt-dir", str(self.model), "--R", "2")
        flat = json.loads((self.root / "flat_wave15_dump.json").read_text())["dumps"]
        loop = json.loads((self.root / "loop_minif2f_v2s_test.meta.json").read_text())["dumps"]
        self.check_policy(flat["minif2f_v2s_test"], loop["minif2f_v2s_test"], 4, 224)
        self.assertEqual(flat["proofnet_verified"]["sampling_policy"], flat["minif2f_v2s_test"]["sampling_policy"])
        self.assertNotIn("sampling_policy", flat["castle_c250"])
        receipt = self.root / "loop_minif2f_v2s_test.meta.json"
        meta = json.loads(receipt.read_text())
        meta["dumps"]["minif2f_v2s_test"]["sampling_policy"]["top_k"] = 50
        receipt.write_text(json.dumps(meta))
        with self.assertRaises(FileExistsError):
            self.invoke(self.mini, "--label", "loop", "--parent-dir", str(self.model),
                        "--f02-ckpt-dir", str(self.model), "--R", "2")
