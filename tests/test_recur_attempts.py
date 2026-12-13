"""Offline regressions for the RECUR audit and the local paired evaluation."""
from contextlib import redirect_stdout
import hashlib
import io
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, patch
from zipfile import ZipFile

from scripts import prepare_recur_ei3 as restore
from scripts import recur_attempts as audit
from scripts import run_recur_minif2f as runner


class RecordedCoverage(unittest.TestCase):
    def test_archived_table_and_fixed_tactic(self):
        report = audit.historical_report()
        rows = report["results"]
        for name, curve in {
            "EI1": [27, 32, 37, 40], "EI2": [32, 37, 41, 42], "EI3": [35, 38, 44, 45],
            "R2": [36, 42, 49, 51], "R4": [37, 39, 46, 47], "R2+R4": [40, 44, 52, 53],
        }.items():
            self.assertEqual(rows[name]["cumulative"], curve)
        self.assertEqual(rows["R2+R4"]["outside_fixed"], [21, 24, 31, 31])
        self.assertEqual(rows["R2+R4"]["first_solved_ids"][3], ["mathd_numbertheory_149"])
        self.assertEqual([len(v) for v in report["outside_seven_flat_and_fixed_by_first_slot"]], [1, 1, 3, 0])
        self.assertEqual([rows[n]["both_modes"] for n in ("EI3", "R2", "R4")], [30, 28, 29])
        self.assertEqual(len(rows["R2"]["gained_vs_baseline"]), 8)
        self.assertEqual(len(rows["R2"]["lost_vs_baseline"]), 2)

    def test_markdown_is_current(self):
        doc = (audit.ROOT / "docs/RECUR_ATTEMPTS.md").read_text(encoding="utf-8")
        self.assertIn(audit.table(audit.historical_report()), doc)

    def test_cpu_record_agrees_with_pins_and_documented_subset(self):
        record = audit.read_json(audit.ROOT / "docs/RECUR_SMOKE_CPU.json")
        doc = (audit.ROOT / "docs/RECUR_ATTEMPTS.md").read_text(encoding="utf-8")
        self.assertEqual(len(set(record["ids"])), 4)
        self.assertEqual(record["sampling_policy"]["k"], 4)
        self.assertEqual(record["inputs_sha256"]["pinned-mini.jsonl"], runner.PANEL_SHA)
        self.assertEqual(record["inputs_sha256"]["Mathlib.olean"], runner.MATHLIB_SHA)
        self.assertEqual(record["flat_sha256"], record["depths"]["R1"]["dump_sha256"])
        for depth in runner.DEPTHS:
            row = record["depths"][f"R{depth}"]
            self.assertEqual(sum(row["matches_to_flat_by_slot"]), row["matches_to_flat"])
            self.assertEqual(row["verified_within_four"], len(row["solved_ids"]))
            self.assertEqual([v["id"] for v in row["winners"]], row["solved_ids"])
            self.assertTrue(set(row["solved_ids"]) <= set(record["ids"]))
            self.assertIn(f"| R={depth} | {row['matches_to_flat']}/16 | {row['at_token_limit']}/16 "
                          f"| {row['greedy_verified']}/4 | {row['verified_within_four']}/4 |", doc)

    def test_invalid_winners_and_counters_fail(self):
        card = audit.archived_cards()["R2"]
        for index in (-1, True, 0.0, 4, 2):
            with self.subTest(index=index), self.assertRaises(ValueError):
                changed = json.loads(json.dumps(card))
                greedy = next(r for r in changed["solved_records"] if r["greedy_solved"])
                greedy["winner"]["idx"] = index
                audit.first_hits(changed)
        for field, value in (("n", 243), ("solved_ids", []), ("observed_mixed_hit", 0),
                             ("solved_records", card["solved_records"] * 2)):
            with self.subTest(field=field), self.assertRaises(ValueError):
                audit.first_hits({**card, field: value})


class PairedDriver(unittest.TestCase):
    def setUp(self):
        td = TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.root = Path(td.name)
        self.items = [{"id": f"t{i}", "prefix": "theorem t : True := by", "prompt": "t"}
                      for i in range(audit.PANEL_SIZE)]
        self.calls = []

    def test_reassemble_only_inference_inputs_and_reject_corruption(self):
        parent_zip = self.root / "configs.zip"
        adapter_zip = self.root / "adapters.zip"
        files = {}
        def record(name, data):
            files["ei3_mega/" + name] = {"local_size": len(data),
                                          "local_sha256": hashlib.sha256(data).hexdigest()}

        with ZipFile(parent_zip, "w") as z:
            for name in ("config.json", "generation_config.json", "tokenizer.json", "tokenizer_config.json"):
                z.writestr("ei3_mega/" + name, b"{}")
                record(name, b"{}")
            z.writestr("ei3_mega/optimizer.pt", b"ignore me")
        meta = {"wrapper_state_sha256": hashlib.sha256(b"adapter").hexdigest()}
        prefix = f"f02_rec_adapters/loop_ei3_r32/{runner.TRAINING.parent.name}/checkpoint/"
        with ZipFile(adapter_zip, "w") as z:
            z.writestr(prefix + "f02_wrapper_meta.json", json.dumps(meta))
            z.writestr(prefix + "f02_wrapper_state.pt", b"adapter")
        record("model.safetensors", bytes(range(1, 32)))
        out = self.root / "restored"
        args = self.root, parent_zip, adapter_zip, out
        with self.assertRaisesRegex(ValueError, "31"):
            restore.prepare(*args)
        for i in range(31, 0, -1):
            (self.root / f"model.safetensors.{i:03d}").write_bytes(bytes([i]))
        with patch.object(restore, "read_json", return_value={"verified_files": files, "checkpoint_meta": meta}):
            (self.root / "model.safetensors.004").write_bytes(b"!")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                restore.prepare(*args)
            self.assertFalse(out.exists())
            (self.root / "model.safetensors.004").write_bytes(bytes([4]))
            restore.prepare(*args)
            with self.assertRaises(FileExistsError):
                restore.prepare(*args)
        self.assertEqual((out / "parent/model.safetensors").read_bytes(), bytes(range(1, 32)))
        self.assertEqual((out / "adapter/f02_wrapper_state.pt").read_bytes(), b"adapter")
        self.assertFalse((out / "parent/optimizer.pt").exists())

    def generator(self, depth, observe):
        self.calls.append(depth)
        for row in self.items:
            for slot in range(1, 5):
                observe(row["id"], slot, [slot, 1])
        return [["  trivial"] * 4 for _ in self.items]

    def test_token_observer_keeps_first_eos_and_excludes_padding(self):
        with patch.dict(sys.modules, {"torch": MagicMock()}):
            from f01_heavy_train_scripts import lean_sampling as sampling
        tok = MagicMock(eos_token_id=1, pad_token_id=0)
        tok.decode.side_effect = lambda ids, **kwargs: " ".join(map(str, ids))
        batch = MagicMock()
        batch.tolist.return_value = [[2, 1, 0], [3, 4, 5]]
        seen = []
        with patch.object(sampling, "decode_batch", return_value=batch):
            bodies = sampling.generate_candidates(
                None, tok, ["a", "b"], ["x", "y"], sampling.policy(1, 2, 16, 3, 0),
                "cpu", on_tokens=lambda *record: seen.append(record))
        self.assertEqual(seen, [("x", 1, [2, 1]), ("y", 1, [3, 4, 5])])
        self.assertEqual(bodies, [["  2"], ["  3 4 5"]])

    def test_identical_cleaned_text_cannot_hide_token_mismatch(self):
        def generate(depth, observe):
            return self.generator(depth, lambda key, slot, ids: observe(
                key, slot, [2] if depth == 1 and slot == 4 else ids))
        with redirect_stdout(io.StringIO()), self.assertRaisesRegex(RuntimeError, "R=1 differs"):
            runner.generate_arms(self.items, generate, self.root, {})
        self.assertEqual(self.calls, [None, 1])
        self.assertFalse((self.root / "R2.jsonl").exists())

    def test_missing_slots_and_duplicate_ids_fail(self):
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            runner.generate_arms(self.items, lambda depth, fn: [], self.root, {})
        with self.assertRaisesRegex(ValueError, "distinct"):
            runner.generate_arms([self.items[0]] * len(self.items), self.generator, self.root, {})
        self.assertFalse(self.calls)

    def test_preflight_and_wrong_checkpoint(self):
        args = SimpleNamespace(parent=self.root, adapter=self.root, panel=self.root / "panel",
                               lean_bin=self.root / "lean", project=self.root)
        meta = audit.read_json(runner.TRAINING)["checkpoint_meta"]
        (self.root / "f02_wrapper_meta.json").write_text(json.dumps(meta), encoding="utf-8")
        with patch.dict(os.environ, {"CUDA_VISIBLE_DEVICES": "3"}):
            with self.assertRaisesRegex(FileNotFoundError, "panel"):
                runner.check_inputs(args)
            self.assertEqual(os.environ["CUDA_VISIBLE_DEVICES"], "3")
        meta["rec_config"]["adapter_on_first_visit"] = True
        (self.root / "f02_wrapper_meta.json").write_text(json.dumps(meta), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "metadata"):
            runner.check_inputs(args)

    def test_offline_driver_preserves_slots_and_verifies_three_arms(self):
        # Exercise real serialization, dump integrity and score aggregation. No inference or Lean.
        modules = {k: MagicMock() for k in ("torch", "transformers", "f02_recurrent")}
        modules["torch"].__version__ = modules["transformers"].__version__ = "fixture"
        args = SimpleNamespace(parent=self.root, adapter=self.root, panel=self.root / "panel",
                               batch_size=4, seed=2026, device="cpu", out=self.root / "run",
                               lean_bin=self.root / "lean", project=self.root, workers=2, timeout=1)
        args.panel.write_text("".join(json.dumps({"split": "test", "name": x["id"],
            "formal_statement": f"theorem {x['id']} : True := by sorry"}) + "\n"
            for x in self.items), encoding="utf-8")

        def check(job):
            row, timeout = job
            self.assertEqual(timeout, 1)
            return {"id": row["id"], "greedy_solved": True, "sampled_solved": True,
                    "solved": True, "winner": {"idx": 0, "mode": "greedy"}}

        def generate(*args, depth, on_tokens):
            return self.generator(depth, on_tokens)

        with patch.dict(sys.modules, modules), patch.dict(os.environ), redirect_stdout(io.StringIO()):
            from f01_heavy_train_scripts import lean_sampling, score_f01_extended_wave15_cpu as scorer
            with patch.object(lean_sampling, "generate_candidates", generate), \
                    patch.object(scorer, "_verify_lean_item", check), \
                    patch.multiple(scorer, LEAN_BIN=args.lean_bin, OAI_CACHE_ROOT=args.project, _LEAN_ENV=None):
                runner.run(args, {})
                # Independently generate and replay the four-item subset. Never report full coverage.
                fingerprints = {k: "fixture" for k in (
                    args.panel.name, "f02_wrapper_state.pt", "config.json", "generation_config.json",
                    "tokenizer.json", "tokenizer_config.json", "model.safetensors")}
                smoke = SimpleNamespace(**vars(args))
                smoke.out = self.root / "smoke"
                self.items = self.items[:4]
                runner.run(smoke, fingerprints, smoke=True)
                self.assertFalse((smoke.out / "R1.json").exists())
                info = audit.read_json(smoke.out / "generation.json")
                self.assertEqual(info["dumps"]["R1"]["identical_to_flat"], 16)
                smoke.replay, smoke.out = smoke.out, self.root / "replay"
                runner.replay(smoke, fingerprints)
                self.assertEqual(audit.read_json(smoke.out / "R1.json")["n"], 4)
                self.assertFalse((smoke.out / "coverage.json").exists())
                (smoke.replay / "R2.jsonl").write_text("tampered", encoding="utf-8")
                smoke.out = self.root / "retry"
                with self.assertRaisesRegex(ValueError, "SHA-256"):
                    runner.replay(smoke, fingerprints)
                self.assertFalse(smoke.out.exists())
        self.assertEqual(self.calls, [None, 1, 2, 4] * 2)
        receipt = audit.read_json(args.out / "generation.json")
        self.assertTrue(receipt["flat_r1_token_parity"])
        self.assertEqual(receipt["dumps"]["flat"]["sha256"], receipt["dumps"]["R1"]["sha256"])
        for name in ("R1", "R2", "R4"):
            score = audit.read_json(args.out / f"{name}.json")
            self.assertEqual(score["sampling_policy"], receipt["sampling_policy"])
            self.assertEqual(score["observed_mixed_hit"], audit.PANEL_SIZE)
        self.assertEqual(audit.read_json(args.out / "coverage.json")["baseline"], "R1")
