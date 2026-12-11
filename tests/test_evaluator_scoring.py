"""Offline regressions for the F02 attempt ledger and F01 Wave 1.5 Lean dumps."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stdout
import hashlib
import importlib
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, Mock, patch

ROOT = Path(__file__).resolve().parents[1]
F01 = ROOT / "f01_heavy_train_scripts"
F02 = ROOT / "f02_recurrent"

# Load the CPU ledger without importing the model package (which requires PyTorch).
with patch.object(sys, "path", [str(F02), *sys.path]):
    from evaluator.ledger import AppendOnlyAttemptLedger, validate_attempt_record


def accepted_attempt():
    """Build a complete test record from the published schema, independent of the validator."""
    doc = (ROOT / "f02_rec_artifacts_reports/f02_architecture_and_eval_spec_v01.md").read_text(encoding="utf-8")
    appendix = doc.split("## Appendix A.", 1)[1]
    schema = json.loads(appendix.split("```json", 1)[1].split("```", 1)[0])
    digest = "a" * 64
    examples = {
        "id": "example", "hash": digest, "flag": True, "uint": 1, "num": 1.0,
        "utc": "2026-12-09T18:50:00Z", "seed": "0" * 16, "check": "PASS",
        "status": "ACCEPTED", "names": ["propext"], "ids": [1],
        "blob": {"sha256": digest, "bytes": 10, "media_type": "text/plain"},
    }

    def group(name):
        row = {}
        for key, spec in schema["$defs"][name]["properties"].items():
            if "anyOf" in spec:
                spec = spec["anyOf"][0]
            if "$ref" in spec:
                row[key] = examples[spec["$ref"].split("/")[-1]]
            elif "const" in spec:
                row[key] = spec["const"]
            elif "enum" in spec:
                row[key] = spec["enum"][0]
            else:
                row[key] = spec.get("minimum", 0)
        return row

    rec = {name: group(name) for name in ("identity", "manifests", "target", "model_policy", "io", "accounting")}
    rec["identity"].update(prev_event_hash="0" * 64, try_index=0, retry_of=None)
    rec["io"].update(duplicate_of=None, generation_exit=0)
    rec["replays"] = [
        dict(group("replay"), index=i, fresh_worker_id=f"w{i}", fresh_checker_id=f"c{i}",
             skip_reason=None, signal=None, limit_kind=None, exit_code=0)
        for i in (1, 2)
    ]
    rec["null_reasons"] = {"/identity/retry_of": "initial", "/io/duplicate_of": "original"}
    for i in (0, 1):
        for key in ("skip_reason", "signal", "limit_kind"):
            rec["null_reasons"][f"/replays/{i}/{key}"] = "normal completion"
    return rec


class LedgerTests(unittest.TestCase):
    def test_valid_attempt_survives_round_trip(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "attempts.jsonl"
            head = AppendOnlyAttemptLedger(path).append(accepted_attempt())
            self.assertEqual(AppendOnlyAttemptLedger(path).last_hash, head)

    def test_inconsistent_accepted_attempts_are_rejected(self):
        for group, key, value in [
            ("identity", "infrastructure_valid", False),
            ("identity", "event_id", ""),
            ("identity", "status", "INVALID_PROOF"),
            ("target", "eligible", False),
            ("accounting", "accepted", False),
            ("accounting", "double_replay_match", False),
            ("accounting", "accepted", 1),
            ("identity", "infrastructure_valid", "true"),
        ]:
            with self.subTest(group=group, key=key, value=value):
                rec = accepted_attempt()
                rec[group][key] = value
                with self.assertRaises(ValueError):
                    validate_attempt_record(rec)

    def test_both_replays_must_pass_and_agree(self):
        for i in (0, 1):
            for key, value in [
                ("dependency_policy_result", "FAIL"),
                ("dependency_policy_result", "NOT_RUN"),
                ("executed", 1),
                ("proof_expr_sha256", "b" * 64),
                ("sorted_axioms", ["Classical.choice"]),
            ]:
                with self.subTest(replay=i, field=key, value=value):
                    rec = accepted_attempt()
                    rec["replays"][i][key] = value
                    with self.assertRaises(ValueError):
                        validate_attempt_record(rec)

    def test_missing_required_fields_are_rejected(self):
        for group, key in [("identity", "event_id"), ("manifests", "run_manifest_sha256"),
                           ("target", "target_id"), ("model_policy", "slot_index"),
                           ("io", "proof_body_sha256"), ("accounting", "counted_draw"),
                           ("replay", "fresh_checker_id")]:
            with self.subTest(group=group, key=key):
                rec = accepted_attempt()
                obj = rec["replays"][1] if group == "replay" else rec[group]
                del obj[key]
                with self.assertRaises(ValueError):
                    validate_attempt_record(rec)

    def test_invalid_attempt_neither_appended_nor_reloaded(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "attempts.jsonl"
            rec = accepted_attempt()
            rec["replays"][1]["dependency_policy_result"] = "FAIL"
            with self.assertRaises(ValueError):
                AppendOnlyAttemptLedger(path).append(rec)
            self.assertFalse(path.exists())
            path.write_bytes((json.dumps(rec) + "\n").encode())
            with self.assertRaises(ValueError):
                AppendOnlyAttemptLedger(path)

    def test_failed_proof_can_be_recorded(self):
        rec = accepted_attempt()
        rec["identity"]["status"] = "INVALID_PROOF"
        rec["accounting"].update(accepted=False, double_replay_match=False)
        rec["replays"][0].update(status="INVALID_PROOF", dependency_policy_result="FAIL")
        rec["replays"][1].update(status="SKIPPED", executed=False, skip_reason="first attempt failed",
                                 kernel_check="NOT_RUN", defeq_result="NOT_RUN",
                                 dependency_policy_result="NOT_RUN", axiom_check_complete=False)
        del rec["null_reasons"]["/replays/1/skip_reason"]
        validate_attempt_record(rec)


class Wave15Tests(unittest.TestCase):
    def setUp(self):
        # Only external ML libraries and generation are substituted. Use real JSONL I/O.
        modules = {name: Mock() for name in ("torch", "datasets", "transformers")}
        with patch.object(sys, "path", [str(F01), *sys.path]), patch.dict(sys.modules, modules), patch.dict(os.environ):
            self.writer = importlib.import_module("dump_f01_extended_wave15_gpu")
            self.scorer = importlib.import_module("score_f01_extended_wave15_cpu")
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.model = self.root / "model"
        self.model.mkdir()
        (self.model / "model.safetensors").write_bytes(b"test model")
        self.item = {"id": "toy", "prefix": "theorem toy : True := by", "prompt": "toy"}
        self.suites = {name: [self.item] for name in (
            "proofnet_verified", "minif2f_v2s_test", "castle_c250", "netconfeval_conflict", "slopsquat_pypi300"
        )}

    def dump(self, k):
        def generate(model, tok, prompts, count, *args, **kwargs):
            return [["sorry"] * count for _ in prompts]

        with patch.object(self.writer, "batch_generate_k", generate), redirect_stdout(io.StringIO()):
            self.writer.dump_model("toy", str(self.model), self.suites, self.root, lean_k=k)

    def test_greedy_and_sampled_lean_dumps_feed_the_same_scorer(self):
        for k in (1, 4):
            with self.subTest(k=k), tempfile.TemporaryDirectory() as folder:
                self.root = Path(folder)
                self.dump(k)
                for suite in ("proofnet_verified", "minif2f_v2s_test"):
                    row = json.loads((self.root / f"toy_{suite}.jsonl").read_text())
                    self.assertEqual(row.get("candidates"), ["sorry"] * k)
                    self.assertNotIn("prediction", row)
                    result = self.scorer._verify_lean_item((row, 1))
                    self.assertFalse(result["solved"])
                other = json.loads((self.root / "toy_netconfeval_conflict.jsonl").read_text())
                self.assertEqual(other["prediction"], "sorry")
                self.assertNotIn("candidates", other)

    def test_legacy_greedy_prediction_counts_as_greedy_only(self):
        row = dict(self.item, prediction="  trivial")
        # Simulate the two external Lean invocations on a machine without the pinned toolchain.
        run = Mock(returncode=0, stdout="'toy' does not depend on any axioms", stderr="")
        make_temp = tempfile.NamedTemporaryFile

        def local_temp(*args, **kwargs):
            kwargs["dir"] = self.root
            return make_temp(*args, **kwargs)

        with patch.object(self.scorer.subprocess, "run", return_value=run), \
             patch.object(self.scorer.tempfile, "NamedTemporaryFile", local_temp):
            result = self.scorer._verify_lean_item((row, 1))
        self.assertTrue(result["greedy_solved"])
        self.assertFalse(result["sampled_solved"])
        self.assertEqual(result["winner"]["idx"], 0)

    def test_malformed_lean_rows_are_rejected(self):
        for fields in ({}, {"candidates": []}, {"candidates": "sorry"}, {"prediction": None},
                       {"candidates": ["sorry"], "prediction": "sorry"}):
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                self.scorer._verify_lean_item((dict(self.item, **fields), 1))

    def test_nonpositive_lean_k_rejected(self):
        with self.assertRaises(ValueError):
            self.dump(0)

    def test_existing_label_requires_matching_settings_model_roster_and_files(self):
        self.dump(1)
        self.dump(1)
        with self.assertRaises(FileExistsError):
            self.dump(4)
        with patch.dict(self.item, prompt="changed"), self.assertRaises(FileExistsError):
            self.dump(1)
        weights = self.model / "model.safetensors"
        weights.write_bytes(b"other weights")
        with self.assertRaises(FileExistsError):
            self.dump(1)
        weights.write_bytes(b"test model")
        path = self.root / "toy_minif2f_v2s_test.jsonl"
        path.write_bytes(b"interrupted")
        with self.assertRaises(FileExistsError):
            self.dump(1)
        self.assertEqual(path.read_bytes(), b"interrupted")

    def test_missing_generated_rows_do_not_produce_a_complete_dump(self):
        with patch.object(self.writer, "batch_generate_k", return_value=[]), redirect_stdout(io.StringIO()):
            with self.assertRaises(ValueError):
                self.writer.dump_model("toy", str(self.model), self.suites, self.root, lean_k=1)
        self.assertFalse((self.root / "toy_wave15_dump.json").exists())

    def test_lean_scoring_checks_metadata_and_unique_ids_before_scoring(self):
        self.dump(1)
        path = self.root / "toy_minif2f_v2s_test.jsonl"
        meta = json.loads((self.root / "toy_wave15_dump.json").read_text())["dumps"]["minif2f_v2s_test"]
        with patch.object(self.scorer, "ProcessPoolExecutor", ThreadPoolExecutor):
            for change in ({"n": 2}, {"k": 4}, {"sha256": "f" * 64}):
                with self.subTest(change=change), self.assertRaises(ValueError):
                    self.scorer.score_lean_jsonl(path, 1, expected={**meta, **change})
            scored = self.scorer.score_lean_jsonl(path, 1, expected=meta)
            self.assertEqual(scored["sampling_policy"], meta["sampling_policy"])
            self.assertEqual((scored["n"], scored["observed_mixed_hit"]), (1, 0))
            path.write_bytes(path.read_bytes() * 2)
            duplicate = dict(meta, n=2, sha256=hashlib.sha256(path.read_bytes()).hexdigest())
            with self.assertRaises(ValueError):
                self.scorer.score_lean_jsonl(path, 1, expected=duplicate)

    def test_loop_dump_does_not_silently_reuse_a_label(self):
        modules = {"torch": MagicMock(), "transformers": MagicMock(), "f02_recurrent": MagicMock(),
                   "dump_f01_extended_wave15_gpu": self.writer}
        with patch.object(sys, "path", [str(F02), *sys.path]), patch.dict(sys.modules, modules):
            loop = importlib.import_module("dump_f02_minif2f_gpu")
        (self.model / "f02_wrapper_state.pt").write_bytes(b"adapter")
        (self.model / "f02_wrapper_meta.json").write_text('{"parent_fingerprint_sha256":"toy"}')
        path = self.root / "demo_minif2f_v2s_test.jsonl"
        path.write_text("legacy file\n")
        args = ["dump", "--label", "demo", "--R", "2", "--parent-dir", str(self.model),
                "--f02-ckpt-dir", str(self.model), "--out-dir", str(self.root)]
        with patch.object(sys, "argv", args), patch.object(self.writer, "load_minif2f_v2s_test",
                                                          return_value=[self.item]):
            with self.assertRaises(FileExistsError):
                loop.main()
        self.assertEqual(path.read_text(), "legacy file\n")

        # Exercise a new dump and a repeat with a different depth using the same label.
        loop.AutoTokenizer.from_pretrained.return_value.decode.return_value = "sorry"
        args[args.index("--label") + 1] = "fresh"
        with patch.object(sys, "argv", args), redirect_stdout(io.StringIO()), \
             patch.object(self.writer, "load_minif2f_v2s_test", return_value=[self.item]):
            loop.main()
            loop.main()
            args[args.index("--R") + 1] = "4"
            with self.assertRaises(FileExistsError):
                loop.main()
        fresh = self.root / "fresh_minif2f_v2s_test.jsonl"
        self.assertEqual(json.loads(fresh.read_text())["candidates"], ["  sorry"] * 4)
        with patch.object(self.scorer, "ProcessPoolExecutor", ThreadPoolExecutor):
            result = self.scorer.score_lean_jsonl(fresh, 1)
            self.assertEqual(result["n"], 1)
            self.assertEqual(result["sampling_policy"]["top_k"], 0)
            fresh.write_bytes(fresh.read_bytes().replace(b"sorry", b"admit"))
            with self.assertRaises(ValueError):
                self.scorer.score_lean_jsonl(fresh, 1)
