"""Offline regression tests verifying forensic audit patches (Rounds 1 & 2) across pipeline, F01/F02 scripts, and Model Card."""
import importlib.util
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import types
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import acquire as acq
from batch_acquire import digest, save
import mix_training as mixture
import refine_corpus as refine_mod
from validate_repository import validate


def load_module_from_path(name: str, path: Path, fake_modules: dict | None = None):
    spec = importlib.util.spec_from_file_location(name, str(path))
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    with patch.dict(sys.modules, fake_modules or {}):
        spec.loader.exec_module(mod)
    return mod


class AuditPatchRegressionTests(unittest.TestCase):
    def test_acquire_safe_path_rejects_drive_letters_and_traversal(self):
        self.assertEqual(acq.safe_path("finemath-4plus/part-0.parquet"), Path("finemath-4plus/part-0.parquet"))
        for bad in ("", "/etc/passwd", "../escape.parquet", "a/../b.parquet", r"train\a.parquet", "C:/windows/a.parquet", "train/a:b.parquet"):
            with self.assertRaises(ValueError, msg=f"Expected ValueError for {bad!r}"):
                acq.safe_path(bad)

    def test_mix_training_verify_supports_v3_parquet_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p / "train.parquet").write_bytes(b"PAR1train")
            (p / "validation.parquet").write_bytes(b"PAR1val")
            save(
                p / "manifest.json",
                {
                    "schema": 1,
                    "stage": "v3-parquet-export",
                    "status": "complete",
                    "files": {
                        "train.parquet": digest(p / "train.parquet"),
                        "validation.parquet": digest(p / "validation.parquet"),
                    },
                },
            )
            m = mixture.verify(p)
            self.assertEqual(m["stage"], "v3-parquet-export")
            # Missing validation.parquet must still fail closed.
            (p / "manifest.json").unlink()
            save(
                p / "manifest.json",
                {
                    "schema": 1,
                    "stage": "v3-parquet-export",
                    "status": "complete",
                    "files": {"train.parquet": digest(p / "train.parquet")},
                },
            )
            with self.assertRaisesRegex(ValueError, "Manifest does not cover"):
                mixture.verify(p)

    def test_refine_corpus_analytics_includes_formal_relevance(self):
        analytics = refine_mod.Analytics()
        sample = {
            "split": "train",
            "dataset_id": "demo",
            "lane": "kernel_verified_math",
            "tokens": 20,
        }
        feats = {
            "domain_hint": "formal_candidate",
            "heuristic_score": 80.0,
            "window_lexical_diversity": 0.7,
            "repeat_line_fraction": 0.0,
            "chars_per_token": 4.2,
            "unique_words_per_token": 0.8,
            "math_relevance": 50.0,
            "code_relevance": 10.0,
            "science_relevance": 0.0,
            "formal_relevance": 75.0,
        }
        analytics.add(sample, feats)
        means = analytics.report()["document_weighted_means"]["train"]
        self.assertIn("formal_relevance", means)
        self.assertEqual(means["formal_relevance"], 75.0)

    def test_validate_repository_passes_and_catches_negative_paths(self):
        self.assertEqual(validate(ROOT)["errors"], [])
        gh_bytes = (ROOT / ".github/workflows/reliability.yml").read_bytes()
        ci_bytes = (ROOT / "ci/reliability.yml").read_bytes()
        self.assertEqual(gh_bytes, ci_bytes)

        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            for fn in ("DATASET_REGISTRY.json", "LICENSE_REGISTRY.json", "UPSTREAM_REPOSITORIES.json", "TRAINING_MIXTURES.json"):
                shutil.copy2(ROOT / fn, t / fn)
            shutil.copytree(ROOT / "configs", t / "configs")
            shutil.copytree(ROOT / "corpora/quarantine", t / "corpora/quarantine")
            (t / ".github/workflows").mkdir(parents=True)
            (t / "ci").mkdir(parents=True)
            shutil.copy2(ROOT / ".github/workflows/reliability.yml", t / ".github/workflows/reliability.yml")
            shutil.copy2(ROOT / "ci/reliability.yml", t / "ci/reliability.yml")
            self.assertEqual(validate(t)["errors"], [])

            # 1. CI content drift
            (t / "ci/reliability.yml").write_text("# drifted\n", encoding="utf-8")
            self.assertTrue(any("CI workflow drift" in e for e in validate(t)["errors"]))

            # 2. Missing mirrored CI file
            (t / "ci/reliability.yml").unlink()
            self.assertTrue(any("Missing mirrored CI workflow" in e for e in validate(t)["errors"]))
            shutil.copy2(ROOT / "ci/reliability.yml", t / "ci/reliability.yml")

            # 3. Undeclared extra file inside corpora/quarantine
            rogue = t / "corpora/quarantine/rogue.lean"
            rogue.write_text("-- rogue\n", encoding="utf-8")
            self.assertTrue(any("Undeclared file in corpora/quarantine" in e for e in validate(t)["errors"]))
            rogue.unlink()

            # 4. Non-numeric Decimal mixture weight must be caught in errors (not crash with InvalidOperation)
            mix = json.loads((t / "TRAINING_MIXTURES.json").read_text(encoding="utf-8"))
            mix["mixtures"][0]["weights"]["bad"] = "not-a-number"
            (t / "TRAINING_MIXTURES.json").write_text(json.dumps(mix), encoding="utf-8")
            self.assertEqual(validate(t)["status"], "fail")

    def test_backup_and_restore_step_extraction_and_token_resolution(self):
        fake_hf = types.ModuleType("huggingface_hub")
        fake_hf.HfApi = object
        fake_hf.snapshot_download = lambda *a, **kw: None
        mod = load_module_from_path(
            "backup_checkpoint_pair_hf_test",
            ROOT / "f01_heavy_train_scripts/backup_checkpoint_pair_hf.py",
            {"huggingface_hub": fake_hf},
        )
        self.assertEqual(mod.extract_step({"steps": 400}), 400)
        self.assertEqual(mod.extract_step({"step": 0}), 0)
        with self.assertRaises(ValueError):
            mod.extract_step({"steps": True})
        self.assertEqual(mod.verify_same_step_pair({"steps": 400}, {"steps": 400}), (400, 400))
        with self.assertRaisesRegex(RuntimeError, "Missing step metadata"):
            mod.verify_same_step_pair({}, {"steps": 400})
        with self.assertRaisesRegex(RuntimeError, "Step mismatch"):
            mod.verify_same_step_pair({"steps": 400}, {"steps": 401})
        with patch.dict(os.environ, {"HF_TOKEN": "hf_test_token"}, clear=False):
            self.assertEqual(mod.resolve_hf_token(), "hf_test_token")

        fake_torch = types.ModuleType("torch")
        fake_tfh = types.ModuleType("train_f01_heavy")
        fake_tfh.MixtureBatcher = object
        fake_tfh.MemmapStream = object
        rmod = load_module_from_path(
            "verify_offverda_restore_test",
            ROOT / "f01_heavy_train_scripts/verify_offverda_restore.py",
            {"huggingface_hub": fake_hf, "torch": fake_torch, "train_f01_heavy": fake_tfh},
        )
        self.assertEqual(rmod.extract_expected_optimizer_step({"steps": 400}), 400)
        self.assertEqual(rmod.extract_expected_optimizer_step({"steps": 200, "resumed_step_offset": 5102}), 5302)
        with self.assertRaises(RuntimeError):
            rmod.extract_expected_optimizer_step({})

    def test_no_hardcoded_secret_paths_in_live_scripts(self):
        for folder in ("scripts", "f01_heavy_train_scripts", "f02_recurrent"):
            for p in (ROOT / folder).rglob("*.py"):
                txt = p.read_text(encoding="utf-8")
                self.assertNotIn("/.t3/userdata/secrets/", txt, msg=f"Hardcoded secret path found in {p}")

    def test_wave17_norm_ans_empty_and_cli_workers_parity(self):
        w17 = load_module_from_path(
            "score_wave17_test",
            ROOT / "f01_heavy_train_scripts/score_f01_extended_wave17_cpu.py",
        )
        self.assertEqual(w17._norm_ans(""), "")
        self.assertEqual(w17._norm_ans("   $ , "), "")
        self.assertEqual(w17._norm_ans("0"), "0")
        self.assertEqual(w17._norm_ans("000"), "0")
        self.assertEqual(w17._norm_ans("042"), "42")
        with tempfile.TemporaryDirectory() as tmp:
            jp = Path(tmp) / "math.jsonl"
            jp.write_text(
                "\n".join(
                    [
                        json.dumps({"prediction": r"Final answer \boxed{}", "gold": "0"}),
                        json.dumps({"prediction": r"Final answer \boxed{0}", "gold": "0"}),
                    ]
                )
                + "\n",
                encoding="utf-8",
            )
            res = w17.score_math_boxed(jp)
            self.assertEqual(res["correct"], 1)
            self.assertEqual(res["n"], 2)

    def test_preflight_load_forbidden_goals_reads_unicode_prefix_and_fails_closed(self):
        fake_ds = types.ModuleType("datasets")
        fake_ds.load_dataset = lambda *a, **kw: []
        fake_ei = types.ModuleType("run_f01_ei1_harvest_v2")
        fake_ei.P2_ROSTER_PATH = Path("__nonexistent_p2__")
        fake_ei.DEV_PREFLIGHT_PATH = Path("__nonexistent_dev__")
        fake_ei.norm_ws = lambda s: " ".join(s.split())
        mod = load_module_from_path(
            "preflight_wb_test",
            ROOT / "f01_heavy_train_scripts/preflight_ei1_lean_workbook_cpu.py",
            {"datasets": fake_ds, "run_f01_ei1_harvest_v2": fake_ei},
        )
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            u_stmt = "theorem m1 (a : ℕ) : a + 0 ≤ a := by\n"
            (p / "Base_minif2f_v2s_test.jsonl").write_text(
                json.dumps({"id": "m1", "prefix": u_stmt}, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
            (p / "Base_proofnet_verified.jsonl").write_text(
                json.dumps({"id": "p1", "prefix": "theorem p1 : ∑ x ∈ Finset.range 1, x = 0 := by\n"}, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
            goals = mod.load_forbidden_goals(w15_dir=p, require_eval_files=True)
            self.assertIn(mod.extract_goal_norm(u_stmt), goals)
            self.assertIn("∑ x ∈ Finset.range 1, x = 0", goals)
            # Schema mismatch (0 goals parsed) must fail closed.
            (p / "Base_proofnet_verified.jsonl").write_text(json.dumps({"id": "p1", "unknown_key": "x"}) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(RuntimeError, "loaded 0 goals"):
                mod.load_forbidden_goals(w15_dir=p, require_eval_files=True)
            # Missing eval file must fail closed when required.
            (p / "Base_proofnet_verified.jsonl").unlink()
            with self.assertRaises(FileNotFoundError):
                mod.load_forbidden_goals(w15_dir=p, require_eval_files=True)

    def test_champion_model_card_matches_scorecard_ground_truth(self):
        card = (ROOT / "checkpoints_metadata/CHAMPION_MODEL_CARD_README.md").read_text(encoding="utf-8")
        w17 = json.loads((ROOT / "checkpoints_metadata/external_eval_w17/f01_wave17_extended_scorecard.json").read_text(encoding="utf-8"))
        ext = json.loads((ROOT / "checkpoints_metadata/external_eval/f01_external_and_bpb_scorecard.json").read_text(encoding="utf-8"))
        ext_ei3 = json.loads((ROOT / "checkpoints_metadata/external_eval_ei3_mega/f01_external_and_bpb_scorecard.json").read_text(encoding="utf-8"))
        sft5_amc = w17["models"]["F01_SFT_5p5h"]["comp_math_100"]["by_suite"]["amc23"]["acc_pct"]
        self.assertEqual(sft5_amc, 5.0)
        self.assertIn("| `AMC 23` (40) | Olympiad Informal | 0.0% | 5.0% |", card)
        base_pb_abs = ext["models"]["Base"]["external_scores"]["processbench_gsm8k"]["correct_abstain_acc_pct"]
        self.assertEqual(base_pb_abs, 0.52)
        self.assertIn("0.52%", card)
        self.assertEqual(round(ext_ei3["models"]["F01_EI3_MEGA"]["bpb"]["val_finemath4"]["bpb"], 4), 0.5736)
        self.assertIn("| `val_finemath4` BPB (↓) | Math replay | 0.5917 | 0.5735 | 0.5735 | 0.5735 | 0.5736 |", card)
        self.assertIn("`1 greedy@1` vs `0`; `2 greedy@1` vs `1` on `all327`", card)
        self.assertIn("F1=0.79%", card)
        self.assertIn("Wave 1.9 (`47/47`", card)
        self.assertIn("PASS WITH CORRECTIONS", card)


if __name__ == "__main__":
    unittest.main()
